"""Modelos de domínio do Devolução Pix Guard.

Tudo em centavos inteiros (nunca float para dinheiro) e chaves Pix sempre
normalizadas para comparação, mas exibidas mascaradas: o relatório que o
lojista mostra para a equipe não precisa carregar a chave inteira de ninguém.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum

VALOR_MAXIMO_CENTAVOS = 100_000_000_00  # R$ 100 milhões: acima disso é erro de digitação


class Veredito(StrEnum):
    DEVOLVER_PELA_TRANSACAO = "devolver_pela_transacao"
    BLOQUEAR_CHAVE_DIFERENTE = "bloquear_chave_diferente"
    BLOQUEAR_VALOR_MAIOR = "bloquear_valor_maior"
    BLOQUEAR_SEM_TRANSACAO = "bloquear_sem_transacao"
    BLOQUEAR_DUPLICADA = "bloquear_duplicada"
    BLOQUEAR_CONTESTADA = "bloquear_contestada"
    ATENCAO = "atencao"


@dataclass(frozen=True)
class Transacao:
    """Um Pix recebido, como consta no extrato do lojista."""

    id: str
    data: date
    valor_centavos: int
    chave_origem: str  # já normalizada
    nome_pagador: str = ""
    end_to_end_id: str = ""
    ja_devolvido_centavos: int = 0
    contestada_med: bool = False


@dataclass(frozen=True)
class PedidoDevolucao:
    """Um pedido de devolução recebido (WhatsApp, balcão, e-mail...)."""

    id: str
    transacao_id: str  # pode vir vazio: aí o casamento tenta valor+data
    valor_centavos: int
    chave_destino_pedida: str  # já normalizada
    data_pedido: date
    nome_solicitante: str = ""
    canal: str = ""
    motivo: str = ""
    # Referências opcionais para casar quando o pedido não traz o id:
    valor_original_centavos: int = 0
    data_original: date | None = None


@dataclass(frozen=True)
class Achado:
    codigo: str
    titulo: str
    explicacao: str
    bloqueia: bool = False


@dataclass(frozen=True)
class ResultadoPedido:
    pedido: PedidoDevolucao
    transacao: Transacao | None
    veredito: Veredito
    achados: tuple[Achado, ...] = field(default_factory=tuple)
    guia: tuple[str, ...] = field(default_factory=tuple)

    @property
    def bloqueado(self) -> bool:
        return self.veredito.name.startswith("BLOQUEAR")


def normalizar_chave(chave: str) -> str:
    """Normaliza uma chave Pix para comparação exata.

    E-mail vira minúsculo; telefone/CPF/CNPJ perdem pontuação e o código do
    país; chave aleatória (EVP) vira minúscula sem espaços. Qualquer outra
    coisa é devolvida aparada e em minúsculas — a comparação continua exata,
    nunca "parecida": chave parecida é chave de outra pessoa.
    """
    texto = unicodedata.normalize("NFKC", chave).strip()
    if "@" in texto:
        return texto.lower()
    digitos = re.sub(r"\D", "", texto)
    if digitos and len(digitos) == len(re.sub(r"[\s().+-]", "", texto)):
        # Telefone brasileiro com +55: 55 + DDD + número (12 ou 13 dígitos).
        if len(digitos) in (12, 13) and digitos.startswith("55"):
            digitos = digitos[2:]
        return digitos
    return re.sub(r"\s+", "", texto).lower()


def tipo_chave(chave_normalizada: str) -> str:
    if "@" in chave_normalizada:
        return "e-mail"
    if chave_normalizada.isdigit():
        if len(chave_normalizada) == 11 and chave_normalizada[2] == "9":
            return "telefone"
        if len(chave_normalizada) == 11:
            return "CPF"
        if len(chave_normalizada) == 14:
            return "CNPJ"
        return "número"
    if re.fullmatch(
        r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", chave_normalizada
    ):
        return "chave aleatória"
    return "outra"


def mascarar_chave(chave_normalizada: str) -> str:
    """Versão segura para relatório/tela: reconhece sem expor."""
    tipo = tipo_chave(chave_normalizada)
    if tipo == "e-mail":
        local, _, dominio = chave_normalizada.partition("@")
        return f"{local[:1]}***@{dominio}"
    if chave_normalizada.isdigit() and len(chave_normalizada) >= 4:
        return f"***{chave_normalizada[-4:]} ({tipo})"
    if len(chave_normalizada) > 8:
        return f"{chave_normalizada[:4]}***{chave_normalizada[-4:]} ({tipo})"
    return f"*** ({tipo})"


ITERACOES_PBKDF2 = 600_000


def hash_chave(chave_normalizada: str, sal: bytes | None = None) -> str:
    """Hash da chave para a trilha: PBKDF2-HMAC-SHA256 com sal aleatório.

    CPF/telefone/e-mail têm entropia baixa: SHA-256 sem sal é reversível por
    dicionário (enumerar candidatos e comparar). Com sal aleatório de 16
    bytes por registro e 600 mil iterações, cada registro exige ataque
    próprio e caro, e dois registros da mesma chave não são comparáveis
    entre si. Formato: ``pbkdf2-sha256$<iterações>$<sal hex>$<hash hex>``.
    """
    sal = secrets.token_bytes(16) if sal is None else sal
    derivado = hashlib.pbkdf2_hmac(
        "sha256", chave_normalizada.encode("utf-8"), sal, ITERACOES_PBKDF2
    )
    return f"pbkdf2-sha256${ITERACOES_PBKDF2}${sal.hex()}${derivado.hex()}"


def verificar_hash_chave(chave_normalizada: str, registrado: str) -> bool:
    """Confere uma chave contra o hash salgado gravado na trilha."""
    try:
        algoritmo, iteracoes, sal_hex, hash_hex = registrado.split("$")
        if algoritmo != "pbkdf2-sha256":
            return False
        derivado = hashlib.pbkdf2_hmac(
            "sha256",
            chave_normalizada.encode("utf-8"),
            bytes.fromhex(sal_hex),
            int(iteracoes),
        )
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(derivado.hex(), hash_hex)


def formatar_reais(centavos: int) -> str:
    sinal = "-" if centavos < 0 else ""
    inteiro, resto = divmod(abs(centavos), 100)
    milhares = f"{inteiro:,}".replace(",", ".")
    return f"{sinal}R$ {milhares},{resto:02d}"


def normalizar_nome(nome: str) -> str:
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFKD", nome) if not unicodedata.combining(c)
    )
    return re.sub(r"\s+", " ", sem_acento).strip().lower()

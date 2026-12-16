"""Leitura rigorosa de extrato e pedidos (CSV/JSON).

O arquivo importado é entrada não confiável: pode vir de exportação do banco,
de planilha editada à mão ou de um anexo que alguém mandou. Por isso:
limite de tamanho e de linhas, esquema fechado (campo desconhecido reprova),
nada é executado, fórmula de planilha nunca vira valor, chave duplicada em
JSON reprova, e todo erro diz a linha e o campo em português simples.
"""

from __future__ import annotations

import csv
import io
import json
import re
from datetime import date
from pathlib import Path

from .modelos import VALOR_MAXIMO_CENTAVOS, PedidoDevolucao, Transacao, normalizar_chave

TAMANHO_MAXIMO_BYTES = 2_000_000
LINHAS_MAXIMAS = 5_000
CAMPO_MAXIMO = 300

CAMPOS_TRANSACAO = {
    "id",
    "data",
    "valor",
    "chave_origem",
    "nome_pagador",
    "end_to_end_id",
    "ja_devolvido",
    "contestada_med",
}
CAMPOS_PEDIDO = {
    "id",
    "transacao_id",
    "valor",
    "chave_destino_pedida",
    "data_pedido",
    "nome_solicitante",
    "canal",
    "motivo",
    "valor_original",
    "data_original",
}
OBRIGATORIOS_TRANSACAO = {"id", "data", "valor", "chave_origem"}
OBRIGATORIOS_PEDIDO = {"id", "valor", "chave_destino_pedida", "data_pedido"}


class ErroLeitura(ValueError):
    """Arquivo inválido, com mensagem pronta para mostrar ao lojista."""


def _texto(valor: object, campo: str, linha: int) -> str:
    if valor is None:
        return ""
    if isinstance(valor, bool) or not isinstance(valor, (str, int)):
        raise ErroLeitura(f"linha {linha}: campo '{campo}' deve ser texto")
    texto = str(valor).strip()
    if len(texto) > CAMPO_MAXIMO:
        raise ErroLeitura(f"linha {linha}: campo '{campo}' passa de {CAMPO_MAXIMO} caracteres")
    if any(ord(c) < 32 and c not in "\t" for c in texto):
        raise ErroLeitura(f"linha {linha}: campo '{campo}' tem caractere de controle")
    return texto


def parse_valor_centavos(valor: object, campo: str, linha: int) -> int:
    """Aceita '1.234,56', '1234,56', '1234.56' e número JSON; devolve centavos."""
    if isinstance(valor, bool):
        raise ErroLeitura(f"linha {linha}: campo '{campo}' não é um valor válido")
    if isinstance(valor, int):
        centavos = valor * 100
    elif isinstance(valor, float):
        if valor != valor or valor in (float("inf"), float("-inf")):
            raise ErroLeitura(f"linha {linha}: campo '{campo}' não é um valor válido")
        centavos = round(valor * 100)
        if abs(valor * 100 - centavos) > 0.001:
            raise ErroLeitura(f"linha {linha}: campo '{campo}' tem fração de centavo")
    elif isinstance(valor, str):
        texto = valor.strip().replace("R$", "").strip()
        if len(texto) > 25:  # teto real tem 14 caracteres; acima é lixo/ataque
            raise ErroLeitura(f"linha {linha}: campo '{campo}' é grande demais para ser real")
        if texto.startswith(("=", "+", "-", "@")):
            raise ErroLeitura(
                f"linha {linha}: campo '{campo}' parece fórmula de planilha, não valor"
            )
        if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d{1,2})?", texto):
            texto = texto.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"\d+(,\d{1,2})?", texto):
            texto = texto.replace(",", ".")
        elif not re.fullmatch(r"\d+(\.\d{1,2})?", texto):
            raise ErroLeitura(f"linha {linha}: campo '{campo}' não é um valor válido: {valor!r}")
        inteiro, _, fracao = texto.partition(".")
        centavos = int(inteiro) * 100 + int((fracao + "00")[:2])
    else:
        raise ErroLeitura(f"linha {linha}: campo '{campo}' não é um valor válido")
    if centavos <= 0:
        raise ErroLeitura(f"linha {linha}: campo '{campo}' precisa ser maior que zero")
    if centavos > VALOR_MAXIMO_CENTAVOS:
        raise ErroLeitura(f"linha {linha}: campo '{campo}' é grande demais para ser real")
    return centavos


def _data(valor: object, campo: str, linha: int) -> date:
    texto = _texto(valor, campo, linha)
    for formato in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            from datetime import datetime

            return datetime.strptime(texto, formato).date()  # noqa: DTZ007 - data civil
        except ValueError:
            continue
    raise ErroLeitura(f"linha {linha}: campo '{campo}' não é data válida (use AAAA-MM-DD)")


def _booleano(valor: object, campo: str, linha: int) -> bool:
    if isinstance(valor, bool):
        return valor
    texto = _texto(valor, campo, linha).lower()
    if texto in ("", "nao", "não", "false", "0"):
        return False
    if texto in ("sim", "true", "1"):
        return True
    raise ErroLeitura(f"linha {linha}: campo '{campo}' deve ser sim ou não")


def _sem_duplicadas(pares: list[tuple[str, object]]) -> dict:
    resultado: dict = {}
    for chave, valor in pares:
        if chave in resultado:
            raise ErroLeitura(f"JSON com campo repetido: '{chave}'")
        resultado[chave] = valor
    return resultado


def _linhas(caminho: Path) -> list[dict]:
    # Teto conferido ANTES de carregar: stat primeiro e leitura limitada a
    # teto+1 bytes — arquivo hostil gigante não estoura a memória.
    if caminho.stat().st_size > TAMANHO_MAXIMO_BYTES:
        raise ErroLeitura(f"arquivo passa de {TAMANHO_MAXIMO_BYTES // 1_000_000} MB")
    with caminho.open("rb") as arquivo:
        bruto = arquivo.read(TAMANHO_MAXIMO_BYTES + 1)
    if len(bruto) > TAMANHO_MAXIMO_BYTES:
        raise ErroLeitura(f"arquivo passa de {TAMANHO_MAXIMO_BYTES // 1_000_000} MB")
    try:
        texto = bruto.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ErroLeitura("arquivo não está em UTF-8") from exc
    if caminho.suffix.lower() == ".json":
        try:
            dados = json.loads(texto, object_pairs_hook=_sem_duplicadas)
        except ErroLeitura:
            raise
        except (json.JSONDecodeError, RecursionError) as exc:
            raise ErroLeitura(f"JSON inválido: {exc}") from exc
        if isinstance(dados, dict):
            dados = dados.get("registros", dados.get("transacoes", dados.get("pedidos")))
        if not isinstance(dados, list) or not all(isinstance(d, dict) for d in dados):
            raise ErroLeitura("JSON deve ser uma lista de objetos")
        linhas = dados
    elif caminho.suffix.lower() == ".csv":
        primeira = texto.splitlines()[0] if texto.splitlines() else ""
        delimitador = ";" if primeira.count(";") >= primeira.count(",") else ","
        leitor = csv.DictReader(io.StringIO(texto), delimiter=delimitador)
        if not leitor.fieldnames:
            raise ErroLeitura("CSV sem cabeçalho")
        linhas = []
        try:
            for registro in leitor:
                if None in registro:
                    raise ErroLeitura("CSV com coluna a mais em alguma linha")
                linhas.append({k.strip(): v for k, v in registro.items()})
        except csv.Error as exc:  # NUL, campo gigante etc.: erro tratado, nunca cru
            raise ErroLeitura(f"CSV inválido: {exc}") from exc
    else:
        raise ErroLeitura("formato não aceito: use .csv ou .json")
    if len(linhas) > LINHAS_MAXIMAS:
        raise ErroLeitura(f"arquivo passa de {LINHAS_MAXIMAS} linhas")
    if not linhas:
        raise ErroLeitura("arquivo vazio: nenhum registro")
    return linhas


def _validar_esquema(linha: dict, permitidos: set, obrigatorios: set, numero: int) -> None:
    desconhecidos = set(linha) - permitidos
    if desconhecidos:
        raise ErroLeitura(
            f"linha {numero}: campo desconhecido {sorted(desconhecidos)} "
            f"(permitidos: {sorted(permitidos)})"
        )
    faltando = {
        c for c in obrigatorios if linha.get(c) is None or not str(linha.get(c, "")).strip()
    }
    if faltando:
        raise ErroLeitura(f"linha {numero}: faltando campo obrigatório {sorted(faltando)}")


def ler_transacoes(caminho: Path) -> list[Transacao]:
    transacoes: list[Transacao] = []
    vistos: set[str] = set()
    for numero, linha in enumerate(_linhas(caminho), start=2):
        _validar_esquema(linha, CAMPOS_TRANSACAO, OBRIGATORIOS_TRANSACAO, numero)
        ident = _texto(linha["id"], "id", numero)
        if ident in vistos:
            raise ErroLeitura(f"linha {numero}: id de transação repetido '{ident}'")
        vistos.add(ident)
        ja = linha.get("ja_devolvido")
        transacoes.append(
            Transacao(
                id=ident,
                data=_data(linha["data"], "data", numero),
                valor_centavos=parse_valor_centavos(linha["valor"], "valor", numero),
                chave_origem=normalizar_chave(
                    _texto(linha["chave_origem"], "chave_origem", numero)
                ),
                nome_pagador=_texto(linha.get("nome_pagador"), "nome_pagador", numero),
                end_to_end_id=_texto(linha.get("end_to_end_id"), "end_to_end_id", numero),
                ja_devolvido_centavos=(
                    parse_valor_centavos(ja, "ja_devolvido", numero)
                    if str(ja or "").strip() not in ("", "0", "0,00", "0.00")
                    else 0
                ),
                contestada_med=_booleano(linha.get("contestada_med"), "contestada_med", numero),
            )
        )
    return transacoes


def ler_pedidos(caminho: Path) -> list[PedidoDevolucao]:
    pedidos: list[PedidoDevolucao] = []
    vistos: set[str] = set()
    for numero, linha in enumerate(_linhas(caminho), start=2):
        _validar_esquema(linha, CAMPOS_PEDIDO, OBRIGATORIOS_PEDIDO, numero)
        ident = _texto(linha["id"], "id", numero)
        if ident in vistos:
            raise ErroLeitura(f"linha {numero}: id de pedido repetido '{ident}'")
        vistos.add(ident)
        valor_original = linha.get("valor_original")
        data_original = linha.get("data_original")
        pedidos.append(
            PedidoDevolucao(
                id=ident,
                transacao_id=_texto(linha.get("transacao_id"), "transacao_id", numero),
                valor_centavos=parse_valor_centavos(linha["valor"], "valor", numero),
                chave_destino_pedida=normalizar_chave(
                    _texto(linha["chave_destino_pedida"], "chave_destino_pedida", numero)
                ),
                data_pedido=_data(linha["data_pedido"], "data_pedido", numero),
                nome_solicitante=_texto(linha.get("nome_solicitante"), "nome_solicitante", numero),
                canal=_texto(linha.get("canal"), "canal", numero),
                motivo=_texto(linha.get("motivo"), "motivo", numero),
                valor_original_centavos=(
                    parse_valor_centavos(valor_original, "valor_original", numero)
                    if str(valor_original or "").strip()
                    else 0
                ),
                data_original=(
                    _data(data_original, "data_original", numero)
                    if str(data_original or "").strip()
                    else None
                ),
            )
        )
    return pedidos

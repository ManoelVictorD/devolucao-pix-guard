"""Trilha de auditoria só de acréscimo, encadeada por hash.

Cada análise vira uma linha JSON no fim do arquivo, carregando o hash da
linha anterior. Adulterar, apagar ou reordenar qualquer registro quebra a
cadeia e a verificação aponta onde. É a prova que o lojista apresenta ao
banco se a contestação (MED) aparecer depois: o que foi pedido, o que foi
decidido, quando — sem guardar a chave Pix inteira de ninguém (só hash PBKDF2 com sal
aleatório por registro — SHA-256 sem sal seria reversível por dicionário
em chave de baixa entropia como CPF/telefone).
"""

from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import threading
from datetime import UTC, datetime
from pathlib import Path

from .modelos import ResultadoPedido, hash_chave

GENESIS = "0" * 64
_LOCK_PROCESSO = threading.Lock()


@contextlib.contextmanager
def _trava(caminho: Path):
    """Trava exclusiva da trilha (threads + processos) durante ler+anexar.

    Sem ela, dois processos simultâneos leem o mesmo fim de cadeia, geram
    ``seq`` duplicado/fork de hash e a verificação passa a acusar
    adulteração onde houve só corrida. A trava é um arquivo ``.lock``
    irmão, com flock exclusivo mantido do início da verificação até o
    fsync do acréscimo (e do diretório).
    """
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK_PROCESSO:
        fd = os.open(caminho.with_suffix(caminho.suffix + ".lock"), os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)
            os.close(fd)


def _fsync_diretorio(caminho: Path) -> None:
    fd = os.open(caminho.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


TAMANHO_MAXIMO_AUDITORIA = 50_000_000


class ErroAuditoria(ValueError):
    """Trilha inválida ou adulterada, com o ponto exato da quebra."""


def _hash_registro(registro: dict) -> str:
    canonico = json.dumps(
        {k: v for k, v in registro.items() if k != "hash"},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(canonico.encode("utf-8")).hexdigest()


def _ler_linhas(caminho: Path) -> list[dict]:
    if not caminho.exists():
        return []
    if caminho.stat().st_size > TAMANHO_MAXIMO_AUDITORIA:
        raise ErroAuditoria("arquivo de auditoria grande demais")
    registros = []
    for numero, linha in enumerate(caminho.read_text(encoding="utf-8").splitlines(), start=1):
        if not linha.strip():
            continue
        try:
            registro = json.loads(linha)
        except json.JSONDecodeError as exc:
            raise ErroAuditoria(f"linha {numero}: JSON inválido") from exc
        if not isinstance(registro, dict):
            raise ErroAuditoria(f"linha {numero}: registro não é objeto")
        registros.append(registro)
    return registros


def verificar(caminho: Path) -> int:
    """Verifica a cadeia inteira. Devolve quantos registros; levanta se quebrar."""
    registros = _ler_linhas(caminho)
    anterior = GENESIS
    for posicao, registro in enumerate(registros, start=1):
        if registro.get("seq") != posicao:
            raise ErroAuditoria(
                f"registro {posicao}: sequência quebrada (seq={registro.get('seq')!r})"
            )
        if registro.get("hash_anterior") != anterior:
            raise ErroAuditoria(f"registro {posicao}: hash_anterior não casa com o anterior")
        if registro.get("hash") != _hash_registro(registro):
            raise ErroAuditoria(f"registro {posicao}: conteúdo adulterado (hash não confere)")
        anterior = registro["hash"]
    return len(registros)


def devolucoes_registradas(caminho: Path) -> dict[str, int]:
    """Centavos já devolvidos por transação, segundo a trilha verificada."""
    verificar(caminho)
    totais: dict[str, int] = {}
    for registro in _ler_linhas(caminho):
        if registro.get("evento") == "devolucao_registrada" and registro.get("transacao_id"):
            totais[registro["transacao_id"]] = totais.get(registro["transacao_id"], 0) + int(
                registro["valor_centavos"]
            )
    return totais


def registrar(
    caminho: Path,
    resultados: list[ResultadoPedido],
    agora: datetime | None = None,
) -> list[dict]:
    """Acrescenta um registro por resultado, sem tocar nos anteriores."""
    with _trava(caminho):
        return _registrar_travado(caminho, resultados, agora)


def _registrar_travado(
    caminho: Path,
    resultados: list[ResultadoPedido],
    agora: datetime | None = None,
) -> list[dict]:
    verificar(caminho)  # nunca acrescentar em cima de cadeia quebrada
    existentes = _ler_linhas(caminho)
    seq = len(existentes)
    anterior = existentes[-1]["hash"] if existentes else GENESIS
    momento = (agora or datetime.now(UTC)).isoformat()
    novos: list[dict] = []
    for resultado in resultados:
        seq += 1
        registro: dict[str, object] = {
            "seq": seq,
            "registrado_em": momento,
            "evento": ("devolucao_bloqueada" if resultado.bloqueado else "devolucao_liberada"),
            "pedido_id": resultado.pedido.id,
            "transacao_id": resultado.transacao.id if resultado.transacao else "",
            "valor_centavos": resultado.pedido.valor_centavos,
            "veredito": resultado.veredito.value,
            "achados": [a.codigo for a in resultado.achados],
            "hash_chave_pedida": hash_chave(resultado.pedido.chave_destino_pedida),
            "hash_chave_origem": (
                hash_chave(resultado.transacao.chave_origem) if resultado.transacao else ""
            ),
            "hash_anterior": anterior,
        }
        registro["hash"] = _hash_registro(registro)
        anterior = registro["hash"]
        novos.append(registro)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", encoding="utf-8") as arquivo:
        for registro in novos:
            arquivo.write(json.dumps(registro, ensure_ascii=False, sort_keys=True) + "\n")
        arquivo.flush()
        os.fsync(arquivo.fileno())
    _fsync_diretorio(caminho)
    return novos


def registrar_devolucao_feita(
    caminho: Path,
    transacao_id: str,
    valor_centavos: int,
    agora: datetime | None = None,
) -> dict:
    """Registra que a devolução pela transação foi feita no banco.

    É este registro que faz a próxima análise enxergar o valor já devolvido
    e bloquear a duplicada, mesmo que o extrato importado esteja velho.
    """
    with _trava(caminho):
        return _registrar_devolucao_travado(caminho, transacao_id, valor_centavos, agora)


def _registrar_devolucao_travado(
    caminho: Path,
    transacao_id: str,
    valor_centavos: int,
    agora: datetime | None = None,
) -> dict:
    verificar(caminho)
    existentes = _ler_linhas(caminho)
    registro: dict[str, object] = {
        "seq": len(existentes) + 1,
        "registrado_em": (agora or datetime.now(UTC)).isoformat(),
        "evento": "devolucao_registrada",
        "pedido_id": "",
        "transacao_id": transacao_id,
        "valor_centavos": valor_centavos,
        "veredito": "",
        "achados": [],
        "hash_chave_pedida": "",
        "hash_chave_origem": "",
        "hash_anterior": existentes[-1]["hash"] if existentes else GENESIS,
    }
    registro["hash"] = _hash_registro(registro)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("a", encoding="utf-8") as arquivo:
        arquivo.write(json.dumps(registro, ensure_ascii=False, sort_keys=True) + "\n")
        arquivo.flush()
        os.fsync(arquivo.fileno())
    _fsync_diretorio(caminho)
    return registro

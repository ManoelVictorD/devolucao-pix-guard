"""Regressões da auditoria quíntupla de 16/12/2026 (frente D)."""

import hashlib
import multiprocessing
from datetime import date
from pathlib import Path

import pytest

from devolucao_pix_guard.auditoria import registrar_devolucao_feita, verificar
from devolucao_pix_guard.leitura import ErroLeitura, ler_transacoes
from devolucao_pix_guard.modelos import (
    PedidoDevolucao,
    Transacao,
    hash_chave,
    normalizar_chave,
    verificar_hash_chave,
)
from devolucao_pix_guard.regras import analisar_pedido


def test_hash_chave_salgado_nao_reversivel_por_dicionario():
    chave = "00900000002"
    h1, h2 = hash_chave(chave), hash_chave(chave)
    assert h1 != h2  # sal aleatório por registro: sem comparabilidade
    assert h1.startswith("pbkdf2-sha256$600000$")
    assert h1 != hashlib.sha256(chave.encode()).hexdigest()
    assert verificar_hash_chave(chave, h1)
    assert not verificar_hash_chave("00900000003", h1)
    assert not verificar_hash_chave(chave, "lixo")


def _registrar(caminho: str, n: int) -> None:
    for i in range(n):
        registrar_devolucao_feita(Path(caminho), f"TX-{i}", 100)


def test_trilha_concorrente_sem_fork_de_seq(tmp_path):
    trilha = tmp_path / "trilha.jsonl"
    processos = [
        multiprocessing.Process(target=_registrar, args=(str(trilha), 5)) for _ in range(4)
    ]
    for p in processos:
        p.start()
    for p in processos:
        p.join(60)
        assert p.exitcode == 0
    assert verificar(trilha) == 20


def test_leitura_teto_antes_de_carregar(tmp_path):
    grande = tmp_path / "grande.csv"
    with grande.open("wb") as f:
        f.truncate(3_000_000)  # esparso: stat reprova sem ler o conteúdo
    with pytest.raises(ErroLeitura, match="passa de 2 MB"):
        ler_transacoes(grande)


def test_chave_11_digitos_tipo_ambiguo_sinalizado():
    chave = normalizar_chave("00900000002")  # pode ser CPF ou telefone
    transacao = Transacao(
        id="TX-1", data=date(2026, 12, 15), valor_centavos=1000, chave_origem=chave
    )
    pedido = PedidoDevolucao(
        id="P-1",
        transacao_id="TX-1",
        valor_centavos=1000,
        chave_destino_pedida=chave,
        data_pedido=date(2026, 12, 16),
    )
    resultado = analisar_pedido(pedido, [transacao], date(2026, 12, 16))
    assert "tipo-chave-ambiguo" in [a.codigo for a in resultado.achados]

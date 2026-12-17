"""Testes antecipatórios (A109/F92, fechamento 17/12/2026).

- metamórfico: trocar só a chave de destino (mesma transação/valor) nunca
  transforma um bloqueio em liberação — a regra da chave é monotônica.
- combinatorial: matriz chave (igual/diferente) × valor (igual/maior) ×
  transação (existe/inexiste) tem veredito determinístico e seguro:
  só o canto legítimo devolve.
"""

from datetime import date

from devolucao_pix_guard.modelos import PedidoDevolucao, Transacao, Veredito, normalizar_chave
from devolucao_pix_guard.regras import analisar_pedido

HOJE = date(2026, 12, 17)
ORIGEM = normalizar_chave("cliente@exemplo.invalid")
OUTRA = normalizar_chave("outra@exemplo.invalid")


def _tx():
    return Transacao(
        id="TX-1",
        data=date(2026, 12, 16),
        valor_centavos=10000,
        chave_origem=ORIGEM,
        nome_pagador="Cliente Sintético",
    )


def _pedido(chave=ORIGEM, valor=10000, tx_id="TX-1"):
    return PedidoDevolucao(
        id="PED-1",
        transacao_id=tx_id,
        valor_centavos=valor,
        chave_destino_pedida=chave,
        data_pedido=HOJE,
        nome_solicitante="Cliente Sintético",
    )


def test_metamorfico_chave_diferente_nunca_libera():
    legitimo = analisar_pedido(_pedido(), [_tx()], HOJE)
    golpe = analisar_pedido(_pedido(chave=OUTRA), [_tx()], HOJE)
    assert legitimo.veredito is Veredito.DEVOLVER_PELA_TRANSACAO
    assert golpe.veredito is not Veredito.DEVOLVER_PELA_TRANSACAO


def test_combinatorial_matriz_de_vereditos():
    casos = [
        (_pedido(), Veredito.DEVOLVER_PELA_TRANSACAO),
        (_pedido(chave=OUTRA), None),
        (_pedido(valor=10001), None),
        (_pedido(tx_id="TX-X"), Veredito.BLOQUEAR_SEM_TRANSACAO),
        (_pedido(chave=OUTRA, valor=99999, tx_id="TX-X"), None),
    ]
    for pedido, esperado in casos:
        resultado = analisar_pedido(pedido, [_tx()], HOJE)
        if esperado is not None:
            assert resultado.veredito is esperado
        else:
            assert resultado.veredito is not Veredito.DEVOLVER_PELA_TRANSACAO

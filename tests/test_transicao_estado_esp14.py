"""ESP-14 (ISTQB 4.2.4): o veredito como máquina de estados do pedido.

Estados: devolver pela transação, atenção e os cinco bloqueios. O mesmo
pedido atravessa estados conforme a chave pedida, o valor, a existência
da transação e o quanto já foi devolvido mudam. Cobertura: 7 de 7
transições do modelo (liberar, bloquear por chave, por valor, sem
transação, por duplicada, por contestada e a tentativa inválida de
repetir a devolução depois do total devolvido).
"""

from datetime import date

from devolucao_pix_guard.modelos import (
    PedidoDevolucao,
    Transacao,
    Veredito,
    normalizar_chave,
)
from devolucao_pix_guard.regras import analisar_pedido

HOJE = date(2026, 12, 26)
CHAVE = normalizar_chave("cliente@exemplo.invalid")
OUTRA = normalizar_chave("golpista@exemplo.invalid")


def transacao(**kw):
    base = dict(
        id="TX-ESP14",
        data=date(2026, 12, 20),
        valor_centavos=10000,
        chave_origem=CHAVE,
        nome_pagador="Cliente Sintético",
    )
    base.update(kw)
    return Transacao(**base)


def pedido(**kw):
    base = dict(
        id="PED-ESP14",
        transacao_id="TX-ESP14",
        valor_centavos=10000,
        chave_destino_pedida=CHAVE,
        data_pedido=HOJE,
        nome_solicitante="Cliente Sintético",
    )
    base.update(kw)
    return PedidoDevolucao(**base)


def test_pedido_atravessa_os_estados_de_bloqueio():
    assert analisar_pedido(pedido(), [transacao()], HOJE).veredito is (
        Veredito.DEVOLVER_PELA_TRANSACAO
    )
    golpe = pedido(chave_destino_pedida=OUTRA, motivo="devolve urgente nessa outra chave")
    assert analisar_pedido(golpe, [transacao()], HOJE).veredito is (
        Veredito.BLOQUEAR_CHAVE_DIFERENTE
    )
    maior = pedido(valor_centavos=10001)
    assert analisar_pedido(maior, [transacao()], HOJE).veredito is (Veredito.BLOQUEAR_VALOR_MAIOR)
    orfao = pedido(transacao_id="TX-QUE-NAO-EXISTE")
    assert analisar_pedido(orfao, [transacao()], HOJE).veredito is (Veredito.BLOQUEAR_SEM_TRANSACAO)
    contestada = transacao(contestada_med=True)
    assert analisar_pedido(pedido(), [contestada], HOJE).veredito is (Veredito.BLOQUEAR_CONTESTADA)


def test_depois_do_total_devolvido_repetir_e_transicao_invalida():
    parcial = transacao(ja_devolvido_centavos=4000)
    restante = pedido(valor_centavos=6000)
    assert analisar_pedido(restante, [parcial], HOJE).veredito is (Veredito.DEVOLVER_PELA_TRANSACAO)
    total = transacao(ja_devolvido_centavos=10000)
    repetido = analisar_pedido(pedido(), [total], HOJE)
    assert repetido.veredito is Veredito.BLOQUEAR_DUPLICADA
    assert repetido.bloqueado

"""Regras de bloqueio: o golpe e os vizinhos dele. Dados sintéticos."""

from datetime import date

import pytest

from devolucao_pix_guard.exemplos import (
    HOJE_EXEMPLO,
    cenario_duplicada_e_med,
    cenario_golpe,
    cenario_legitimo,
)
from devolucao_pix_guard.modelos import (
    PedidoDevolucao,
    Transacao,
    Veredito,
    formatar_reais,
    mascarar_chave,
    normalizar_chave,
    tipo_chave,
)
from devolucao_pix_guard.regras import analisar, analisar_pedido, casar_transacao

HOJE = date(2026, 12, 16)


def transacao(**kw):
    base = dict(
        id="TX-1",
        data=date(2026, 12, 15),
        valor_centavos=10000,
        chave_origem=normalizar_chave("cliente@exemplo.invalid"),
        nome_pagador="Cliente Sintético",
    )
    base.update(kw)
    return Transacao(**base)


def pedido(**kw):
    base = dict(
        id="PED-1",
        transacao_id="TX-1",
        valor_centavos=10000,
        chave_destino_pedida=normalizar_chave("cliente@exemplo.invalid"),
        data_pedido=HOJE,
        nome_solicitante="Cliente Sintético",
    )
    base.update(kw)
    return PedidoDevolucao(**base)


@pytest.mark.parametrize(
    "a,b",
    [
        ("Cliente@Exemplo.INVALID", "cliente@exemplo.invalid"),
        ("+55 00 90000-0002", "00900000002"),
        ("(00) 90000-0002", "00 90000 0002"),
        ("000.000.000-00", "00000000000"),
        ("  cliente@exemplo.invalid  ", "cliente@exemplo.invalid"),
    ],
)
def test_normalizar_chave_equivalentes(a, b):
    assert normalizar_chave(a) == normalizar_chave(b)


def test_chave_parecida_nao_e_igual():
    assert normalizar_chave("cliente@exemplo.invalid") != normalizar_chave(
        "cliente1@exemplo.invalid"
    )


def test_tipo_e_mascara():
    assert tipo_chave("cliente@exemplo.invalid") == "e-mail"
    assert tipo_chave("00900000002") == "telefone"
    assert mascarar_chave("cliente@exemplo.invalid") == "c***@exemplo.invalid"
    assert "90000" not in mascarar_chave("00900000002")


def test_formatar_reais():
    assert formatar_reais(45990) == "R$ 459,90"
    assert formatar_reais(123456789) == "R$ 1.234.567,89"
    assert formatar_reais(5) == "R$ 0,05"


def test_golpe_chave_diferente_bloqueia_e_explica():
    resultado = analisar_pedido(
        pedido(
            chave_destino_pedida=normalizar_chave("+55 00 90000-9999"),
            motivo="foi engano, devolve urgente nessa outra chave",
        ),
        [transacao()],
        HOJE,
    )
    assert resultado.veredito is Veredito.BLOQUEAR_CHAVE_DIFERENTE
    assert resultado.bloqueado
    texto = " ".join(a.explicacao for a in resultado.achados)
    assert "devolução em dobro" in texto and "MED" in texto
    assert any("Não devolva para a chave pedida" in passo for passo in resultado.guia)


def test_chave_igual_libera_pela_transacao():
    resultado = analisar_pedido(pedido(), [transacao()], HOJE)
    assert resultado.veredito is Veredito.DEVOLVER_PELA_TRANSACAO
    assert any("função 'Devolver'" in passo for passo in resultado.guia)


def test_sem_transacao_bloqueia():
    resultado = analisar_pedido(pedido(transacao_id="TX-X"), [transacao()], HOJE)
    assert resultado.veredito is Veredito.BLOQUEAR_SEM_TRANSACAO


def test_casamento_por_valor_e_data_unico():
    p = pedido(transacao_id="", valor_original_centavos=10000, data_original=date(2026, 12, 15))
    achada, como = casar_transacao(p, [transacao()])
    assert achada is not None and "valor e data" in como


def test_casamento_ambiguo_bloqueia():
    p = pedido(transacao_id="", valor_original_centavos=10000, data_original=date(2026, 12, 15))
    resultado = analisar_pedido(p, [transacao(), transacao(id="TX-2")], HOJE)
    assert resultado.veredito is Veredito.BLOQUEAR_SEM_TRANSACAO


def test_casamento_por_end_to_end():
    t = transacao(end_to_end_id="E0000000020261215ABC")
    achada, _ = casar_transacao(pedido(transacao_id="E0000000020261215ABC"), [t])
    assert achada is t


def test_valor_maior_bloqueia():
    resultado = analisar_pedido(pedido(valor_centavos=10001), [transacao()], HOJE)
    assert resultado.veredito is Veredito.BLOQUEAR_VALOR_MAIOR


def test_duplicada_total_bloqueia():
    resultado = analisar_pedido(pedido(), [transacao(ja_devolvido_centavos=10000)], HOJE)
    assert resultado.veredito is Veredito.BLOQUEAR_DUPLICADA


def test_parcial_depois_do_restante_bloqueia():
    resultado = analisar_pedido(
        pedido(valor_centavos=6000), [transacao(ja_devolvido_centavos=5000)], HOJE
    )
    assert resultado.veredito is Veredito.BLOQUEAR_VALOR_MAIOR


def test_contestada_med_bloqueia_antes_de_tudo():
    resultado = analisar_pedido(
        pedido(chave_destino_pedida=normalizar_chave("outra@exemplo.invalid")),
        [transacao(contestada_med=True)],
        HOJE,
    )
    assert resultado.veredito is Veredito.BLOQUEAR_CONTESTADA


def test_nome_diferente_gera_atencao():
    resultado = analisar_pedido(pedido(nome_solicitante="Outra Pessoa"), [transacao()], HOJE)
    assert resultado.veredito is Veredito.ATENCAO
    assert not resultado.bloqueado


def test_nome_com_acento_equivale():
    resultado = analisar_pedido(pedido(nome_solicitante="cliente sintetico"), [transacao()], HOJE)
    assert resultado.veredito is Veredito.DEVOLVER_PELA_TRANSACAO


def test_compra_antiga_gera_atencao():
    resultado = analisar_pedido(pedido(), [transacao(data=date(2026, 1, 1))], HOJE)
    assert resultado.veredito is Veredito.ATENCAO


def test_devolucao_parcial_informa_restante():
    resultado = analisar_pedido(pedido(valor_centavos=4000), [transacao()], HOJE)
    assert resultado.veredito is Veredito.DEVOLVER_PELA_TRANSACAO
    assert any(a.codigo == "parcial" for a in resultado.achados)


def test_lote_acumula_e_segundo_pedido_estoura():
    pedidos = [pedido(id="P1", valor_centavos=7000), pedido(id="P2", valor_centavos=7000)]
    resultados = analisar(pedidos, [transacao()], HOJE)
    assert not resultados[0].bloqueado
    assert resultados[1].veredito is Veredito.BLOQUEAR_VALOR_MAIOR


def test_auditoria_anterior_conta_como_devolvido():
    resultado = analisar_pedido(pedido(), [transacao()], HOJE, {"TX-1": 10000})
    assert resultado.veredito is Veredito.BLOQUEAR_DUPLICADA


def test_pressao_sem_divergencia_nao_bloqueia_mas_avisa():
    resultado = analisar_pedido(pedido(motivo="urgente por favor"), [transacao()], HOJE)
    assert not resultado.bloqueado
    assert any(a.codigo == "pressao" for a in resultado.achados)


@pytest.mark.parametrize(
    "fabrica,esperados",
    [
        (cenario_golpe, [Veredito.BLOQUEAR_CHAVE_DIFERENTE, Veredito.DEVOLVER_PELA_TRANSACAO]),
        (
            cenario_duplicada_e_med,
            [
                Veredito.BLOQUEAR_DUPLICADA,
                Veredito.BLOQUEAR_CONTESTADA,
                Veredito.BLOQUEAR_VALOR_MAIOR,
            ],
        ),
        (cenario_legitimo, [Veredito.DEVOLVER_PELA_TRANSACAO, Veredito.BLOQUEAR_SEM_TRANSACAO]),
    ],
)
def test_cenarios(fabrica, esperados):
    transacoes, pedidos = fabrica()
    resultados = analisar(pedidos, transacoes, HOJE_EXEMPLO)
    assert [r.veredito for r in resultados] == esperados

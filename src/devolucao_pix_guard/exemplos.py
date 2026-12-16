"""Cenários de exemplo — TODOS sintéticos, nenhum dado real.

Nomes, chaves e valores foram inventados para demonstração e teste.
Chaves de telefone usam DDD 00 e e-mails usam o domínio reservado
exemplo.invalid, que não existe e não recebe nada.
"""

from __future__ import annotations

from datetime import date

from .modelos import PedidoDevolucao, Transacao, normalizar_chave

HOJE_EXEMPLO = date(2026, 12, 16)


def _t(**kwargs) -> Transacao:
    kwargs["chave_origem"] = normalizar_chave(kwargs["chave_origem"])
    return Transacao(**kwargs)


def _p(**kwargs) -> PedidoDevolucao:
    kwargs["chave_destino_pedida"] = normalizar_chave(kwargs["chave_destino_pedida"])
    return PedidoDevolucao(**kwargs)


def cenario_golpe() -> tuple[list[Transacao], list[PedidoDevolucao]]:
    """O roteiro clássico: pagou, diz que foi engano, pede outra chave."""
    transacoes = [
        _t(
            id="TX-1001",
            data=date(2026, 12, 15),
            valor_centavos=45990,
            chave_origem="cliente.sintetico@exemplo.invalid",
            nome_pagador="Cliente Sintético Um",
            end_to_end_id="E0000000020261215TX1001",
        ),
        _t(
            id="TX-1002",
            data=date(2026, 12, 15),
            valor_centavos=12900,
            chave_origem="+55 00 90000-0002",
            nome_pagador="Cliente Sintética Dois",
        ),
    ]
    pedidos = [
        _p(
            id="PED-1",
            transacao_id="TX-1001",
            valor_centavos=45990,
            chave_destino_pedida="+55 00 90000-9999",
            data_pedido=date(2026, 12, 16),
            nome_solicitante="Cliente Sintético Um",
            canal="WhatsApp",
            motivo="paguei errado, foi engano, devolve urgente nessa outra chave, "
            "minha conta foi bloqueada",
        ),
        _p(
            id="PED-2",
            transacao_id="TX-1002",
            valor_centavos=12900,
            chave_destino_pedida="00 90000-0002",
            data_pedido=date(2026, 12, 16),
            nome_solicitante="Cliente Sintética Dois",
            canal="balcão",
            motivo="produto com defeito, quero devolver",
        ),
    ]
    return transacoes, pedidos


def cenario_duplicada_e_med() -> tuple[list[Transacao], list[PedidoDevolucao]]:
    """Já devolvido, contestado e valor maior: os três bloqueios vizinhos."""
    transacoes = [
        _t(
            id="TX-2001",
            data=date(2026, 12, 10),
            valor_centavos=30000,
            chave_origem="compradora.sintetica@exemplo.invalid",
            nome_pagador="Compradora Sintética",
            ja_devolvido_centavos=30000,
        ),
        _t(
            id="TX-2002",
            data=date(2026, 12, 11),
            valor_centavos=89900,
            chave_origem="+55 00 90000-0003",
            nome_pagador="Comprador Sintético",
            contestada_med=True,
        ),
        _t(
            id="TX-2003",
            data=date(2026, 12, 12),
            valor_centavos=5000,
            chave_origem="terceira.sintetica@exemplo.invalid",
            nome_pagador="Terceira Sintética",
        ),
    ]
    pedidos = [
        _p(
            id="PED-3",
            transacao_id="TX-2001",
            valor_centavos=30000,
            chave_destino_pedida="compradora.sintetica@exemplo.invalid",
            data_pedido=date(2026, 12, 16),
            nome_solicitante="Compradora Sintética",
            canal="WhatsApp",
            motivo="ainda não recebi a devolução",
        ),
        _p(
            id="PED-4",
            transacao_id="TX-2002",
            valor_centavos=89900,
            chave_destino_pedida="+55 00 90000-0003",
            data_pedido=date(2026, 12, 16),
            nome_solicitante="Comprador Sintético",
            canal="e-mail",
            motivo="quero meu dinheiro de volta",
        ),
        _p(
            id="PED-5",
            transacao_id="TX-2003",
            valor_centavos=7500,
            chave_destino_pedida="terceira.sintetica@exemplo.invalid",
            data_pedido=date(2026, 12, 16),
            nome_solicitante="Terceira Sintética",
            canal="WhatsApp",
            motivo="devolve com o frete junto",
        ),
    ]
    return transacoes, pedidos


def cenario_legitimo() -> tuple[list[Transacao], list[PedidoDevolucao]]:
    """Devolução parcial legítima e pedido sem transação localizada."""
    transacoes = [
        _t(
            id="TX-3001",
            data=date(2026, 12, 14),
            valor_centavos=20000,
            chave_origem="cliente.sintetico@exemplo.invalid",
            nome_pagador="Cliente Sintético Um",
        ),
    ]
    pedidos = [
        _p(
            id="PED-6",
            transacao_id="",
            valor_centavos=8000,
            chave_destino_pedida="cliente.sintetico@exemplo.invalid",
            data_pedido=date(2026, 12, 16),
            nome_solicitante="Cliente Sintético Um",
            canal="balcão",
            motivo="troca de um item da compra",
            valor_original_centavos=20000,
            data_original=date(2026, 12, 14),
        ),
        _p(
            id="PED-7",
            transacao_id="TX-QUE-NAO-EXISTE",
            valor_centavos=10000,
            chave_destino_pedida="+55 00 90000-7777",
            data_pedido=date(2026, 12, 16),
            nome_solicitante="Desconhecido Sintético",
            canal="WhatsApp",
            motivo="devolve o que eu paguei ontem",
        ),
    ]
    return transacoes, pedidos


CENARIOS = {
    "golpe": ("O golpe da devolução em dobro (e um pedido legítimo ao lado)", cenario_golpe),
    "duplicada-e-med": ("Já devolvido, contestado no MED e valor maior", cenario_duplicada_e_med),
    "legitimo": ("Devolução parcial legítima e pedido sem compra localizada", cenario_legitimo),
}

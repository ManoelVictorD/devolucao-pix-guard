"""Regras que travam a devolução errada antes de o dinheiro sair.

O golpe da devolução em dobro: o golpista paga, diz que foi engano, pede a
devolução para OUTRA chave e depois contesta a compra original no MED
(Mecanismo Especial de Devolução do Pix). O lojista devolve duas vezes.
A defesa é uma só e é absoluta: devolução só pela função da própria
transação, que manda o dinheiro de volta para a conta de origem — nunca
para uma chave digitada a pedido de quem chamou no WhatsApp.
"""

from __future__ import annotations

from datetime import date

from .modelos import (
    Achado,
    PedidoDevolucao,
    ResultadoPedido,
    Transacao,
    Veredito,
    formatar_reais,
    mascarar_chave,
    normalizar_nome,
)

# Frases do roteiro do golpe. Não bloqueiam sozinhas (pressa pode ser real),
# mas somadas a qualquer divergência viram o retrato completo.
SINAIS_PRESSAO = (
    "urgente",
    "agora",
    "imediatamente",
    "outra conta",
    "outra chave",
    "conta do meu filho",
    "conta da minha esposa",
    "conta do meu marido",
    "minha conta foi bloqueada",
    "não consigo receber",
    "nao consigo receber",
    "manda nesse pix",
    "devolve nesse",
    "chave nova",
    "troquei de número",
    "troquei de numero",
    "foi engano",
    "paguei errado",
    "valor a mais",
)

GUIA_DEVOLUCAO_PELA_TRANSACAO = (
    "Abra o aplicativo do banco onde o Pix caiu (nunca o link que mandaram).",
    "Entre no extrato e toque na transação original recebida.",
    "Use a função 'Devolver' / 'Devolver Pix' da própria transação.",
    "Confira: o destino é a conta de origem, sem digitar chave nenhuma.",
    "Confirme o valor (total ou parcial) e guarde o comprovante.",
    "Registre a devolução nesta ferramenta para a trilha de auditoria.",
)

ALERTA_MED = (
    "Se depois aparecer uma contestação (MED) sobre esta mesma compra, "
    "não devolva de novo: responda ao banco com o comprovante da devolução "
    "pela transação e esta trilha de auditoria. Quem devolveu pela função "
    "da transação não paga duas vezes; quem devolveu para chave digitada, "
    "geralmente paga. Prazo de referência do MED: a contestação pode ser "
    "pedida em até 80 dias da transação — confirme sempre no seu banco."
)


def casar_transacao(
    pedido: PedidoDevolucao, transacoes: list[Transacao]
) -> tuple[Transacao | None, str]:
    """Casa o pedido com a transação original. Devolve (transação, como)."""
    if pedido.transacao_id:
        for transacao in transacoes:
            if transacao.id == pedido.transacao_id or (
                transacao.end_to_end_id and transacao.end_to_end_id == pedido.transacao_id
            ):
                return transacao, "pelo identificador informado"
        return None, "identificador não encontrado no extrato"
    candidatas = [
        t
        for t in transacoes
        if pedido.valor_original_centavos
        and t.valor_centavos == pedido.valor_original_centavos
        and (pedido.data_original is None or t.data == pedido.data_original)
    ]
    if len(candidatas) == 1:
        return candidatas[0], "por valor e data (única candidata)"
    if len(candidatas) > 1:
        return None, f"{len(candidatas)} transações com o mesmo valor e data: ambíguo"
    return None, "sem identificador e sem valor/data que casem"


def _sinais_pressao(pedido: PedidoDevolucao) -> list[str]:
    texto = normalizar_nome(f"{pedido.motivo} {pedido.canal}")
    return [s for s in SINAIS_PRESSAO if normalizar_nome(s) in texto]


def analisar_pedido(
    pedido: PedidoDevolucao,
    transacoes: list[Transacao],
    hoje: date,
    devolucoes_anteriores: dict[str, int] | None = None,
) -> ResultadoPedido:
    """Analisa um pedido. `devolucoes_anteriores`: transacao_id -> centavos
    já devolvidos segundo a trilha de auditoria (além do extrato)."""
    achados: list[Achado] = []
    transacao, como = casar_transacao(pedido, transacoes)
    sinais = _sinais_pressao(pedido)

    if transacao is None:
        achados.append(
            Achado(
                "sem-transacao",
                "Não achei a compra original no extrato",
                f"O pedido não casa com nenhuma transação ({como}). Sem a "
                "transação original localizada, não existe devolução segura: "
                "peça o comprovante com data, valor e identificador, e confira "
                "no extrato do banco antes de qualquer devolução.",
                bloqueia=True,
            )
        )
        return ResultadoPedido(
            pedido,
            None,
            Veredito.BLOQUEAR_SEM_TRANSACAO,
            tuple(achados),
            ("Não devolva. Localize primeiro a transação original no extrato.",),
        )

    achados.append(
        Achado(
            "casamento",
            f"Compra original localizada ({como})",
            f"Transação {transacao.id} de {transacao.data.isoformat()}, "
            f"{formatar_reais(transacao.valor_centavos)}, origem "
            f"{mascarar_chave(transacao.chave_origem)}.",
        )
    )

    ja_devolvido = transacao.ja_devolvido_centavos + (
        (devolucoes_anteriores or {}).get(transacao.id, 0)
    )
    restante = transacao.valor_centavos - ja_devolvido

    if transacao.contestada_med:
        achados.append(
            Achado(
                "contestada-med",
                "Esta compra já está contestada (MED)",
                "O banco já está tratando a devolução pelo Mecanismo Especial "
                "de Devolução. Devolver por fora agora é pagar duas vezes: "
                "responda à contestação no banco com seus comprovantes e "
                "aguarde a decisão da instituição.",
                bloqueia=True,
            )
        )
        return ResultadoPedido(
            pedido,
            transacao,
            Veredito.BLOQUEAR_CONTESTADA,
            tuple(achados),
            ("Não devolva por fora. Trate só dentro da contestação no banco.", ALERTA_MED),
        )

    if restante <= 0:
        achados.append(
            Achado(
                "duplicada",
                "Esta compra já foi devolvida por inteiro",
                f"Já constam {formatar_reais(ja_devolvido)} devolvidos de "
                f"{formatar_reais(transacao.valor_centavos)}. Uma nova devolução "
                "seria a segunda pelo mesmo Pix: é exatamente o prejuízo do "
                "golpe da devolução em dobro.",
                bloqueia=True,
            )
        )
        return ResultadoPedido(
            pedido,
            transacao,
            Veredito.BLOQUEAR_DUPLICADA,
            tuple(achados),
            ("Não devolva de novo. Mostre o comprovante da primeira devolução.", ALERTA_MED),
        )

    if pedido.valor_centavos > restante:
        achados.append(
            Achado(
                "valor-maior",
                "Pedido maior que o valor que ainda pode voltar",
                f"Pedem {formatar_reais(pedido.valor_centavos)}, mas da compra de "
                f"{formatar_reais(transacao.valor_centavos)} restam "
                f"{formatar_reais(restante)} devolvíveis. Devolução nunca passa "
                "do valor recebido.",
                bloqueia=True,
            )
        )
        return ResultadoPedido(
            pedido,
            transacao,
            Veredito.BLOQUEAR_VALOR_MAIOR,
            tuple(achados),
            ("Não devolva esse valor. No máximo, o restante pela transação.",),
        )

    if pedido.chave_destino_pedida != transacao.chave_origem:
        explicacao = (
            f"A chave pedida ({mascarar_chave(pedido.chave_destino_pedida)}) NÃO é "
            f"a chave de quem pagou ({mascarar_chave(transacao.chave_origem)}). "
            "Esse é o roteiro do golpe da devolução em dobro: você devolve para "
            "a chave indicada, e depois a compra original ainda pode ser "
            "contestada no MED, tirando o valor de novo da sua conta. "
            "Cliente de verdade recebe de volta na mesma conta de onde pagou, "
            "pela função de devolução da própria transação, sem precisar "
            "informar chave nenhuma."
        )
        if sinais:
            explicacao += (
                " E o pedido ainda traz sinal clássico de pressão/roteiro: "
                + ", ".join(f"'{s}'" for s in sinais)
                + "."
            )
        achados.append(
            Achado(
                "chave-diferente",
                "BLOQUEADO: chave pedida é diferente da origem",
                explicacao,
                bloqueia=True,
            )
        )
        return ResultadoPedido(
            pedido,
            transacao,
            Veredito.BLOQUEAR_CHAVE_DIFERENTE,
            tuple(achados),
            (
                "Não devolva para a chave pedida, em hipótese nenhuma.",
                "Se a devolução for devida, faça só pela função da transação "
                "original (passos abaixo).",
                *GUIA_DEVOLUCAO_PELA_TRANSACAO,
                ALERTA_MED,
            ),
        )

    # Chave igual: caminho legítimo, mas ainda conferimos o resto.
    veredito = Veredito.DEVOLVER_PELA_TRANSACAO
    if (
        pedido.nome_solicitante
        and transacao.nome_pagador
        and normalizar_nome(pedido.nome_solicitante) != normalizar_nome(transacao.nome_pagador)
    ):
        veredito = Veredito.ATENCAO
        achados.append(
            Achado(
                "nome-diferente",
                "Nome de quem pede é diferente do nome de quem pagou",
                f"Pagou '{transacao.nome_pagador}', pede '{pedido.nome_solicitante}'. "
                "A chave é a mesma, então o dinheiro volta para a conta certa, "
                "mas confirme a identidade antes: pode ser outra pessoa usando "
                "o comprovante do cliente.",
            )
        )
    if pedido.valor_centavos < restante:
        achados.append(
            Achado(
                "parcial",
                "Devolução parcial",
                f"Devolvendo {formatar_reais(pedido.valor_centavos)} de "
                f"{formatar_reais(restante)} restantes. O restante continua "
                "devolvível depois, sempre pela transação.",
            )
        )
    idade_dias = (hoje - transacao.data).days
    if idade_dias > 180:
        veredito = Veredito.ATENCAO
        achados.append(
            Achado(
                "antiga",
                "Compra antiga (mais de 180 dias)",
                "A função de devolução da transação pode não estar mais "
                "disponível no banco. Confirme no aplicativo; se não estiver, "
                "trate com o banco, nunca com chave digitada a pedido.",
            )
        )
    if sinais:
        achados.append(
            Achado(
                "pressao",
                "Pedido com sinal de pressão",
                "O texto do pedido traz: "
                + ", ".join(f"'{s}'" for s in sinais)
                + ". A chave confere, mas pressa é o combustível do golpe: "
                "faça no seu ritmo, pela transação.",
            )
        )
    if pedido.chave_destino_pedida.isdigit() and len(pedido.chave_destino_pedida) == 11:
        # 11 dígitos podem ser CPF ou telefone: dígitos iguais não provam
        # que o TIPO da chave pedida é o mesmo da origem.
        achados.append(
            Achado(
                "tipo-chave-ambiguo",
                "Chave de 11 dígitos: pode ser CPF ou telefone",
                "Os dígitos conferem, mas 11 dígitos servem tanto para CPF "
                "quanto para telefone — o tipo pode ser outro. Por isso a "
                "devolução é só pela função da transação, nunca digitando "
                "a chave como CPF ou telefone a pedido.",
            )
        )
    achados.append(
        Achado(
            "chave-confere",
            "Chave pedida é a mesma de quem pagou",
            "Mesmo assim, devolva pela função da própria transação: é ela que "
            "amarra a devolução à compra e te protege se houver contestação "
            "depois. Digitar a chave na mão cria um Pix novo, sem esse vínculo.",
        )
    )
    return ResultadoPedido(
        pedido,
        transacao,
        veredito,
        tuple(achados),
        (*GUIA_DEVOLUCAO_PELA_TRANSACAO, ALERTA_MED),
    )


def analisar(
    pedidos: list[PedidoDevolucao],
    transacoes: list[Transacao],
    hoje: date,
    devolucoes_anteriores: dict[str, int] | None = None,
) -> list[ResultadoPedido]:
    """Analisa o lote em ordem, acumulando devoluções aprovadas do próprio
    lote: dois pedidos para a mesma compra não passam os dois se, somados,
    passarem do valor recebido."""
    acumulado = dict(devolucoes_anteriores or {})
    resultados: list[ResultadoPedido] = []
    for pedido in pedidos:
        resultado = analisar_pedido(pedido, transacoes, hoje, acumulado)
        resultados.append(resultado)
        if not resultado.bloqueado and resultado.transacao is not None:
            acumulado[resultado.transacao.id] = (
                acumulado.get(resultado.transacao.id, 0) + pedido.valor_centavos
            )
    return resultados

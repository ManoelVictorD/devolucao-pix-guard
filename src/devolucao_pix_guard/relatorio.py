"""Relatório em texto, JSON e HTML — sempre com chave mascarada.

O HTML escapa tudo que veio do arquivo importado (nome, motivo, canal):
nome de solicitante é entrada não confiável e nunca vira marcação.
Célula de planilha também é neutralizada na exportação CSV.
"""

from __future__ import annotations

import csv
import html
import io
import json

from .modelos import ResultadoPedido, Veredito, formatar_reais, mascarar_chave

ROTULOS = {
    Veredito.DEVOLVER_PELA_TRANSACAO: "DEVOLVER — só pela função da transação",
    Veredito.ATENCAO: "ATENÇÃO — conferir antes, e só pela transação",
    Veredito.BLOQUEAR_CHAVE_DIFERENTE: "BLOQUEADO — chave diferente da origem",
    Veredito.BLOQUEAR_VALOR_MAIOR: "BLOQUEADO — valor maior que o devolvível",
    Veredito.BLOQUEAR_SEM_TRANSACAO: "BLOQUEADO — compra original não localizada",
    Veredito.BLOQUEAR_DUPLICADA: "BLOQUEADO — já devolvido (duplicada)",
    Veredito.BLOQUEAR_CONTESTADA: "BLOQUEADO — compra contestada (MED)",
}


def resumo(resultados: list[ResultadoPedido]) -> dict:
    bloqueados = [r for r in resultados if r.bloqueado]
    return {
        "pedidos": len(resultados),
        "bloqueados": len(bloqueados),
        "liberados": len(resultados) - len(bloqueados),
        "valor_bloqueado_centavos": sum(r.pedido.valor_centavos for r in bloqueados),
    }


def relatorio_texto(resultados: list[ResultadoPedido]) -> str:
    linhas = ["DEVOLUÇÃO PIX GUARD — análise de pedidos de devolução", "=" * 58]
    for resultado in resultados:
        pedido = resultado.pedido
        linhas.append("")
        linhas.append(
            f"Pedido {pedido.id} · {formatar_reais(pedido.valor_centavos)} · "
            f"chave pedida {mascarar_chave(pedido.chave_destino_pedida)}"
        )
        linhas.append(f"Veredito: {ROTULOS[resultado.veredito]}")
        for achado in resultado.achados:
            marca = "✕" if achado.bloqueia else "•"
            linhas.append(f"  {marca} {achado.titulo}")
            linhas.append(f"    {achado.explicacao}")
        if resultado.guia:
            linhas.append("  O que fazer:")
            for passo, texto in enumerate(resultado.guia, start=1):
                linhas.append(f"    {passo}. {texto}")
    dados = resumo(resultados)
    linhas.append("")
    linhas.append("-" * 58)
    linhas.append(
        f"Resumo: {dados['pedidos']} pedido(s), {dados['bloqueados']} bloqueado(s) "
        f"({formatar_reais(dados['valor_bloqueado_centavos'])} que NÃO saíram "
        f"para chave errada), {dados['liberados']} liberado(s) pela transação."
    )
    linhas.append("Regra de ouro: devolução só pela função da própria transação.")
    return "\n".join(linhas) + "\n"


def relatorio_json(resultados: list[ResultadoPedido]) -> str:
    dados = {
        "resumo": resumo(resultados),
        "resultados": [
            {
                "pedido_id": r.pedido.id,
                "transacao_id": r.transacao.id if r.transacao else None,
                "valor_centavos": r.pedido.valor_centavos,
                "chave_pedida_mascarada": mascarar_chave(r.pedido.chave_destino_pedida),
                "chave_origem_mascarada": (
                    mascarar_chave(r.transacao.chave_origem) if r.transacao else None
                ),
                "veredito": r.veredito.value,
                "bloqueado": r.bloqueado,
                "achados": [
                    {
                        "codigo": a.codigo,
                        "titulo": a.titulo,
                        "explicacao": a.explicacao,
                        "bloqueia": a.bloqueia,
                    }
                    for a in r.achados
                ],
                "guia": list(r.guia),
            }
            for r in resultados
        ],
    }
    return json.dumps(dados, ensure_ascii=False, indent=2) + "\n"


def _celula_segura(texto: str) -> str:
    """Neutraliza fórmula de planilha na exportação (CSV injection)."""
    if texto[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + texto
    return texto


def relatorio_csv(resultados: list[ResultadoPedido]) -> str:
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(["pedido", "transacao", "valor", "veredito", "solicitante", "motivo"])
    for r in resultados:
        escritor.writerow(
            [
                _celula_segura(r.pedido.id),
                _celula_segura(r.transacao.id if r.transacao else ""),
                formatar_reais(r.pedido.valor_centavos),
                r.veredito.value,
                _celula_segura(r.pedido.nome_solicitante),
                _celula_segura(r.pedido.motivo),
            ]
        )
    return saida.getvalue()


def relatorio_html(resultados: list[ResultadoPedido]) -> str:
    cartoes = []
    for r in resultados:
        classe = (
            "bloqueado"
            if r.bloqueado
            else ("atencao" if r.veredito is Veredito.ATENCAO else "liberado")
        )
        achados = "".join(
            f"<li><strong>{html.escape(a.titulo)}</strong><p>{html.escape(a.explicacao)}</p></li>"
            for a in r.achados
        )
        guia = "".join(f"<li>{html.escape(passo)}</li>" for passo in r.guia)
        cartoes.append(
            f'<article class="cartao {classe}">'
            f"<h2>Pedido {html.escape(r.pedido.id)} — "
            f"{html.escape(formatar_reais(r.pedido.valor_centavos))}</h2>"
            f'<p class="veredito">{html.escape(ROTULOS[r.veredito])}</p>'
            f"<p>Chave pedida: {html.escape(mascarar_chave(r.pedido.chave_destino_pedida))}"
            + (
                f" · origem: {html.escape(mascarar_chave(r.transacao.chave_origem))}"
                if r.transacao
                else ""
            )
            + f"</p><ul>{achados}</ul>"
            + (f"<h3>O que fazer</h3><ol>{guia}</ol>" if guia else "")
            + "</article>"
        )
    dados = resumo(resultados)
    return (
        '<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="utf-8">'
        '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
        "style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'\">"
        "<title>Devolução Pix Guard — relatório</title>"
        "<style>body{font-family:system-ui,sans-serif;background:#fff8ee;color:#3b1230;"
        "margin:2rem auto;max-width:52rem;padding:0 1rem}"
        ".cartao{border:2px solid #3b1230;border-radius:1rem;padding:1rem 1.25rem;"
        "margin:1rem 0;background:#fff}.bloqueado{border-color:#c33d17}"
        ".liberado{border-color:#0e7c66}.atencao{border-color:#b07d00}"
        ".veredito{font-weight:800}</style></head><body>"
        "<h1>Devolução Pix Guard — relatório</h1>"
        f"<p>{dados['pedidos']} pedido(s) · {dados['bloqueados']} bloqueado(s) · "
        f"{html.escape(formatar_reais(dados['valor_bloqueado_centavos']))} "
        "que não saíram para chave errada.</p>"
        + "".join(cartoes)
        + "<p><strong>Regra de ouro:</strong> devolução só pela função da "
        "própria transação.</p></body></html>\n"
    )

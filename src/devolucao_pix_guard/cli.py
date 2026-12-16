"""Interface de linha de comando do Devolução Pix Guard.

Uso típico do lojista:
  devolucao-pix-guard analisar extrato.csv pedidos.csv --auditoria trilha.jsonl
  devolucao-pix-guard exemplo golpe
  devolucao-pix-guard verificar-auditoria trilha.jsonl
  devolucao-pix-guard registrar-devolucao trilha.jsonl TX-1001 459,90

Códigos de saída: 0 = nenhum bloqueio; 2 = há pedido bloqueado (olhe antes
de devolver qualquer coisa); 1 = erro de leitura/uso. Nada sai da máquina:
sem rede, sem telemetria, sem conta.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .auditoria import (
    ErroAuditoria,
    devolucoes_registradas,
    registrar,
    registrar_devolucao_feita,
    verificar,
)
from .exemplos import CENARIOS, HOJE_EXEMPLO
from .leitura import ErroLeitura, ler_pedidos, ler_transacoes, parse_valor_centavos
from .modelos import formatar_reais
from .regras import analisar
from .relatorio import relatorio_csv, relatorio_html, relatorio_json, relatorio_texto

FORMATOS = {
    "texto": relatorio_texto,
    "json": relatorio_json,
    "html": relatorio_html,
    "csv": relatorio_csv,
}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devolucao-pix-guard",
        description="Trava a devolução Pix para chave diferente da origem "
        "(golpe da devolução em dobro) e guia a devolução pela "
        "função da própria transação. Tudo local, em português.",
    )
    parser.add_argument("--version", action="version", version=f"devolucao-pix-guard {__version__}")
    sub = parser.add_subparsers(dest="comando", required=True)

    analisar_cmd = sub.add_parser("analisar", help="analisa pedidos de devolução contra o extrato")
    analisar_cmd.add_argument("extrato", type=Path, help="extrato .csv ou .json")
    analisar_cmd.add_argument("pedidos", type=Path, help="pedidos .csv ou .json")
    analisar_cmd.add_argument("--formato", choices=sorted(FORMATOS), default="texto")
    analisar_cmd.add_argument(
        "--auditoria", type=Path, help="arquivo JSONL da trilha (só acrescenta)"
    )
    analisar_cmd.add_argument("--hoje", help="data de referência AAAA-MM-DD")

    exemplo_cmd = sub.add_parser("exemplo", help="roda um cenário sintético")
    exemplo_cmd.add_argument("cenario", choices=sorted(CENARIOS))
    exemplo_cmd.add_argument("--formato", choices=sorted(FORMATOS), default="texto")

    verificar_cmd = sub.add_parser(
        "verificar-auditoria", help="verifica a cadeia de hash da trilha"
    )
    verificar_cmd.add_argument("trilha", type=Path)

    registrar_cmd = sub.add_parser(
        "registrar-devolucao", help="registra na trilha que a devolução pela transação foi feita"
    )
    registrar_cmd.add_argument("trilha", type=Path)
    registrar_cmd.add_argument("transacao_id")
    registrar_cmd.add_argument("valor", help="valor devolvido, ex.: 459,90")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.comando == "exemplo":
            _, fabrica = CENARIOS[args.cenario]
            transacoes, pedidos = fabrica()
            resultados = analisar(pedidos, transacoes, HOJE_EXEMPLO)
            print(FORMATOS[args.formato](resultados), end="")
            return 2 if any(r.bloqueado for r in resultados) else 0

        if args.comando == "verificar-auditoria":
            total = verificar(args.trilha)
            print(f"Trilha íntegra: {total} registro(s), cadeia de hash conferida.")
            return 0

        if args.comando == "registrar-devolucao":
            centavos = parse_valor_centavos(args.valor, "valor", 0)
            registro = registrar_devolucao_feita(args.trilha, args.transacao_id, centavos)
            print(
                f"Registrado: devolução de {formatar_reais(centavos)} da transação "
                f"{args.transacao_id} (registro {registro['seq']} da trilha)."
            )
            return 0

        # analisar
        hoje = date.fromisoformat(args.hoje) if args.hoje else date.today()
        transacoes = ler_transacoes(args.extrato)
        pedidos = ler_pedidos(args.pedidos)
        anteriores = devolucoes_registradas(args.auditoria) if args.auditoria else {}
        resultados = analisar(pedidos, transacoes, hoje, anteriores)
        print(FORMATOS[args.formato](resultados), end="")
        if args.auditoria:
            novos = registrar(args.auditoria, resultados)
            print(
                f"Trilha de auditoria: {len(novos)} registro(s) acrescentado(s) "
                f"em {args.auditoria}.",
                file=sys.stderr,
            )
        return 2 if any(r.bloqueado for r in resultados) else 0
    except (ErroLeitura, ErroAuditoria, OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

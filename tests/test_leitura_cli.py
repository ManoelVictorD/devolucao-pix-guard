"""Leitura rigorosa, CLI, relatórios e trilha de auditoria."""

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from devolucao_pix_guard.auditoria import (
    ErroAuditoria,
    devolucoes_registradas,
    registrar,
    registrar_devolucao_feita,
    verificar,
)
from devolucao_pix_guard.cli import main
from devolucao_pix_guard.exemplos import HOJE_EXEMPLO, cenario_golpe
from devolucao_pix_guard.leitura import (
    ErroLeitura,
    ler_pedidos,
    ler_transacoes,
    parse_valor_centavos,
)
from devolucao_pix_guard.regras import analisar
from devolucao_pix_guard.relatorio import (
    relatorio_csv,
    relatorio_html,
    relatorio_json,
    relatorio_texto,
)

EXEMPLOS = Path(__file__).resolve().parents[1] / "examples"


@pytest.mark.parametrize(
    "entrada,centavos",
    [
        ("459,90", 45990),
        ("1.234,56", 123456),
        ("1234.56", 123456),
        ("R$ 10,00", 1000),
        (10, 1000),
        (10.5, 1050),
        ("0,01", 1),
    ],
)
def test_parse_valor(entrada, centavos):
    assert parse_valor_centavos(entrada, "valor", 2) == centavos


@pytest.mark.parametrize(
    "entrada",
    [
        "0",
        "0,00",
        "-10,00",
        "=SOMA(A1:A2)",
        "+10",
        "abc",
        "",
        "1,234",
        True,
        float("nan"),
        float("inf"),
        "999999999999,00",
        None,
    ],
)
def test_parse_valor_rejeita(entrada):
    with pytest.raises(ErroLeitura):
        parse_valor_centavos(entrada, "valor", 2)


def test_le_csv_exemplo():
    transacoes = ler_transacoes(EXEMPLOS / "extrato-sintetico.csv")
    pedidos = ler_pedidos(EXEMPLOS / "pedidos-sinteticos.csv")
    assert len(transacoes) == 2 and len(pedidos) == 2
    assert transacoes[0].valor_centavos == 45990


def test_le_json_exemplo():
    transacoes = ler_transacoes(EXEMPLOS / "extrato-sintetico.json")
    assert transacoes[0].ja_devolvido_centavos == 30000
    assert transacoes[1].contestada_med is True


def _escreve(tmp_path, nome, conteudo):
    caminho = tmp_path / nome
    caminho.write_text(conteudo, encoding="utf-8")
    return caminho


def test_campo_desconhecido_reprova(tmp_path):
    caminho = _escreve(
        tmp_path,
        "e.csv",
        "id;data;valor;chave_origem;senha\nTX-1;2026-12-15;10,00;a@exemplo.invalid;x\n",
    )
    with pytest.raises(ErroLeitura, match="desconhecido"):
        ler_transacoes(caminho)


def test_id_repetido_reprova(tmp_path):
    caminho = _escreve(
        tmp_path,
        "e.csv",
        "id;data;valor;chave_origem\n"
        "TX-1;2026-12-15;10,00;a@exemplo.invalid\n"
        "TX-1;2026-12-15;10,00;a@exemplo.invalid\n",
    )
    with pytest.raises(ErroLeitura, match="repetido"):
        ler_transacoes(caminho)


def test_json_campo_duplicado_reprova(tmp_path):
    caminho = _escreve(
        tmp_path,
        "e.json",
        '[{"id":"TX-1","id":"TX-2","data":"2026-12-15",'
        '"valor":"10,00","chave_origem":"a@exemplo.invalid"}]',
    )
    with pytest.raises(ErroLeitura, match="repetido"):
        ler_transacoes(caminho)


def test_formato_nao_aceito(tmp_path):
    caminho = _escreve(tmp_path, "e.txt", "qualquer coisa")
    with pytest.raises(ErroLeitura, match="formato"):
        ler_transacoes(caminho)


def test_arquivo_vazio_reprova(tmp_path):
    caminho = _escreve(tmp_path, "e.json", "[]")
    with pytest.raises(ErroLeitura, match="vazio"):
        ler_transacoes(caminho)


def test_data_invalida_reprova(tmp_path):
    caminho = _escreve(
        tmp_path, "e.csv", "id;data;valor;chave_origem\nTX-1;32/13/2026;10,00;a@exemplo.invalid\n"
    )
    with pytest.raises(ErroLeitura, match="data"):
        ler_transacoes(caminho)


def test_campo_gigante_reprova(tmp_path):
    caminho = _escreve(
        tmp_path,
        "e.csv",
        "id;data;valor;chave_origem;nome_pagador\n"
        "TX-1;2026-12-15;10,00;a@exemplo.invalid;" + "x" * 400 + "\n",
    )
    with pytest.raises(ErroLeitura, match="caracteres"):
        ler_transacoes(caminho)


def _resultados():
    transacoes, pedidos = cenario_golpe()
    return analisar(pedidos, transacoes, HOJE_EXEMPLO)


def test_relatorio_texto_mascara_chave():
    texto = relatorio_texto(_resultados())
    assert "cliente.sintetico@exemplo.invalid" not in texto
    assert "BLOQUEADO" in texto


def test_relatorio_json_valido_e_mascarado():
    dados = json.loads(relatorio_json(_resultados()))
    assert dados["resumo"]["bloqueados"] == 1
    assert "90000-9999" not in relatorio_json(_resultados())


def test_relatorio_html_escapa_entrada():
    transacoes, pedidos = cenario_golpe()
    pedidos[0] = pedidos[0].__class__(**{**pedidos[0].__dict__, "id": "<script>alert(1)</script>"})
    html = relatorio_html(analisar(pedidos, transacoes, HOJE_EXEMPLO))
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html
    assert "Content-Security-Policy" in html


def test_relatorio_csv_neutraliza_formula():
    transacoes, pedidos = cenario_golpe()
    pedidos[0] = pedidos[0].__class__(**{**pedidos[0].__dict__, "motivo": "=cmd|' /C calc'!A0"})
    csv_texto = relatorio_csv(analisar(pedidos, transacoes, HOJE_EXEMPLO))
    assert "'=cmd" in csv_texto


def test_trilha_encadeia_e_verifica(tmp_path):
    trilha = tmp_path / "trilha.jsonl"
    registrar(trilha, _resultados(), agora=datetime(2026, 12, 16, tzinfo=UTC))
    assert verificar(trilha) == 2
    registrar(trilha, _resultados(), agora=datetime(2026, 12, 16, tzinfo=UTC))
    assert verificar(trilha) == 4


def test_trilha_adulterada_e_detectada(tmp_path):
    trilha = tmp_path / "trilha.jsonl"
    registrar(trilha, _resultados(), agora=datetime(2026, 12, 16, tzinfo=UTC))
    linhas = trilha.read_text(encoding="utf-8").splitlines()
    registro = json.loads(linhas[0])
    registro["valor_centavos"] = 1
    linhas[0] = json.dumps(registro)
    trilha.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    with pytest.raises(ErroAuditoria, match="adulterado"):
        verificar(trilha)


def test_trilha_nao_guarda_chave_inteira(tmp_path):
    trilha = tmp_path / "trilha.jsonl"
    registrar(trilha, _resultados(), agora=datetime(2026, 12, 16, tzinfo=UTC))
    conteudo = trilha.read_text(encoding="utf-8")
    assert "cliente.sintetico" not in conteudo
    assert "90000" not in conteudo


def test_registrar_devolucao_alimenta_duplicada(tmp_path):
    trilha = tmp_path / "trilha.jsonl"
    registrar_devolucao_feita(trilha, "TX-1001", 45990, agora=datetime(2026, 12, 16, tzinfo=UTC))
    assert devolucoes_registradas(trilha) == {"TX-1001": 45990}
    assert verificar(trilha) == 1


def test_nao_acrescenta_em_cadeia_quebrada(tmp_path):
    trilha = tmp_path / "trilha.jsonl"
    trilha.write_text('{"seq": 9}\n', encoding="utf-8")
    with pytest.raises(ErroAuditoria):
        registrar(trilha, _resultados())


def test_cli_exemplo_golpe_exit_2(capsys):
    assert main(["exemplo", "golpe"]) == 2
    assert "BLOQUEADO" in capsys.readouterr().out


def test_cli_analisar_com_auditoria(tmp_path, capsys):
    trilha = tmp_path / "trilha.jsonl"
    codigo = main(
        [
            "analisar",
            str(EXEMPLOS / "extrato-sintetico.csv"),
            str(EXEMPLOS / "pedidos-sinteticos.csv"),
            "--auditoria",
            str(trilha),
            "--hoje",
            "2026-12-16",
        ]
    )
    assert codigo == 2
    assert verificar(trilha) == 2


def test_cli_verificar_auditoria(tmp_path, capsys):
    trilha = tmp_path / "trilha.jsonl"
    registrar(trilha, _resultados(), agora=datetime(2026, 12, 16, tzinfo=UTC))
    assert main(["verificar-auditoria", str(trilha)]) == 0
    assert "íntegra" in capsys.readouterr().out


def test_cli_registrar_devolucao(tmp_path, capsys):
    trilha = tmp_path / "trilha.jsonl"
    assert main(["registrar-devolucao", str(trilha), "TX-1", "10,00"]) == 0
    assert devolucoes_registradas(trilha) == {"TX-1": 1000}


def test_cli_arquivo_inexistente_exit_1(capsys):
    assert main(["analisar", "/nao/existe.csv", "/nao/existe2.csv"]) == 1
    assert "Erro" in capsys.readouterr().err


def test_cli_formato_json(capsys):
    assert main(["exemplo", "legitimo", "--formato", "json"]) == 2
    dados = json.loads(capsys.readouterr().out)
    assert dados["resumo"]["pedidos"] == 2

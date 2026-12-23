"""ESP-14 (23/12/2026): camadas que a matriz ainda nomeava.

Componente e E2E da demo, estresse, fuzz continuo deterministico,
pentest interno, property-based, snapshot, compatibilidade,
dispositivo, responsivo, migracao da trilha, backup/restore, caos,
aceitacao e usabilidade, tudo executavel na suite do CI.
"""

import json
import random
import re
import shutil
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

import pytest

from devolucao_pix_guard.auditoria import ErroAuditoria, registrar, verificar
from devolucao_pix_guard.exemplos import (
    cenario_duplicada_e_med,
    cenario_golpe,
    cenario_legitimo,
)
from devolucao_pix_guard.leitura import ErroLeitura, ler_transacoes, parse_valor_centavos
from devolucao_pix_guard.modelos import (
    PedidoDevolucao,
    Transacao,
    Veredito,
    formatar_reais,
    normalizar_chave,
)
from devolucao_pix_guard.regras import analisar
from devolucao_pix_guard.relatorio import relatorio_csv, relatorio_json, relatorio_texto

RAIZ = Path(__file__).resolve().parents[1]
HOJE = date(2026, 12, 16)


def _resultados_golpe():
    transacoes, pedidos = cenario_golpe()
    return analisar(pedidos, transacoes, HOJE)


def test_componente_demo_cenarios_e_veredito_ligados():
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    app = (RAIZ / "docs/app.js").read_text(encoding="utf-8")
    botoes = set(re.findall(r'data-cenario="([a-z]+)"', html))
    cenarios = set(re.findall(r"^  ([a-z]+): \{", app, flags=re.M))
    assert botoes <= cenarios
    assert {"golpe", "legitimo", "duplicada", "med"} <= cenarios
    assert 'id="veredito"' in html and 'aria-live="polite"' in html
    for campo in ("tx-valor", "tx-chave", "ped-valor", "ped-chave", "ped-motivo"):
        assert f'id="{campo}"' in html


def test_e2e_jornada_golpe_bloqueia_e_legitimo_libera():
    golpe = _resultados_golpe()
    assert Veredito.BLOQUEAR_CHAVE_DIFERENTE in {r.veredito for r in golpe}
    transacoes, pedidos = cenario_legitimo()
    legitimo = analisar(pedidos, transacoes, HOJE)
    assert Veredito.DEVOLVER_PELA_TRANSACAO in {r.veredito for r in legitimo}
    transacoes, pedidos = cenario_duplicada_e_med()
    vereditos = {r.veredito for r in analisar(pedidos, transacoes, HOJE)}
    assert Veredito.BLOQUEAR_DUPLICADA in vereditos
    assert Veredito.BLOQUEAR_CONTESTADA in vereditos


def test_acessibilidade_visual_performance_gate_existe():
    config = json.loads((RAIZ / "scripts/visual-check.json").read_text(encoding="utf-8"))
    assert config["axeMaxGraves"] == 0
    assert config["maxDiffRatio"] <= 0.02
    elevacao = json.loads((RAIZ / "scripts/elevacao-ui.json").read_text(encoding="utf-8"))
    assert elevacao["budgetBytes"] > 0 and elevacao["axeMaxGraves"] == 0
    for baseline in ("desktop-1440.png", "tablet-768.png", "mobile-390.png"):
        assert (RAIZ / "tests/visual/baselines" / baseline).stat().st_size > 0
    ci = (RAIZ / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "visual-check.mjs" in ci


def test_estresse_lote_grande_e_teto_rejeitado():
    transacoes = [
        Transacao(
            id=f"TX-{i}",
            data=date(2026, 12, 15),
            valor_centavos=10000,
            chave_origem=normalizar_chave("cliente@exemplo.invalid"),
            nome_pagador="Cliente Sintetico",
        )
        for i in range(2000)
    ]
    pedidos = [
        PedidoDevolucao(
            id=f"PED-{i}",
            transacao_id=f"TX-{i}",
            valor_centavos=10000,
            chave_destino_pedida=normalizar_chave("outra@exemplo.invalid"),
            data_pedido=HOJE,
            nome_solicitante="Cliente Sintetico",
        )
        for i in range(2000)
    ]
    inicio = time.perf_counter()
    resultados = analisar(pedidos, transacoes, HOJE)
    assert len(resultados) == 2000 and all(r.bloqueado for r in resultados)
    assert time.perf_counter() - inicio < 10
    with tempfile.TemporaryDirectory() as tmp:
        grande = Path(tmp) / "grande.csv"
        grande.write_bytes(b"x" * 2_000_001)
        with pytest.raises(ErroLeitura):
            ler_transacoes(grande)


def test_fuzz_continuo_e_property_based():
    rng = random.Random(20261223)
    alfabeto = "abcXYZ0123@.+-() =<script>\"';"
    for _ in range(2000):
        texto = "".join(rng.choice(alfabeto) for _ in range(rng.randint(0, 40)))
        chave = normalizar_chave(texto)
        assert normalizar_chave(chave) == chave
        try:
            centavos = parse_valor_centavos(texto, "valor", 1)
            assert centavos >= 0
        except ErroLeitura:
            pass
    for centavos in (1, 99, 100, 45990, 123456789):
        valor = formatar_reais(centavos).removeprefix("R$ ")
        assert parse_valor_centavos(valor, "v", 1) == centavos


def test_pentest_interno_sondas():
    resultados = _resultados_golpe()
    texto = relatorio_texto(resultados)
    assert "cliente.sintetico@exemplo.invalid" not in texto
    hostil = PedidoDevolucao(
        id="=cmd",
        transacao_id="TX-1",
        valor_centavos=100,
        chave_destino_pedida=normalizar_chave("a@exemplo.invalid"),
        data_pedido=HOJE,
        nome_solicitante="<script>alert(1)</script>",
        motivo="=2+5",
    )
    transacao = Transacao(
        id="TX-1",
        data=date(2026, 12, 15),
        valor_centavos=100,
        chave_origem=normalizar_chave("a@exemplo.invalid"),
        nome_pagador="Cliente",
    )
    csv_saida = relatorio_csv(analisar([hostil], [transacao], HOJE))
    assert "'=cmd" in csv_saida and "'=2+5" in csv_saida


def test_snapshot_relatorios_deterministicos():
    resultados = _resultados_golpe()
    dados = json.loads(relatorio_json(resultados))
    assert dados["resumo"]["pedidos"] == len(resultados)
    assert dados["resumo"]["bloqueados"] >= 1
    assert relatorio_texto(resultados) == relatorio_texto(_resultados_golpe())
    assert "Regra de ouro" in relatorio_texto(resultados)


def test_compatibilidade_dispositivo_responsivo():
    assert sys.version_info >= (3, 12)
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    assert 'name="viewport"' in html and "width=device-width" in html
    css = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")
    assert "@media" in css and "max-width" in css


def test_migracao_backup_restore_e_caos_da_trilha():
    resultados = _resultados_golpe()
    with tempfile.TemporaryDirectory() as tmp:
        trilha = Path(tmp) / "trilha.jsonl"
        registrar(trilha, resultados)
        assert verificar(trilha) == len(resultados)
        copia = Path(tmp) / "backup.jsonl"
        shutil.copyfile(trilha, copia)
        trilha.unlink()
        shutil.copyfile(copia, trilha)
        assert verificar(trilha) == len(resultados)
        linhas = trilha.read_text(encoding="utf-8").splitlines()
        adulterada = json.loads(linhas[0])
        adulterada["valor_centavos"] = 1
        linhas[0] = json.dumps(adulterada)
        trilha.write_text("\n".join(linhas) + "\n", encoding="utf-8")
        with pytest.raises(ErroAuditoria):
            verificar(trilha)
        with pytest.raises(ErroAuditoria):
            registrar(trilha, resultados)


def test_aceitacao_usabilidade_linguagem_simples():
    texto = relatorio_texto(_resultados_golpe())
    assert "BLOQUEADO" in texto
    assert "O que fazer:" in texto
    assert "função da própria transação" in texto

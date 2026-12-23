"""Gate ESP-16/ESP-20 (23/12/2026): cores forcadas e runbook."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_esp16_forced_colors_no_css_da_ui():
    for arquivo in ["docs/a11y-elevacao.css"]:
        css = (RAIZ / arquivo).read_text(encoding="utf-8")
        assert "@media (forced-colors: active)" in css
        bloco = css[css.index("@media (forced-colors: active)") :]
        assert len(bloco) > 300
        for trecho in ("CanvasText", "Highlight", "ButtonText", ":focus-visible"):
            assert trecho in bloco
        assert "forced-color-adjust: none" not in css


def test_esp20_runbook_de_operacao():
    runbook = (RAIZ / "docs/RUNBOOK.md").read_text(encoding="utf-8")
    assert len(runbook) > 1000
    assert "Rollback" in runbook or "Recupera" in runbook
    assert any(t in runbook for t in ("Escala", "Contatos", "Incidente"))

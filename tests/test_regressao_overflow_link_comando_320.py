"""Regressao AUD-02 21/12/2026: link ate 356px e comando ate 732px em 320px."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CSS = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")
HTML = (RAIZ / "docs/index.html").read_text(encoding="utf-8")


def test_link_longo_quebra_e_comando_rola_no_bloco():
    assert "a { overflow-wrap: anywhere; }" in CSS
    assert "pre { max-width: 100%; }" in CSS
    assert 'tabindex="0" role="region"' in HTML

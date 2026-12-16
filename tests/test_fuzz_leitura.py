"""Fuzz determinístico da superfície de entrada (baseline A46).

Extrato e pedidos são entrada não confiável: bytes aleatórios, JSON/CSV
mutados e valores malformados nunca podem levantar exceção não tratada
(só ErroLeitura, com mensagem em português) nem ser aceitos como registro
válido com campo obrigatório vazio ou valor fora da faixa. Seed fixa:
falha reproduz igual em qualquer máquina.
"""

import json
import random
import string

import pytest

from devolucao_pix_guard.leitura import (
    ErroLeitura,
    ler_pedidos,
    ler_transacoes,
    parse_valor_centavos,
)
from devolucao_pix_guard.modelos import VALOR_MAXIMO_CENTAVOS, normalizar_chave

SEED = 20261216
TRANSACAO_VALIDA = {
    "id": "TX-1",
    "data": "2026-12-15",
    "valor": "100,00",
    "chave_origem": "cliente@exemplo.invalid",
}
PEDIDO_VALIDO = {
    "id": "PED-1",
    "valor": "100,00",
    "chave_destino_pedida": "cliente@exemplo.invalid",
    "data_pedido": "2026-12-16",
}


def _lixo(rng: random.Random, tamanho_max: int = 60) -> str:
    alfabeto = string.printable + "áéíóúçãõ€\x00\x1b\ufffd"
    return "".join(rng.choice(alfabeto) for _ in range(rng.randrange(tamanho_max)))


def _valor_aleatorio(rng: random.Random) -> object:
    return rng.choice(
        [
            _lixo(rng),
            rng.randrange(-(10**30), 10**30),
            rng.uniform(-1e308, 1e308),
            float("nan"),
            float("inf"),
            None,
            True,
            [],
            {},
            "9" * rng.randrange(1, 6000),
            f"{rng.randrange(0, 10**6)},{rng.randrange(0, 1000):03d}",
            f"={_lixo(rng, 20)}",
            f"R$ {_lixo(rng, 20)}",
        ]
    )


def test_fuzz_parse_valor_nunca_quebra_nem_aceita_fora_da_faixa():
    rng = random.Random(SEED)
    for _ in range(3000):
        try:
            centavos = parse_valor_centavos(_valor_aleatorio(rng), "valor", 2)
        except ErroLeitura:
            continue
        assert 0 < centavos <= VALOR_MAXIMO_CENTAVOS


def test_fuzz_normalizar_chave_nunca_quebra_e_e_idempotente():
    rng = random.Random(SEED + 1)
    for _ in range(2000):
        uma = normalizar_chave(_lixo(rng, 80))
        assert normalizar_chave(uma) == uma


def _mutar(rng: random.Random, base: dict) -> dict:
    registro = dict(base)
    for _ in range(rng.randrange(1, 4)):
        acao = rng.randrange(4)
        campo = rng.choice(list(base) + ["campo_inventado", "ja_devolvido", "canal"])
        if acao == 0:
            registro.pop(campo, None)
        elif acao == 1:
            registro[campo] = _valor_aleatorio(rng)
        elif acao == 2:
            registro[campo] = _lixo(rng)
        else:
            registro[campo] = None
    return registro


@pytest.mark.parametrize(
    ("ler", "base", "campo_chave"),
    [
        (ler_transacoes, TRANSACAO_VALIDA, "chave_origem"),
        (ler_pedidos, PEDIDO_VALIDO, "chave_destino_pedida"),
    ],
)
def test_fuzz_registros_mutados_so_erro_tratado_ou_valido(tmp_path, ler, base, campo_chave):
    rng = random.Random(SEED + 2)
    caminho = tmp_path / "entrada.json"
    for _ in range(600):
        registros = [_mutar(rng, base) for _ in range(rng.randrange(1, 4))]
        caminho.write_text(json.dumps(registros), encoding="utf-8")
        try:
            lidos = ler(caminho)
        except ErroLeitura:
            continue
        for registro in lidos:
            assert registro.id.strip()
            assert getattr(registro, campo_chave).strip()
            assert 0 < registro.valor_centavos <= VALOR_MAXIMO_CENTAVOS


@pytest.mark.parametrize("ler", [ler_transacoes, ler_pedidos])
@pytest.mark.parametrize("sufixo", [".json", ".csv"])
def test_fuzz_bytes_aleatorios_so_erro_tratado(tmp_path, ler, sufixo):
    rng = random.Random(SEED + 3)
    caminho = tmp_path / f"entrada{sufixo}"
    for _ in range(300):
        caminho.write_bytes(bytes(rng.randrange(256) for _ in range(rng.randrange(0, 400))))
        try:
            ler(caminho)
        except ErroLeitura:
            pass

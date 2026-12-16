# Devolução Pix Guard — nunca devolva para outra chave

[![CI](https://github.com/ManoelVictorD/devolucao-pix-guard/actions/workflows/ci.yml/badge.svg)](https://github.com/ManoelVictorD/devolucao-pix-guard/actions/workflows/ci.yml)
[![CodeQL](https://github.com/ManoelVictorD/devolucao-pix-guard/actions/workflows/codeql.yml/badge.svg)](https://github.com/ManoelVictorD/devolucao-pix-guard/actions/workflows/codeql.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ManoelVictorD/devolucao-pix-guard/badge)](https://scorecard.dev/viewer/?uri=github.com/ManoelVictorD/devolucao-pix-guard)

Automação local, em português, contra o **golpe da devolução em dobro**: casa cada pedido de devolução com a transação original do extrato, **bloqueia e explica em linguagem simples** quando a chave pedida difere da origem, guia a devolução pela função da própria transação e guarda uma **trilha de auditoria só de acréscimo, encadeada por hash** — a prova para apresentar ao banco se a contestação (MED) aparecer depois.

**Demonstração:** https://manoelvictord.github.io/devolucao-pix-guard/ — simulador do balcão, 100% local, nada sai do navegador.

## A dor

O roteiro é sempre o mesmo, e dezembro é o mês dele (equipe reduzida, caixa cheio):

1. O golpista faz um Pix para a loja.
2. Chama no WhatsApp: *"paguei errado, foi engano, devolve urgente nessa outra chave, minha conta foi bloqueada"*.
3. O lojista, de boa-fé, devolve para a chave indicada.
4. Depois, a compra original é contestada no **MED** (Mecanismo Especial de Devolução do Pix) e o valor sai **de novo** da conta.

Resultado: a venda inteira perdida duas vezes. A defesa é conhecida — **devolver só pela função da própria transação**, que manda o dinheiro de volta para a conta de origem sem digitar chave nenhuma — mas no balcão, com pressa e boa-fé, ninguém confere chave por chave. Esta ferramenta confere.

## O que ela decide

Para cada pedido, um veredito explicado:

| Veredito | Quando |
|---|---|
| **BLOQUEADO — chave diferente da origem** | A chave pedida não é a de quem pagou. É o golpe. |
| **BLOQUEADO — já devolvido (duplicada)** | A compra já foi devolvida por inteiro (extrato + trilha). |
| **BLOQUEADO — contestada (MED)** | O banco já trata a devolução; devolver por fora é pagar duas vezes. |
| **BLOQUEADO — valor maior** | Pedido acima do que ainda pode voltar da compra. |
| **BLOQUEADO — sem transação** | Não casou com nenhuma compra do extrato (ou casou com várias: ambíguo). |
| **ATENÇÃO** | Chave confere, mas nome de quem pede difere, ou a compra é antiga. |
| **DEVOLVER — só pela função da transação** | Tudo confere; mesmo assim, nunca digitando a chave. |

Sinais de pressão no texto do pedido (*urgente, outra chave, conta bloqueada, foi engano…*) são apontados e somam à explicação. No lote, devoluções aprovadas acumulam: dois pedidos para a mesma compra não passam os dois se, somados, passarem do valor recebido.

## Como usar

### No navegador (sem instalar nada)

Abra a [demonstração](https://manoelvictord.github.io/devolucao-pix-guard/), escolha um cenário sintético ou digite os dados do pedido que chegou: o veredito aparece na hora, com a trilha da sessão.

### No terminal (Python 3.12+)

```bash
git clone https://github.com/ManoelVictorD/devolucao-pix-guard.git
cd devolucao-pix-guard
uv sync --extra dev   # ou: pip install -e .

# Cenários sintéticos embutidos (nenhum dado real):
uv run devolucao-pix-guard exemplo golpe
uv run devolucao-pix-guard exemplo duplicada-e-med
uv run devolucao-pix-guard exemplo legitimo

# O lote da loja: extrato + pedidos, com trilha de auditoria:
uv run devolucao-pix-guard analisar extrato.csv pedidos.csv --auditoria trilha.jsonl

# Depois de devolver pela transação no banco, registre (trava a duplicada):
uv run devolucao-pix-guard registrar-devolucao trilha.jsonl TX-1001 459,90

# Conferir que ninguém adulterou a trilha:
uv run devolucao-pix-guard verificar-auditoria trilha.jsonl
```

Códigos de saída: `0` nenhum bloqueio · `2` há pedido bloqueado (olhe antes de devolver qualquer coisa) · `1` erro de leitura/uso. Formatos de saída: `--formato texto|json|html|csv`.

### Formato dos arquivos (CSV ou JSON)

Extrato — uma linha por Pix recebido:

```csv
id;data;valor;chave_origem;nome_pagador;end_to_end_id;ja_devolvido;contestada_med
TX-1001;2026-12-15;459,90;cliente.sintetico@exemplo.invalid;Cliente Sintético Um;E0000000020261215TX1001;;nao
```

Pedidos — uma linha por pedido de devolução recebido:

```csv
id;transacao_id;valor;chave_destino_pedida;data_pedido;nome_solicitante;canal;motivo
PED-1;TX-1001;459,90;+55 00 90000-9999;2026-12-16;Cliente Sintético Um;WhatsApp;paguei errado foi engano devolve urgente nessa outra chave
```

Sem o `transacao_id`, o casamento tenta `valor_original` + `data_original` — e só aceita se houver **uma única** candidata. Valores aceitam `1.234,56`, `1234,56` e `1234.56`; tudo vira centavos inteiros, nunca float. Exemplos completos e sintéticos em [`examples/`](examples/LEIA-ME.md).

## Limites honestos

- **Ela não devolve dinheiro** e não fala com banco nenhum: decide, explica e registra. A devolução continua sendo feita por você, no aplicativo do banco, pela função da transação.
- A qualidade da decisão é a qualidade do extrato importado. Se a compra original não estiver no arquivo, o veredito é bloqueio por falta de localização — de propósito.
- Chave comparada é **exata** após normalização (e-mail minúsculo, telefone sem +55/pontuação). Chave "parecida" é chave de outra pessoa.
- Prazos do MED citados são referência geral (contestação em até 80 dias); confirme sempre no seu banco. Isto não é aconselhamento jurídico nem bancário.
- A trilha prova o que foi registrado e detecta adulteração; ela não prova, sozinha, que a devolução no banco aconteceu — guarde também o comprovante.

## Privacidade e segurança (LGPD por desenho)

- **100% local**: sem rede no núcleo Python (o CI reprova import de rede), demo com CSP `connect-src 'none'`, sem conta, sem telemetria.
- **Chave mascarada** em todo relatório (`c***@exemplo.invalid`, `***0002`); a trilha guarda só **hash PBKDF2 com sal aleatório por registro** das chaves (SHA-256 sem sal seria reversível por dicionário em CPF/telefone), nunca a chave inteira.
- Arquivo importado é entrada não confiável: limite de 2 MB / 5.000 linhas, esquema fechado (campo desconhecido reprova), JSON com campo duplicado reprova, fórmula de planilha nunca vira valor, nada é executado.
- Relatório HTML escapa toda entrada; exportação CSV neutraliza fórmula (CSV injection).
- Exemplos 100% sintéticos: DDD 00, domínio reservado `exemplo.invalid`, nenhum dado real.

Modelo de ameaças completo em [THREAT-MODEL.md](THREAT-MODEL.md); matriz de testes em [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md); arquitetura em [docs/architecture.md](docs/architecture.md).

## Canário de detecção (A49)

- **Canary token (A49) plantado em 16/12/2026:** https://v2ojx5lstw9j9c24m34l6l3to.canarytokens.com/ — tripwire de detecção (web bug, memo conforme o repositório); se alguém acessar, o alerta chega ao e-mail do mantenedor. Nunca acessada por nós; a trava `canary-trava` confere a presença aqui e no THREAT-MODEL sem acessar a URL.

## Desenvolvimento

```bash
uv sync --extra dev
uv run pytest          # 84 testes
uv run ruff check src tests && uv run ruff format --check src tests
uv run bandit -r src -q
```

## Licença

MIT — veja [LICENSE](LICENSE). Feito por Manoel Victor Duarte.

## Canário A49

Canary token (web bug) A49 plantado em 16/12/2026 — tripwire de detecção: https://canarytokens.com/static/1f00egqzo6fe0scv18vuqkd1x/contact.php (URL nunca acessada pela manutenção; o workflow `canary-trava.yml` confere a presença nos dois arquivos e falha se ela sumir em silêncio).

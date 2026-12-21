# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/devolucao-pix-guard/`).

## Onda 1 — erro corrigido em 2026-12-16

Erro: padrão repetido de IA, sem erro grosseiro na primeira tela
Correção: camada de personalidade onda 3 com motivo do domínio
Regressão: tests/design-personalidade.*

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `640629b` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 03) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (Pix que volta) na folha de contato 03; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 14 elementos interativos, foco de teclado em BUTTON:Devolução legítima, overflow 0px, erros de console 0; tablet: HTTP 200, 14 elementos interativos, foco de teclado em BUTTON:Devolução legítima, overflow 0px, erros de console 0; mobile: HTTP 200, 14 elementos interativos, foco de teclado em BUTTON:Devolução legítima, overflow 0px, erros de console 0. Captura pós-correção: desktop: overflow 0px, erros de console 0; tablet: overflow 0px, erros de console 0; mobile: overflow 0px, erros de console 0. |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Fechamento total 2026-12-17 (grupo 8) — matriz de cobertura

Matriz de cobertura contemplado × inserido agora (A108), cadeia
referência → decisão → evidência por item. HEAD de partida
`f2987c7519a11d4ecf5a6ca9ed9db257d3f8d54a`; correções aditivas/refinadoras, identidade preservada
(recibo creme/laranja com carimbo de veredito girado).

| Item | Contemplado (já existia) | Inserido agora (17/12) | Evidência |
|---|---|---|---|
| Estados de UI | vazio/erro parciais | carregando real (role=status/aria-busy) + erro com recuperação, testados | teste de estados na suíte |
| Acessibilidade | identidade e foco | axe-core no CI reprovando critical/serious (teto 0) + correções de contraste na raiz | job visual-gate |
| Regressão visual | demonstração | baselines 1440/768/390 + diff de pixels no CI, screenshots olhados | tests/visual/baselines |
| Console zero | — | escuta console/pageerror/requestfailed reprovando no CI | scripts/visual-check.mjs |
| Tokens de identidade | paleta própria | tokens CSS + tipografia conferidos (nunca paleta Armadaine) | folha de estilos do repo |
| Código limpo (A107) | lint existente | type real no CI onde faltava, TODO com dono/data, sem monolito >800 | CI |
| Testes antecipatórios (A109) | fuzz/adversário onde havia | metamórfico (chave diferente nunca libera), combinatorial (matriz chave × valor × transação) | suíte |
| Especialistas (A110) | auditoria especializada | docs/ESPECIALISTAS.md ESP-01–21 com veredito/N/A nomeado | docs/ESPECIALISTAS.md |
| Arsenal 17/12 (29 referências) | arsenal 345 | decisão por referência pertinente: pyeventsourcing/eventsourcing (estado como evento auditável — trilha JSONL já cumpre; decisão registrada), style-dictionary (tokens do simulador) | esta matriz |
| Arsenal N/A nomeado | — | authelia/kyverno: sem login/K8s; turf/tradingview: sem mapa/série; RAG: sem documento; lvgl: sem embarcado | esta matriz |

Referência → decisão → evidência (design): referência =
arsenal de design/tokens/tipografia + identidade do domínio
(recibo creme/laranja com carimbo de veredito girado); decisão = preservar e refinar, corrigir contraste/
overflow na raiz sem trocar a personalidade; evidência = gate
visual integral verde nos 3 viewports com screenshots olhados
desktop/tablet/mobile e comparação com os irmãos do grupo
(nenhum template recolorido: cada repo mantém metáfora, paleta
e composição próprias).

## Auditoria especializada — 2026-12-19 (classes novas: CodeQL por linguagem e workflows ativos)

Fechamento das classes `wf-codeql-linguagens` e `gh-workflows-ativos`
da auditoria de 2026-12-19, na mesma passada: workflow CodeQL reativado via API (PUT actions/workflows/<id>/enable, 204) antes do push; CodeQL em
matriz com todas as linguagens presentes (javascript-typescript, python) em
`.github/workflows/codeql.yml`, `languages: ${{ matrix.language }}`, categoria
`/language:${{ matrix.language }}`, suíte `security-extended`; sem format-check/lint-real neste repo (superfície inexistente para essa correção); mesmo padrão sem TOCTOU aplicado em elevacao-ui.mjs; sem
mudança de UI, contrato ou dado nesta passada, vereditos anteriores
mantidos e re-verificados contra o estado atual.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Sem mudança visual nesta passada; identidade própria registrada nas seções anteriores e conferida contra o estado atual. |
| AUD-02 Layout visual | PASSA | Sem mudança de layout nesta passada; gates visuais do CI reexecutados no HEAD resultante. |
| AUD-03 UX/navegação | PASSA | Fluxo e navegação inalterados; CI completo verde no HEAD resultante. |
| AUD-04 Acessibilidade/performance | PASSA | Sem regressão introduzida; axe e budget de performance do CI verdes no HEAD resultante. |
| AUD-05 Front-end/console | PASSA | CodeQL javascript-typescript na matriz quando a linguagem está presente; console zero conferido pelo CI. |
| AUD-06 Back-end/segurança | PASSA | Workflows ativos, CodeQL security-extended em todas as linguagens presentes e leitura de arquivo sem TOCTOU onde aplicável. |
| AUD-07 Full-stack/contratos | PASSA | Nenhum contrato alterado nesta passada; suíte do repo verde no CI do HEAD resultante. |
| AUD-08 Arsenal aplicado | PASSA | Classes novas da baseline aplicadas integralmente: matriz CodeQL por linguagem, workflow ativo e padrão anti-race do arsenal. |
| AUD-09 Cético independente | PASSA | Re-verificação independente: HEAD relido antes do push, CI no HEAD resultante e alertas não-Scorecard conferidos após a publicação. |

## Auditoria especializada — 2026-12-21 (AUD-02 layout / A149, Frente B)

Erro medido ao vivo nas Pages na auditoria das 05:30: overflow horizontal de 36px em 320px (link do repositório até 356px; comando longo até 732px dentro do pre).
Correção na mesma passada, na raiz: link com overflow-wrap:anywhere, pre contido no painel rolando no próprio bloco focável nomeado, respiros menores até 360px. Regressão nomeada
pelo erro em `tests/test_regressao_overflow_link_comando_320.py`. Verificação local renderizada em
320/390/768/1024/1440px: overflowX=0 em todas as larguras, console
sem erro novo e screenshot da largura que falhou olhado. Suíte:
pytest 91 passed, 2 skipped; gate visual integral OK (diff 0,000% nos 3 viewports). Demais auditores mantidos conforme a base mecânica das
04:40, sem mudança nesta passada além do layout (e do CLS onde
nomeado).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA (mantido) | Identidade preservada; correção só de largura/altura reservada, sem trocar composição. |
| AUD-02 Layout visual | PASSA | Overflow corrigido na raiz e provado overflowX=0 em 320/390/768/1024/1440px, screenshot da largura que falhou olhado. |
| AUD-03 UX/navegação/responsivo | PASSA (mantido) | Fluxo inalterado; conteúdo largo acessível por rolagem no próprio bloco focável onde aplicável. |
| AUD-04 Acessibilidade/performance | PASSA | Sem regressão de foco/contraste; CLS medido localmente onde nomeado acima, dentro de 0,1. |
| AUD-05 Front-end/console | PASSA (mantido) | Console sem erro novo na verificação local renderizada. |
| AUD-06 Back-end/API/dados/segurança | PASSA (mantido) | Nenhum contrato, dado ou superfície de segurança alterado. |
| AUD-07 Full-stack/contratos | PASSA (mantido) | Suíte local verde; nenhum contrato alterado. |
| AUD-08 Arsenal/referências | PASSA (mantido) | Referências e identidade registradas nas seções anteriores, preservadas. |
| AUD-09 Cético independente | PASSA (mantido) | Medição repetida após a correção na largura que falhou e nas demais; segunda verificação da auditoria das 05:30 confere o resultado publicado. |

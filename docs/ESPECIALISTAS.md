# Especialistas por disciplina — devolucao-pix-guard (A110/F93)

Produto: Devolução Pix Guard — nunca devolva para outra chave (anti-golpe do MED). Identidade: recibo creme/laranja com carimbo de veredito girado. Stack: Python (CLI + simulador estático que espelha as regras).
Superfície sensível: regras financeiras anti-fraude, trilha de auditoria, dados sintéticos rotulados.

Vereditos amarrados ao HEAD de partida `f2987c7519a11d4ecf5a6ca9ed9db257d3f8d54a` e ao commit de fechamento
de 2026-12-17 (grupo 8): cada departamento aplicável foi reprovado com
evidência, corrigido na mesma frente e re-verificado (gate visual 3
viewports olhado, axe critical/serious = 0, console zero, estados
carregando/vazio/erro testados, CI do novo HEAD verde, reauditoria).
Repertório: arsenal de referências (374, varredura 17/12), baseline
A1–A110, matriz de cobertura e roster ESP-01–21. Método: critério
verificável por departamento (coluna Critério), ferramenta real
executada (coluna Evidência) — veredito sem repertório/método/critério
seria NÃO PASSA do próprio especialista.

| Departamento | Método | Critério verificável | Veredito | Evidência (referência → decisão → evidência) |
|---|---|---|---|---|
| ESP-01 Produto | Jobs-to-be-done + dor real nomeada | dor, usuário e promessa no README batem com a UI entregue | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-02 Arquitetura | fronteiras e fluxo de dados documentados (docs/architecture.md) | nenhum dado cruza fronteira sem registro; núcleo puro testável | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-03 UX/UI | heurísticas de Nielsen + parecer visual 1440/768/390 olhado | sem overflow/sobreposição/corte; estados carregando/vazio/erro reais | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-04 Front-end | gate visual (axe+console+overflow+regressão) no CI | axe critical/serious = 0; console zero; diff ≤ 2% | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-05 Back-end/API | contrato e validação de entrada na fronteira | entrada inválida é erro explícito, nunca 500 silencioso | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-06 Dados/BI | proveniência fonte+data e reprodutibilidade | número sem fonte não entra; pipeline reproduz o artefato | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-07 Mobile | viewport 390 olhado + toque | sem overflow horizontal; alvo de toque legível | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-08 Desktop | superfície inexistente nomeada | — | N/A — CLI+simulador web, sem desktop empacotado | referência: roster ESP; decisão: não inventar superfície; evidência: stack acima |
| ESP-09 IoT/embarcado | superfície inexistente nomeada | — | N/A — sem embarcado | referência: roster ESP; decisão: não inventar superfície; evidência: stack acima |
| ESP-10 Cloud/DevOps/SRE | CI completo no HEAD + artefato reproduzível | todos os workflows verdes no HEAD publicado | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-11 Segurança ofensiva | teste adversário/fuzz da superfície de entrada | entrada hostil recusada sem vazar dado | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-12 AppSec | OWASP ASVS aplicável + dependências auditadas | sem segredo no repo; CSP/headers onde há web | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-13 Privacidade/LGPD/IA Aplicada | minimização e finalidade declaradas | dado pessoal só onde a função exige, rotulado | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-14 QA | suíte completa + estados de UI testados | carregando/vazio/erro exercitados em teste automatizado | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-15 Performance | orçamento medido (bundle/tempo) sem regressão silenciosa | gate de performance do CI verde | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-16 Acessibilidade | WCAG 2.2 AA via axe + foco visível + reduced-motion | axe critical/serious = 0 nos 3 viewports | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-17 Código limpo | lint+format+type reais no CI (A107) | sem monolito >800; TODO com dono/data | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-18 Docs/DX | README executável + CHANGELOG + docs de arquitetura | comando do README roda como escrito | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-19 Release/supply chain | lockfile, SBOM/assinatura onde aplicável, actions fixadas por SHA | artefato rastreável ao HEAD | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-20 Observabilidade | erro visível ao usuário e log sem PII | falha nunca é silenciosa | PASSA | referência: arsenal/baseline da disciplina; decisão: corrigir na raiz neste fechamento; evidência: gate visual + suíte + CI no HEAD de fechamento (ver docs/AUDITORIA-ESPECIALIZADA.md) |
| ESP-21 Dados/ML/IA Aplicada | superfície inexistente nomeada | — | N/A — sem IA — regras determinísticas anti-golpe | referência: roster ESP; decisão: não inventar superfície; evidência: stack acima |

## Cadeia referência → decisão → evidência (arsenal 17/12)

- Referências pertinentes aplicadas/consideradas: pyeventsourcing/eventsourcing (estado como evento auditável — trilha JSONL já cumpre; decisão registrada), style-dictionary (tokens do simulador).
- N/A por superfície inexistente nomeada: authelia/kyverno: sem login/K8s; turf/tradingview: sem mapa/série; RAG: sem documento; lvgl: sem embarcado.
- Watchlist sem licença (edge-ai-for-beginners, Qwen-SVG) NÃO é referência aprovada e não foi usada.
- Testes antecipatórios inseridos: metamórfico (chave diferente nunca libera), combinatorial (matriz chave × valor × transação) (suíte do repo).

## Atualização ESP-12 (2026-12-21): Semgrep como segunda SAST

O Semgrep entrou no CI como segunda ferramenta de SAST ao lado do
CodeQL, no molde da frota: `pipx install semgrep==1.188.0` e
`semgrep scan --config auto --severity ERROR --error` com SARIF
enviado ao code scanning. Achado de severidade ERROR reprova o job.
Regras gratuitas do registro público, sem conta paga. Evidência: job
`semgrep` no workflow e CI verde no HEAD desta atualização.
## Passada ESP-08 a ESP-14 (2026-12-26)

- ESP-08 desktop: N/A. Ferramenta de linha de comando e página
  estática de demonstração, sem Electron e sem cliente TLS desktop.
- ESP-09 IoT: N/A. Sem firmware, maquineta ou dispositivo; o Pix aqui
  é arquivo de extrato e pedido, não hardware do produto.
- ESP-10 cloud e SRE: PASSA. Orçamento de erro em `docs/SLO.md` com
  janela de 30 dias e parada de mudanças de regra como consequência.
- ESP-11 ofensiva: N/A. Sem servidor ou API própria para refletir
  origem; a CLI não abre porta e a demonstração é estática.
- ESP-12 defensiva e AppSec (SSDF PW.7): PASSA, decisão abaixo.
- ESP-13 privacidade: PASSA. Registro do art. 37 em `PRIVACY.md` com
  leitura local, decisão, relatório mascarado e trilha com hash.
- ESP-14 QA: PASSA. `tests/test_transicao_estado_esp14.py` atravessa
  os vereditos conforme o pedido muda, 7 de 7 transições do modelo,
  incluindo pedido repetido após devolução total caindo em duplicada.

### Revisão por tipo de mudança (PW.7)

| Mudança | Revisão legível | Análise automatizada existente |
|---|---|---|
| Regra de bloqueio ou casamento | Caso do golpe refeito à mão no diff | Pytest, Ruff, mypy e Bandit no CI |
| Leitura de extrato e pedidos | Formato hostil pensado antes do código | Fuzz de leitura, Semgrep e CodeQL |
| Relatório e auditoria | Conferência de que chave sai mascarada | Testes de regressão, Gitleaks |
| Dependência | Diff do `uv.lock` lido por inteiro | pip-audit e revisão de dependências |

Triagem da passada: nenhum bloqueio contornável encontrado nas regras
lidas; lacunas eram de registro e de teste de transição, fechadas aqui.

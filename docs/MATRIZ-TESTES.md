# Matriz de testes — Devolução Pix Guard (A65)

84 testes automatizados expandidos dos `parametrize` (regras 28 + leitura/CLI 44 + fuzz 8 + regressão da auditoria 4), todos com dados sintéticos. Contagem corrigida na auditoria de 16/12/2026 (declarava 72).

Regra: camada só é declarada com evidência localizável (arquivo de teste, job de CI ou leitura ao vivo); o resto é **GAP** nomeado ou **N/A** por superfície inexistente — nunca por improbabilidade, custo ou conveniência. Enumeração completa das 40 camadas da matriz vigente.

| Camada | Estado | Evidência / justificativa |
|---|---|---|
| Unidade | ✅ | 84 testes expandidos: regras 28 (`tests/test_regras.py`), leitura/CLI 44, fuzz 8, regressão auditoria 4 |
| Componente | GAP nomeado | sem teste de componente isolado da demo; regra espelhada coberta no núcleo — dono: mantenedor |
| Integração | ✅ | CLI `analisar`/`verificar-auditoria`/`registrar-devolucao` com trilha real (`tests/test_leitura_cli.py`) |
| Contrato/API | N/A | sem API/servidor; contrato é o esquema CSV/JSON fechado testado na leitura |
| Sistema | ✅ | cenários ponta a ponta golpe+legítimo/duplicada/MED (`test_cenarios` + `examples/`) |
| E2E/UI | GAP nomeado | demo estática sem E2E de navegador; trava de console no CI — dono: mantenedor |
| Acessibilidade | GAP nomeado | sem auditoria automatizada (axe) da demo — dono: mantenedor |
| Visual/regressão | GAP nomeado | sem screenshot diff automatizado — dono: mantenedor |
| Performance | GAP nomeado | sem orçamento medido; tetos de 2 MB/5.000 linhas limitam o lote |
| Carga | N/A | CLI local de um usuário, sem serviço concorrente |
| Estresse | GAP nomeado | sem teste além dos tetos (arquivo/linhas/campo gigante são rejeição testada) |
| Soak | N/A | processo curto por execução, sem estado de longa duração |
| Spike | N/A | sem serviço; pico é arquivo maior, rejeitado pelo teto |
| Segurança SAST | ✅ | Ruff (E/F/W/B/S/UP) + Bandit + CodeQL security-extended no CI |
| Segurança DAST | ✅ | OWASP ZAP baseline contra o site publicado (`zap.yml`) |
| Segurança IAST | N/A | sem aplicação servida instrumentável; CLI local + demo estática |
| SCA | ✅ | pip-audit no `uv.lock`, Trivy fs, Socket Firewall instalando do lock exportado, SBOM CycloneDX |
| Secret scan | ✅ | Gitleaks histórico completo + TruffleHog no CI |
| Fuzz | GAP nomeado | superfície existe (parser CSV/JSON hostil): casos adversariais dirigidos em `tests/test_fuzz_leitura.py` (8), sem fuzzer contínuo — GAP, não N/A; dono: mantenedor |
| Pentest | GAP nomeado | sem pentest dedicado; revisão adversarial da auditoria quíntupla registrada — dono: mantenedor |
| Mutação | GAP nomeado | sem mutation testing nos módulos de regra — dono: mantenedor |
| Property-based | GAP nomeado | sem Hypothesis; invariantes cobertas por casos dirigidos — dono: mantenedor |
| Snapshot | GAP nomeado | sem snapshot de relatório; saídas conferidas por asserções |
| Compatibilidade | GAP nomeado | Python 3.12.16 pinado no CI; sem matriz de versões/navegadores |
| Dispositivo | GAP nomeado | demo sem teste em dispositivo real — dono: mantenedor |
| Responsivo | GAP nomeado | CSS da demo sem teste de breakpoint automatizado |
| Offline/PWA | N/A | sem PWA/service worker; CLI já é 100% local/offline por desenho |
| Migração/dados | GAP nomeado | formato da trilha JSONL sem teste de migração entre versões |
| Backup/restore | GAP nomeado | trilha é arquivo do lojista; sem drill de restore automatizado |
| Caos/resiliência | GAP nomeado | sem injeção de falha (disco cheio/permissão) testada; cadeia quebrada recusa acréscimo (testado) |
| Observabilidade | ✅ | trilha de auditoria encadeada + uptime do Pages (`uptime.yml`); sem PII (hash PBKDF2 salgado) |
| Aceitação/UAT | GAP nomeado | sem UAT formal com lojista; cenários sintéticos declarados |
| Regressão | ✅ | suíte completa a cada mudança no CI + `tests/test_regressao_auditoria.py` |
| Smoke/sanidade | ✅ | uptime horário do Pages + CI em push/PR |
| Exploratório | GAP nomeado | sem sessão charter registrada |
| i18n | N/A | produto pt-BR por desenho (lojista brasileiro); valores pt-BR testados |
| Usabilidade | GAP nomeado | sem teste com usuário; linguagem simples revisada nos achados |
| Conformidade LGPD | ✅ | 100% local, chave mascarada, trilha só com hash PBKDF2 com sal por registro, exemplos sintéticos |
| Firmware/HIL | N/A | nenhuma superfície de hardware/firmware |
| Console silencioso (A39) | ✅ | job `console` no CI: CSP, sem inline/console/rede na demo |


## Elevação onda 10 — piso v2.28 (16/12/2026, só não-visuais)

Nenhum arquivo de interface/design foi alterado nesta onda: só
ferramenta/teste/configuração não-visual (frente de design separada,
um dono por repo, HEAD remoto relido antes do push). Ferramentas reais
que reprovam no CI ou em workflow agendado (menção não conta, F70);
ratchet no valor medido (A81).

| Lacuna da fila | Ferramenta real + comando | Medido → trava |
|---|---|---|
| Coverage sem threshold (A82) | `test:coverage` no CI (vitest v8 / coverage.py) | 92% total (branch) → `fail_under = 92`; meta ≥90/≥85 branches em ratchet |
| Mutação ausente (A83) | mutação dirigida semanal (`mutacao.yml`, break 100%): 3 mutantes nomeados em módulo crítico mortos pela suíte alvo | score dirigido 100% (3/3) medido na elevação; ampliar a lista é a próxima subida |
| Axe/a11y ausente (A84) | axe-core 4.14.1 via `scripts/elevacao-ui.mjs` no job `elevacao-ui` do CI | graves (critical/serious) medidos: 0; teto ratchet 0 — violação nova reprova; correção visual é da frente de design |
| Regressão visual ausente (A85) | screenshot 1280×800 vs baseline versionada `tests/visual-regression/baseline.png`, diff máx. 2% | baseline gerada na elevação e diff 0,000% na remedida; regenerada em 16/12/2026 sobre o CSS da frente de design onda 3 (diff medido contra a baseline anterior: 13,495%; axe e budget remedidos dentro do teto, nenhuma mudança de interface nesta correção); fonte do screenshot forçada para DejaVu Sans no script de elevação (Georgia/Segoe UI inexistentes no runner e no local geravam diff de substituição de 8,338% no CI do docs-responde em 16/12/2026; baseline regenerada, interface intocada); update só com revisão visual registrada |
| Performance/budget ausente (A86) | budget de bytes transferidos + load ≤20 s no mesmo job | medido 16958 bytes → budget 22000 bytes (+25% margem registrada); remedido 21661 bytes após o CSS da design onda 3 → budget 27100 bytes (medido + 25%, ratchet registrado em 16/12/2026); estouro reprova |
| innerHTML (A88) | guard test varre `src`/dashboard: zero atribuição de HTML dinâmico/`document.write`/equivalente React | confirmado zero ocorrência dinâmica na elevação; ocorrência nova reprova |
| Monolito de UI (A89) | mesmo guard: nenhum arquivo de UI >800 linhas | confirmado na elevação; estouro reprova |
| Snapshot local (A90) | snapshot local sincronizado com `.git/HEAD` conferido contra o HEAD remoto após o push | processo registrado no relatório da onda |
| Frescor de dados (A87) | N/A por superfície inexistente: sem arquivos de dados/fixtures versionados (fila sistêmica); dado é do usuário/demo declarada | premissa registrada; se dataset embarcado entrar, frescor entra junto |

Dashboard estático em `docs/`; ferramentas UI em `tools-elevacao/` (lockfile próprio).

Restante honesto: visual é screenshot desktop 1280×800 (tablet/mobile e
estados completos do gate A94–A96 são da frente de design); performance
é budget de bytes/load, não Lighthouse CI; mutação é dirigida (3
mutantes), não Stryker/mutmut exaustivo — ampliar é a próxima subida do
ratchet. GAPs antigos da matriz seguem nomeados com dono/prazo acima.

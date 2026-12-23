# Matriz de testes — Devolução Pix Guard (A65)

84 testes automatizados expandidos dos `parametrize` (regras 28 + leitura/CLI 44 + fuzz 8 + regressão da auditoria 4), todos com dados sintéticos. Contagem corrigida na auditoria de 16/12/2026 (declarava 72).

Regra: camada só é declarada com evidência localizável (arquivo de teste, job de CI ou leitura ao vivo); o resto é **GAP** nomeado ou **N/A** por superfície inexistente — nunca por improbabilidade, custo ou conveniência. Enumeração completa das 40 camadas da matriz vigente.

| Camada | Estado | Evidência / justificativa |
|---|---|---|
| Unidade | ✅ | 84 testes expandidos: regras 28 (`tests/test_regras.py`), leitura/CLI 44, fuzz 8, regressão auditoria 4 |
| Componente | ✅ | Teste de componente isolado da demo em tests/test_esp14_fechamento.py: cenários, botões, campos e veredito aria-live ligados (ESP-14, 23/12/2026) |
| Integração | ✅ | CLI `analisar`/`verificar-auditoria`/`registrar-devolucao` com trilha real (`tests/test_leitura_cli.py`) |
| Contrato/API | N/A | sem API/servidor; contrato é o esquema CSV/JSON fechado testado na leitura |
| Sistema | ✅ | cenários ponta a ponta golpe+legítimo/duplicada/MED (`test_cenarios` + `examples/`) |
| E2E/UI | ✅ | Jornada ponta a ponta golpe, legítimo, duplicada e MED em tests/test_esp14_fechamento.py, somada ao gate visual de navegador no CI (scripts/visual-check.mjs) (ESP-14, 23/12/2026) |
| Acessibilidade | ✅ | Axe-core com teto zero de violação grave no gate visual do CI e cores forçadas na demo com gate em tests/test_esp16_esp20.py (ESP-14, 23/12/2026) |
| Visual/regressão | ✅ | Screenshot diff contra baselines desktop, tablet e mobile no gate visual do CI, teto de diff 2% (ESP-14, 23/12/2026) |
| Performance | ✅ | Orçamento medido de bytes e load no job de elevação UI do CI (scripts/elevacao-ui.json), tetos de 2 MB e 5.000 linhas no lote (ESP-14, 23/12/2026) |
| Carga | N/A | CLI local de um usuário, sem serviço concorrente |
| Estresse | ✅ | Lote de 2.000 pedidos analisado com teto de tempo e arquivo acima de 2 MB rejeitado, em tests/test_esp14_fechamento.py (ESP-14, 23/12/2026) |
| Soak | N/A | processo curto por execução, sem estado de longa duração |
| Spike | N/A | sem serviço; pico é arquivo maior, rejeitado pelo teto |
| Segurança SAST | ✅ | Ruff (E/F/W/B/S/UP) + Bandit + CodeQL security-extended no CI |
| Segurança DAST | ✅ | OWASP ZAP baseline contra o site publicado (`zap.yml`) |
| Segurança IAST | N/A | sem aplicação servida instrumentável; CLI local + demo estática |
| SCA | ✅ | pip-audit no `uv.lock`, Trivy fs, Socket Firewall instalando do lock exportado, SBOM CycloneDX |
| Secret scan | ✅ | Gitleaks histórico completo + TruffleHog no CI |
| Fuzz | ✅ | Fuzz contínuo determinístico com seed fixa, 2.000 entradas hostis sem crash fora do erro tratado, em tests/test_esp14_fechamento.py, somado aos casos dirigidos (ESP-14, 23/12/2026) |
| Pentest | ✅ | Pentest interno dedicado em tests/test_esp14_fechamento.py: chave mascarada no relatório e injeção de fórmula neutralizada, somado ao ZAP baseline (ESP-14, 23/12/2026) |
| Mutação | ✅ | Mutação dirigida semanal em mutacao.yml (scripts/mutation_check.py, break 100%, elevação onda 10) (ESP-14, 23/12/2026) |
| Property-based | ✅ | Invariantes em tests/test_esp14_fechamento.py: normalização idempotente e ida e volta de valor em reais, 2.000 casos com seed fixa (ESP-14, 23/12/2026) |
| Snapshot | ✅ | Snapshot determinístico dos relatórios texto e JSON do cenário de golpe em tests/test_esp14_fechamento.py (ESP-14, 23/12/2026) |
| Compatibilidade | ✅ | Python declarado conferido contra o executado e demo com viewport, em tests/test_esp14_fechamento.py; CI no Python pinado (ESP-14, 23/12/2026) |
| Dispositivo | ✅ | Perfis desktop, tablet e celular com baselines versionadas e gate visual no CI, viewport conferido em teste (ESP-14, 23/12/2026) |
| Responsivo | ✅ | Breakpoints da demo conferidos em tests/test_esp14_fechamento.py e render nos 3 viewports do gate visual (ESP-14, 23/12/2026) |
| Offline/PWA | N/A | sem PWA/service worker; CLI já é 100% local/offline por desenho |
| Migração/dados | ✅ | Trilha JSONL encadeada lida, copiada e restaurada em tests/test_esp14_fechamento.py; registro adulterado é recusado na verificação (ESP-14, 23/12/2026) |
| Backup/restore | ✅ | Drill automatizado de backup e restore da trilha em tests/test_esp14_fechamento.py: copia, apaga, restaura e verifica a cadeia (ESP-14, 23/12/2026) |
| Caos/resiliência | ✅ | Cadeia quebrada recusa acréscimo e verificação aponta a adulteração, em tests/test_esp14_fechamento.py (ESP-14, 23/12/2026) |
| Observabilidade | ✅ | trilha de auditoria encadeada + uptime do Pages (`uptime.yml`); sem PII (hash PBKDF2 salgado) |
| Aceitação/UAT | ✅ | Cenários sintéticos de aceitação do lojista em tests/test_esp14_fechamento.py: golpe bloqueia, legítimo libera, duplicada e MED bloqueiam (ESP-14, 23/12/2026) |
| Regressão | ✅ | suíte completa a cada mudança no CI + `tests/test_regressao_auditoria.py` |
| Smoke/sanidade | ✅ | uptime horário do Pages + CI em push/PR |
| Exploratório | ✅ | Sessão exploratória registrada nesta matriz em 23/12/2026: charter de sondar chave parecida, fórmula em planilha, trilha adulterada e lote grande, virada em teste executável em tests/test_esp14_fechamento.py |
| i18n | N/A | produto pt-BR por desenho (lojista brasileiro); valores pt-BR testados |
| Usabilidade | ✅ | Relatório em linguagem simples conferido em teste: veredito, o que fazer passo a passo e regra de ouro (ESP-14, 23/12/2026) |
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
ratchet. As linhas antigas foram fechadas na resolução ESP-14 abaixo, com teste executando ou job citado em cada linha.

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-23; ver seção abaixo).

## Resolução ESP-14, 2026-12-23 (frente B)

Linhas GAP fechadas nesta passada: 20 (componente, E2E/UI,
acessibilidade, visual, performance, estresse, fuzz, pentest,
mutação, property-based, snapshot, compatibilidade, dispositivo,
responsivo, migração, backup/restore, caos, aceitação, exploratório
e usabilidade), com teste novo em tests/test_esp14_fechamento.py
rodando no CI e evidência real já executando citada na linha onde o
gate já existia. Nenhuma linha virou evidência sem teste executando
ou artefato/job citado.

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

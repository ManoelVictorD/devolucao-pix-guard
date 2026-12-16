# Matriz de testes — Devolução Pix Guard (A65)

72 testes automatizados (`uv run pytest`), todos com dados sintéticos. Camada sem superfície é N/A declarado, nunca silêncio.

| Camada | Cobertura | Evidência |
|---|---|---|
| Unidade — regras | Normalização/máscara de chave, formatação de reais, cada veredito (golpe, duplicada, MED, valor maior, sem transação, atenção, liberado), casamento por id/end-to-end/valor+data/ambíguo, acúmulo no lote, sinais de pressão | `tests/test_regras.py` (28) |
| Unidade — leitura | Valores pt-BR e rejeições (fórmula, negativo, zero, NaN/inf, fração de centavo, gigante), CSV/JSON de exemplo, campo desconhecido, id repetido, JSON duplicado, formato, vazio, data inválida, campo gigante | `tests/test_leitura_cli.py` |
| Unidade — relatório | Máscara de chave, JSON válido, escape HTML (XSS), anti CSV-injection | `tests/test_leitura_cli.py` |
| Unidade — auditoria | Cadeia encadeia e verifica, adulteração detectada, sem chave inteira, registro alimenta duplicada, recusa sobre cadeia quebrada | `tests/test_leitura_cli.py` |
| Integração — CLI | `exemplo` (exit 2), `analisar` com auditoria, `verificar-auditoria`, `registrar-devolucao`, arquivo inexistente (exit 1), formato JSON | `tests/test_leitura_cli.py` |
| Cenários de ponta a ponta | Golpe + legítimo, duplicada/MED/valor maior, parcial legítima + sem transação | `test_cenarios` + `examples/` |
| Estática — lint/SAST | Ruff (E/F/W/B/S/UP) + formato; Bandit no núcleo | CI `lint` |
| Dependências | pip-audit no lockfile, Trivy fs, Socket Firewall na instalação, lista de pacotes maliciosos conhecidos | CI `audit`/`trivy`/`socket` |
| Segredos | Gitleaks histórico completo com config validada; TruffleHog verified/unknown | CI `gitleaks` + `secret-scan.yml` |
| Workflows | zizmor; `actions.lock` verificado; permissões mínimas; timeout em todo job | CI `zizmor`/`lockfile` |
| Demo web | Console silencioso e zero rede (CSP, sem inline, sem `console.*`, sem API de rede, sem import de rede no núcleo), `node --check` | CI `console` |
| DAST | OWASP ZAP baseline contra o site publicado | `zap.yml` |
| Disponibilidade | Uptime horário do Pages com issue de alerta | `uptime.yml` |
| Canário A49 | Trava por leitura de arquivo; plantio pendente com ressalva (THREAT-MODEL) — a trava reprova até lá | `canary-trava.yml` |
| Fuzzing/property | N/A parcial declarado: parser coberto por casos adversariais dirigidos (fórmula, duplicada, limites); sem fuzzer contínuo nesta versão | esta matriz |
| E2E navegador | N/A: demo estática sem estado de servidor; regra espelhada coberta pelos testes do núcleo + trava de console | esta matriz |
| Performance/carga | N/A: lote local limitado a 5.000 linhas por arquivo, análise linear | `leitura.py` limites |
| Hardware/firmware/HIL | N/A: nenhuma superfície de hardware | — |

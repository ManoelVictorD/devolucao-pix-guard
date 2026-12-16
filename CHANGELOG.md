# Changelog — Devolução Pix Guard

## 1.0.0 — 2026-12-16

- Primeira versão pública.
- Análise de pedidos de devolução Pix contra o extrato (CSV/JSON com validação rigorosa): bloqueio explicado de chave diferente da origem (golpe da devolução em dobro), duplicada, contestada no MED, valor maior e sem transação localizada; atenção para nome divergente e compra antiga.
- Guia de devolução pela função da própria transação e alerta de contestação MED posterior em todo veredito.
- Trilha de auditoria JSONL só de acréscimo, encadeada por SHA-256, sem guardar chave inteira; comandos de verificação e registro de devolução feita.
- Relatórios em texto, JSON, HTML (escapado, CSP) e CSV (anti fórmula); chaves sempre mascaradas.
- Demonstração interativa no GitHub Pages com identidade própria, 100% local.
- 72 testes; CI com testes, lint, bandit, pip-audit, Gitleaks, TruffleHog, Trivy, CodeQL, Socket Firewall, zizmor, Scorecard, ZAP, uptime e trava de canário (plantio pendente com ressalva no THREAT-MODEL).

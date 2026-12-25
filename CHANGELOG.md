# Changelog — Devolução Pix Guard

## Não lançado

- Capturas visuais atuais do gate publicadas como artifact do CI, para
  revisão visual e atualização da baseline com a imagem do próprio
  runner. Teto de diferença intacto.
- Baselines visuais dos três tamanhos atualizadas com as capturas
  revisadas do runner, após a retirada do travessão do texto visível.
- Fechamento total 17/12/2026 (grupo 8): estados de UI carregando/vazio/erro reais e testados, gate visual no CI (axe critical/serious = 0, console zero, overflow zero, regressão 1440/768/390 com baselines olhadas), correções de contraste/overflow na raiz preservando a identidade, testes antecipatórios (A109), matriz de cobertura (A108) e vereditos de especialistas ESP-01–21 (A110) em docs/ESPECIALISTAS.md.

- Correções da auditoria quíntupla de 16/12/2026: hash de chave Pix em PBKDF2 com sal aleatório por registro (SHA-256 sem sal era reversível por dicionário), trava interprocesso na trilha, teto de leitura antes de carregar, dependências dev pinadas nas versões do `uv.lock` e Socket instalando do lock, Python 3.12.16 no CI, `include-hidden-files` no Pages (security.txt), matriz de 40 camadas honesta (fuzz como GAP) e contagem corrigida para 84 testes.

## 1.0.0 — 2026-12-16

- Primeira versão pública.
- Análise de pedidos de devolução Pix contra o extrato (CSV/JSON com validação rigorosa): bloqueio explicado de chave diferente da origem (golpe da devolução em dobro), duplicada, contestada no MED, valor maior e sem transação localizada; atenção para nome divergente e compra antiga.
- Guia de devolução pela função da própria transação e alerta de contestação MED posterior em todo veredito.
- Trilha de auditoria JSONL só de acréscimo, encadeada por SHA-256, sem guardar chave inteira; comandos de verificação e registro de devolução feita.
- Relatórios em texto, JSON, HTML (escapado, CSP) e CSV (anti fórmula); chaves sempre mascaradas.
- Demonstração interativa no GitHub Pages com identidade própria, 100% local.
- 72 testes; CI com testes, lint, bandit, pip-audit, Gitleaks, TruffleHog, Trivy, CodeQL, Socket Firewall, zizmor, Scorecard, ZAP, uptime e trava de canário (plantio pendente com ressalva no THREAT-MODEL).

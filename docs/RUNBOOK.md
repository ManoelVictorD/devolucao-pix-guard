# Runbook de operação: Devolução Pix Guard

Procedimento de operação derivado do README, dos workflows em
`.github/workflows/` e de `docs/ROLLBACK.md` e `docs/SLO.md` deste
repositório. Sem endpoint, contato ou etapa inventados: o que não
existe aqui não está neste roteiro.

## Escopo

Automação local contra o golpe da devolução Pix em dobro: casa o pedido de devolução com a transação original do extrato, bloqueia e explica quando a chave pedida difere da origem e guarda trilha de auditoria encadeada por hash. CLI em Python e simulador estático no navegador, sem backend e sem falar com banco nenhum, conforme o README.

## Subida local

- `uv sync --extra dev` (ou `pip install -e .`) prepara o ambiente,
  com Python 3.12 ou mais novo.
- Cenários sintéticos: `uv run devolucao-pix-guard exemplo golpe`,
  `exemplo duplicada-e-med` e `exemplo legitimo`.
- Lote da loja: `uv run devolucao-pix-guard analisar extrato.csv
  pedidos.csv --auditoria trilha.jsonl`; depois de devolver pela
  função da transação no banco, registre com
  `registrar-devolucao trilha.jsonl TX-1001 459,90` e confira a trilha
  com `verificar-auditoria trilha.jsonl`.
- Códigos de saída: 0 nenhum bloqueio, 2 há pedido bloqueado, 1 erro
  de leitura ou de uso.

## Publicação

- Push na `main` tocando `docs/**` dispara `.github/workflows/pages.yml`,
  que publica a pasta `docs` em
  https://manoelvictord.github.io/devolucao-pix-guard/ .
- Release sai por tag no padrão `v*.*.*`, pelo workflow `release.yml`.

## Saúde e verificação

- `uptime.yml` roda de hora em hora contra a demonstração publicada e
  abre issue automática em falha; o orçamento de erro mensal é de 1%
  das verificações de uptime, conforme `docs/SLO.md`.
- Antes de publicar: `uv run pytest`, `uv run ruff check src tests` e
  `uv run bandit -r src -q`, e conferência do veredito em texto, pois
  bloqueado, atenção e liberado nunca podem depender só da cor do
  carimbo.

## Incidente

- Veredito errado pode liberar devolução para a chave do golpista ou travar devolução legítima: reproduza com cenário sintético, sem dado real de cliente, corrija com teste de regressão e republique pelo fluxo normal. Nunca oriente devolver digitando chave: a devolução é sempre pela função da própria transação.
- Registre o que foi observado, o commit em produção e o horário
  antes de corrigir; correção entra pelo fluxo normal, com CI verde,
  nunca por edição direta no artefato publicado.
- Vulnerabilidade ou segredo exposto nunca vai para issue pública:
  siga o canal privado de `SECURITY.md` e o roteiro de
  `INCIDENT-RESPONSE.md` quando ele existir na raiz.

## Rollback

- Identifique a última release ou tag boa em GitHub Releases.
- Restaure o artefato dela (no Pages, redeploy do commit da tag; em
  serviço ou binário, a imagem ou o instalador da release), sem tocar
  dado do usuário, conforme `docs/ROLLBACK.md`.
- Verifique depois da restauração: página ou serviço abrindo, console
  limpo e suíte verde no commit restaurado.
- Registre causa e correção no `CHANGELOG.md` antes de nova release.
- A trilha de auditoria e os arquivos de extrato e pedidos do usuário nunca são tocados por rollback, conforme `docs/ROLLBACK.md`: restaura-se só o artefato publicado.

## Contatos e papéis

- Mantenedor: conta `ManoelVictorD` no GitHub, dona deste repositório.
- Dúvida de uso e bug: templates de issue do repositório, sem dado
  pessoal nem segredo, conforme `SUPPORT.md`.
- Segurança: somente o relato privado descrito em `SECURITY.md`.
- Não há plantão, telefone nem e-mail de suporte publicados neste
  repositório; não prometa prazo de resposta que não esteja em
  `SUPPORT.md` ou `docs/SLO.md`.

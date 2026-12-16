# Segurança — Devolução Pix Guard

## Relatar uma vulnerabilidade

Use o **Private Vulnerability Reporting** deste repositório (aba *Security* → *Report a vulnerability*) ou o contato em [`docs/.well-known/security.txt`](docs/.well-known/security.txt). Não abra issue pública com detalhe explorável. Resposta inicial em até 7 dias; correção publicada com crédito a quem relatou, se quiser.

## O que este projeto promete

- **Nada sai da máquina.** O núcleo Python não importa módulo de rede (trava no CI) e a demonstração roda com CSP `connect-src 'none'`, sem script inline e com console silencioso.
- **Nenhum dado real** no repositório: exemplos sintéticos (DDD 00, `exemplo.invalid`), testes sintéticos, trilha de exemplo nenhuma.
- **Chave Pix nunca inteira** em relatório (mascarada) nem na trilha de auditoria (só hash SHA-256).
- **Arquivo importado é hostil até prova em contrário**: limites de tamanho/linhas/campo, esquema fechado, sem execução de conteúdo, fórmula de planilha rejeitada como valor e neutralizada na exportação.
- **Trilha só de acréscimo** encadeada por hash; acrescentar sobre cadeia quebrada é recusado.
- Cadeia de suprimentos: actions fixadas por SHA com `actions.lock` (workflows + dependencies), Dependabot com cooldown de 7 dias, Gitleaks com `[extend] useDefault = true` validado no CI, TruffleHog com verificação de validade, CodeQL `security-extended`, Trivy, Socket Firewall, zizmor, OSSF Scorecard, ZAP contra o site publicado e monitoramento de uptime.

## O que ele não faz

- Não acessa banco, não devolve dinheiro, não guarda senha nem chave de ninguém.
- Não substitui o comprovante da devolução nem a orientação do seu banco sobre MED.
- Canário de detecção (A49): pendente de plantio com ressalva registrada no THREAT-MODEL — a trava automatizada existe e reprova até lá; nenhum canário falso é plantado para "passar".

# Modelo de ameaças — Devolução Pix Guard

## Ativos

1. **O dinheiro da loja** — o ativo principal: cada devolução errada é a venda perdida duas vezes.
2. **Dados de clientes** (nome, chave Pix) no extrato/pedidos importados — dado pessoal sob a LGPD.
3. **A trilha de auditoria** — a prova apresentada ao banco numa contestação (MED).
4. **A confiança no veredito** — um "liberado" errado custa o ativo 1; um "bloqueado" errado custa atrito com cliente legítimo.

## Fronteiras de confiança

- **Arquivo importado (CSV/JSON) é não confiável**: pode vir de exportação do banco, planilha editada ou anexo de terceiro. Nada nele é executado; esquema fechado e limites duros.
- **Texto do pedido** (motivo, nome, canal) é não confiável: vira sinal de pressão e texto escapado em relatório, nunca marcação nem comando.
- **A máquina do lojista** é confiável para rodar a ferramenta; quem tem acesso ao arquivo da trilha pode tentar adulterá-la — por isso a cadeia de hash.
- **O navegador da demo** é ambiente hostil por padrão: CSP restritiva, sem rede, sem script inline, frame-buster.

## Caso de referência

Golpe da devolução em dobro contra lojista/prestador que recebe por Pix e atende devolução pelo WhatsApp: pagamento real, pedido de devolução para outra chave com roteiro de urgência, devolução de boa-fé para a chave indicada e contestação posterior da compra original no MED. Defesa de referência: devolução só pela função da própria transação.

## Ameaças e mitigações (recorte aplicável)

| # | Ameaça | Mitigação |
|---|---|---|
| T1 | Devolução para chave de terceiro (o golpe) | Comparação exata normalizada origem × pedida; divergência bloqueia e explica; guia só pela transação |
| T2 | Devolução duplicada (extrato velho, dois pedidos, duas pessoas do caixa) | `ja_devolvido` do extrato + trilha + acúmulo no lote; restante ≤ 0 bloqueia |
| T3 | Devolver por fora de compra contestada (MED) | Flag `contestada_med` bloqueia antes de qualquer outra regra; alerta de contestação posterior em todo guia |
| T4 | Valor pedido maior que o recebido | Teto pelo restante devolvível, em centavos inteiros |
| T5 | Pedido sem compra correspondente / casamento ambíguo | Sem transação localizada ou com >1 candidata: bloqueia |
| T6 | Arquivo importado malicioso (fórmula, JSON duplicado, campo gigante, controle) | Limites 2 MB/5.000 linhas/300 caracteres, esquema fechado, `object_pairs_hook` anti-duplicada, fórmula rejeitada, sem eval/exec |
| T7 | Vazamento de chave/nome em relatório ou trilha | Máscara em toda saída; trilha só com hash PBKDF2 salgado das chaves; exemplos sintéticos |
| T8 | Adulteração/apagamento da trilha para esconder devolução | Cadeia SHA-256 só de acréscimo, `fsync`, verificação aponta o registro quebrado, recusa de acrescentar sobre cadeia quebrada |
| T9 | XSS pelo nome/motivo no relatório HTML e na demo | `html.escape` no Python; `textContent` no JS; CSP `default-src 'none'` no relatório e `connect-src 'none'` na demo |
| T10 | CSV injection ao abrir a exportação em planilha | Célula iniciada por `= + - @` neutralizada com apóstrofo |
| T11 | Pressão social (urgência, conta bloqueada) vencendo a conferência | Sinais de roteiro detectados e nomeados na explicação; veredito não depende deles para bloquear |
| T12 | Cadeia de suprimentos (action/dependência comprometida) | SHA pin + `actions.lock` completo, Dependabot cooldown, Socket Firewall, pip-audit, Trivy, CodeQL, zizmor, Scorecard |
| T13 | Segredo commitado por acidente | Gitleaks (histórico completo, config validada) + TruffleHog verified + pre-commit + secret scanning com push protection |
| T14 | Framing/clickjacking da demo | Frame-buster JS (Pages não permite header); CSP sem `frame-ancestors` em meta (console silencioso) |

## Cobertura por catálogo (A57–A64)

- **A57 — catálogo autoritativo:** ameaças mapeadas ao golpe de referência e ao recorte OWASP aplicável a CLI local + site estático (injeção via arquivo, XSS, CSV injection, adulteração de registro). Sem superfície de servidor, autenticação ou sessão — declarado, não omitido.
- **A58 — ASVS por risco:** nível proporcional a ferramenta local sem conta: validação de entrada, codificação de saída e integridade de registro são os controles centrais, todos com teste.
- **A59 — LLM/agente:** nenhum modelo é chamado; nenhuma entrada vira prompt. N/A por superfície inexistente.
- **A60 — KEV/dependências:** zero dependência de runtime; dev auditado por pip-audit/Trivy/Dependabot com cooldown; lockfile `uv.lock` versionado.
- **A61 — SLSA/proveniência:** build reproduzível via hatchling a partir do fonte; sem artefato binário publicado; actions fixadas por SHA com lockfile verificado no CI.
- **A62 — superfícies:** CLI local, arquivos CSV/JSON, relatório HTML/CSV, demo estática no Pages. Cada uma com trava correspondente no CI (rede, console, CSP).
- **A63 — humano:** a explicação é o controle: linguagem simples, carimbo inequívoco, guia passo a passo e alerta MED — desenhado para o balcão sob pressão, não para especialista.
- **A64 — resposta exercitada:** INCIDENT-RESPONSE.md com roteiro do lojista (contestação posterior) e do mantenedor (vulnerabilidade no projeto); trilha verificável como evidência.

## Canário de detecção (A49)

- **Canary token (A49) plantado em 16/12/2026:** https://v2ojx5lstw9j9c24m34l6l3to.canarytokens.com/ — tripwire de detecção (web bug, memo conforme o repositório); se alguém acessar, o alerta chega ao e-mail do mantenedor. Nunca acessada por nós; a trava `canary-trava` confere a presença aqui e no README sem acessar a URL.

## Fora de escopo / não aplicável

- Servidor, API, conta de usuário, sessão, banco de dados: não existem.
- Integração bancária e execução da devolução: fora por desenho.
- Julgamento jurídico do MED: orientação geral apenas.

## Resposta a incidente

Ver [INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md).

## Canário A49

Canary token (web bug) A49 plantado em 16/12/2026 — tripwire de detecção: https://canarytokens.com/static/1f00egqzo6fe0scv18vuqkd1x/contact.php (URL nunca acessada pela manutenção; o workflow `canary-trava.yml` confere a presença nos dois arquivos e falha se ela sumir em silêncio).

# Privacidade — Devolução Pix Guard — nunca devolva para outra chave

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.
## Registro das operações (art. 37, ESP-13, 2026-12-26)

Fluxo conferido em `src/devolucao_pix_guard/` (`leitura.py`,
`regras.py`, `relatorio.py`, `auditoria.py`): a ferramenta roda na
máquina do lojista, sem rede e sem conta, sobre arquivos que ele mesmo
exporta do banco e dos pedidos recebidos.

| Operação | Dados | Finalidade | Base legal | Compartilhamento | Retenção e medidas |
|---|---|---|---|---|---|
| Ler extrato e pedidos | Nome do pagador, chave Pix, valor, data e identificador da transação | Casar pedido com a transação original | Execução de contrato e prevenção a fraude (art. 7º, V e X) | Nenhum envio; leitura local dos arquivos | Arquivos ficam com o lojista; a ferramenta não copia para fora |
| Decidir e explicar | Chave pedida, sinais de pressão do texto do pedido | Bloquear devolução para outra chave e guiar a devolução pela transação | Prevenção a fraude (art. 7º, X) | Nenhum | Relatório exibe chave mascarada, nunca inteira |
| Trilha de auditoria | Hash da chave com sal e iterações, veredito e data | Provar depois o que foi decidido | Legítimo interesse e prestação de contas (art. 7º, IX) | Nenhum | Hash PBKDF2 com sal por registro, sem a chave em claro |

O controlador dos dados do extrato é o lojista que opera a ferramenta;
este repositório não recebe, não hospeda e não enxerga esses arquivos.

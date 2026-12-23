# Produto: Devolução Pix Guard: nunca devolva para outra chave



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## Árvore de oportunidade e solução (OST, A131)

North Star registrada nesta seção: pedidos de devolução Pix conferidos contra a transação original antes de qualquer devolução, com veredito explicado e trilha registrada. É definição registrada a partir da dor e das funcionalidades reais deste repositório, sem telemetria afirmada e sem número de uso inventado.

Resultado buscado, ligado à North Star: O lojista deixa de devolver para a chave do golpista e de pagar a mesma venda duas vezes quando o MED contesta a compra original.

Oportunidades, a partir da dor real:

1. O golpe da devolução em dobro usa pressa e boa-fé no balcão: Pix entra, pedido urgente pede devolução em outra chave, e depois o MED tira o valor de novo.
2. A defesa conhecida, devolver só pela função da própria transação, falha quando ninguém confere chave por chave.
3. Sem trilha, o lojista não tem prova organizada para apresentar ao banco na contestação.

Soluções comparadas:

| Solução | Veredito | Motivo |
|---|---|---|
| Conferência de cada pedido contra o extrato, com veredito bloqueado ou devolver só pela transação, sinais de pressão e trilha encadeada por hash (adotada) | Adotada | Ataca o ponto exato do golpe, a chave diferente da origem, e ainda produz prova para o MED. |
| Cartaz de aviso no balcão para não devolver em outra chave | Descartada como solução única | Aviso não confere chave, valor duplicado nem contestação já aberta. |
| Devolução automática integrada ao banco | Descartada | Mover dinheiro automaticamente a partir de pedido de WhatsApp é o risco que se quer eliminar. |
| Cadastro de chaves Pix suspeitas compartilhado entre lojas | Adiada | Exige governança, privacidade e validação de denúncia; a conferência local já bloqueia o golpe sem base compartilhada. |

Teste de suposição: Suposição: veredito bloqueado com o motivo em linguagem simples faz o atendente recusar mesmo sob pressão do pedido. Teste: simulações de balcão com os cenários golpe, duplicada e legítimo, medindo a ação escolhida. Limiar declarado como hipótese: pelo menos 9 em 10 recusam o golpe e a duplicada, e pelo menos 8 em 10 devolvem o legítimo só pela função da transação. Abaixo disso, a explicação do bloqueio é reescrita.

## Classificação de Kano (A158)

Origem declarada: hipótese registrada a partir do README e das funcionalidades reais do repositório, sem amostra de clientes e sem coeficiente de satisfação ou de insatisfação inventado. Coeficiente só entra quando houver o par de perguntas funcional e disfuncional aplicado a amostra real. Regra: funcionalidade Obrigatória incompleta reprova o lançamento; Indiferente ou Reversa não entram sem justificativa registrada.

| Funcionalidade | Classe de Kano | Justificativa |
|---|---|---|
| Bloqueio quando a chave pedida difere da origem | Obrigatória | É o golpe central; sem esse bloqueio o produto não existe. |
| Bloqueio de duplicada, de contestada no MED e de valor maior que o recebido | Obrigatória | Cada um desses caminhos paga a venda duas vezes se passar. |
| Orientação de devolver somente pela função da própria transação | Obrigatória | Digitar chave manualmente reabre a porta do golpe mesmo no caso legítimo. |
| Sinais de pressão do texto apontados na explicação | Unidimensional | Reconhecer urgência fabricada melhora a recusa proporcionalmente à clareza. |
| Análise em lote com acúmulo de devoluções da mesma compra | Unidimensional | Dois pedidos parciais só são pegos quando somados. |
| Trilha de auditoria só de acréscimo encadeada por hash | Atrativa | Prova organizada para o banco é ganho que o lojista não esperava de uma conferência. |
| Simulador de balcão com cenários sintéticos no navegador | Atrativa | Treina a equipe sem expor extrato real. |
| Tema visual da loja no simulador | Indiferente | Não altera veredito nem prova. |
| Devolução digitando a chave indicada no pedido | Reversa | É exatamente a ação do golpe; oferecê-la anula a proteção. |

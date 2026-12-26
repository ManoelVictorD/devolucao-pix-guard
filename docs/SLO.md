# SLO e recuperação — Devolução Pix Guard — nunca devolva para outra chave

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.
## Orçamento de erro da guarda de devolução (ESP-10, 2026-12-26)

O serviço medido é a decisão: liberar devolução para chave diferente,
ou bloquear devolução legítima sem explicação, são os dois erros que
custam dinheiro ao lojista. SLO: 99,9% das execuções da suíte de regras
e das verificações da página de demonstração verdes em janela móvel de
30 dias, orçamento de 0,1%. O mantenedor apura a cada release e anota
o consumo aqui, com a versão correspondente.

Estourado o orçamento, param as mudanças de regra e de texto de guia:
nenhum sinal de pressão novo, nenhum ajuste de casamento de transação
e nenhuma reformulação de explicação até a janela se recuperar. Só
passam correção urgente nomeada (bloqueio que falhou, liberação
indevida, relatório expondo chave) e correção de segurança. Quem
decide a retomada é o mantenedor, registrando a apuração neste arquivo.

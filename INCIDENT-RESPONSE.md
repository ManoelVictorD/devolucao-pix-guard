# Resposta a incidente — Devolução Pix Guard

## Para o lojista: contestação (MED) apareceu depois da devolução

1. **Não devolva de novo**, por nenhum canal.
2. Junte: comprovante da devolução feita pela função da transação, a trilha de auditoria (`verificar-auditoria` íntegra) e a conversa do pedido.
3. Responda à contestação dentro do aplicativo/canal oficial do banco, anexando os comprovantes. Nunca pelo link ou número que chamou você.
4. Se a devolução foi feita para chave digitada (fora da transação), fale com o banco imediatamente e registre boletim de ocorrência com a conversa e os comprovantes.
5. Anote prazos que o banco informar; a contestação pode ser pedida em até 80 dias da transação (referência geral).

## Para o lojista: pedido bloqueado que era cliente de verdade

O bloqueio é sobre a **chave**, não sobre a pessoa: devolva pela função da transação original e o dinheiro chega na conta certa do cliente, sem ele precisar informar chave nenhuma.

## Para o mantenedor: vulnerabilidade ou segredo exposto

1. Vulnerabilidade relatada via Private Vulnerability Reporting: confirmar, corrigir, publicar correção e nota no CHANGELOG.
2. Segredo commitado: revogar/rotacionar primeiro, depois limpar histórico; Gitleaks/TruffleHog do CI são a rede de detecção.
3. Workflow/action comprometida: `actions.lock` e pins por SHA limitam o raio; revisar diff de qualquer bump do Dependabot antes de mesclar.
4. Site fora do ar: monitoramento horário abre issue; republicar pelo workflow Pages.

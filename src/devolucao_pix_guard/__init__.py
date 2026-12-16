"""Devolução Pix Guard — trava o golpe da devolução em dobro.

Automação local em português: casa cada pedido de devolução com a transação
original, bloqueia e explica quando a chave pedida difere da origem, guia a
devolução pela função da própria transação e guarda trilha de auditoria
encadeada por hash. Sem rede, sem conta, sem dado real nos exemplos.
"""

__version__ = "1.0.0"

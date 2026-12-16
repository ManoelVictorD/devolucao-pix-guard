# Arquitetura — Devolução Pix Guard

Automação local em Python (zero dependência de runtime) + demonstração estática. Nenhum servidor, nenhuma rede, nenhuma conta.

```
extrato.csv/json ─┐
                  ├─ leitura.py ──► modelos.py ──► regras.py ──► relatorio.py ──► texto/JSON/HTML/CSV
pedidos.csv/json ─┘   (validação     (centavos,     (veredito      (máscara,
                       rigorosa)      chave norm.)   explicado)     escape)
                                                  │
                                                  └─► auditoria.py ──► trilha.jsonl
                                                       (hash chain,    (só acréscimo)
                                                        só hash da chave)
docs/ (GitHub Pages): index.html + styles.css + app.js — mesma regra no navegador,
CSP connect-src 'none', textContent, trilha de sessão em memória.
```

## Módulos

| Módulo | Responsabilidade |
|---|---|
| `modelos.py` | `Transacao`, `PedidoDevolucao`, `Veredito`; normalização/máscara/hash de chave; dinheiro em centavos |
| `leitura.py` | CSV/JSON com limites, esquema fechado, anti-duplicada, anti-fórmula; erros em pt-BR com linha e campo |
| `regras.py` | Casamento pedido↔transação e vereditos; sinais de pressão; guia e alerta MED |
| `auditoria.py` | Trilha JSONL encadeada por SHA-256: registrar, verificar, somar devoluções |
| `relatorio.py` | Texto/JSON/HTML/CSV com máscara, escape e anti CSV-injection |
| `exemplos.py` | Três cenários sintéticos embutidos |
| `cli.py` | `analisar`, `exemplo`, `verificar-auditoria`, `registrar-devolucao`; códigos 0/2/1 |

## Decisões

- **Centavos inteiros, nunca float** para dinheiro; float de JSON só entra se for exato ao centavo.
- **Comparação de chave exata** após normalização; "parecida" bloqueia.
- **Bloqueio é o padrão** quando falta prova (sem transação, ambíguo, contestada): liberar exige casamento e chave iguais.
- **Trilha sem dado pessoal**: hash PBKDF2 com sal por registro das chaves, ids e valores; verificação detecta adulteração, apagamento e reordenação.
- **Demo espelha a regra**, não o código: mesma ordem de vereditos, hash de sessão apenas demonstrativo (a CLI usa PBKDF2-HMAC-SHA256 com sal).

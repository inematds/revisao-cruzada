Mudança: nova função `paginar` para a lista de pedidos da API.

Regras do produto:
- Páginas começam em 1; página inválida (menor que 1) gera `ValueError`.
- `por_pagina` precisa ser positivo e tem limite de `LIMITE_POR_PAGINA` (100): pedido acima disso recebe 100 itens, sem erro.
- `total_paginas`: quantas páginas são necessárias para mostrar todos os itens. Lista vazia tem 0 páginas.
- `tem_proxima` / `tem_anterior`: se existe página depois / antes da atual.
- Página além da última devolve `itens` vazio.

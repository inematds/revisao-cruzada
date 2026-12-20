Mudança: nova função `paginar` para a lista de pedidos da API.

O que ela deve fazer:
- Páginas começam em 1. `pagina` menor que 1 é erro: `ValueError`.
- `por_pagina` precisa ser positivo; acima de `LIMITE_POR_PAGINA` (100) é reduzido para 100, sem erro.
- `total_paginas` é o número de páginas necessárias para mostrar todos os itens (a última pode vir incompleta). Lista vazia tem 0 páginas.
- `tem_proxima` é verdadeiro só quando existe uma página depois da atual; `tem_anterior`, quando existe uma antes.
- Página depois da última devolve `itens` vazio (não é erro).

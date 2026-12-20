Mudança: cache de preços em memória (`CacheTTL`).

O que deve fazer:
- Cada item vale por `ttl_segundos`. Um item **expira exatamente quando completa** `ttl_segundos` (com ttl 60, aos 60 s já não vale).
- O cache guarda no máximo `max_itens`. Cheio, ao entrar uma chave nova, sai a chave **usada há mais tempo** (LRU): tanto `set` quanto `get` contam como uso.
- Regravar uma chave existente atualiza o valor e a validade, sem tirar outra chave.
- `get` de chave ausente ou expirada devolve `padrao`.

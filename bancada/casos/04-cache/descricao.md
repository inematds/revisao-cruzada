Mudança: cache de preços em memória (`CacheTTL`).

Regras do produto:
- Cada item vale `ttl_segundos` a partir de quando foi gravado; completados os `ttl_segundos`, expirou.
- No máximo `max_itens`. Cheio, uma chave nova tira a chave usada há mais tempo (LRU); leitura e gravação contam como uso.
- Regravar uma chave atualiza valor e validade, sem tirar outra chave.
- `get` de chave ausente ou expirada devolve `padrao`.

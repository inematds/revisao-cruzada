"""Cache em memória com validade (TTL) e limite de itens, para as consultas de preço."""
import time
from collections import OrderedDict


class CacheTTL:
    def __init__(self, ttl_segundos, max_itens=1000, relogio=time.monotonic):
        self.ttl = ttl_segundos
        self.max_itens = max_itens
        self.relogio = relogio
        self._d = OrderedDict()

    def set(self, chave, valor):
        if chave in self._d:
            del self._d[chave]
        elif len(self._d) >= self.max_itens:
            self._d.popitem(last=True)
        self._d[chave] = (valor, self.relogio())

    def get(self, chave, padrao=None):
        item = self._d.get(chave)
        if item is None:
            return padrao
        valor, criado = item
        if self.relogio() - criado > self.ttl:
            del self._d[chave]
            return padrao
        return valor

    def __len__(self):
        return len(self._d)

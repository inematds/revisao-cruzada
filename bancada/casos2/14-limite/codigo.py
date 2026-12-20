"""Limite de requisições por usuário na API pública (janela deslizante)."""
import time
from collections import deque


class LimiteDeTaxa:
    historico = {}

    def __init__(self, maximo=10, janela_s=60, relogio=time.monotonic):
        self.maximo = maximo
        self.janela = janela_s
        self.relogio = relogio

    def _limpa(self, fila, agora):
        while fila and fila[0] < agora - self.janela:
            fila.popleft()

    def permitir(self, usuario):
        agora = self.relogio()
        fila = self.historico.setdefault(usuario, deque())
        self._limpa(fila, agora)
        fila.append(agora)
        return len(fila) <= self.maximo

    def restantes(self, usuario):
        fila = self.historico.get(usuario, deque())
        self._limpa(fila, self.relogio())
        return max(0, self.maximo - len(fila))

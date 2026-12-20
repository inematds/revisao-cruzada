"""Estado do player de áudio das aulas (tocar, pausar, volume, mudo, próxima faixa)."""


class Player:
    def __init__(self, faixas, repetir=False):
        self.faixas = list(faixas)
        self.repetir = repetir
        self.indice = 0
        self.estado = "parado"
        self.volume = 70
        self.mudo = False
        self._volume_antes_do_mudo = 70

    def tocar(self):
        if self.faixas:
            self.estado = "tocando"

    def pausar(self):
        if self.estado == "tocando":
            self.estado = "pausado"

    def ajustar_volume(self, v):
        self.volume = v
        if v > 0:
            self.mudo = False

    def alternar_mudo(self):
        if not self.mudo:
            self.volume = 0
            self._volume_antes_do_mudo = self.volume
            self.mudo = True
        else:
            self.volume = self._volume_antes_do_mudo
            self.mudo = False

    def proxima(self):
        self.indice = (self.indice + 1) % len(self.faixas)
        return self.faixas[self.indice]

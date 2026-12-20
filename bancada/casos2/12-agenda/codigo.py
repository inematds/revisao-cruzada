"""Agenda da clínica: horários livres, reserva e cancelamento."""
from datetime import datetime, timedelta

DURACAO = timedelta(minutes=30)
ABRE, FECHA = 8, 18
ALMOCO = (12, 13)
ANTECEDENCIA = timedelta(hours=2)


class Agenda:
    def __init__(self):
        self.reservas = []   # lista de (inicio, fim, paciente)

    def conflita(self, inicio, fim):
        for ini, f, _ in self.reservas:
            if inicio <= f and fim >= ini:
                return True
        return False

    def no_expediente(self, inicio, fim):
        if inicio.hour < ABRE or fim.hour > FECHA or (fim.hour == FECHA and fim.minute > 0):
            return False
        if ALMOCO[0] <= inicio.hour < ALMOCO[1]:
            return False
        return True

    def reservar(self, inicio, paciente, agora):
        fim = inicio + DURACAO
        if inicio - agora < ANTECEDENCIA:
            raise ValueError("reserva precisa de 2 horas de antecedência")
        if not self.no_expediente(inicio, fim) or self.conflita(inicio, fim):
            raise ValueError("horário indisponível")
        self.reservas.append((inicio, fim, paciente))
        return fim

    def cancelar(self, inicio, paciente):
        for r in self.reservas:
            if r[0] == inicio:
                self.reservas.remove(r)
                return True
        return False

    def livres(self, dia, agora):
        saida = []
        t = datetime(dia.year, dia.month, dia.day, ABRE)
        while t + DURACAO <= datetime(dia.year, dia.month, dia.day, FECHA):
            fim = t + DURACAO
            if t - agora >= ANTECEDENCIA and self.no_expediente(t, fim) and not self.conflita(t, fim):
                saida.append(t)
            t += timedelta(minutes=15)
        return saida

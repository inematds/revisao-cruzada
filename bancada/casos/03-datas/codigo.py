"""Leitura de datas digitadas no formulário e contagem de dias úteis do prazo."""
import re
from datetime import date, timedelta

BR = re.compile(r"^(\d{2})/(\d{2})/(\d{2}|\d{4})$")
ISO = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")


def ler_data(texto):
    m = ISO.match(texto)
    if m:
        ano, mes, dia = (int(x) for x in m.groups())
    else:
        m = BR.match(texto)
        if not m:
            raise ValueError(f"formato de data não reconhecido: {texto!r}")
        dia, mes, ano = (int(x) for x in m.groups())
        if ano < 100:
            ano += 1900
    try:
        return date(ano, mes, dia)
    except ValueError:
        return None


def dias_uteis_entre(inicio, fim):
    """Dias úteis (seg a sex) depois de `inicio` até `fim`, contando `fim`."""
    total = 0
    d = inicio
    while d < fim:
        if d.weekday() < 5:
            total += 1
        d += timedelta(days=1)
    return total

"""Normalização do nome do cliente e do endereço (slug) da página dele."""
import re
import unicodedata

PARTICULAS = {"da", "de", "do", "das", "dos", "e"}


def normalizar_nome(texto):
    palavras = texto.strip().split(" ")
    saida = []
    for i, p in enumerate(palavras):
        if p in PARTICULAS and i > 0:
            saida.append(p.lower())
        else:
            saida.append(p.capitalize())
    return " ".join(saida)


def slug(texto, maximo=60):
    s = unicodedata.normalize("NFKD", texto)
    s = s.encode("ascii", "ignore").decode("ascii")
    s = re.sub(r"[^a-z0-9]+", "-", s).lower()
    s = s.strip("-")
    return s[:maximo]

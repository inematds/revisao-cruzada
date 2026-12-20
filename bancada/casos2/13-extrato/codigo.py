"""Importa o extrato do banco (CSV com ;) e calcula o saldo dia a dia."""
import csv
import io
from decimal import Decimal


def ler_valor(texto):
    t = texto.strip().replace("R$", "").strip()
    negativo = t.startswith("-")
    t = t.strip("-()").strip()
    v = Decimal(t.replace(".", "").replace(",", "."))
    return -v if negativo else v


def importar(conteudo_csv):
    leitor = csv.DictReader(io.StringIO(conteudo_csv), delimiter=";")
    vistos = set()
    lancamentos = []
    for linha in leitor:
        chave = (linha["data"], linha["valor"])
        if chave in vistos:
            continue
        vistos.add(chave)
        lancamentos.append({"data": linha["data"], "descricao": linha["descricao"].strip(),
                            "valor": ler_valor(linha["valor"])})
    return lancamentos


def saldo_diario(lancamentos, saldo_inicial=Decimal("0")):
    saldo = saldo_inicial
    por_dia = {}
    for l in sorted(lancamentos, key=lambda l: l["data"]):
        saldo += l["valor"]
        por_dia[l["data"]] = saldo
    return por_dia

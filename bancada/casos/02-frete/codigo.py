"""Cálculo de frete da loja."""
from decimal import Decimal

BASE_POR_REGIAO = {"sudeste": 15.00, "sul_centro": 22.00, "norte_nordeste": 30.00}
POR_KG_EXTRA = 3.45
FRETE_GRATIS_A_PARTIR = 200.00


def regiao(cep):
    digito = int(cep.strip()[0])
    if digito <= 3:
        return "sudeste"
    if digito <= 6:
        return "sul_centro"
    return "norte_nordeste"


def calcular_frete(peso_kg, cep, valor_pedido, expresso=False):
    if peso_kg <= 0:
        raise ValueError("peso inválido")
    if valor_pedido > FRETE_GRATIS_A_PARTIR:
        return Decimal("0.00")
    total = BASE_POR_REGIAO[regiao(cep)]
    if peso_kg > 1:
        kg_extra = int(peso_kg - 1)
        total += kg_extra * POR_KG_EXTRA
    if expresso:
        total *= 1.5
    return Decimal(str(round(total, 2)))

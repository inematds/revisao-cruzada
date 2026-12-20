"""Fechamento do carrinho da loja: promoções, cupom e limite por cliente."""
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP

CENTAVO = Decimal("0.01")
LIMITE_POR_CPF = {"console-x": 2, "placa-rtx": 1}


@dataclass
class Item:
    sku: str
    preco: Decimal
    qtd: int = 1
    promocao_pct: int = 0


@dataclass
class Cupom:
    codigo: str
    tipo: str            # "pct" ou "fixo"
    valor: Decimal
    minimo: Decimal = Decimal("0")


@dataclass
class Carrinho:
    cpf: str
    itens: list = field(default_factory=list)


def preco_linha(item):
    unit = item.preco * (Decimal(100 - item.promocao_pct) / 100)
    return unit * item.qtd


def subtotal(carrinho):
    total = sum((preco_linha(i) for i in carrinho.itens), Decimal("0"))
    return total.quantize(CENTAVO, ROUND_HALF_UP)


def desconto_cupom(carrinho, cupom):
    base = subtotal(carrinho)
    if base < cupom.minimo:
        return Decimal("0")
    if cupom.tipo == "pct":
        return (base * cupom.valor / 100).quantize(CENTAVO, ROUND_HALF_UP)
    return cupom.valor


def conferir_limites(carrinho, compras_anteriores):
    """compras_anteriores: {sku: quantidade já comprada por este CPF}."""
    for item in carrinho.itens:
        limite = LIMITE_POR_CPF.get(item.sku)
        if limite is not None and item.qtd > limite:
            raise ValueError(f"limite de {limite} unidade(s) de {item.sku} por CPF")


def fechar(carrinho, cupom=None, compras_anteriores=None):
    conferir_limites(carrinho, compras_anteriores or {})
    total = subtotal(carrinho)
    if cupom:
        total -= desconto_cupom(carrinho, cupom)
    return total

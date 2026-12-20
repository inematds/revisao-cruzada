"""Divide a conta do restaurante entre as pessoas (exemplo pequeno para as demonstrações dos 4 níveis)."""

from decimal import Decimal, ROUND_HALF_UP


def dividir_conta(total, pessoas, gorjeta_pct=10):
    """Devolve a lista de quanto cada pessoa paga, em reais.

    Regra: a soma das partes tem de dar exatamente o total com gorjeta, sem sobrar nem faltar centavo.
    As contas são feitas em centavos inteiros; o centavo que sobra vai para as primeiras pessoas.
    O total com gorjeta é arredondado uma única vez para o centavo, com meio centavo para cima (ROUND_HALF_UP).
    pessoas < 1 levanta ValueError.
    """
    if pessoas < 1:
        raise ValueError("pessoas deve ser pelo menos 1")
    total_dec = Decimal(str(total))
    gorjeta_dec = Decimal(str(gorjeta_pct))
    com_gorjeta = total_dec * (1 + gorjeta_dec / 100)
    total_centavos = int((com_gorjeta * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    base, resto = divmod(total_centavos, pessoas)
    return [(base + 1) / 100 if i < resto else base / 100 for i in range(pessoas)]

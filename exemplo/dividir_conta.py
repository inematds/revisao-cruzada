"""Divide a conta do restaurante entre as pessoas (exemplo pequeno para as demonstrações dos 4 níveis)."""


def dividir_conta(total, pessoas, gorjeta_pct=10):
    """Devolve a lista de quanto cada pessoa paga, em reais.

    Regra: a soma das partes tem de dar exatamente o total com gorjeta, sem sobrar nem faltar centavo.
    """
    com_gorjeta = total * (1 + gorjeta_pct / 100)
    parte = round(com_gorjeta / pessoas, 2)
    return [parte] * pessoas

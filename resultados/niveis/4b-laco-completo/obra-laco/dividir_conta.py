"""Divide a conta do restaurante entre as pessoas (exemplo pequeno para as demonstrações dos 4 níveis)."""

import operator
from decimal import ROUND_HALF_UP, Decimal

CENTAVO = Decimal("0.01")
ARREDONDAMENTO = ROUND_HALF_UP  # troque por ROUND_HALF_EVEN se preferir arredondamento bancário


def dividir_conta(total, pessoas, gorjeta_pct=10):
    """Devolve a lista de quanto cada pessoa paga, em reais.

    Regra: a soma das partes tem de dar exatamente o total com gorjeta, sem sobrar nem faltar centavo.

    - As contas são feitas em centavos inteiros (Decimal e int, nunca float).
    - O total com gorjeta é arredondado ao centavo uma única vez, com meio para cima
      (ROUND_HALF_UP): 10,005 vira 10,01.
    - O centavo que sobra da divisão vai para as primeiras pessoas da lista.
    - pessoas < 1 gera ValueError; pessoas não inteiro (ex.: 2.5) gera TypeError.
    - Cada parte sai como float com no máximo 2 casas; a exatidão é garantida em
      centavos (Decimal(str(parte)) soma exatamente o total), não na aritmética de float.
    """
    pessoas = operator.index(pessoas)
    if pessoas < 1:
        raise ValueError(f"pessoas precisa ser pelo menos 1, recebido {pessoas}")

    com_gorjeta = Decimal(str(total)) * (1 + Decimal(str(gorjeta_pct)) / 100)
    centavos = int(com_gorjeta.quantize(CENTAVO, rounding=ARREDONDAMENTO) * 100)

    base, resto = divmod(centavos, pessoas)
    partes = [base + 1] * resto + [base] * (pessoas - resto)
    return [float(Decimal(c) / 100) for c in partes]

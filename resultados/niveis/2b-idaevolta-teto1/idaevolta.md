# Nível 2 — Ida e volta (teto de 1 rodadas)

_20/12/2026 16:24_

## A (claude) responde — claude (claude-opus-5-5), 13.7 s

```python
"""Divide a conta do restaurante entre as pessoas (exemplo pequeno para as demonstrações dos 4 níveis)."""

from decimal import Decimal, ROUND_HALF_UP


def dividir_conta(total, pessoas, gorjeta_pct=10):
    """Devolve a lista de quanto cada pessoa paga, em reais.

    Regra: a soma das partes tem de dar exatamente o total com gorjeta, sem sobrar nem faltar centavo.
    """
    if not isinstance(pessoas, int) or pessoas <= 0:
        raise ValueError("pessoas tem de ser um inteiro maior que zero")

    centavo = Decimal("0.01")
    com_gorjeta = (
        Decimal(str(total)) * (100 + Decimal(str(gorjeta_pct))) / 100
    ).quantize(centavo, rounding=ROUND_HALF_UP)

    total_centavos = int(com_gorjeta * 100)
    base, sobra = divmod(total_centavos, pessoas)

    return [
        Decimal(base + (1 if i < sobra else 0)) * centavo
        for i in range(pessoas)
    ]
```

## Rodada 1 — B (gemini) critica — gemini (gemini-4-neon-high), 75.3 s

- **Mudança silenciosa no tipo de retorno (`list[Decimal]` em vez de `list[float]`):** a função original devolve `float`. Passar a devolver `Decimal` quebra chamadores e testes existentes: `Decimal("36.67") == 36.67` é `False`, `round(sum(partes), 2) == 10.10` é `False`, operações com `float` lançam `TypeError` e `json.dumps` falha. O cálculo pode usar `Decimal` internamente para precisão em centavos, mas deve converter as partes de volta para `float` (a menos que o contrato peça explicitamente `Decimal`).
- **`pessoas` booleano não é rejeitado:** em Python `bool` é subclasse de `int`, então `isinstance(True, int)` é `True` e `dividir_conta(100, True)` executa como se fosse `1` em vez de levantar `ValueError`. A validação deve verificar `isinstance(pessoas, bool) or not isinstance(pessoas, int) or pessoas <= 0`.
- **Valores negativos em `total` ou `gorjeta_pct` não são tratados:** entradas como `total < 0` ou `gorjeta_pct < 0` (ex.: `gorjeta_pct=-150`) passam sem erro e devolvem parcelas negativas.

VEREDITO: DIVERGE

> SEM CONSENSO depois de 1 rodadas: parei aqui para não gastar cota. Decida você entre a resposta atual e a última crítica (ou rode de novo com --teto maior).

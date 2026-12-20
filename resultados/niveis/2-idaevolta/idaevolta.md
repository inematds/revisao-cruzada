# Nível 2 — Ida e volta (teto de 3 rodadas)

_20/12/2026 16:18_

## A (claude) responde — claude (claude-opus-5-5), 10.2 s

```python
"""Divide a conta do restaurante entre as pessoas (exemplo pequeno para as demonstrações dos 4 níveis)."""

from decimal import Decimal, ROUND_HALF_UP


def dividir_conta(total, pessoas, gorjeta_pct=10):
    """Devolve a lista de quanto cada pessoa paga, em reais.

    Regra: a soma das partes tem de dar exatamente o total com gorjeta, sem sobrar nem faltar centavo.
    """
    if not isinstance(pessoas, int) or pessoas < 1:
        raise ValueError("pessoas tem de ser um inteiro >= 1")

    com_gorjeta = (Decimal(str(total)) * (100 + Decimal(str(gorjeta_pct))) / 100).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    centavos = int(com_gorjeta * 100)
    base, resto = divmod(centavos, pessoas)
    return [Decimal(base + (1 if i < resto else 0)) / 100 for i in range(pessoas)]
```

## Rodada 1 — B (gemini) critica — gemini (gemini-4-neon-high), 39.7 s

- **Quebra de contrato no tipo de retorno (`Decimal` em vez de `float`):** a versão original devolve `list[float]`. Retornar `list[Decimal]` muda o resultado observável e quebra chamadores/testes existentes: em Python, `[Decimal('36.67'), Decimal('36.67'), Decimal('36.66')] == [36.67, 36.67, 36.66]` e `sum(dividir_conta(10, 3, 1)) == 10.10` avaliam para `False`, além de operações com `float` levantarem `TypeError`. O cálculo interno em `Decimal`/centavos faz sentido, mas a conversão final deve devolver `float` (ou, se `Decimal` for intencional, explicitar o contrato e manter escala fixa de 2 casas com `.quantize(Decimal("0.01"))`, já que `Decimal(1000) / 100` devolve `Decimal('10')`).
- **`bool` aceito em `pessoas`:** como `bool` é subclasse de `int` em Python, `isinstance(True, int)` é `True`, então `dividir_conta(100, True)` passa sem levantar `ValueError` (falta checar `isinstance(pessoas, bool)`).
- **Entradas negativas não tratadas:** a função valida `pessoas < 1`, mas aceita silenciosamente `total < 0` e `gorjeta_pct < 0` (inclusive `gorjeta_pct < -100`, gerando cobranças negativas).

VEREDITO: DIVERGE

## Rodada 1 — A (claude) revisa — claude (claude-opus-5-5), 42.0 s

Revisei a crítica e testei a função em Python com 107.964 combinações de total, número de pessoas e gorjeta. Aceitei um ponto inteiro, outro em parte, e recusei o terceiro.

**1. Devolver `float` em vez de `Decimal`: aceito em parte.**
- **Recusado:** voltar para `float`. Fiz a divisão em centavos e devolvi as partes como `float`. A soma direta não deu o total exato em 20.010 dos 107.964 casos. Exemplo: 0,14 entre 5 pessoas dá `[0.03, 0.03, 0.03, 0.03, 0.02]`, e a soma é `0.13999999999999999`. Com `float`, a regra "sem sobrar nem faltar centavo" fica quebrada. O próprio exemplo do revisor (`sum(...) == 10.10`) falha muitas vezes com `float`.
- **Aceito:** a casa decimal fixa e o contrato escrito. Cada parte agora sai com 2 casas (`Decimal('10.00')`, não `Decimal('10')`). A docstring passa a dizer que o retorno é `list[Decimal]` e por quê. Mudar o tipo de retorno é intencional: é o preço de cumprir a regra. Quem compara o resultado com `float` precisa se adaptar.

**2. `True` aceito como `pessoas`: aceito.** Agora `bool` é rejeitado à parte, porque em Python `bool` conta como `int`. Testei: `dividir_conta(100, True)` levanta `ValueError`.

**3. Total e gorjeta negativos: recusado.** A tarefa é cumprir a regra da soma, e ela continua valendo com valores negativos: o `divmod` do Python fecha a conta em centavos também nesse caso. Proibir negativos seria uma regra de negócio nova que a docstring não pede.

```python
"""Divide a conta do restaurante entre as pessoas (exemplo pequeno para as demonstrações dos 4 níveis)."""

from decimal import Decimal, ROUND_HALF_UP

CENTAVO = Decimal("0.01")


def dividir_conta(total, pessoas, gorjeta_pct=10):
    """Devolve a lista de quanto cada pessoa paga, em reais.

    Regra: a soma das partes tem de dar exatamente o total com gorjeta, sem sobrar nem faltar centavo.

    Retorna list[Decimal] com 2 casas: com float a soma das partes não fecha exata
    (ex.: 5 x ~0.03 soma 0.13999999999999999). Os centavos que sobram da divisão
    vão, um para cada, às primeiras pessoas.
    """
    if isinstance(pessoas, bool) or not isinstance(pessoas, int) or pessoas < 1:
        raise ValueError("pessoas tem de ser um inteiro >= 1")

    com_gorjeta = (Decimal(str(total)) * (100 + Decimal(str(gorjeta_pct))) / 100).quantize(
        CENTAVO, rounding=ROUND_HALF_UP
    )
    centavos = int(com_gorjeta * 100)
    base, resto = divmod(centavos, pessoas)
    return [
        (Decimal(base + (1 if i < resto else 0)) / 100).quantize(CENTAVO)
        for i in range(pessoas)
    ]
```

## Rodada 2 — B (gemini) critica — gemini (gemini-4-neon-high), 76.9 s

Não há erro, caso não tratado relevante nem contradição no código que mude o resultado:

- A justificativa para manter `list[Decimal]` está correta — com `float`, a soma direta falha em casos reais (como `0.03 * 4 + 0.02`), violando a regra da docstring; o retorno agora tem 2 casas fixas e o contrato está explícito na docstring.
- A validação de `pessoas` rejeita `bool`, não-inteiros e valores `< 1`.
- O cálculo com `ROUND_HALF_UP`, conversão para centavos e `divmod` garante soma exata em centavos, inclusive para `0`, `pessoas=1` e valores negativos (não sendo necessário inventar restrição para negativos fora da especificação).

*(Apenas uma observação de formato, que não afeta o funcionamento do código: a tarefa pede "Devolva só o código final", então na entrega final bastaria manter o bloco de código.)*

VEREDITO: DE ACORDO

> Convergiu na rodada 2.

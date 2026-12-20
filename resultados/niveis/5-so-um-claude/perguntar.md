# Nível 1 — Perguntar (segunda opinião às cegas)

_20/12/2026 16:24_

## A (claude) faz a tarefa — claude (claude-opus-5-5), 20.8 s

Não cumpre. Rodei cada caso abaixo para confirmar.

**1. Cobra centavo a mais quando a divisão não é exata e o arredondamento sobe**
`dividir_conta(100, 3)` devolve `[36.67, 36.67, 36.67]`. A soma dá 110,01, mas o total com gorjeta é 110,00.

**2. Falta centavo quando o arredondamento desce**
`dividir_conta(10, 3, 0)` devolve `[3.33, 3.33, 3.33]`. A soma dá 9,99, mas o total é 10,00.

A causa dos casos 1 e 2 é a mesma: a função dá a mesma parte arredondada para todos e nunca distribui o resto.

**3. Com float, "exatamente" falha mesmo quando os centavos batem**
- `dividir_conta(0.3, 3, 0)` devolve `[0.1, 0.1, 0.1]`, e a soma dá `0.30000000000000004`, que é diferente de `0.3`.
- `dividir_conta(100, 1)` devolve `[110.0]`, mas `com_gorjeta` vale `110.00000000000001`, então a comparação dá falso.

**4. O total com gorjeta nunca é arredondado para centavos**
`dividir_conta(10.05, 1)` dá um total de 11,055, que não é um valor em reais. A parte vira 11,06 e a regra fica impossível de cumprir. A função não define se a gorjeta arredonda para cima ou para baixo.

**5. Número de pessoas inválido**
- `dividir_conta(100, 0)` lança `ZeroDivisionError`.
- `dividir_conta(10, -2)` devolve `[]`, uma soma de 0 para uma conta de 11.
- `dividir_conta(100, 2.5)` lança `TypeError`, porque não dá para multiplicar uma lista por float.

**Correção mínima:**
1. Trabalhar em centavos inteiros (ou `Decimal`).
2. Arredondar o total com gorjeta uma vez só.
3. Calcular `base, resto = divmod(centavos, pessoas)`.
4. Dar `base + 1` às primeiras `resto` pessoas e `base` às outras.
5. Validar `pessoas` como inteiro ≥ 1.

## B (claude) faz a mesma tarefa sem ver A — claude (claude-opus-5-5), 22.4 s

Não. A função não cumpre a regra. Rodei cada um destes exemplos para confirmar:

| # | Defeito | Entrada | Resultado |
|---|---|---|---|
| 1 | **Arredonda cada parte do mesmo jeito.** Quando a divisão não fecha em centavos, a soma passa do total. | `dividir_conta(100, 3)` | `[36.67]*3`, soma **110.01** em vez de 110.00 (sobra 1 centavo) |
| 2 | Mesmo problema, agora faltando | `dividir_conta(10, 3, 0)` | `[3.33]*3`, soma **9.99** em vez de 10.00 (falta 1 centavo) |
| 3 | **Usa `float` para dinheiro.** Mesmo quando a conta fecha, a soma não dá exatamente o total. | `dividir_conta(0.3, 3, 0)` | soma `0.30000000000000004` ≠ `0.3` |
| 4 | O próprio total com gorjeta já sai errado em float | `dividir_conta(100, 2)` | total calculado `110.00000000000001`; a soma `110.0` não bate com `==` |
| 5 | **O total com gorjeta não é arredondado para centavos**, então nenhuma soma de centavos pode chegar nele | `dividir_conta(10.05, 1)` | total `11.055`, lista `[11.06]` |
| 6 | **`pessoas = 0` não é validado** | `dividir_conta(100, 0)` | `ZeroDivisionError` |
| 7 | **`pessoas` negativo não é validado** | `dividir_conta(100, -2)` | devolve `[]`, ninguém paga e somem 110 reais |
| 8 | **`pessoas` não inteiro não é validado** | `dividir_conta(100, 2.5)` | `TypeError` |

**Correção mínima:**
- Fazer as contas em centavos inteiros (ou `Decimal`).
- Arredondar o total com gorjeta uma vez só.
- Dividir com `divmod(total_centavos, pessoas)` e dar +1 centavo às primeiras `resto` pessoas.
- Exigir que `pessoas` seja um `int` ≥ 1.

Assim a soma das partes sempre dá o total.

## A (claude), sessão nova, compara as duas — claude (claude-opus-5-5), 27.3 s

Rodei todos os exemplos das duas respostas e todos dão o resultado que elas dizem.

**(1) Onde concordam**
- O veredito: a função não cumpre a regra.
- Os defeitos são os mesmos nas duas:
  - cada parte é arredondada igual e o resto nunca é repartido, então sobra centavo em `(100, 3)` (soma 110,01) e falta em `(10, 3, 0)` (soma 9,99);
  - por usar float, a comparação com `==` falha mesmo quando os centavos batem: `(0.3, 3, 0)` soma `0.30000000000000004`, e `100 * 1.1` dá `110.00000000000001`;
  - o total com gorjeta não é arredondado para centavos: `(10.05, 1)` dá `11.055…`;
  - `pessoas` não é validado: com 0 dá `ZeroDivisionError`, com negativo devolve `[]`, com 2,5 dá `TypeError`.
- A correção é a mesma: contas em centavos inteiros (ou `Decimal`), um único arredondamento, `divmod` e +1 centavo para as primeiras `resto` pessoas, e `pessoas` como `int` ≥ 1.

**(2) Onde divergem**
Não há divergência de fato. Só mudam os exemplos, e todos funcionam:
- Para o total em float, a 1 usa `(100, 1)` e a 2 usa `(100, 2)`. Nos dois casos a soma `110.0` é diferente de `110.00000000000001`.
- Para `pessoas` negativo, a 1 usa `(10, -2)` (somem 11 reais) e a 2 usa `(100, -2)` (somem 110).
- A 2 escreve o total de `(10.05, 1)` como `11.055`; o valor real é `11.055000000000001`. Isso não muda a conclusão.

A forma é diferente: a 1 junta os defeitos por causa e diz que os casos 1 e 2 vêm do mesmo erro; a 2 dá uma linha por defeito numa tabela. A 2 acaba contando 8 defeitos onde há uns 5 de verdade.

**(3) O que só uma delas viu**
- Só a 1 nota que o enunciado não diz se a gorjeta arredonda para cima ou para baixo.
- A 2 não traz nenhum defeito que a 1 não tenha.
- Nenhuma das duas falou de:
  - `total` ou `gorjeta_pct` negativos, que a função aceita sem reclamar;
  - `pessoas=True`, que passa como 1;
  - que a função corrigida ainda precisa devolver `Decimal` ou centavos inteiros, porque devolver float voltaria a quebrar o "exatamente".

**Resumo:** as duas estão corretas e são equivalentes. A 1 vai um pouco além por apontar a causa comum e o arredondamento da gorjeta que o enunciado deixa em aberto.

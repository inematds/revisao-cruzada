# Nível 1 — Perguntar (segunda opinião às cegas)

_20/12/2026 16:18_

## A (claude) faz a tarefa — claude (claude-opus-5-5), 21.5 s

Não, a função não cumpre a regra. Rodei cada exemplo abaixo.

**1. Todo mundo paga a mesma parte arredondada, então sobra ou falta centavo.**
Quando o valor não divide certinho, a diferença do arredondamento se multiplica pelo número de pessoas.
- `dividir_conta(100, 3)`: devolve `[36.67, 36.67, 36.67]`, que soma 110,01 em vez de 110,00. **Sobra 1 centavo.**
- `dividir_conta(100, 3, 0)`: devolve `[33.33, 33.33, 33.33]`, que soma 99,99 em vez de 100,00. **Falta 1 centavo.**
- `dividir_conta(10, 6, 0)`: devolve `[1.67, ...]`, que soma 10,02. **Sobram 2 centavos.**

**2. O total com gorjeta não é arredondado para centavos e usa `float`.**
- `dividir_conta(100, 3)`: o total com gorjeta calculado é `110.00000000000001`. Nenhuma lista em centavos soma exatamente isso.
- `dividir_conta(0.05, 1)`: o total com gorjeta é 0,055, que não existe em centavos. A função devolve `[0.06]`, e a regra fica impossível de cumprir.
- Mesmo com as partes certas, somar `float` pode errar: `sum([0.1]*3)` dá `0.30000000000000004`.

**3. A função não valida o número de pessoas.**
- `dividir_conta(100, 0)` quebra com `ZeroDivisionError`.
- `dividir_conta(100, -2)` devolve `[]`, que soma 0 em vez de 110.
- `dividir_conta(100, 2.5)` quebra com `TypeError`, porque não dá para multiplicar uma lista por número quebrado.

**Correção mínima:**
1. Fazer a conta em centavos inteiros (ou com `Decimal`) e arredondar o total com gorjeta uma vez só.
2. Dividir com `divmod(total_centavos, pessoas)`.
3. Dar 1 centavo a mais para as primeiras `resto` pessoas.
4. Recusar `pessoas` que não seja um inteiro maior ou igual a 1.

Assim a soma fecha sempre no total.

## B (codex) faz a mesma tarefa sem ver A — codex (gpt-6.3-astra), 16.3 s

**Não.** A função apresenta os seguintes defeitos:

| Defeito | Entrada | Resultado |
|---|---|---|
| Falta um centavo | `dividir_conta(10, 3, 0)` | `[3.33, 3.33, 3.33]` soma R$ 9,99 |
| Sobra um centavo | `dividir_conta(20, 3, 0)` | `[6.67, 6.67, 6.67]` soma R$ 20,01 |
| Imprecisão de `float` | `dividir_conta(0.30, 3, 0)` | A soma é `0.30000000000000004` |
| Gorjeta gera fração de centavo sem regra de arredondamento | `dividir_conta(10.05, 1, 10)` | Total matemático de R$ 11,055, impossível de representar em centavos |
| Divisão por zero | `dividir_conta(100, 0)` | `ZeroDivisionError` |
| Quantidade negativa de pessoas | `dividir_conta(100, -2)` | Retorna `[]`, cuja soma é zero |

**Correção:** validar a quantidade de pessoas, calcular o total em centavos com arredondamento definido e distribuir o resto da divisão entre os participantes usando `divmod`.

## A (claude), sessão nova, compara as duas — claude (claude-opus-5-5), 27.5 s

Rodei todas as entradas das duas respostas em Python. **Todos os resultados que elas citam batem.** Nenhuma tem erro de fato. As diferenças estão em quanto cobrem e na precisão de um detalhe.

**(1) Onde concordam**
- A função não cumpre a regra.
- Partes iguais arredondadas fazem sobrar ou faltar centavo: R1 com `(100,3)` e `(100,3,0)`, R2 com `(10,3,0)` e `(20,3,0)`.
- Somar `float` não dá exato.
- A gorjeta gera fração de centavo, e a função não diz como arredondar: R1 com `(0.05,1)` → 0,055, R2 com `(10.05,1,10)` → 11,055.
- `pessoas=0` dá `ZeroDivisionError`.
- `pessoas=-2` devolve `[]`, que soma 0.
- A correção é a mesma: contar em centavos, usar `divmod` e distribuir o resto.

**(2) Onde divergem**
Não há contradição de fato, só um detalhe de precisão:
- A R2 diz que `(20,3,0)` "soma R$ 20,01". O `sum()` real dá `20.009999999999998`. O defeito existe, mas o número exato é outro, e isso é um segundo exemplo do próprio problema de `float` que ela aponta.
- No exemplo de `float`, a R2 é melhor: mostra o erro numa chamada real da função, `(0.30,3,0)`. A R1 usa um `sum([0.1]*3)` solto, sem passar pela função.

**(3) O que só uma viu**
- **Só a R1:**
  - `pessoas=2.5` quebra com `TypeError`.
  - O erro cresce com o número de pessoas: `(10,6,0)` sobra 2 centavos. Isso mostra que não é sempre "1 centavo".
  - O total com gorjeta já sai torto antes da divisão: `100*1.1` dá `110.00000000000001`.
  - A correção é mais concreta: dar +1 centavo às primeiras `resto` pessoas e recusar `pessoas` que não seja inteiro ≥ 1.
- **Só a R2:** nada de novo em defeitos. A vantagem dela é a forma: a tabela é mais fácil de ler.

**Veredito:** as duas estão certas. A R1 é mais completa: tem um defeito a mais e uma correção que dá para seguir. A R2 é mais enxuta e tem o melhor exemplo de `float`.

# Nível 4 — Laço (plano × crítica até 3 rodadas, execução, auditor de contexto limpo)

_20/12/2026 16:24_

## 1. A (claude) planeja — claude (claude-opus-5-5), 15.8 s

# Plano para corrigir `dividir_conta`

1. **Completar a docstring.** Hoje ela só diz que a soma tem de bater com o total. Vou escrever nela as três regras do pedido: a conta é feita em centavos inteiros, o centavo que sobra vai para as primeiras pessoas, e `pessoas < 1` gera `ValueError`.

2. **Validar a entrada logo no começo.** Se `pessoas < 1`, a função gera `ValueError` antes de qualquer conta. Isso também acaba com a divisão por zero que existe hoje.

3. **Passar para centavos inteiros.** Converto `total` com `Decimal(str(total))` e calculo a gorjeta também em `Decimal`. O total com gorjeta é arredondado uma única vez para centavos inteiros, com meio centavo arredondando para cima (`ROUND_HALF_UP`). Daí em diante não entra mais nenhum float.

4. **Dividir com resto.** Uso `base, resto = divmod(centavos, pessoas)`. As `resto` primeiras pessoas pagam `base + 1` e as outras pagam `base`.

5. **Devolver em reais.** Cada parte volta como reais com 2 casas, usando `Decimal(c) / 100`. A soma das partes fica exatamente igual ao total com gorjeta.

6. **Escrever `test_dividir_conta.py` com pytest.** Os casos:
   - divisão exata: 100 para 4 com 10% dá 4 × 27,50;
   - sobra de centavo: 100 para 3 com 10% dá 36,67 + 36,67 + 36,66, com a sobra na frente;
   - a soma das partes é igual ao total com gorjeta em vários valores "chatos", como 0,10, 33,33 e 99,99;
   - 1 pessoa paga tudo;
   - gorjeta de 0%;
   - `pessoas = 0` e `pessoas = -1` geram `ValueError`;
   - mais pessoas do que centavos: por exemplo 0,05 para 10, em que algumas pagam 0,00.

7. **Rodar `pytest -q`** e mostrar o resultado real.

**Para você decidir antes do código:**
- **Tipo do retorno:** `Decimal`, que é exato, ou `float` arredondado, que é mais simples de imprimir. Recomendo `Decimal`.
- **Arredondamento da gorjeta:** meio centavo para cima, ou arredondamento bancário (`ROUND_HALF_EVEN`). Recomendo meio centavo para cima.

## 2.1 B (codex) ataca o plano — codex (gpt-6.3-astra), 21.2 s

- **Contrato de retorno:** trocar `float` por `Decimal` pode quebrar consumidores existentes. Preserve o tipo original, salvo exigência explícita.
- **Arredondamento sem teste decisivo:** R$ 0,15 com 10% resulta em R$ 0,17 com `HALF_UP` e R$ 0,16 com `HALF_EVEN`. Teste a política escolhida.
- **Duas casas decimais:** `Decimal(2750) / 100` produz `27.5`. Use `quantize(Decimal("0.01"))` se duas casas forem obrigatórias.
- **Teste de distribuição incompleto:** para R$ 0,05 entre 10 pessoas, explicite gorjeta zero e confira exatamente cinco parcelas de R$ 0,01 seguidas de cinco de R$ 0,00.
- **Caso esquecido:** total zero deve produzir uma parcela zero por pessoa.

VEREDITO: DIVERGE

## 2.1 A (claude) reescreve o plano — claude (claude-opus-5-5), 20.8 s

# Plano revisado para corrigir `dividir_conta`

0. **Ler o `dividir_conta.py` atual antes de mexer.** Anoto a assinatura, o nome e o formato da gorjeta (10 ou 0,10), o tipo que a função devolve hoje e o texto da docstring. O pedido diz que a regra já está na docstring. Então não vou reescrevê-la: só completo o que faltar das três regras (centavos inteiros, sobra para as primeiras pessoas, `ValueError` quando `pessoas < 1`).

1. **Validar a entrada logo no começo.** Se `pessoas < 1`, a função gera `ValueError` antes de qualquer conta. Isso também acaba com a divisão por zero que existe hoje.

2. **Fazer a conta em centavos inteiros.** Converto `total` e a gorjeta com `Decimal(str(...))`. O total com gorjeta é arredondado uma única vez para centavos inteiros, com meio centavo para cima (`ROUND_HALF_UP`). A partir daí só entram inteiros, nenhum float.

3. **Dividir com resto.** Uso `base, resto = divmod(centavos, pessoas)`. As `resto` primeiras pessoas pagam `base + 1` e as outras pagam `base`.

4. **Manter o tipo de retorno de hoje.** Se a função devolve `float`, cada parte volta como `round(c / 100, 2)`, que é o float mais próximo de 36,67 e igual ao literal `36.67`. Não troco para `Decimal`, para não quebrar quem já usa a função. Se o retorno atual já for `Decimal`, uso `(Decimal(c) / 100).quantize(Decimal("0.01"))`, para sair `27.50` e não `27.5`.

5. **Escrever `test_dividir_conta.py` com pytest.** Os testes comparam cada parte exatamente. A soma é conferida em centavos (`round(p * 100)`), porque somar floats não é exato. Os casos:
   - divisão exata: 100 para 4 com 10% dá `[27.50] * 4`;
   - sobra de centavo: 100 para 3 com 10% dá `[36.67, 36.67, 36.66]`, com a sobra na frente;
   - soma em centavos igual ao total com gorjeta, para 0,10, 33,33 e 99,99 em várias quantidades de pessoas;
   - teste da regra de arredondamento: 0,15 com 10% para 1 pessoa dá `[0.17]`. Com o arredondamento bancário daria 0,16, então esse caso prova qual regra está valendo;
   - 1 pessoa paga tudo;
   - gorjeta de 0%;
   - mais pessoas do que centavos: 0,05 para 10 com gorjeta zero explícita dá exatamente `[0.01] * 5 + [0.00] * 5`;
   - total zero: 0 para 3 dá `[0.0, 0.0, 0.0]`;
   - `pessoas = 0` e `pessoas = -1` geram `ValueError` (com `pytest.raises`);
   - o tipo de cada parte é o mesmo que a função devolvia antes.

6. **Rodar `pytest -q`** e mostrar o resultado real, inclusive se algum teste falhar.

**Uma decisão sua antes do código:** a regra de arredondamento da gorjeta. Recomendo meio centavo para cima (`ROUND_HALF_UP`, 0,15 + 10% = 0,17). Se preferir o arredondamento bancário (`ROUND_HALF_EVEN`, dá 0,16), troco a regra e o valor esperado no teste do passo 5. O tipo de retorno deixou de ser decisão: fica o atual.

## 2.2 B (codex) ataca o plano — codex (gpt-6.3-astra), 18.8 s

- **Arredondamento sem respaldo.** `ROUND_HALF_UP` é uma escolha adicional. Confira se a docstring ou os testes existentes já estabelecem outra regra antes de adotá-la.
- **Teste incompatível com `Decimal`.** Se o retorno atual for `Decimal`, comparar diretamente com o literal `36.67` falha. Os valores esperados precisam acompanhar o tipo de retorno.
- **Falta testar uma sobra de exatamente um centavo.** R$ 10,00 para 3 pessoas, sem gorjeta, deve produzir `[3.34, 3.33, 3.33]`.
- **Falta testar uma gorjeta diferente de 0% e 10%.** Uma implementação que fixe 10% sempre que houver gorjeta passaria nos casos propostos.

VEREDITO: DIVERGE

## 2.2 A (claude) reescreve o plano — claude (claude-opus-5-5), 22.8 s

# Plano revisado para corrigir `dividir_conta`

0. **Ler o que já existe antes de mexer.** Leio o `dividir_conta.py` atual e anoto a assinatura, o formato da gorjeta (10 ou 0,10), o tipo que a função devolve hoje e o texto da docstring. Se já houver um `test_dividir_conta.py` ou outro teste, leio também. A docstring continua como está; só completo o que faltar das três regras (centavos inteiros, sobra para as primeiras pessoas, `ValueError` quando `pessoas < 1`).

1. **Escolher a regra de arredondamento com base no que existe.** Se a docstring ou algum teste já fixar uma regra (meio centavo para cima, bancário ou truncar), uso essa regra. Se nada fixar, paro e pergunto antes de escrever código. Minha sugestão é meio centavo para cima (`ROUND_HALF_UP`), mas é uma escolha minha, não um requisito do pedido.

2. **Validar a entrada logo no começo.** Se `pessoas < 1`, a função gera `ValueError` antes de qualquer conta. Isso também acaba com a divisão por zero de hoje.

3. **Fazer a conta em centavos inteiros.** Converto `total` e a gorjeta com `Decimal(str(...))`. O total com gorjeta é arredondado uma única vez para centavos inteiros, pela regra do passo 1. A partir daí só entram inteiros.

4. **Dividir com resto.** Uso `base, resto = divmod(centavos, pessoas)`. As `resto` primeiras pessoas pagam `base + 1` e as outras pagam `base`.

5. **Manter o tipo de retorno de hoje.** Se a função devolve `float`, cada parte volta como `round(c / 100, 2)`. Se devolve `Decimal`, volta como `(Decimal(c) / 100).quantize(Decimal("0.01"))`.

6. **Escrever `test_dividir_conta.py` com pytest, com valores esperados que sirvam para qualquer tipo de retorno.**
   - Um helper `em_centavos(p) = int(Decimal(str(p)) * 100)` funciona com `float` e com `Decimal`. Os valores esperados ficam em centavos inteiros (por exemplo `[3667, 3667, 3666]`), então nenhum teste compara `Decimal` com o literal `36.67`.
   - Um teste à parte confere que cada parte tem o mesmo tipo que a função devolvia antes.
   - Os casos (a gorjeta vai no formato que o passo 0 encontrar):
     - divisão exata: 100 para 4 com 10% dá `[2750] * 4`;
     - sobra de dois centavos: 100 para 3 com 10% dá `[3667, 3667, 3666]`;
     - **sobra de exatamente um centavo:** 10,00 para 3 sem gorjeta dá `[334, 333, 333]`;
     - **gorjeta diferente de 0% e 10%:** 100 para 3 com 15% dá `[3834, 3833, 3833]`. Isso pega uma implementação que fixe 10%;
     - a soma das partes em centavos é igual ao total com gorjeta, para 0,10, 33,33 e 99,99 com 1, 2, 3, 7 e 10 pessoas;
     - regra de arredondamento: 0,15 com 10% para 1 pessoa. O valor esperado segue a regra do passo 1: 17 com meio centavo para cima, 16 com o bancário;
     - 1 pessoa paga tudo;
     - gorjeta de 0%;
     - mais pessoas do que centavos: 0,05 para 10 sem gorjeta dá `[1] * 5 + [0] * 5`;
     - total zero: 0 para 3 dá `[0, 0, 0]`;
     - `pessoas = 0` e `pessoas = -1` geram `ValueError` (com `pytest.raises`).

7. **Rodar `pytest -q`** e mostrar o resultado real, inclusive se algum teste falhar.

**Decisão sua:** só preciso que você escolha se o passo 0 não encontrar a regra de arredondamento na docstring nem nos testes. Nesse caso, meio centavo para cima ou bancário?

## 2.3 B (codex) ataca o plano — codex (gpt-6.3-astra), 11.1 s

- **Passo 1:** parar para perguntar sobre arredondamento bloqueia desnecessariamente a entrega. Se o contrato for omisso, adote `ROUND_HALF_UP` e documente a escolha.
- **Passo 6:** `int(Decimal(str(p)) * 100)` trunca frações de centavo. Uma parcela incorreta de `3.349` passaria como `334`. Verifique a integralidade antes da conversão.
- **Arredondamento:** `0,15` com 10% distingue meio para cima de bancário, mas não distingue bancário de truncamento. Acrescente `0,25` com 10%, que resulta em 28 centavos no bancário e 27 no truncamento.
- **Conservação da soma:** use totais esperados previamente calculados, evitando reproduzir no teste a mesma lógica da implementação.

VEREDITO: DIVERGE

> Plano SEM CONSENSO depois de 3 rodadas: parei antes de executar. Decida você (ou rode de novo com --seguir-sem-acordo para executar o último plano mesmo assim).

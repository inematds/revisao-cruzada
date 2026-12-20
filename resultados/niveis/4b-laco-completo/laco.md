# Nível 4 — Laço (plano × crítica até 3 rodadas, execução, auditor de contexto limpo)

_20/12/2026 16:31_

## 1. A (claude) planeja — claude (claude-opus-5-5), 15.5 s

# Plano: corrigir `dividir_conta`

**Observação:** a docstring atual só fala em "soma exata". As regras dos centavos inteiros, do centavo que sobra e do `ValueError` estão só no seu pedido. No passo 6 eu as escrevo na docstring.

1. **Validar a entrada primeiro.** Se `pessoas < 1`, levanta `ValueError`. Se `pessoas` não for inteiro (por exemplo `2.5`), também levanta `ValueError`, porque não existe meia pessoa. O tipo `bool` fica recusado do mesmo jeito.
2. **Passar o total para centavos inteiros.** Converto com `Decimal(str(total))` para evitar o erro do `float` (`0.1 + 0.2`) e depois para `int` de centavos.
3. **Calcular a gorjeta em centavos.** Faço `total_centavos * gorjeta_pct / 100` e arredondo meio para cima (ROUND_HALF_UP), que é o arredondamento de caixa. Nada de `round()` do Python, que arredonda para o par. Isso dá o `total_com_gorjeta_centavos`.
4. **Dividir com resto.** Uso `base, resto = divmod(total_com_gorjeta_centavos, pessoas)`. As primeiras `resto` pessoas recebem `base + 1` centavo e as demais recebem `base`.
5. **Devolver em reais.** Converto cada parte com `Decimal(centavos) / 100`, que é exato. A recomendação é devolver `Decimal` e não `float`, para a soma bater sempre. Se você preferir manter `float`, aviso: a soma de floats pode dar algo como `33.330000000000005`, e aí o teste tem que comparar em centavos.
6. **Atualizar a docstring** com as três regras: centavos inteiros, centavo que sobra para as primeiras pessoas e `ValueError` quando `pessoas < 1`.
7. **Escrever `test_dividir_conta.py` (pytest)** com estes casos:
   - divisão exata: 100 para 4 pessoas com 10% dá 4 × 27,50;
   - divisão com sobra: 100 para 3 pessoas com 10% (110,00) dá 36,67, 36,67 e 36,66, e as primeiras recebem mais;
   - a soma é igual ao total com gorjeta em vários casos, incluindo valores problemáticos em float como 0,10 e 33,33;
   - 1 pessoa recebe tudo;
   - `gorjeta_pct=0`;
   - arredondamento da gorjeta meio para cima;
   - `pessoas` igual a 0 ou negativo levanta `ValueError`;
   - partes nunca diferem em mais de 1 centavo e estão em ordem decrescente.
8. **Verificar:** rodo `pytest -q` e só dou como pronto com a suíte toda verde. Relato a saída real.

Antes de escrever o código, preciso que você confirme dois pontos: retorno em `Decimal` (o que recomendo) ou `float`, e arredondamento da gorjeta meio para cima.

## 2.1 B (codex) ataca o plano — codex (gpt-6.3-astra), 10.0 s

- **Passo 2:** converter para `int` pode truncar centavos. Falta definir o tratamento de valores como `10.999`.
- **Passo 3:** usar `/ 100` com inteiros produz `float`, contrariando a exigência de precisão. `ROUND_HALF_UP` também é uma decisão não especificada.
- **Passo 5:** trocar o retorno para `Decimal` pode quebrar consumidores existentes. Falta verificar o contrato original da função.
- **Passo 7:** faltam testes para total zero, menos centavos que pessoas (`0,02` para 3) e entradas não inteiras ou booleanas rejeitadas pelo passo 1.
- **Confirmação desnecessária:** verificar a implementação e os testes existentes antes de transferir decisões de compatibilidade ao usuário.

VEREDITO: DIVERGE

## 2.1 A (claude) reescreve o plano — claude (claude-opus-5-5), 43.8 s

# Plano revisado: corrigir `dividir_conta`

**O que encontrei no repositório:** a pasta `/tmp/rc-kmbxt3lh` está vazia. Não tem `dividir_conta.py`, nenhum teste e nenhum código que chame a função. Por isso o contrato que vale é o da versão original que veio na tarefa: mesma assinatura e mesmo tipo de retorno. Não fica nenhuma decisão de compatibilidade para você.

1. **Guardar a versão original como ponto de partida.** Gravo `dividir_conta.py` exatamente como veio na tarefa e faço um commit. Assim a correção aparece num diff limpo. A assinatura `dividir_conta(total, pessoas, gorjeta_pct=...)` e o retorno continuam iguais.

2. **Validar a entrada antes de qualquer conta.**
   - `pessoas` do tipo `bool`, ou que não seja `int`, gera `ValueError`, porque não existe meia pessoa.
   - `pessoas < 1` gera `ValueError`.

3. **Passar o total para centavos sem cortar nada.** Uso `Decimal(str(total))`, o que evita o erro do float em casos como `0.1 + 0.2`.
   - Valor com mais de 2 casas decimais, como `10.999`, gera `ValueError`. Esse valor não existe em dinheiro, e arredondar sem avisar esconderia um erro de quem chamou.
   - Valor válido vira `int(d * 100)`, que é exato porque já tem no máximo 2 casas.

4. **Calcular a gorjeta só com `Decimal`.** A conta é `Decimal(total_centavos) * Decimal(str(gorjeta_pct)) / Decimal(100)`. Depois arredondo para um centavo inteiro com `quantize(Decimal(1), ROUND_HALF_UP)`.
   - Em nenhum momento entra `float` nem `/` entre inteiros.
   - A regra de arredondamento não foi especificada, e eu fico com meio centavo para cima, que é o arredondamento de caixa. Ela só muda o resultado quando sobra exatamente meio centavo. Fica escrita na docstring e tem teste próprio. Se você quiser outra, troco uma constante.

5. **Dividir com resto.** `base, resto = divmod(total_com_gorjeta_centavos, pessoas)`. As primeiras `resto` pessoas recebem `base + 1` centavo e as demais recebem `base`. A soma dá exata em centavos.

6. **Devolver no mesmo tipo da original.** Se a original devolve `float`, cada parte sai como `float(Decimal(c) / 100)`. Esse é o float mais próximo do valor com 2 casas, então quem já usa a função não quebra. A garantia de soma exata vale em centavos, e é isso que os testes conferem. Trocar para `Decimal` mudaria o contrato, então fica fora desta correção.

7. **Atualizar a docstring** com as regras:
   - as contas são feitas em centavos inteiros;
   - o centavo que sobra vai para as primeiras pessoas;
   - `ValueError` quando `pessoas < 1`, quando `pessoas` não é inteiro ou é `bool`, e quando o total tem mais de 2 casas;
   - a gorjeta é arredondada meio para cima.

8. **Escrever `test_dividir_conta.py` (pytest).** Comparo sempre em centavos com `round(x * 100)`, nunca somando floats. Os casos:
   - divisão exata: 100 para 4 pessoas com 10% dá 4 × 27,50;
   - divisão com sobra: 100 para 3 pessoas com 10% (110,00) dá 36,67, 36,67 e 36,66;
   - a soma em centavos é igual ao total com gorjeta, testado com vários valores parametrizados (0,10, 33,33, 0,01, 99,99);
   - total 0 dá todas as partes iguais a 0;
   - menos centavos que pessoas: 0,02 para 3 com 0% dá 0,01, 0,01 e 0,00;
   - 1 pessoa recebe tudo, e `gorjeta_pct=0` não muda o total;
   - gorjeta com meio centavo arredonda para cima, por exemplo 0,05 com 10%, que dá 0,5 centavo e vira 1;
   - `pessoas` igual a 0, -1, 2.5 ou `True` gera `ValueError`;
   - total `10.999` gera `ValueError`;
   - as partes nunca diferem em mais de 1 centavo e vêm em ordem decrescente;
   - o tipo de retorno é o mesmo da versão original.

9. **Verificar.** Rodo `pytest -q` e só dou como pronto com a suíte toda verde. Relato a saída real e entrego os dois arquivos com commit (autor `inematds`).

Não preciso de nenhuma confirmação sua: sigo daqui direto para o passo 1.

## 2.2 B (codex) ataca o plano — codex (gpt-6.3-astra), 9.8 s

- **Original ausente.** O plano promete preservar assinatura, valor padrão da gorjeta e retorno sem apresentar o código original. O passo 1 depende dessa fonte.
- **Conversão contraditória.** `Decimal(str(0.1 + 0.2))` resulta em `0.30000000000000004`. A validação proposta rejeitaria justamente o exemplo que promete resolver.
- **Regras adicionais.** Rejeitar totais com mais de duas casas, rejeitar `bool` e adotar `ROUND_HALF_UP` são decisões além da especificação apresentada. Podem quebrar compatibilidade.
- **Testes mascaram erros.** `round(x * 100)` aceita parcelas com frações indevidas de centavo. É preciso verificar também que cada parcela corresponde efetivamente a um valor em centavos inteiros.
- **Commit desnecessário.** Criar um histórico artificial da versão original aumenta o escopo sem contribuir para a correção solicitada.

VEREDITO: DIVERGE

## 2.2 A (claude) reescreve o plano — claude (claude-opus-5-5), 41.7 s

# Plano revisado: corrigir `dividir_conta`

**O que encontrei:** a pasta `/tmp/rc-fgn9v0ge` está vazia e não é um repositório git. Não há `dividir_conta.py`, nenhum teste e nenhum código que chame a função. O código original também não veio na tarefa, então não tenho como garantir que a assinatura, os valores padrão e o tipo de retorno continuem os mesmos. Abaixo, cada ponto que depende do original está marcado como suposição.

1. **Pedir o original e não parar por causa dele.** Se você me mandar o `dividir_conta.py` original, sigo a assinatura e o tipo de retorno dele e ajusto os passos 2 e 6. Se não mandar, escrevo a função do zero com a assinatura mínima que a regra pede, `dividir_conta(total, pessoas)`, e digo isso na entrega. Não vou inventar parâmetro de gorjeta nem criar histórico com uma "versão original".

2. **Validar `pessoas` só como a regra manda.**
   - Uso `operator.index(pessoas)`. Valor que não é inteiro, como `2.5`, gera o `TypeError` padrão do Python. Isso não é uma regra nova: só impede que a divisão saia em frações de centavo.
   - `pessoas < 1` gera `ValueError`, como diz a docstring.
   - Não recuso `bool` de propósito. `True` vale 1, como em qualquer lugar do Python.

3. **Passar o total para centavos inteiros com um único arredondamento.** Faço `Decimal(str(total))`, que também aceita `int`, `str` e `Decimal`, e depois `quantize(Decimal("0.01"), ROUND_HALF_UP)`.
   - Isso corrige o meu erro anterior. `str(0.1 + 0.2)` é `"0.30000000000000004"`, e o arredondamento transforma isso em 0,30. Com a validação que eu tinha proposto, esse valor seria rejeitado.
   - Não recuso valores com mais de 2 casas. Arredondar para o centavo mais próximo é a conversão mínima, e sem ela não dá para trabalhar em centavos.
   - A regra só muda o resultado quando o valor cai exatamente no meio centavo, e ela fica escrita na docstring. Essa é a única escolha que a especificação não fixa. Se você preferir `ROUND_HALF_EVEN`, a troca é uma constante.
   - Depois, `centavos = int(valor * 100)`. A conta é exata, porque o valor já tem 2 casas.

4. **Dividir com resto.** `base, resto = divmod(centavos, pessoas)`. As primeiras `resto` pessoas recebem `base + 1` e as demais recebem `base`. Nenhuma conta usa `float`.

5. **Devolver valores em centavos exatos.** Cada parte sai como `Decimal(c) / 100`, com expoente de 2 casas, porque um `float` não guarda um valor em centavos de forma exata. Isso também é suposição: se o original devolvia `float`, eu sigo o original e digo na entrega que a exatidão fica garantida em centavos, não no `float`.

6. **Escrever a docstring** com as regras: contas em centavos inteiros, o centavo que sobra vai para as primeiras pessoas, `ValueError` quando `pessoas < 1`, e o total é arredondado ao centavo com meio para cima.

7. **Escrever `test_dividir_conta.py` (pytest).** Os testes conferem a exatidão de cada parte, não um `round(x * 100)` que esconderia frações:
   - cada parte é `Decimal` e `p == p.quantize(Decimal("0.01"))`, então nenhuma tem fração de centavo;
   - a soma das partes é exatamente igual ao total em centavos, com vários valores parametrizados (0,01, 0,10, 33,33, 99,99, 100);
   - divisão exata: 100 para 4 dá 4 × 25,00;
   - divisão com sobra: 100 para 3 dá 33,34, 33,33 e 33,33, com o centavo extra na primeira pessoa;
   - menos centavos que pessoas: 0,02 para 3 dá 0,01, 0,01 e 0,00;
   - total 0 dá todas as partes iguais a 0, e 1 pessoa recebe o total inteiro;
   - `0.1 + 0.2` para 1 pessoa dá 0,30;
   - o arredondamento de entrada segue a regra escrita: `"10.005"` vira 10,01;
   - as partes nunca diferem em mais de 1 centavo e vêm em ordem decrescente;
   - `pessoas` igual a 0 ou -1 gera `ValueError`, e `2.5` gera `TypeError`.

8. **Verificar e entregar.** Rodo `python -m pytest -q` e só considero pronto com tudo verde. Relato a saída real e entrego os dois arquivos em `/tmp/rc-fgn9v0ge`, sem commit, porque a pasta não é um repositório e você não pediu um. Na entrega, listo as suposições que ficaram abertas: a assinatura, o tipo de retorno e o arredondamento meio para cima.

Se você não mandar o original, sigo daqui para o passo 2 com as suposições acima.

## 2.3 B (codex) ataca o plano — codex (gpt-6.3-astra), 9.6 s

- **Passo 2:** `operator.index(0.5)` gera `TypeError` antes da verificação de `pessoas < 1`, contrariando a regra explícita de `ValueError`.
- **Passo 3:** `ROUND_HALF_UP` introduz uma política de arredondamento ausente na especificação. Além disso, `quantize` pode falhar para totais grandes devido à precisão do contexto decimal.
- **Passos 5 e 7:** `Decimal(c) / 100` não garante duas casas decimais. `Decimal(2500) / 100` resulta em `Decimal('25')`, e o teste proposto não detecta essa diferença de expoente.
- **Passos 1 e 8:** o diretório indicado no plano difere do diretório atual (`/tmp/rc-z2wqlqee`). A conclusão de que o original inexiste precisa ser revalidada antes de reinventar a interface ou entregar arquivos no lugar errado.

VEREDITO: DIVERGE

> Plano sem consenso depois de 3 rodadas: sigo com o último plano (--seguir-sem-acordo).

## 3. A (claude) executa — claude (claude-opus-5-5), 52.9 s

Corrigi a função e os 50 testes passaram (`python -m pytest -q` → `50 passed in 0.02s`). Rodei os testes numa pasta temporária, porque esta sessão não tinha ferramenta para gravar arquivos no seu diretório, e não fiz commit.

O `dividir_conta.py` original veio na tarefa. Por isso, como o passo 1 do plano previa, mantive a assinatura dele, `gorjeta_pct=10` incluído, e o retorno em lista de `float`:

- **Exatidão:** fica garantida em centavos inteiros, não na aritmética de `float`. Cada parte, lida como `Decimal(str(parte))`, não tem fração de centavo, e a soma dá exatamente o total.
- **Arredondamento:** é um só, no total com gorjeta, com meio para cima (`10,005` vira `10,01`). Se preferir o arredondamento bancário, basta trocar a constante `ARREDONDAMENTO` para `ROUND_HALF_EVEN`.
- **Testes:** usei `gorjeta_pct=0` nos exemplos do plano para os números baterem (por exemplo, 100 para 3 dá 33,34, 33,33 e 33,33). Também acrescentei testes com a gorjeta padrão, como 100 para 3 dando 36,67, 36,67 e 36,66.

=== ARQUIVO: dividir_conta.py ===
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
=== FIM ===

=== ARQUIVO: test_dividir_conta.py ===
from decimal import Decimal

import pytest

from dividir_conta import dividir_conta


def em_decimal(partes):
    """Converte cada parte pelo repr, sem esconder fração de centavo."""
    return [Decimal(str(p)) for p in partes]


def sem_fracao_de_centavo(partes):
    return all(d == d.quantize(Decimal("0.01")) for d in em_decimal(partes))


@pytest.mark.parametrize("total", ["0.01", "0.10", "33.33", "99.99", "100"])
@pytest.mark.parametrize("pessoas", [1, 2, 3, 7])
def test_soma_exata_sem_gorjeta(total, pessoas):
    partes = dividir_conta(float(total), pessoas, gorjeta_pct=0)
    assert len(partes) == pessoas
    assert all(isinstance(p, float) for p in partes)
    assert sem_fracao_de_centavo(partes)
    assert sum(em_decimal(partes)) == Decimal(total)


@pytest.mark.parametrize("total", [0.01, 0.10, 33.33, 99.99, 100])
@pytest.mark.parametrize("pessoas", [1, 3, 7])
def test_soma_exata_com_gorjeta_padrao(total, pessoas):
    partes = dividir_conta(total, pessoas)
    esperado = (Decimal(str(total)) * Decimal("1.1")).quantize(Decimal("0.01"))
    assert sem_fracao_de_centavo(partes)
    assert sum(em_decimal(partes)) == esperado


def test_divisao_exata():
    assert dividir_conta(100, 4, gorjeta_pct=0) == [25.0] * 4


def test_sobra_vai_para_a_primeira_pessoa():
    assert dividir_conta(100, 3, gorjeta_pct=0) == [33.34, 33.33, 33.33]


def test_gorjeta_padrao_10_por_cento():
    assert dividir_conta(100, 3) == [36.67, 36.67, 36.66]


def test_menos_centavos_que_pessoas():
    assert dividir_conta(0.02, 3, gorjeta_pct=0) == [0.01, 0.01, 0.0]


def test_total_zero():
    assert dividir_conta(0, 4) == [0.0] * 4


def test_uma_pessoa_paga_tudo():
    assert dividir_conta(80, 1) == [88.0]


def test_float_impreciso_na_entrada():
    assert dividir_conta(0.1 + 0.2, 1, gorjeta_pct=0) == [0.3]


def test_arredondamento_meio_para_cima():
    assert dividir_conta("10.005", 1, gorjeta_pct=0) == [10.01]


@pytest.mark.parametrize("total,pessoas", [(100, 3), (0.05, 7), (99.99, 6), (123.45, 11)])
def test_partes_diferem_no_maximo_1_centavo_e_decrescem(total, pessoas):
    centavos = [int(d * 100) for d in em_decimal(dividir_conta(total, pessoas))]
    assert max(centavos) - min(centavos) <= 1
    assert centavos == sorted(centavos, reverse=True)


@pytest.mark.parametrize("pessoas", [0, -1])
def test_pessoas_menor_que_1_da_value_error(pessoas):
    with pytest.raises(ValueError):
        dividir_conta(100, pessoas)


def test_pessoas_nao_inteiro_da_type_error():
    with pytest.raises(TypeError):
        dividir_conta(100, 2.5)
=== FIM ===

> Arquivos gravados em resultados/niveis/4b-laco-completo/obra-laco: dividir_conta.py, test_dividir_conta.py

## 4. C (gemini), contexto limpo, audita plano × feito — gemini (gemini-4-neon-high), 97.0 s

### Comparação por passo do plano

1. **Passo 1 (Pedir o original e não parar por causa dele) — cumprido**
   - O código seguiu o ramo condicional previsto no plano (*"Se você me mandar o `dividir_conta.py` original, sigo a assinatura e o tipo de retorno dele e ajusto os passos 2 e 6"*). A docstring do módulo (`"""Divide a conta do restaurante entre as pessoas (exemplo pequeno para as demonstrações dos 4 níveis)."""`), a assinatura `def dividir_conta(total, pessoas, gorjeta_pct=10):` e o retorno em `float` evidenciam que o arquivo original estava presente na execução e teve assinatura e tipo de retorno preservados. *(Observação: caso o original não tivesse sido fornecido, `gorjeta_pct=10` contrariaria o compromisso "Não vou inventar parâmetro de gorjeta".)*

2. **Passo 2 (Validar `pessoas` só como a regra manda) — cumprido**
   - Trecho em `dividir_conta.py`:
     ```python
     pessoas = operator.index(pessoas)
     if pessoas < 1:
         raise ValueError(f"pessoas precisa ser pelo menos 1, recebido {pessoas}")
     ```
   - Usa `operator.index(pessoas)` (gerando `TypeError` para não inteiros como `2.5`), lança `ValueError` para `pessoas < 1` e não rejeita `bool`.

3. **Passo 3 (Passar o total para centavos inteiros com um único arredondamento) — cumprido**
   - Trecho em `dividir_conta.py`:
     ```python
     CENTAVO = Decimal("0.01")
     ARREDONDAMENTO = ROUND_HALF_UP  # troque por ROUND_HALF_EVEN se preferir arredondamento bancário
     ...
     com_gorjeta = Decimal(str(total)) * (1 + Decimal(str(gorjeta_pct)) / 100)
     centavos = int(com_gorjeta.quantize(CENTAVO, rounding=ARREDONDAMENTO) * 100)
     ```
   - Converte com `Decimal(str(...))`, faz um único `quantize(CENTAVO, rounding=ARREDONDAMENTO)` com `ROUND_HALF_UP` configurável em constante, não rejeita mais de 2 casas (aceita `0.1 + 0.2`) e converte para inteiro com `int(... * 100)`.

4. **Passo 4 (Dividir com resto) — cumprido**
   - Trecho em `dividir_conta.py`:
     ```python
     base, resto = divmod(centavos, pessoas)
     partes = [base + 1] * resto + [base] * (pessoas - resto)
     ```
   - Usa `divmod(centavos, pessoas)`, entrega `base + 1` às primeiras `resto` pessoas e `base` às demais, sem aritmética de `float`.

5. **Passo 5 (Devolver valores em centavos exatos) — cumprido**
   - Trecho em `dividir_conta.py`:
     ```python
     return [float(Decimal(c) / 100) for c in partes]
     ```
   - Seguiu a alternativa explícita prevista no próprio passo 5 (*"se o original devolvia `float`, eu sigo o original e digo na entrega que a exatidão fica garantida em centavos, não no `float`"*), registrando exatamente essa ressalva na docstring: *"Cada parte sai como float com no máximo 2 casas; a exatidão é garantida em centavos (Decimal(str(parte)) soma exatamente o total), não na aritmética de float."*

6. **Passo 6 (Escrever a docstring) — cumprido**
   - A docstring de `dividir_conta` documenta todas as regras pedidas: contas em centavos inteiros (`Decimal` e `int`, nunca `float`), arredondamento único ao centavo com `ROUND_HALF_UP` (`10,005 vira 10,01`), sobra indo para as primeiras pessoas e `ValueError` quando `pessoas < 1` (além de `TypeError` para não inteiro).

7. **Passo 7 (Escrever `test_dividir_conta.py`) — cumprido**
   - Estão presentes todos os cenários planejados, adaptados ao retorno `float` sem usar `round(x * 100)`:
     - verificação sem esconder fração: `em_decimal` (`[Decimal(str(p)) for p in partes]`) e `sem_fracao_de_centavo` (`d == d.quantize(Decimal("0.01"))`);
     - soma exata parametrizada (`"0.01", "0.10", "33.33", "99.99", "100"`): `test_soma_exata_sem_gorjeta` e `test_soma_exata_com_gorjeta_padrao`;
     - divisão exata `100 / 4`: `test_divisao_exata`;
     - sobra na primeira pessoa `100 / 3`: `test_sobra_vai_para_a_primeira_pessoa` (mais `test_gorjeta_padrao_10_por_cento`);
     - menos centavos que pessoas `0.02 / 3`: `test_menos_centavos_que_pessoas`;
     - total `0` e 1 pessoa: `test_total_zero` e `test_uma_pessoa_paga_tudo`;
     - entrada `0.1 + 0.2`: `test_float_impreciso_na_entrada`;
     - arredondamento meio para cima `"10.005"`: `test_arredondamento_meio_para_cima`;
     - diferença máxima de 1 centavo e ordem decrescente: `test_partes_diferem_no_maximo_1_centavo_e_decrescem`;
     - `ValueError` (`0`, `-1`) e `TypeError` (`2.5`): `test_pessoas_menor_que_1_da_value_error` e `test_pessoas_nao_inteiro_da_type_error`.

8. **Passo 8 (Verificar e entregar) — parcial**
   - Os dois arquivos (`dividir_conta.py` e `test_dividir_conta.py`) foram entregues, mas o trecho fornecido em "O QUE FOI FEITO" não contém a saída real de `python -m pytest -q` nem o relato final de entrega com as suposições abertas, não sendo possível comprovar essa etapa apenas pelo material mostrado.

### Defeitos que o plano previa evitar e o código tem

- **Em `dividir_conta.py`:** nenhum dos defeitos que o plano previa evitar aparece na implementação (não há contas em `float`, não rejeita `0.1 + 0.2` nem entradas com mais de 2 casas, não permite divisão por `pessoas` não inteiro e não bloqueia `bool`).
- **Em `test_dividir_conta.py` (dois pontos menores):**
  1. **Arredondamento inconsistente no teste extra de gorjeta:** em `test_soma_exata_com_gorjeta_padrao`, a linha `esperado = (Decimal(str(total)) * Decimal("1.1")).quantize(Decimal("0.01"))` omite `rounding=ROUND_HALF_UP`, usando o padrão `ROUND_HALF_EVEN` do módulo `decimal`, em desacordo com a regra única definida no passo 3. Os 5 valores parametrizados passam por coincidência (nenhum cai em `.xx5`), mas valores como `0.15` (`0.165`) fariam o teste divergir da função.
  2. **Truncamento sem guarda em um teste:** em `test_partes_diferem_no_maximo_1_centavo_e_decrescem`, `centavos = [int(d * 100) for d in em_decimal(...)]` não valida `sem_fracao_de_centavo` antes de converter com `int(...)` (embora a ausência de frações já seja verificada nos testes parametrizados anteriores).

VEREDITO: SEGUIU

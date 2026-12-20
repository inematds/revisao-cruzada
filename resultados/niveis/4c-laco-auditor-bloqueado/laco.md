# Nível 4 — Laço (plano × crítica até 3 rodadas, execução, auditor de contexto limpo)

_20/12/2026 16:27_

## 1. A (claude) planeja — claude (claude-opus-5-5), 16.3 s

# Plano: corrigir `dividir_conta`

1. **Atualizar a docstring.** Hoje ela só diz que a soma tem de bater com o total. Vou acrescentar as três regras que você passou: contas em centavos inteiros, o centavo que sobra vai para as primeiras pessoas, e `pessoas < 1` gera `ValueError`. Também vou registrar como a gorjeta é arredondada (meio centavo arredonda para cima).

2. **Validar a entrada antes de qualquer conta.** Se `pessoas` não for inteiro ou for menor que 1, a função levanta `ValueError` com uma mensagem clara.

3. **Passar tudo para centavos inteiros sem erro de float.** Converto `total` com `Decimal(str(total))`, multiplico por 100 e arredondo. A gorjeta é calculada sobre esses centavos com a mesma regra de arredondamento, e o resultado é `total_centavos` inteiro.

4. **Dividir em centavos.** Uso `base, resto = divmod(total_centavos, pessoas)`. As `resto` primeiras pessoas pagam `base + 1` e as demais pagam `base`.

5. **Voltar para reais.** Devolvo uma lista em reais com 2 casas, mantendo a ordem: quem paga mais vem primeiro. Proponho devolver `float` arredondado, que é o tipo de hoje. A conferência da soma nos testes será feita em centavos, porque somar floats pode errar na última casa.

6. **Escrever `test_dividir_conta.py` (pytest)** com estes casos:
   - divisão exata, por exemplo 100 reais entre 2 pessoas com 10% de gorjeta;
   - divisão com sobra, por exemplo 100 reais entre 3 pessoas com 10%: 110,00 vira 36,67 + 36,67 + 36,66, e as primeiras pessoas ficam com o centavo;
   - a soma em centavos é igual ao total com gorjeta, testada com vários valores e números de pessoas;
   - a diferença entre quem paga mais e quem paga menos é de no máximo 1 centavo;
   - gorjeta de 0%;
   - uma única pessoa;
   - `pessoas = 0` e `pessoas = -1` geram `ValueError`;
   - um valor com centavos quebrados, como 0,10 ou 33,33, para pegar erro de float.

7. **Rodar e conferir.** Primeiro rodo os testes contra o código atual para confirmar que falham pelo motivo certo. Depois aplico a correção e rodo `pytest -q` até tudo passar. Vou relatar a saída real dos testes.

**Para você decidir antes da implementação:** a função continua devolvendo `float` ou passa a devolver `Decimal`? Também posso devolver os centavos inteiros. Minha recomendação é manter `float` e testar a soma em centavos, para não mudar a interface.

## 2.1 B (codex) ataca o plano — codex (gpt-6.3-astra), 24.6 s

- **Contrato ampliado sem necessidade.** A tarefa não especifica arredondamento da gorjeta nem rejeição de não inteiros. Confira a docstring original antes de acrescentar regras.
- **Arredondamento sem teste decisivo.** R$ 0,05 com 10% de gorjeta produz meio centavo. Se adotar `ROUND_HALF_UP`, o total esperado é R$ 0,06. O `round()` padrão daria R$ 0,05.
- **Falta testar mais pessoas que centavos.** R$ 0,01 entre três pessoas, sem gorjeta, deve resultar em `[0.01, 0.00, 0.00]`.
- **Interface desnecessariamente em aberto.** Preserve o retorno atual em `float`, se confirmado no código. Não bloqueie a implementação por essa decisão.

VEREDITO: DIVERGE

## 2.1 A (claude) reescreve o plano — claude (claude-opus-5-5), 20.1 s

# Plano: corrigir `dividir_conta` (revisado)

1. **Ler o código antes de mexer.** Abro `dividir_conta.py` e anoto quatro coisas: o que a docstring já diz, o tipo que a função devolve hoje, a assinatura e como a gorjeta entra (percentual ou fração). Os passos seguintes partem do que estiver lá, não de suposição.

2. **Não ampliar o contrato.** Implemento só as três regras da tarefa: contas em centavos inteiros, o centavo que sobra vai para as primeiras pessoas e `pessoas < 1` gera `ValueError`. Não vou rejeitar `pessoas` não inteiro nem acrescentar outras validações. A docstring só muda se faltar alguma dessas três regras nela.

3. **Arredondamento da gorjeta.** Passar para centavos inteiros obriga a escolher como arredondar meio centavo.
   - Se a docstring original já define a regra, sigo essa regra.
   - Se não define, uso `ROUND_HALF_UP` com `Decimal(str(total))`, porque o `round()` padrão arredonda para o par e dá resultados que surpreendem em dinheiro. Registro essa escolha em uma linha na docstring e aviso no relatório final que foi decisão minha.

4. **Validar e converter.** Se `pessoas < 1`, levanto `ValueError` antes de qualquer conta. Em seguida calculo `total_centavos` como inteiro (total mais gorjeta), seguindo a regra do passo 3.

5. **Dividir em centavos.** Uso `base, resto = divmod(total_centavos, pessoas)`. As `resto` primeiras pessoas pagam `base + 1` e as demais pagam `base`.

6. **Manter o tipo de retorno atual.** Se o código devolve `float`, continuo devolvendo `float`, que é cada valor em centavos dividido por 100. Se devolver outro tipo, mantenho esse tipo. A interface não muda e isso não trava a implementação.

7. **Escrever `test_dividir_conta.py` (pytest).** Comparo as somas em centavos, com `round(v * 100)`, para não depender da soma de floats. Casos:
   - divisão exata: 100 entre 2 pessoas com 10% de gorjeta dá `[55.0, 55.0]`;
   - divisão com sobra: 100 entre 3 pessoas com 10% dá `[36.67, 36.67, 36.66]`, com o centavo extra nas primeiras pessoas;
   - mais pessoas que centavos: 0,01 entre 3 pessoas, sem gorjeta, dá `[0.01, 0.0, 0.0]`;
   - meio centavo na gorjeta, o teste que decide a regra: 0,05 com 10% e 1 pessoa dá `[0.06]` se for `ROUND_HALF_UP`, ou o valor que a docstring original mandar;
   - propriedade: com vários totais e números de pessoas, a soma em centavos é igual ao total com gorjeta, a diferença entre quem paga mais e quem paga menos é de no máximo 1 centavo e a lista não aumenta de uma pessoa para a seguinte;
   - gorjeta de 0% e uma única pessoa;
   - valores que costumam dar erro de float, como 0,10 e 33,33;
   - `pessoas = 0` e `pessoas = -1` geram `ValueError`.

8. **Rodar e conferir.** Primeiro rodo os testes contra o código atual e confirmo que falham pelo motivo certo. Depois aplico a correção e rodo `pytest -q` até tudo passar. No relatório final entram a saída real dos testes, os arquivos entregues (`dividir_conta.py` e `test_dividir_conta.py`) e a regra de arredondamento usada, dizendo se ela veio da docstring ou se foi escolha minha.

**O que aceitei da crítica:** o plano não amplia mais o contrato (saiu a rejeição de não inteiros), entraram o teste decisivo de meio centavo (0,05 → 0,06) e o caso de 0,01 entre 3 pessoas, e o tipo de retorno fica o atual, sem pergunta que trave a implementação.

## 2.2 B (codex) ataca o plano — codex (gpt-6.3-astra), 10.7 s

- **Teste de arredondamento inconclusivo.** `0,05 × 1,10 = 0,055` resulta em `0,06` tanto com `ROUND_HALF_UP` quanto com `ROUND_HALF_EVEN`. Use `0,15 × 1,10 = 0,165`, que distingue `0,17` de `0,16`.
- **Conversão incompleta.** `Decimal(str(total))` sozinho não garante precisão. A gorjeta também precisa ser convertida antes de qualquer operação.
- **Teste de propriedade com risco de falso positivo.** Calcular o resultado esperado pela mesma fórmula da implementação pode reproduzir o erro. Inclua resultados esperados independentes e verifique também `len(resultado) == pessoas`.
- **Ordem contraditória.** Os passos 4–6 implementam a correção antes dos testes, mas o passo 8 exige testar o código original. Escreva e execute os testes antes de alterar a função.

VEREDITO: DIVERGE

## 2.2 A (claude) reescreve o plano — claude (claude-opus-5-5), 24.9 s

# Plano: corrigir `dividir_conta` (revisão 2)

1. **Ler o código antes de mexer.** Abro `dividir_conta.py` e anoto quatro coisas: o que a docstring já diz (inclusive se define regra de arredondamento), o tipo de retorno atual, a assinatura e como a gorjeta entra (percentual como `10` ou fração como `0.10`). Os passos seguintes partem do que estiver lá, não de suposição.

2. **Não ampliar o contrato.** Implemento só as três regras da tarefa:
   - as contas são feitas em centavos inteiros;
   - o centavo que sobra vai para as primeiras pessoas;
   - `pessoas < 1` gera `ValueError`.

   Não rejeito `pessoas` não inteiro e não acrescento outras validações. A docstring só muda se faltar alguma dessas regras nela, ou para registrar a regra de arredondamento (passo 3).

3. **Definir a regra de arredondamento da gorjeta.**
   - Se a docstring original já define a regra, sigo essa regra.
   - Se não define, uso `ROUND_HALF_UP`, porque em dinheiro arredondar meio centavo para o par surpreende quem lê o resultado. Registro a escolha em uma linha da docstring e aviso no relatório final que a decisão foi minha.
   - O arredondamento acontece uma vez só, sobre o total com gorjeta já em centavos. Não arredondo nenhum valor intermediário.

4. **Escrever `test_dividir_conta.py` (pytest) antes de alterar a função.** As comparações usam centavos, com `round(v * 100)`, para não depender de soma de floats. Os valores esperados são tabelas escritas à mão, calculadas fora da implementação. Nenhum teste reaproveita a fórmula da função. Casos:
   - **Divisão exata:** 100 entre 2 pessoas com 10% dá `[55.0, 55.0]`.
   - **Divisão com sobra:** 100 entre 3 pessoas com 10% dá `[36.67, 36.67, 36.66]`, com o centavo extra nas primeiras pessoas.
   - **Mais pessoas que centavos:** 0,01 entre 3 pessoas, sem gorjeta, dá `[0.01, 0.0, 0.0]`.
   - **Teste que decide o arredondamento:** 0,15 com 10% e 1 pessoa dá 0,165. O resultado é `[0.17]` com `ROUND_HALF_UP` ou `[0.16]` com `ROUND_HALF_EVEN`. Espero o valor da regra fixada no passo 3. (Troquei o caso 0,05 → 0,055 porque ele dá 0,06 nas duas regras e não distingue nada.)
   - **Valores que costumam dar erro de float:** 0,10 e 33,33, com resultado esperado escrito à mão.
   - **Gorjeta de 0% e uma única pessoa**, com valor esperado explícito.
   - **`pessoas = 0` e `pessoas = -1`** geram `ValueError`.
   - **Invariantes**, conferidas em uma lista fixa de casos cujo total com gorjeta em centavos está escrito à mão no teste, e não calculado pela fórmula:
     - `len(resultado) == pessoas`;
     - a soma em centavos é igual ao total esperado;
     - quem paga mais e quem paga menos diferem em no máximo 1 centavo;
     - a lista nunca aumenta de uma pessoa para a seguinte.

5. **Rodar os testes contra o código original.** Confirmo que os testes falham, e pelo motivo certo: soma errada, centavo no lugar errado ou falta de `ValueError`. Não aceito falha por erro de importação ou de assinatura. Se algum teste já passar no código original, anoto isso. Guardo essa saída para o relatório.

6. **Validar e converter.** Se `pessoas < 1`, a função levanta `ValueError` antes de qualquer conta. Depois converto **total e gorjeta** com `Decimal(str(...))` antes de qualquer operação, calculo o total com gorjeta em `Decimal` e só então converto para `total_centavos` inteiro, com `quantize` e a regra do passo 3.

7. **Dividir em centavos.** `base, resto = divmod(total_centavos, pessoas)`. As `resto` primeiras pessoas pagam `base + 1` e as demais pagam `base`.

8. **Manter o tipo de retorno atual.** Se a função devolve `float`, continua devolvendo `float`, com cada valor em centavos dividido por 100. Se devolve outro tipo, esse tipo fica. A interface não muda.

9. **Rodar e conferir.** Rodo `pytest -q` até tudo passar. O relatório final traz:
   - a saída real dos testes antes da correção (passo 5) e depois dela;
   - os arquivos entregues, `dividir_conta.py` e `test_dividir_conta.py`;
   - a regra de arredondamento usada, dizendo se veio da docstring ou se foi escolha minha.

**Mudanças aceitas da crítica (aceitei os quatro pontos):**
- O teste de arredondamento passou a ser 0,15 → 0,165, que separa as duas regras.
- A gorjeta também é convertida para `Decimal` antes de qualquer operação.
- Os valores esperados são independentes da implementação, e o teste confere `len(resultado) == pessoas`.
- Os testes são escritos e rodados contra o código original antes da correção. Por isso os passos foram reordenados (testes no 4 e 5, correção do 6 ao 8).

## 2.3 B (codex) ataca o plano — codex (gpt-6.3-astra), 9.8 s

- **Passo 4 — teste permissivo demais.** `round(v * 100)` mascara frações de centavo. Uma implementação que devolva `[36.666, 36.666, 36.666]` pode passar em verificações individuais de arredondamento. Verifique também se cada parcela já representa centavos inteiros.
- **Passo 4 — falta testar arredondamento combinado com divisão.** Inclua `0,15` com 10% entre duas pessoas. Com `ROUND_HALF_UP`, o resultado deve ser `[0.09, 0.08]`. Isso detecta arredondamento indevido por pessoa.
- **Passos 2 e 7 — contrato inconsistente.** Aceitar `pessoas = 2.5` torna impossível distribuir parcelas preservando `len(resultado) == pessoas`. Confira se a assinatura ou a docstring restringe a entrada a inteiros antes de assumir esse comportamento.

VEREDITO: DIVERGE

> Plano sem consenso depois de 3 rodadas: sigo com o último plano (--seguir-sem-acordo).

## 3. A (claude) executa — claude (claude-opus-5-5), 49.5 s

A função está corrigida. Os 8 testes passam na versão nova e 5 deles falham no código original.

Não rodei `pytest -q` pela linha de comando. Esta sessão não tinha ferramenta para gravar arquivos, então carreguei os dois arquivos em memória com `exec` e chamei cada `test_*` com o `pytest` 9.0.2 instalado. Falta rodar `pytest -q` na sua pasta para confirmar.

**Antes da correção (passo 5):** 5 falharam e 3 passaram.
- **Falharam pelo motivo certo:**
  - divisão com sobra: o código original devolvia `[36.67]*3`, que soma 1 centavo a mais;
  - mais pessoas que centavos;
  - valores ruins em float;
  - `pessoas=0`: dava `ZeroDivisionError` em vez de `ValueError`;
  - invariantes: a soma errada aparece já em `(100, 3, 10)`.

  Nenhuma falha foi por erro de importação ou de assinatura.
- **Já passavam:** divisão exata, gorjeta 0% com uma pessoa e o teste de arredondamento. Esse último passa no código original só por um erro de float: `0.15 * 1.1` dá `0.16500000000000004`, que arredonda para 0,17. Mesmo assim ele separa `ROUND_HALF_UP` de `ROUND_HALF_EVEN` na versão nova, que usa `Decimal`.

**Depois da correção:** 8 passaram e nenhum falhou.

**Arredondamento:** a docstring original não definia uma regra, então a escolha de `ROUND_HALF_UP` foi minha. Ela ficou registrada na docstring. O arredondamento acontece uma vez só, sobre o total com gorjeta já em centavos.

=== ARQUIVO: dividir_conta.py ===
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
=== FIM ===

=== ARQUIVO: test_dividir_conta.py ===
import pytest

from dividir_conta import dividir_conta


def centavos(lista):
    return [round(v * 100) for v in lista]


def test_divisao_exata():
    assert centavos(dividir_conta(100, 2, 10)) == [5500, 5500]


def test_divisao_com_sobra_vai_para_as_primeiras():
    assert centavos(dividir_conta(100, 3, 10)) == [3667, 3667, 3666]


def test_mais_pessoas_que_centavos():
    assert centavos(dividir_conta(0.01, 3, 0)) == [1, 0, 0]


def test_arredondamento_meio_centavo_para_cima():
    # 0,15 com 10% = 0,165: ROUND_HALF_UP dá 0,17 (ROUND_HALF_EVEN daria 0,16)
    assert centavos(dividir_conta(0.15, 1, 10)) == [17]


def test_valores_ruins_em_float():
    # 0,10 com 10% = 0,11 -> 11 centavos entre 3
    assert centavos(dividir_conta(0.10, 3, 10)) == [4, 4, 3]
    # 33,33 com 10% = 36,663 -> 3666 centavos entre 3
    assert centavos(dividir_conta(33.33, 3, 10)) == [1222, 1222, 1222]
    # 33,33 sem gorjeta entre 2
    assert centavos(dividir_conta(33.33, 2, 0)) == [1667, 1666]


def test_gorjeta_zero_e_uma_pessoa():
    assert centavos(dividir_conta(50, 1, 0)) == [5000]


def test_pessoas_menor_que_um_levanta_value_error():
    with pytest.raises(ValueError):
        dividir_conta(100, 0, 10)
    with pytest.raises(ValueError):
        dividir_conta(100, -1, 10)


# (total, pessoas, gorjeta_pct, total com gorjeta em centavos, calculado à mão)
CASOS_INVARIANTES = [
    (100, 3, 10, 11000),
    (33.33, 3, 10, 3666),   # 36,663
    (0.15, 1, 10, 17),      # 0,165
    (10, 7, 15, 1150),
    (0.01, 3, 0, 1),
    (99.99, 4, 12, 11199),  # 111,9888
    (1, 6, 10, 110),
]


def test_invariantes():
    for total, pessoas, gorjeta, esperado in CASOS_INVARIANTES:
        resultado = centavos(dividir_conta(total, pessoas, gorjeta))
        caso = (total, pessoas, gorjeta)
        assert len(resultado) == pessoas, caso
        assert sum(resultado) == esperado, caso
        assert max(resultado) - min(resultado) <= 1, caso
        assert all(a >= b for a, b in zip(resultado, resultado[1:])), caso
=== FIM ===

> Arquivos gravados em resultados/niveis/4b-laco-completo/obra-laco: dividir_conta.py, test_dividir_conta.py

## 4. C (gemini), contexto limpo, audita plano × feito — gemini (gemini-4-neon-high), 8.6 s

**FALHOU:** BLOQUEADO: o agy negou [{'action': 'command', 'display_name': 'Bash'}]

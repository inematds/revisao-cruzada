# Nível 3 — Repassar (parte entregue ao codex)

_20/12/2026 16:18_

## codex faz a parte — codex (gpt-6.3-astra), 32.5 s

**`test_dividir_conta.py`**

```python
import unittest
from decimal import Decimal

from dividir_conta import dividir_conta


class TestDividirConta(unittest.TestCase):
    def verificar_partes(self, partes, pessoas, esperado):
        self.assertIsInstance(partes, list)
        self.assertEqual(len(partes), pessoas)

        valores = [Decimal(str(parte)) for parte in partes]
        for valor in valores:
            self.assertEqual(valor, valor.quantize(Decimal("0.01")))

        self.assertEqual(sum(valores), Decimal(esperado))

    def test_100_reais_para_3_com_gorjeta_padrao(self):
        self.verificar_partes(dividir_conta(100, 3), 3, "110.00")

    def test_100_reais_para_3_sem_gorjeta(self):
        self.verificar_partes(dividir_conta(100, 3, gorjeta_pct=0), 3, "100.00")

    def test_divisao_exata_com_gorjeta_personalizada(self):
        self.verificar_partes(dividir_conta(80, 4, gorjeta_pct=15), 4, "92.00")

    def test_zero_pessoas(self):
        with self.assertRaises(ZeroDivisionError):
            dividir_conta(100, 0)


if __name__ == "__main__":
    unittest.main()
```

**Resultado verificado com a implementação fornecida**

| Teste | Esperado | Obtido | Resultado |
|---|---|---|---|
| R$ 100 para 3 com gorjeta | R$ 110,00 | R$ 110,01 | ❌ |
| R$ 100 para 3 sem gorjeta | R$ 100,00 | R$ 99,99 | ❌ |
| R$ 80 para 4 com 15% | R$ 92,00 | R$ 92,00 | ✅ |
| Zero pessoas | `ZeroDivisionError` | `ZeroDivisionError` | ✅ |

Os dois testes que falham comprovam a violação da regra da docstring. Para zero pessoas, foi considerado o comportamento atual, pois a docstring não especifica a exceção.

A implementação original permanece inalterada.

## A (claude) confere antes de usar — claude (claude-opus-5-5), 38.4 s

Rodei os testes contra o `dividir_conta.py` como está e o resultado bate com a tabela: 4 testes, 2 falham (110,01 em vez de 110,00 e 99,99 em vez de 100,00), 2 passam. Os testes estão corretos e as duas falhas são o bug que a docstring proíbe, não erro do teste. Antes de usar, falta isto:

1. **Zero pessoas não prova regra nenhuma.** O teste só registra o que o código faz hoje (`ZeroDivisionError`, que vem da divisão em si). Se a regra que você quer é "rejeitar 0 pessoas", o melhor é decidir e testar um `ValueError` com mensagem clara. Senão, deixe no próprio teste um comentário dizendo que ele só registra o comportamento atual.
2. **Valores com mais de 2 casas.** Nenhum teste cobre um caso como 33,33 + 10% = 36,663. A docstring não diz se "exatamente o total" significa o total arredondado para centavos. Vale um teste para esse caso, ou decidir isso antes.
3. **Partes justas.** Quando o código for corrigido para fechar a soma (por exemplo, uma pessoa paga 36,68 e as outras 36,66), os testes atuais aceitam qualquer divisão estranha que some certo. Se a regra pretendida é que as partes diferem em no máximo 1 centavo, falta um teste. A docstring não exige isso, então é uma decisão sua.
4. **Duas falhas de propósito.** Se a suíte for para o CI, vai ficar vermelha até a correção. Isso é o esperado para provar o bug. Só não marque esses testes com `expectedFailure`, porque aí eles deixam de provar alguma coisa.
5. **Detalhe sem impacto.** `Decimal(str(parte))` funciona aqui porque o `round(..., 2)` já deixa o número com 2 casas. O teste de 80 para 4 com 15% passa porque `80*1.15` dá exatamente 92,0.

Fora isso, está certo: os dois casos pedidos estão lá, a soma é conferida com `Decimal` sem erro de float, e a quantidade e os centavos de cada parte são conferidos.

import unittest
from decimal import Decimal as D
from codigo import importar, ler_valor, saldo_diario

CSV = """data;descricao;valor
05/12/2026;Salário;R$ 3.500,00
05/12/2026;Salário;R$ 3.500,00
06/12/2026;Mercado;-245,90
07/12/2026;Farmácia;-38,50
"""


class TestExtrato(unittest.TestCase):
    def test_valor(self):
        self.assertEqual(ler_valor("1.234,56"), D("1234.56"))
        self.assertEqual(ler_valor("R$ 10,00"), D("10.00"))
        self.assertEqual(ler_valor("-50,00"), D("-50.00"))

    def test_importa_sem_repetir(self):
        ls = importar(CSV)
        self.assertEqual(len(ls), 3)
        self.assertEqual(ls[1]["valor"], D("-245.90"))

    def test_saldo(self):
        s = saldo_diario(importar(CSV), D("100"))
        self.assertEqual(s["07/12/2026"], D("3315.60"))


if __name__ == "__main__":
    unittest.main()

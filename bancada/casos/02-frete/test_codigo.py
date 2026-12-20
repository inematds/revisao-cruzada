import unittest
from decimal import Decimal
from codigo import calcular_frete, regiao


class TestFrete(unittest.TestCase):
    def test_regioes(self):
        self.assertEqual(regiao("01310-100"), "sudeste")
        self.assertEqual(regiao("80010-000"), "norte_nordeste")
        self.assertEqual(regiao(" 50000-000"), "sul_centro")

    def test_ate_um_kg(self):
        self.assertEqual(calcular_frete(1, "01310-100", 50), Decimal("15.00"))

    def test_kg_extra_inteiro(self):
        self.assertEqual(calcular_frete(3, "01310-100", 50), Decimal("21.90"))

    def test_frete_gratis(self):
        self.assertEqual(calcular_frete(2, "01310-100", 350), Decimal("0.00"))

    def test_expresso(self):
        self.assertEqual(calcular_frete(1, "80010-000", 50, expresso=True), Decimal("45.00"))

    def test_peso_invalido(self):
        with self.assertRaises(ValueError):
            calcular_frete(0, "01310-100", 50)


if __name__ == "__main__":
    unittest.main()

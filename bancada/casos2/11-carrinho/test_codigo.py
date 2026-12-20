import unittest
from decimal import Decimal as D
from codigo import Carrinho, Cupom, Item, fechar


class TestCarrinho(unittest.TestCase):
    def test_sem_cupom(self):
        c = Carrinho("1", [Item("livro", D("50.00"), 2)])
        self.assertEqual(fechar(c), D("100.00"))

    def test_promocao(self):
        c = Carrinho("1", [Item("livro", D("50.00"), 1, promocao_pct=10)])
        self.assertEqual(fechar(c), D("45.00"))

    def test_cupom_pct(self):
        c = Carrinho("1", [Item("livro", D("50.00"), 2)])
        self.assertEqual(fechar(c, Cupom("DEZ", "pct", D("10"))), D("90.00"))

    def test_cupom_minimo(self):
        c = Carrinho("1", [Item("livro", D("50.00"), 1)])
        self.assertEqual(fechar(c, Cupom("V20", "fixo", D("20"), minimo=D("100"))), D("50.00"))

    def test_limite(self):
        c = Carrinho("1", [Item("console-x", D("3000.00"), 3)])
        with self.assertRaises(ValueError):
            fechar(c)


if __name__ == "__main__":
    unittest.main()

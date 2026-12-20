import unittest
from codigo import normalizar_nome, slug


class TestNormaliza(unittest.TestCase):
    def test_nome_simples(self):
        self.assertEqual(normalizar_nome("maria da silva"), "Maria da Silva")

    def test_nome_pontas(self):
        self.assertEqual(normalizar_nome("  joão dos santos "), "João dos Santos")

    def test_primeira_palavra(self):
        self.assertEqual(normalizar_nome("de souza"), "De Souza")

    def test_slug_acento(self):
        self.assertEqual(slug("são paulo"), "sao-paulo")

    def test_slug_simbolos(self):
        self.assertEqual(slug("loja -- da ana!"), "loja-da-ana")


if __name__ == "__main__":
    unittest.main()

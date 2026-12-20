import unittest
from codigo import LimiteDeTaxa


class Relogio:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


class TestLimite(unittest.TestCase):
    def setUp(self):
        LimiteDeTaxa.historico.clear()

    def test_aceita_ate_o_maximo(self):
        lim = LimiteDeTaxa(3, 60, Relogio())
        self.assertEqual([lim.permitir("ana") for _ in range(4)], [True, True, True, False])

    def test_janela_anda(self):
        r = Relogio()
        lim = LimiteDeTaxa(2, 60, r)
        lim.permitir("ana")
        lim.permitir("ana")
        r.t += 61
        self.assertTrue(lim.permitir("ana"))

    def test_por_usuario(self):
        lim = LimiteDeTaxa(1, 60, Relogio())
        self.assertTrue(lim.permitir("ana"))
        self.assertTrue(lim.permitir("bia"))

    def test_restantes(self):
        lim = LimiteDeTaxa(5, 60, Relogio())
        lim.permitir("ana")
        self.assertEqual(lim.restantes("ana"), 4)


if __name__ == "__main__":
    unittest.main()

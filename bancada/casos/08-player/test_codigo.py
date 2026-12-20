import unittest
from codigo import Player


class TestPlayer(unittest.TestCase):
    def test_tocar_e_pausar(self):
        p = Player(["a", "b"])
        p.tocar()
        self.assertEqual(p.estado, "tocando")
        p.pausar()
        self.assertEqual(p.estado, "pausado")

    def test_nao_pausa_parado(self):
        p = Player(["a"])
        p.pausar()
        self.assertEqual(p.estado, "parado")

    def test_volume(self):
        p = Player(["a"])
        p.ajustar_volume(30)
        self.assertEqual(p.volume, 30)

    def test_mudo_liga(self):
        p = Player(["a"])
        p.alternar_mudo()
        self.assertTrue(p.mudo)
        self.assertEqual(p.volume, 0)
        p.alternar_mudo()
        self.assertFalse(p.mudo)

    def test_proxima(self):
        p = Player(["a", "b", "c"])
        self.assertEqual(p.proxima(), "b")

    def test_repetir(self):
        p = Player(["a", "b"], repetir=True)
        p.proxima()
        self.assertEqual(p.proxima(), "a")


if __name__ == "__main__":
    unittest.main()

import unittest
from codigo import CacheTTL


class Relogio:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class TestCache(unittest.TestCase):
    def test_guarda_e_le(self):
        c = CacheTTL(60, relogio=Relogio())
        c.set("a", 1)
        self.assertEqual(c.get("a"), 1)

    def test_expira(self):
        r = Relogio()
        c = CacheTTL(60, relogio=r)
        c.set("a", 1)
        r.t = 100
        self.assertIsNone(c.get("a"))

    def test_regravar(self):
        r = Relogio()
        c = CacheTTL(60, relogio=r)
        c.set("a", 1)
        c.set("a", 2)
        self.assertEqual(c.get("a"), 2)
        self.assertEqual(len(c), 1)

    def test_padrao(self):
        self.assertEqual(CacheTTL(60, relogio=Relogio()).get("x", "nada"), "nada")


if __name__ == "__main__":
    unittest.main()

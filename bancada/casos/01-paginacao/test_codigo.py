import unittest
from codigo import paginar


class TestPaginar(unittest.TestCase):
    def setUp(self):
        self.itens = list(range(40))

    def test_primeira_pagina(self):
        r = paginar(self.itens, 1, 20)
        self.assertEqual(r["itens"], list(range(20)))
        self.assertTrue(r["tem_proxima"])
        self.assertFalse(r["tem_anterior"])

    def test_segunda_pagina(self):
        r = paginar(self.itens, 2, 20)
        self.assertEqual(r["itens"], list(range(20, 40)))
        self.assertTrue(r["tem_anterior"])

    def test_total_paginas(self):
        self.assertEqual(paginar(self.itens, 1, 20)["total_paginas"], 2)
        self.assertEqual(paginar(self.itens, 1, 10)["total_paginas"], 4)

    def test_por_pagina_invalido(self):
        with self.assertRaises(ValueError):
            paginar(self.itens, 1, 0)

    def test_lista_vazia(self):
        r = paginar([], 1, 20)
        self.assertEqual(r["itens"], [])
        self.assertEqual(r["total_paginas"], 0)


if __name__ == "__main__":
    unittest.main()

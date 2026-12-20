import unittest
from datetime import date
from codigo import ler_data, dias_uteis_entre


class TestDatas(unittest.TestCase):
    def test_br(self):
        self.assertEqual(ler_data("15/03/2026"), date(2026, 3, 15))

    def test_iso(self):
        self.assertEqual(ler_data("2026-12-20"), date(2026, 12, 20))

    def test_formato_errado(self):
        with self.assertRaises(ValueError):
            ler_data("20 de dezembro")

    def test_dias_uteis_semana(self):
        # segunda 14/12/2026 até sexta 18/12/2026
        self.assertEqual(dias_uteis_entre(date(2026, 12, 14), date(2026, 12, 18)), 4)

    def test_mesmo_dia(self):
        self.assertEqual(dias_uteis_entre(date(2026, 12, 14), date(2026, 12, 14)), 0)


if __name__ == "__main__":
    unittest.main()

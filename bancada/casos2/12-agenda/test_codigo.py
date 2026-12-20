import unittest
from datetime import datetime as dt
from codigo import Agenda

AGORA = dt(2026, 12, 21, 7, 0)


class TestAgenda(unittest.TestCase):
    def test_reserva(self):
        a = Agenda()
        self.assertEqual(a.reservar(dt(2026, 12, 21, 10, 0), "ana", AGORA), dt(2026, 12, 21, 10, 30))

    def test_conflito(self):
        a = Agenda()
        a.reservar(dt(2026, 12, 21, 10, 0), "ana", AGORA)
        with self.assertRaises(ValueError):
            a.reservar(dt(2026, 12, 21, 10, 15), "bia", AGORA)

    def test_almoco(self):
        with self.assertRaises(ValueError):
            Agenda().reservar(dt(2026, 12, 21, 12, 0), "ana", AGORA)

    def test_antecedencia(self):
        with self.assertRaises(ValueError):
            Agenda().reservar(dt(2026, 12, 21, 8, 0), "ana", AGORA)

    def test_cancelar(self):
        a = Agenda()
        a.reservar(dt(2026, 12, 21, 10, 0), "ana", AGORA)
        self.assertTrue(a.cancelar(dt(2026, 12, 21, 10, 0), "ana"))
        self.assertEqual(a.reservas, [])

    def test_livres_fim_do_dia(self):
        livres = Agenda().livres(dt(2026, 12, 21), AGORA)
        self.assertEqual(livres[-1], dt(2026, 12, 21, 17, 30))


if __name__ == "__main__":
    unittest.main()

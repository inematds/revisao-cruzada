import unittest
from codigo import com_retry, ErroTemporario


def sem_dormir(_):
    pass


class TestRetry(unittest.TestCase):
    def test_sucesso_de_primeira(self):
        self.assertEqual(com_retry(lambda: "ok", dormir=sem_dormir), "ok")

    def test_sucesso_na_segunda(self):
        chamadas = []

        def tarefa():
            chamadas.append(1)
            if len(chamadas) == 1:
                raise ErroTemporario("503")
            return "ok"

        self.assertEqual(com_retry(tarefa, dormir=sem_dormir), "ok")
        self.assertEqual(len(chamadas), 2)

    def test_espera_cresce(self):
        esperas = []
        chamadas = []

        def tarefa():
            chamadas.append(1)
            if len(chamadas) < 2:
                raise ErroTemporario("rede")
            return "ok"

        com_retry(tarefa, tentativas=5, espera_base=1, dormir=esperas.append)
        self.assertEqual(esperas, [1])


if __name__ == "__main__":
    unittest.main()

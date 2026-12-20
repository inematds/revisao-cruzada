import unittest
from codigo import pode

ANA = {"id": 1, "nome": "Ana", "papel": "editor", "org": "acme", "ativo": True}
BIA = {"id": 2, "nome": "Bia", "papel": "leitor", "org": "acme", "ativo": True}
ADM = {"id": 9, "nome": "Root", "papel": "admin", "org": "acme", "ativo": True}
DOC_ANA = {"id": 10, "dono_id": 1, "dono_nome": "Ana", "org": "acme", "publico": False}
DOC_PUB = {"id": 11, "dono_id": 1, "dono_nome": "Ana", "org": "acme", "publico": True}


class TestPermissoes(unittest.TestCase):
    def test_admin_pode_tudo(self):
        self.assertTrue(pode(ADM, "apagar", DOC_ANA))

    def test_editor_edita(self):
        self.assertTrue(pode(ANA, "editar", DOC_PUB))

    def test_editor_apaga_o_dele(self):
        self.assertTrue(pode(ANA, "apagar", DOC_ANA))

    def test_leitor_le_publico(self):
        self.assertTrue(pode(BIA, "ler", DOC_PUB))

    def test_leitor_nao_le_privado(self):
        self.assertFalse(pode(BIA, "ler", DOC_ANA))

    def test_leitor_nao_edita(self):
        self.assertFalse(pode(BIA, "editar", DOC_PUB))

    def test_bloqueado(self):
        self.assertFalse(pode(dict(ANA, ativo=False), "ler", DOC_PUB))

    def test_outra_org(self):
        self.assertFalse(pode(dict(ANA, org="outra"), "ler", DOC_PUB))

    def test_acao_desconhecida(self):
        self.assertFalse(pode(ANA, "imprimir", DOC_PUB))


if __name__ == "__main__":
    unittest.main()

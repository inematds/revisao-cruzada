"""A crítica do auditor no laço de demonstração é verdadeira (não aceitamos a palavra do modelo)."""
import pathlib, sys, unittest
from decimal import Decimal

OBRA = pathlib.Path(__file__).resolve().parent.parent / "resultados" / "niveis" / "4b-laco-completo" / "obra-laco"


@unittest.skipUnless((OBRA / "dividir_conta.py").exists(), "sem a obra do laço")
class TestAuditorDoLaco(unittest.TestCase):
    def test_teste_e_funcao_arredondam_diferente_em_0_15(self):
        sys.path.insert(0, str(OBRA))
        try:
            from dividir_conta import dividir_conta
        finally:
            sys.path.remove(str(OBRA))
        linha = 'esperado = (Decimal(str(total)) * Decimal("1.1")).quantize(Decimal("0.01"))'
        self.assertIn(linha, (OBRA / "test_dividir_conta.py").read_text())
        esperado_no_teste = (Decimal("0.15") * Decimal("1.1")).quantize(Decimal("0.01"))
        soma_da_funcao = sum(Decimal(str(p)) for p in dividir_conta(0.15, 1))
        self.assertEqual((esperado_no_teste, soma_da_funcao), (Decimal("0.16"), Decimal("0.17")))


if __name__ == "__main__":
    unittest.main()

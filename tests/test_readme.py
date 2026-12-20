"""Os números do README batem com os JSON gravados (nada digitado errado)."""
import json, pathlib, sys, unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bancada"))
import avaliar  # noqa: E402


@unittest.skipUnless((RAIZ / "resultados" / "rodada2" / "bancada.json").exists(), "sem resultados")
class TestReadme(unittest.TestCase):
    def setUp(self):
        self.readme = (RAIZ / "README.md").read_text()
        self.r1 = json.loads((RAIZ / "resultados" / "bancada.json").read_text())
        self.r2 = json.loads((RAIZ / "resultados" / "rodada2" / "bancada.json").read_text())
        self.ex = json.loads((RAIZ / "resultados" / "extras.json").read_text())["extras"]

    def test_tabela_dos_plantados(self):
        for k, (nome, _) in avaliar.ARRANJOS.items():
            a, b = self.r1["placar"][k], self.r2["placar"][k]
            linha = f"| ({k}) {nome} | {a['achados']}/{a['possiveis']} | {b['achados']}/{b['possiveis']} |"
            self.assertIn(linha, self.readme)

    def test_tabela_dos_extras(self):
        pe = avaliar.placar_extras(self.ex)
        for k, (nome, _) in avaliar.ARRANJOS.items():
            self.assertIn(f"| ({k}) {nome} | {pe[k]['achados']}/{pe[k]['possiveis']} |", self.readme)
        ac, so = pe["_acrescentou"], pe["_so_ele"]
        self.assertIn(f"a 1ª passada do Claude achou {pe['_primeira']}, e a revisão acrescentou {pe['e']['achados'] - pe['_primeira']}", self.readme)
        self.assertIn(f"Codex {ac['codex']}, sessão nova do Claude {ac['claude2']}, Gemini {ac['gemini']}. Só o Codex achou {so['codex']};", self.readme)
        self.assertIn(f"Sobraram {len(self.ex)}:", self.readme)

    def test_tempos(self):
        t = self.r1["tempo_medio_s"]
        self.assertIn(f"Claude {t['claude1']:.0f} s, sessão nova do Claude {t['claude2']:.0f} s, Codex {t['codex']:.0f} s, "
                      f"Gemini {t['gemini']:.0f} s", self.readme)

    def test_secao_do_processo(self):
        self.assertIn("### O processo, do início ao fim", self.readme)


if __name__ == "__main__":
    unittest.main()

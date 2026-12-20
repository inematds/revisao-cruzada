"""Testes do avaliador e da bancada (sem modelo)."""
import importlib.util, json, re, pathlib, subprocess, sys, unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bancada"))
import avaliar  # noqa: E402

CASOS1 = sorted(p for p in (RAIZ / "bancada" / "casos").iterdir() if p.is_dir())
CASOS2 = sorted(p for p in (RAIZ / "bancada" / "casos2").iterdir() if p.is_dir())
CASOS = CASOS1 + CASOS2


def caso(veredito, ok=None, erros=("B1", "B2", "B3")):
    achados = [(f, p, {"linha": 1, "descricao": "x"}) for f, p in
               [("F1", "claude1"), ("F2", "claude2"), ("F3", "codex"), ("F4", "gemini"), ("F5", "codex")]]
    return {"caso": "t", "erros": list(erros), "achados": achados, "veredito": veredito,
            "ok": ok or {"claude1": True, "claude2": True, "codex": True, "gemini": True}}


class TestPlacar(unittest.TestCase):
    def test_uniao_e_so_ele(self):
        c = caso({"F1": "B1", "F2": None, "F3": "B2", "F4": "B2", "F5": "B3"})
        tot, sobre = avaliar.placar([c])
        self.assertEqual(tot["a"]["achados"], 1)
        self.assertEqual(tot["b"]["achados"], 1)
        self.assertEqual(tot["b"]["fora"], 1)
        self.assertEqual(tot["c"]["achados"], 3)
        self.assertEqual(tot["d"]["achados"], 2)
        self.assertEqual(tot["e"]["achados"], 3)
        self.assertEqual(sobre["perdidos_pela_1a"], 2)
        self.assertEqual(sobre["so_ele"]["codex"], 1)      # B3 só o codex
        self.assertEqual(sobre["so_ele"]["gemini"], 0)     # B2 os dois
        self.assertEqual(sobre["por_revisor"]["gemini"], 1)

    def test_papel_que_falhou_nao_vira_zero(self):
        c = caso({"F1": "B1", "F3": "B2", "F5": "B3"}, ok={"claude1": True, "claude2": True, "codex": False, "gemini": True})
        tot, _ = avaliar.placar([c])
        self.assertEqual(tot["c"]["casos"], 0)
        self.assertEqual(tot["e"]["possiveis"], 0)
        self.assertEqual(tot["a"]["casos"], 1)

    def test_le_veredito_filtra(self):
        ach = [("F1", "x", {}), ("F2", "x", {}), ("F3", "x", {})]
        gab = {"erros": [{"id": "B1"}]}
        self.assertEqual(avaliar.le_veredito({"F1": "B1", "F2": "B9"}, ach, gab), {"F1": "B1", "F2": None, "F3": None})

    def test_por_linha(self):
        gab = {"erros": [{"id": "B1", "linha": 10}, {"id": "B2", "linha": 30}]}
        ach = [("F1", "codex", {"linha": 12}), ("F2", "codex", {"linha": "x"}), ("F3", "gemini", {"linha": 27})]
        self.assertEqual(avaliar.por_linha(ach, gab), {"codex": {"B1"}})

    def test_junta_anonimo_e_deterministico(self):
        por = {"claude1": [{"linha": 1}], "codex": [{"linha": 2}], "gemini": [{"linha": 3}]}
        a, b = avaliar.junta_achados(por, 7), avaliar.junta_achados(por, 7)
        self.assertEqual(a, b)
        p = avaliar.prompt_juiz("d", "x = 1", {"erros": [{"id": "B1", "linha": 1, "descricao": "e"}]}, a)
        for nome in ("claude1", "codex", "gemini"):
            self.assertNotIn(nome, p)


class TestBancada(unittest.TestCase):
    """Cada erro plantado é real: os testes visíveis passam e a reprodução de cada erro falha."""

    def test_total_de_erros(self):
        n = sum(len(json.loads((c / "gabarito.json").read_text())["erros"]) for c in CASOS1)
        self.assertTrue(25 <= n <= 32, n)
        self.assertTrue(6 <= len(CASOS1) <= 8)

    def test_testes_visiveis_passam(self):
        for c in CASOS:
            r = subprocess.run([sys.executable, "-m", "unittest", "-q", "test_codigo"], cwd=c, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{c.name}: {r.stderr[-300:]}")

    def test_cada_erro_reproduz_e_linha_existe(self):
        for c in CASOS:
            g = json.loads((c / "gabarito.json").read_text())
            n = len((c / "codigo.py").read_text().splitlines())
            self.assertTrue(3 <= len(g["erros"]) <= 5, c.name)
            for e in g["erros"]:
                self.assertTrue(1 <= e["linha"] <= n, (c.name, e["id"]))
                spec = importlib.util.spec_from_file_location("m", c / "codigo.py")
                m = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(m)
                with self.assertRaises(Exception, msg=f"{c.name} {e['id']} não reproduz"):
                    exec(e["repro"], {"m": m})

    def test_codigo_sem_dica(self):
        for c in CASOS:
            texto = (c / "codigo.py").read_text().lower()
            self.assertIsNone(re.search(r"\b(bug|fixme|todo|xxx|plantad\w*)\b", texto), c.name)

    def test_caso_testes_passam_mas_errado(self):
        marcados = [c for c in CASOS1 if json.loads((c / "gabarito.json").read_text()).get("testes_passam_mas_errado")]
        self.assertEqual(len(marcados), 1)


if __name__ == "__main__":
    unittest.main()

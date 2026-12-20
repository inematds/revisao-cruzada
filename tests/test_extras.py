"""Os defeitos extras (fora do gabarito) que contamos são reais, e nenhum achado 'null' ficou sem decisão."""
import importlib.util, json, pathlib, sys, unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "bancada"))
import avaliar  # noqa: E402

EXTRAS = RAIZ / "resultados" / "extras.json"


def bancada(rodada):
    p = RAIZ / "resultados" / ("bancada.json" if rodada == 1 else f"rodada{rodada}/bancada.json")
    return json.loads(p.read_text()) if p.exists() else None


def pasta(rodada, caso):
    return RAIZ / "bancada" / ("casos" if rodada == 1 else f"casos{rodada}") / caso


@unittest.skipUnless(EXTRAS.exists(), "sem extras.json")
class TestExtras(unittest.TestCase):
    def setUp(self):
        self.dados = json.loads(EXTRAS.read_text())

    def test_cada_extra_tem_regra_citada_e_reproduz(self):
        for e in self.dados["extras"]:
            p = pasta(e["rodada"], e["caso"])
            self.assertIn(e["regra"], (p / "descricao.md").read_text(), e["id"])
            spec = importlib.util.spec_from_file_location("m", p / "codigo.py")
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            with self.assertRaises(Exception, msg=f"{e['id']} não reproduz"):
                exec(e["repro"], {"m": m})

    def test_quem_achou_bate_com_as_respostas_cruas(self):
        for e in self.dados["extras"]:
            b = bancada(e["rodada"])
            if not b:
                continue
            caso = next(c for c in b["por_caso"] if c["caso"] == e["caso"])
            achados = {a["fid"]: a for a in caso["achados"]}
            self.assertEqual(sorted({achados[f]["papel"] for f in e["achados"]}), sorted(e["acharam"]), e["id"])
            for f in e["achados"]:
                self.assertIsNone(caso["veredito"].get(f), f"{e['id']} {f} já estava no gabarito")

    def test_todo_achado_null_foi_decidido(self):
        decididos = set()
        for e in self.dados["extras"]:
            decididos |= {(e["rodada"], e["caso"], f) for f in e["achados"]}
        for r in self.dados["recusados"]:
            decididos |= {(r["rodada"], r["caso"], f.strip()) for f in r["achado"].split(",")}
        for rodada in (1, 2):
            b = bancada(rodada)
            if not b:
                continue
            for c in b["por_caso"]:
                for a in c["achados"]:
                    if c["veredito"].get(a["fid"]) is None:
                        self.assertIn((rodada, c["caso"], a["fid"]), decididos, (rodada, c["caso"], a["fid"]))

    def test_placar_dos_extras(self):
        tot = avaliar.placar_extras(self.dados["extras"])
        self.assertEqual(tot["e"]["achados"], len({e["id"] for e in self.dados["extras"]
                                                     if set(e["acharam"]) & {"claude1", "codex", "gemini"}}))
        self.assertLessEqual(tot["a"]["achados"], tot["b"]["achados"])
        self.assertEqual(tot["a"]["achados"], tot["_primeira"])
        for p in avaliar.REVISORES:
            self.assertLessEqual(tot["_so_ele"][p], tot["_acrescentou"][p])


if __name__ == "__main__":
    unittest.main()

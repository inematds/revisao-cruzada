"""Testes do rc.py sem chamar modelo nenhum (CLIs e respostas simuladas)."""
import json, os, pathlib, sys, tempfile, unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import rc  # noqa: E402


def falso(respostas):
    """Devolve uma função `chama` que responde em ordem por rótulo-prefixo e registra as chamadas."""
    chamadas = []

    def chama(modelo, prompt, rotulo=""):
        chamadas.append((modelo, rotulo))
        for prefixo, texto in respostas:
            if rotulo.startswith(prefixo):
                t = texto(len(chamadas)) if callable(texto) else texto
                return {"modelo": modelo, "modelo_exato": modelo + "-x", "ok": True, "texto": t,
                        "segundos": 0.0, "erro": None, "rotulo": rotulo}
        return {"modelo": modelo, "modelo_exato": None, "ok": False, "texto": "", "segundos": 0.0,
                "erro": "sem resposta simulada", "rotulo": rotulo}
    chama.chamadas = chamadas
    return chama


class TestTeto(unittest.TestCase):
    def test_para_no_teto_sem_consenso(self):
        ch = falso([("idaevolta:A", "resposta"), ("idaevolta:B", "tem furo\nVEREDITO: DIVERGE")])
        t, res = rc.idaevolta("tarefa", teto=3, p=rc.papeis(), chama=ch)
        criticas = [r for _, r in ch.chamadas if r.startswith("idaevolta:B")]
        self.assertEqual(len(criticas), 3)
        self.assertFalse(res["convergiu"])
        self.assertEqual(res["motivo"], "teto")
        self.assertIn("SEM CONSENSO", "\n".join(t.partes))
        # A responde 1 vez + revisa entre as críticas (teto-1): nunca depois da última
        self.assertEqual(len([r for _, r in ch.chamadas if r.startswith("idaevolta:A")]), 3)

    def test_teto_configuravel(self):
        ch = falso([("idaevolta:A", "x"), ("idaevolta:B", "VEREDITO: DIVERGE")])
        _, res = rc.idaevolta("t", teto=1, chama=ch)
        self.assertEqual(len(ch.chamadas), 2)
        self.assertEqual(res["rodadas"], 1)

    def test_para_quando_concorda(self):
        ch = falso([("idaevolta:A", "x"), ("idaevolta:B", "nada a mudar\nVEREDITO: DE ACORDO")])
        _, res = rc.idaevolta("t", teto=5, chama=ch)
        self.assertTrue(res["convergiu"])
        self.assertEqual(res["rodadas"], 1)
        self.assertEqual(len(ch.chamadas), 2)

    def test_sem_linha_de_veredito_nao_e_acordo(self):
        ch = falso([("idaevolta:A", "x"), ("idaevolta:B", "parece bom, concordo em geral")])
        _, res = rc.idaevolta("t", teto=2, chama=ch)
        self.assertFalse(res["convergiu"])

    def test_teto_zero_recusado(self):
        with self.assertRaises(ValueError):
            rc.idaevolta("t", teto=0, chama=falso([]))

    def test_laco_respeita_teto_e_usa_auditor_c(self):
        ch = falso([("laco:plano", "1. a"), ("laco:ataque", "furo\nVEREDITO: DIVERGE"), ("laco:replano", "1. b"),
                    ("laco:executa", "=== ARQUIVO: x.py ===\nprint(1)\n=== FIM ==="),
                    ("laco:auditor", "ok\nVEREDITO: SEGUIU")])
        with tempfile.TemporaryDirectory() as d:
            _, parado = rc.laco("t", teto=2, p=rc.papeis(), saida=d, chama=ch)
            self.assertEqual(parado["etapa"], "sem_acordo")
            self.assertNotIn("laco:executa", [r for _, r in ch.chamadas])
            ch.chamadas.clear()
            _, res = rc.laco("t", teto=2, p=rc.papeis(), saida=d, seguir_sem_acordo=True, chama=ch)
            self.assertTrue((pathlib.Path(d) / "obra-laco" / "x.py").exists())
        self.assertEqual(len([r for _, r in ch.chamadas if r.startswith("laco:ataque")]), 2)
        self.assertEqual(res["veredito_auditor"], "SEGUIU")
        self.assertFalse(res["acordo_plano"])
        auditor = [m for m, r in ch.chamadas if r == "laco:auditor"]
        self.assertEqual(auditor, ["gemini"])


class TestPapeis(unittest.TestCase):
    def test_so_um(self):
        self.assertEqual(rc.papeis("claude"), {"A": "claude", "B": "claude", "C": "claude"})

    def test_tres(self):
        self.assertEqual(rc.papeis(), {"A": "claude", "B": "codex", "C": "gemini"})

    def test_perguntar_em_paralelo_e_compara(self):
        ch = falso([("perguntar:A", "42"), ("perguntar:B", "41"), ("perguntar:compara", "divergem")])
        _, r = rc.perguntar("quanto?", p=rc.papeis("codex"), chama=ch)
        self.assertEqual(r["texto"], "divergem")
        self.assertTrue(all(m == "codex" for m, _ in ch.chamadas))


class TestParsing(unittest.TestCase):
    def test_claude_ok(self):
        out = json.dumps({"result": "oi", "modelUsage": {"claude-opus-5-5": {}}, "is_error": False})
        self.assertEqual(rc.parse_claude(out), ("oi", "claude-opus-5-5", None))

    def test_claude_lixo(self):
        texto, _, erro = rc.parse_claude("Error: not logged in")
        self.assertEqual(texto, "")
        self.assertTrue(erro)

    def test_claude_is_error(self):
        _, _, erro = rc.parse_claude(json.dumps({"result": "limite de uso", "is_error": True}))
        self.assertIn("erro", erro)

    def test_agy_ok(self):
        out = "log qualquer\n" + json.dumps({"status": "SUCCESS", "response": "OK\n"})
        self.assertEqual(rc.parse_agy(out), ("OK\n", None))

    def test_agy_vazio_negado(self):
        out = json.dumps({"status": "SUCCESS", "response": "", "denied_actions": ["run_command"]})
        texto, erro = rc.parse_agy(out)
        self.assertEqual(texto, "")
        self.assertIn("BLOQUEADO", erro)

    def test_agy_sem_saida(self):
        self.assertEqual(rc.parse_agy(""), ("", "saida vazia"))

    def test_codex_modelo(self):
        self.assertEqual(rc.parse_codex_modelo("OpenAI Codex\nworkdir: /x\nmodel: gpt-6.3-astra\n"), "gpt-6.3-astra")

    def test_veredito(self):
        self.assertEqual(rc.veredito("bla\n**VEREDITO: DE ACORDO**"), "DE ACORDO")
        self.assertEqual(rc.veredito("VEREDITO: DIVERGE\n...\nVEREDITO: de acordo"), "DE ACORDO")
        self.assertIsNone(rc.veredito("concordo"))

    def test_json_da_resposta(self):
        self.assertEqual(rc.json_da_resposta('texto\n```json\n{"a": 1}\n```\nfim'), {"a": 1})
        self.assertEqual(rc.json_da_resposta('antes {"b": [1]} depois'), {"b": [1]})
        self.assertIsNone(rc.json_da_resposta("sem json"))

    def test_extrai_arquivos_recusa_caminho(self):
        t = "=== ARQUIVO: ok.py ===\na\n=== FIM ===\n=== ARQUIVO: ../mal.py ===\nb\n=== FIM ==="
        self.assertEqual(rc.extrai_arquivos(t), {"ok.py": "a\n"})


class TestChamar(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".jsonl")
        os.environ["RC_LOG"] = self.tmp.name

    def tearDown(self):
        os.environ.pop("RC_LOG", None)
        os.unlink(self.tmp.name)

    def _log(self):
        return [json.loads(l) for l in open(self.tmp.name)]

    def test_claude_simulado_registra(self):
        def roda(cmd, entrada, cwd, timeout):
            self.assertEqual(cmd[:2], ["claude", "-p"])
            self.assertIn("--tools", cmd)
            return 0, json.dumps({"result": "achei 2", "modelUsage": {"claude-opus-5-5": {}}}), "", False
        r = rc.chamar("claude", "revise", rotulo="t", roda=roda)
        self.assertTrue(r["ok"])
        log = self._log()
        self.assertEqual(log[0]["modelo_exato"], "claude-opus-5-5")
        self.assertEqual(log[0]["tam_resposta"], len("achei 2"))

    def test_codex_le_prompt_do_stdin(self):
        def roda(cmd, entrada, cwd, timeout):
            self.assertEqual(cmd[-1], "-")
            self.assertEqual(entrada, "revise")
            saida = cmd[cmd.index("-o") + 1]
            pathlib.Path(saida).write_text("resposta do codex")
            return 0, "", "model: gpt-6.3-astra\n", False
        r = rc.chamar("codex", "revise", roda=roda)
        self.assertEqual((r["ok"], r["texto"], r["modelo_exato"]), (True, "resposta do codex", "gpt-6.3-astra"))

    def test_estouro_de_tempo_e_falha(self):
        r = rc.chamar("gemini", "x", roda=lambda *a: (-9, "", "", True), timeout=5)
        self.assertFalse(r["ok"])
        self.assertIn("tempo esgotado", r["erro"])
        self.assertFalse(self._log()[0]["ok"])

    def test_resposta_vazia_e_falha_nao_zero(self):
        r = rc.chamar("codex", "x", roda=lambda *a: (0, "", "", False))
        self.assertFalse(r["ok"])
        self.assertEqual(r["erro"], "resposta vazia")

    def test_modelo_desconhecido(self):
        with self.assertRaises(ValueError):
            rc.chamar("ollama", "x", roda=lambda *a: (0, "", "", False))

    def test_cli_ausente_vira_falha_registrada(self):
        rc_, out, err, estourou = rc._roda(["nao-existe-cli-xyz"], None, tempfile.gettempdir(), 5)
        self.assertEqual(rc_, 127)
        self.assertFalse(estourou)

    def test_timeout_real_mata_o_processo(self):
        rc_, _, _, estourou = rc._roda(["sleep", "5"], None, tempfile.gettempdir(), 1)
        self.assertTrue(estourou)


if __name__ == "__main__":
    unittest.main()

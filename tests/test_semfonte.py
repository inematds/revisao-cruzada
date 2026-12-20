"""SemFonte: o repo inteiro (inclusive respostas cruas dos modelos) não pode citar a referência que inspirou o tema.

Os termos são montados por partes para que este arquivo não reprove a si mesmo.
"""
import pathlib, unittest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
_P = [("Ch", "ase"), ("Coun", "cil"), ("/coun", "cil"), ("coun", "cil"), ("Serp", "API"), ("SER ", "API"),
      ("Serp", "Api"), ("AF ", "Plus"), ("Review", "Bench"), ("review ", "bench"), ("Claudex ", "loop"),
      ("grill ", "me"), ("3JS ", "world")]
PROIBIDOS = ["".join(p) for p in _P]
PULAR_DIR = {".git", "__pycache__"}
BINARIO = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".woff", ".woff2", ".ttf", ".otf", ".mp4", ".pyc", ".zip"}


def arquivos():
    for p in RAIZ.rglob("*"):
        if p.is_file() and not (set(p.relative_to(RAIZ).parts) & PULAR_DIR) and p.suffix.lower() not in BINARIO:
            yield p


class SemFonte(unittest.TestCase):
    def test_nenhum_termo_proibido(self):
        achados = []
        for p in arquivos():
            try:
                texto = p.read_text(errors="ignore")
            except OSError:
                continue
            for termo in PROIBIDOS:
                if termo in texto:
                    achados.append(f"{p.relative_to(RAIZ)}: {termo!r}")
        self.assertEqual(achados, [], "termos da referência no repo:\n" + "\n".join(achados))

    def test_a_lista_esta_completa(self):
        self.assertEqual(len(PROIBIDOS), 13)


if __name__ == "__main__":
    unittest.main()

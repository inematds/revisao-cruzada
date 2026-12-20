#!/usr/bin/env python3
"""revisao-cruzada — outro modelo (ou uma sessão nova) confere o trabalho pronto.

Quatro níveis: perguntar · idaevolta · repassar · laco. Mais: medir (a bancada) e modelos.

Chama só CLIs logadas na ASSINATURA, cada pedido numa sessão nova:
  claude  -> `claude -p` (Claude Code), sem ferramentas, sem salvar sessão
  codex   -> `codex exec --skip-git-repo-check -s read-only --ephemeral` (conta padrão)
  gemini  -> `agy -p ... --model gemini-4-neon-high` (Antigravity)
Nunca API, chave, OpenRouter ou modelo local. Tudo é texto: o modelo devolve o texto/código,
e este script grava. Nenhuma CLI ganha permissão de editar arquivo.
Só biblioteca padrão do Python 3.
"""
import argparse, datetime, json, os, pathlib, re, signal, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

RAIZ = pathlib.Path(__file__).resolve().parent
TIMEOUT = int(os.environ.get("RC_TIMEOUT", "300"))          # segundos por chamada
TETO = int(os.environ.get("RC_TETO", "3"))                  # rodadas de ida e volta
GEMINI_MODELO = os.environ.get("RC_GEMINI_MODELO", "gemini-4-neon-high")
CLAUDE_MODELO = os.environ.get("RC_CLAUDE_MODELO", "")      # vazio = o padrão da sua assinatura
CODEX_MODELO = os.environ.get("RC_CODEX_MODELO", "")        # vazio = o padrão do seu Codex
MODELOS = ("claude", "codex", "gemini")
_trava_log = threading.Lock()


def log_path():
    return pathlib.Path(os.environ.get("RC_LOG", RAIZ / "execucoes.jsonl"))


# ------------------------------------------------------------------ leitura das respostas
def parse_claude(stdout):
    """`claude -p --output-format json` -> (texto, modelo exato, erro)."""
    try:
        d = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return "", None, "saida nao e JSON"
    modelo = None
    if isinstance(d.get("modelUsage"), dict) and d["modelUsage"]:
        modelo = ",".join(d["modelUsage"].keys())
    texto = d.get("result") or ""
    if d.get("is_error"):
        return texto, modelo, "claude marcou erro: " + texto[:200]
    return texto, modelo, None


def parse_agy(stdout):
    """`agy -p --output-format json` -> (texto, erro). Sem tela, ele pode negar ação em silêncio."""
    linhas = [l for l in (stdout or "").strip().splitlines() if l.strip()]
    if not linhas:
        return "", "saida vazia"
    try:
        d = json.loads(linhas[-1])
    except json.JSONDecodeError:
        return "", "saida nao e JSON"
    texto = d.get("response") or ""
    if not texto.strip() and d.get("denied_actions"):
        return "", f"BLOQUEADO: o agy negou {d['denied_actions']}"
    if d.get("status") not in (None, "SUCCESS") and not texto.strip():
        return "", f"status {d.get('status')}"
    return texto, None


def parse_codex_modelo(stderr):
    m = re.search(r"^model:\s*(\S+)", stderr or "", re.M)
    return m.group(1) if m else None


def _roda(cmd, entrada, cwd, timeout):
    """Roda numa sessão de processo própria; no estouro mata o grupo inteiro (sem órfãos)."""
    try:
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.PIPE if entrada is not None else subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    except OSError as e:  # CLI ausente ou pedido longo demais para a linha de comando
        return 127, "", f"nao consegui rodar {cmd[0]}: {e}", False
    try:
        out, err = p.communicate(entrada, timeout=timeout)
        return p.returncode, out, err, False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, err = p.communicate()
        return -9, out or "", err or "", True


def chamar(modelo, prompt, rotulo="", timeout=None, roda=None):
    """Um pedido = uma sessão nova, numa pasta temporária vazia (o modelo só vê o que está no prompt).

    Devolve dict: modelo, modelo_exato, ok, texto, segundos, erro. Falha NUNCA vira resposta vazia aceita.
    `roda` pode ser trocado nos testes (simula a CLI sem chamar modelo).
    """
    roda = roda or _roda
    timeout = timeout or TIMEOUT
    pasta = tempfile.mkdtemp(prefix="rc-")
    t0 = time.time()
    exato, erro, texto = None, None, ""
    if modelo == "claude":
        cmd = ["claude", "-p", "--output-format", "json", "--tools", "", "--no-session-persistence"]
        if CLAUDE_MODELO:
            cmd += ["--model", CLAUDE_MODELO]
        rc, out, err, estourou = roda(cmd, prompt, pasta, timeout)
        if not estourou:
            texto, exato, erro = parse_claude(out)
    elif modelo == "codex":
        saida = os.path.join(pasta, "resposta.txt")
        cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "read-only", "--ephemeral", "-o", saida]
        if CODEX_MODELO:
            cmd += ["-m", CODEX_MODELO]
        cmd += ["-"]  # o prompt vai pelo stdin: sem isso o codex fica esperando o stdin fechar
        rc, out, err, estourou = roda(cmd, prompt, pasta, timeout)
        exato = parse_codex_modelo(err)
        if not estourou:
            texto = pathlib.Path(saida).read_text() if os.path.exists(saida) else ""
    elif modelo == "gemini":
        # Sem tela, o agy nega em silêncio qualquer comando de terminal e volta vazio (BLOQUEADO).
        # Tudo o que ele precisa vai no texto do pedido; pedimos resposta só em texto.
        prompt = prompt + "\n\n(Responda só com texto. Não rode comandos nem abra arquivos: tudo está neste pedido.)"
        cmd = ["agy", "-p", prompt, "--model", GEMINI_MODELO, "--output-format", "json", "--add-dir", pasta]
        rc, out, err, estourou = roda(cmd, None, pasta, timeout)
        exato = GEMINI_MODELO
        if not estourou:
            texto, erro = parse_agy(out)
    else:
        raise ValueError(f"modelo desconhecido: {modelo}")
    if estourou:
        erro = f"tempo esgotado ({timeout}s)"
    elif not erro and rc != 0:
        erro = f"rc={rc}: {(err or '')[-300:]}"
    elif not erro and not texto.strip():
        erro = "resposta vazia"
    seg = round(time.time() - t0, 1)
    r = {"modelo": modelo, "modelo_exato": exato, "ok": erro is None, "texto": texto,
         "segundos": seg, "erro": erro, "rotulo": rotulo, "bruto": (out or "")[-2000:]}
    registra(r, prompt)
    print(f"   · {rotulo or modelo}: {modelo} ({exato or '?'}) {seg}s, {len(texto)} car." +
          (f" FALHOU: {erro}" if erro else ""), file=sys.stderr, flush=True)
    return r


def registra(r, prompt):
    linha = {"quando": datetime.datetime.now().isoformat(timespec="seconds"), "rotulo": r["rotulo"],
             "modelo": r["modelo"], "modelo_exato": r["modelo_exato"], "ok": r["ok"], "segundos": r["segundos"],
             "tam_prompt": len(prompt), "tam_resposta": len(r["texto"]), "erro": r["erro"]}
    with _trava_log:
        with open(log_path(), "a") as f:
            f.write(json.dumps(linha, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ utilidades de texto
VEREDITO_RE = re.compile(r"VEREDITO:\s*\**\s*(DE ACORDO|DIVERGE|SEGUIU|DESVIOU)", re.I)


def veredito(texto):
    """Última linha VEREDITO: ... ; sem a linha = não convergiu (nunca supõe acordo)."""
    achados = VEREDITO_RE.findall(texto or "")
    return achados[-1].upper() if achados else None


def json_da_resposta(texto):
    """Último objeto JSON do texto (o modelo às vezes escreve antes ou depois)."""
    blocos = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", texto or "", re.S)
    cands = blocos[::-1] if blocos else []
    i, j = (texto or "").find("{"), (texto or "").rfind("}")
    if i >= 0 and j > i:
        cands.append(texto[i:j + 1])
    for c in cands:
        try:
            return json.loads(c)
        except json.JSONDecodeError:
            continue
    return None


ARQ_RE = re.compile(r"^=== ARQUIVO: (\S+) ===\n(.*?)^=== FIM ===", re.S | re.M)


def extrai_arquivos(texto):
    """Blocos `=== ARQUIVO: nome ===` ... `=== FIM ===` -> {nome: conteúdo}. Nome com / ou .. é recusado."""
    out = {}
    for nome, corpo in ARQ_RE.findall(texto or ""):
        if "/" in nome or ".." in nome or nome.startswith("."):
            continue
        out[nome] = corpo
    return out


def papeis(so_um=None, a="claude", b="codex", c="gemini"):
    """Quem faz cada papel. Com --so-um, todos os papéis são o mesmo modelo — cada chamada é sessão nova."""
    if so_um:
        return {"A": so_um, "B": so_um, "C": so_um}
    return {"A": a, "B": b, "C": c}


def _le_arquivos(lista):
    partes = []
    for a in lista or []:
        p = pathlib.Path(a)
        partes.append(f"--- arquivo {p.name} ---\n{p.read_text()}\n--- fim de {p.name} ---")
    return "\n\n".join(partes)


class Transcricao:
    def __init__(self, titulo):
        self.partes = [f"# {titulo}\n", f"_{datetime.datetime.now():%d/%m/%Y %H:%M}_\n"]
        self.chamadas = []

    def etapa(self, nome, r):
        self.chamadas.append({k: r[k] for k in ("rotulo", "modelo", "modelo_exato", "ok", "segundos", "erro")})
        cab = f"## {nome} — {r['modelo']} ({r['modelo_exato'] or '?'}), {r['segundos']} s"
        corpo = r["texto"].strip() if r["ok"] else f"**FALHOU:** {r['erro']}"
        self.partes.append(f"{cab}\n\n{corpo}\n")

    def nota(self, txt):
        self.partes.append(f"> {txt}\n")

    def grava(self, saida, nome):
        if not saida:
            print("\n".join(self.partes))
            return None
        d = pathlib.Path(saida)
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{nome}.md").write_text("\n".join(self.partes))
        (d / f"{nome}.json").write_text(json.dumps({"chamadas": self.chamadas}, ensure_ascii=False, indent=2))
        print(f"gravado: {d / (nome + '.md')}", file=sys.stderr)
        return d / f"{nome}.md"


# ------------------------------------------------------------------ nível 1: perguntar
def perguntar(tarefa, contexto="", p=None, chama=chamar):
    """Os dois fazem a MESMA tarefa às cegas, em paralelo; depois A (sessão nova) compara."""
    p = p or papeis()
    t = Transcricao("Nível 1 — Perguntar (segunda opinião às cegas)")
    pedido = f"{tarefa}\n\n{contexto}".strip() + "\n\nResponda de forma direta."
    with ThreadPoolExecutor(2) as ex:
        fa = ex.submit(chama, p["A"], pedido, "perguntar:A")
        fb = ex.submit(chama, p["B"], pedido, "perguntar:B")
        ra, rb = fa.result(), fb.result()
    t.etapa(f"A ({p['A']}) faz a tarefa", ra)
    t.etapa(f"B ({p['B']}) faz a mesma tarefa sem ver A", rb)
    if not (ra["ok"] and rb["ok"]):
        t.nota("Uma das respostas falhou: sem comparação (nada inventado).")
        return t, None
    comp = (f"Duas respostas independentes para a mesma tarefa.\n\nTAREFA:\n{tarefa}\n\n{contexto}\n\n"
            f"RESPOSTA 1:\n{ra['texto']}\n\nRESPOSTA 2:\n{rb['texto']}\n\n"
            "Compare. Liste: (1) onde concordam; (2) onde DIVERGEM, com qual está certa e por quê; "
            "(3) o que só uma delas viu. Seja curto.")
    rc_ = chama(p["A"], comp, "perguntar:compara")
    t.etapa(f"A ({p['A']}), sessão nova, compara as duas", rc_)
    return t, rc_


# ------------------------------------------------------------------ nível 2: ida e volta
def idaevolta(tarefa, contexto="", teto=None, p=None, chama=chamar):
    """A responde; B critica e dá VEREDITO; A revisa. Para no acordo ou no TETO (avisa, não gasta mais)."""
    p = p or papeis()
    teto = TETO if teto is None else int(teto)
    if teto < 1:
        raise ValueError("teto precisa ser >= 1")
    t = Transcricao(f"Nível 2 — Ida e volta (teto de {teto} rodadas)")
    ra = chama(p["A"], f"{tarefa}\n\n{contexto}".strip(), "idaevolta:A0")
    t.etapa(f"A ({p['A']}) responde", ra)
    if not ra["ok"]:
        return t, {"convergiu": False, "rodadas": 0, "motivo": "A falhou"}
    atual = ra["texto"]
    for rodada in range(1, teto + 1):
        crit = (f"Você é o revisor. TAREFA:\n{tarefa}\n\n{contexto}\n\nRESPOSTA ATUAL:\n{atual}\n\n"
                "Aponte só problemas reais (erro, caso não tratado, contradição), em lista curta. "
                "Se não houver nada que mude o resultado, diga isso. Termine com UMA linha exata: "
                "`VEREDITO: DE ACORDO` ou `VEREDITO: DIVERGE`.")
        rb = chama(p["B"], crit, f"idaevolta:B{rodada}")
        t.etapa(f"Rodada {rodada} — B ({p['B']}) critica", rb)
        if not rb["ok"]:
            return t, {"convergiu": False, "rodadas": rodada, "motivo": "B falhou"}
        v = veredito(rb["texto"])
        if v == "DE ACORDO":
            t.nota(f"Convergiu na rodada {rodada}.")
            return t, {"convergiu": True, "rodadas": rodada, "final": atual}
        if rodada == teto:
            break
        rev = (f"TAREFA:\n{tarefa}\n\n{contexto}\n\nSUA RESPOSTA:\n{atual}\n\nCRÍTICA DO REVISOR:\n{rb['texto']}\n\n"
               "Revise a resposta. Aceite o que estiver certo, recuse com motivo o que estiver errado. "
               "Devolva a resposta completa revisada.")
        ra = chama(p["A"], rev, f"idaevolta:A{rodada}")
        t.etapa(f"Rodada {rodada} — A ({p['A']}) revisa", ra)
        if not ra["ok"]:
            return t, {"convergiu": False, "rodadas": rodada, "motivo": "A falhou"}
        atual = ra["texto"]
    t.nota(f"SEM CONSENSO depois de {teto} rodada{'s' if teto > 1 else ''}: parei aqui para não gastar cota. "
           "Decida você entre a resposta atual e a última crítica (ou rode de novo com --teto maior).")
    return t, {"convergiu": False, "rodadas": teto, "motivo": "teto", "final": atual}


# ------------------------------------------------------------------ nível 3: repassar
def repassar(parte, contexto="", para=None, conferir=False, p=None, chama=chamar):
    """Entrega UMA parte da tarefa para o outro modelo e traz o resultado (opcional: A confere)."""
    p = p or papeis()
    quem = para or p["B"]
    t = Transcricao(f"Nível 3 — Repassar (parte entregue ao {quem})")
    rb = chama(quem, f"Faça só esta parte do trabalho e devolva o resultado pronto.\n\nPARTE:\n{parte}\n\n{contexto}".strip(),
               "repassar:B")
    t.etapa(f"{quem} faz a parte", rb)
    if conferir and rb["ok"]:
        rc_ = chama(p["A"], f"Outro modelo fez esta parte:\nPARTE:\n{parte}\n\n{contexto}\n\nRESULTADO:\n{rb['texto']}\n\n"
                    "Confira antes de eu usar: está certo e completo? Liste o que falta ou está errado, curto.",
                    "repassar:confere")
        t.etapa(f"A ({p['A']}) confere antes de usar", rc_)
    return t, rb


# ------------------------------------------------------------------ nível 4: laço
def laco(tarefa, contexto="", teto=None, p=None, saida=None, seguir_sem_acordo=False, chama=chamar):
    """A planeja -> B ataca o plano até acordo (teto) -> A executa -> C, de contexto limpo, compara com o plano."""
    p = p or papeis()
    teto = TETO if teto is None else int(teto)
    t = Transcricao(f"Nível 4 — Laço (plano × crítica até {teto} rodadas, execução, auditor de contexto limpo)")
    pa = chama(p["A"], f"Escreva um PLANO numerado e curto (sem código ainda) para:\n{tarefa}\n\n{contexto}".strip(),
               "laco:plano")
    t.etapa(f"1. A ({p['A']}) planeja", pa)
    if not pa["ok"]:
        return t, {"etapa": "plano", "ok": False}
    plano = pa["texto"]
    acordo = False
    for rodada in range(1, teto + 1):
        rb = chama(p["B"], f"Ataque este PLANO antes de alguém executar. TAREFA:\n{tarefa}\n\nPLANO:\n{plano}\n\n"
                   "Aponte furos reais (caso esquecido, ordem errada, risco). Lista curta. Termine com UMA linha: "
                   "`VEREDITO: DE ACORDO` ou `VEREDITO: DIVERGE`.", f"laco:ataque{rodada}")
        t.etapa(f"2.{rodada} B ({p['B']}) ataca o plano", rb)
        if not rb["ok"]:
            return t, {"etapa": "ataque", "ok": False}
        if veredito(rb["texto"]) == "DE ACORDO":
            acordo = True
            break
        if rodada == teto:
            if not seguir_sem_acordo:
                t.nota(f"Plano SEM CONSENSO depois de {teto} rodadas: parei antes de executar. Decida você "
                       "(ou rode de novo com --seguir-sem-acordo para executar o último plano mesmo assim).")
                return t, {"etapa": "sem_acordo", "ok": False, "acordo_plano": False, "plano": plano}
            t.nota(f"Plano sem consenso depois de {teto} rodadas: sigo com o último plano (--seguir-sem-acordo).")
            break
        pa = chama(p["A"], f"TAREFA:\n{tarefa}\n\nSEU PLANO:\n{plano}\n\nCRÍTICA:\n{rb['texto']}\n\n"
                   "Reescreva o PLANO numerado completo, aceitando o que estiver certo.", f"laco:replano{rodada}")
        t.etapa(f"2.{rodada} A ({p['A']}) reescreve o plano", pa)
        if not pa["ok"]:
            return t, {"etapa": "replano", "ok": False}
        plano = pa["texto"]
    ex = chama(p["A"], f"Execute este PLANO à risca.\nTAREFA:\n{tarefa}\n\n{contexto}\n\nPLANO:\n{plano}\n\n"
               "Devolva cada arquivo assim (nada de caminho, só o nome):\n=== ARQUIVO: nome.py ===\n<conteúdo>\n=== FIM ===",
               "laco:executa")
    t.etapa(f"3. A ({p['A']}) executa", ex)
    if not ex["ok"]:
        return t, {"etapa": "executa", "ok": False}
    arquivos = extrai_arquivos(ex["texto"])
    if saida and arquivos:
        obra = pathlib.Path(saida) / "obra-laco"
        obra.mkdir(parents=True, exist_ok=True)
        for n, c in arquivos.items():
            (obra / n).write_text(c)
        t.nota(f"Arquivos gravados em {obra}: {', '.join(sorted(arquivos))}")
    feito = "\n\n".join(f"--- {n} ---\n{c}" for n, c in arquivos.items()) or ex["texto"]
    au = chama(p["C"], f"Você não participou deste trabalho. Compare o QUE FOI FEITO com o PLANO aprovado.\n\n"
               f"TAREFA:\n{tarefa}\n\nPLANO:\n{plano}\n\nO QUE FOI FEITO:\n{feito}\n\n"
               "Para cada passo do plano: cumprido, parcial ou esquecido, com a linha ou trecho que prova. "
               "Depois liste defeitos que o plano previa evitar e o código tem. Termine com UMA linha: "
               "`VEREDITO: SEGUIU` ou `VEREDITO: DESVIOU`.", "laco:auditor")
    t.etapa(f"4. C ({p['C']}), contexto limpo, audita plano × feito", au)
    return t, {"etapa": "fim", "ok": au["ok"], "acordo_plano": acordo, "veredito_auditor": veredito(au["texto"]),
               "arquivos": sorted(arquivos)}


# ------------------------------------------------------------------ modelos
def modelos(ping=True):
    out = {}
    for m, cmd in (("claude", ["claude", "--version"]), ("codex", ["codex", "--version"]), ("gemini", ["agy", "--version"])):
        try:
            v = subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            out[m] = {"instalado": False}
            continue
        out[m] = {"instalado": True, "versao": v}
        if ping:
            r = chamar(m, "Responda só: OK", f"modelos:{m}", timeout=120)
            out[m].update({"logado": r["ok"] and "OK" in r["texto"].upper(), "modelo_exato": r["modelo_exato"],
                           "segundos": r["segundos"], "erro": r["erro"]})
    return out


# ------------------------------------------------------------------ CLI
def main(argv=None):
    ap = argparse.ArgumentParser(prog="rc.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def comum(s, com_teto=False):
        s.add_argument("tarefa", help="o pedido, em texto")
        s.add_argument("--arquivo", action="append", help="arquivo para pôr no pedido (repetível)")
        s.add_argument("--so-um", choices=MODELOS, help="usar só este modelo; cada papel é uma sessão nova")
        s.add_argument("--a", default="claude", choices=MODELOS)
        s.add_argument("--b", default="codex", choices=MODELOS)
        s.add_argument("--c", default="gemini", choices=MODELOS)
        s.add_argument("--saida", help="pasta para gravar a transcrição (.md + .json)")
        s.add_argument("--timeout", type=int, help="segundos por chamada (padrão 300)")
        if com_teto:
            s.add_argument("--teto", type=int, default=TETO, help="máximo de rodadas (padrão 3)")

    comum(sub.add_parser("perguntar", help="nível 1: segunda opinião às cegas"))
    comum(sub.add_parser("idaevolta", help="nível 2: debate com teto de rodadas"), True)
    s3 = sub.add_parser("repassar", help="nível 3: entrega uma parte para o outro")
    comum(s3)
    s3.add_argument("--para", choices=MODELOS)
    s3.add_argument("--conferir", action="store_true", help="A confere o resultado antes de usar")
    s4 = sub.add_parser("laco", help="nível 4: plano × crítica, execução, auditor de contexto limpo")
    comum(s4, True)
    s4.add_argument("--seguir-sem-acordo", action="store_true", help="no teto sem acordo, executa o último plano mesmo assim")
    sm = sub.add_parser("medir", help="roda a bancada de erros plantados")
    sm.add_argument("--casos", help="lista separada por vírgula (padrão: todos)")
    sm.add_argument("--paralelo", type=int, default=3)
    sm.add_argument("--so-avaliar", action="store_true", help="não chama revisores; só julga o que já está em cru/")
    sm.add_argument("--rodada", type=int, default=1, help="1 = bancada/casos; 2 = bancada/casos2 (mais difícil)")
    smo = sub.add_parser("modelos", help="diz quais CLIs estão instaladas e logadas")
    smo.add_argument("--sem-ping", action="store_true", help="só versão, sem o pedido curto de teste")
    a = ap.parse_args(argv)

    global TIMEOUT
    if getattr(a, "timeout", None):
        TIMEOUT = a.timeout
    if a.cmd == "modelos":
        print(json.dumps(modelos(ping=not a.sem_ping), ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "medir":
        sys.path.insert(0, str(RAIZ / "bancada"))
        import medir as bancada_medir
        return bancada_medir.main(casos=a.casos.split(",") if a.casos else None, paralelo=a.paralelo,
                                  so_avaliar=a.so_avaliar, rodada=a.rodada)
    p = papeis(a.so_um, a.a, a.b, a.c)
    ctx = _le_arquivos(a.arquivo)
    if a.cmd == "perguntar":
        t, _ = perguntar(a.tarefa, ctx, p)
    elif a.cmd == "idaevolta":
        t, res = idaevolta(a.tarefa, ctx, a.teto, p)
    elif a.cmd == "repassar":
        t, _ = repassar(a.tarefa, ctx, a.para, a.conferir, p)
    else:
        t, res = laco(a.tarefa, ctx, a.teto, p, saida=a.saida, seguir_sem_acordo=a.seguir_sem_acordo)
    t.grava(a.saida, a.cmd)
    return 0


if __name__ == "__main__":
    sys.exit(main())

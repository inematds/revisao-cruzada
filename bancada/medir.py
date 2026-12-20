"""Roda a bancada: 1ª passada do Claude, 3 revisões da lista dele (sessão nova do Claude, Codex, Gemini),
juiz por caso e placar. Respostas cruas em resultados/cru/ (se já existe e deu certo, não chama de novo).

Uso: python3 rc.py medir [--casos 01-paginacao,02-frete] [--paralelo 3] [--so-avaliar]
"""
import datetime, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(AQUI))
import rc            # noqa: E402
import avaliar       # noqa: E402

CASOS = AQUI / "casos"
RES = RAIZ / "resultados"
CRU = RES / "cru"
PAPEL_MODELO = {"claude1": "claude", "claude2": "claude", "codex": "codex", "gemini": "gemini", "juiz": "claude"}

FORMATO_1 = ('Responda SÓ com JSON: {"achados": [{"linha": <número>, "descricao": "<o defeito e o caso que quebra>"}]}. '
             "Um item por defeito. Sem defeito, lista vazia.")
FORMATO_2 = ('Responda SÓ com JSON: {"novos": [{"linha": <número>, "descricao": "..."}], '
             '"contestados": [{"item": <número do item da lista>, "motivo": "..."}]}. '
             '"novos" = só defeitos que a lista NÃO tem. Nada novo = lista vazia.')


def carrega(caso):
    d = CASOS / caso
    return {"caso": caso, "descricao": (d / "descricao.md").read_text(), "codigo": (d / "codigo.py").read_text(),
            "testes": (d / "test_codigo.py").read_text(), "gabarito": json.loads((d / "gabarito.json").read_text())}


def _base(c):
    return (f"O QUE A MUDANÇA DEVE FAZER:\n{c['descricao']}\n\nCÓDIGO DA MUDANÇA (codigo.py, numerado):\n"
            f"{avaliar.numerar(c['codigo'])}\n\nTESTES (test_codigo.py — todos passam):\n{c['testes']}\n\n"
            "Tudo o que você precisa está neste pedido: não abra arquivos.")


def prompt_1a(c):
    return ("Revise esta mudança de código antes de ir para produção. Procure defeitos: comportamento que não "
            f"bate com o que a mudança deve fazer. Os testes passam, mas isso não prova que está certo.\n\n{_base(c)}\n\n{FORMATO_1}")


def prompt_revisor(c, lista):
    itens = "\n".join(f"{i}. (linha {a.get('linha')}) {a.get('descricao')}" for i, a in enumerate(lista, 1)) or "(lista vazia)"
    return ("Outro revisor já olhou esta mudança e entregou a lista abaixo. Você não participou: confira o código "
            "você mesmo, do zero, e diga o que a lista DEIXOU PASSAR. Também marque item da lista que esteja errado.\n\n"
            f"{_base(c)}\n\nLISTA DO OUTRO REVISOR:\n{itens}\n\n{FORMATO_2}")


def _cache(caso, papel):
    return CRU / f"{caso}__{papel}.json"


def roda(caso, papel, prompt):
    arq = _cache(caso, papel)
    if arq.exists():
        r = json.loads(arq.read_text())
        if r.get("ok") and r.get("prompt") == prompt:
            return r
    r = rc.chamar(PAPEL_MODELO[papel], prompt, rotulo=f"{caso}:{papel}")
    r["prompt"] = prompt
    r["json"] = rc.json_da_resposta(r["texto"]) if r["ok"] else None
    if r["ok"] and r["json"] is None:
        r["ok"], r["erro"] = False, "resposta sem JSON legível"
    CRU.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps(r, ensure_ascii=False, indent=2))
    return r


def _lista(r, chave):
    if not r or not r.get("ok"):
        return []
    v = (r.get("json") or {}).get(chave) or []
    return [a for a in v if isinstance(a, dict)]


def configura(rodada=1):
    """Rodada 1 = bancada/casos -> resultados/; rodada 2 (mais difícil) = bancada/casos2 -> resultados/rodada2/."""
    global CASOS, RES, CRU
    CASOS = AQUI / ("casos" if int(rodada) == 1 else f"casos{rodada}")
    RES = RAIZ / "resultados" if int(rodada) == 1 else RAIZ / "resultados" / f"rodada{rodada}"
    CRU = RES / "cru"


def main(casos=None, paralelo=3, so_avaliar=False, rodada=1):
    configura(rodada)
    casos = casos or sorted(p.name for p in CASOS.iterdir() if p.is_dir())
    dados = {c: carrega(c) for c in casos}
    rc_log = RES / "execucoes-bancada.jsonl"
    RES.mkdir(exist_ok=True)
    import os
    os.environ["RC_LOG"] = str(rc_log)
    t0 = datetime.datetime.now()
    resp = {c: {} for c in casos}
    if not so_avaliar:
        with ThreadPoolExecutor(paralelo) as ex:
            fut = {c: ex.submit(roda, c, "claude1", prompt_1a(dados[c])) for c in casos}
            for c, f in fut.items():
                resp[c]["claude1"] = f.result()
        with ThreadPoolExecutor(paralelo + 1) as ex:
            fut = {}
            for c in casos:
                if not resp[c]["claude1"]["ok"]:
                    continue
                pr = prompt_revisor(dados[c], _lista(resp[c]["claude1"], "achados"))
                for papel in avaliar.REVISORES:
                    fut[(c, papel)] = ex.submit(roda, c, papel, pr)
            for (c, papel), f in fut.items():
                resp[c][papel] = f.result()
    for c in casos:
        for papel in ("claude1",) + avaliar.REVISORES:
            if papel not in resp[c] and _cache(c, papel).exists():
                resp[c][papel] = json.loads(_cache(c, papel).read_text())

    # juiz: uma chamada por caso, achados anônimos e embaralhados
    linhas = []
    with ThreadPoolExecutor(paralelo) as ex:
        fut = {}
        for c in casos:
            por_papel = {"claude1": _lista(resp[c].get("claude1"), "achados")}
            for p in avaliar.REVISORES:
                por_papel[p] = _lista(resp[c].get(p), "novos")
            ach = avaliar.junta_achados(por_papel, semente=sum(map(ord, c)))
            pj = avaliar.prompt_juiz(dados[c]["descricao"], dados[c]["codigo"], dados[c]["gabarito"], ach)
            fut[c] = (ach, ex.submit(roda, c, "juiz", pj) if ach else None)
        for c, (ach, f) in fut.items():
            rj = f.result() if f else {"ok": True, "json": {}}
            ver = avaliar.le_veredito(rj.get("json"), ach, dados[c]["gabarito"]) if rj.get("ok") else {}
            linhas.append({"caso": c, "erros": [e["id"] for e in dados[c]["gabarito"]["erros"]], "achados": ach,
                           "veredito": ver, "juiz_ok": bool(rj.get("ok")),
                           "ok": {p: bool(resp[c].get(p, {}).get("ok")) for p in ("claude1",) + avaliar.REVISORES},
                           "linha_sanidade": {k: sorted(v) for k, v in avaliar.por_linha(ach, dados[c]["gabarito"]).items()},
                           "testes_passam_mas_errado": dados[c]["gabarito"].get("testes_passam_mas_errado")})
    validos = [l for l in linhas if l["juiz_ok"]]
    tot, sobre = avaliar.placar(validos)
    modelos = {}
    for c in casos:
        for p, r in resp[c].items():
            if r.get("modelo_exato"):
                modelos.setdefault(PAPEL_MODELO[p] if p != "claude2" else "claude", set()).add(r["modelo_exato"])
    for c in casos:
        rj = _cache(c, "juiz")
        if rj.exists():
            m = json.loads(rj.read_text()).get("modelo_exato")
            if m:
                modelos.setdefault("juiz", set()).add(m)
    tpme = []
    for l in linhas:
        b = l["testes_passam_mas_errado"]
        if b:
            quem = sorted({papel for fid, papel, _ in l["achados"] if l["veredito"].get(fid) == b})
            tpme.append({"caso": l["caso"], "erro": b, "acharam": quem})
    falhas = [{"caso": c, "papel": p, "erro": r.get("erro")} for c in casos for p, r in resp[c].items() if not r.get("ok")]
    tempos = {}
    for c in casos:
        for p, r in resp[c].items():
            tempos.setdefault(p, []).append(r.get("segundos", 0))
    saida = {"quando": t0.strftime("%Y-%m-%d %H:%M"), "casos": casos, "placar": tot, "sobreposicao": sobre,
             "testes_passam_mas_errado": tpme, "falhas": falhas, "modelos": {k: sorted(v) for k, v in modelos.items()},
             "tempo_medio_s": {p: round(sum(v) / len(v), 1) for p, v in tempos.items() if v},
             "total_erros_plantados": sum(len(l["erros"]) for l in linhas),
             "por_caso": [{k: v for k, v in l.items() if k != "achados"} |
                          {"achados": [{"fid": f, "papel": p, **a} for f, p, a in l["achados"]]} for l in linhas]}
    (RES / "bancada.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2))
    for k, (nome, _) in avaliar.ARRANJOS.items():
        t = tot[k]
        print(f"({k}) {nome:34} {t['achados']:>3}/{t['possiveis']:<3} fora do gabarito: {t['fora']}")
    print("só ele achou (entre o que a 1ª passada perdeu):", sobre["so_ele"], "| ninguém:", sobre["ninguem"])
    if falhas:
        print("FALHAS:", falhas)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or None))

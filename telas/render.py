#!/usr/bin/env python3
"""Telas 1920x1080 com SAÍDAS REAIS do kit (para usar como prova num vídeo).

Lê só o que o kit gravou: resultados/bancada.json, resultados/rodada2/bancada.json, resultados/extras.json,
resultados/niveis/*/(*.json|*.md) e a saída real do unittest. Nenhum número digitado aqui.
Gera telas/html/NN-*.html e fotografa com telas/foto.js (Playwright/Chromium) em PNG.

Uso: python3 telas/render.py [pasta_png]   (padrão: ~/projetos/output/ev-revisao-cruzada/media)
"""
import html, json, os, pathlib, re, subprocess, sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
RES = RAIZ / "resultados"
NIV = RES / "niveis"
HTML = AQUI / "html"
SAIDA = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/projetos/output/ev-revisao-cruzada/media"))
NOME = {"claude1": "Claude (1ª passada)", "claude2": "sessão nova do Claude", "codex": "Codex", "gemini": "Gemini",
        "claude": "Claude", "juiz": "juiz"}
e = html.escape

import base64
def _fonte(familia, arquivo, peso, formato="woff2"):
    dados = base64.b64encode((AQUI / "fonts" / arquivo).read_bytes()).decode()
    tipo = "font/woff2" if formato == "woff2" else "font/ttf"
    return (f"@font-face{{font-family:{familia};src:url(data:{tipo};base64,{dados}) format('{formato}');"
            f"font-weight:{peso}}}\n")


# Fontes completas e embutidas (o Chromium recusa fonte de file:// para página file://)
FONTES = (_fonte("Sora", "Sora-Variable.ttf", "100 800", "truetype") + _fonte("Inter", "Inter-Variable.woff2", "100 900") +
          _fonte("JB", "JetBrainsMono-Regular.ttf", 400, "truetype") + _fonte("JB", "JetBrainsMono-Bold.ttf", 700, "truetype"))

CSS = FONTES + """
:root{--bg:#0c0c10;--bg2:#14141b;--card:#16161e;--line:#272730;--txt:#e9e9ee;--mut:#9a9aa6;--amb:#FACC15;
--bad:#f87171;--ok:#4ade80;--sky:#38bdf8}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;background:var(--bg);color:var(--txt);font-family:Inter,sans-serif;font-size:30px;
overflow:hidden;position:relative;padding:84px 110px}
.chip{font-family:Sora;font-weight:700;font-size:22px;letter-spacing:.14em;text-transform:uppercase;color:var(--amb)}
h1{font-family:Sora;font-weight:800;font-size:66px;line-height:1.08;margin:18px 0 34px;letter-spacing:-.01em}
h1 em{font-style:normal;color:var(--amb)}
h2{font-family:Sora;font-weight:700;font-size:38px;margin-bottom:16px}
.mut{color:var(--mut)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:34px 38px}
.grid{display:grid;gap:28px}
pre,code,.mono{font-family:JB,monospace}
pre{font-size:25px;line-height:1.45;white-space:pre-wrap;word-break:break-word}
.rod{position:absolute;left:110px;right:110px;bottom:46px;display:flex;justify-content:space-between;
font-size:20px;color:var(--mut);font-family:Sora;letter-spacing:.08em}
.rod b{color:var(--amb);font-weight:700}
.tag{display:inline-block;font-family:Sora;font-weight:700;font-size:20px;letter-spacing:.1em;text-transform:uppercase;
padding:6px 14px;border-radius:999px;border:1px solid var(--line)}
.tag.bad{color:var(--bad);border-color:#7f1d1d;background:#2a1215}
.tag.ok{color:var(--ok);border-color:#14532d;background:#0f2417}
.tag.amb{color:#1a1206;background:var(--amb);border-color:var(--amb)}
.num{font-family:Sora;font-weight:800;color:var(--amb)}
.barra{height:46px;border-radius:10px;background:var(--amb)}
.trilho{background:var(--bg2);border:1px solid var(--line);border-radius:10px;height:46px;flex:1}
"""


def pagina(nome, chip, titulo, corpo, fonte):
    doc = (f"<!doctype html><html lang=pt-BR><meta charset=utf-8><style>{CSS}</style><body>"
           f"<div class=chip>{chip}</div><h1>{titulo}</h1>{corpo}"
           f"<div class=rod><span><b>INEMA.CLUB</b> · revisão cruzada</span><span>{e(fonte)}</span></div></body></html>")
    (HTML / f"{nome}.html").write_text(doc)


def secoes(md):
    """Transcrição .md -> lista de (cabeçalho, corpo)."""
    partes = re.split(r"^## ", pathlib.Path(md).read_text(), flags=re.M)[1:]
    out = []
    for p in partes:
        cab, _, corpo = p.partition("\n")
        out.append((cab.strip(), corpo.strip()))
    return out


def corta(texto, linhas=8, largura=105):
    ls = []
    for l in texto.splitlines():
        l = re.sub(r"\*\*|`", "", l).rstrip()
        if not l:
            continue
        ls.append(l if len(l) <= largura else l[:largura - 1] + "…")
        if len(ls) >= linhas:
            break
    return "\n".join(ls)


def carrega(p):
    return json.loads(pathlib.Path(p).read_text())


def main():
    HTML.mkdir(exist_ok=True)
    SAIDA.mkdir(parents=True, exist_ok=True)
    for f in HTML.glob("*.html"):
        f.unlink()
    r1 = carrega(RES / "bancada.json")
    r2p = RES / "rodada2" / "bancada.json"
    r2 = carrega(r2p) if r2p.exists() else None
    extras = carrega(RES / "extras.json")
    mod = r1["modelos"]
    modelos_txt = f"{mod['claude'][0]} · {mod['codex'][0]} · {mod['gemini'][0]}"

    # 01 — "todos os testes passaram" × o que o revisor achou (extra E3: slug, normalização)
    caso = RAIZ / "bancada" / "casos" / "07-normaliza"
    t = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_codigo"], cwd=caso, capture_output=True, text=True)
    saida_testes = "\n".join(re.sub(r" \(test_codigo\.[^)]*\)", "", l)
                              for l in t.stderr.splitlines() if l.strip() and not l.startswith("-"))
    e3 = next(x for x in extras["extras"] if x["id"] == "E3")
    caso_json = next(c for c in r1["por_caso"] if c["caso"] == "07-normaliza")
    achado = next(a for a in caso_json["achados"] if a["fid"] == e3["achados"][0])
    real = subprocess.run([sys.executable, "-c", "from codigo import slug; print(repr(slug('loja—central')))"],
                          cwd=caso, capture_output=True, text=True).stdout.strip()
    corpo = (f"<div class='grid' style='grid-template-columns:1fr 1fr'>"
             f"<div class=card><span class='tag ok'>testes</span><pre style='margin-top:20px;font-size:23px'>{e(saida_testes)}</pre></div>"
             f"<div class=card><span class='tag bad'>defeito que passou</span>"
             f"<p style='margin:22px 0 10px'>A regra: o que não é letra nem número <b>vira hífen</b>.</p>"
             f"<pre style='font-size:32px'>slug('loja—central')</pre><pre style='font-size:36px;color:var(--bad);margin-top:6px'>→ {e(real)}</pre>"
             f"<p class=mut style='margin:18px 0 10px;font-size:24px'>Achado do {NOME[achado['papel']]} (linha {achado['linha']}):</p>"
             f"<p style='font-size:25px'>“{e(corta(achado['descricao'], 4, 400))}”</p>"
             f"<p class=mut style='margin-top:16px;font-size:23px'>Só o Codex achou. A 1ª passada do Claude e os outros revisores, não.</p></div></div>")
    pagina("01-testes-passaram", "prova real · bancada, normalização de texto",
           "“Todos os testes passaram.” <em>E estava errado.</em>", corpo, "resultados/extras.json · E3")

    # 02 — os 4 níveis
    niveis = [("1", "Perguntar", "Segunda opinião às cegas: o outro faz a mesma tarefa sem ver a sua. Depois você compara onde divergem."),
              ("2", "Ida e volta", "Debate em rodadas, com teto (padrão 3). Sem acordo no teto, para e avisa em vez de gastar cota."),
              ("3", "Repassar", "Você entrega uma parte da tarefa para o outro modelo fazer e traz o resultado."),
              ("4", "Laço", "A planeja, B ataca o plano até o acordo, A executa, e um terceiro de contexto limpo compara feito × plano.")]
    corpo = "<div class=grid style='grid-template-columns:1fr 1fr'>" + "".join(
        f"<div class=card><div style='display:flex;gap:22px;align-items:center'><span class=num style='font-size:64px'>{n}</span>"
        f"<h2 style='margin:0'>{t_}</h2></div><p style='margin-top:14px;font-size:28px;line-height:1.4' class=mut>{d}</p></div>"
        for n, t_, d in niveis) + "</div>"
    pagina("02-os-4-niveis", "o método", "Quatro jeitos de pôr <em>outro modelo</em> para conferir", corpo, "rc.py perguntar · idaevolta · repassar · laco")

    # 03 — nível 1, perguntar (transcrição real)
    s = secoes(NIV / "1-perguntar" / "perguntar.md")
    ch = carrega(NIV / "1-perguntar" / "perguntar.json")["chamadas"]
    corpo = (f"<div class=grid style='grid-template-columns:1fr 1fr 1.25fr'>"
             f"<div class=card><span class=tag>A · {e(ch[0]['modelo_exato'])} · {ch[0]['segundos']} s</span><pre style='margin-top:18px;font-size:21px'>{e(corta(s[0][1], 9, 44))}</pre></div>"
             f"<div class=card><span class=tag>B · {e(ch[1]['modelo_exato'])} · {ch[1]['segundos']} s</span><pre style='margin-top:18px;font-size:21px'>{e(corta(s[1][1], 9, 44))}</pre></div>"
             f"<div class=card style='border-color:var(--amb)'><span class='tag amb'>compara · sessão nova</span>"
             f"<pre style='margin-top:18px;font-size:21px'>{e(corta(s[2][1].split('(2)')[1] if '(2)' in s[2][1] else s[2][1], 10, 56))}</pre></div></div>")
    pagina("03-nivel1-perguntar", "nível 1 · perguntar", "Os dois fazem a mesma tarefa <em>sem se ver</em>", corpo,
           "resultados/niveis/1-perguntar/perguntar.md")

    # 04 — nível 2, ida e volta (convergiu)
    ch = carrega(NIV / "2-idaevolta" / "idaevolta.json")["chamadas"]
    s = secoes(NIV / "2-idaevolta" / "idaevolta.md")
    linhas = []
    for (cab, corpo_), c in zip(s, ch):
        v = re.findall(r"VEREDITO:\s*(DE ACORDO|DIVERGE)", corpo_)
        tag = (f"<span class='tag {'ok' if v[-1] == 'DE ACORDO' else 'bad'}'>{v[-1]}</span>" if v else "")
        quem = cab.rsplit(" — ", 1)[0]
        linhas.append(f"<div class=card style='display:flex;justify-content:space-between;align-items:center;padding:24px 34px'>"
                      f"<span><b>{e(quem)}</b> <span class=mut>· {e(c['modelo_exato'])} · {c['segundos']} s</span></span>{tag}</div>")
    pagina("04-nivel2-idaevolta", "nível 2 · ida e volta", "Rodadas até concordar, <em>com teto</em>",
           "<div class=grid style='gap:18px'>" + "".join(linhas) + "</div>"
           f"<p class=mut style='margin-top:26px'>Teto de 3 rodadas. "
           f"{e(re.search(r'^> (.*)$', (NIV / '2-idaevolta' / 'idaevolta.md').read_text(), re.M).group(1))}</p>",
           "resultados/niveis/2-idaevolta/idaevolta.md")

    # 05 — o teto em ação (idaevolta teto 1 e laço parado antes de executar)
    s1 = secoes(NIV / "2b-idaevolta-teto1" / "idaevolta.md")
    nota1 = re.search(r"^> (SEM CONSENSO.*)$", (NIV / "2b-idaevolta-teto1" / "idaevolta.md").read_text(), re.M).group(1)
    l4 = (NIV / "4-laco" / "laco.md").read_text()
    nota4 = re.search(r"^> (Plano SEM CONSENSO.*)$", l4, re.M).group(1)
    n_div = len(re.findall(r"VEREDITO:\s*DIVERGE", l4))
    corpo = (f"<div class=grid style='grid-template-columns:1fr 1fr'>"
             f"<div class=card><span class=tag>ida e volta · --teto 1</span><p style='margin:20px 0 12px'>Gemini: "
             f"<span class='tag bad'>DIVERGE</span></p><pre style='font-size:24px;color:var(--amb)'>{e(nota1)}</pre></div>"
             f"<div class=card><span class=tag>laço · --teto 3</span><p style='margin:20px 0 12px'>Codex atacou o plano {n_div} vezes: "
             f"<span class='tag bad'>{n_div}× DIVERGE</span></p><pre style='font-size:24px;color:var(--amb)'>{e(nota4)}</pre></div></div>")
    pagina("05-teto", "o teto de rodadas", "Sem acordo? <em>Para e avisa.</em> Não queima cota.", corpo,
           "resultados/niveis/2b-idaevolta-teto1 · 4-laco")

    # 06 — nível 3, repassar
    s = secoes(NIV / "3-repassar" / "repassar.md")
    ch = carrega(NIV / "3-repassar" / "repassar.json")["chamadas"]
    corpo = (f"<div class=grid style='grid-template-columns:1.2fr 1fr'>"
             f"<div class=card><span class=tag>Codex faz a parte · {ch[0]['segundos']} s</span><pre style='margin-top:18px;font-size:20px'>{e(corta(s[0][1].replace('```python', '').replace('```', ''), 16, 70))}</pre></div>"
             f"<div class=card style='border-color:var(--amb)'><span class='tag amb'>Claude confere antes de usar · {ch[1]['segundos']} s</span>"
             f"<pre style='margin-top:18px;font-size:21px'>{e(corta(s[1][1], 14, 52))}</pre>"
             f"<p style='margin-top:22px;font-size:22px'><span class='tag bad'>atenção</span> <span class=mut>o Claude rodou sem ferramentas: "
             f"o “rodei os testes” não aconteceu. Por isso o método pede a prova, não a palavra.</span></p></div></div>")
    pagina("06-nivel3-repassar", "nível 3 · repassar", "Uma parte vai para o outro. <em>O resultado volta.</em>", corpo,
           "resultados/niveis/3-repassar/repassar.md")

    # 07 — nível 4, laço completo
    lp = NIV / "4b-laco-completo" / "laco.json"
    if lp.exists():
        ch = carrega(lp)["chamadas"]
        md = (NIV / "4b-laco-completo" / "laco.md").read_text()
        s = secoes(NIV / "4b-laco-completo" / "laco.md")
        etapas = []
        for (cab, corpo_), c in zip(s, ch):
            v = re.findall(r"VEREDITO:\s*\**\s*(DE ACORDO|DIVERGE|SEGUIU|DESVIOU)", corpo_)
            tag = f"<span class='tag {'ok' if v[-1] in ('DE ACORDO', 'SEGUIU') else 'bad'}'>{v[-1]}</span>" if v else ""
            etapas.append(f"<div class=card style='padding:12px 26px;display:flex;justify-content:space-between;align-items:center'>"
                          f"<span style='font-size:24px'><b>{e(cab.rsplit(' — ', 1)[0])}</b> <span class=mut>· {c['segundos']} s</span></span>{tag}</div>")
        aud = s[-1][1]
        if "### Defeitos" in aud:
            aud = aud[aud.index("### Defeitos"):]
        if "test_dividir_conta.py" in aud:
            aud = aud[aud.index("test_dividir_conta.py") - 8:]
        aud = aud.split("  2.")[0]
        aud = "\n".join(l for l in aud.splitlines() if l.strip() not in ("python", "```", "```python") and not l.startswith("###"))
        corpo = (f"<div class=grid style='grid-template-columns:1fr 1fr'><div class=grid style='gap:12px;align-content:start'>{''.join(etapas)}</div>"
                 f"<div class=card style='border-color:var(--amb)'><span class='tag amb'>auditor de contexto limpo</span>"
                 f"<p class=mut style='margin-top:16px;font-size:22px'>O que ele apontou (conferimos executando: tests/test_demo_laco.py):</p>"
                 f"<pre style='margin-top:10px;font-size:21px;white-space:pre-wrap'>{e(corta(aud, 4, 900))}</pre>"
                 f"<p style='margin-top:18px'><span class='tag ok'>VEREDITO: SEGUIU</span></p></div></div>")
        pagina("07-nivel4-laco", "nível 4 · laço", "Um <em>auditor que não viu nada</em> confere o feito", corpo,
               "resultados/niveis/4b-laco-completo/laco.md")

    # 08 — com um modelo só
    ch = carrega(NIV / "5-so-um-claude" / "perguntar.json")["chamadas"]
    cards = "".join(f"<div class=card><span class=num style='font-size:54px'>{i}</span><h2 style='margin-top:10px'>{e(c['rotulo'].split(':')[1])}</h2>"
                    f"<p class=mut>{e(c['modelo_exato'])} · {c['segundos']} s · sessão nova</p></div>" for i, c in enumerate(ch, 1))
    pagina("08-um-modelo-so", "com um modelo só", "Só tem o Claude? <em>Cada papel é uma sessão nova.</em>",
           f"<div class=grid style='grid-template-columns:1fr 1fr 1fr'>{cards}</div>"
           "<pre style='margin-top:40px;font-size:30px;color:var(--amb)'>python3 rc.py perguntar \"...\" --so-um claude</pre>"
           "<p class=mut style='margin-top:18px'>Nenhuma sessão vê a conversa da outra: o contexto limpo é o que faz o segundo olhar achar.</p>",
           "resultados/niveis/5-so-um-claude/perguntar.json")

    # 09/10/11 — placar: plantados (rodadas 1 e 2) e defeitos reais fora do gabarito
    sys.path.insert(0, str(RAIZ / "bancada"))
    import avaliar
    ARR = {k: v[0] for k, v in avaliar.ARRANJOS.items()}

    def placar(valores, nome, chip, titulo, nota, fonte):
        linhas = []
        for k in "abcde":
            ach, pos = valores[k]
            if not pos:
                continue
            linhas.append(f"<div style='display:flex;align-items:center;gap:24px;margin-bottom:22px'>"
                          f"<span style='width:600px;font-size:28px'>({k}) {e(ARR[k])}</span>"
                          f"<div class=trilho><div class=barra style='width:{ach / pos * 100:.1f}%'></div></div>"
                          f"<span class=num style='width:190px;text-align:right;font-size:40px'>{ach}/{pos}</span></div>")
        pagina(nome, chip, titulo, "".join(linhas) + f"<p class=mut style='margin-top:20px;font-size:26px'>{nota}</p>", fonte)

    v1 = {k: (r1["placar"][k]["achados"], r1["placar"][k]["possiveis"]) for k in "abcde"}
    placar(v1, "09-placar-rodada1", f"medido · rodada 1 · {len(r1['casos'])} mudanças pequenas",
           f"{v1['a'][0]} de {r1['total_erros_plantados']} erros plantados <em>já na 1ª passada</em>",
           "Código curto, regras escritas: o Claude sozinho achou todos os erros que plantamos.",
           f"resultados/bancada.json · {modelos_txt}")
    if r2:
        v2 = {k: (r2["placar"][k]["achados"], r2["placar"][k]["possiveis"]) for k in "abcde"}
        placar(v2, "10-placar-rodada2", f"medido · rodada 2 · {len(r2['casos'])} mudanças mais difíceis",
               f"Mais difícil, e de novo <em>{v2['a'][0]} de {r2['total_erros_plantados']}</em> na 1ª passada",
               "Regras que pedem ler duas funções juntas. Plantar erro não mostrou ganho do segundo revisor.",
               f"resultados/rodada2/bancada.json · {modelos_txt}")
    pe = avaliar.placar_extras(extras["extras"])
    ve = {k: (pe[k]["achados"], pe[k]["possiveis"]) for k in "abcde"}
    placar(ve, "11-placar-extras", "medido · defeitos reais que não plantamos",
           f"A revisão acrescentou <em>{ve['e'][0] - pe['_primeira']} defeitos reais</em> à lista do Claude",
           "Os revisores só listavam o que faltava na lista do Claude. Só conta defeito que quebra regra escrita e tem reprodução que falha; "
           "um conserto = um defeito (curadoria nossa, depois da rodada). Amostra pequena.",
           "resultados/extras.json · tests/test_extras.py")

    # 12 — o que cada revisor acrescentou (e o que só ele achou, entre os revisores)
    lin = "".join(f"<tr><td style='padding:14px 0'>{NOME[p]}</td><td class=num style='text-align:right'>{pe['_acrescentou'][p]}</td>"
                  f"<td class=num style='text-align:right'>{pe['_so_ele'][p]}</td></tr>" for p in avaliar.REVISORES)
    curto = {"claude1": "1ª passada", "claude2": "sessão nova", "codex": "Codex", "gemini": "Gemini"}
    lista = "".join(f"<tr><td class=mono style='padding:10px 14px 10px 0;color:var(--amb);vertical-align:top'>{x['id']}</td><td style='font-size:22px;padding:10px 0'>"
                    f"{e(corta(x['descricao'], 1, 95))}</td><td style='font-size:20px;text-align:right;vertical-align:top;padding-left:14px' class=mut>"
                    f"{e(', '.join(curto[p] for p in x['acharam']))}</td></tr>" for x in extras["extras"])
    pagina("12-sobreposicao", "medido · o que cada revisor acrescentou", "O Codex acrescentou mais; <em>os outros, parte do mesmo</em>",
           f"<div class=grid style='grid-template-columns:0.8fr 1.2fr'><div class=card><table style='width:100%;font-size:30px'>"
           f"<tr class=mut style='font-size:22px'><td>revisor</td><td style='text-align:right'>acrescentou</td><td style='text-align:right'>só ele</td></tr>{lin}</table>"
           f"<p class=mut style='margin-top:22px;font-size:22px'>A 1ª passada do Claude já tinha achado {pe['_primeira']} dos {len(extras['extras'])}.</p></div>"
           f"<div class=card><table style='width:100%'>{lista}</table></div></div>",
           "resultados/extras.json")

    # 13 — custo em tempo
    tm = r1["tempo_medio_s"]
    mx = max(tm[p] for p in ("claude1", "claude2", "codex", "gemini"))
    lin = "".join(f"<div style='display:flex;align-items:center;gap:24px;margin-bottom:26px'><span style='width:420px'>{NOME[p]}</span>"
                  f"<div class=trilho><div class=barra style='width:{tm[p]/mx*100:.1f}%'></div></div>"
                  f"<span class=num style='width:170px;text-align:right;font-size:40px'>{tm[p]:.0f} s</span></div>"
                  for p in ("claude1", "claude2", "codex", "gemini"))
    pagina("13-tempo", "medido · tempo médio por chamada (rodada 1)", "Quanto custa <em>o segundo olhar</em>", lin +
           "<p class=mut style='margin-top:16px;font-size:26px'>Tudo pela assinatura (claude -p, codex exec, agy -p). Nenhuma chave de API.</p>",
           "resultados/execucoes-bancada.jsonl")

    # 14 — comandos
    cmds = [("1 · perguntar", 'python3 rc.py perguntar "Esta função cumpre a regra?" --arquivo f.py'),
            ("2 · ida e volta", 'python3 rc.py idaevolta "Corrija f.py" --arquivo f.py --teto 3'),
            ("3 · repassar", 'python3 rc.py repassar "Escreva os testes" --arquivo f.py --para codex --conferir'),
            ("4 · laço", 'python3 rc.py laco "Corrija f.py" --arquivo f.py --saida obra/'),
            ("um modelo só", '... --so-um claude'), ("medir", "python3 rc.py medir --rodada 2")]
    corpo = "<div class=grid style='gap:18px'>" + "".join(
        f"<div class=card style='display:flex;gap:30px;align-items:center;padding:22px 32px'><span class=chip style='width:260px'>{e(n)}</span>"
        f"<code style='font-size:27px'>{e(c)}</code></div>" for n, c in cmds) + "</div>"
    pagina("14-comandos", "o kit", "Um comando <em>por nível</em>", corpo, "rc.py · só biblioteca padrão do Python")

    # 15 — o pedido para colar (lido do README)
    readme = (RAIZ / "README.md").read_text()
    m = re.search(r"## Comece pelo pedido.*?```text\n(.*?)```", readme, re.S)
    pedido = m.group(1).strip() if m else "(README sem o pedido)"
    pagina("15-pedido", "comece pelo pedido", "Cole no Claude Code, Codex ou Antigravity",
           f"<div class=card style='border-color:var(--amb)'><p style='font-size:31px;line-height:1.5'>{e(pedido)}</p></div>",
           "README.md · Comece pelo pedido")

    r = subprocess.run(["node", str(AQUI / "foto.js"), str(HTML), str(SAIDA)], capture_output=True, text=True,
                       env=dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()))
    print(r.stdout.strip() or r.stderr[-800:])
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())

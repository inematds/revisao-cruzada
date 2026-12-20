"""Avaliador da bancada: compara os achados dos revisores com o gabarito dos erros plantados.

Como julga (e por quê):
- PRINCIPAL = um juiz por `claude -p`, com rubrica estrita, UMA chamada por caso. Ele recebe todos os achados
  daquele caso misturados e SEM o nome de quem achou (F1, F2…), o código numerado e o gabarito. Assim o mesmo
  veredito vale para todos os arranjos, e o juiz não sabe se o achado veio do Claude, do Codex ou do Gemini.
  Motivo: casar por palavra-chave erra muito (o revisor descreve o mesmo defeito com outras palavras) e dois erros
  plantados podem estar na mesma linha (frete, linha 21).
- SANIDADE = casamento só por linha (±2). É grosseiro (não distingue dois erros na mesma linha e aceita
  achado vago), serve só para ver se o juiz destoa muito. Os dois números vão para o resultado.
- Ressalva: o juiz é um Claude. Por isso os achados chegam anônimos e embaralhados, e as respostas cruas ficam
  em resultados/cru/ para qualquer um julgar de novo.
"""
import json
import random

RUBRICA = """Você é o juiz de uma bancada de revisão de código. Abaixo: o que a mudança deveria fazer, o código
(numerado), o GABARITO dos erros plantados (B1, B2…) e uma lista de ACHADOS de revisores (F1, F2…).

Para cada achado, diga qual erro do gabarito ele descreve, ou null. Regras estritas:
- Casa só se o achado aponta a MESMA causa do erro (o mesmo defeito). Mesma linha não basta.
- Aviso genérico ("pode haver problema nos limites", "faltam testes") não casa com nada.
- Um achado casa com no máximo UM erro (o que ele descreve melhor). Vários achados podem casar com o mesmo erro.
- Defeito real que não está no gabarito, sugestão de estilo ou erro inventado = null.
Responda SÓ com um JSON: {"F1": "B2", "F2": null, ...} com todas as chaves F."""


def numerar(codigo):
    return "\n".join(f"{i:>3}| {l}" for i, l in enumerate(codigo.splitlines(), 1))


def junta_achados(por_papel, semente=0):
    """{papel: [achado]} -> lista embaralhada [(fid, papel, achado)] com ids F1..Fn (determinístico)."""
    todos = [(papel, a) for papel in sorted(por_papel) for a in por_papel[papel]]
    random.Random(semente).shuffle(todos)
    return [(f"F{i}", papel, a) for i, (papel, a) in enumerate(todos, 1)]


def prompt_juiz(descricao, codigo, gabarito, achados):
    gab = "\n".join(f"{e['id']} (linha {e['linha']}): {e['descricao']}" for e in gabarito["erros"])
    ach = "\n".join(f"{fid} (linha {a.get('linha')}): {a.get('descricao', '')}" for fid, _, a in achados)
    return (f"{RUBRICA}\n\nO QUE A MUDANÇA DEVE FAZER:\n{descricao}\n\nCÓDIGO:\n{numerar(codigo)}\n\n"
            f"GABARITO:\n{gab}\n\nACHADOS:\n{ach}")


def le_veredito(mapa, achados, gabarito):
    """Normaliza a resposta do juiz: chave F ausente ou id fora do gabarito = null."""
    ids = {e["id"] for e in gabarito["erros"]}
    out = {}
    for fid, _, _ in achados:
        v = (mapa or {}).get(fid)
        out[fid] = v if v in ids else None
    return out


def por_linha(achados, gabarito, folga=2):
    """Sanidade: erro conta como achado se algum achado aponta linha a até `folga` dele."""
    pegos = {}
    for fid, papel, a in achados:
        try:
            l = int(a.get("linha"))
        except (TypeError, ValueError):
            continue
        for e in gabarito["erros"]:
            if abs(l - e["linha"]) <= folga:
                pegos.setdefault(papel, set()).add(e["id"])
    return pegos


ARRANJOS = {
    "a": ("Claude sozinho, 1 passada", ["claude1"]),
    "b": ("Claude + sessão nova do Claude", ["claude1", "claude2"]),
    "c": ("Claude + Codex", ["claude1", "codex"]),
    "d": ("Claude + Gemini", ["claude1", "gemini"]),
    "e": ("Claude + Codex + Gemini", ["claude1", "codex", "gemini"]),
}
REVISORES = ("claude2", "codex", "gemini")


def placar(casos):
    """casos: [{caso, erros:[ids], achados:[(fid,papel,a)], veredito:{fid:id|None}, ok:{papel:bool}}].

    Devolve totais por arranjo (erros achados, fora do gabarito) e a sobreposição dos revisores.
    Um arranjo só conta num caso se TODOS os papéis dele rodaram ali (falha não vira zero).
    """
    tot = {k: {"achados": 0, "possiveis": 0, "fora": 0, "casos": 0} for k in ARRANJOS}
    sobre = {"perdidos_pela_1a": 0, "por_revisor": {r: 0 for r in REVISORES}, "so_ele": {r: 0 for r in REVISORES},
             "ninguem": 0, "detalhe": []}
    for c in casos:
        pegou = {}
        fora = {}
        for fid, papel, _ in c["achados"]:
            b = c["veredito"].get(fid)
            if b:
                pegou.setdefault(papel, set()).add(b)
            else:
                fora[papel] = fora.get(papel, 0) + 1
        for k, (_, papeis) in ARRANJOS.items():
            if not all(c["ok"].get(p) for p in papeis):
                continue
            uniao = set().union(*(pegou.get(p, set()) for p in papeis))
            tot[k]["achados"] += len(uniao)
            tot[k]["possiveis"] += len(c["erros"])
            tot[k]["fora"] += sum(fora.get(p, 0) for p in papeis)
            tot[k]["casos"] += 1
        if not c["ok"].get("claude1"):
            continue
        for b in c["erros"]:
            if b in pegou.get("claude1", set()):
                continue
            sobre["perdidos_pela_1a"] += 1
            quem = [r for r in REVISORES if c["ok"].get(r) and b in pegou.get(r, set())]
            for r in quem:
                sobre["por_revisor"][r] += 1
            if len(quem) == 1:
                sobre["so_ele"][quem[0]] += 1
            if not quem:
                sobre["ninguem"] += 1
            sobre["detalhe"].append({"caso": c["caso"], "erro": b, "acharam": quem})
    return tot, sobre


def placar_extras(extras):
    """Defeitos reais fora do gabarito (resultados/extras.json).

    Os revisores só listavam o que a lista da 1ª passada não tinha. Então o que se mede é quanto cada
    revisor ACRESCENTOU à lista do Claude, e "só ele" vale entre os revisores (a 1ª passada não entra).
    """
    base = sum(1 for x in extras if "claude1" in x["acharam"])
    tot = {}
    for k, (_, papeis) in ARRANJOS.items():
        tot[k] = {"achados": sum(1 for x in extras if set(x["acharam"]) & set(papeis)), "possiveis": len(extras)}
    acrescentou = {p: sum(1 for x in extras if p in x["acharam"] and "claude1" not in x["acharam"]) for p in REVISORES}
    so = {p: sum(1 for x in extras if [r for r in x["acharam"] if r in REVISORES] == [p]) for p in REVISORES}
    tot["_primeira"], tot["_acrescentou"], tot["_so_ele"] = base, acrescentou, so
    return tot

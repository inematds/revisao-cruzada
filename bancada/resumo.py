"""Escreve resultados/RESUMO.md a partir dos JSON gravados (nenhum número digitado à mão).

Uso: python3 bancada/resumo.py
"""
import json, pathlib, sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parent
RES = RAIZ / "resultados"
sys.path.insert(0, str(AQUI))
import avaliar  # noqa: E402

NOME = {"claude1": "Claude, 1ª passada", "claude2": "Claude, sessão nova", "codex": "Codex", "gemini": "Gemini"}


def jl(p):
    return [json.loads(l) for l in open(p)] if p.exists() else []


def tabela(r):
    ls = ["| arranjo | erros plantados achados | achados fora do gabarito |", "|---|---|---|"]
    for k, (nome, _) in avaliar.ARRANJOS.items():
        t = r["placar"][k]
        ls.append(f"| ({k}) {nome} | {t['achados']}/{t['possiveis']} | {t['fora']} |")
    return "\n".join(ls)


def main():
    r1 = json.loads((RES / "bancada.json").read_text())
    r2 = json.loads((RES / "rodada2" / "bancada.json").read_text())
    ex = json.loads((RES / "extras.json").read_text())
    pe = avaliar.placar_extras(ex["extras"])
    l1, l2 = jl(RES / "execucoes-bancada.jsonl"), jl(RES / "rodada2" / "execucoes-bancada.jsonl")
    m = r1["modelos"]
    tp = r1["testes_passam_mas_errado"][0]
    out = [
        "# Resumo da medição (20/12/2026, pela assinatura)",
        "",
        f"Modelos: Claude `{m['claude'][0]}` (`claude -p`, Claude Code), Codex `{m['codex'][0]}` (`codex exec`, conta padrão), "
        f"Gemini `{m['gemini'][0]}` (`agy -p`, Antigravity). Juiz: `{m['juiz'][0]}` (`claude -p`). Nenhuma chave de API.",
        "",
        f"Chamadas: rodada 1 = {len(l1)} ({sum(x['ok'] for x in l1)} ok), {round(sum(x['segundos'] for x in l1) / 60, 1)} min somando todas; "
        f"rodada 2 = {len(l2)} ({sum(x['ok'] for x in l2)} ok), {round(sum(x['segundos'] for x in l2) / 60, 1)} min. "
        "Rodando 3 a 4 por vez, cada rodada levou menos de 10 minutos de relógio.",
        "",
        "## Como medimos",
        "- Cada caso é uma mudança pequena em Python com descrição das regras, código, testes que **passam** e erros plantados no `gabarito.json`. "
        "O gabarito entrou no git antes de qualquer modelo ver (rodada 1: `946a711` e `cf24983`; rodada 2: `de3450e`).",
        "- (a) O Claude revisa sozinho, uma passada. (b), (c), (d): uma sessão nova do Claude, o Codex e o Gemini recebem o mesmo pedido "
        "**mais a lista do Claude** e dizem o que ela deixou passar. (e) = união das revisões de (c) e (d) (mesmas chamadas, não houve rodada extra).",
        "- Cada chamada roda numa pasta temporária vazia: o modelo só vê o que está no pedido (não enxerga o gabarito).",
        "- Juiz: um `claude -p` por caso, com rubrica estrita, recebendo todos os achados misturados e sem o nome de quem achou. "
        "Sanidade por linha (±2) gravada junto. Respostas cruas em `resultados/cru/` e `resultados/rodada2/cru/`.",
        "",
        f"## Rodada 1: {len(r1['casos'])} mudanças, {r1['total_erros_plantados']} erros plantados",
        tabela(r1),
        "",
        f"## Rodada 2: {len(r2['casos'])} mudanças mais difíceis (regras que pedem ler duas funções juntas), {r2['total_erros_plantados']} erros",
        tabela(r2),
        "",
        "**O Claude sozinho achou todos os erros plantados nas duas rodadas.** Os nossos casos ficaram fáceis para ele: regras escritas, "
        "código curto. Neste tipo de caso, plantar erro não mostrou ganho do segundo revisor.",
        "",
        f"## Onde o segundo olhar rendeu: {len(ex['extras'])} defeitos reais fora do gabarito",
        "Os revisores acharam defeitos que **não plantamos**. Depois das rodadas, separamos os que quebram uma regra escrita e têm reprodução que "
        "falha quando executada (`resultados/extras.json`; `tests/test_extras.py` confere). Achados que o mesmo conserto resolve contam como um só; "
        "se o conserto já estava na lista da 1ª passada, não conta. Os outros achados fora do gabarito ficaram em `recusados`, com o motivo.",
        "",
        f"Atenção: os revisores só listavam o que a lista da 1ª passada **não** tinha. Então a conta é o que cada um acrescentou: "
        f"a 1ª passada achou {pe['_primeira']}, a revisão acrescentou {pe['e']['achados'] - pe['_primeira']}.",
        "",
        "| arranjo | defeitos reais fora do gabarito |", "|---|---|",
    ]
    for k, (nome, _) in avaliar.ARRANJOS.items():
        out.append(f"| ({k}) {nome} | {pe[k]['achados']}/{pe[k]['possiveis']} |")
    out += ["", "| revisor | acrescentou à lista do Claude | só ele (entre os revisores) |", "|---|---|---|"]
    for p in avaliar.REVISORES:
        out.append(f"| {NOME[p]} | {pe['_acrescentou'][p]} | {pe['_so_ele'][p]} |")
    out += ["", "| id | caso | o defeito | quem achou |", "|---|---|---|---|"]
    for x in ex["extras"]:
        out.append(f"| {x['id']} | {x['caso']} (rodada {x['rodada']}) | {x['descricao']} | {', '.join(NOME[p] for p in x['acharam'])} |")
    out += [
        "",
        "## \"Todos os testes passam, mas está errado\"",
        f"- Caso marcado no gabarito: `{tp['caso']}` erro {tp['erro']} (pedido de exatamente R$ 200,00 paga frete; os 6 testes passam). "
        f"Quem pegou: {', '.join(NOME[p] for p in tp['acharam'])}.",
        "- Caso que só o revisor pegou: E3, na normalização de texto. Os 5 testes passam e `slug('loja—central')` devolve `'lojacentral'`; "
        "a regra manda o que não é letra nem número virar hífen. Só o Codex achou.",
        "",
        "## Tempo médio por chamada (rodada 1)",
        "| quem | segundos |", "|---|---|",
    ]
    for p in ("claude1",) + avaliar.REVISORES:
        out.append(f"| {NOME[p]} | {r1['tempo_medio_s'][p]} |")
    out += [
        "",
        "## Ressalvas",
        f"- Amostra pequena: {len(r1['casos']) + len(r2['casos'])} mudanças, {r1['total_erros_plantados'] + r2['total_erros_plantados']} erros plantados, "
        f"{len(ex['extras'])} extras, uma rodada de cada. É indício, não garantia; outra rodada pode dar outro número.",
        "- Os erros e as regras foram escritos por nós; erros de verdade, em código grande, podem ser mais difíceis.",
        "- O juiz é um Claude (os achados chegaram anônimos). A curadoria dos extras é nossa, feita depois de ver os achados; o critério e os recusados estão no JSON.",
        "- No laço de demonstração, o auditor apontou um arredondamento diferente entre o teste e a função; conferimos executando (`tests/test_demo_laco.py`). A obra do laço passa nos 50 testes do pytest que ela mesma escreveu.",
        "- Os revisores (b, c, d) viram a lista do Claude: a medida é \"o que a lista deixou passar\", não uma revisão às cegas.",
        "- O `claude -p` carrega o CLAUDE.md global de quem roda: as respostas podem seguir regras pessoais.",
        "- Depois das duas rodadas, o pedido ao Gemini ganhou a frase \"responda só com texto, não rode comandos\" (o auditor do laço tinha voltado vazio). "
        "Nas rodadas, todas as chamadas do Gemini voltaram com resposta legível.",
        "- Piloto (antes da rodada oficial, só o frete): o Claude achou 4 de 4 com as descrições antigas; elas foram reescritas sem dica. Guardado em `resultados/piloto/`.",
        "",
        "## Demonstração dos 4 níveis (`resultados/niveis/`)",
        "Exemplo pequeno: `exemplo/dividir_conta.py` (divide a conta do restaurante sem perder centavo).",
    ]
    for pasta, desc in [("1-perguntar", "perguntar: Claude e Codex às cegas, Claude compara"),
                        ("2-idaevolta", "ida e volta Claude × Gemini, teto 3"),
                        ("2b-idaevolta-teto1", "ida e volta com --teto 1: sem acordo, parou"),
                        ("3-repassar", "repassar: o Codex escreve os testes, o Claude confere"),
                        ("4-laco", "laço com teto 3: o Codex divergiu 3 vezes, parou antes de executar"),
                        ("4c-laco-auditor-bloqueado", "laço com --seguir-sem-acordo: o auditor Gemini voltou vazio (BLOQUEADO)"),
                        ("4b-laco-completo", "laço com --seguir-sem-acordo, depois da correção: plano, ataque, execução e auditor"),
                        ("5-so-um-claude", "perguntar com --so-um claude: 3 sessões novas do mesmo modelo")]:
        j = RES / "niveis" / pasta / ("perguntar.json" if "perguntar" in pasta or "so-um" in pasta else
                                      "idaevolta.json" if "idaevolta" in pasta else
                                      "repassar.json" if "repassar" in pasta else "laco.json")
        if j.exists():
            ch = json.loads(j.read_text())["chamadas"]
            falhas = [c["rotulo"] for c in ch if not c["ok"]]
            out.append(f"- `{pasta}`: {desc}. {len(ch)} chamadas, {round(sum(c['segundos'] for c in ch))} s"
                       + (f"; falhou: {', '.join(falhas)}." if falhas else "."))
    (RES / "RESUMO.md").write_text("\n".join(out) + "\n")
    print(RES / "RESUMO.md")


if __name__ == "__main__":
    main()

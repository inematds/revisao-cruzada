# Goal — kit-e-lote (revisao-cruzada)

- **Início:** 2026-12-20 15:59 · **Agente:** Claude (sessão terminal) + subagentes
- **Tetos:** medição ≤ 90 min de chamadas · memória 8–16 G por scope · sem API, sem modelo local

## Ordem do Nei (terminal, 20/12/2026)
> "https://www.youtube.com/watch?v=40fRFV6Yu4A [transcrição] quero um projeto novo sobre o assunto refazvideo e tambem publica no portal inema.agentes lvies1 lives4 lives7 lives8 e depois faremos outros projeto sobr como aplciar em nossos proejtos ok"

## Resultado
Kit `inematds/revisao-cruzada` público com medição real, guia PT/EN/ES, card no portal, tópico no INEMA.AGENTES, e lote `ev-revisao-cruzada` (4 × 16:9 + 4 Shorts, lives1/4/7/8) rodando com vigias embed.

## Critérios de pronto
**Função**
- [ ] `cd ~/projetos/revisao-cruzada && python3 -m unittest -q` → OK, inclusive o teste SemFonte
- [ ] `ls resultados/RESUMO.md resultados/niveis/` → existem, números vindos de `resultados/*.json`
- [ ] `curl -s -o /dev/null -w '%{http_code}' https://inematds.github.io/revisao-cruzada/guia/` (e /en/, /es/) → 200
- [ ] revisor independente (Agent general-purpose novo) → nota ≥ 8 no PT
- [ ] portal: grep `revisao-cruzada` em `~/projetos/portal/src/data/*.ts` no `origin/main`
- [ ] Telegram: id do tópico INEMA.AGENTES em `~/projetos/output/ev-revisao-cruzada/LINKS.md`
- [ ] `systemctl --user is-active ev-revisao-cruzada` → active (ou ESTADO = FEITO)
- [ ] `continua.py --status` lista os 8 vigias embed revcruz-*

**Limite**
- [ ] `git -C ~/projetos/roadmap2027 status --short` → só `capa/` e `guia/` (não mexido)
- [ ] nenhum `ollama`/API nos logs; nenhum push no Vercel à mão

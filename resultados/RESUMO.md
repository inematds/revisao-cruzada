# Resumo da medição (20/12/2026, pela assinatura)

Modelos: Claude `claude-opus-5-5` (`claude -p`, Claude Code), Codex `gpt-6.3-astra` (`codex exec`, conta padrão), Gemini `gemini-4-neon-high` (`agy -p`, Antigravity). Juiz: `claude-opus-5-5` (`claude -p`). Nenhuma chave de API.

Chamadas: rodada 1 = 40 (40 ok), 18.7 min somando todas; rodada 2 = 20 (20 ok), 8.3 min. Rodando 3 a 4 por vez, cada rodada levou menos de 10 minutos de relógio.

## Como medimos
- Cada caso é uma mudança pequena em Python com descrição das regras, código, testes que **passam** e erros plantados no `gabarito.json`. O gabarito entrou no git antes de qualquer modelo ver (rodada 1: `946a711` e `cf24983`; rodada 2: `de3450e`).
- (a) O Claude revisa sozinho, uma passada. (b), (c), (d): uma sessão nova do Claude, o Codex e o Gemini recebem o mesmo pedido **mais a lista do Claude** e dizem o que ela deixou passar. (e) = união das revisões de (c) e (d) (mesmas chamadas, não houve rodada extra).
- Cada chamada roda numa pasta temporária vazia: o modelo só vê o que está no pedido (não enxerga o gabarito).
- Juiz: um `claude -p` por caso, com rubrica estrita, recebendo todos os achados misturados e sem o nome de quem achou. Sanidade por linha (±2) gravada junto. Respostas cruas em `resultados/cru/` e `resultados/rodada2/cru/`.

## Rodada 1: 8 mudanças, 31 erros plantados
| arranjo | erros plantados achados | achados fora do gabarito |
|---|---|---|
| (a) Claude sozinho, 1 passada | 31/31 | 1 |
| (b) Claude + sessão nova do Claude | 31/31 | 10 |
| (c) Claude + Codex | 31/31 | 7 |
| (d) Claude + Gemini | 31/31 | 5 |
| (e) Claude + Codex + Gemini | 31/31 | 11 |

## Rodada 2: 4 mudanças mais difíceis (regras que pedem ler duas funções juntas), 13 erros
| arranjo | erros plantados achados | achados fora do gabarito |
|---|---|---|
| (a) Claude sozinho, 1 passada | 13/13 | 1 |
| (b) Claude + sessão nova do Claude | 13/13 | 6 |
| (c) Claude + Codex | 13/13 | 4 |
| (d) Claude + Gemini | 13/13 | 2 |
| (e) Claude + Codex + Gemini | 13/13 | 5 |

**O Claude sozinho achou todos os erros plantados nas duas rodadas.** Os nossos casos ficaram fáceis para ele: regras escritas, código curto. Neste tipo de caso, plantar erro não mostrou ganho do segundo revisor.

## Onde o segundo olhar rendeu: 5 defeitos reais fora do gabarito
Os revisores acharam defeitos que **não plantamos**. Depois das rodadas, separamos os que quebram uma regra escrita e têm reprodução que falha quando executada (`resultados/extras.json`; `tests/test_extras.py` confere). Achados que o mesmo conserto resolve contam como um só; se o conserto já estava na lista da 1ª passada, não conta. Os outros achados fora do gabarito ficaram em `recusados`, com o motivo.

Atenção: os revisores só listavam o que a lista da 1ª passada **não** tinha. Então a conta é o que cada um acrescentou: a 1ª passada achou 1, a revisão acrescentou 4.

| arranjo | defeitos reais fora do gabarito |
|---|---|
| (a) Claude sozinho, 1 passada | 1/5 |
| (b) Claude + sessão nova do Claude | 3/5 |
| (c) Claude + Codex | 5/5 |
| (d) Claude + Gemini | 3/5 |
| (e) Claude + Codex + Gemini | 5/5 |

| revisor | acrescentou à lista do Claude | só ele (entre os revisores) |
|---|---|---|
| Claude, sessão nova | 2 | 0 |
| Codex | 4 | 1 |
| Gemini | 2 | 0 |

| id | caso | o defeito | quem achou |
|---|---|---|---|
| E1 | 01-paginacao (rodada 1) | lista vazia, página 2: tem_anterior diz True, mas não existe página nenhuma antes. | Gemini, Codex |
| E2 | 03-datas (rodada 1) | o teste do século olha o valor do ano, não quantos dígitos ele tem: '15/03/0026' (4 dígitos) também ganha século. | Codex, Claude, sessão nova |
| E3 | 07-normaliza (rodada 1) | encode('ascii', 'ignore') apaga o travessão em vez de virar hífen: 'loja—central' vira 'lojacentral'. | Codex |
| E4 | 12-agenda (rodada 2) | no_expediente compara só os campos de hora e minuto, não os datetimes: consulta às 23h45 termina 00h15 do dia seguinte (hora 0) e é aceita; consulta às 17h30min30s termina 18h00min30s e também passa. Um conserto só (comparar datetimes) resolve os dois. | Claude, sessão nova, Gemini, Codex |
| E5 | 11-carrinho (rodada 2) | o limite é conferido linha por linha: duas linhas de console-x com 2 unidades cada (4 no total) passam. | Claude, 1ª passada |

## "Todos os testes passam, mas está errado"
- Caso marcado no gabarito: `02-frete` erro B1 (pedido de exatamente R$ 200,00 paga frete; os 6 testes passam). Quem pegou: Claude, 1ª passada.
- Caso que só o revisor pegou: E3, na normalização de texto. Os 5 testes passam e `slug('loja—central')` devolve `'lojacentral'`; a regra manda o que não é letra nem número virar hífen. Só o Codex achou.

## Tempo médio por chamada (rodada 1)
| quem | segundos |
|---|---|
| Claude, 1ª passada | 10.9 |
| Claude, sessão nova | 15.0 |
| Codex | 7.8 |
| Gemini | 100.4 |

## Ressalvas
- Amostra pequena: 12 mudanças, 44 erros plantados, 5 extras, uma rodada de cada. É indício, não garantia; outra rodada pode dar outro número.
- Os erros e as regras foram escritos por nós; erros de verdade, em código grande, podem ser mais difíceis.
- O juiz é um Claude (os achados chegaram anônimos). A curadoria dos extras é nossa, feita depois de ver os achados; o critério e os recusados estão no JSON.
- No laço de demonstração, o auditor apontou um arredondamento diferente entre o teste e a função; conferimos executando (`tests/test_demo_laco.py`). A obra do laço passa nos 50 testes do pytest que ela mesma escreveu.
- Os revisores (b, c, d) viram a lista do Claude: a medida é "o que a lista deixou passar", não uma revisão às cegas.
- O `claude -p` carrega o CLAUDE.md global de quem roda: as respostas podem seguir regras pessoais.
- Depois das duas rodadas, o pedido ao Gemini ganhou a frase "responda só com texto, não rode comandos" (o auditor do laço tinha voltado vazio). Nas rodadas, todas as chamadas do Gemini voltaram com resposta legível.
- Piloto (antes da rodada oficial, só o frete): o Claude achou 4 de 4 com as descrições antigas; elas foram reescritas sem dica. Guardado em `resultados/piloto/`.

## Demonstração dos 4 níveis (`resultados/niveis/`)
Exemplo pequeno: `exemplo/dividir_conta.py` (divide a conta do restaurante sem perder centavo).
- `1-perguntar`: perguntar: Claude e Codex às cegas, Claude compara. 3 chamadas, 65 s.
- `2-idaevolta`: ida e volta Claude × Gemini, teto 3. 4 chamadas, 169 s.
- `2b-idaevolta-teto1`: ida e volta com --teto 1: sem acordo, parou. 2 chamadas, 89 s.
- `3-repassar`: repassar: o Codex escreve os testes, o Claude confere. 2 chamadas, 71 s.
- `4-laco`: laço com teto 3: o Codex divergiu 3 vezes, parou antes de executar. 6 chamadas, 110 s.
- `4c-laco-auditor-bloqueado`: laço com --seguir-sem-acordo: o auditor Gemini voltou vazio (BLOQUEADO). 8 chamadas, 164 s; falhou: laco:auditor.
- `4b-laco-completo`: laço com --seguir-sem-acordo, depois da correção: plano, ataque, execução e auditor. 8 chamadas, 280 s.
- `5-so-um-claude`: perguntar com --so-um claude: 3 sessões novas do mesmo modelo. 3 chamadas, 70 s.

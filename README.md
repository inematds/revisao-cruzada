# Revisão cruzada

[![Revisão cruzada](guia/assets/banner.jpg)](https://inematds.github.io/revisao-cruzada/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## 📖 Guia de uso

Guia completo (landing + passo a passo): **https://inematds.github.io/revisao-cruzada/guia/** · Construir do zero: [`PLAYBOOK.md`](PLAYBOOK.md)

🎬 Vídeo (3 min 41 s): [Seu agente se autoaprova: o laço da revisão cruzada, passo a passo](https://www.youtube.com/watch?v=E8xRNmr336g)

🎬 Vídeo (56 s): [Seu agente se autoaprova: o laço da revisão cruzada](https://www.youtube.com/watch?v=Ff5XAlZfGxA)

## O que é

Você passa horas com a IA num projeto, ela diz "pronto, todos os testes passaram", e o erro aparece depois, com o cliente. A IA confere mal o próprio trabalho: ela testa o que pensou em testar e não vê o que deixou passar. Este kit gratuito põe **outro modelo**, ou uma **sessão nova** do mesmo modelo, de contexto limpo, para conferir o trabalho pronto. São 4 níveis de envolvimento, do mais leve ao mais completo, e funciona com 3 modelos (Claude, Codex e Gemini) ou com um só. Tudo pela assinatura que você já tem, sem chave de API. E nós medimos o ganho, com números nossos.

## Comece pelo pedido

Abra o Claude Code, o Codex ou o Antigravity no seu projeto e cole:

```text
Leia o repositório https://github.com/inematds/revisao-cruzada (o README, o resultados/RESUMO.md e a skill em .claude/skills/revisao-cruzada). Veja quais destas ferramentas eu tenho logadas pela assinatura: Claude Code (claude), Codex (codex) e Antigravity (agy). Não instale nada e não use chave de API. Olhe o meu projeto e me diga, em linguagem simples, qual dos 4 níveis de revisão cruzada (perguntar, ida e volta, repassar, laço) serve para o trabalho que acabei de fazer, quem faria cada papel e quanto tempo deve levar. Se eu só tiver um modelo, mostre como fazer com sessões novas dele. Não mude, instale nem rode nada antes do meu sim. Com o meu sim, rode um nível só e me mostre a prova (o trecho, a linha, a entrada que quebra).
```

## Os 4 níveis

| nível | o que acontece | comando |
|---|---|---|
| 1. **Perguntar** (segunda opinião às cegas) | o outro faz a mesma tarefa sem ver o seu trabalho; uma sessão nova compara onde divergem | `python3 rc.py perguntar "Esta função cumpre a regra?" --arquivo f.py` |
| 2. **Ida e volta** (debate) | A responde, B critica e dá `VEREDITO: DE ACORDO` ou `DIVERGE`, A revisa. Teto de rodadas (padrão 3): sem acordo, para e avisa | `python3 rc.py idaevolta "Corrija f.py" --arquivo f.py --teto 3` |
| 3. **Repassar** | você entrega uma parte da tarefa para o outro e traz o resultado (com `--conferir`, A confere antes de usar) | `python3 rc.py repassar "Escreva os testes" --arquivo f.py --para codex --conferir` |
| 4. **Laço** | A planeja → B ataca o plano até o acordo (com teto) → A executa → C, de contexto limpo, compara o feito com o plano | `python3 rc.py laco "Corrija f.py" --arquivo f.py --saida obra/` |

Papéis: `--a` faz (padrão Claude), `--b` critica ou recebe a parte (Codex), `--c` audita (Gemini).
**Com um modelo só:** `--so-um claude` (ou `codex`, `gemini`). Cada papel vira uma sessão nova (`claude -p` novo), que não vê a conversa das outras.
`python3 rc.py modelos` diz quais CLIs estão instaladas e logadas.

## O que foi medido (20/12/2026)

Bancada com mudanças de código pequenas e realistas (paginação, frete, datas, cache, retry, permissão, normalização de texto, player; e na rodada 2 carrinho, agenda, extrato e limite de requisições), cada uma com testes que passam e erros plantados. Claude `claude-opus-5-5`, Codex `gpt-6.3-astra`, Gemini `gemini-4-neon-high`, todos pela assinatura. Detalhes em [`resultados/RESUMO.md`](resultados/RESUMO.md).

**Erros plantados** (44 no total):

| arranjo | rodada 1 (8 mudanças) | rodada 2 (4 mais difíceis) |
|---|---|---|
| (a) Claude sozinho, 1 passada | 31/31 | 13/13 |
| (b) Claude + sessão nova do Claude | 31/31 | 13/13 |
| (c) Claude + Codex | 31/31 | 13/13 |
| (d) Claude + Gemini | 31/31 | 13/13 |
| (e) Claude + Codex + Gemini | 31/31 | 13/13 |

O Claude sozinho achou todos os erros que plantamos. Nossos casos ficaram fáceis para ele: código curto, regras escritas.

**Defeitos reais que não plantamos.** Os revisores acharam defeitos fora do gabarito. Ficaram só os que quebram uma regra escrita e têm reprodução que falha; achados que o mesmo conserto resolve contam como um só. Sobraram 5: a 1ª passada do Claude achou 1, e a revisão acrescentou 4 à lista dele.

| arranjo | defeitos reais fora do gabarito |
|---|---|
| (a) Claude sozinho, 1 passada | 1/5 |
| (b) Claude + sessão nova do Claude | 3/5 |
| (c) Claude + Codex | 5/5 |
| (d) Claude + Gemini | 3/5 |
| (e) Claude + Codex + Gemini | 5/5 |

Cada revisor só listava o que a lista do Claude não tinha. O que cada um acrescentou: Codex 4, sessão nova do Claude 2, Gemini 2. Só o Codex achou 1; tudo o que a sessão nova e o Gemini acharam, o Codex também achou.
"Todos os testes passaram, mas está errado": na normalização de texto os 5 testes passam, e `slug('loja—central')` devolve `'lojacentral'` (a regra manda o travessão virar hífen). Só o Codex pegou. O caso que plantamos com essa cara (frete de R$ 200,00 cobrando frete) o Claude pegou sozinho.
Tempo médio por chamada: Claude 11 s, sessão nova do Claude 15 s, Codex 8 s, Gemini 100 s.

**Ressalva:** amostra pequena (12 mudanças, 44 erros plantados, 5 extras, uma rodada de cada). Os extras foram separados por nós depois da rodada, com o critério escrito em `resultados/extras.json`. Os revisores viram a lista do Claude, então não dá para comparar a 1ª passada com eles de igual para igual. É indício, não garantia.

## Quanto custa

O guia e o kit são gratuitos. Você precisa ter pelo menos uma assinatura: Claude Code, Codex ou Antigravity. O kit não pede chave de API nem cobra por uso, mas cada chamada gasta o limite do seu plano. Para o valor da assinatura, confira o preço no site oficial.

- **🧠 IA:** Responde, critica, executa a parte pedida e confere o resultado. Cada papel é uma sessão nova e gasta o limite do plano da ferramenta usada.
- **⚙️ Programa, sem IA:** O `rc.py` monta os pedidos, conta as rodadas, para no limite e grava a conversa. Os testes do kit também rodam sem gastar IA.

## O que vem no kit

Este kit serve para pôr outro modelo, ou uma sessão nova do mesmo, para conferir o trabalho da sua IA antes de ele chegar ao cliente. Para isso, você recebe:

**As peças principais**

- **[Perguntar](rc.py)**: pede a mesma tarefa a dois modelos, sem um ver o outro, e uma sessão nova compara as respostas.
- **[Ida e volta](rc.py)**: faz um modelo responder e o outro criticar, até concordarem ou até o limite de rodadas.
- **[Repassar](rc.py)**: entrega uma parte do trabalho a outro modelo e traz o resultado; se você quiser, o primeiro confere.
- **[Laço](rc.py)**: põe um a planejar, outro a atacar o plano, o primeiro a executar e um terceiro a comparar o feito com o plano.
- **[Checagem dos modelos](rc.py)**: mostra quais das três ferramentas estão instaladas e testa, com um pedido curto, se cada uma responde.
- **[Instruções para a sua IA](.claude/skills/revisao-cruzada/SKILL.md)**: ensina o Claude Code a escolher o nível pelo seu pedido em português; há versões curtas para Codex e Antigravity.

**O que vem junto**

- **[Playbook](PLAYBOOK.md)**: mostra como construir o kit do zero, passo a passo, com pedidos prontos para a IA e como conferir cada etapa.
- **[Exemplo pequeno](exemplo/dividir_conta.py)**: traz uma função que divide a conta do restaurante, com um defeito de propósito, para você testar os níveis.
- **[Bancada de medição](bancada)**: reúne 12 códigos curtos com 44 erros plantados e mede o que cada modelo acha.
- **[Resultados medidos](resultados)**: guarda as respostas dos modelos, os placares e as conversas de demonstração. A amostra é pequena: é indício.
- **[Testes do kit](tests)**: confere, sem gastar da assinatura, o limite de rodadas, as falhas de resposta e os números publicados.

---

## Instalação técnica

### Pré-requisitos
- **Python 3.10+** (o `rc.py` só usa a biblioteca padrão).
- Pelo menos uma CLI logada na sua assinatura:
  - **Claude Code** (`claude --version`; testado na 2.1.353),
  - **Codex** (`codex --version`; testado na 0.179.0),
  - **Antigravity** (`agy --version`; testado na 1.6.1), com `gemini-4-neon-high` em `agy models`.
- Para as telas: Node.js com Playwright e o Chromium dele (`npm i -g playwright && npx playwright install chromium`).

### Rodar
```bash
git clone https://github.com/inematds/revisao-cruzada && cd revisao-cruzada
python3 rc.py modelos                     # quem está logado
python3 rc.py perguntar "Esta função cumpre a regra da docstring?" --arquivo exemplo/dividir_conta.py
python3 rc.py medir                       # rodada 1 (~8 min); --rodada 2 para a difícil
python3 bancada/resumo.py                 # reescreve resultados/RESUMO.md a partir dos JSON
python3 -m unittest discover -s tests     # testes, sem chamar modelo
```
Variáveis: `RC_TIMEOUT` (segundos por chamada, padrão 300), `RC_TETO` (rodadas, padrão 3), `RC_CLAUDE_MODELO`, `RC_CODEX_MODELO`, `RC_GEMINI_MODELO` (padrão `gemini-4-neon-high`), `RC_LOG` (onde gravar o registro).

### O processo, do início ao fim
1. 🧠 Você termina um trabalho com a IA e escolhe o nível (tabela acima). Só tem um modelo: use `--so-um`.
2. ⚙️ `python3 rc.py modelos` confere quais CLIs respondem.
3. ⚙️ `python3 rc.py <nível> "<pedido>" --arquivo <arquivo> --saida <pasta>` monta cada pedido com o arquivo dentro.
4. 🤖 Cada papel roda numa sessão nova, numa pasta temporária vazia (`claude -p`, `codex exec`, `agy -p`); nenhuma vê a conversa da outra.
5. ⚙️ No debate e no laço, o script lê a linha `VEREDITO:` e para no acordo ou no teto. Sem a linha, conta como sem acordo.
6. ⚙️ No laço, o código volta em texto e o script grava em `<saida>/obra-laco/`; nenhuma CLI recebe permissão de editar.
7. ⚙️ Cada chamada vai para `execucoes.jsonl` (modelo, segundos, tamanho, erro) e a conversa inteira para `<saida>/<nível>.md`.
8. 🧠 Você lê onde divergem, confere a prova e decide o que entra no projeto.

Para medir: ⚙️ `python3 rc.py medir` → 🤖 1ª passada do Claude, depois sessão nova do Claude, Codex e Gemini revisam a lista → 🤖 juiz `claude -p` por caso, com achados anônimos → ⚙️ `resultados/bancada.json` → ⚙️ `python3 bancada/resumo.py` → 🧠 curadoria dos extras em `resultados/extras.json` (conferida por `tests/test_extras.py`) → ⚙️ `python3 telas/render.py` gera as telas.

### Arquivos
| arquivo | o que é |
|---|---|
| `rc.py` | os 4 níveis, `medir` e `modelos` |
| `.claude/skills/revisao-cruzada/SKILL.md` | a skill para o Claude Code (gatilhos em português) |
| `AGENTS.md`, `GEMINI.md` | as mesmas instruções, curtas, para o Codex e o Antigravity |
| `bancada/casos/`, `bancada/casos2/` | as mudanças com erros plantados (`gabarito.json` tem linha, descrição e reprodução de cada erro) |
| `bancada/medir.py`, `bancada/avaliar.py`, `bancada/resumo.py` | rodada, juiz e placar, resumo |
| `resultados/` | as rodadas de 20/12/2026: respostas cruas, placar, extras, demonstrações dos níveis |
| `exemplo/dividir_conta.py` | o exemplo pequeno das demonstrações |
| `telas/` | gerador das telas 1920x1080 a partir dos resultados (`python3 telas/render.py`) |
| `tests/` | testes sem modelo (teto, leitura das CLIs, avaliador, bancada, extras, SemFonte) |
| `FALHAS.md` | o que quebrou e a menor correção |

## Irmãos
- **Claude e Gemini juntos** — 8 jeitos de pôr os dois para trabalhar juntos, 4 testados: https://inematds.github.io/claude-gemini/guia/
- **claudex** — o Claude escreve o plano e o Codex critica, em rodadas, até não sobrar o que corrigir: https://github.com/inematds/claudex

## Limites
- Concordância não é prova: quando dois modelos concordam, ainda vale olhar o trecho, a linha e a entrada que quebra.
- Sem tela, o `agy -p` nega comando de terminal sem avisar e volta vazio. O `rc.py` manda tudo no texto e pede resposta só em texto; se ainda vier vazio, a chamada é marcada como falha, nunca como "não achou nada".
- O Gemini foi o mais lento (cerca de 100 s por chamada contra 8 a 15 s dos outros).
- Numa demonstração, o Claude disse que "rodou em Python" as entradas, mas o `rc.py` chama o Claude sem ferramentas. A frase era falsa. Por isso o método pede a prova (linha, entrada que quebra), não a palavra do modelo.
- No laço de demonstração, o Codex divergiu do plano nas 3 rodadas: o `rc.py` parou antes de executar, como deve. Para mostrar o laço inteiro rodamos de novo com `--seguir-sem-acordo`; o auditor Gemini, de contexto limpo, apontou num teste um arredondamento diferente do da função, que só passava porque nenhum valor testado caía no meio centavo. Conferimos: com 0,15 o teste espera 0,16 e a função dá 0,17 (`tests/test_demo_laco.py`).
- O `claude -p` carrega o seu `CLAUDE.md` global: as respostas podem seguir as suas regras pessoais.
- Cada chamada gasta cota da sua assinatura. O teto de rodadas existe para isso.

## Licença
MIT.

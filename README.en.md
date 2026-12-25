# Cross review

[![Cross review](guia/assets/banner-en.jpg)](https://inematds.github.io/revisao-cruzada/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## 📖 User guide

Full guide (landing page and walkthrough) at **https://inematds.github.io/revisao-cruzada/guia/en/** · Build from scratch with [`PLAYBOOK.md`](PLAYBOOK.md) (in Portuguese)

🎬 Video (3 min 41 s, in Portuguese): [Your agent approves its own work: the cross-review loop, step by step](https://www.youtube.com/watch?v=E8xRNmr336g)

🎬 Video (56 s, in Portuguese): [Your agent approves its own work: the cross-review loop](https://www.youtube.com/watch?v=Ff5XAlZfGxA)

## What it is

You spend hours working on a project with AI. It says, “Done, all the tests passed,” and the client runs into a bug later. AI is poor at checking its own work. It tests the cases it thought of and misses the ones it overlooked. This free kit brings in **another model** or a **fresh session** of the same model with a clean context to review the finished work. It offers 4 levels of involvement, from the lightest to the most thorough, and works with 3 models (Claude, Codex, and Gemini) or just one. It all runs on the subscription you already have, with no API key. We measured what cross review added using our own benchmark.

## Start with the prompt

Open Claude Code, Codex, or Antigravity in your project and paste the following:

```text
Read the repository at https://github.com/inematds/revisao-cruzada (README.en.md, resultados/RESUMO.md, and the skill in .claude/skills/revisao-cruzada). Check which of these tools I'm signed in to through my subscription: Claude Code (claude), Codex (codex), and Antigravity (agy). Don't install anything or use an API key. Look at my project and tell me in plain language which of the 4 levels of cross review (ask "perguntar", back and forth "ida e volta", hand off "repassar", loop "laço") fits the work I just finished, who would take each role, and how long it should take. If I only have one model, show me how to use fresh sessions of that model. Don't change, install, or run anything until I say yes. Once I say yes, run just one level and show me the evidence: the snippet, the line, and the input that breaks it.
```

## The 4 levels

| level | what happens | command |
|---|---|---|
| 1. **Ask** (blind second opinion) | The other model does the same task without seeing your work. A fresh session compares the two results and identifies where they differ. | `python3 rc.py perguntar "Does this function follow the rule?" --arquivo f.py` |
| 2. **Back and forth** (debate) | A answers, B critiques and issues `VEREDITO: DE ACORDO` or `DIVERGE`, and A revises. If they reach the round limit (3 by default) without agreement, the script stops and tells you. | `python3 rc.py idaevolta "Fix f.py" --arquivo f.py --teto 3` |
| 3. **Hand off** | You give the other model part of the task and bring back the result. With `--conferir`, A checks it before using it. | `python3 rc.py repassar "Write the tests" --arquivo f.py --para codex --conferir` |
| 4. **Loop** | A makes a plan → B challenges it until they agree or reach the round limit → A executes the plan → C starts with a clean context and compares the finished work with the plan. | `python3 rc.py laco "Fix f.py" --arquivo f.py --saida obra/` |

`--a` does the work (Claude by default), `--b` critiques it or takes the handoff (Codex), and `--c` audits it (Gemini).
**With just one model**, use `--so-um claude` (or `codex`, `gemini`). Each role gets a fresh session (a new `claude -p` process) with no access to the other sessions’ conversations.
`python3 rc.py modelos` tells you which CLIs are installed and signed in.

## What we measured (December 20, 2026)

We benchmarked small, realistic code changes for pagination, shipping, dates, caching, retries, permissions, text normalization, and a player. Round 2 covered a shopping cart, scheduling, an account statement, and request rate limiting. Each change had passing tests and seeded bugs. We ran Claude `claude-opus-5-5`, Codex `gpt-6.3-astra`, and Gemini `gemini-4-neon-high` through their subscriptions. See [`resultados/RESUMO.md`](resultados/RESUMO.md) (in Portuguese) for details.

**Seeded bugs** (44 total)

| setup | round 1 (8 changes) | round 2 (4 harder changes) |
|---|---|---|
| (a) Claude alone, 1 pass | 31/31 | 13/13 |
| (b) Claude + fresh Claude session | 31/31 | 13/13 |
| (c) Claude + Codex | 31/31 | 13/13 |
| (d) Claude + Gemini | 31/31 | 13/13 |
| (e) Claude + Codex + Gemini | 31/31 | 13/13 |

Claude alone found every bug we seeded. Our cases were easy for Claude because the code was short and the rules were written down.

**Real defects we hadn’t seeded.** The reviewers found defects beyond the answer key. We kept findings that violated a written rule and had a reproducible failing case. Findings that shared the same fix counted as one. That left 5 defects. Claude’s first pass found 1, and cross review added 4 to its list.

| setup | real defects outside the answer key |
|---|---|
| (a) Claude alone, 1 pass | 1/5 |
| (b) Claude + fresh Claude session | 3/5 |
| (c) Claude + Codex | 5/5 |
| (d) Claude + Gemini | 3/5 |
| (e) Claude + Codex + Gemini | 5/5 |

Each reviewer reported only findings missing from Claude’s list. Codex added 4, the fresh Claude session added 2, and Gemini added 2. One defect was unique to Codex, which also found everything the fresh Claude session and Gemini found.

“All the tests passed, but it’s still wrong.” All 5 text normalization tests pass, yet `slug('loja—central')` returns `'lojacentral'` even though the rule says to turn the em dash into a hyphen. Only Codex caught it. Claude alone caught the similar bug we seeded, where an order of R$ 200.00 still incurred a shipping charge.

Average time per call was 11 s for Claude, 15 s for the fresh Claude session, 8 s for Codex, and 100 s for Gemini.

**Caveat.** The sample was small (12 changes, 44 seeded bugs, 5 additional defects, and one run of each setup). We selected the additional defects after the round using the criteria in `resultados/extras.json`. The reviewers saw Claude’s list, so we can’t compare them directly with the first pass on equal terms. The results are preliminary.

## How much it costs

The guide and the kit are free. You need at least one subscription: Claude Code, Codex, or Antigravity. The kit doesn't ask for an API key or charge per use, but every call counts toward your subscription's usage limit. For the subscription price, check the official website.

- **🧠 AI:** Answers, critiques, carries out the part it was given, and checks the result. Each role is a fresh session and counts toward the usage limit of the tool's subscription.
- **⚙️ Software, no AI:** `rc.py` builds the requests, counts the rounds, stops at the limit, and saves the conversation. The kit's tests also run without using any AI.

## What’s in the kit

This kit helps you have another model, or a fresh session of the same one, check your AI's work before it reaches the client. Here’s what you get:

**The main pieces**

- **[Ask](rc.py)**: gives the same task to two models, neither seeing the other's work, and a fresh session compares the answers.
- **[Back and forth](rc.py)**: has one model answer and the other critique it until they agree or reach the round limit.
- **[Hand off](rc.py)**: gives one part of the work to another model and brings back the result; if you want, the first model checks it.
- **[Loop](rc.py)**: has one model make a plan, another challenge it, the first carry it out, and a third compare the result with the plan.
- **[Model check](rc.py)**: shows which of the three tools are installed and tests, with a short request, whether each one responds.
- **[Instructions for your AI](.claude/skills/revisao-cruzada/SKILL.md)**: teaches Claude Code to choose the level based on your request in Portuguese; there are short versions for Codex and Antigravity.

**What's included**

- **[Playbook (in Portuguese)](PLAYBOOK.md)**: shows how to build the kit from scratch, step by step, with ready-made prompts for the AI and a way to check each stage.
- **[Small example](exemplo/dividir_conta.py)**: includes a function that splits a restaurant bill, with a bug planted on purpose, so you can try out the levels.
- **[Benchmark](bancada)**: gathers 12 short pieces of code with 44 planted errors and measures what each model finds.
- **[Measured results](resultados)**: stores the models' answers, the scores, and the demo conversations. The sample is small, so treat it as an indication, not proof.
- **[Kit tests](tests)**: checks the round limit, the handling of failed responses, and the published numbers without using your subscription.

---

## Technical setup

### Prerequisites

- **Python 3.10+** (`rc.py` uses only the standard library).
- At least one CLI signed in through your subscription:
  - **Claude Code** (`claude --version`, tested with 2.1.353),
  - **Codex** (`codex --version`, tested with 0.179.0),
  - **Antigravity** (`agy --version`, tested with 1.6.1), with `gemini-4-neon-high` listed in `agy models`.
- To generate the visuals, use Node.js with Playwright and its bundled Chromium (`npm i -g playwright && npx playwright install chromium`).

### Run

```bash
git clone https://github.com/inematds/revisao-cruzada && cd revisao-cruzada
python3 rc.py modelos                     # which CLIs are signed in
python3 rc.py perguntar "Does this function follow the docstring rule?" --arquivo exemplo/dividir_conta.py
python3 rc.py medir                       # round 1 (~8 min); --rodada 2 for the hard round
python3 bancada/resumo.py                 # rewrites resultados/RESUMO.md from the JSON
python3 -m unittest discover -s tests     # tests, no model calls
```

The environment variables are `RC_TIMEOUT` (seconds per call, default 300), `RC_TETO` (rounds, default 3), `RC_CLAUDE_MODELO`, `RC_CODEX_MODELO`, `RC_GEMINI_MODELO` (default `gemini-4-neon-high`), and `RC_LOG` (where to write the log).

### The process, start to finish

1. 🧠 Finish a task with AI and choose a level from the table above. If you have just one model, use `--so-um`.
2. ⚙️ `python3 rc.py modelos` checks which CLIs respond.
3. ⚙️ `python3 rc.py <level> "<request>" --arquivo <file> --saida <folder>` builds each prompt with the file contents included.
4. 🤖 Each role runs in a fresh session in an empty temporary directory (`claude -p`, `codex exec`, `agy -p`). Each session sees only its own conversation.
5. ⚙️ In the debate and loop, the script reads the `VEREDITO:` line and stops when the models agree or reach the round limit. A missing line counts as no agreement.
6. ⚙️ In the loop, the model returns code as text and the script writes it to `<saida>/obra-laco/`. The script withholds editing permission from every CLI.
7. ⚙️ The script logs each call to `execucoes.jsonl` (model, seconds, size, error) and saves the full conversation to `<saida>/<nível>.md`.
8. 🧠 Read where the models disagree, check the evidence, and decide what goes into your project.

To run the benchmark, follow this sequence. ⚙️ `python3 rc.py medir` → 🤖 Claude makes the first pass, then a fresh Claude session, Codex, and Gemini review the list → 🤖 a `claude -p` judge evaluates each case using anonymized findings → ⚙️ `resultados/bancada.json` → ⚙️ `python3 bancada/resumo.py` → 🧠 curate the additional defects in `resultados/extras.json` (checked by `tests/test_extras.py`) → ⚙️ `python3 telas/render.py` generates the visuals.

### Files

| file | what it is |
|---|---|
| `rc.py` | The 4 levels, `medir`, and `modelos` |
| `.claude/skills/revisao-cruzada/SKILL.md` | The Claude Code skill, with triggers in Portuguese |
| `AGENTS.md`, `GEMINI.md` | The same brief instructions for Codex and Antigravity |
| `bancada/casos/`, `bancada/casos2/` | The changes with seeded bugs (`gabarito.json` has the line, description, and steps to reproduce each bug) |
| `bancada/medir.py`, `bancada/avaliar.py`, `bancada/resumo.py` | Benchmark runner, judge and scoring, and summary generator |
| `resultados/` | The December 20, 2026 rounds, including raw responses, scores, additional defects, and demos of the levels |
| `exemplo/dividir_conta.py` | The small example used in the demos |
| `telas/` | Generates 1920x1080 visuals from the results (`python3 telas/render.py`) |
| `tests/` | Tests that run without a model (round limit, CLI detection, evaluator, benchmark, additional defects, SemFonte) |
| `FALHAS.md` | What broke and the smallest fix |

## Siblings

- **Claude and Gemini together** — 8 ways to get the two working together, 4 of them tested. https://inematds.github.io/claude-gemini/guia/
- **claudex** — Claude writes the plan and Codex critiques it in rounds until there’s nothing left to fix. https://github.com/inematds/claudex

## Limits

- Agreement alone proves nothing. When two models agree, it’s still worth checking the snippet, the line, and the input that breaks it.
- When running headless, `agy -p` silently denies terminal commands and returns an empty response. `rc.py` puts everything in the prompt and asks for a text-only response. If the response is still empty, the script records a failed call and reserves “nothing found” for completed reviews.
- Gemini was the slowest, at about 100 s per call versus 8 to 15 s for the others.
- In one demo, Claude claimed it had “run the inputs in Python.” `rc.py` runs Claude with its tools disabled, so that claim was false. The method asks for evidence you can check yourself, including the line and the input that breaks it.
- In the loop demo, Codex disagreed with the plan in all 3 rounds. `rc.py` stopped before execution as expected. To show the full loop, we ran it again with `--seguir-sem-acordo`. With a clean context, Gemini audited the result and spotted a test that expected different rounding from the function. The test passed only because none of its inputs produced a half-cent value. We checked that with an input of 0.15, the test expects 0.16 and the function returns 0.17 (`tests/test_demo_laco.py`).
- `claude -p` loads your global `CLAUDE.md`, so responses may follow your personal rules.
- Each call uses part of your subscription quota. The round limit caps that usage.

## License

MIT.
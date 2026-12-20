# revisao-cruzada — instruções para o Codex

Este repo põe um segundo modelo (ou uma sessão nova) para conferir trabalho pronto. O método completo está em `.claude/skills/revisao-cruzada/SKILL.md`; leia antes de agir.

- Quatro níveis, todos pelo `rc.py`: `perguntar` (segunda opinião às cegas), `idaevolta` (debate com teto, padrão 3), `repassar` (faz uma parte e devolve), `laco` (plano × crítica, execução, auditor de contexto limpo).
- `python3 rc.py modelos` mostra quais CLIs estão logadas. Só assinatura: `claude -p`, `codex exec`, `agy -p`. Nada de API, chave, OpenRouter ou modelo local.
- Quando você for o revisor: procure defeito real com prova (linha, entrada que quebra). Não repita o que a lista já tem; diga o que ela deixou passar.
- Sem acordo no teto de rodadas: pare e mostre as duas posições. Não instale nem mude nada no projeto do usuário sem o sim dele.
- Testes: `python3 -m unittest discover -s tests`.

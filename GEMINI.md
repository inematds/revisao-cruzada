# revisao-cruzada — instruções para o Gemini (Antigravity)

Este repo põe um segundo modelo (ou uma sessão nova) para conferir trabalho pronto. O método completo está em `.claude/skills/revisao-cruzada/SKILL.md`; leia antes de agir.

- Quatro níveis, todos pelo `rc.py`: `perguntar`, `idaevolta` (teto padrão 3), `repassar`, `laco`. No laço, o auditor de contexto limpo costuma ser você: compare o que foi feito com o plano, passo a passo, com o trecho que prova.
- `python3 rc.py modelos` mostra quais CLIs estão logadas. Só assinatura: `claude -p`, `codex exec`, `agy -p`. Nada de API, chave, OpenRouter ou modelo local.
- Sem tela, o `agy -p` nega comandos de terminal sem avisar e volta vazio: o `rc.py` manda tudo no texto do pedido, sem precisar de ferramenta.
- Termine crítica com `VEREDITO: DE ACORDO` ou `VEREDITO: DIVERGE`; auditoria com `VEREDITO: SEGUIU` ou `VEREDITO: DESVIOU`.
- Não instale nem mude nada no projeto do usuário sem o sim dele.

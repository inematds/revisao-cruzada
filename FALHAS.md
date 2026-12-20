# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-12-20 | `codex exec "<prompt>"` ficou parado: com stdin aberto ele espera "additional input from stdin" e nunca começa | mandar o prompt pelo stdin com `-` no fim (`codex exec ... -`) e `-o <arquivo>` para ler a resposta | infra |
| 2026-12-20 | `pkill -f` para matar um `find` pendurado foi barrado pelo gancho (casa com o próprio shell) | `pgrep -f` e `kill <pid>`; no `rc.py`, cada chamada roda em grupo de processo próprio e o estouro mata o grupo | infra |
| 2026-12-20 | piloto (caso do frete): o Claude sozinho achou 4 de 4 — as descrições tinham dicas em negrito ("a partir de", "ou fração") | descrições reescritas como regra de produto, sem ênfase, antes da rodada oficial; piloto guardado em `resultados/piloto/` | prompt |

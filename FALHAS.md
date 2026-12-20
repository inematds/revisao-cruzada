# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-12-20 | banner EN do guia saiu "REVIEW CROSS": o `--destaque` (palavra grande em dourado) vai embaixo, e o destaque era a 1ª palavra | no EN, `--destaque` = a última palavra do título ("REVIEW"); conferir o texto de cada banner antes de usar | prompt |
| 2026-12-20 | `codex exec "<prompt>"` ficou parado: com stdin aberto ele espera "additional input from stdin" e nunca começa | mandar o prompt pelo stdin com `-` no fim (`codex exec ... -`) e `-o <arquivo>` para ler a resposta | infra |
| 2026-12-20 | `pkill -f` para matar um `find` pendurado foi barrado pelo gancho (casa com o próprio shell) | `pgrep -f` e `kill <pid>`; no `rc.py`, cada chamada roda em grupo de processo próprio e o estouro mata o grupo | infra |
| 2026-12-20 | piloto (caso do frete): o Claude sozinho achou 4 de 4 — as descrições tinham dicas em negrito ("a partir de", "ou fração") | descrições reescritas como regra de produto, sem ênfase, antes da rodada oficial; piloto guardado em `resultados/piloto/` | prompt |
| 2026-12-20 | laço: o auditor Gemini voltou vazio — sem tela, o `agy -p` tentou rodar Bash para testar o código e foi negado em silêncio | todo pedido ao Gemini termina com "responda só com texto, não rode comandos"; a falha ficou registrada (`resultados/niveis/4c-laco-auditor-bloqueado/`) e o laço foi refeito | infra |
| 2026-12-20 | o Claude escreveu "rodei os testes" / "rodei em Python" numa chamada sem ferramentas (`--tools ""`): a frase era falsa | nada a corrigir no script; o método exige prova (linha, entrada que quebra) e a tela 06 avisa | prompt |
| 2026-12-20 | telas saíram com fonte serifada: os woff2 copiados eram recortes (subsets) sem as letras latinas, e o Chromium recusa fonte `file://` | fontes completas (Sora variável, Inter variável, JetBrains Mono) embutidas em base64 no HTML | infra |

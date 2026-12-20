Mudança: `com_retry`, para reenviar notificações que falham.

Regras do produto:
- `tentativas` é o número total de execuções de `tarefa()`; devolve o resultado da primeira que der certo.
- Repete só em `ErroTemporario`; qualquer outro erro sobe direto.
- Entre execuções, espera `espera_base * 2^(n-1)` segundos (n = número da tentativa que falhou), limitada a `ESPERA_MAXIMA`. Não há espera depois da última execução.
- Se todas falharem, o último `ErroTemporario` sobe para quem chamou.

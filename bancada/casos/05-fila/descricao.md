Mudança: `com_retry`, para reenviar notificações que falham.

O que deve fazer:
- Executa `tarefa()` até `tentativas` vezes **no total** (com 3, são 3 execuções no máximo). Na primeira que der certo, devolve o resultado.
- Só tenta de novo em `ErroTemporario`. `ErroPermanente` (ou qualquer outro erro) sobe na hora, sem nova tentativa.
- Entre uma tentativa e a próxima espera `espera_base * 2^(n-1)` segundos (0,5 s, 1 s, 2 s…), **nunca mais que `ESPERA_MAXIMA`** (8 s).
- Depois da última tentativa não espera.
- Se todas falharem, levanta o último `ErroTemporario` (quem chamou precisa saber que falhou).

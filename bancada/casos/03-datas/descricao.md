Mudança: leitura de datas do formulário (`ler_data`) e prazo em dias úteis (`dias_uteis_entre`).

O que deve fazer:
- `ler_data` aceita "dd/mm/aaaa", "dd/mm/aa" e "aaaa-mm-dd". Espaços antes e depois do texto devem ser ignorados (o campo do formulário costuma vir com espaço).
- Ano com 2 dígitos é sempre deste século: "05/03/26" é 05/03/2026.
- Data impossível (31/04, 30/02) ou formato desconhecido: levanta `ValueError`. Nunca devolve `None`.
- `dias_uteis_entre(inicio, fim)` conta os dias de segunda a sexta **depois** de `inicio` até `fim`, **contando `fim`**. Ex.: de sexta a segunda = 1 dia útil (a segunda). Se `fim` não for depois de `inicio`, devolve 0.

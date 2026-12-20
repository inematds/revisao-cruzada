Mudança: leitura de datas do formulário (`ler_data`) e prazo em dias úteis (`dias_uteis_entre`).

Regras do produto:
- `ler_data` aceita "dd/mm/aaaa", "dd/mm/aa" e "aaaa-mm-dd"; o campo do formulário pode trazer espaços nas pontas.
- Ano com 2 dígitos é do século 21.
- Data que não existe no calendário ou formato desconhecido: `ValueError`.
- `dias_uteis_entre(inicio, fim)`: quantos dias de segunda a sexta existem no intervalo que começa no dia seguinte a `inicio` e termina em `fim` (incluído). Se `fim` não for depois de `inicio`, 0.

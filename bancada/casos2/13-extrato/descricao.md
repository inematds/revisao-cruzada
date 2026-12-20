Mudança: importação do extrato bancário em CSV (`importar`) e saldo por dia (`saldo_diario`).

Regras do produto:
- O CSV vem do banco com `;`, colunas `data` (dd/mm/aaaa), `descricao`, `valor` no formato brasileiro ("1.234,56", "R$ 1.234,56"). Débito aparece com sinal ("-50,00") ou entre parênteses ("(50,00)").
- O banco às vezes repete a mesma linha no arquivo: linha idêntica (mesma data, descrição e valor) entra uma vez só. Lançamentos diferentes com o mesmo valor no mesmo dia são legítimos e entram todos.
- `saldo_diario` devolve o saldo ao fim de cada dia, aplicando os lançamentos em ordem cronológica a partir de `saldo_inicial`. O extrato pode cobrir mais de um mês.

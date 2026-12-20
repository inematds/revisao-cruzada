Mudança: limite de requisições por usuário (`LimiteDeTaxa`), janela deslizante.

Regras do produto:
- Cada usuário tem até `maximo` requisições aceitas em qualquer intervalo de `janela_s` segundos. Uma requisição feita há exatamente `janela_s` segundos já saiu da janela.
- Requisição recusada não conta para o limite: quem insiste depois de bloqueado volta a ser aceito assim que as antigas saem da janela.
- Cada instância de `LimiteDeTaxa` é independente (a API tem um limitador para leitura e outro, mais apertado, para escrita).

Mudança: fechamento do carrinho (`fechar`), com promoção por item, cupom e limite de compra por CPF.

Regras do produto (valem para o pedido inteiro):
- O valor de cada linha do carrinho é calculado e arredondado em centavos antes de somar, como na nota fiscal.
- Cupom não se acumula com promoção: o desconto do cupom é calculado só sobre os itens que não estão em promoção. O mínimo do cupom vale sobre o subtotal do carrinho.
- O total a pagar nunca fica negativo.
- O limite por CPF (`LIMITE_POR_CPF`) conta tudo que o CPF já comprou desse produto mais o que está no carrinho.

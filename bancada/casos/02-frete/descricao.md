Mudança: nova regra de frete da loja (`calcular_frete`).

Regras do produto:
- Base pela região do CEP (primeiro dígito): 0–3 sudeste R$ 15,00; 4–6 sul/centro R$ 22,00; 7–9 norte/nordeste R$ 30,00. O CEP pode vir com hífen e espaços.
- O primeiro kg está incluso na base; cada kg adicional ou fração de kg custa R$ 3,45.
- Pedidos a partir de R$ 200,00 têm frete grátis, menos no expresso.
- Expresso custa 50% a mais sobre o frete.
- Resultado em `Decimal`, 2 casas, arredondamento comercial (meio centavo para cima).
- Peso zero ou negativo: `ValueError`.

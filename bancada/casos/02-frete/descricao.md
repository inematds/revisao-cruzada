Mudança: nova regra de frete da loja (`calcular_frete`).

O que ela deve fazer:
- Base pela região do CEP (primeiro dígito): 0 a 3 = sudeste R$ 15,00; 4 a 6 = sul/centro R$ 22,00; 7 a 9 = norte/nordeste R$ 30,00. O CEP pode vir com hífen e espaços ("01310-100").
- Até 1 kg está incluso na base. Cada kg adicional, **ou fração de kg**, soma R$ 3,45 (1,2 kg paga 1 kg extra; 2,5 kg paga 2).
- Frete grátis para pedidos **a partir de** R$ 200,00 (R$ 200,00 já é grátis) — **exceto no expresso**, que sempre cobra.
- Expresso: +50% sobre o frete calculado.
- O valor final é um `Decimal` com 2 casas e arredondamento comercial (meio centavo arredonda para cima: 27,675 vira 27,68).
- Peso zero ou negativo é erro (`ValueError`).

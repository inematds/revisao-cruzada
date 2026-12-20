Mudança: normalização do nome do cliente (`normalizar_nome`) e do endereço da página dele (`slug`).

Regras do produto:
- `normalizar_nome`: sem espaços nas pontas e com um espaço só entre palavras; cada palavra com inicial maiúscula, menos as partículas "da, de, do, das, dos, e", que ficam minúsculas quando não são a primeira palavra. A entrada pode vir em qualquer caixa. Acentos ficam.
- `slug`: minúsculas sem acento, letras e números; o resto vira hífen, sem hífens repetidos, sem hífen nas pontas; tamanho máximo `maximo` (60).

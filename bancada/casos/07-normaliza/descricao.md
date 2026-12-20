Mudança: normalização do nome do cliente (`normalizar_nome`) e do endereço da página dele (`slug`).

O que deve fazer:
- `normalizar_nome`: tira espaços das pontas e **junta espaços repetidos em um só**; cada palavra com a primeira letra maiúscula; as partículas "da, de, do, das, dos, e" ficam minúsculas no meio do nome, **venha o texto em maiúsculas ou não** ("MARIA DA SILVA" → "Maria da Silva"). A primeira palavra é sempre maiúscula. Acentos ficam.
- `slug`: sem acento, só minúsculas, letras e números; qualquer outra coisa vira um hífen; nunca dois hífens seguidos; **nunca começa nem termina com hífen, nem depois de cortar** no tamanho `maximo` (60). Letras maiúsculas da entrada viram minúsculas (não somem).

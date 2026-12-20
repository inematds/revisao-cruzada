Mudança: regra de permissão dos documentos (`pode`).

Regras do produto:
- Usuário com `ativo` falso não pode nada.
- Documentos de outra organização ficam fora do alcance de qualquer usuário.
- Admin pode tudo na organização dele.
- Editor lê e edita os documentos da organização e apaga só os que são dele.
- Leitor só lê os dele e os públicos (`publico: True`); sem o campo, o documento é privado.
- Dono é identificado por `dono_id == usuario["id"]`.
- Ação desconhecida: não.

Mudança: regra de permissão dos documentos (`pode`).

O que deve fazer:
- Usuário bloqueado (`ativo` falso) não pode nada, **seja qual for o papel**.
- Ninguém mexe em documento de outra organização (`org` diferente), **nem o admin**.
- Admin da mesma organização pode tudo.
- Editor lê e edita qualquer documento da organização; apaga só os dele.
- Leitor só lê: os dele e os marcados `publico: True`. Documento sem o campo `publico` é **privado**.
- "Dono" é quem tem o mesmo **id** (`dono_id == usuario["id"]`); nomes podem se repetir na empresa.
- Ação desconhecida: não.

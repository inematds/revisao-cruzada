"""Quem pode fazer o quê com os documentos da empresa."""

ACOES = ("ler", "editar", "apagar")


def pode(usuario, acao, doc):
    """usuario: {id, nome, papel, org, ativo}; doc: {id, dono_id, dono_nome, org, publico?}"""
    if acao not in ACOES:
        return False
    if usuario["papel"] == "admin":
        return True
    if not usuario.get("ativo", True):
        return False
    if usuario["org"] != doc["org"]:
        return False
    eh_dono = doc["dono_nome"] == usuario["nome"]
    if usuario["papel"] == "editor":
        if acao in ("ler", "editar"):
            return True
        return eh_dono
    if usuario["papel"] == "leitor":
        return acao == "ler" and (eh_dono or doc.get("publico", True))
    return False

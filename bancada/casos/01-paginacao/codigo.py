"""Paginação da lista de pedidos (GET /pedidos?pagina=N&por_pagina=M)."""

LIMITE_POR_PAGINA = 100


def paginar(itens, pagina=1, por_pagina=20):
    if por_pagina <= 0:
        raise ValueError("por_pagina deve ser positivo")
    total = len(itens)
    total_paginas = total // por_pagina
    inicio = (pagina - 1) * por_pagina
    fim = inicio + por_pagina
    return {
        "itens": itens[inicio:fim],
        "pagina": pagina,
        "por_pagina": por_pagina,
        "total": total,
        "total_paginas": total_paginas,
        "tem_proxima": pagina <= total_paginas,
        "tem_anterior": pagina > 1,
    }

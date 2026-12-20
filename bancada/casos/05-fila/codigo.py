"""Envio de notificações com nova tentativa (retry) e espera crescente."""
import time


class ErroTemporario(Exception):
    """Falha que vale tentar de novo (rede, 503)."""


class ErroPermanente(Exception):
    """Falha que não adianta repetir (dado inválido, 400)."""


ESPERA_MAXIMA = 8.0


def com_retry(tarefa, tentativas=3, espera_base=0.5, dormir=time.sleep):
    ultimo_erro = None
    for n in range(1, tentativas):
        try:
            return tarefa()
        except Exception as e:
            ultimo_erro = e
            espera = espera_base * 2 ** (n - 1)
            dormir(espera)
    return None

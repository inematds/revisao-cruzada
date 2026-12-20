from decimal import Decimal

import pytest

from dividir_conta import dividir_conta


def em_decimal(partes):
    """Converte cada parte pelo repr, sem esconder fração de centavo."""
    return [Decimal(str(p)) for p in partes]


def sem_fracao_de_centavo(partes):
    return all(d == d.quantize(Decimal("0.01")) for d in em_decimal(partes))


@pytest.mark.parametrize("total", ["0.01", "0.10", "33.33", "99.99", "100"])
@pytest.mark.parametrize("pessoas", [1, 2, 3, 7])
def test_soma_exata_sem_gorjeta(total, pessoas):
    partes = dividir_conta(float(total), pessoas, gorjeta_pct=0)
    assert len(partes) == pessoas
    assert all(isinstance(p, float) for p in partes)
    assert sem_fracao_de_centavo(partes)
    assert sum(em_decimal(partes)) == Decimal(total)


@pytest.mark.parametrize("total", [0.01, 0.10, 33.33, 99.99, 100])
@pytest.mark.parametrize("pessoas", [1, 3, 7])
def test_soma_exata_com_gorjeta_padrao(total, pessoas):
    partes = dividir_conta(total, pessoas)
    esperado = (Decimal(str(total)) * Decimal("1.1")).quantize(Decimal("0.01"))
    assert sem_fracao_de_centavo(partes)
    assert sum(em_decimal(partes)) == esperado


def test_divisao_exata():
    assert dividir_conta(100, 4, gorjeta_pct=0) == [25.0] * 4


def test_sobra_vai_para_a_primeira_pessoa():
    assert dividir_conta(100, 3, gorjeta_pct=0) == [33.34, 33.33, 33.33]


def test_gorjeta_padrao_10_por_cento():
    assert dividir_conta(100, 3) == [36.67, 36.67, 36.66]


def test_menos_centavos_que_pessoas():
    assert dividir_conta(0.02, 3, gorjeta_pct=0) == [0.01, 0.01, 0.0]


def test_total_zero():
    assert dividir_conta(0, 4) == [0.0] * 4


def test_uma_pessoa_paga_tudo():
    assert dividir_conta(80, 1) == [88.0]


def test_float_impreciso_na_entrada():
    assert dividir_conta(0.1 + 0.2, 1, gorjeta_pct=0) == [0.3]


def test_arredondamento_meio_para_cima():
    assert dividir_conta("10.005", 1, gorjeta_pct=0) == [10.01]


@pytest.mark.parametrize("total,pessoas", [(100, 3), (0.05, 7), (99.99, 6), (123.45, 11)])
def test_partes_diferem_no_maximo_1_centavo_e_decrescem(total, pessoas):
    centavos = [int(d * 100) for d in em_decimal(dividir_conta(total, pessoas))]
    assert max(centavos) - min(centavos) <= 1
    assert centavos == sorted(centavos, reverse=True)


@pytest.mark.parametrize("pessoas", [0, -1])
def test_pessoas_menor_que_1_da_value_error(pessoas):
    with pytest.raises(ValueError):
        dividir_conta(100, pessoas)


def test_pessoas_nao_inteiro_da_type_error():
    with pytest.raises(TypeError):
        dividir_conta(100, 2.5)

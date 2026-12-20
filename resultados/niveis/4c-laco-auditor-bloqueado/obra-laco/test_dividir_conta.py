import pytest

from dividir_conta import dividir_conta


def centavos(lista):
    return [round(v * 100) for v in lista]


def test_divisao_exata():
    assert centavos(dividir_conta(100, 2, 10)) == [5500, 5500]


def test_divisao_com_sobra_vai_para_as_primeiras():
    assert centavos(dividir_conta(100, 3, 10)) == [3667, 3667, 3666]


def test_mais_pessoas_que_centavos():
    assert centavos(dividir_conta(0.01, 3, 0)) == [1, 0, 0]


def test_arredondamento_meio_centavo_para_cima():
    # 0,15 com 10% = 0,165: ROUND_HALF_UP dá 0,17 (ROUND_HALF_EVEN daria 0,16)
    assert centavos(dividir_conta(0.15, 1, 10)) == [17]


def test_valores_ruins_em_float():
    # 0,10 com 10% = 0,11 -> 11 centavos entre 3
    assert centavos(dividir_conta(0.10, 3, 10)) == [4, 4, 3]
    # 33,33 com 10% = 36,663 -> 3666 centavos entre 3
    assert centavos(dividir_conta(33.33, 3, 10)) == [1222, 1222, 1222]
    # 33,33 sem gorjeta entre 2
    assert centavos(dividir_conta(33.33, 2, 0)) == [1667, 1666]


def test_gorjeta_zero_e_uma_pessoa():
    assert centavos(dividir_conta(50, 1, 0)) == [5000]


def test_pessoas_menor_que_um_levanta_value_error():
    with pytest.raises(ValueError):
        dividir_conta(100, 0, 10)
    with pytest.raises(ValueError):
        dividir_conta(100, -1, 10)


# (total, pessoas, gorjeta_pct, total com gorjeta em centavos, calculado à mão)
CASOS_INVARIANTES = [
    (100, 3, 10, 11000),
    (33.33, 3, 10, 3666),   # 36,663
    (0.15, 1, 10, 17),      # 0,165
    (10, 7, 15, 1150),
    (0.01, 3, 0, 1),
    (99.99, 4, 12, 11199),  # 111,9888
    (1, 6, 10, 110),
]


def test_invariantes():
    for total, pessoas, gorjeta, esperado in CASOS_INVARIANTES:
        resultado = centavos(dividir_conta(total, pessoas, gorjeta))
        caso = (total, pessoas, gorjeta)
        assert len(resultado) == pessoas, caso
        assert sum(resultado) == esperado, caso
        assert max(resultado) - min(resultado) <= 1, caso
        assert all(a >= b for a, b in zip(resultado, resultado[1:])), caso

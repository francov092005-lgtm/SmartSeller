import pytest
from pricing import calcular_rentabilidad, calcular_gastos_adicionales


def test_ganancia_margen_roi():
    r = calcular_rentabilidad(45000, 25000, 6300, 8000, 700)
    assert r['costo_total'] == 40000
    assert r['ganancia'] == 5000
    assert r['margen'] == pytest.approx(11.11)
    assert r['roi'] == pytest.approx(20)
    assert r['rentable'] is True


def test_perdida():
    assert calcular_rentabilidad(20000, 25000, 3000)['rentable'] is False


def test_precio_invalido():
    with pytest.raises(ValueError):
        calcular_rentabilidad(0, 25000, 3000)


def test_costo_negativo():
    with pytest.raises(ValueError):
        calcular_rentabilidad(45000, -25000, 3000)


def test_gastos_adicionales():
    assert calcular_gastos_adicionales(50000, 500, 3, 2, 200)['total'] == 3200


def test_roi_sin_costo_compra():
    assert calcular_rentabilidad(1000, 0, 100)['roi'] is None

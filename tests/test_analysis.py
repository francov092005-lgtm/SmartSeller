import pytest
from analysis import analizar_competencia


@pytest.mark.parametrize('precio, posicion', [(55000, 'Competitivo'), (65000, 'Caro'), (45000, 'Barato')])
def test_posicionamiento(precio, posicion):
    r = analizar_competencia(precio, [53000, 55000, 57000])
    assert r['posicionamiento'] == posicion
    assert r['precio_promedio'] == 55000


def test_sin_competidores():
    with pytest.raises(ValueError):
        analizar_competencia(55000, [])

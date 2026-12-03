import pytest
import optimizer


@pytest.fixture
def datos(monkeypatch):
    # Simula una comision del 14%, sin cargo fijo ni acceso a PostgreSQL.
    monkeypatch.setattr(optimizer, 'calcular_cargos', lambda precio, categoria, tipo: {'cargos_totales': round(precio * .14, 2)})
    return dict(costo_compra=25000, categoria='Sabanas', tipo_publicacion='Sin cuotas', envio_manual=8000, packaging=500, porcentaje_impuestos=3, porcentaje_publicidad=2, gastos_extra=200)


def test_precio_objetivo(datos):
    r = optimizer.buscar_precio_objetivo(40000, 90000, 20, paso=100, **datos)
    assert r['precio_venta'] == 55300
    assert r['ganancia'] == pytest.approx(11093)
    assert r['margen'] >= 20


def test_objetivo_no_alcanzable(datos):
    assert optimizer.buscar_precio_objetivo(40000, 45000, 20, **datos) is None


def test_envio_sin_tarifa(datos, monkeypatch):
    datos.update(envio_manual=None, peso_facturable=2)
    monkeypatch.setattr(optimizer, 'obtener_tarifa_envio', lambda *args: None)
    assert optimizer.evaluar_precio(45000, **datos) is None


def test_paso_invalido(datos):
    with pytest.raises(ValueError):
        optimizer.buscar_precio_objetivo(40000, 90000, 20, paso=0, **datos)

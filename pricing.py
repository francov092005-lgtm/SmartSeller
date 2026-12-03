import math
from services.tarifas import (
    obtener_comision,
    TRAMOS_CARGO_FIJO
)

def calcular_gastos_adicionales(
    precio_venta,
    packaging=0,
    porcentaje_impuestos=0,
    porcentaje_publicidad=0,
    otros_gastos=0
):

    if precio_venta <= 0:
        raise ValueError(
            "El precio debe ser mayor a cero"
        )

    if packaging < 0 or otros_gastos < 0:
        raise ValueError(
            "Los gastos no pueden ser negativos"
        )

    if not 0 <= porcentaje_impuestos <= 100:
        raise ValueError(
            "Porcentaje de impuestos invalido"
        )

    if not 0 <= porcentaje_publicidad <= 100:
        raise ValueError(
            "Porcentaje de publicidad invalido"
        )

    impuestos = round(
        precio_venta * porcentaje_impuestos / 100,
        2
    )

    publicidad = round(
        precio_venta * porcentaje_publicidad / 100,
        2
    )

    total = (
        packaging
        + impuestos
        + publicidad
        + otros_gastos
    )

    return {
        "packaging": packaging,
        "impuestos": impuestos,
        "publicidad": publicidad,
        "otros_gastos": otros_gastos,
        "total": round(total, 2)
    }
def calcular_rentabilidad(
    precio_venta,
    costo_compra,
    cargos_venta,
    costo_envio=0,
    otros_gastos=0
):

    if precio_venta <= 0:
        raise ValueError(
            "El precio debe ser mayor a cero"
        )

    costos = [
        costo_compra,
        cargos_venta,
        costo_envio,
        otros_gastos
    ]

    if any(costo < 0 for costo in costos):
        raise ValueError(
            "Los costos no pueden ser negativos"
        )

    costo_total = sum(costos)

    ganancia = precio_venta - costo_total

    margen = ganancia / precio_venta * 100

    if costo_compra > 0:
        roi = round(ganancia / costo_compra * 100, 2)
    else:
        roi = None

    return {
        "precio_venta": precio_venta,
        "costo_compra": costo_compra,
        "cargos_venta": cargos_venta,
        "costo_envio": costo_envio,
        "otros_gastos": otros_gastos,
        "costo_total": round(costo_total, 2),
        "ganancia": round(ganancia, 2),
        "margen": round(margen, 2),
        "roi": roi,
        "rentable": ganancia > 0
    }


def calcular_precio_objetivo(costo_compra, categoria,
                             tipo_publicacion, costo_envio=0,
                             otros_gastos=0, margen_deseado=0):

    comision = obtener_comision(
        categoria,
        tipo_publicacion
    ) / 100

    margen = margen_deseado / 100

    costos_base = (
        costo_compra
        + costo_envio
        + otros_gastos
    )

    divisor = 1 - comision - margen

    if divisor <= 0:
        return None

    tramos = TRAMOS_CARGO_FIJO

    for minimo, maximo, cargo_fijo in tramos:

        precio = (costos_base + cargo_fijo) / divisor

        precio = max(precio, minimo)

        precio = math.ceil(precio * 100) / 100

        if precio < maximo:
            return precio

    return None


if __name__ == "__main__":

    equilibrio = calcular_precio_objetivo(
        35000,
        "Informatica",
        "Clasica"
    )

    objetivo = calcular_precio_objetivo(
        35000,
        "Informatica",
        "Clasica",
        margen_deseado=20
    )

    print("Precio de equilibrio:", equilibrio)
    print("Precio objetivo:", objetivo)

from pricing import (
    calcular_rentabilidad,
    calcular_gastos_adicionales
)

from services.tarifas import calcular_cargos

from database import obtener_tarifa_envio


def evaluar_precio(
    precio_venta,
    costo_compra,
    categoria,
    tipo_publicacion,
    peso_facturable=None,
    reputacion="Verde",
    envio_manual=None,
    packaging=0,
    porcentaje_impuestos=0,
    porcentaje_publicidad=0,
    gastos_extra=0
):

    # 1. Calcular cargos de Mercado Libre

    cargos = calcular_cargos(
        precio_venta,
        categoria,
        tipo_publicacion
    )

    # 2. Calcular costo de envio

    if envio_manual is not None:

        costo_envio = envio_manual

    else:

        if peso_facturable is None:
            return None

        costo_envio = obtener_tarifa_envio(
            peso_facturable,
            precio_venta,
            reputacion
        )

        if costo_envio is None:
            return None

    # 3. Calcular gastos adicionales

    gastos = calcular_gastos_adicionales(
        precio_venta,
        packaging,
        porcentaje_impuestos,
        porcentaje_publicidad,
        gastos_extra
    )

    # 4. Calcular rentabilidad

    resultado = calcular_rentabilidad(
        precio_venta,
        costo_compra,
        cargos["cargos_totales"],
        costo_envio,
        gastos["total"]
    )

    resultado["detalle_cargos"] = cargos
    resultado["detalle_gastos"] = gastos

    return resultado
def buscar_precio_objetivo(
    precio_minimo,
    precio_maximo,
    margen_deseado,
    paso=100,
    **datos_producto
):

    if precio_minimo <= 0:
        raise ValueError("Precio minimo invalido")

    if precio_maximo < precio_minimo:
        raise ValueError("Rango de precios invalido")

    if paso <= 0:
        raise ValueError("El paso debe ser positivo")

    if not 0 <= margen_deseado < 100:
        raise ValueError("Margen deseado invalido")

    precio = precio_minimo

    while precio <= precio_maximo:

        resultado = evaluar_precio(
            precio_venta=precio,
            **datos_producto
        )

        if resultado is not None:

            if (
                resultado["ganancia"] >= 0
                and resultado["margen"] >= margen_deseado
            ):

                return resultado

        precio += paso

    return None
if __name__ == "__main__":

    resultado = buscar_precio_objetivo(
        precio_minimo=40000,
        precio_maximo=90000,
        margen_deseado=20,
        paso=100,
        costo_compra=25000,
        categoria="Sabanas",
        tipo_publicacion="Sin cuotas",
        envio_manual=8000,
        packaging=500,
        porcentaje_impuestos=3,
        porcentaje_publicidad=2,
        gastos_extra=200
    )

    if resultado is not None:

        print("Precio objetivo:", resultado["precio_venta"])
        print("Ganancia:", resultado["ganancia"])
        print("Margen:", resultado["margen"])
        print("ROI:", resultado["roi"])

    else:

        print("No se encontro un precio adecuado")

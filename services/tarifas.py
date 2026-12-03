from database import obtener_tarifa


# Cargos fijos de referencia, no oficiales.
TRAMOS_CARGO_FIJO = [
    (0.01, 15000, 1330),
    (15000, 24000, 2740),
    (24000, 33000, 3320),
    (33000, float("inf"), 0)
]


def obtener_comision(categoria, tipo_publicacion):

    tarifa = obtener_tarifa(categoria)

    if tipo_publicacion == "Sin cuotas":

        return tarifa["comision"]

    cuotas = {
        "3 cuotas": "cuota_3",
        "6 cuotas": "cuota_6",
        "9 cuotas": "cuota_9",
        "12 cuotas": "cuota_12"
    }

    if tipo_publicacion not in cuotas:
        raise ValueError("Tipo de publicacion invalido")

    adicional = tarifa[cuotas[tipo_publicacion]]

    if adicional is None:
        raise ValueError("Tarifa de financiacion no disponible")

    return tarifa["comision"] + float(adicional)


def obtener_cargo_fijo(precio_venta):

    if precio_venta < 0.01:
        raise ValueError("El precio minimo es 0.01")

    for minimo, maximo, cargo in TRAMOS_CARGO_FIJO:

        if minimo <= precio_venta < maximo:

            return cargo


def calcular_cargos(precio_venta, categoria,
                    tipo_publicacion):

    porcentaje = obtener_comision(
        categoria,
        tipo_publicacion
    )

    cargo_fijo = obtener_cargo_fijo(precio_venta)

    comision = precio_venta * porcentaje / 100

    cargos_totales = comision + cargo_fijo

    return {
        "porcentaje_comision": porcentaje,
        "comision": round(comision, 2),
        "cargo_fijo": cargo_fijo,
        "cargos_totales": round(cargos_totales, 2)
    }


if __name__ == "__main__":

    resultado = calcular_cargos(
        20000,
        "Sabanas",
        "Sin cuotas"
    )

    for clave, valor in resultado.items():

        print(f"{clave}: {valor}")

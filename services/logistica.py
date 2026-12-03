from database import obtener_tarifa_envio
import math


FACTOR_VOLUMETRICO = 6000


def calcular_peso_volumetrico(
    alto, ancho, largo,
    factor=FACTOR_VOLUMETRICO
):

    datos = [alto, ancho, largo, factor]

    if any(not math.isfinite(d) or d <= 0 for d in datos):
        raise ValueError(
            "Las dimensiones y el factor deben ser positivos"
        )

    volumen = alto * ancho * largo

    peso_volumetrico = volumen / factor

    return round(peso_volumetrico, 3)


def calcular_peso_facturable(
    peso_real, alto, ancho, largo
):

    if not math.isfinite(peso_real) or peso_real <= 0:
        raise ValueError("El peso debe ser positivo")

    peso_volumetrico = calcular_peso_volumetrico(
        alto,
        ancho,
        largo
    )

    peso_facturable = max(
        peso_real,
        peso_volumetrico
    )

    return {
        "peso_real": peso_real,
        "peso_volumetrico": peso_volumetrico,
        "peso_facturable": peso_facturable
    }

def calcular_costo_envio(
    peso_real,
    alto,
    ancho,
    largo,
    precio_venta,
    reputacion="Verde"
):

    resultado = calcular_peso_facturable(
        peso_real,
        alto,
        ancho,
        largo
    )

    peso_facturable = resultado["peso_facturable"]

    costo_envio = obtener_tarifa_envio(
        peso_facturable,
        precio_venta,
        reputacion
    )

    return {
        "peso_real": resultado["peso_real"],
        "peso_volumetrico": resultado["peso_volumetrico"],
        "peso_facturable": peso_facturable,
        "costo_envio": costo_envio,
        "tarifa_disponible": costo_envio is not None
    }

if __name__ == "__main__":

    resultado = calcular_costo_envio(
        peso_real=2,
        alto=20,
        ancho=40,
        largo=50,
        precio_venta=45000,
        reputacion="Verde"
    )

    for clave, valor in resultado.items():

        print(f"{clave}: {valor}")

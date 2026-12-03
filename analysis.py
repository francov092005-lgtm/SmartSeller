import math
from statistics import mean, median
from services.tarifas import calcular_cargos
from pricing import calcular_rentabilidad


def analizar_competencia(precio_venta, precios_competidores):

    if precio_venta <= 0:
        raise ValueError("El precio debe ser mayor a cero")

    if not precios_competidores:
        raise ValueError("No hay precios de competidores")

    if any(p <= 0 for p in precios_competidores):
        raise ValueError("Los precios deben ser positivos")

    minimo = min(precios_competidores)
    maximo = max(precios_competidores)
    promedio = mean(precios_competidores)
    mediana = median(precios_competidores)

    diferencia = (precio_venta - promedio) / promedio * 100

    if diferencia < -5:
        posicionamiento = "Barato"

    elif diferencia > 5:
        posicionamiento = "Caro"

    else:
        posicionamiento = "Competitivo"

    return {
        "cantidad_competidores": len(precios_competidores),
        "precio_minimo": minimo,
        "precio_maximo": maximo,
        "precio_promedio": round(promedio, 2),
        "precio_mediana": round(mediana, 2),
        "diferencia_porcentual": round(diferencia, 2),
        "posicionamiento": posicionamiento
    }


def generar_recomendacion(posicionamiento, ganancia):

    if ganancia <= 0:
        return "Revisar el precio: la venta no genera ganancias."

    elif posicionamiento == "Caro":
        return "Evaluar bajar el precio sin perder rentabilidad."

    elif posicionamiento == "Barato":
        return "Evaluar subir el precio para mejorar la ganancia."

    else:
        return "Mantener el precio: es competitivo y rentable."


def recomendar_precio(precio_promedio,
                      precio_equilibrio,
                      precio_objetivo,
                      costo_compra,
                      categoria,
                      tipo_publicacion,
                      costo_envio,
                      otros_gastos,
                      margen_deseado):

    limite_inferior = precio_promedio * 0.95
    limite_superior = precio_promedio * 1.05

    if precio_objetivo is None:
        return {
            "precio": None,
            "mensaje": "El margen deseado no es alcanzable."
        }

    precio = max(precio_objetivo, limite_inferior)

    precio = math.ceil(precio * 100) / 100

    if precio > limite_superior:

        if precio_equilibrio is not None and precio_equilibrio > limite_superior:
            mensaje = "Los costos son demasiado altos para competir sin perdidas."

        else:
            mensaje = "No se puede alcanzar el margen deseado dentro del rango competitivo."

        return {
            "precio": None,
            "mensaje": mensaje
        }

    cargos = calcular_cargos(
        precio,
        categoria,
        tipo_publicacion
    )

    resultado = calcular_rentabilidad(
        precio,
        costo_compra,
        cargos["cargos_totales"],
        costo_envio,
        otros_gastos
    )

    if resultado["ganancia"] < 0 or resultado["margen"] < margen_deseado:
        return {
            "precio": None,
            "mensaje": "Revisar los costos y los tramos del cargo fijo."
        }

    return {
        "precio": precio,
        "ganancia": resultado["ganancia"],
        "margen": resultado["margen"],
        "mensaje": "Precio competitivo y rentable."
    }

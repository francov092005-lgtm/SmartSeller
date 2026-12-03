from urllib.parse import quote


def generar_busqueda(nombre, marca=None, modelo=None):

    palabras = []

    for dato in [nombre, marca, modelo]:

        if dato and dato.strip():
            palabras.append(dato.strip())

    busqueda = " ".join(palabras)

    if not busqueda:
        raise ValueError("No hay datos del producto")

    busqueda = quote(busqueda.replace(" ", "-"))

    url = (
        "https://listado.mercadolibre.com.ar/"
        + busqueda
    )

    return url


if __name__ == "__main__":

    enlace = generar_busqueda(
        "Placa de video",
        "AMD",
        "RX 7600"
    )

    print(enlace)
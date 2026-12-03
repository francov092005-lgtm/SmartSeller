import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()


def conectar():
    conexion = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    return conexion


def registrar_producto(
    nombre,
    marca,
    modelo,
    categoria,
    costo_compra,
    stock,
    peso_kg=None,
    alto_cm=None,
    ancho_cm=None,
    largo_cm=None
):

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        cursor.execute(
            """
            INSERT INTO productos (
                nombre,
                marca,
                modelo,
                categoria,
                costo_compra,
                stock,
                peso_kg,
                alto_cm,
                ancho_cm,
                largo_cm
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
            RETURNING id_producto
            """,
            (
                nombre,
                marca,
                modelo,
                categoria,
                costo_compra,
                stock,
                peso_kg,
                alto_cm,
                ancho_cm,
                largo_cm
            )
        )

        id_producto = cursor.fetchone()[0]

        conexion.commit()

        return id_producto

    except Exception:

        conexion.rollback()

        raise

    finally:

        conexion.close()

def obtener_productos():

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        cursor.execute(
            """
            SELECT
                id_producto,
                nombre,
                marca,
                modelo,
                categoria,
                costo_compra,
                stock,
                peso_kg,
                alto_cm,
                ancho_cm,
                largo_cm

            FROM productos

            ORDER BY id_producto
            """
        )

        return cursor.fetchall()

    finally:

        conexion.close()


def registrar_competidor(id_producto, titulo, precio,
                         url=None, origen="Manual"):

    conexion = conectar()

    try:
        with conexion.cursor() as cursor:

            cursor.execute("""
                INSERT INTO competidores
                (id_producto, titulo, precio, url, origen)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_competidor;
            """, (id_producto, titulo, precio, url, origen))

            id_competidor = cursor.fetchone()[0]

        conexion.commit()

        return id_competidor

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()

def obtener_competidores(id_producto):

    conexion = conectar()

    try:
        with conexion.cursor() as cursor:

            cursor.execute("""
                SELECT id_competidor, titulo, precio,
                       url, origen, fecha_consulta
                FROM competidores
                WHERE id_producto = %s
                ORDER BY precio;
            """, (id_producto,))

            competidores = cursor.fetchall()

        return competidores

    finally:
        conexion.close()

def guardar_analisis(id_producto, rentabilidad,
                     competencia, recomendacion):

    conexion = conectar()

    try:
        with conexion.cursor() as cursor:

            cursor.execute("""
                INSERT INTO analisis (
                    id_producto,
                    precio_venta,
                    costo_compra,
                    cargos_venta,
                    costo_envio,
                    otros_gastos,
                    ganancia,
                    margen,
                    precio_promedio,
                    posicionamiento,
                    recomendacion
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
                RETURNING id_analisis;
            """, (
                id_producto,
                rentabilidad["precio_venta"],
                rentabilidad["costo_compra"],
                rentabilidad["cargos_venta"],
                rentabilidad["costo_envio"],
                rentabilidad["otros_gastos"],
                rentabilidad["ganancia"],
                rentabilidad["margen"],
                competencia["precio_promedio"],
                competencia["posicionamiento"],
                recomendacion
            ))

            id_analisis = cursor.fetchone()[0]

        conexion.commit()

        return id_analisis

    except Exception:
        conexion.rollback()
        raise

    finally:
        conexion.close()

def obtener_historial(id_producto):

    conexion = conectar()

    try:
        with conexion.cursor() as cursor:

            cursor.execute("""
                SELECT fecha_analisis, precio_venta,
                       ganancia, margen, precio_promedio,
                       posicionamiento, recomendacion
                FROM analisis
                WHERE id_producto = %s
                ORDER BY fecha_analisis DESC;
            """, (id_producto,))

            historial = cursor.fetchall()

        return historial

    finally:
        conexion.close()

if __name__ == "__main__":

    productos = obtener_productos()

    if productos:

        id_producto = productos[0][0]

        print("Producto seleccionado:", productos[0][1])

        id_competidor = registrar_competidor(
            id_producto,
            "Competidor de prueba",
            49000
        )

        print("Competidor registrado:", id_competidor)

        print("Competidores:")

        for competidor in obtener_competidores(id_producto):
            print(competidor)

    else:
        print("No hay productos registrados")
def registrar_competidores_masivos(id_producto, precios):

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        datos = [
            (
                id_producto,
                f"Competidor {i + 1}",
                precio,
                "Carga masiva"
            )
            for i, precio in enumerate(precios)
        ]

        cursor.executemany(
            """
            INSERT INTO competidores
            (id_producto, titulo, precio, origen)
            VALUES (%s, %s, %s, %s)
            """,
            datos
        )

        conexion.commit()

        return len(datos)

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()
def actualizar_competidor(id_competidor, id_producto, nuevo_precio):

    if not 0 < nuevo_precio < float("inf"):
        raise ValueError("El precio debe ser positivo y finito")

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        cursor.execute(
            """
            UPDATE competidores
            SET precio = %s,
                fecha_consulta = CURRENT_TIMESTAMP
            WHERE id_competidor = %s
            AND id_producto = %s
            """,
            (nuevo_precio, id_competidor, id_producto)
        )

        filas = cursor.rowcount

        conexion.commit()

        return filas > 0

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()
def eliminar_competidor(id_competidor, id_producto):

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        cursor.execute(
            """
            DELETE FROM competidores
            WHERE id_competidor = %s
            AND id_producto = %s
            """,
            (id_competidor, id_producto)
        )

        filas = cursor.rowcount

        conexion.commit()

        return filas > 0

    except Exception:

        conexion.rollback()
        raise

    finally:

        conexion.close()
def obtener_categorias():

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        cursor.execute(
            """
            SELECT categoria
            FROM tarifas_ml
            ORDER BY categoria
            """
        )

        return [fila[0] for fila in cursor.fetchall()]

    finally:

        conexion.close()


def obtener_tarifa(categoria):

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        cursor.execute(
            """
            SELECT comision,
                   cuota_3,
                   cuota_6,
                   cuota_9,
                   cuota_12,
                   fuente,
                   fecha_relevamiento,
                   verificada
            FROM tarifas_ml
            WHERE categoria = %s
            """,
            (categoria,)
        )

        fila = cursor.fetchone()

        if fila is None:
            raise ValueError("Categoria no encontrada")

        return {
            "comision": float(fila[0]),
            "cuota_3": fila[1],
            "cuota_6": fila[2],
            "cuota_9": fila[3],
            "cuota_12": fila[4],
            "fuente": fila[5],
            "fecha_relevamiento": fila[6],
            "verificada": fila[7]
        }

    finally:

        conexion.close()
def obtener_tarifa_envio(
    peso_facturable,
    precio_venta,
    reputacion
):

    conexion = conectar()

    try:

        cursor = conexion.cursor()

        cursor.execute(
            """
            SELECT costo_envio
            FROM tarifas_envio

            WHERE peso_min < %s
            AND peso_max >= %s

            AND precio_min <= %s
            AND precio_max > %s

            AND reputacion = %s
            """,
            (
                peso_facturable,
                peso_facturable,
                precio_venta,
                precio_venta,
                reputacion
            )
        )

        fila = cursor.fetchone()

        if fila is None:
            return None

        return float(fila[0])

    finally:

        conexion.close()

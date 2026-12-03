from pathlib import Path
import streamlit as st
from optimizer import buscar_precio_objetivo
import pandas as pd
import plotly.express as px
from services.mercadolibre import generar_busqueda
from services.logistica import (
    calcular_peso_facturable,
    calcular_costo_envio
)

from database import (
    registrar_producto,
    obtener_productos,
    registrar_competidor,
    obtener_competidores,
    guardar_analisis,
    obtener_historial,
    registrar_competidores_masivos,
    actualizar_competidor,
    eliminar_competidor
)

from pricing import (
    calcular_rentabilidad,
    calcular_precio_objetivo,
    calcular_gastos_adicionales
)

from services.tarifas import calcular_cargos
from database import obtener_categorias, obtener_tarifa

from analysis import (
    analizar_competencia,
    generar_recomendacion,
    recomendar_precio
)


st.set_page_config(
    page_title="SmartSeller",
    page_icon="📊",
    layout="wide"
)


def moneda(valor):
    return f"${valor:,.2f}".translate(str.maketrans(",.", ".,"))


css = Path(__file__).parent / "assets" / "styles.css"
if css.exists():
    st.markdown(f"<style>{css.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

st.sidebar.markdown("""
<div class="brand"><span class="brand-icon">S</span><div><strong>SmartSeller</strong><small>INTELIGENCIA COMERCIAL</small></div></div>
""", unsafe_allow_html=True)
menu = st.sidebar.radio(
    "Navegación", ["Analizar producto", "Registrar producto", "Historial"],
    format_func=lambda x: {"Analizar producto": "▦  Panel de análisis", "Registrar producto": "＋  Registrar producto", "Historial": "◷  Historial"}[x]
)
st.sidebar.divider()
st.sidebar.caption("MERCADO LIBRE · ARGENTINA")
st.sidebar.caption("Blanquería | MVP · Tarifas estimadas")
st.markdown("""
<div class="hero"><div class="eyebrow">SMARTSELLER / PANEL COMERCIAL</div><h1>Decisiones con datos.</h1><p>Precios, rentabilidad y competencia en un solo lugar.</p></div>
""", unsafe_allow_html=True)


# =====================================
# REGISTRAR PRODUCTO
# =====================================

if menu == "Registrar producto":

    st.header("Registrar nuevo producto")
    st.caption("Completá los datos comerciales y las medidas del paquete.")

    with st.form("form_producto"):

        nombre = st.text_input("Nombre")
        a, b = st.columns(2)
        marca = a.text_input("Marca")
        modelo = b.text_input("Modelo")
        categoria = st.selectbox("Categoría", obtener_categorias())

        costo = st.number_input(
            "Costo de compra",
            min_value=0.0,
            step=100.0
        )

        stock = st.number_input(
            "Stock disponible",
            min_value=0,
            step=1
        )
        st.subheader("Datos logísticos")

        col1, col2 = st.columns(2)

        with col1:

            peso_kg = st.number_input(
                "Peso del paquete (kg)",
                min_value=0.0,
                step=0.1
            )

            alto_cm = st.number_input(
                "Alto (cm)",
                min_value=0.0,
                step=1.0
            )

        with col2:

            ancho_cm = st.number_input(
                "Ancho (cm)",
                min_value=0.0,
                step=1.0
            )

            largo_cm = st.number_input(
                "Largo (cm)",
                min_value=0.0,
                step=1.0
            )

        st.caption(
            "Ingresá las dimensiones del producto embalado. "
            "Dejá en cero los datos que no conozcas."
        )

        guardar = st.form_submit_button(
            "Registrar producto", type="primary", use_container_width=True
        )

        if guardar:

            if not nombre.strip():
                st.warning("Ingresá un nombre")

            else:

                try:

                    id_producto = registrar_producto(
                        nombre,
                        marca,
                        modelo,
                        categoria,
                        costo,
                        stock,
                        peso_kg or None,
                        alto_cm or None,
                        ancho_cm or None,
                        largo_cm or None
                    )

                    st.success(
                        f"Producto registrado. ID: {id_producto}"
                    )

                except Exception as error:
                    st.error(str(error))


# =====================================
# ANALIZAR PRODUCTO
# =====================================

elif menu == "Analizar producto":

    st.header("Panel de rentabilidad")
    st.caption("Seleccioná un producto y configurá los costos de tu venta.")

    productos = obtener_productos()

    if not productos:

        st.warning("Primero registrá un producto")
        st.stop()

    opciones = {
        f"{p[1]} - ID {p[0]}": p
        for p in productos
    }

    seleccionado = st.selectbox(
        "Seleccionar producto",
        list(opciones.keys())
    )

    producto = opciones[seleccionado]

    id_producto = producto[0]
    costo_compra = float(producto[5])
    peso_kg = float(producto[7] or 0)
    alto_cm = float(producto[8] or 0)
    ancho_cm = float(producto[9] or 0)
    largo_cm = float(producto[10] or 0)

    with st.expander("Información logística"):

        if all(
            dato > 0
            for dato in [
                peso_kg,
                alto_cm,
                ancho_cm,
                largo_cm
            ]
        ):

            logistica = calcular_peso_facturable(
                peso_kg,
                alto_cm,
                ancho_cm,
                largo_cm
            )

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Peso real",
                f'{logistica["peso_real"]:.2f} kg'
            )

            c2.metric(
                "Peso volumétrico",
                f'{logistica["peso_volumetrico"]:.2f} kg'
            )

            c3.metric(
                "Peso facturable estimado",
                f'{logistica["peso_facturable"]:.2f} kg'
            )

            st.write(
                f"Dimensiones: {alto_cm} x "
                f"{ancho_cm} x {largo_cm} cm"
            )

        else:

            st.warning(
                "El producto no tiene todos "
                "los datos logísticos registrados."
            )


    st.divider()

    with st.expander("01 · Configurar precio y costos", expanded=True):
        col1, col2 = st.columns(2)

        with col1:

            precio_venta = st.number_input(
                "Precio de venta",
                min_value=1.0,
                value=max(costo_compra * 1.5, 1.0),
                step=100.0,
                key=f"venta_{id_producto}"
            )

            st.metric(
                "Costo de compra",
                moneda(costo_compra)
            )

            categorias = obtener_categorias()
            if not categorias:
                st.error("No hay tarifas cargadas en PostgreSQL.")
                st.stop()

            categoria_guardada = producto[4]

            if categoria_guardada not in categorias:

                categoria_guardada = categorias[0]

                st.warning(
                    "Selecciona la categoria correcta "
                    "para este producto."
                )

            categoria = st.selectbox(
                "Categoría",
                categorias,
                index=categorias.index(categoria_guardada),
                key=f"categoria_{id_producto}"
            )

            tarifa = obtener_tarifa(categoria)
            modalidades = ["Sin cuotas"]

            for cantidad in [3, 6, 9, 12]:
                if tarifa[f"cuota_{cantidad}"] is not None:
                    modalidades.append(f"{cantidad} cuotas")

            tipo_publicacion = st.selectbox(
                "Tipo de publicación", modalidades,
                key=f"modalidad_{id_producto}_{categoria}"
            )

            st.caption(f'Comisión base: {tarifa["comision"]}%')
            st.caption(f'Fuente: {tarifa["fuente"]}')

            if not tarifa["verificada"]:
                st.warning("Tarifa de referencia no verificada.")

        with col2:

            st.subheader("Configuración de envío")

            modo_envio = st.radio(
                "Método de cálculo de envío",
                [
                    "Automático estimado",
                    "Manual personalizado"
                ]
            )

            reputacion = st.selectbox(
                "Reputación del vendedor",
                ["Verde", "Otra o sin reputación"]
            )

            costo_estimado = None

            if modo_envio == "Automático estimado":

                if all(
                    dato > 0
                    for dato in [
                        peso_kg,
                        alto_cm,
                        ancho_cm,
                        largo_cm
                    ]
                ):

                    resultado_envio = calcular_costo_envio(
                        peso_kg,
                        alto_cm,
                        ancho_cm,
                        largo_cm,
                        precio_venta,
                        reputacion
                    )

                    costo_estimado = resultado_envio[
                        "costo_envio"
                    ]

                if costo_estimado is not None:

                    st.metric(
                        "Envío estimado",
                        moneda(costo_estimado)
                    )

                    st.caption(
                        "Tarifa logística de referencia."
                    )

                else:

                    st.warning(
                        "No hay una tarifa disponible "
                        "para estas condiciones."
                    )

            if costo_estimado is None:

                costo_envio = st.number_input(
                    "Costo de envío manual",
                    min_value=0.0,
                    step=100.0,
                    key=f"envio_{id_producto}_{precio_venta}"
                )

                confirmar_envio = st.checkbox(
                    "Confirmar costo de envío ingresado",
                    key=f"confirmar_envio_{id_producto}_{precio_venta}"
                )

            else:

                costo_envio = costo_estimado

                confirmar_envio = True

            with st.expander("Gastos adicionales", expanded=False):
                st.subheader("Gastos adicionales")

                packaging = st.number_input(
                    "Costo de packaging",
                    min_value=0.0,
                    step=100.0
                )

                porcentaje_impuestos = st.number_input(
                    "Impuestos estimados (%)",
                    min_value=0.0,
                    max_value=100.0,
                    step=0.5
                )

                porcentaje_publicidad = st.number_input(
                    "Publicidad (%)",
                    min_value=0.0,
                    max_value=100.0,
                    step=0.5
                )

                gastos_extra = st.number_input(
                    "Otros gastos",
                    min_value=0.0,
                    step=100.0
                )

            gastos_adicionales = calcular_gastos_adicionales(
                precio_venta,
                packaging,
                porcentaje_impuestos,
                porcentaje_publicidad,
                gastos_extra
            )

            otros_gastos = gastos_adicionales["total"]

            st.metric(
                "Total de gastos adicionales",
                moneda(otros_gastos)
            )

    if not confirmar_envio:

        st.info("Confirmá el costo de envío para continuar.")

        st.stop()

    st.divider()

    st.subheader("02 · Cargos de Mercado Libre")

    modo_calculo = st.radio(
        "Metodo de calculo",
        [
            "Automatico simulado",
            "Manual personalizado"
        ]
    )

    if modo_calculo == "Automatico simulado":

        resultado_cargos = calcular_cargos(
            precio_venta,
            categoria,
            tipo_publicacion
        )

        cargos_venta = resultado_cargos["cargos_totales"]

        st.metric(
            "Cargo fijo estimado",
            moneda(resultado_cargos["cargo_fijo"])
        )

        st.metric(
            "Comision estimada",
            f'{resultado_cargos["porcentaje_comision"]}%'
        )

        st.caption(
            "Tarifas de referencia. Los costos reales "
            "pueden variar según la publicación y la logística."
        )

    else:

        st.link_button(
            "Consultar simulador oficial",
            "https://www.mercadolibre.com.ar/simulador-de-costos"
        )

        cargos_venta = st.number_input(
            "Cargos totales por venta",
            min_value=0.0,
            step=100.0,
            key=f"cargo_manual_{id_producto}_{precio_venta}"
        )

        st.info(
            "Ingresa los cargos correspondientes "
            "al precio de venta actual. No incluyas "
            "el envio ni otros gastos ya ingresados."
        )

    peso_facturable = None

    if all(
        dato > 0
        for dato in [
            peso_kg,
            alto_cm,
            ancho_cm,
            largo_cm
        ]
    ):

        datos_logisticos = calcular_peso_facturable(
            peso_kg,
            alto_cm,
            ancho_cm,
            largo_cm
        )

        peso_facturable = datos_logisticos[
            "peso_facturable"
        ]

    datos_optimizacion = {
        "costo_compra": costo_compra,
        "categoria": categoria,
        "tipo_publicacion": tipo_publicacion,
        "peso_facturable": peso_facturable,
        "reputacion": reputacion,
        "envio_manual": (
            costo_envio
            if costo_estimado is None
            else None
        ),
        "packaging": packaging,
        "porcentaje_impuestos": porcentaje_impuestos,
        "porcentaje_publicidad": porcentaje_publicidad,
        "gastos_extra": gastos_extra
    }
    rentabilidad = calcular_rentabilidad(
        precio_venta,
        costo_compra,
        cargos_venta,
        costo_envio,
        otros_gastos
    )

    st.divider()

    with st.expander("Desglose de gastos adicionales"):

        st.write(
            "Packaging:",
            moneda(gastos_adicionales["packaging"])
        )

        st.write(
            "Impuestos estimados:",
            moneda(gastos_adicionales["impuestos"])
        )

        st.write(
            "Publicidad:",
            moneda(gastos_adicionales["publicidad"])
        )

        st.write(
            "Otros gastos:",
            moneda(gastos_adicionales["otros_gastos"])
        )

        st.metric(
            "Total de gastos adicionales",
            moneda(otros_gastos)
        )

    st.subheader("03 · Resumen financiero")

    c1, c2, c3, c4, c5 = st.columns(5)

    c1.metric(
        "Costo total",
        moneda(rentabilidad["costo_total"])
    )

    c2.metric(
        "Cargos de venta",
        moneda(cargos_venta)
    )

    c3.metric(
        "Ganancia estimada",
        moneda(rentabilidad["ganancia"])
    )

    c4.metric(
        "Margen",
        f'{rentabilidad["margen"]:.2f}%'
    )
    c5.metric(
        "ROI",
        f'{rentabilidad["roi"]:.2f}%'
        if rentabilidad["roi"] is not None
        else "No disponible",
        help="Ganancia respecto al costo de compra"
    )

    if rentabilidad["roi"] is not None:

        if rentabilidad["roi"] > 0:

            st.caption(
                f'Por cada $100 invertidos en mercadería, '
                f'obtenés ${rentabilidad["roi"]:.2f} '
                f'de ganancia estimada.'
            )

        elif rentabilidad["roi"] < 0:

            st.caption(
                f'Por cada $100 invertidos en mercadería, '
                f'perdés ${abs(rentabilidad["roi"]):.2f}.'
            )

        else:

            st.caption(
                "Recuperás los costos, "
                "pero no obtenés ganancias."
            )
    if rentabilidad["ganancia"] <= 0:
        st.error("El precio actual no genera ganancias")

    else:
        st.success("El precio genera ganancias")

    st.divider()
    precio_equilibrio = None
    precio_objetivo = None

    if modo_calculo == "Manual personalizado":

        st.info(
            "El precio objetivo requiere el "
            "calculo automatico de comisiones."
        )

    else:

        st.subheader("04 · Precio objetivo")

        margen_deseado = st.slider(
            "Margen de ganancia deseado (%)",
            min_value=0,
            max_value=50,
            value=20,
            step=1
        )

        precio_minimo = max(1, costo_compra)

        precio_maximo = max(
            precio_venta * 3,
            costo_compra * 5,
            50000
        )

        resultado_equilibrio = buscar_precio_objetivo(
            precio_minimo=precio_minimo,
            precio_maximo=precio_maximo,
            margen_deseado=0,
            paso=100,
            **datos_optimizacion
        )

        resultado_objetivo = buscar_precio_objetivo(
            precio_minimo=precio_minimo,
            precio_maximo=precio_maximo,
            margen_deseado=margen_deseado,
            paso=100,
            **datos_optimizacion
        )

        if resultado_equilibrio is not None:

            precio_equilibrio = resultado_equilibrio[
                "precio_venta"
            ]

        if resultado_objetivo is not None:

            precio_objetivo = resultado_objetivo[
                "precio_venta"
            ]

        c1, c2 = st.columns(2)

        c1.metric(
            "Precio minimo sin perdidas",
            moneda(precio_equilibrio)
            if precio_equilibrio is not None
            else "No disponible"
        )

        c2.metric(
            "Precio objetivo",
            moneda(precio_objetivo)
            if precio_objetivo is not None
            else "No disponible"
        )

        if resultado_objetivo is not None:

            st.write(
                "Ganancia estimada:",
                moneda(resultado_objetivo["ganancia"])
            )

            st.write(
                "Margen alcanzado:",
                f'{resultado_objetivo["margen"]:.2f}%'
            )

        else:

            st.warning(
                "No se encontro un precio que alcance "
                "el margen deseado con las tarifas "
                "y el rango de busqueda disponibles."
            )

        st.caption(
            "Precios aproximados calculados "
            "en incrementos de $100."
        )

        if datos_optimizacion["envio_manual"] is not None:

            st.caption(
                "El costo de envio manual se mantiene "
                "constante durante la busqueda."
            )



    # =====================================
    # COMPETIDORES
    # =====================================

    st.divider()

    st.subheader("05 · Competidores")
    enlace_ml = generar_busqueda(
        producto[1],
        producto[2],
        producto[3]
    )

    st.link_button(
        "Buscar competidores en Mercado Libre",
        enlace_ml,
        use_container_width=True
    )

    st.caption(
        "Consultá publicaciones similares "
        "para comparar sus precios."
    )

    with st.expander("Carga masiva de competidores"):

        with st.form("form_carga_masiva"):

            texto_precios = st.text_area(
                "Ingresá un precio por línea",
                placeholder="45000\n49000\n51000",
                height=180
            )

            cargar = st.form_submit_button(
                "Guardar competidores"
            )

            if cargar:

                try:

                    precios_masivos = []

                    for linea in texto_precios.splitlines():

                        linea = linea.strip()

                        if linea:

                            precio = float(
                                linea.replace(",", ".")
                            )

                            if not 0 < precio < float("inf"):
                                raise ValueError(
                                    "Los precios deben ser positivos y finitos"
                                )

                            precios_masivos.append(precio)

                    if not precios_masivos:

                        st.warning(
                            "Ingresá al menos un precio"
                        )

                    else:

                        cantidad = registrar_competidores_masivos(
                            id_producto,
                            precios_masivos
                        )

                        st.success(
                            f"Se guardaron {cantidad} competidores"
                        )

                except ValueError:

                    st.error(
                        "Ingresá precios válidos, sin símbolos "
                        "de moneda ni separadores de miles"
                    )

                except Exception as error:

                    st.error(str(error))


    with st.expander("Agregar competidor manualmente"):

        with st.form("form_competidor"):

            titulo = st.text_input(
                "Título de la publicación"
            )

            precio_competidor = st.number_input(
                "Precio del competidor",
                min_value=1.0,
                step=100.0
            )

            url = st.text_input(
                "Enlace de Mercado Libre (opcional)"
            )

            agregar = st.form_submit_button(
                "Agregar competidor"
            )

            if agregar:

                if not titulo.strip():
                    st.warning("Ingresá un título")

                else:

                    try:

                        registrar_competidor(
                            id_producto,
                            titulo,
                            precio_competidor,
                            url or None,
                            "Manual"
                        )

                        st.success("Competidor registrado")

                    except Exception as error:
                        st.error(str(error))

    competidores = obtener_competidores(id_producto)

    if not competidores:

        st.info(
            "Agregá competidores para analizar "
            "tu posicionamiento en el mercado."
        )

        st.stop()

    df = pd.DataFrame(
        competidores,
        columns=[
            "ID",
            "Título",
            "Precio",
            "URL",
            "Origen",
            "Fecha"
        ]
    )

    df["Precio"] = df["Precio"].astype(float)

    st.dataframe(
        df[["Título", "Precio", "Origen", "URL"]],
        use_container_width=True,
        hide_index=True
    )
    with st.expander("Editar o eliminar competidores"):

        opciones_competidores = {
            f'{fila["Título"]} - ID {fila["ID"]}': fila
            for _, fila in df.iterrows()
        }

        seleccionado_competidor = st.selectbox(
            "Seleccionar competidor",
            list(opciones_competidores.keys()),
            key=f"gestionar_{id_producto}"
        )

        competidor = opciones_competidores[
            seleccionado_competidor
        ]

        id_competidor = int(competidor["ID"])

        nuevo_precio = st.number_input(
            "Nuevo precio",
            min_value=0.01,
            value=float(competidor["Precio"]),
            step=100.0,
            key=f"editar_precio_{id_competidor}"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Actualizar precio"):

                try:

                    actualizado = actualizar_competidor(
                        id_competidor,
                        id_producto,
                        nuevo_precio
                    )

                    if actualizado:
                        st.rerun()

                    else:
                        st.warning("No se encontro el competidor")

                except Exception as error:

                    st.error(str(error))

        with col2:

            confirmar = st.checkbox(
                "Confirmar eliminacion",
                key=f"confirmar_{id_competidor}"
            )

            if st.button(
                "Eliminar competidor",
                disabled=not confirmar
            ):

                try:

                    eliminado = eliminar_competidor(
                        id_competidor,
                        id_producto
                    )

                    if eliminado:
                        st.rerun()

                    else:
                        st.warning("No se encontro el competidor")

                except Exception as error:

                    st.error(str(error))
    precios = df["Precio"].tolist()

    competencia = analizar_competencia(
        precio_venta,
        precios
    )

    # =====================================
    # ANÁLISIS DEL MERCADO
    # =====================================

    st.subheader("06 · Posicionamiento en el mercado")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Precio mínimo",
        moneda(competencia["precio_minimo"])
    )

    c2.metric(
        "Precio promedio",
        moneda(competencia["precio_promedio"])
    )

    c3.metric(
        "Precio máximo",
        moneda(competencia["precio_maximo"])
    )

    c4.metric(
        "Posicionamiento",
        competencia["posicionamiento"]
    )

    st.write(
        "Cantidad de competidores:",
        competencia["cantidad_competidores"]
    )

    st.write(
        "Diferencia respecto al promedio:",
        f'{competencia["diferencia_porcentual"]:.2f}%'
    )

    # =====================================
    # GRÁFICO
    # =====================================

    df_grafico = pd.DataFrame({
        "Publicación": [
            f"Competidor {i + 1}"
            for i in range(len(precios))
        ] + ["Tu precio"],

        "Precio": precios + [precio_venta],

        "Tipo": (
            ["Competencia"] * len(precios)
            + ["Mi producto"]
        )
    })

    fig = px.bar(
        df_grafico,
        x="Publicación",
        y="Precio",
        color="Tipo",
        title="Comparación de precios",
        color_discrete_map={
            "Competencia": "#94a3b8",
            "Mi producto": "#0d9488"
        }
    )

    fig.add_hline(
        y=competencia["precio_promedio"],
        line_dash="dash",
        annotation_text="Promedio del mercado"
    )

    fig.update_layout(template="plotly_white", height=380, margin=dict(l=15, r=15, t=55, b=20), legend_title_text="", xaxis_title="", yaxis_title="Precio (ARS)", font=dict(color="#334155"))
    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # =====================================
    # RECOMENDACIÓN
    # =====================================

    recomendacion = generar_recomendacion(
        competencia["posicionamiento"],
        rentabilidad["ganancia"]
    )
    st.divider()
    if modo_calculo == "Automatico simulado":

        st.subheader("07 · Precio recomendado")

        promedio = competencia["precio_promedio"]

        limite_inferior = promedio * 0.95

        limite_superior = promedio * 1.05

        sugerencia = buscar_precio_objetivo(
            precio_minimo=limite_inferior,
            precio_maximo=limite_superior,
            margen_deseado=margen_deseado,
            paso=100,
            **datos_optimizacion
        )

        if sugerencia is not None:

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Precio recomendado",
                moneda(sugerencia["precio_venta"])
            )

            c2.metric(
                "Ganancia estimada",
                moneda(sugerencia["ganancia"])
            )

            c3.metric(
                "Margen estimado",
                f'{sugerencia["margen"]:.2f}%'
            )

            c4.metric(
                "ROI estimado",
                f'{sugerencia["roi"]:.2f}%'
                if sugerencia["roi"] is not None
                else "No disponible"
            )

            st.success(
                "Se encontro un precio competitivo "
                "que alcanza el margen deseado."
            )

        else:

            st.warning(
                "No se encontro un precio competitivo "
                "que alcance el margen deseado con "
                "las tarifas disponibles."
            )

        st.caption(
            "Rango competitivo: "
            f"{moneda(limite_inferior)} a "
            f"{moneda(limite_superior)}"
        )

        if datos_optimizacion["envio_manual"] is not None:

            st.caption(
                "El costo de envio manual se mantiene "
                "constante durante la busqueda."
            )

    st.subheader("Recomendación automática")

    if rentabilidad["ganancia"] <= 0:
        st.error(recomendacion)

    elif competencia["posicionamiento"] == "Caro":
        st.warning(recomendacion)

    else:
        st.success(recomendacion)

    if st.button("Guardar análisis", type="primary", use_container_width=True):

        try:

            id_analisis = guardar_analisis(
                id_producto,
                rentabilidad,
                competencia,
                recomendacion
            )

            st.success(
                f"Análisis guardado. ID: {id_analisis}"
            )

        except Exception as error:
            st.error(str(error))


# =====================================
# HISTORIAL
# =====================================

elif menu == "Historial":

    st.header("Historial de análisis")

    productos = obtener_productos()

    if not productos:
        st.warning("No hay productos registrados")
        st.stop()

    opciones = {
        f"{p[1]} - ID {p[0]}": p
        for p in productos
    }

    seleccionado = st.selectbox(
        "Seleccionar producto",
        list(opciones.keys())
    )

    id_producto = opciones[seleccionado][0]

    historial = obtener_historial(id_producto)

    if not historial:

        st.info("Todavía no hay análisis guardados")

    else:

        df = pd.DataFrame(
            historial,
            columns=[
                "Fecha",
                "Precio de venta",
                "Ganancia",
                "Margen (%)",
                "Promedio del mercado",
                "Posicionamiento",
                "Recomendación"
            ]
        )

        a, b, c = st.columns(3)
        a.metric("Análisis guardados", len(df))
        b.metric("Último precio", moneda(float(df.iloc[0]["Precio de venta"])))
        c.metric("Última ganancia", moneda(float(df.iloc[0]["Ganancia"])))
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
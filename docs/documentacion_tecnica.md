# Documentación técnica

## Objetivo y alcance
Centralizar la evaluación de precios y rentabilidad para vendedores de blanquería en Mercado Libre Argentina. MVP académico con datos de competencia ingresados manualmente y tarifas configurables de referencia.

## Arquitectura
Streamlit presenta la interfaz; Python contiene las reglas de negocio; PostgreSQL almacena productos, competidores, tarifas e historial. psycopg2 permite el acceso a datos, pandas organiza tablas y Plotly genera gráficos.

| Módulo | Responsabilidad |
|---|---|
| app.py | Interfaz y coordinación |
| database.py | Persistencia y consultas parametrizadas |
| pricing.py | Rentabilidad y gastos |
| analysis.py | Comparación de precios |
| optimizer.py | Evaluación y búsqueda de precios |
| services/tarifas.py | Comisiones y cargos fijos |
| services/logistica.py | Peso facturable y envío |
| services/mercadolibre.py | Generación de enlaces de búsqueda |
| sql/schema.sql | Esquema de base de datos |

## Modelo de datos
- productos: identificación, categoría, costo, stock y dimensiones.
- competidores: precios y publicaciones asociados a un producto.
- analisis: resultados históricos asociados a un producto.
- tarifas_ml: comisiones por categoría y financiación.
- tarifas_envio: costos por tramos de peso, precio y reputación.

## Reglas de negocio
Costo total = compra + cargos + envío + gastos adicionales.
Ganancia = precio de venta - costo total.
Margen = ganancia / precio de venta × 100.
ROI sobre mercadería = ganancia / costo de compra × 100 (no definido si el costo es cero).
El posicionamiento competitivo utiliza una banda de ±5% del promedio de competidores. El optimizador evalúa precios en incrementos configurables, normalmente $100, y busca el primero que alcanza el margen solicitado. Si falta una tarifa de envío automática, no debe suponerse que el envío es gratuito.

## Seguridad y limitaciones
Credenciales mediante variables de entorno; consultas parametrizadas. Las tarifas son estimaciones y no representan una integración oficial. La carga de competidores es manual. El envío manual se considera constante durante la búsqueda. El cálculo de impuestos no sustituye una liquidación fiscal. El rendimiento y la integración requieren pruebas locales.

# Casos de prueba - SmartSeller

## 1. Objetivo

Verificar el correcto funcionamiento de las funciones
de rentabilidad, análisis de competencia y optimización
de precios mediante pruebas automatizadas.

## 2. Pruebas unitarias

Herramienta utilizada: pytest.

Fecha de ejecución: 02/12/2026.

| Caso | Resultado esperado | Estado |
|---|---|---|
| Ganancia, margen y ROI | 5000; 11,11%; 20% | Aprobado |
| Venta con pérdida | rentable = False | Aprobado |
| Precio cero | ValueError | Aprobado |
| Costo negativo | ValueError | Aprobado |
| Gastos adicionales | 3200 | Aprobado |
| Compra sin costo | ROI no definido | Aprobado |
| Precio competitivo | Competitivo | Aprobado |
| Precio superior al mercado | Caro | Aprobado |
| Precio inferior al mercado | Barato | Aprobado |
| Sin competidores | ValueError | Aprobado |
| Precio objetivo | 55300 | Aprobado |
| Margen inalcanzable | None | Aprobado |
| Envío sin tarifa | None | Aprobado |
| Paso inválido | ValueError | Aprobado |

## 3. Resultados de las pruebas automatizadas

| Módulo | Pruebas | Aprobadas | Fallidas |
|---|---:|---:|---:|
| pricing.py | 6 | 6 | 0 |
| analysis.py | 4 | 4 | 0 |
| optimizer.py | 4 | 4 | 0 |
| **Total** | **14** | **14** | **0** |

Porcentaje de éxito: 100%.

## 4. Pruebas manuales de integración

| Caso | Resultado esperado | Estado |
|---|---|---|
| Registrar producto | Persistencia en PostgreSQL | Pendiente |
| Analizar rentabilidad | Cálculo correcto de costos y ganancias | Pendiente |
| Cargar competidores | Gráfico y posicionamiento correctos | Pendiente |
| Precio recomendado | Precio competitivo y rentable | Pendiente |
| Guardar análisis | Registro en la base de datos | Pendiente |
| Consultar historial | Visualización de análisis guardados | Pendiente |
| Envío automático | Cálculo según tarifas disponibles | Pendiente |
| Envío sin tarifa | Solicitud de ingreso manual | Pendiente |

## 5. Ejecución de las pruebas

Desde la carpeta principal del proyecto, ejecutar:

```powershell
python -m pytest -v
```

## 6. Conclusión

Las 14 pruebas unitarias fueron superadas correctamente,
alcanzando un porcentaje de éxito del 100%.

Los resultados permiten comprobar el funcionamiento
de las principales reglas de negocio de SmartSeller,
incluyendo los cálculos de rentabilidad, el análisis
de competencia y la optimización de precios.

Las pruebas de integración se encuentran pendientes
de la comprobación final del sistema.

Las tarifas utilizadas son estimaciones de referencia
y no representan una validación oficial de los costos
reales de Mercado Libre.

# SmartSeller

aplicación para analizar precios y rentabilidad de productos de blanquería en Mercado Libre Argentina.

## Funcionalidades
- Registro de productos y competidores en PostgreSQL.
- Estimación de comisiones, cargos, envío y gastos adicionales.
- Cálculo de ganancia, margen y ROI sobre mercadería.
- Comparación de precios, gráficos y búsqueda de precio objetivo y recomendado.
- Historial de análisis.

## Instalación (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Crear la base `SmartSeller` en PostgreSQL, ejecutar `sql/schema.sql` y cargar las tarifas de referencia necesarias. Completar `.env` localmente con las credenciales propias. No publicar ese archivo.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Documentación
- [Documentación técnica](docs/documentacion_tecnica.md)
- [Manual de usuario](docs/manual_usuario.md)
- [Casos de prueba](docs/casos_de_prueba.md)

## Limitaciones
Los competidores se cargan manualmente; no existe integración autorizada con la API de Mercado Libre por falta de tiempo en esta aplicación. Las tarifas son referencias no verificadas, la cobertura logística es parcial y los impuestos se ingresan manualmente. Los resultados no garantizan costos reales. El optimizador explora precios discretos y puede realizar numerosas consultas a la base.

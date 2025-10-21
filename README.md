# Análisis de Ventas

Proyecto simple para analizar ventas desde un CSV y guardar resultados en SQLite. También genera un gráfico de facturación por mes.

## Requisitos

- Python 3.8+
- pandas, matplotlib, seaborn, pytest

Instalación rápida:

```bash
pip install pandas matplotlib seaborn pytest
```

## Uso

Ejecutar análisis completo (lee `ventas.csv`, guarda en `ventas_analisis.db` y genera `grafico.png`):

```bash
python analisis_ventas.py
```

Consultas SQL útiles (archivo `consultas_ventas.sql`):

```sql
-- Top 3 productos por cantidad
SELECT producto, total_cantidad FROM resumen_productos ORDER BY total_cantidad DESC LIMIT 3;

-- Facturación por mes
SELECT mes, facturacion_total FROM facturacion_mensual ORDER BY mes;
```

## Tests

Con pytest:

```bash
python -m pytest test_analisis.py -v
```

Test simple alternativo:

```bash
python test_simple.py
```

## Notas

- El script lee datos reales del archivo `ventas.csv` del proyecto.
- Si quieres usar otro archivo, cambia la ruta al crear `AnalizadorVentas('otro.csv')`.
-- Consultas SQL para el análisis de ventas
-- Archivo: consultas_ventas.sql

-- 1. Los 3 productos más vendidos por cantidad
SELECT 
    producto,
    total_cantidad,
    total_facturacion
FROM resumen_productos 
ORDER BY total_cantidad DESC 
LIMIT 3;

-- 2. Los 3 productos con mayor facturación
SELECT 
    producto,
    total_facturacion,
    total_cantidad
FROM resumen_productos 
ORDER BY total_facturacion DESC 
LIMIT 3;

-- 3. Facturación total por mes ordenada cronológicamente
SELECT 
    mes,
    facturacion_total
FROM facturacion_mensual 
ORDER BY mes;

-- 4. Resumen general de ventas
SELECT 
    COUNT(*) as total_transacciones,
    SUM(total) as facturacion_total_general,
    SUM(cantidad) as cantidad_total_vendida,
    AVG(total) as venta_promedio,
    MIN(fecha) as primera_venta,
    MAX(fecha) as ultima_venta
FROM ventas_procesadas;

-- 5. Detalle de ventas por producto (útil para análisis detallado)
SELECT 
    producto,
    COUNT(*) as num_transacciones,
    SUM(cantidad) as total_cantidad,
    SUM(total) as total_facturacion,
    AVG(precio_unitario) as precio_promedio,
    MIN(fecha) as primera_venta_producto,
    MAX(fecha) as ultima_venta_producto
FROM ventas_procesadas 
GROUP BY producto 
ORDER BY total_facturacion DESC;

-- 6. Ventas por mes con detalles
SELECT 
    mes,
    COUNT(*) as num_transacciones,
    SUM(cantidad) as total_unidades,
    SUM(total) as facturacion_total,
    AVG(total) as venta_promedio_mes
FROM ventas_procesadas 
GROUP BY mes 
ORDER BY mes;

-- 7. Top 5 transacciones individuales más altas
SELECT 
    fecha,
    producto,
    cantidad,
    precio_unitario,
    total
FROM ventas_procesadas 
ORDER BY total DESC 
LIMIT 5;

-- Instrucciones para ejecutar estas consultas:
-- 1. Abrir la base de datos: sqlite3 ventas_analisis.db
-- 2. Ejecutar cualquier consulta copiando y pegando el código SQL
-- 3. Para salir: .quit

-- Ejemplo de uso desde línea de comandos:
-- sqlite3 ventas_analisis.db "SELECT producto, total_cantidad FROM resumen_productos ORDER BY total_cantidad DESC LIMIT 3;"
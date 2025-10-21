"""Demo rápida del sistema de análisis de ventas."""

def demo_analisis():
    print("Demo - Análisis de Ventas")
    
    try:
        from analisis_ventas import AnalizadorVentas
        print("Módulo importado")
        
        resultado = AnalizadorVentas.calcular_total(10, 100)
        print(f"calcular_total(10, 100) = {resultado}")
        
        import os
        if os.path.exists('ventas.csv'):
            print("ventas.csv: OK")
        
        if os.path.exists('ventas_analisis.db'):
            print("ventas_analisis.db: OK")
            
        if os.path.exists('grafico.png'):
            print("grafico.png: OK")
        
        print("Resumen de archivos:")
        archivos = [
            'analisis_ventas.py - Script principal',
            'test_analisis.py - Tests con pytest', 
            'test_simple.py - Tests básicos',
            'consultas_ventas.sql - Consultas SQL',
            'README.md - Documentación completa',
            'ventas_analisis.db - Base de datos SQLite',
            'grafico.png - Visualización de datos'
        ]
        
        for archivo in archivos:
            print(archivo)
        
        print("\nSugerencias:")
        print("  python analisis_ventas.py")
        print("  python -m pytest test_analisis.py -v")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    demo_analisis()
"""Pruebas básicas para el análisis de ventas."""

import pytest
import pandas as pd
import numpy as np
import os
import sqlite3
import tempfile
from unittest.mock import patch, MagicMock

# Importar la clase y funciones del módulo principal
from analisis_ventas import AnalizadorVentas


class TestAnalizadorVentas:
    """Conjunto de tests para AnalizadorVentas."""
    
    def setup_method(self):
        """Setup por test: crea CSV temporal con datos simples."""
        self.datos_prueba = {
            'fecha': ['2023-01-01', '2023-01-02', '2023-02-01', '2023-02-02'],
            'producto': ['Producto A', 'Producto B', 'Producto A', 'Producto C'],
            'cantidad': [10, 5, 15, 3],
            'precio_unitario': [100, 200, 100, 300]
        }
        
        # Crear archivo CSV temporal para tests
        self.archivo_temporal = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        df_temp = pd.DataFrame(self.datos_prueba)
        df_temp.to_csv(self.archivo_temporal.name, index=False)
        self.archivo_temporal.close()
    
    def teardown_method(self):
        """Teardown: borra archivos temporales."""
        if os.path.exists(self.archivo_temporal.name):
            os.unlink(self.archivo_temporal.name)
    
    def test_calcular_total_valores_individuales(self):
        """Cálculo total con valores sueltos."""
        resultado = AnalizadorVentas.calcular_total(10, 100)
        assert resultado == 1000, f"Esperado 1000, obtenido {resultado}"
        
    # Decimales
        resultado = AnalizadorVentas.calcular_total(2.5, 150.75)
        esperado = 2.5 * 150.75
        assert resultado == esperado, f"Esperado {esperado}, obtenido {resultado}"
        
    # Ceros
        resultado = AnalizadorVentas.calcular_total(0, 100)
        assert resultado == 0, f"Esperado 0, obtenido {resultado}"
        
        resultado = AnalizadorVentas.calcular_total(10, 0)
        assert resultado == 0, f"Esperado 0, obtenido {resultado}"
    
    def test_calcular_total_series_pandas(self):
        """Cálculo total con Series pandas."""
        cantidad_series = pd.Series([10, 5, 15])
        precio_series = pd.Series([100, 200, 150])
        
        resultado = AnalizadorVentas.calcular_total(cantidad_series, precio_series)
        esperado = pd.Series([1000, 1000, 2250])
        
    # Deben ser iguales
        pd.testing.assert_series_equal(resultado, esperado)
    
    def test_calcular_total_tipos_numericos(self):
        """Tipos numéricos: int, float, mixtos y numpy."""
        # Enteros
        assert AnalizadorVentas.calcular_total(5, 20) == 100
        
        # Flotantes
        assert AnalizadorVentas.calcular_total(2.0, 10.5) == 21.0
        
        # Mixtos
        assert AnalizadorVentas.calcular_total(3, 15.5) == 46.5
        
        # Numpy arrays
        cantidad_np = np.array([1, 2, 3])
        precio_np = np.array([10, 20, 30])
        resultado = AnalizadorVentas.calcular_total(cantidad_np, precio_np)
        esperado = np.array([10, 40, 90])
        np.testing.assert_array_equal(resultado, esperado)
    
    def test_inicializacion_analizador(self):
        """Inicialización simple."""
        analizador = AnalizadorVentas('test.csv')
        assert analizador.archivo_csv == 'test.csv'
        assert analizador.df_ventas is None
        assert analizador.conexion_bd is None
    
    def test_cargar_y_limpiar_datos(self):
        """Carga/Limpieza: columnas y totales."""
        analizador = AnalizadorVentas(self.archivo_temporal.name)
        df_result = analizador.cargar_y_limpiar_datos()
        
    # Se cargaron datos
        assert df_result is not None
        assert len(df_result) == 4  # 4 registros de prueba
        
    # Columnas derivadas
        assert 'total' in df_result.columns
        assert 'mes' in df_result.columns
        
    # Totales calculados
        totales_esperados = [1000, 1000, 1500, 900]
        totales_obtenidos = df_result['total'].tolist()
        assert totales_obtenidos == totales_esperados
    
    def test_cargar_archivo_inexistente(self):
        """Archivo inexistente -> FileNotFoundError."""
        analizador = AnalizadorVentas('archivo_que_no_existe.csv')
        
        with pytest.raises(FileNotFoundError):
            analizador.cargar_y_limpiar_datos()
    
    def test_limpieza_datos_con_valores_negativos(self):
        """Filtrado de negativos en cantidad/precio."""
        # Crear datos con valores negativos
        datos_con_negativos = {
            'fecha': ['2023-01-01', '2023-01-02', '2023-01-03'],
            'producto': ['Producto A', 'Producto B', 'Producto C'],
            'cantidad': [10, -5, 15],  # Una cantidad negativa
            'precio_unitario': [100, 200, -50]  # Un precio negativo
        }
        
        # Crear archivo temporal con datos negativos
        archivo_temp_neg = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        df_temp = pd.DataFrame(datos_con_negativos)
        df_temp.to_csv(archivo_temp_neg.name, index=False)
        archivo_temp_neg.close()
        
        try:
            analizador = AnalizadorVentas(archivo_temp_neg.name)
            df_result = analizador.cargar_y_limpiar_datos()
            
            # Debe quedar 1 registro válido (el primero)
            assert len(df_result) == 1
            assert df_result.iloc[0]['producto'] == 'Producto A'
            
        finally:
            os.unlink(archivo_temp_neg.name)
    
    def test_analisis_basico(self):
        """Estructura del resumen de análisis."""
        analizador = AnalizadorVentas(self.archivo_temporal.name)
        analizador.cargar_y_limpiar_datos()
        
        resultados = analizador.analisis_basico()
        
    # Claves del resultado
        assert 'producto_mas_vendido' in resultados
        assert 'producto_mayor_facturacion' in resultados
        assert 'facturacion_por_mes' in resultados
        
        assert resultados['producto_mas_vendido']['producto'] == 'Producto A'
        assert resultados['producto_mas_vendido']['cantidad'] == 25
    
    def test_analisis_sin_datos_cargados(self):
        """Debe fallar si no se cargaron datos."""
        analizador = AnalizadorVentas('test.csv')
        
        with pytest.raises(ValueError, match="Primero debe cargar y limpiar los datos"):
            analizador.analisis_basico()
    
    @patch('matplotlib.pyplot.savefig')
    @patch('matplotlib.pyplot.show')
    def test_generar_grafico(self, mock_show, mock_savefig):
        """Generación de gráfico (mockeado)."""
        analizador = AnalizadorVentas(self.archivo_temporal.name)
        analizador.cargar_y_limpiar_datos()
        
        # Ejecutar generación de gráfico
        analizador.generar_grafico('test_grafico.png')
        
        mock_savefig.assert_called_once_with('test_grafico.png', dpi=300, bbox_inches='tight')
        mock_show.assert_called_once()
    
    def test_generar_grafico_sin_datos(self):
        """Gráfico sin datos -> error."""
        analizador = AnalizadorVentas('test.csv')
        
        with pytest.raises(ValueError, match="Primero debe cargar y limpiar los datos"):
            analizador.generar_grafico()
    
    def test_conexion_base_datos(self):
        """Conexión SQLite válida."""
        # Crear BD temporal
        archivo_bd_temp = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        archivo_bd_temp.close()
        
        try:
            analizador = AnalizadorVentas('test.csv')
            analizador.conectar_bd(archivo_bd_temp.name)
            
            assert analizador.conexion_bd is not None
            
            # Verificar que la conexión funciona
            cursor = analizador.conexion_bd.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1
            
            analizador.cerrar_conexion()
            
        finally:
            if os.path.exists(archivo_bd_temp.name):
                os.unlink(archivo_bd_temp.name)


class TestFuncionesEspecializadas:
    """Casos adicionales."""
    
    def test_calculo_total_casos_extremos(self):
        """Casos extremos (grandes/pequeños)."""
        # Números muy grandes
        resultado = AnalizadorVentas.calcular_total(1000000, 999999)
        esperado = 1000000 * 999999
        assert resultado == esperado
        
        # Números muy pequeños
        resultado = AnalizadorVentas.calcular_total(0.001, 0.002)
        esperado = 0.001 * 0.002
        assert abs(resultado - esperado) < 1e-10  # Comparación con tolerancia para flotantes
    
    def test_calculo_total_con_nans(self):
        """Propagación de NaN en Series."""
        # Con pandas Series que contienen NaN
        cantidad_con_nan = pd.Series([10, np.nan, 15])
        precio_con_nan = pd.Series([100, 200, np.nan])
        
        resultado = AnalizadorVentas.calcular_total(cantidad_con_nan, precio_con_nan)
        
        # Verificar que los NaN se propagan correctamente
        assert pd.isna(resultado.iloc[1])  # NaN * 200 = NaN
        assert pd.isna(resultado.iloc[2])  # 15 * NaN = NaN
        assert resultado.iloc[0] == 1000   # 10 * 100 = 1000


# Test simple individual
def test_calculo_total_simple():
    """Cálculo básico con enteros."""
    resultado = AnalizadorVentas.calcular_total(5, 10)
    assert resultado == 50, f"Esperado 50, obtenido {resultado}"


if __name__ == "__main__":
    # Ejecutar tests si se ejecuta el archivo directamente
    pytest.main([__file__, "-v"])
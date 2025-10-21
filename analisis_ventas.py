import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os


class AnalizadorVentas:
    """Análisis y persistencia de ventas."""
    
    def __init__(self, archivo_csv='ventas.csv'):
        self.archivo_csv = archivo_csv
        self.df_ventas = None
        self.conexion_bd = None
    
    def cargar_y_limpiar_datos(self):
        """Lee el CSV, limpia datos y agrega columnas derivadas."""
        print("Cargando datos desde", self.archivo_csv)

        try:
            self.df_ventas = pd.read_csv(self.archivo_csv)
            print(f"Datos cargados: {len(self.df_ventas)} registros")
        except FileNotFoundError:
            raise FileNotFoundError(f"No se encontró el archivo {self.archivo_csv}")

        # Limpieza y transformaciones
        print("\nLimpiando datos...")
        filas_iniciales = len(self.df_ventas)
        self.df_ventas = self.df_ventas.dropna()
        print(f"Filas eliminadas por valores nulos: {filas_iniciales - len(self.df_ventas)}")
        
        filas_antes = len(self.df_ventas)
        self.df_ventas = self.df_ventas[
            (self.df_ventas['cantidad'] > 0) & 
            (self.df_ventas['precio_unitario'] > 0)
        ]
        print(f"Filas eliminadas por cantidad o precio negativo: {filas_antes - len(self.df_ventas)}")
        
        self.df_ventas['fecha'] = pd.to_datetime(self.df_ventas['fecha'])
        self.df_ventas['total'] = self.calcular_total(self.df_ventas['cantidad'], self.df_ventas['precio_unitario'])
        self.df_ventas['mes'] = self.df_ventas['fecha'].dt.to_period('M')

        print(f"Datos limpios: {len(self.df_ventas)} registros")
        
        return self.df_ventas
    
    @staticmethod
    def calcular_total(cantidad, precio_unitario):
        """Multiplica cantidad x precio."""
        return cantidad * precio_unitario
    
    def analisis_basico(self):
        """Resumen: más vendido, mayor facturación y totales por mes."""
        if self.df_ventas is None:
            raise ValueError("Primero debe cargar y limpiar los datos")
        
        print("\nANÁLISIS BÁSICO")
        
        # a) Producto más vendido por cantidad
        cantidad_por_producto = self.df_ventas.groupby('producto')['cantidad'].sum()
        producto_mas_vendido = cantidad_por_producto.idxmax()
        cantidad_max = cantidad_por_producto.max()
        
        print(f"\na) Producto más vendido por cantidad:")
        print(f"   {producto_mas_vendido}: {cantidad_max} unidades")
        
        # b) Producto con mayor facturación total
        facturacion_por_producto = self.df_ventas.groupby('producto')['total'].sum()
        producto_mayor_facturacion = facturacion_por_producto.idxmax()
        facturacion_max = facturacion_por_producto.max()

        print(f"\nb) Producto con mayor facturación total:")
        print(f"   {producto_mayor_facturacion}: ${facturacion_max:,.0f}")
        
        # c) Facturación total por mes
        facturacion_por_mes = self.df_ventas.groupby('mes')['total'].sum()
        
        print(f"\nc) Facturación total por mes:")
        for mes, facturacion in facturacion_por_mes.items():
            print(f"   {mes}: ${facturacion:,.0f}")
        
        resultados = {
            'producto_mas_vendido': {
                'producto': producto_mas_vendido,
                'cantidad': int(cantidad_max)
            },
            'producto_mayor_facturacion': {
                'producto': producto_mayor_facturacion,
                'facturacion': float(facturacion_max)
            },
            'facturacion_por_mes': facturacion_por_mes.to_dict(),
            'cantidad_por_producto': cantidad_por_producto.to_dict(),
            'facturacion_por_producto': facturacion_por_producto.to_dict()
        }
        
        return resultados
    
    def conectar_bd(self, nombre_bd='ventas_analisis.db'):
        self.conexion_bd = sqlite3.connect(nombre_bd)
        print(f"Conectado a la base de datos: {nombre_bd}")
    
    def guardar_en_bd(self, resultados):
        if self.conexion_bd is None:
            self.conectar_bd()
        
        cursor = self.conexion_bd.cursor()
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas_procesadas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha DATE,
            producto TEXT,
            cantidad INTEGER,
            precio_unitario REAL,
            total REAL,
            mes TEXT
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS resumen_productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto TEXT UNIQUE,
            total_cantidad INTEGER,
            total_facturacion REAL
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS facturacion_mensual (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mes TEXT UNIQUE,
            facturacion_total REAL
        )
        ''')
        
        cursor.execute('DELETE FROM ventas_procesadas')
        cursor.execute('DELETE FROM resumen_productos')
        cursor.execute('DELETE FROM facturacion_mensual')
        
        for _, row in self.df_ventas.iterrows():
            cursor.execute('''
            INSERT INTO ventas_procesadas 
            (fecha, producto, cantidad, precio_unitario, total, mes)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', (str(row['fecha'].date()), row['producto'], row['cantidad'], 
                  row['precio_unitario'], row['total'], str(row['mes'])))
        
        for producto, cantidad in resultados['cantidad_por_producto'].items():
            facturacion = resultados['facturacion_por_producto'][producto]
            cursor.execute('''
            INSERT INTO resumen_productos (producto, total_cantidad, total_facturacion)
            VALUES (?, ?, ?)
            ''', (producto, cantidad, facturacion))
        
        for mes, facturacion in resultados['facturacion_por_mes'].items():
            cursor.execute('''
            INSERT INTO facturacion_mensual (mes, facturacion_total)
            VALUES (?, ?)
            ''', (str(mes), facturacion))
        
        self.conexion_bd.commit()
        print("Datos guardados en la base de datos exitosamente")
    
    def generar_grafico(self, archivo_salida='grafico.png'):
        """Gráfico de facturación por mes (seaborn)."""
        if self.df_ventas is None:
            raise ValueError("Primero debe cargar y limpiar los datos")
        
        print(f"\nGenerando gráfico: {archivo_salida}")
        
        sns.set_style("whitegrid")
        plt.figure(figsize=(12, 6))
        
        facturacion_mensual = self.df_ventas.groupby('mes')['total'].sum().reset_index()
        facturacion_mensual['mes_str'] = facturacion_mensual['mes'].astype(str)
        
        # Evitar FutureWarning: usar hue con palette y quitar leyenda
        ax = sns.barplot(
            data=facturacion_mensual,
            x='mes_str', y='total', hue='mes_str', palette='viridis', dodge=False
        )
        if ax.get_legend() is not None:
            ax.get_legend().remove()
        
        plt.title('Facturación Total por Mes', fontsize=16, fontweight='bold')
        plt.xlabel('Mes', fontsize=12)
        plt.ylabel('Facturación Total ($)', fontsize=12)
        plt.xticks(rotation=45)
        
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        
        for i, v in enumerate(facturacion_mensual['total']):
            ax.text(i, v + max(facturacion_mensual['total']) * 0.01, 
                   f'${v:,.0f}', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(archivo_salida, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"Gráfico guardado como: {archivo_salida}")
    
    def cerrar_conexion(self):
        """Cierra la conexión a la base de datos."""
        if self.conexion_bd:
            self.conexion_bd.close()
            print("Conexión a la base de datos cerrada")


def main():
    """Ejecución completa: carga, análisis, BD y gráfico."""
    print("INICIANDO ANÁLISIS DE VENTAS")
    
    analizador = AnalizadorVentas('ventas.csv')
    
    try:
        analizador.cargar_y_limpiar_datos()
        resultados = analizador.analisis_basico()
        print(f"\nGuardando resultados en base de datos...")
        analizador.guardar_en_bd(resultados)
        analizador.generar_grafico()
        print(f"\nANÁLISIS COMPLETADO")
        
    except Exception as e:
        print(f"Error durante el análisis: {e}")
    
    finally:
        analizador.cerrar_conexion()


if __name__ == "__main__":
    main()
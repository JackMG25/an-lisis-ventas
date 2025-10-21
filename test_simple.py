"""Test simple para validar calcular_total."""

from analisis_ventas import AnalizadorVentas

def test_calcular_total():
    """Cálculo básico con enteros y decimales."""
    # Enteros
    resultado1 = AnalizadorVentas.calcular_total(5, 10)
    expected1 = 50
    assert resultado1 == expected1, f"Test 1 falló: esperado {expected1}, obtenido {resultado1}"
    
    # Decimales
    resultado2 = AnalizadorVentas.calcular_total(2.5, 4.0)
    expected2 = 10.0
    assert resultado2 == expected2, f"Test 2 falló: esperado {expected2}, obtenido {resultado2}"
    
    # Cero
    resultado3 = AnalizadorVentas.calcular_total(0, 100)
    expected3 = 0
    assert resultado3 == expected3, f"Test 3 falló: esperado {expected3}, obtenido {resultado3}"
    
    # Números grandes
    resultado4 = AnalizadorVentas.calcular_total(1000, 999)
    expected4 = 999000
    assert resultado4 == expected4, f"Test 4 falló: esperado {expected4}, obtenido {resultado4}"
    return True

if __name__ == "__main__":
    try:
        ok = test_calcular_total()
        print("Tests OK" if ok else "Tests con fallas")
    except Exception as e:
        print(f"Error en los tests: {e}")
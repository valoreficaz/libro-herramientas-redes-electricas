# Herramientas para redes eléctricas, código del libro: Función con anotaciones de tipo
def impedancia_serie(r_ohm: float, l_henry: float, f_hz: float) -> complex:
    """Impedancia compleja de un elemento R-L serie."""
    omega = 2 * 3.14159 * f_hz
    return complex(r_ohm, omega * l_henry)

z = impedancia_serie(0.5, 1e-3, 50.0)
print(f'Z = {z:.3f} ohm')

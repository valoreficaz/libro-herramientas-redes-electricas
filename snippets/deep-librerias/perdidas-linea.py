# Herramientas para redes eléctricas, código del libro: Pérdidas vectorizadas en una línea trifásica
import numpy as np

corrientes = np.array([42.0, 55.5, 61.2, 48.7])      # A, una medida cada 15 minutos
R = 0.05                                             # ohm por fase
dt_h = 0.25                                          # paso de las medidas, en horas
perdidas = 3.0 * R * corrientes ** 2                 # W
energia_perdida = perdidas.sum() * dt_h / 1000.0     # kWh
print(perdidas.round(1), round(energia_perdida, 3))

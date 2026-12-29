# Herramientas para redes eléctricas, código del libro: Pérdidas vectorizadas en una línea trifásica
import numpy as np

corrientes = np.loadtxt('intensidades.csv')  # vector de longitud T
R = 0.05  # ohm por fase
dt_h = 0.25  # paso de las medidas, en horas
perdidas = 3.0 * R * corrientes ** 2                 # W, con la corriente en A
energia_perdida = perdidas.sum() * dt_h / 1000.0     # kWh

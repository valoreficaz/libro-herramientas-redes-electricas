# Herramientas para redes eléctricas, código del libro: Pérdidas vectorizadas en una línea trifásica
import numpy as np

corrientes = np.loadtxt('intensidades.csv')  # vector de longitud T
R = 0.05  # ohm por fase
perdidas = 3.0 * R * corrientes ** 2
energia_perdida = perdidas.sum() * dt_h       # kWh con dt en horas

# Herramientas para redes eléctricas, código del libro: Operaciones vectorizadas con NumPy
import numpy as np

tensiones  = np.array([1.028, 1.042, 1.060, 1.038, 1.030])   # pu, nudos 1 a 5
limite_max = 1.05
violaciones = tensiones > limite_max
print('Violaciones por nudo:', violaciones)

# Resolver A x = b para A simetrica definida positiva
A = np.array([[4.0, 1.0], [1.0, 3.0]])
b = np.array([1.0, 2.0])
x = np.linalg.solve(A, b)

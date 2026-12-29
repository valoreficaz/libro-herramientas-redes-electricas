# Herramientas para redes eléctricas, código del libro: Operaciones vectorizadas con NumPy
import numpy as np

tensiones  = np.array([0.98, 1.02, 1.04, 0.99])   # p.u.
limite_max = 1.05
violaciones = tensiones > limite_max
print('Violaciones por bus:', violaciones)

# Resolver A x = b para A simetrica definida positiva
A = np.array([[4.0, 1.0], [1.0, 3.0]])
b = np.array([1.0, 2.0])
x = np.linalg.solve(A, b)

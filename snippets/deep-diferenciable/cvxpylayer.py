# Herramientas para redes eléctricas, código del libro: Capa de proyección con cvxpylayers (esquemático)
import cvxpy as cp
from cvxpylayers.torch import CvxpyLayer

n = 8                            # dimension de la accion
A       = cp.Parameter((10, n))  # restricciones de tension y termicas
b       = cp.Parameter(10)
a_tilde = cp.Parameter(n)        # accion candidata
a       = cp.Variable(n)         # accion proyectada
obj     = cp.Minimize(cp.sum_squares(a - a_tilde))
constraints = [A @ a + b <= 0, -1 <= a, a <= 1]
problem = cp.Problem(obj, constraints)

layer = CvxpyLayer(problem, parameters=[A, b, a_tilde], variables=[a])

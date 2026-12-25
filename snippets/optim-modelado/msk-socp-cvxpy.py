# Herramientas para redes eléctricas, código del libro: SOCP elemental con Mosek a través de CVXPY
import cvxpy as cp

x = cp.Variable(2, nonneg=True)
constraints = [cp.norm(x, 2) <= 1, x[0] + x[1] >= 0.5]
prob = cp.Problem(cp.Minimize(-x[0] - 2*x[1]), constraints)
prob.solve(solver=cp.MOSEK)
print('Objetivo =', prob.value, 'x =', x.value)

# Herramientas para redes eléctricas, código del libro: Mismo programa lineal en CVXPY y en Pyomo
import cvxpy as cp
import pyomo.environ as pe

s, dv = 0.00076, 0.0303

# CVXPY
r, c = cp.Variable(nonneg=True), cp.Variable(nonneg=True)
lim = [s*(r + c) >= dv, c <= 30]
p = cp.Problem(cp.Minimize(r + 0.05*c), lim)
p.solve(solver=cp.HIGHS)
print(r.value, c.value, p.value, lim[0].dual_value)

# Pyomo
m = pe.ConcreteModel()
m.r = pe.Var(bounds=(0, None))
m.c = pe.Var(bounds=(0, 30))
m.v = pe.Constraint(expr=s*(m.r + m.c) >= dv)
m.obj = pe.Objective(expr=m.r + 0.05*m.c)
m.dual = pe.Suffix(direction=pe.Suffix.IMPORT)
pe.SolverFactory('appsi_highs').solve(m)
print(pe.value(m.r), pe.value(m.c), pe.value(m.obj), m.dual[m.v])

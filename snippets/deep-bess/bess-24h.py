# Herramientas para redes eléctricas, código del libro: Un día de batería y recorte con Pyomo y HiGHS
import pandas as pd
import pyomo.environ as pe

perf = pd.read_csv("data/profiles_24h.csv")
T = range(24)
carga = 75.0 * perf.load_factor.values          # kW, suma de las tres cargas
fv = 130.0 * perf.pv_factor.values              # kW, las dos plantas
E, Pmax, eta = 50.0, 30.0, 0.95                 # kWh, kW, rendimiento por sentido
e_min, e_max, e0 = 0.1 * E, 0.95 * E, 0.5 * E
exp_max = 40.0                                  # kW que admite la red aguas arriba

m = pe.ConcreteModel()
m.pc = pe.Var(T, bounds=(0, Pmax))              # carga de la bateria
m.pd = pe.Var(T, bounds=(0, Pmax))              # descarga
m.r = pe.Var(T, within=pe.NonNegativeReals)     # recorte
m.e = pe.Var(T, bounds=(e_min, e_max))          # energia al final de cada hora
m.g = pe.Var(T, bounds=(-exp_max, None))        # importacion (negativa: exportacion)

m.balance = pe.Constraint(T, rule=lambda m, t:
    m.g[t] + fv[t] - m.r[t] + m.pd[t] == carga[t] + m.pc[t])
m.rec = pe.Constraint(T, rule=lambda m, t: m.r[t] <= fv[t])
m.soc = pe.Constraint(T, rule=lambda m, t:
    m.e[t] == (e0 if t == 0 else m.e[t-1]) + eta*m.pc[t] - m.pd[t]/eta)
m.cierre = pe.Constraint(expr=m.e[23] == e0)
m.obj = pe.Objective(expr=sum(m.r[t] + 0.02*(m.pc[t] + m.pd[t]) for t in T))

pe.SolverFactory("appsi_highs").solve(m)
print(sum(pe.value(m.r[t]) for t in T))         # energia recortada, kWh

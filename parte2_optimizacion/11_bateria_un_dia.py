"""Un dia de bateria y recorte con Pyomo y HiGHS (capitulo de baterias).

Resuelve el mismo problema con tres variantes y muestra por que la primera
engana:
  1. programa lineal que solo penaliza el recorte: la bateria carga y
     descarga a la vez y usa sus perdidas como sumidero de energia;
  2. programa entero mixto que impide cargar y descargar a la vez;
  3. programa lineal que cuenta las perdidas de la bateria en el objetivo.
La tercera da el recorte minimo real, 68,3 kWh, que coincide con la cuenta
a mano del libro.

Uso (desde la raíz del repositorio):
    python3 parte2_optimizacion/11_bateria_un_dia.py
"""
import sys
from pathlib import Path

import pandas as pd
import pyomo.environ as pe

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from data import network_5bus as nw  # noqa: E402

perf = pd.read_csv(ROOT / "data" / "profiles_24h.csv")
T = range(24)
carga = sum(c.p_kw for c in nw.LOADS) * perf.load_factor.values     # kW, 75 en total
fv = sum(p.p_kw_peak for p in nw.PVS) * perf.pv_factor.values       # kW, 130 en total
bat = nw.BESS_UNITS[0]
E, Pmax, eta = bat.e_kwh, bat.p_kw_max, bat.eta_ch    # kWh, kW, rendimiento por sentido
e_min, e_max, e0 = bat.soc_min * E, bat.soc_max * E, bat.soc_init * E
exp_max = 40.0                                  # kW que admite la red aguas arriba


def modelo(variante: int) -> pe.ConcreteModel:
    m = pe.ConcreteModel()
    m.pc = pe.Var(T, bounds=(0, Pmax))
    m.pd = pe.Var(T, bounds=(0, Pmax))
    m.r = pe.Var(T, within=pe.NonNegativeReals)
    m.e = pe.Var(T, bounds=(e_min, e_max))
    m.g = pe.Var(T, bounds=(-exp_max, None))
    m.balance = pe.Constraint(T, rule=lambda m, t:
        m.g[t] + fv[t] - m.r[t] + m.pd[t] == carga[t] + m.pc[t])
    m.rec = pe.Constraint(T, rule=lambda m, t: m.r[t] <= fv[t])
    m.soc = pe.Constraint(T, rule=lambda m, t:
        m.e[t] == (e0 if t == 0 else m.e[t - 1]) + eta * m.pc[t] - m.pd[t] / eta)
    m.cierre = pe.Constraint(expr=m.e[23] == e0)
    if variante == 2:
        m.u = pe.Var(T, within=pe.Binary)
        m.solo_c = pe.Constraint(T, rule=lambda m, t: m.pc[t] <= Pmax * m.u[t])
        m.solo_d = pe.Constraint(T, rule=lambda m, t: m.pd[t] <= Pmax * (1 - m.u[t]))
    if variante == 3:
        perd = lambda m, t: (1 - eta) * m.pc[t] + (1 / eta - 1) * m.pd[t]
        m.obj = pe.Objective(expr=sum(m.r[t] + perd(m, t) + 0.01 * (m.pc[t] + m.pd[t]) for t in T))
    else:
        m.obj = pe.Objective(expr=sum(m.r[t] + 0.02 * (m.pc[t] + m.pd[t]) for t in T))
    return m


if __name__ == "__main__":
    nombres = {1: "lineal, solo recorte", 2: "entero mixto", 3: "lineal con perdidas"}
    for v in (1, 2, 3):
        m = modelo(v)
        pe.SolverFactory("appsi_highs").solve(m)
        rec = sum(pe.value(m.r[t]) for t in T)
        sim = sum(1 for t in T if pe.value(m.pc[t]) > 0.01 and pe.value(m.pd[t]) > 0.01)
        print(f"{nombres[v]:22s} recorte = {rec:5.1f} kWh   horas con carga y descarga a la vez = {sim}")

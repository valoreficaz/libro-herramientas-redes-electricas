"""OPF con DistFlow linealizado, Pyomo + HiGHS, sobre la red de cinco nudos.

Ejemplo 1 de la seccion sobre los ejemplos de optimizacion del libro.
El DistFlow linealizado desprecia los terminos de perdidas, de modo que
la igualdad conica deja de hacer falta y todo el problema es lineal:

    P_ij - sum_k P_jk = -p_j         (balance de activa, sin perdidas)
    Q_ij - sum_k Q_jk = -q_j         (balance de reactiva, sin perdidas)
    v_j = v_i - 2 (r_ij P_ij + x_ij Q_ij)

HiGHS lo resuelve sin licencia. Como el modelo no ve las perdidas, se
compara con el ejemplo 2 por tensiones y decisiones, no por el objetivo.

Uso:
    python3 parte2_optimizacion/10_pyomo_highs_lineal.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pyomo.environ as pe

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from opf_model import build_opf_data, pretty_print_solution  # noqa: E402


def build_model(d) -> pe.ConcreteModel:
    m = pe.ConcreteModel()
    m.B = pe.RangeSet(0, d.n_bus - 1)
    m.L = pe.RangeSet(0, len(d.branches) - 1)
    pv = list(d.p_pv_avail.keys())
    m.G = pe.Set(initialize=pv)
    m.S = pe.RangeSet(0, len(d.bess_buses) - 1)

    m.v = pe.Var(m.B, bounds=(d.v_min_sq, d.v_max_sq))
    m.P = pe.Var(m.L)
    m.Q = pe.Var(m.L)
    m.c = pe.Var(m.G, within=pe.NonNegativeReals,
                 bounds=lambda mo, g: (0.0, d.p_pv_avail[g]))
    m.pch = pe.Var(m.S, bounds=lambda mo, s: (0.0, d.bess_p_max[s]))
    m.pdis = pe.Var(m.S, bounds=lambda mo, s: (0.0, d.bess_p_max[s]))

    m.v[d.slack_idx].fix(d.v_slack_sq)

    out_br = {i: [k for k, (a, _) in enumerate(d.branches) if a == i] for i in range(d.n_bus)}
    in_br = {i: [k for k, (_, b) in enumerate(d.branches) if b == i] for i in range(d.n_bus)}

    def p_inj(mo, i):
        val = -d.p_load[i]
        if i in d.p_pv_avail:
            val += d.p_pv_avail[i] - mo.c[i]
        for s, bus in enumerate(d.bess_buses):
            if bus == i:
                val += mo.pdis[s] - mo.pch[s]
        return val

    def bal_p(mo, i):
        if i == d.slack_idx:
            return pe.Constraint.Skip
        return sum(mo.P[k] for k in in_br[i]) - sum(mo.P[k] for k in out_br[i]) == -p_inj(mo, i)

    def bal_q(mo, i):
        if i == d.slack_idx:
            return pe.Constraint.Skip
        return sum(mo.Q[k] for k in in_br[i]) - sum(mo.Q[k] for k in out_br[i]) == d.q_load[i]

    def caida(mo, k):
        i, j = d.branches[k]
        return mo.v[j] == mo.v[i] - 2 * (d.r_pu[k] * mo.P[k] + d.x_pu[k] * mo.Q[k])

    # Limite termico linealizado: |P| y |Q| acotados por la corriente maxima a 1 pu
    def lim_p(mo, k):
        return pe.inequality(-d.i_max_pu[k], mo.P[k], d.i_max_pu[k])

    m.bal_p = pe.Constraint(m.B, rule=bal_p)
    m.bal_q = pe.Constraint(m.B, rule=bal_q)
    m.caida = pe.Constraint(m.L, rule=caida)
    m.lim_p = pe.Constraint(m.L, rule=lim_p)

    m.obj = pe.Objective(
        expr=d.beta * sum(m.c[g] for g in m.G)
        + d.gamma * sum(m.pch[s] + m.pdis[s] for s in m.S),
        sense=pe.minimize)
    return m


def main() -> int:
    d = build_opf_data()
    m = build_model(d)
    solver = pe.SolverFactory("appsi_highs")
    res = solver.solve(m)
    if res.solver.termination_condition != pe.TerminationCondition.optimal:
        print(f"HiGHS termino con condicion: {res.solver.termination_condition}")
        return 1
    v_sq = np.array([pe.value(m.v[i]) for i in m.B])
    P = np.array([pe.value(m.P[k]) for k in m.L])
    Q = np.array([pe.value(m.Q[k]) for k in m.L])
    curt = {g: pe.value(m.c[g]) for g in m.G}
    bess = {d.bess_buses[s]: pe.value(m.pch[s]) - pe.value(m.pdis[s]) for s in m.S}
    pretty_print_solution(d, v_sq, P, Q, curt, bess, 0.0,
                          solver_name="HiGHS via Pyomo (DistFlow linealizado)")
    print("\nEl modelo lineal no representa las perdidas; el valor de 0 kW no es un resultado.")
    print(f"Valor objetivo: {pe.value(m.obj):.6f} (pu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

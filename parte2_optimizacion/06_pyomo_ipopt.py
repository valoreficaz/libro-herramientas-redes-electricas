"""OPF con Pyomo + Ipopt en formulacion polar (no convexa).

Variante de la parte III del libro que resuelve el OPF en formulacion polar
exacta (sin relajacion SOCP) con Ipopt. Cada rama tiene dos flujos, el
que sale del nudo emisor y el que llega al receptor, y su diferencia
son las perdidas. El objetivo es el mismo del modelo conico, de modo que
las dos soluciones se comparan directamente: si coinciden, la relajacion
es exacta.

Uso:
    python3 parte2_optimizacion/06_pyomo_ipopt.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pyomo.environ as pe

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from opf_model import build_opf_data, pretty_print_solution  # noqa: E402


def build_polar_model(data) -> pe.ConcreteModel:
    """Construye OPF polar exacto: V, theta y flujos en los dos extremos."""
    m = pe.ConcreteModel(name="OPF_Polar")

    n_bus = data.n_bus
    branches = data.branches
    n_branch = len(branches)
    m.B = pe.RangeSet(0, n_bus - 1)
    m.L = pe.RangeSet(0, n_branch - 1)

    # Variables: tension (modulo y angulo) + flujos
    m.V = pe.Var(m.B, within=pe.NonNegativeReals,
                 bounds=(np.sqrt(data.v_min_sq), np.sqrt(data.v_max_sq)),
                 initialize=1.0)
    m.theta = pe.Var(m.B, within=pe.Reals, initialize=0.0)
    m.P = pe.Var(m.L, within=pe.Reals, initialize=0.0)
    m.Q = pe.Var(m.L, within=pe.Reals, initialize=0.0)
    m.Pr = pe.Var(m.L, within=pe.Reals, initialize=0.0)   # P que llega a j
    m.Qr = pe.Var(m.L, within=pe.Reals, initialize=0.0)   # Q que llega a j

    pv_buses = list(data.p_pv_avail.keys())
    m.c = pe.Var(pv_buses, within=pe.NonNegativeReals,
                 bounds=lambda mo, i: (0.0, data.p_pv_avail[i]))

    bess_set = list(range(len(data.bess_buses)))
    m.pch = pe.Var(bess_set, within=pe.NonNegativeReals,
                   bounds=lambda mo, b: (0.0, data.bess_p_max[b]))
    m.pdis = pe.Var(bess_set, within=pe.NonNegativeReals,
                    bounds=lambda mo, b: (0.0, data.bess_p_max[b]))

    # Slack
    m.slack_V = pe.Constraint(expr=m.V[data.slack_idx] == np.sqrt(data.v_slack_sq))
    m.slack_theta = pe.Constraint(expr=m.theta[data.slack_idx] == 0.0)

    # Inyecciones netas
    def p_inj(mo, i):
        p = -data.p_load[i]
        if i in data.p_pv_avail:
            p += data.p_pv_avail[i] - mo.c[i]
        for b_idx, bus_i in enumerate(data.bess_buses):
            if bus_i == i:
                p += mo.pdis[b_idx] - mo.pch[b_idx]
        return p

    def q_inj(mo, i):
        return -data.q_load[i]

    # Flujo que sale del nudo a hacia el nudo b por una rama serie sin shunt:
    #   P_ab = V_a^2 g - V_a V_b (g cos(ta - tb) + b sin(ta - tb))
    #   Q_ab = -V_a^2 b - V_a V_b (g sin(ta - tb) - b cos(ta - tb))
    # con g = r / (r^2 + x^2) y b = -x / (r^2 + x^2)
    def flujo(mo, k, a, c):
        r, x = data.r_pu[k], data.x_pu[k]
        g = r / (r ** 2 + x ** 2)
        b = -x / (r ** 2 + x ** 2)
        d = mo.theta[a] - mo.theta[c]
        p = mo.V[a] ** 2 * g - mo.V[a] * mo.V[c] * (g * pe.cos(d) + b * pe.sin(d))
        q = -mo.V[a] ** 2 * b - mo.V[a] * mo.V[c] * (g * pe.sin(d) - b * pe.cos(d))
        return p, q

    # Extremo emisor, i -> j. Extremo receptor: lo que llega a j es lo
    # contrario de lo que sale de j hacia i.
    m.line_P = pe.Constraint(m.L, rule=lambda mo, k:
        mo.P[k] == flujo(mo, k, *branches[k])[0])
    m.line_Q = pe.Constraint(m.L, rule=lambda mo, k:
        mo.Q[k] == flujo(mo, k, *branches[k])[1])
    m.line_Pr = pe.Constraint(m.L, rule=lambda mo, k:
        mo.Pr[k] == -flujo(mo, k, *reversed(branches[k]))[0])
    m.line_Qr = pe.Constraint(m.L, rule=lambda mo, k:
        mo.Qr[k] == -flujo(mo, k, *reversed(branches[k]))[1])

    # Limite termico de cada rama, igual que en el modelo conico
    m.imax = pe.Constraint(m.L, rule=lambda mo, k:
        mo.P[k] ** 2 + mo.Q[k] ** 2
        <= data.i_max_pu[k] ** 2 * mo.V[branches[k][0]] ** 2)

    # Balance nodal
    incident_out = {i: [] for i in range(n_bus)}
    incident_in = {i: [] for i in range(n_bus)}
    for k, (i, j) in enumerate(branches):
        incident_out[i].append(k)
        incident_in[j].append(k)

    # Entra lo que llega por las ramas incidentes; sale lo que se envia aguas abajo
    def balance_p(mo, i):
        if i == data.slack_idx:
            return pe.Constraint.Skip
        out = sum(mo.P[k] for k in incident_out[i])
        in_ = sum(mo.Pr[k] for k in incident_in[i])
        return in_ - out == -p_inj(mo, i)

    def balance_q(mo, i):
        if i == data.slack_idx:
            return pe.Constraint.Skip
        out = sum(mo.Q[k] for k in incident_out[i])
        in_ = sum(mo.Qr[k] for k in incident_in[i])
        return in_ - out == -q_inj(mo, i)

    m.bal_P = pe.Constraint(m.B, rule=balance_p)
    m.bal_Q = pe.Constraint(m.B, rule=balance_q)

    # Objetivo: el mismo del SOCP. Las perdidas de cada rama son lo que sale
    # menos lo que llega
    pv_buses = list(data.p_pv_avail.keys())
    obj_curt = sum(m.c[i] for i in pv_buses)
    obj_bess = sum(m.pch[b] + m.pdis[b] for b in bess_set)
    obj_loss = sum(m.P[k] - m.Pr[k] for k in m.L)
    m.obj = pe.Objective(
        expr=data.alpha * obj_loss + data.beta * obj_curt + data.gamma * obj_bess,
        sense=pe.minimize,
    )
    return m


def main() -> int:
    data = build_opf_data()
    m = build_polar_model(data)

    solver = pe.SolverFactory("ipopt")
    if solver is None or not solver.available():
        print("Ipopt no esta disponible. Instala con conda install -c conda-forge ipopt.")
        return 1

    solver.options["max_iter"] = 200
    solver.options["tol"] = 1e-8
    results = solver.solve(m, tee=False)

    if results.solver.termination_condition not in (
        pe.TerminationCondition.optimal,
        pe.TerminationCondition.locallyOptimal,
        pe.TerminationCondition.feasible,
    ):
        print(f"Ipopt termino con condicion: {results.solver.termination_condition}")
        return 1

    v_sq = np.array([pe.value(m.V[i]) ** 2 for i in range(data.n_bus)])
    p_branch = np.array([pe.value(m.P[k]) for k in range(len(data.branches))])
    q_branch = np.array([pe.value(m.Q[k]) for k in range(len(data.branches))])
    curtail = {i: pe.value(m.c[i]) for i in data.p_pv_avail}
    bess_p_net = {
        data.bess_buses[b]: pe.value(m.pch[b]) - pe.value(m.pdis[b])
        for b in range(len(data.bess_buses))
    }
    # Perdidas: lo que sale menos lo que llega, rama a rama
    losses_pu = float(sum(pe.value(m.P[k]) - pe.value(m.Pr[k])
                          for k in range(len(data.branches))))

    pretty_print_solution(data, v_sq, p_branch, q_branch,
                          curtail, bess_p_net, losses_pu,
                          solver_name="Ipopt (polar) via Pyomo")
    print(f"\nValor objetivo: {pe.value(m.obj):.6f} (pu)")
    print("Nota: la formulacion polar es no convexa; Ipopt da un optimo local.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

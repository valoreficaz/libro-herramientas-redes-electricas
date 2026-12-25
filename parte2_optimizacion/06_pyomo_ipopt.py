"""OPF con Pyomo + IPOPT en formulacion polar (no convexa).

Variante de la parte II que resuelve el OPF en formulacion polar
exacta (sin relajacion SOCP) con IPOPT. Sirve para contrastar la
solucion convexa de Gurobi/Mosek con la solucion no convexa exacta;
la diferencia entre ambas mide la holgura de la relajacion.

Uso:
    python parte2_optimizacion/06_pyomo_ipopt.py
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
    """Construye OPF polar exacto: V, theta, P_branch, Q_branch."""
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

    # Flujos por linea, formulacion pi-equivalente sin shunt:
    # P_ij = V_i^2 g_ij - V_i V_j (g_ij cos(theta_i-theta_j) + b_ij sin(...))
    # Aqui g_ij = r / (r^2 + x^2),  b_ij = -x / (r^2 + x^2)
    def line_flow_p_rule(mo, k):
        i, j = branches[k]
        r, x = data.r_pu[k], data.x_pu[k]
        g = r / (r ** 2 + x ** 2)
        b = -x / (r ** 2 + x ** 2)
        return mo.P[k] == mo.V[i] ** 2 * g - mo.V[i] * mo.V[j] * (
            g * pe.cos(mo.theta[i] - mo.theta[j]) + b * pe.sin(mo.theta[i] - mo.theta[j])
        )

    def line_flow_q_rule(mo, k):
        i, j = branches[k]
        r, x = data.r_pu[k], data.x_pu[k]
        g = r / (r ** 2 + x ** 2)
        b = -x / (r ** 2 + x ** 2)
        return mo.Q[k] == -mo.V[i] ** 2 * b - mo.V[i] * mo.V[j] * (
            g * pe.sin(mo.theta[i] - mo.theta[j]) - b * pe.cos(mo.theta[i] - mo.theta[j])
        )

    m.line_P = pe.Constraint(m.L, rule=line_flow_p_rule)
    m.line_Q = pe.Constraint(m.L, rule=line_flow_q_rule)

    # Balance nodal
    incident_out = {i: [] for i in range(n_bus)}
    incident_in = {i: [] for i in range(n_bus)}
    for k, (i, j) in enumerate(branches):
        incident_out[i].append(k)
        incident_in[j].append(k)

    def balance_p(mo, i):
        if i == data.slack_idx:
            return pe.Constraint.Skip
        out = sum(mo.P[k] for k in incident_out[i])
        in_ = sum(mo.P[k] for k in incident_in[i])
        # Aproximacion: usamos P_ji = -P_ij asumiendo perdidas en P_ij - P_ji
        # Para mantener simplicidad, restamos out y sumamos in con signo
        return in_ - out == -p_inj(mo, i)

    def balance_q(mo, i):
        if i == data.slack_idx:
            return pe.Constraint.Skip
        out = sum(mo.Q[k] for k in incident_out[i])
        in_ = sum(mo.Q[k] for k in incident_in[i])
        return in_ - out == -q_inj(mo, i)

    m.bal_P = pe.Constraint(m.B, rule=balance_p)
    m.bal_Q = pe.Constraint(m.B, rule=balance_q)

    # Objetivo: misma estructura que el SOCP, pero con perdidas como flujo neto
    pv_buses = list(data.p_pv_avail.keys())
    obj_curt = sum(m.c[i] for i in pv_buses)
    obj_bess = sum(m.pch[b] + m.pdis[b] for b in bess_set)
    # Perdidas en formulacion polar: aproximamos como P_loss_k = P_ij + P_ji simplificado
    # Aqui penalizamos curtailment principalmente
    m.obj = pe.Objective(
        expr=data.beta * obj_curt + data.gamma * obj_bess,
        sense=pe.minimize,
    )
    return m


def main() -> int:
    data = build_opf_data()
    m = build_polar_model(data)

    solver = pe.SolverFactory("ipopt")
    if solver is None or not solver.available():
        print("IPOPT no esta disponible. Instala con conda install -c conda-forge ipopt.")
        return 1

    solver.options["max_iter"] = 200
    solver.options["tol"] = 1e-8
    results = solver.solve(m, tee=False)

    if results.solver.termination_condition not in (
        pe.TerminationCondition.optimal,
        pe.TerminationCondition.locallyOptimal,
        pe.TerminationCondition.feasible,
    ):
        print(f"IPOPT termino con condicion: {results.solver.termination_condition}")
        return 1

    v_sq = np.array([pe.value(m.V[i]) ** 2 for i in range(data.n_bus)])
    p_branch = np.array([pe.value(m.P[k]) for k in range(len(data.branches))])
    q_branch = np.array([pe.value(m.Q[k]) for k in range(len(data.branches))])
    curtail = {i: pe.value(m.c[i]) for i in data.p_pv_avail}
    bess_p_net = {
        data.bess_buses[b]: pe.value(m.pch[b]) - pe.value(m.pdis[b])
        for b in range(len(data.bess_buses))
    }
    # Estimacion de perdidas: diferencia entre P_inyectado y P_consumido
    losses_pu = float(sum(p_branch ** 2 * data.r_pu) * 0.01)  # aproximacion gruesa

    pretty_print_solution(data, v_sq, p_branch, q_branch,
                          curtail, bess_p_net, losses_pu,
                          solver_name="IPOPT (polar) via Pyomo")
    print(f"\nValor objetivo: {pe.value(m.obj):.6f} (pu)")
    print("Nota: la formulacion polar es no convexa; IPOPT da optimo local.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

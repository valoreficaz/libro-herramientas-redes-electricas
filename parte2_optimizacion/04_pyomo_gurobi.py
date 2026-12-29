"""OPF SOCP con Pyomo + Gurobi sobre la red de cinco nudos del libro.

Construye la formulacion de DistFlow en su relajacion conica y la
resuelve con Gurobi a traves de Pyomo. Requiere que ``gurobipy`` este
instalado y que la licencia academica este activa.

Uso:
    python3 parte2_optimizacion/04_pyomo_gurobi.py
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


def build_pyomo_model(data) -> pe.ConcreteModel:
    """Construye el modelo Pyomo del OPF SOCP."""
    m = pe.ConcreteModel(name="OPF_DistFlow_SOCP")

    n_bus = data.n_bus
    branches = data.branches
    n_branch = len(branches)

    # Conjuntos
    m.B = pe.RangeSet(0, n_bus - 1)
    m.L = pe.RangeSet(0, n_branch - 1)

    # Variables
    m.v = pe.Var(m.B, within=pe.NonNegativeReals,
                 bounds=lambda mo, i: (data.v_min_sq, data.v_max_sq))
    m.l = pe.Var(m.L, within=pe.NonNegativeReals,
                 bounds=lambda mo, k: (0.0, data.i_max_pu[k] ** 2))
    m.P = pe.Var(m.L, within=pe.Reals)
    m.Q = pe.Var(m.L, within=pe.Reals)

    # PV curtailment (solo en nudos con PV disponible)
    pv_buses = list(data.p_pv_avail.keys())
    m.c = pe.Var(pv_buses, within=pe.NonNegativeReals,
                 bounds=lambda mo, i: (0.0, data.p_pv_avail[i]))

    # BESS: variables de carga y descarga
    bess_set = list(range(len(data.bess_buses)))
    m.pch = pe.Var(bess_set, within=pe.NonNegativeReals,
                   bounds=lambda mo, b: (0.0, data.bess_p_max[b]))
    m.pdis = pe.Var(bess_set, within=pe.NonNegativeReals,
                    bounds=lambda mo, b: (0.0, data.bess_p_max[b]))

    # Slack: fijar tension al nudo slack
    m.slack_v = pe.Constraint(expr=m.v[data.slack_idx] == data.v_slack_sq)

    # Inyeccion neta por nudo
    def net_p_injection(mo, i):
        p_inj = -data.p_load[i]
        if i in data.p_pv_avail:
            p_inj += data.p_pv_avail[i] - mo.c[i]
        for b_idx, bus_i in enumerate(data.bess_buses):
            if bus_i == i:
                p_inj += mo.pdis[b_idx] - mo.pch[b_idx]
        return p_inj

    def net_q_injection(mo, i):
        return -data.q_load[i]

    # Balance de potencia DistFlow:
    # sum_{(i,j) in branches saliendo de i} P_ij - sum_{(k,i)} (P_ki - r*l) = p_inj_i
    incident_out: dict[int, list[int]] = {i: [] for i in range(n_bus)}
    incident_in: dict[int, list[int]] = {i: [] for i in range(n_bus)}
    for k, (i, j) in enumerate(branches):
        incident_out[i].append(k)
        incident_in[j].append(k)

    def power_balance_p_rule(mo, i):
        if i == data.slack_idx:
            return pe.Constraint.Skip
        out_flow = sum(mo.P[k] for k in incident_out[i])
        in_flow = sum(mo.P[k] - data.r_pu[k] * mo.l[k] for k in incident_in[i])
        return in_flow - out_flow == -net_p_injection(mo, i)

    def power_balance_q_rule(mo, i):
        if i == data.slack_idx:
            return pe.Constraint.Skip
        out_flow = sum(mo.Q[k] for k in incident_out[i])
        in_flow = sum(mo.Q[k] - data.x_pu[k] * mo.l[k] for k in incident_in[i])
        return in_flow - out_flow == -net_q_injection(mo, i)

    m.balance_P = pe.Constraint(m.B, rule=power_balance_p_rule)
    m.balance_Q = pe.Constraint(m.B, rule=power_balance_q_rule)

    # Caida de tension
    def voltage_drop_rule(mo, k):
        i, j = branches[k]
        r, x = data.r_pu[k], data.x_pu[k]
        return mo.v[j] == mo.v[i] - 2 * (r * mo.P[k] + x * mo.Q[k]) + (r ** 2 + x ** 2) * mo.l[k]

    m.voltage_drop = pe.Constraint(m.L, rule=voltage_drop_rule)

    # Restriccion conica de relajacion: P^2 + Q^2 <= v_i * l_ij
    # Pyomo permite escribirla como QP convexa: P^2 + Q^2 <= v_i * l_ij
    # Gurobi acepta cuadraticas convexas con QCP/QCPDual = 2.
    def cone_rule(mo, k):
        i, _ = branches[k]
        return mo.P[k] ** 2 + mo.Q[k] ** 2 <= mo.v[i] * mo.l[k]

    m.cone = pe.Constraint(m.L, rule=cone_rule)

    # Objetivo
    pv_buses = list(data.p_pv_avail.keys())
    obj_loss = sum(data.r_pu[k] * m.l[k] for k in m.L)
    obj_curt = sum(m.c[i] for i in pv_buses)
    obj_bess = sum(m.pch[b] + m.pdis[b] for b in bess_set)
    m.obj = pe.Objective(
        expr=data.alpha * obj_loss + data.beta * obj_curt + data.gamma * obj_bess,
        sense=pe.minimize,
    )

    return m


def main() -> int:
    data = build_opf_data()
    m = build_pyomo_model(data)

    solver = pe.SolverFactory("gurobi")
    if solver is None or not solver.available():
        print("Gurobi no esta disponible. Comprueba la licencia academica.")
        return 1

    # Para el QCP convexo, Gurobi necesita QCPMethod = 1 para extraer multiplicadores
    solver.options["NonConvex"] = 0
    solver.options["QCPDual"] = 1
    results = solver.solve(m, tee=False)

    if (results.solver.status != pe.SolverStatus.ok or
            results.solver.termination_condition != pe.TerminationCondition.optimal):
        print(f"Gurobi termino con condicion: {results.solver.termination_condition}")
        return 1

    # Recoger resultados
    v_sq = np.array([pe.value(m.v[i]) for i in range(data.n_bus)])
    p_branch = np.array([pe.value(m.P[k]) for k in range(len(data.branches))])
    q_branch = np.array([pe.value(m.Q[k]) for k in range(len(data.branches))])
    curtail = {i: pe.value(m.c[i]) for i in data.p_pv_avail}
    bess_p_net = {
        data.bess_buses[b]: pe.value(m.pch[b]) - pe.value(m.pdis[b])
        for b in range(len(data.bess_buses))
    }
    losses_pu = sum(data.r_pu[k] * pe.value(m.l[k]) for k in range(len(data.branches)))

    pretty_print_solution(data, v_sq, p_branch, q_branch,
                          curtail, bess_p_net, losses_pu,
                          solver_name="Gurobi via Pyomo")
    print(f"\nValor objetivo: {pe.value(m.obj):.6f} (pu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

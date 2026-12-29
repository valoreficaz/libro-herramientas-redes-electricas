"""OPF SOCP con CVXPY + Mosek sobre la red de cinco nudos del libro.

Misma formulacion DistFlow conica, ahora escrita con CVXPY. CVXPY es la
opcion mas legible para prototipar formulaciones convexas; el coste es
una capa mas de abstraccion que en algunas situaciones impide ajustar
parametros finos del solver.

Uso:
    python3 parte2_optimizacion/07_cvxpy_mosek.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import cvxpy as cp
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from opf_model import build_opf_data, pretty_print_solution  # noqa: E402


def solve_opf_cvxpy(data, solver: str = "MOSEK"):
    n_bus = data.n_bus
    branches = data.branches
    n_branch = len(branches)

    # Variables
    v = cp.Variable(n_bus, nonneg=True, name="v")
    l = cp.Variable(n_branch, nonneg=True, name="l")
    P = cp.Variable(n_branch, name="P")
    Q = cp.Variable(n_branch, name="Q")

    pv_buses = list(data.p_pv_avail.keys())
    c = cp.Variable(len(pv_buses), nonneg=True, name="c") if pv_buses else None

    n_bess = len(data.bess_buses)
    pch = cp.Variable(n_bess, nonneg=True, name="pch") if n_bess else None
    pdis = cp.Variable(n_bess, nonneg=True, name="pdis") if n_bess else None

    constraints = []

    # Cotas
    constraints += [v >= data.v_min_sq, v <= data.v_max_sq]
    constraints += [l <= data.i_max_pu ** 2]
    constraints += [v[data.slack_idx] == data.v_slack_sq]

    if pv_buses:
        for k, i in enumerate(pv_buses):
            constraints += [c[k] <= data.p_pv_avail[i]]
    if n_bess:
        constraints += [pch <= data.bess_p_max, pdis <= data.bess_p_max]

    # Inyeccion neta por nudo
    def p_inj(i):
        val = -data.p_load[i]
        if i in data.p_pv_avail:
            k = pv_buses.index(i)
            val += data.p_pv_avail[i] - c[k]
        for b_idx, bus_i in enumerate(data.bess_buses):
            if bus_i == i:
                val += pdis[b_idx] - pch[b_idx]
        return val

    def q_inj(i):
        return -data.q_load[i]

    # Estructura DistFlow
    incident_out = {i: [] for i in range(n_bus)}
    incident_in = {i: [] for i in range(n_bus)}
    for k, (i, j) in enumerate(branches):
        incident_out[i].append(k)
        incident_in[j].append(k)

    for i in range(n_bus):
        if i == data.slack_idx:
            continue
        out_P = sum(P[k] for k in incident_out[i]) if incident_out[i] else 0
        in_P = sum(P[k] - data.r_pu[k] * l[k] for k in incident_in[i]) if incident_in[i] else 0
        constraints += [in_P - out_P == -p_inj(i)]

        out_Q = sum(Q[k] for k in incident_out[i]) if incident_out[i] else 0
        in_Q = sum(Q[k] - data.x_pu[k] * l[k] for k in incident_in[i]) if incident_in[i] else 0
        constraints += [in_Q - out_Q == -q_inj(i)]

    # Caida de tension
    for k, (i, j) in enumerate(branches):
        r, x = data.r_pu[k], data.x_pu[k]
        constraints += [
            v[j] == v[i] - 2 * (r * P[k] + x * Q[k]) + (r ** 2 + x ** 2) * l[k]
        ]

    # Cono SOC: ||(2P, 2Q, l - v_i)||_2 <= l + v_i
    for k, (i, _) in enumerate(branches):
        constraints += [
            cp.SOC(l[k] + v[i], cp.vstack([2 * P[k], 2 * Q[k], l[k] - v[i]]))
        ]

    # Objetivo
    obj_loss = data.r_pu @ l
    obj_curt = cp.sum(c) if c is not None else 0
    obj_bess = (cp.sum(pch) + cp.sum(pdis)) if n_bess else 0
    objective = cp.Minimize(
        data.alpha * obj_loss + data.beta * obj_curt + data.gamma * obj_bess
    )

    problem = cp.Problem(objective, constraints)
    problem.solve(solver=solver, verbose=False)

    if problem.status not in ("optimal", "optimal_inaccurate"):
        raise RuntimeError(f"CVXPY status no optimo: {problem.status}")

    return {
        "v_sq": v.value,
        "P": P.value,
        "Q": Q.value,
        "l": l.value,
        "curtail": {i: c.value[k] for k, i in enumerate(pv_buses)} if pv_buses else {},
        "bess_p_net": {
            data.bess_buses[b]: pch.value[b] - pdis.value[b]
            for b in range(n_bess)
        } if n_bess else {},
        "objective": problem.value,
        "losses": float(data.r_pu @ l.value),
    }


def main() -> int:
    data = build_opf_data()
    try:
        sol = solve_opf_cvxpy(data, solver="MOSEK")
    except (cp.error.SolverError, RuntimeError) as exc:
        print(f"Error con MOSEK: {exc}. Reintentando con Clarabel...")
        sol = solve_opf_cvxpy(data, solver="CLARABEL")

    pretty_print_solution(
        data, sol["v_sq"], sol["P"], sol["Q"],
        sol["curtail"], sol["bess_p_net"], sol["losses"],
        solver_name="Mosek via CVXPY",
    )
    print(f"\nValor objetivo: {sol['objective']:.6f} (pu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

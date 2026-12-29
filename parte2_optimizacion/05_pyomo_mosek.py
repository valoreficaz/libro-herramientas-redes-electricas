"""OPF SOCP con Pyomo + Mosek sobre la red de cinco nudos del libro.

Construye la formulacion de DistFlow en su relajacion conica usando el
mismo modelo Pyomo que el script 04, pero la resuelve con Mosek a
traves de su solucion conica nativa. Es la combinacion recomendada en
el libro para subproblemas SOCP por su velocidad y soporte teorico
amplio.

Uso:
    python3 parte2_optimizacion/05_pyomo_mosek.py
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
from importlib import import_module
build_pyomo_model = import_module("04_pyomo_gurobi").build_pyomo_model


def main() -> int:
    data = build_opf_data()
    m = build_pyomo_model(data)

    # Mosek desde Pyomo: usar interfaz "mosek_direct" si esta disponible,
    # en caso contrario "mosek" via NEOS o exportar a LP/MPS. Aqui asumimos
    # instalacion local con licencia academica activa.
    solver = pe.SolverFactory("mosek_direct")
    if solver is None or not solver.available():
        # fallback al wrapper estandar
        solver = pe.SolverFactory("mosek")
    if solver is None or not solver.available():
        print("Mosek no esta disponible. Comprueba la licencia academica.")
        return 1

    results = solver.solve(m, tee=False)

    if (results.solver.status != pe.SolverStatus.ok or
            results.solver.termination_condition not in
            (pe.TerminationCondition.optimal, pe.TerminationCondition.feasible)):
        print(f"Mosek termino con condicion: {results.solver.termination_condition}")
        return 1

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
                          solver_name="Mosek via Pyomo")
    print(f"\nValor objetivo: {pe.value(m.obj):.6f} (pu)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

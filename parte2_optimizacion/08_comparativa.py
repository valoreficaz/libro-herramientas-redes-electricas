"""Tabla comparativa de OPF con seis combinaciones de stack.

Ejecuta los scripts Python 04, 05, 06 y 07 y agrega los resultados en
una sola tabla. Los scripts MATLAB 01, 02 y 03 deben ejecutarse aparte y
sus resultados se introducen manualmente si se quiere incluirlos.

Uso:
    python parte2_optimizacion/08_comparativa.py
"""

from __future__ import annotations

import importlib
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from opf_model import build_opf_data  # noqa: E402

GUROBI_MOD = importlib.import_module("04_pyomo_gurobi")
MOSEK_MOD  = importlib.import_module("05_pyomo_mosek")
IPOPT_MOD  = importlib.import_module("06_pyomo_ipopt")
CVXPY_MOD  = importlib.import_module("07_cvxpy_mosek")
HIGHS_MOD  = importlib.import_module("10_pyomo_highs_lineal")


def time_call(fn, *args, **kwargs):
    t0 = time.perf_counter()
    rc = fn(*args, **kwargs)
    t1 = time.perf_counter()
    return rc, t1 - t0


def main() -> int:
    data = build_opf_data()

    rows = []

    # 1) Pyomo + Gurobi
    try:
        m = GUROBI_MOD.build_pyomo_model(data)
        import pyomo.environ as pe
        solver = pe.SolverFactory("gurobi")
        t0 = time.perf_counter()
        results = solver.solve(m, tee=False)
        dt = time.perf_counter() - t0
        rows.append({
            "Solver": "Gurobi", "Interfaz": "Pyomo", "Tipo": "SOCP",
            "Obj": float(pe.value(m.obj)),
            "Tiempo_s": dt,
            "Estado": str(results.solver.termination_condition),
        })
    except Exception as e:  # noqa: BLE001
        rows.append({"Solver": "Gurobi", "Interfaz": "Pyomo", "Tipo": "SOCP",
                     "Obj": None, "Tiempo_s": None, "Estado": f"FAIL: {e}"})

    # 2) Pyomo + Mosek
    try:
        m = GUROBI_MOD.build_pyomo_model(data)  # mismo modelo
        import pyomo.environ as pe
        solver = pe.SolverFactory("mosek_direct")
        if not solver.available():
            solver = pe.SolverFactory("mosek")
        t0 = time.perf_counter()
        results = solver.solve(m, tee=False)
        dt = time.perf_counter() - t0
        rows.append({
            "Solver": "Mosek", "Interfaz": "Pyomo", "Tipo": "SOCP",
            "Obj": float(pe.value(m.obj)),
            "Tiempo_s": dt,
            "Estado": str(results.solver.termination_condition),
        })
    except Exception as e:  # noqa: BLE001
        rows.append({"Solver": "Mosek", "Interfaz": "Pyomo", "Tipo": "SOCP",
                     "Obj": None, "Tiempo_s": None, "Estado": f"FAIL: {e}"})

    # 3) Pyomo + IPOPT (polar, no convexo)
    try:
        m = IPOPT_MOD.build_polar_model(data)
        import pyomo.environ as pe
        solver = pe.SolverFactory("ipopt")
        t0 = time.perf_counter()
        results = solver.solve(m, tee=False)
        dt = time.perf_counter() - t0
        rows.append({
            "Solver": "IPOPT", "Interfaz": "Pyomo", "Tipo": "NLP polar",
            "Obj": float(pe.value(m.obj)),
            "Tiempo_s": dt,
            "Estado": str(results.solver.termination_condition),
        })
    except Exception as e:  # noqa: BLE001
        rows.append({"Solver": "IPOPT", "Interfaz": "Pyomo", "Tipo": "NLP polar",
                     "Obj": None, "Tiempo_s": None, "Estado": f"FAIL: {e}"})

    # 4) CVXPY + Mosek
    try:
        t0 = time.perf_counter()
        sol = CVXPY_MOD.solve_opf_cvxpy(data, solver="MOSEK")
        dt = time.perf_counter() - t0
        rows.append({
            "Solver": "Mosek", "Interfaz": "CVXPY", "Tipo": "SOCP",
            "Obj": sol["objective"], "Tiempo_s": dt, "Estado": "optimal",
        })
    except Exception as e:  # noqa: BLE001
        rows.append({"Solver": "Mosek", "Interfaz": "CVXPY", "Tipo": "SOCP",
                     "Obj": None, "Tiempo_s": None, "Estado": f"FAIL: {e}"})

    # 5) CVXPY + Clarabel (libre, sin licencia; sustituye a ECOS, que CVXPY ya no instala)
    try:
        t0 = time.perf_counter()
        sol = CVXPY_MOD.solve_opf_cvxpy(data, solver="CLARABEL")
        dt = time.perf_counter() - t0
        rows.append({
            "Solver": "Clarabel", "Interfaz": "CVXPY", "Tipo": "SOCP",
            "Obj": sol["objective"], "Tiempo_s": dt, "Estado": "optimal",
        })
    except Exception as e:  # noqa: BLE001
        rows.append({"Solver": "Clarabel", "Interfaz": "CVXPY", "Tipo": "SOCP",
                     "Obj": None, "Tiempo_s": None, "Estado": f"FAIL: {e}"})

    # 6) Pyomo + HiGHS con DistFlow linealizado (libre). Su objetivo no
    #    incluye perdidas y no es comparable con los anteriores.
    try:
        import pyomo.environ as pe
        m = HIGHS_MOD.build_model(data)
        solver = pe.SolverFactory("appsi_highs")
        t0 = time.perf_counter()
        results = solver.solve(m)
        dt = time.perf_counter() - t0
        rows.append({
            "Solver": "HiGHS", "Interfaz": "Pyomo", "Tipo": "LP lineal",
            "Obj": float(pe.value(m.obj)), "Tiempo_s": dt,
            "Estado": str(results.solver.termination_condition),
        })
    except Exception as e:  # noqa: BLE001
        rows.append({"Solver": "HiGHS", "Interfaz": "Pyomo", "Tipo": "LP lineal",
                     "Obj": None, "Tiempo_s": None, "Estado": f"FAIL: {e}"})

    df = pd.DataFrame(rows)
    print("Comparativa OPF parte II")
    print("=========================")
    print(df.to_string(index=False, float_format="%.5f"))
    df.to_csv(ROOT / "figs" / "p2_comparativa.csv", index=False)
    print()
    print(f"Resultados guardados en {ROOT / 'figs' / 'p2_comparativa.csv'}")
    print()
    print("Nota: los scripts MATLAB 01, 02 y 03 deben ejecutarse en MATLAB.")
    print("Sus resultados pueden anadirse manualmente a la tabla para una")
    print("comparativa completa de las seis combinaciones del libro.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

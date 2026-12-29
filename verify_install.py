"""Comprobacion de la instalacion del entorno del libro.

Importa cada libreria, resuelve un problema minimo con cada solver libre
a traves de la capa de modelado que lo usa en el libro e imprime una
tabla con el estado de cada componente. Gurobi y Mosek son opcionales:
si no estan instalados aparecen como OPCIONAL y la comprobacion no falla.

Uso, desde la raiz del repositorio y con el entorno activado:
    python3 verify_install.py
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from typing import Callable, Optional


@dataclass
class Check:
    component: str
    status: str            # "OK", "FALTA", "ERROR", "OPCIONAL"
    detail: Optional[str] = None
    optional: bool = False


def check_module(module_name: str, version_attr: str = "__version__") -> Check:
    try:
        mod = importlib.import_module(module_name)
        return Check(module_name, "OK", str(getattr(mod, version_attr, "version desconocida")))
    except ImportError as exc:
        return Check(module_name, "FALTA", str(exc))
    except Exception as exc:  # noqa: BLE001
        return Check(module_name, "ERROR", str(exc))


def _run(component: str, fn: Callable[[], str], optional: bool = False) -> Check:
    """Ejecuta una prueba de solver y la convierte en una fila de la tabla."""
    try:
        return Check(component, "OK", fn(), optional)
    except ImportError as exc:
        return Check(component, "OPCIONAL" if optional else "FALTA", str(exc), optional)
    except Exception as exc:  # noqa: BLE001
        return Check(component, "ERROR", str(exc), optional)


# --- solvers libres -----------------------------------------------------------
def _highs_pyomo() -> str:
    """Programa lineal min x, x >= 1, con HiGHS desde Pyomo."""
    import pyomo.environ as pe
    m = pe.ConcreteModel()
    m.x = pe.Var(within=pe.NonNegativeReals)
    m.c = pe.Constraint(expr=m.x >= 1.0)
    m.o = pe.Objective(expr=m.x)
    pe.SolverFactory("appsi_highs").solve(m)
    return f"x = {pe.value(m.x):.4f} (esperado 1)"


def _ipopt_pyomo() -> str:
    """Programa no lineal min (x - 2)^2, x <= 1, con Ipopt desde Pyomo."""
    import pyomo.environ as pe
    solver = pe.SolverFactory("ipopt")
    if not solver.available(exception_flag=False):
        raise ImportError("Pyomo no encuentra el ejecutable ipopt; ver el paso 1")
    m = pe.ConcreteModel()
    m.x = pe.Var(initialize=0.0)
    m.c = pe.Constraint(expr=m.x <= 1.0)
    m.o = pe.Objective(expr=(m.x - 2.0) ** 2)
    solver.solve(m)
    return f"x = {pe.value(m.x):.4f} (esperado 1)"


def _cvxpy_solver(name: str) -> Callable[[], str]:
    """Programa cuadratico min (x - 2)^2, x <= 1, con un solver de CVXPY."""
    def fn() -> str:
        import cvxpy as cp
        if name not in cp.installed_solvers():
            raise ImportError(f"CVXPY no encuentra {name}")
        x = cp.Variable()
        p = cp.Problem(cp.Minimize(cp.square(x - 2.0)), [x <= 1.0])
        p.solve(solver=name)
        return f"x = {float(x.value):.4f} (esperado 1)"
    return fn


def _clarabel_cone() -> str:
    """Cono de segundo orden min t, ||(3, 4)|| <= t, con Clarabel."""
    import cvxpy as cp
    t = cp.Variable()
    p = cp.Problem(cp.Minimize(t), [cp.SOC(t, cp.hstack([3.0, 4.0]))])
    p.solve(solver=cp.CLARABEL)
    return f"t = {float(t.value):.4f} (esperado 5)"


# --- solvers comerciales opcionales ------------------------------------------
def _gurobi() -> str:
    import gurobipy as gp
    m = gp.Model("prueba")
    m.setParam("OutputFlag", 0)
    x = m.addVar(lb=0.0)
    m.setObjective(x, gp.GRB.MINIMIZE)
    m.addConstr(x >= 1.0)
    m.optimize()
    return f"objetivo = {m.ObjVal} (esperado 1)"


def _mosek() -> str:
    import mosek
    with mosek.Env() as env, env.Task(0, 1) as task:
        task.appendvars(1)
        task.putvarbound(0, mosek.boundkey.lo, 1.0, +1.0e30)
        task.putcj(0, 1.0)
        task.putobjsense(mosek.objsense.minimize)
        task.optimize()
        return f"objetivo = {task.getprimalobj(mosek.soltype.bas):.4f} (esperado 1)"


def main() -> int:
    checks = [
        check_module("numpy"),
        check_module("scipy"),
        check_module("pandas"),
        check_module("matplotlib"),
        check_module("pandapower"),
        check_module("opendssdirect"),
        check_module("networkx"),
        check_module("pyomo"),
        check_module("cvxpy"),
        check_module("highspy"),
        check_module("torch"),
        check_module("gymnasium"),
        check_module("stable_baselines3"),
        check_module("cvxpylayers"),
        _run("HiGHS desde Pyomo", _highs_pyomo),
        _run("Ipopt desde Pyomo", _ipopt_pyomo),
        _run("OSQP desde CVXPY", _cvxpy_solver("OSQP")),
        _run("Clarabel desde CVXPY", _cvxpy_solver("CLARABEL")),
        _run("Clarabel, cono", _clarabel_cone),
        _run("Gurobi (opcional)", _gurobi, optional=True),
        _run("Mosek (opcional)", _mosek, optional=True),
    ]

    obligatorios = [c for c in checks if not c.optional]
    n_ok = sum(1 for c in obligatorios if c.status == "OK")
    print(f"Entorno del libro: {n_ok} de {len(obligatorios)} componentes obligatorios OK")
    print("-" * 78)
    marcas = {"OK": "[ok]", "FALTA": "[no]", "ERROR": "[!!]", "OPCIONAL": "[--]"}
    for c in checks:
        print(f"  {marcas[c.status]} {c.component:<24s}  {c.detail or ''}")
    return 0 if n_ok == len(obligatorios) else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""OPF DistFlow conico con CVXPY + Clarabel sobre la red de cinco nudos.

Version libre del ejemplo 2 de la seccion sobre los ejemplos de
optimizacion del libro. Usa exactamente el mismo modelo que
07_cvxpy_mosek.py y solo cambia el solver: Clarabel, solver conico de
punto interior que CVXPY instala consigo. No necesita ninguna licencia.

Uso:
    python3 parte2_optimizacion/09_cvxpy_clarabel.py
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from opf_model import build_opf_data, pretty_print_solution  # noqa: E402

# El modulo 07 empieza por un digito y no se puede importar con import
_spec = importlib.util.spec_from_file_location("cvxpy_opf", HERE / "07_cvxpy_mosek.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
solve_opf_cvxpy = _mod.solve_opf_cvxpy


def main() -> int:
    data = build_opf_data()
    sol = solve_opf_cvxpy(data, solver="CLARABEL")
    pretty_print_solution(
        data, sol["v_sq"], sol["P"], sol["Q"],
        sol["curtail"], sol["bess_p_net"], sol["losses"],
        solver_name="Clarabel via CVXPY",
    )
    print(f"\nValor objetivo: {sol['objective']:.6f} (pu)")
    # Holgura del cono en cada rama: cero si la relajacion es exacta
    holgura = [sol["v_sq"][i] * sol["l"][k] - sol["P"][k] ** 2 - sol["Q"][k] ** 2
               for k, (i, _) in enumerate(data.branches)]
    print(f"Holgura maxima del cono: {max(holgura):.2e} pu")
    return 0


if __name__ == "__main__":
    sys.exit(main())

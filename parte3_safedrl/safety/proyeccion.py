"""Capa de seguridad por proyeccion del alimentador del libro.

Dada la accion que propone el agente, u_prop, la capa devuelve la accion
admisible mas cercana resolviendo el programa cuadratico del capitulo de
aprendizaje por refuerzo seguro:

    min_u  || u - u_prop ||^2
    s.a.   u_min <= u <= u_max
           V_min <= V0 + S D (u - u0) <= V_max

V0 son las tensiones de la hora que se va a decidir con la accion de
referencia u0 = 0 (bateria parada y ningun recorte), S es la matriz de
sensibilidades en ese mismo punto (modulo sensibilidades.py) y D pasa la
accion normalizada a inyecciones en pu.

Si ninguna accion dentro de las cotas lleva todas las tensiones predichas
a la banda, la capa relaja las restricciones de tension con holguras
penalizadas, devuelve la accion que menos viola y marca la hora como no
garantizada.

El problema es tan pequenio que cualquier solver de programas cuadraticos
da la misma solucion. Se usa Clarabel, libre e instalado con CVXPY.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Tuple

import cvxpy as cp
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from data import network_5bus as nw  # noqa: E402

N_NUDOS = 5      # nudos de baja tension
N_ACCION = 3     # bateria, recorte PV nudo 3, recorte PV nudo 2


class CapaProyeccion:
    """Proyecta la accion del agente sobre el conjunto de acciones seguras."""

    def __init__(self, penalizacion: float = 1e4, solver: str = cp.CLARABEL):
        self.solver = solver
        self.u = cp.Variable(N_ACCION, name="u")
        self.u_prop = cp.Parameter(N_ACCION, name="u_prop")
        self.u_min = cp.Parameter(N_ACCION, name="u_min")
        self.u_max = cp.Parameter(N_ACCION, name="u_max")
        self.V0 = cp.Parameter(N_NUDOS, name="V0")
        self.M = cp.Parameter((N_NUDOS, N_ACCION), name="SD")   # M = S D

        V = self.V0 + self.M @ self.u              # tension predicha, u0 = 0
        distancia = cp.sum_squares(self.u - self.u_prop)
        cotas = [self.u >= self.u_min, self.u <= self.u_max]

        # Problema estricto: tensiones predichas dentro de la banda
        self.estricto = cp.Problem(
            cp.Minimize(distancia),
            cotas + [V >= nw.V_MIN_PU, V <= nw.V_MAX_PU])

        # Problema relajado: holguras penalizadas, siempre factible
        h = cp.Variable(N_NUDOS, nonneg=True, name="holgura")
        self.relajado = cp.Problem(
            cp.Minimize(distancia + penalizacion * cp.sum(h)),
            cotas + [V >= nw.V_MIN_PU - h, V <= nw.V_MAX_PU + h])

    def proyectar(self, u_prop: np.ndarray, V0: np.ndarray, S: np.ndarray,
                  D: np.ndarray, u_min: np.ndarray,
                  u_max: np.ndarray) -> Tuple[np.ndarray, dict]:
        """Devuelve la accion proyectada y un diccionario de diagnostico."""
        u_prop = np.asarray(u_prop, dtype=float)
        self.u_prop.value = np.clip(u_prop, u_min, u_max)
        self.u_min.value = np.asarray(u_min, dtype=float)
        self.u_max.value = np.asarray(u_max, dtype=float)
        self.V0.value = np.asarray(V0, dtype=float)
        self.M.value = np.asarray(S, dtype=float) @ np.asarray(D, dtype=float)

        self.estricto.solve(solver=self.solver)
        garantizada = self.estricto.status == cp.OPTIMAL
        if not garantizada:
            self.relajado.solve(solver=self.solver)

        u = np.clip(self.u.value, u_min, u_max)
        V_pred = self.V0.value + self.M.value @ u
        info = {
            "garantizada": garantizada,
            "proyectada": bool(np.linalg.norm(u - u_prop) > 1e-6),
            # Causa de la correccion: las cotas de la accion (bateria llena,
            # vacia o a su potencia maxima) o la banda de tension
            "por_cotas": bool(np.linalg.norm(self.u_prop.value - u_prop) > 1e-3),
            "por_tension": bool(np.linalg.norm(u - self.u_prop.value) > 1e-3),
            "distancia": float(np.linalg.norm(u - u_prop)),
            "v_predicha": V_pred,
        }
        return u, info


# --------------------------- prueba ---------------------------------------
if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore")
    from parte3_safedrl.env.env_5bus_curtailment import FiveBusCurtailmentEnv
    from parte3_safedrl.safety.sensibilidades import por_jacobiano, tensiones_bt

    env = FiveBusCurtailmentEnv(seed=0, stochastic=False)
    capa = CapaProyeccion()
    for hora, u_prop in ((13, [0.0, 0.0, 0.0]), (20, [0.0, 0.0, 0.0])):
        env.reset()
        env.ir_a_hora(hora)
        net = env.red_en_referencia()
        V0, S = tensiones_bt(net), por_jacobiano(net)
        u_min, u_max = env.cotas_accion()
        u, info = capa.proyectar(np.array(u_prop), V0, S, env.matriz_D(), u_min, u_max)
        _, _, _, _, paso = env.step(u.astype(np.float32))
        print(f"{hora} h  propuesta {np.round(u_prop, 3)}  proyectada {np.round(u, 3)}"
              f"  garantizada {info['garantizada']}")
        print(f"      V0        {np.round(V0, 3)}")
        print(f"      predicha  {np.round(info['v_predicha'], 3)}")
        print(f"      real      {np.round(paso['v_bt_pu'], 3)}")

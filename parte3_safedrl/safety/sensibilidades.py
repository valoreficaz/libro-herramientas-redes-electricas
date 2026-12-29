"""Matriz de sensibilidades de la tension respecto de las inyecciones.

Calcula S[i, j] = d|V_i| / d p_j, la variacion del modulo de la tension
del nudo de baja tension i, en pu, por cada pu de potencia activa
inyectada en el punto de control j, con el resto de inyecciones y la
tension de la red de media tension fijas. Es la matriz que usa la capa
de proyeccion del capitulo de aprendizaje por refuerzo seguro.

El modulo ofrece tres calculos, los mismos que explica el capitulo:

- ``por_diferencias_finitas``: diferencias centradas con pandapower,
  dos flujos de cargas por punto de control. Es el calculo mas facil
  de entender y de comprobar.
- ``por_jacobiano``: el bloque de la inversa del jacobiano del flujo de
  cargas que liga los modulos de tension con las potencias activas. No
  necesita flujos de cargas adicionales, porque reutiliza el jacobiano
  que pandapower acaba de construir, y por eso es el que usa la capa
  durante el entrenamiento.
- ``aproximada``: la forma cerrada del DistFlow linealizado para un
  alimentador radial, S[i, j] = resistencia del camino comun entre la
  cabecera, el nudo i y el punto de control j.

Ejecutado como programa, reproduce la tabla del capitulo que compara la
matriz exacta a las 13 h y a las 20 h con la aproximada, y comprueba
que las diferencias finitas y el jacobiano dan lo mismo:

    python3 parte3_safedrl/safety/sensibilidades.py
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Sequence

import numpy as np
import pandapower as pp
from scipy.sparse.linalg import spsolve

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from data import network_5bus as nw  # noqa: E402

# Nudos de baja tension observados por la capa, en este orden
NUDOS_BT: List[str] = ["Bus1", "Bus2", "Bus3", "Bus4", "Bus5"]
# Puntos de control, en el orden de la accion: bateria, PV grande, PV pequenia
PUNTOS_CONTROL: List[str] = ["Bus4", "Bus3", "Bus2"]


def _indices(net, nombres: Sequence[str]) -> List[int]:
    """Indices de pandapower de los nudos con esos nombres."""
    por_nombre = {nombre: idx for idx, nombre in net.bus["name"].items()}
    return [int(por_nombre[n]) for n in nombres]


def tensiones_bt(net) -> np.ndarray:
    """Modulos de tension, en pu, de los nudos de baja tension tras runpp."""
    return net.res_bus.loc[_indices(net, NUDOS_BT), "vm_pu"].to_numpy()


def por_diferencias_finitas(net, delta_pu: float = 1e-3) -> np.ndarray:
    """Matriz exacta por diferencias centradas en el estado actual de net.

    Anade una inyeccion de prueba en cada punto de control, la sube y la
    baja en delta_pu (pu de S_base) y resuelve el flujo de cargas. Al
    terminar retira la inyeccion de prueba y deja net con el flujo del
    estado de partida.
    """
    delta_mw = delta_pu * net.sn_mva
    sonda = pp.create_sgen(net, bus=_indices(net, PUNTOS_CONTROL)[0],
                           p_mw=0.0, q_mvar=0.0, name="sonda")
    S = np.zeros((len(NUDOS_BT), len(PUNTOS_CONTROL)))
    try:
        for j, bus in enumerate(_indices(net, PUNTOS_CONTROL)):
            net.sgen.at[sonda, "bus"] = bus
            net.sgen.at[sonda, "p_mw"] = +delta_mw
            pp.runpp(net, numba=False, tolerance_mva=1e-10)
            v_mas = tensiones_bt(net)
            net.sgen.at[sonda, "p_mw"] = -delta_mw
            pp.runpp(net, numba=False, tolerance_mva=1e-10)
            v_menos = tensiones_bt(net)
            S[:, j] = (v_mas - v_menos) / (2.0 * delta_pu)
    finally:
        net.sgen.drop(sonda, inplace=True)
        pp.runpp(net, numba=False)
    return S


def por_jacobiano(net) -> np.ndarray:
    """Matriz exacta a partir del jacobiano del ultimo flujo de cargas.

    Newton-Raphson resuelve J [d_theta; d_V] = [d_P; d_Q]. Una inyeccion
    unitaria de potencia activa en el nudo j es el segundo miembro e_j, y
    las sensibilidades son las filas de d_V de la solucion.

    Usa estructuras internas de pandapower (net._ppc), que pueden cambiar
    de una version a otra; por eso el programa principal lo compara con
    las diferencias finitas.
    """
    interno = net._ppc["internal"]
    J = interno["J"].tocsc()
    pv, pq = interno["pv"], interno["pq"]
    pvpq = np.r_[pv, pq]
    n_pvpq = len(pvpq)
    lookup = net._pd2ppc_lookups["bus"]

    fila_p = {int(b): k for k, b in enumerate(pvpq)}           # filas de P
    col_v = {int(b): n_pvpq + k for k, b in enumerate(pq)}    # columnas de |V|

    S = np.zeros((len(NUDOS_BT), len(PUNTOS_CONTROL)))
    for j, bus_j in enumerate(_indices(net, PUNTOS_CONTROL)):
        e = np.zeros(J.shape[0])
        e[fila_p[int(lookup[bus_j])]] = 1.0
        dx = spsolve(J, e)
        for i, bus_i in enumerate(_indices(net, NUDOS_BT)):
            S[i, j] = dx[col_v[int(lookup[bus_i])]]
    return S


def aproximada() -> np.ndarray:
    """Forma cerrada del DistFlow linealizado: resistencia del camino comun.

    Se desprecian las perdidas y se toman tensiones proximas a 1 pu. La
    resistencia del transformador se toma de su tension de cortocircuito
    resistiva, en pu de su propia potencia, pasada a la base del sistema.
    """
    z_base = nw.V_BASE_LV_KV ** 2 / nw.S_BASE_MVA
    t = nw.TRAFO
    r_trafo = t.vkr_percent / 100.0 * nw.S_BASE_MVA / t.sn_mva

    # Camino desde la cabecera: lista de (nudo, resistencia acumulada)
    r_acum: Dict[str, float] = {t.lv_bus: r_trafo}
    camino: Dict[str, List[str]] = {t.lv_bus: [t.lv_bus]}
    pendientes = list(nw.LINES)
    while pendientes:
        for ln in list(pendientes):
            if ln.from_bus in r_acum:
                r_acum[ln.to_bus] = r_acum[ln.from_bus] + ln.r_ohm_per_km * ln.length_km / z_base
                camino[ln.to_bus] = camino[ln.from_bus] + [ln.to_bus]
                pendientes.remove(ln)

    S = np.zeros((len(NUDOS_BT), len(PUNTOS_CONTROL)))
    for i, ni in enumerate(NUDOS_BT):
        for j, nj in enumerate(PUNTOS_CONTROL):
            comunes = [n for n in camino[ni] if n in camino[nj]]
            S[i, j] = r_acum[comunes[-1]]
    return S


# --------------------------- tabla del capitulo -----------------------------
if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore")
    from parte3_safedrl.env.env_5bus_curtailment import FiveBusCurtailmentEnv

    S_aprox = aproximada()
    env = FiveBusCurtailmentEnv(seed=0, stochastic=False)
    exactas = {}
    for hora in (13, 20):
        env.reset()
        env.ir_a_hora(hora)
        net = env.red_en_referencia()
        S_df = por_diferencias_finitas(net)
        S_jac = por_jacobiano(net)
        dif = np.max(np.abs(S_df - S_jac))
        print(f"{hora} h: diferencia maxima entre diferencias finitas y jacobiano = {dif:.1e} pu/pu")
        exactas[hora] = S_df

    print()
    print("Sensibilidades en pu de tension por pu de potencia activa inyectada")
    print(f"{'':6s}{'Bateria, nudo 4':^26s}{'Fotovoltaica, nudo 3':^26s}")
    print(f"{'Nudo':6s}" + "  aprox.    13 h    20 h " * 2)
    for i, nudo in enumerate(NUDOS_BT):
        fila = f"{nudo[-1]:6s}"
        for j in (0, 1):
            fila += f"  {S_aprox[i, j]:6.3f}  {exactas[13][i, j]:6.3f}  {exactas[20][i, j]:6.3f} "
        print(fila)

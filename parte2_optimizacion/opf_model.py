"""Modelo OPF SOCP de DistFlow comun a los scripts de la parte III del libro.

Este modulo construye una formulacion de flujo de potencia optimo para
la red radial de cinco nudos en su relajacion conica de Baran-Wu. La
formulacion es convexa y puede resolverse con cualquier solver SOCP
estandar (Mosek, Gurobi, Clarabel) y, en su version sin relajacion, con
solvers NLP como Ipopt.

Variables principales:
    v[i]    = |V_i|^2          tension al cuadrado en el nudo i (pu^2)
    l[ij]   = |I_ij|^2         corriente al cuadrado en la linea ij (pu^2)
    P[ij]   = P_ij             flujo activo en la linea ij (pu)
    Q[ij]   = Q_ij             flujo reactivo en la linea ij (pu)
    c[g]    = curtailment_g    recorte de PV g (pu, >=0)
    pch[b]  = potencia carga del BESS b (pu, >=0)
    pdis[b] = potencia descarga del BESS b (pu, >=0)

Funcion objetivo:
    min  alpha*perdidas + beta*curtailment + gamma*ciclado_bess

La relajacion SOCP escribe la igualdad |V_i|^2 * |I_ij|^2 = P_ij^2 + Q_ij^2
como ||(2*P, 2*Q, l-v)||_2 <= l+v, que es un cono de segundo orden.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from data import network_5bus as nw  # noqa: E402


@dataclass
class OPFData:
    """Conjunto de datos numericos del OPF en pu."""
    n_bus: int
    bus_names: List[str]
    slack_idx: int
    branches: List[Tuple[int, int]]       # (i, j) en indices base 0
    r_pu: np.ndarray                       # resistencia por rama
    x_pu: np.ndarray                       # reactancia por rama
    i_max_pu: np.ndarray                   # corriente max por rama
    v_min_sq: float
    v_slack_sq: float                      # tension del slack al cuadrado (pu^2)
    v_max_sq: float
    p_load: np.ndarray                     # demanda activa por nudo (pu)
    q_load: np.ndarray                     # demanda reactiva por nudo (pu)
    p_pv_avail: Dict[int, float]           # potencia PV disponible por nudo
    bess_buses: List[int]                  # indices de nudos con BESS
    bess_p_max: np.ndarray                 # potencia max BESS por nudo (pu)
    bess_e_max: np.ndarray                 # energia max BESS por nudo (pu * h)
    bess_e_min: np.ndarray
    bess_soc_init: np.ndarray
    alpha: float = 1.0                     # peso perdidas
    beta: float = 5.0                      # peso curtailment
    gamma: float = 0.05                    # peso ciclado bess


def build_opf_data(load_scale: float = 1.0,
                   pv_scale: float = 1.0) -> OPFData:
    """Construye el conjunto de datos OPF en por unidad.

    Parametros opcionales permiten escalar carga y disponibilidad PV para
    simular distintos instantes del dia desde un mismo modelo base.
    """
    bus_idx = nw.bus_index()
    n_bus = len(nw.BUSES)
    bus_names = [b.name for b in nw.BUSES]
    slack_idx = next(i for i, b in enumerate(nw.BUSES) if b.bus_type == "slack")

    s_base_mw = nw.S_BASE_MVA
    v_base_lv = nw.V_BASE_LV_KV
    z_base = (v_base_lv ** 2) / s_base_mw  # ohm
    i_base = s_base_mw * 1000.0 / (np.sqrt(3) * v_base_lv * 1000.0)  # kA -> A factor
    # En realidad, en pandapower y MATPOWER trabajamos en p.u. desde S_base/V_base
    # Aqui adoptamos la convencion: P pu = P_MW / S_base_MVA, V pu = V_kV / V_base_kV
    # y para corrientes: I pu = I_kA / I_base_kA con I_base_kA = S_base / (sqrt(3) V_base)
    i_base_kA = s_base_mw / (np.sqrt(3) * v_base_lv)

    # Ramas, considerando solo segmento LV (las lineas L12..L45). El transformador
    # se modela como una rama mas con su impedancia equivalente.
    branches: List[Tuple[int, int]] = []
    r_pu_list: List[float] = []
    x_pu_list: List[float] = []
    i_max_pu_list: List[float] = []

    # Transformador como rama Bus0-Bus1
    t = nw.TRAFO
    z_trafo_pu = t.vk_percent / 100.0
    r_trafo_pu = t.vkr_percent / 100.0
    x_trafo_pu = np.sqrt(max(z_trafo_pu**2 - r_trafo_pu**2, 0.0))
    branches.append((bus_idx[t.hv_bus], bus_idx[t.lv_bus]))
    r_pu_list.append(r_trafo_pu)
    x_pu_list.append(x_trafo_pu)
    i_max_pu_list.append(1.2)  # 120% trafo

    for ln in nw.LINES:
        i, j = bus_idx[ln.from_bus], bus_idx[ln.to_bus]
        r_ohm = ln.r_ohm_per_km * ln.length_km
        x_ohm = ln.x_ohm_per_km * ln.length_km
        branches.append((i, j))
        r_pu_list.append(r_ohm / z_base)
        x_pu_list.append(x_ohm / z_base)
        i_max_pu_list.append(ln.max_i_ka / i_base_kA)

    r_pu = np.array(r_pu_list)
    x_pu = np.array(x_pu_list)
    i_max_pu = np.array(i_max_pu_list)

    # Demanda por nudo en pu
    p_load = np.zeros(n_bus)
    q_load = np.zeros(n_bus)
    for ld in nw.LOADS:
        i = bus_idx[ld.bus]
        p_load[i] = (ld.p_kw / 1000.0 / s_base_mw) * load_scale
        q_load[i] = (ld.q_kvar / 1000.0 / s_base_mw) * load_scale

    # PV disponible por nudo
    p_pv_avail: Dict[int, float] = {}
    for pv in nw.PVS:
        if pv.p_kw_now > 0:
            p_pv_avail[bus_idx[pv.bus]] = (pv.p_kw_now / 1000.0 / s_base_mw) * pv_scale

    # BESS
    bess_buses: List[int] = []
    bess_p_max_list: List[float] = []
    bess_e_max_list: List[float] = []
    bess_e_min_list: List[float] = []
    bess_soc_init_list: List[float] = []
    for b in nw.BESS_UNITS:
        i = bus_idx[b.bus]
        bess_buses.append(i)
        bess_p_max_list.append(b.p_kw_max / 1000.0 / s_base_mw)
        bess_e_max_list.append(b.e_kwh * b.soc_max / 1000.0 / s_base_mw)  # pu*h
        bess_e_min_list.append(b.e_kwh * b.soc_min / 1000.0 / s_base_mw)
        bess_soc_init_list.append(b.e_kwh * b.soc_init / 1000.0 / s_base_mw)

    return OPFData(
        n_bus=n_bus,
        bus_names=bus_names,
        slack_idx=slack_idx,
        branches=branches,
        r_pu=r_pu,
        x_pu=x_pu,
        i_max_pu=i_max_pu,
        v_min_sq=nw.V_MIN_PU ** 2,
        v_slack_sq=nw.V_SLACK_PU ** 2,
        v_max_sq=nw.V_MAX_PU ** 2,
        p_load=p_load,
        q_load=q_load,
        p_pv_avail=p_pv_avail,
        bess_buses=bess_buses,
        bess_p_max=np.array(bess_p_max_list),
        bess_e_max=np.array(bess_e_max_list),
        bess_e_min=np.array(bess_e_min_list),
        bess_soc_init=np.array(bess_soc_init_list),
    )


def pretty_print_solution(d: OPFData,
                           v_sq: np.ndarray,
                           p_branch: np.ndarray,
                           q_branch: np.ndarray,
                           curtail: Dict[int, float],
                           bess_p_net: Dict[int, float],
                           losses_pu: float,
                           solver_name: str = "") -> None:
    """Imprime una tabla de resultados con unidades fisicas."""
    s_base_kW = nw.S_BASE_MVA * 1000.0
    print(f"\nResultado del OPF{' con ' + solver_name if solver_name else ''}")
    print("-" * 60)
    print("Tensiones por nudo:")
    for i, name in enumerate(d.bus_names):
        v_pu = float(np.sqrt(max(v_sq[i], 0.0)))
        print(f"  {name:6s}  V = {v_pu:.4f} pu")
    print()
    print("Curtailment de PV:")
    for i, c in curtail.items():
        c_kW = c * s_base_kW
        print(f"  PV en {d.bus_names[i]:6s}  curtailment = {c_kW:6.2f} kW")
    print()
    print("BESS:")
    for i, p_net in bess_p_net.items():
        p_kW = p_net * s_base_kW
        accion = "absorbe" if p_kW > 0 else "inyecta"
        print(f"  BESS en {d.bus_names[i]:6s}  {accion} {abs(p_kW):6.2f} kW")
    print()
    print(f"Perdidas totales: {losses_pu * s_base_kW:.2f} kW")

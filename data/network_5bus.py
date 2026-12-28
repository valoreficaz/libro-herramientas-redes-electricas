"""Red de prueba de cinco nudos del libro.

Esta definicion es la fuente de verdad de la red. Los programas de Python de
parte1_simulacion, parte2_optimizacion y parte3_safedrl la importan. Los
programas de YALMIP llevan los datos escritos. La
misma red esta traducida a mano a OpenDSS y MATPOWER en
``network_5bus.dss`` y ``network_5bus.m``: si se cambia un dato aqui hay
que cambiarlo tambien alli, y ``parte1_simulacion/04_comparativa.py``
comprueba que las tres herramientas dan las mismas tensiones.

Topologia (esquema)::

    Slack 20 kV  --[Trafo 20/0.4 kV, 250 kVA]-- Bus 1
                                                  |
                                                  | linea L12
                                                  |
                                              Bus 2 -- Carga residencial 30 kW + PV 10 kWp
                                                  |
                                                  | linea L23
                                                  |
                                              Bus 3 -- PV 120 kWp
                                                  |
                                                  | linea L34
                                                  |
                                              Bus 4 -- Carga residencial 25 kW + BESS 50 kWh / 30 kW
                                                  |
                                                  | linea L45
                                                  |
                                              Bus 5 -- Carga residencial 20 kW

Los parametros de linea corresponden a un conductor aereo desnudo de
aluminio con alma de acero, LA-56, tipico de redes rurales espaniolas. La impedancia se da
en valores complejos por kilometro y la longitud de cada tramo se ajusta
para producir caidas de tension realistas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

# -- Bases del sistema --------------------------------------------------------
S_BASE_MVA: float = 0.25            # 250 kVA, potencia aparente base
V_BASE_LV_KV: float = 0.4           # tension nominal LV linea-linea
V_BASE_HV_KV: float = 20.0          # tension nominal HV linea-linea
F_HZ: float = 50.0
V_MIN_PU: float = 0.95
V_MAX_PU: float = 1.05
# Tension de la red de MT en el punto de conexion del transformador. Por encima
# de 1 pu eleva la cabecera de BT como lo haria una toma de +3 %, y deja el
# alimentador con sobretension a mediodia y subtension en la punta de la tarde.
V_SLACK_PU: float = 1.03

# -- Nudos -------------------------------------------------------------------
@dataclass(frozen=True)
class Bus:
    name: str
    vn_kv: float            # tension nominal linea-linea, kV
    bus_type: str           # 'slack' | 'pq'

BUSES: List[Bus] = [
    Bus(name="Bus0", vn_kv=V_BASE_HV_KV, bus_type="slack"),  # MT, slack ideal
    Bus(name="Bus1", vn_kv=V_BASE_LV_KV, bus_type="pq"),     # cabecera LV
    Bus(name="Bus2", vn_kv=V_BASE_LV_KV, bus_type="pq"),
    Bus(name="Bus3", vn_kv=V_BASE_LV_KV, bus_type="pq"),
    Bus(name="Bus4", vn_kv=V_BASE_LV_KV, bus_type="pq"),
    Bus(name="Bus5", vn_kv=V_BASE_LV_KV, bus_type="pq"),
]

# -- Transformador MT/BT -----------------------------------------------------
@dataclass(frozen=True)
class Transformer:
    name: str
    hv_bus: str
    lv_bus: str
    sn_mva: float
    vn_hv_kv: float
    vn_lv_kv: float
    vk_percent: float       # tension cortocircuito porcentual
    vkr_percent: float      # parte resistiva
    pfe_kw: float           # perdidas en hierro
    i0_percent: float       # corriente de vacio

TRAFO: Transformer = Transformer(
    name="T1", hv_bus="Bus0", lv_bus="Bus1",
    sn_mva=0.25, vn_hv_kv=V_BASE_HV_KV, vn_lv_kv=V_BASE_LV_KV,
    vk_percent=4.0, vkr_percent=1.0, pfe_kw=0.6, i0_percent=0.5,
)

# -- Lineas ------------------------------------------------------------------
@dataclass(frozen=True)
class Line:
    name: str
    from_bus: str
    to_bus: str
    length_km: float
    r_ohm_per_km: float
    x_ohm_per_km: float
    c_nf_per_km: float
    max_i_ka: float

# Conductor LA-56, desnudo de aluminio (47 mm^2) con alma de acero (8 mm^2)
LINES: List[Line] = [
    Line("L12", "Bus1", "Bus2", length_km=0.10, r_ohm_per_km=0.642, x_ohm_per_km=0.083, c_nf_per_km=0.0, max_i_ka=0.20),
    Line("L23", "Bus2", "Bus3", length_km=0.08, r_ohm_per_km=0.642, x_ohm_per_km=0.083, c_nf_per_km=0.0, max_i_ka=0.20),
    Line("L34", "Bus3", "Bus4", length_km=0.12, r_ohm_per_km=0.642, x_ohm_per_km=0.083, c_nf_per_km=0.0, max_i_ka=0.20),
    Line("L45", "Bus4", "Bus5", length_km=0.10, r_ohm_per_km=0.642, x_ohm_per_km=0.083, c_nf_per_km=0.0, max_i_ka=0.20),
]

# -- Cargas (en condicion nominal de mediodia de verano) ---------------------
@dataclass(frozen=True)
class Load:
    name: str
    bus: str
    p_kw: float
    q_kvar: float

LOADS: List[Load] = [
    Load("L_Bus2", "Bus2", p_kw=30.0, q_kvar=10.0),
    Load("L_Bus4", "Bus4", p_kw=25.0, q_kvar=8.0),
    Load("L_Bus5", "Bus5", p_kw=20.0, q_kvar=6.0),
]

# -- Generacion fotovoltaica -------------------------------------------------
@dataclass(frozen=True)
class PV:
    name: str
    bus: str
    p_kw_peak: float        # potencia pico nominal de la planta
    p_kw_now: float         # generacion actual en el instante de estudio
    pf: float               # factor de potencia, signo positivo: inyecta P

PVS: List[PV] = [
    PV("PV_Bus2", "Bus2", p_kw_peak=10.0,  p_kw_now=9.0,   pf=1.0),
    PV("PV_Bus3", "Bus3", p_kw_peak=120.0, p_kw_now=108.0, pf=1.0),
    PV("PV_Bus5", "Bus5", p_kw_peak=0.0,   p_kw_now=0.0,   pf=1.0),
]

# -- Almacenamiento BESS -----------------------------------------------------
@dataclass(frozen=True)
class BESS:
    name: str
    bus: str
    e_kwh: float            # energia nominal
    p_kw_max: float         # potencia de carga/descarga
    soc_init: float         # estado de carga inicial 0..1
    soc_min: float
    soc_max: float
    eta_ch: float           # rendimiento de carga
    eta_dis: float          # rendimiento de descarga

BESS_UNITS: List[BESS] = [
    BESS("B_Bus4", "Bus4", e_kwh=50.0, p_kw_max=30.0, soc_init=0.5,
         soc_min=0.1, soc_max=0.95, eta_ch=0.95, eta_dis=0.95),
]


# ---------------------------------------------------------------------------
# Funciones de conveniencia
# ---------------------------------------------------------------------------
def summary() -> Dict[str, int]:
    """Resumen de tamano de la red para verificacion rapida."""
    return {
        "n_buses": len(BUSES),
        "n_lines": len(LINES),
        "n_loads": len(LOADS),
        "n_pvs": sum(1 for pv in PVS if pv.p_kw_peak > 0),
        "n_bess": len(BESS_UNITS),
    }


def bus_index() -> Dict[str, int]:
    """Mapa nombre de nudo -> indice base 0."""
    return {b.name: i for i, b in enumerate(BUSES)}


if __name__ == "__main__":
    s = summary()
    print("Red de cinco nudos del libro")
    print(f"  {s['n_buses']} nudos (incluye slack)")
    print(f"  {s['n_lines']} lineas, {s['n_loads']} cargas, {s['n_pvs']} PV, {s['n_bess']} BESS")
    print(f"  Limites de tension: [{V_MIN_PU:.2f}, {V_MAX_PU:.2f}] pu")

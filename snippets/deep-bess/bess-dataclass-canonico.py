# Herramientas para redes eléctricas, código del libro: Definición de la batería de la red de cinco nudos
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class BESS:
    name: str
    bus: str
    e_kwh: float
    p_kw_max: float
    soc_init: float
    soc_min: float
    soc_max: float
    eta_ch: float
    eta_dis: float

BESS_UNITS: List[BESS] = [
    BESS('B_Bus4', 'Bus4', e_kwh=50.0, p_kw_max=30.0,
         soc_init=0.5, soc_min=0.1, soc_max=0.95,
         eta_ch=0.95, eta_dis=0.95),
]

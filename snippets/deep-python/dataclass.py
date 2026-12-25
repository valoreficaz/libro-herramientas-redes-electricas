# Herramientas para redes eléctricas, código del libro: Dataclass para describir una batería
from dataclasses import dataclass

@dataclass(frozen=True)
class BESS:
    name: str
    bus: str
    e_kwh: float
    p_kw_max: float
    soc_init: float
    eta_ch: float
    eta_dis: float

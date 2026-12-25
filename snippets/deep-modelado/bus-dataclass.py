# Herramientas para redes eléctricas, código del libro: Datos de los nudos del alimentador de baja tensión
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class Bus:
    name: str
    vn_kv: float
    bus_type: str   # 'slack' | 'pq'

BUSES: List[Bus] = [
    Bus(name="Bus0", vn_kv=20.0, bus_type="slack"),   # media tension
    Bus(name="Bus1", vn_kv=0.4,  bus_type="pq"),      # cabecera de BT
    # ... Bus2 a Bus5
]

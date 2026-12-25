# Herramientas para redes eléctricas, código del libro: Clase de batería simplificada
class Bateria:
    """Modelo elemental de bateria con SoC."""

    def __init__(self, capacidad_kwh: float, eta: float = 0.95):
        self.capacidad = capacidad_kwh
        self.eta       = eta
        self.soc       = 0.5  # 50 por ciento inicial

    def actualizar(self, potencia_kw: float, dt_h: float) -> None:
        if potencia_kw >= 0:           # carga
            energia = self.eta * potencia_kw * dt_h
        else:                          # descarga
            energia = potencia_kw * dt_h / self.eta
        self.soc = max(0.0, min(1.0, self.soc + energia / self.capacidad))

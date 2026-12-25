# Herramientas para redes eléctricas, código del libro: Descarga de una serie horaria de PVGIS
from pvlib.iotools import get_pvgis_hourly

serie, meta = get_pvgis_hourly(37.39, -5.98, start=2015, end=2023,
                               surface_tilt=30, surface_azimuth=180,
                               pvcalculation=True, peakpower=100, loss=14)
anual = serie["P"].resample("YE").sum() / 1e3          # kWh de cada ano
print(anual.round(0), anual.std() / anual.mean())     # variacion entre anos

# Herramientas para redes eléctricas, código del libro: Red de cinco nudos en OpenDSS desde Python
from pathlib import Path
import opendssdirect as dss

archivo = Path('data/network_5bus.dss').resolve()
dss.Text.Command(f'Redirect "{archivo.as_posix()}"')    # crea la red y la resuelve
assert dss.Solution.Converged()
for nudo in dss.Circuit.AllBusNames():
    dss.Circuit.SetActiveBus(nudo)
    modulos = dss.Bus.puVmagAngle()[0::2]                # una tensión por fase
    print(nudo, round(sum(modulos) / len(modulos), 4))

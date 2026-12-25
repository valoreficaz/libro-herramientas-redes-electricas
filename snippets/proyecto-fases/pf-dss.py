# Herramientas para redes eléctricas, código del libro: Flujo de cargas con OpenDSS y comparación con pandapower
from pathlib import Path
import opendssdirect as dss

dss.Basic.AllowChangeDir(False)
dss.Text.Command(f'compile "{Path("data/network_5bus.dss").resolve()}"')
dss.Text.Command('Edit PVSystem.PV_Bus3 kVA=150')

def resolver_dss(fd, p2=0.0, p3=0.0, q3=0.0):
    """Mismo estado que resolver, con OpenDSS."""
    for orden in (f'Set LoadMult={fd}',
                  f'Edit PVSystem.PV_Bus2 irradiance={p2/10}',
                  f'Edit PVSystem.PV_Bus3 irradiance={p3/120} kvar={q3}',
                  'Solve mode=snap'):
        dss.Text.Command(orden)
    v = []
    for n in range(6):
        dss.Circuit.SetActiveBus(f'Bus{n}')
        v.append(np.mean(dss.Bus.puVmagAngle()[0::2]))
    return np.array(v), dss.Circuit.Losses()[0]/1e3

for caso in ((1.00,), (0.76, 10.0, 120.0), (0.76, 10.0, 120.0, -39.4)):
    v, per = resolver(red, *caso)
    vd, perd = resolver_dss(*caso)
    print(f'{abs(v.to_numpy() - vd).max():.4f} pu  {per:.2f}  {perd:.2f} kW')

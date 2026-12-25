# Herramientas para redes eléctricas, código del libro: Resolución del caso 5-bus en OpenDSS desde Python
import opendssdirect as dss
dss.Text.Command(f'compile "{DSS_FILE.as_posix()}"')
assert dss.Solution.Converged()
for bus_name in dss.Circuit.AllBusNames():
    dss.Circuit.SetActiveBus(bus_name)
    mags = dss.Bus.puVmagAngle()[0::2]
    v_avg = sum(mags) / len(mags)

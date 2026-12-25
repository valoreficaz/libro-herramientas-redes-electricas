# Herramientas para redes eléctricas, código del libro: Cortocircuito trifásico en el alimentador de media tensión
import pandapower.shortcircuit as sc
from data.feeder_mt4 import build_pandapower

net = build_pandapower()
net.ext_grid["s_sc_min_mva"] = 250.0             # datos de la red aguas arriba
net.ext_grid["rx_min"] = 0.1
net.line["endtemp_degree"] = 80.0
sc.calc_sc(net, case="max", ip=True)
print(net.res_bus_sc[["ikss_ka", "skss_mw", "ip_ka"]].round(2))

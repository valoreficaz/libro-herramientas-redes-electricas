# Herramientas para redes eléctricas, código del libro: Construcción del 5-bus en pandapower (extracto)
import pandapower as pp
from data import network_5bus as nw

net = pp.create_empty_network(sn_mva=nw.S_BASE_MVA, f_hz=nw.F_HZ)
bus_idx = {b.name: pp.create_bus(net, vn_kv=b.vn_kv, name=b.name)
           for b in nw.BUSES}
pp.create_ext_grid(net, bus=bus_idx['Bus0'], vm_pu=nw.V_SLACK_PU)
# ... transformador, lineas, cargas, PVs ...
pp.runpp(net, algorithm='nr', numba=False)
print(net.res_bus['vm_pu'])

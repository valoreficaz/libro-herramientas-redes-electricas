# Herramientas para redes eléctricas, código del libro: Alimentador de media tensión en pandapower
import math
import pandapower as pp

net = pp.create_empty_network(f_hz=50.0)
b = [pp.create_bus(net, vn_kv=20.0, name=f"Nudo {i}") for i in range(1, 5)]
pp.create_ext_grid(net, b[0], vm_pu=1.03, s_sc_max_mva=250.0, rx_max=0.1)
for i in range(3):
    pp.create_line_from_parameters(
        net, b[i], b[i + 1], length_km=4.0, r_ohm_per_km=0.307,
        x_ohm_per_km=0.39, c_nf_per_km=9.0, max_i_ka=0.315)
tg = math.tan(math.acos(0.97))
for bus, p in zip(b[1:], (2.0, 2.5, 1.5)):
    pp.create_load(net, bus, p_mw=p, q_mvar=p * tg)

pp.runpp(net)
print(net.res_bus.vm_pu.round(4))            # 1.03, 1.0052, 0.9887, 0.9826
print(net.res_line.pl_mw.sum() * 1000)        # 180.3 kW de pérdidas

# Herramientas para redes eléctricas, código del libro: Red de cinco nudos en pandapower
import pandapower as pp
from data import network_5bus as nw

net = pp.create_empty_network(sn_mva=nw.S_BASE_MVA, f_hz=nw.F_HZ)
n = {b.name: pp.create_bus(net, vn_kv=b.vn_kv, name=b.name) for b in nw.BUSES}
pp.create_ext_grid(net, bus=n['Bus0'], vm_pu=nw.V_SLACK_PU)

t = nw.TRAFO
pp.create_transformer_from_parameters(
    net, n[t.hv_bus], n[t.lv_bus], sn_mva=t.sn_mva, vn_hv_kv=t.vn_hv_kv,
    vn_lv_kv=t.vn_lv_kv, vk_percent=t.vk_percent, vkr_percent=t.vkr_percent,
    pfe_kw=t.pfe_kw, i0_percent=t.i0_percent)
for l in nw.LINES:
    pp.create_line_from_parameters(
        net, n[l.from_bus], n[l.to_bus], length_km=l.length_km,
        r_ohm_per_km=l.r_ohm_per_km, x_ohm_per_km=l.x_ohm_per_km,
        c_nf_per_km=l.c_nf_per_km, max_i_ka=l.max_i_ka, name=l.name)
for c in nw.LOADS:
    pp.create_load(net, n[c.bus], p_mw=c.p_kw/1e3, q_mvar=c.q_kvar/1e3)
for g in nw.PVS:
    pp.create_sgen(net, n[g.bus], p_mw=g.p_kw_now/1e3, name=g.name)

pp.runpp(net, algorithm='nr', numba=False)
print(net.res_bus['vm_pu'].round(4).tolist())

# Herramientas para redes eléctricas, código del libro: Fase 1: red y flujo de cargas con pandapower
import numpy as np
import pandas as pd
import pandapower as pp
import pyomo.environ as pe
from data import network_5bus as nw

perfil = pd.read_csv('data/profiles_24h.csv')

def construir_red():
    net = pp.create_empty_network(sn_mva=nw.S_BASE_MVA, f_hz=nw.F_HZ)
    n = {b.name: pp.create_bus(net, b.vn_kv, name=b.name)
         for b in nw.BUSES}
    pp.create_ext_grid(net, n['Bus0'], vm_pu=nw.V_SLACK_PU)
    t = nw.TRAFO
    pp.create_transformer_from_parameters(
        net, n[t.hv_bus], n[t.lv_bus], t.sn_mva, t.vn_hv_kv, t.vn_lv_kv,
        vkr_percent=t.vkr_percent, vk_percent=t.vk_percent,
        pfe_kw=t.pfe_kw, i0_percent=t.i0_percent)
    for l in nw.LINES:
        pp.create_line_from_parameters(
            net, n[l.from_bus], n[l.to_bus], l.length_km, l.r_ohm_per_km,
            l.x_ohm_per_km, l.c_nf_per_km, l.max_i_ka, name=l.name)
    for c in nw.LOADS:
        pp.create_load(net, n[c.bus], c.p_kw/1e3, c.q_kvar/1e3)
    for nudo in ('Bus2', 'Bus3'):
        pp.create_sgen(net, n[nudo], 0.0, name=nudo)
    b = nw.BESS_UNITS[0]
    pp.create_storage(net, n[b.bus], 0.0, b.e_kwh/1e3)
    return net

def resolver(net, fd, p2=0.0, p3=0.0, q3=0.0, pb=0.0):
    """fd: demanda en pu. Potencias en kW y kvar. pb > 0 carga."""
    net.load['scaling'] = fd
    net.sgen.loc[net.sgen.name == 'Bus2', 'p_mw'] = p2/1e3
    net.sgen.loc[net.sgen.name == 'Bus3', 'p_mw'] = p3/1e3
    net.sgen.loc[net.sgen.name == 'Bus3', 'q_mvar'] = q3/1e3
    net.storage['p_mw'] = pb/1e3
    pp.runpp(net, numba=False)
    v = net.res_bus.vm_pu.set_axis(net.bus.name)
    perdidas = 1e3*(net.res_line.pl_mw.sum() + net.res_trafo.pl_mw.sum())
    return v, perdidas

red = construir_red()
print(resolver(red, 1.00))                       # punta, 20 h
print(resolver(red, 0.76, p2=10.0, p3=120.0))    # mediodia, 13 h

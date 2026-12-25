"""Alimentador de media tension de cuatro nudos, segunda red de ejemplo del libro.

Fuente de verdad de la red. Los scripts que la usan la importan de aqui.

    Nudo 1 (subestacion, 20 kV, 1,03 pu, Scc = 250 MVA)
      |  4 km
    Nudo 2  -- demanda maxima 2,0 MW, fp 0,97
      |  4 km
    Nudo 3  -- demanda maxima 2,5 MW, fp 0,97
      |  4 km
    Nudo 4  -- demanda maxima 1,5 MW, fp 0,97; punto de conexion de la planta

Linea: R = 0,307 ohm/km, X = 0,39 ohm/km, C = 9 nF/km, Imax = 315 A.
Limite de tension: 1,05 pu.
"""
from __future__ import annotations
import math

V_KV = 20.0
V_SLACK_PU = 1.03
SCC_MVA = 250.0
V_MAX_PU = 1.05
TRAMO_KM = 4.0
R_OHM_KM, X_OHM_KM, C_NF_KM, IMAX_KA = 0.307, 0.39, 9.0, 0.315
FP = 0.97
P_MAX_MW = {2: 2.0, 3: 2.5, 4: 1.5}


def build_pandapower(factor_demanda: float = 1.0, p_planta_mw: float = 0.0,
                     fp_planta: float = 1.0):
    """Devuelve la red en pandapower con la demanda escalada y una planta en el nudo 4.

    fp_planta < 1 significa que la planta absorbe reactiva.
    """
    import pandapower as pp
    net = pp.create_empty_network(name="Alimentador MT de cuatro nudos", f_hz=50.0)
    b = {i: pp.create_bus(net, vn_kv=V_KV, name=f"Nudo {i}") for i in range(1, 5)}
    pp.create_ext_grid(net, b[1], vm_pu=V_SLACK_PU, s_sc_max_mva=SCC_MVA, rx_max=0.1)
    for i in (1, 2, 3):
        pp.create_line_from_parameters(
            net, b[i], b[i + 1], length_km=TRAMO_KM, r_ohm_per_km=R_OHM_KM,
            x_ohm_per_km=X_OHM_KM, c_nf_per_km=C_NF_KM, max_i_ka=IMAX_KA,
            name=f"Tramo {i}-{i+1}")
    tg = math.tan(math.acos(FP))
    for i, p in P_MAX_MW.items():
        pl = p * factor_demanda
        pp.create_load(net, b[i], p_mw=pl, q_mvar=pl * tg, name=f"Demanda {i}")
    if p_planta_mw > 0:
        q = -p_planta_mw * math.tan(math.acos(fp_planta))
        pp.create_sgen(net, b[4], p_mw=p_planta_mw, q_mvar=q, name="Planta FV")
    return net


if __name__ == "__main__":
    import pandapower as pp
    for f in (1.0, 0.25):
        net = build_pandapower(f)
        pp.runpp(net)
        print(f, net.res_bus.vm_pu.round(4).tolist(),
              round(net.res_line.pl_mw.sum() * 1000, 1), "kW",
              round(net.res_line.i_ka.iloc[0] * 1000), "A")

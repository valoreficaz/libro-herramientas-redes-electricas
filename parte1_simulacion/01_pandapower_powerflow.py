"""Flujo de potencia de la red de cinco nudos con pandapower.

Este script construye la red importando los datos canonicos desde
``data/network_5bus.py``, ejecuta un flujo de potencia AC y vuelca los
resultados (tensiones, flujos por linea, perdidas) en consola y en
``../figs/p1_pandapower.csv``.

Uso:
    python parte1_simulacion/01_pandapower_powerflow.py

Salida esperada:
    Tensiones por nudo en pu, con sobretension en Bus4 y Bus5 bajo el
    escenario nominal de mediodia (inyeccion fotovoltaica del 90% sin
    despacho del BESS).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandapower as pp
import pandas as pd

# Hacer importable data/network_5bus desde cualquier subdirectorio
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from data import network_5bus as nw  # noqa: E402


def build_network() -> pp.pandapowerNet:
    """Construye la red en pandapower a partir del modelo canonico."""
    net = pp.create_empty_network(sn_mva=nw.S_BASE_MVA, f_hz=nw.F_HZ)

    # Crear buses
    bus_idx: dict[str, int] = {}
    for b in nw.BUSES:
        kind = "n"  # nodo
        if b.bus_type == "slack":
            idx = pp.create_bus(net, vn_kv=b.vn_kv, name=b.name, type=kind)
            pp.create_ext_grid(net, bus=idx, vm_pu=nw.V_SLACK_PU, name=f"ExtGrid_{b.name}")
        else:
            idx = pp.create_bus(net, vn_kv=b.vn_kv, name=b.name, type=kind)
        bus_idx[b.name] = idx

    # Crear transformador
    t = nw.TRAFO
    pp.create_transformer_from_parameters(
        net, hv_bus=bus_idx[t.hv_bus], lv_bus=bus_idx[t.lv_bus],
        sn_mva=t.sn_mva, vn_hv_kv=t.vn_hv_kv, vn_lv_kv=t.vn_lv_kv,
        vk_percent=t.vk_percent, vkr_percent=t.vkr_percent,
        pfe_kw=t.pfe_kw, i0_percent=t.i0_percent,
        name=t.name,
    )

    # Crear lineas
    for ln in nw.LINES:
        pp.create_line_from_parameters(
            net,
            from_bus=bus_idx[ln.from_bus], to_bus=bus_idx[ln.to_bus],
            length_km=ln.length_km,
            r_ohm_per_km=ln.r_ohm_per_km, x_ohm_per_km=ln.x_ohm_per_km,
            c_nf_per_km=ln.c_nf_per_km, max_i_ka=ln.max_i_ka,
            name=ln.name,
        )

    # Crear cargas
    for ld in nw.LOADS:
        pp.create_load(
            net, bus=bus_idx[ld.bus],
            p_mw=ld.p_kw / 1000.0, q_mvar=ld.q_kvar / 1000.0,
            name=ld.name,
        )

    # Crear PV como sgen
    for pv in nw.PVS:
        if pv.p_kw_now <= 0:
            continue
        pp.create_sgen(
            net, bus=bus_idx[pv.bus],
            p_mw=pv.p_kw_now / 1000.0, q_mvar=0.0,
            name=pv.name, type="PV",
        )

    return net


def main() -> int:
    net = build_network()
    pp.runpp(net, algorithm="nr", calculate_voltage_angles=True,
             init="auto", numba=False)

    # Resultado de tensiones
    res_bus = net.res_bus.copy()
    res_bus["name"] = net.bus["name"].values
    res_bus = res_bus[["name", "vm_pu", "va_degree", "p_mw", "q_mvar"]]
    res_bus = res_bus.rename(columns={
        "vm_pu": "V_pu", "va_degree": "ang_deg",
        "p_mw": "P_MW", "q_mvar": "Q_MVAR",
    })

    res_line = net.res_line.copy()
    res_line["name"] = net.line["name"].values
    res_line = res_line[["name", "p_from_mw", "q_from_mvar", "loading_percent", "pl_mw"]]

    print("Resultado pandapower")
    print("--------------------")
    print("Tensiones por nudo (escenario nominal mediodia):")
    print(res_bus.to_string(index=False, float_format="%.4f"))
    print()
    print("Flujos y perdidas por linea:")
    print(res_line.to_string(index=False, float_format="%.4f"))
    print()
    print(f"Perdidas totales: {net.res_line['pl_mw'].sum() * 1000:.2f} kW "
          f"+ {net.res_trafo['pl_mw'].sum() * 1000:.2f} kW (trafo)")

    # Volcar a CSV para comparativa
    outdir = ROOT / "figs"
    outdir.mkdir(exist_ok=True)
    res_bus.to_csv(outdir / "p1_pandapower_bus.csv", index=False)
    res_line.to_csv(outdir / "p1_pandapower_line.csv", index=False)

    # Comprobacion de violaciones
    violations = res_bus[(res_bus["V_pu"] < nw.V_MIN_PU) | (res_bus["V_pu"] > nw.V_MAX_PU)]
    if len(violations):
        print()
        print("AVISO: violaciones de tension detectadas")
        print(violations.to_string(index=False, float_format="%.4f"))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

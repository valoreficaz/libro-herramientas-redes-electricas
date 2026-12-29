"""Flujo de potencia de la red de cinco nudos con OpenDSS-Python.

Este script carga la red desde ``data/network_5bus.dss``, resuelve un
flujo de potencia trifasico en modo snap y reporta las tensiones por
nudo y los flujos por linea.

Uso:
    python3 parte1_simulacion/02_opendss_powerflow.py

Salida esperada:
    Tensiones medias por nudo en pu compatibles con las obtenidas en
    pandapower, con una diferencia de orden 1e-3 propia del paso de
    representacion equilibrada-equivalente.
"""

from __future__ import annotations

import sys
from pathlib import Path

import opendssdirect as dss
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DSS_FILE = ROOT / "data" / "network_5bus.dss"


def solve(dss_file: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Carga el script DSS, resuelve y devuelve resultados de nudo y linea."""
    if not dss_file.exists():
        raise FileNotFoundError(dss_file)

    # Limpiar el motor antes de cargar
    dss.Basic.ClearAll()
    dss.Text.Command(f'compile "{dss_file.as_posix()}"')

    if not dss.Solution.Converged():
        raise RuntimeError("OpenDSS no convergio en el snapshot")

    # Recopilar tensiones por bus
    buses_data = []
    for bus_name in dss.Circuit.AllBusNames():
        dss.Circuit.SetActiveBus(bus_name)
        v_mag_pu = dss.Bus.puVmagAngle()  # [|V|, ang, |V|, ang, ...]
        if not v_mag_pu:
            continue
        mags = v_mag_pu[0::2]
        v_avg = sum(mags) / len(mags)
        buses_data.append({"name": bus_name, "V_pu_avg": v_avg, "phases": len(mags)})

    res_bus = pd.DataFrame(buses_data)

    # Flujos por linea
    lines_data = []
    line = dss.Lines.First()
    while line:
        name = dss.Lines.Name()
        # Potencias en el extremo from
        dss.Circuit.SetActiveElement(f"Line.{name}")
        powers = dss.CktElement.Powers()  # [P1,Q1,P2,Q2,...]
        # Sumar trifasicos del extremo from
        n_phases = dss.CktElement.NumPhases()
        p_from = sum(powers[0:2 * n_phases:2])
        q_from = sum(powers[1:2 * n_phases:2])
        currents = dss.CktElement.CurrentsMagAng()
        i_mag = max(currents[0::2][:n_phases]) if currents else 0.0
        lines_data.append({
            "name": name, "P_kW": p_from, "Q_kVAR": q_from, "I_max_A": i_mag,
        })
        line = dss.Lines.Next()
    res_line = pd.DataFrame(lines_data)
    return res_bus, res_line


def main() -> int:
    res_bus, res_line = solve(DSS_FILE)

    print("Resultado OpenDSS")
    print("-----------------")
    print("Tensiones promedio por nudo (escenario nominal mediodia):")
    print(res_bus.to_string(index=False, float_format="%.4f"))
    print()
    print("Flujos y corrientes por linea:")
    print(res_line.to_string(index=False, float_format="%.4f"))

    losses_kW = dss.Circuit.Losses()[0] / 1000.0  # W -> kW
    print()
    print(f"Perdidas totales reportadas por OpenDSS: {losses_kW:.2f} kW")

    outdir = ROOT / "figs"
    outdir.mkdir(exist_ok=True)
    res_bus.to_csv(outdir / "p1_opendss_bus.csv", index=False)
    res_line.to_csv(outdir / "p1_opendss_line.csv", index=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Contraste de resultados de los tres flujos de potencia.

Lee los CSV producidos por los scripts 01, 02 y 03 de la parte I y
construye una tabla unica que pone lado a lado las tensiones por nudo
calculadas con pandapower, OpenDSS y MATPOWER. Permite cuantificar la
diferencia que introduce cada modelo (trifasico balanceado de pandapower,
trifasico desbalanceado por defecto de OpenDSS, monofasico equivalente
de MATPOWER) sobre la misma topologia.

Uso:
    python parte1_simulacion/04_comparativa.py

Salida:
    Tabla en consola con columnas (Bus, V_pp, V_dss, V_mp, Delta_max) y
    grafico ../figs/p1_comparativa.png con las tres curvas superpuestas.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIGS = ROOT / "figs"


def normalize_bus_name(name: str) -> str:
    """OpenDSS exporta nombres en minuscula; pandapower/MATPOWER usan estilo Bus#."""
    base = name.strip().lower().replace(" ", "")
    if base.startswith("bus"):
        return f"Bus{base[3:]}"
    return name


def main() -> int:
    pp_file = FIGS / "p1_pandapower_bus.csv"
    dss_file = FIGS / "p1_opendss_bus.csv"
    mp_file = FIGS / "p1_matpower_bus.csv"

    missing = [str(f) for f in (pp_file, dss_file, mp_file) if not f.exists()]
    if missing:
        print("Faltan archivos de resultados. Ejecuta primero los scripts 01, 02 y 03.")
        for m in missing:
            print(f"  - {m}")
        return 1

    df_pp = pd.read_csv(pp_file).rename(columns={"V_pu": "V_pp"})
    df_pp["name"] = df_pp["name"].astype(str).map(normalize_bus_name)

    df_dss = pd.read_csv(dss_file).rename(columns={"V_pu_avg": "V_dss"})
    df_dss["name"] = df_dss["name"].astype(str).map(normalize_bus_name)

    df_mp = pd.read_csv(mp_file).copy()
    df_mp["name"] = df_mp["bus"].apply(lambda b: f"Bus{int(b) - 1}")
    df_mp = df_mp.rename(columns={"V_pu": "V_mp"})

    merged = (
        df_pp[["name", "V_pp"]]
        .merge(df_dss[["name", "V_dss"]], on="name", how="outer")
        .merge(df_mp[["name", "V_mp"]], on="name", how="outer")
    )
    merged = merged.sort_values("name").reset_index(drop=True)

    # Solo nudos LV de la red de cinco (excluir slack HV Bus0 si interesa)
    merged_lv = merged[merged["name"] != "Bus0"].copy()
    merged_lv["delta_max"] = (
        merged_lv[["V_pp", "V_dss", "V_mp"]].max(axis=1) -
        merged_lv[["V_pp", "V_dss", "V_mp"]].min(axis=1)
    )

    print("Comparativa de tensiones por nudo (escenario nominal mediodia)")
    print("---------------------------------------------------------------")
    print(merged_lv.to_string(index=False, float_format="%.4f"))
    print()
    print(f"Maxima discrepancia entre herramientas: {merged_lv['delta_max'].max():.4f} pu")

    # Grafico
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(merged_lv["name"], merged_lv["V_pp"], "o-",  label="pandapower")
    ax.plot(merged_lv["name"], merged_lv["V_dss"], "s--", label="OpenDSS")
    ax.plot(merged_lv["name"], merged_lv["V_mp"], "^:",  label="MATPOWER")
    ax.axhline(1.05, color="red", lw=0.8, ls=":")
    ax.axhline(0.95, color="red", lw=0.8, ls=":")
    ax.set_xlabel("Nudo")
    ax.set_ylabel("Tension [pu]")
    ax.set_title("Comparativa de flujo de potencia, parte I del libro")
    ax.grid(True, alpha=0.3)
    ax.legend()
    plt.tight_layout()
    out_png = FIGS / "p1_comparativa.png"
    plt.savefig(out_png, dpi=150)
    print(f"Grafico guardado en {out_png}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

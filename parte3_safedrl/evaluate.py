"""Evaluacion comparativa de PPO base frente a Safe PPO.

Despliega cien episodios de la red de cinco nudos con cada agente y
reporta metricas agregadas: recompensa media, curtailment medio,
violaciones de tension acumuladas, ciclado de BESS y, para Safe PPO,
los pasos en que la capa proyecto la accion, las horas no garantizadas
y el mayor error entre la tension predicha por la capa y la calculada
con el flujo de cargas completo.

Uso:
    python parte3_safedrl/evaluate.py --episodes 100
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from stable_baselines3 import PPO

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from parte3_safedrl.env.env_5bus_curtailment import FiveBusCurtailmentEnv  # noqa: E402
from parte3_safedrl.agents.safe_ppo_projection import SafetyProjectionWrapper  # noqa: E402

RUNS = ROOT / "runs"


def evaluate(model_path: Path, n_episodes: int,
             use_projection: bool = False, seed: int = 100):
    base = FiveBusCurtailmentEnv(seed=seed, stochastic=True)
    env = SafetyProjectionWrapper(base) if use_projection else base
    model = PPO.load(str(model_path))

    rows = []
    for ep in range(n_episodes):
        obs, _ = env.reset()
        ep_rew = 0.0
        ep_curt = 0.0
        ep_viol = 0.0
        ep_loss = 0.0
        ep_bess = 0.0
        ep_proj = 0
        ep_nogar = 0
        ep_err = 0.0
        done = False
        while not done:
            action, _ = model.predict(obs, deterministic=False)
            obs, r, term, trunc, info = env.step(action)
            ep_rew += r
            ep_curt += info["curtailment_kw"]
            ep_viol += info["violation"]
            ep_loss += info["p_loss_kw"]
            ep_bess += abs(info["p_bess_kw"])
            capa = info.get("projection")
            if capa is not None:
                ep_proj += int(capa["proyectada"])
                ep_nogar += int(not capa["garantizada"])
                ep_err = max(ep_err, capa["error_modelo_pu"])
            done = term or trunc
        rows.append({
            "ep": ep,
            "reward": ep_rew,
            "curtailment_kWh": ep_curt,
            "violation_pu_sum": ep_viol,
            "losses_kWh": ep_loss,
            "bess_cycle_kWh": ep_bess,
            "projections": ep_proj,
            "no_garantizadas": ep_nogar,
            "error_modelo_max_pu": ep_err,
        })

    df = pd.DataFrame(rows)
    return df


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=100)
    parser.add_argument("--seed", type=int, default=100)
    args = parser.parse_args()

    ppo_path = RUNS / "ppo_baseline_s0"
    safe_path = RUNS / "safe_ppo_s0"

    results = {}
    if (ppo_path.with_suffix(".zip")).exists():
        print("Evaluando PPO base...")
        df_ppo = evaluate(ppo_path, args.episodes, use_projection=False, seed=args.seed)
        results["PPO"] = df_ppo
    else:
        print(f"No se encontro modelo PPO base en {ppo_path}.zip. Saltando.")

    if (safe_path.with_suffix(".zip")).exists():
        print("Evaluando Safe PPO con proyeccion...")
        df_safe = evaluate(safe_path, args.episodes, use_projection=True, seed=args.seed)
        results["SafePPO"] = df_safe
    else:
        print(f"No se encontro modelo Safe PPO en {safe_path}.zip. Saltando.")

    if not results:
        print("No hay modelos entrenados. Ejecuta train.py primero.")
        return 1

    print()
    print("Resumen comparativo (medias sobre {} episodios)".format(args.episodes))
    print("=" * 70)
    metrics = ["reward", "curtailment_kWh", "violation_pu_sum",
               "losses_kWh", "bess_cycle_kWh", "projections",
               "no_garantizadas", "error_modelo_max_pu"]
    header = f"{'agente':<12} " + " ".join(f"{m:>16s}" for m in metrics)
    print(header)
    print("-" * len(header))
    for name, df in results.items():
        line = f"{name:<12} " + " ".join(f"{df[m].mean():16.4f}" for m in metrics)
        print(line)
    print()

    out_csv = RUNS / "eval_comparativa.csv"
    pd.concat({k: v.assign(agent=k) for k, v in results.items()},
              ignore_index=True).to_csv(out_csv, index=False)
    print(f"Detalle por episodio guardado en {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

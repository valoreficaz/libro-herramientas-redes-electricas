"""Evaluacion comparativa de PPO base frente a Safe PPO.

Despliega cien episodios de la red de cinco nudos con cada agente
entrenado que encuentre en runs/ y reporta metricas agregadas: recompensa media, curtailment medio,
violaciones de tension acumuladas, ciclado de BESS y, para Safe PPO,
las horas en que la capa corrigio la accion, separadas segun la causa
(cotas de la bateria o banda de tension), las horas no garantizadas
y el mayor error entre la tension predicha por la capa y la calculada
con el flujo de cargas completo.

El agente actua con la media de su politica, sin sortear la accion. Todos
los agentes se evaluan sobre los mismos dias, que fija --seed. El agente
entrenado con la matriz aproximada, safe_ppo_aprox, se evalua tambien con
esa matriz en la capa.

Uso:
    python3 parte3_safedrl/evaluate.py --episodes 100
    python3 parte3_safedrl/evaluate.py --episodes 100 --model-seeds 0 1 2 3 4
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from stable_baselines3 import PPO

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from parte3_safedrl.env.env_5bus_curtailment import FiveBusCurtailmentEnv  # noqa: E402
from parte3_safedrl.agents.safe_ppo_projection import SafetyProjectionWrapper  # noqa: E402

RUNS = ROOT / "runs"

# Nombre en la tabla, prefijo del archivo en runs/ y matriz de la capa
AGENTES = (
    ("PPO", "ppo_baseline", None),
    ("SafePPO", "safe_ppo", "exacta"),
    ("SafePPO_aprox", "safe_ppo_aprox", "aproximada"),
)


def evaluate(model_path: Path, n_episodes: int,
             matriz: Optional[str] = None, seed: int = 100):
    """Evalua un agente; matriz es la de la capa de seguridad, o None sin capa."""
    base = FiveBusCurtailmentEnv(seed=seed, stochastic=True)
    env = SafetyProjectionWrapper(base, matriz=matriz) if matriz else base
    model = PPO.load(str(model_path))

    rows = []
    for ep in range(n_episodes):
        obs, _ = env.reset()
        ep_rew = 0.0
        ep_curt = 0.0
        ep_viol = 0.0
        ep_loss = 0.0
        ep_bess = 0.0
        ep_cotas = 0
        ep_tension = 0
        ep_nogar = 0
        ep_err = 0.0
        done = False
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, r, term, trunc, info = env.step(action)
            ep_rew += r
            ep_curt += info["curtailment_kw"]
            ep_viol += info["violation"]
            ep_loss += info["p_loss_kw"]
            ep_bess += abs(info["p_bess_kw"])
            capa = info.get("projection")
            if capa is not None:
                ep_cotas += int(capa["por_cotas"])
                ep_tension += int(capa["por_tension"])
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
            "horas_cotas": ep_cotas,
            "horas_tension": ep_tension,
            "no_garantizadas": ep_nogar,
            "error_modelo_max_pu": ep_err,
        })

    df = pd.DataFrame(rows)
    return df


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=100)
    parser.add_argument("--seed", type=int, default=100,
                        help="Semilla de los dias de evaluacion")
    parser.add_argument("--model-seeds", type=int, nargs="+", default=[0],
                        help="Semillas de entrenamiento de los modelos que se evaluan")
    args = parser.parse_args()

    results = {}
    for nombre, prefijo, matriz in AGENTES:
        for s in args.model_seeds:
            path = RUNS / f"{prefijo}_s{s}"
            if not path.with_suffix(".zip").exists():
                print(f"No se encontro el modelo {path}.zip. Saltando.")
                continue
            print(f"Evaluando {nombre}, semilla {s}...")
            results[(nombre, s)] = evaluate(path, args.episodes, matriz=matriz,
                                            seed=args.seed)

    if not results:
        print("No hay modelos entrenados. Ejecuta train.py primero.")
        return 1

    print()
    print("Resumen comparativo (medias sobre {} episodios)".format(args.episodes))
    print("=" * 70)
    metrics = ["reward", "curtailment_kWh", "violation_pu_sum",
               "losses_kWh", "bess_cycle_kWh", "horas_cotas", "horas_tension",
               "no_garantizadas", "error_modelo_max_pu"]
    header = f"{'agente':<14} {'semilla':>7} " + " ".join(f"{m:>16s}" for m in metrics)
    print(header)
    print("-" * len(header))
    for (name, s), df in results.items():
        line = f"{name:<14} {s:>7d} " + " ".join(f"{df[m].mean():16.4f}" for m in metrics)
        print(line)
    print()

    out_csv = RUNS / "eval_comparativa.csv"
    pd.concat({k: v.assign(agent=k[0], model_seed=k[1])
               for k, v in results.items()},
              ignore_index=True).to_csv(out_csv, index=False)
    print(f"Detalle por episodio guardado en {out_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

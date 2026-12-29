"""Punto de entrada unificado para entrenar PPO base o Safe PPO.

Uso:
    python3 parte3_safedrl/train.py --agent ppo --steps 200000
    python3 parte3_safedrl/train.py --agent safe_ppo --steps 200000
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", choices=["ppo", "safe_ppo"], required=True)
    parser.add_argument("--steps", type=int, default=200_000)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    if args.agent == "ppo":
        from parte3_safedrl.agents.ppo_baseline import train
        out = ROOT / "runs" / f"ppo_baseline_s{args.seed}"
    else:
        from parte3_safedrl.agents.safe_ppo_projection import train
        out = ROOT / "runs" / f"safe_ppo_s{args.seed}"

    log_dir = ROOT / "runs" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)

    print(f"Entrenando {args.agent} durante {args.steps} pasos")
    train(args.steps, out, log_dir, seed=args.seed)
    print(f"Listo. Modelo en {out}.zip")
    return 0


if __name__ == "__main__":
    sys.exit(main())

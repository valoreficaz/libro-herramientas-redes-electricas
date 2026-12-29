"""PPO base sobre el entorno de la red de cinco nudos.

Este script entrena un agente PPO estandar con Stable-Baselines3 sin
ninguna garantia de seguridad. Sirve de baseline contra el cual el
agente Safe PPO se compara en evaluate.py.

Uso:
    python3 parte3_safedrl/agents/ppo_baseline.py --steps 100000
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.vec_env import VecMonitor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from parte3_safedrl.env.env_5bus_curtailment import FiveBusCurtailmentEnv  # noqa: E402


def make_env(seed: int = 0):
    def _thunk():
        env = FiveBusCurtailmentEnv(seed=seed, stochastic=True)
        return env
    return _thunk


def train(steps: int, save_path: Path, log_dir: Path, seed: int = 0):
    env = make_vec_env(make_env(seed=seed), n_envs=4)
    env = VecMonitor(env, str(log_dir / "monitor_ppo.csv"))

    model = PPO(
        policy="MlpPolicy",
        env=env,
        learning_rate=3e-4,
        n_steps=512,
        batch_size=128,
        gamma=0.99,
        gae_lambda=0.95,
        clip_range=0.2,
        ent_coef=0.0,
        vf_coef=0.5,
        max_grad_norm=0.5,
        seed=seed,
        tensorboard_log=str(log_dir),
        verbose=1,
    )
    model.learn(total_timesteps=steps, tb_log_name="ppo")
    model.save(str(save_path))
    return model


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=200_000,
                        help="Total de pasos de entrenamiento")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    out_root = ROOT / "parte3_safedrl" / "runs"
    out_root.mkdir(exist_ok=True)
    save_path = args.out or (out_root / f"ppo_baseline_s{args.seed}")
    log_dir = out_root / "logs"
    log_dir.mkdir(exist_ok=True)

    print(f"Entrenando PPO base durante {args.steps} pasos (seed={args.seed})")
    train(args.steps, save_path, log_dir, seed=args.seed)
    print(f"Modelo guardado en {save_path}.zip")
    return 0


if __name__ == "__main__":
    sys.exit(main())

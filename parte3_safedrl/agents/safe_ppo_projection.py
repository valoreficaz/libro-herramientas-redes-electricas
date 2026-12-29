"""PPO seguro con capa de proyeccion sobre el entorno de la red de cinco nudos.

Este agente envuelve el entorno base con un wrapper que, antes de cada
paso, proyecta la accion propuesta por PPO sobre el conjunto de acciones
que mantienen las tensiones predichas dentro de la banda. La capa es la
del capitulo de aprendizaje por refuerzo seguro:

1. la red de la hora que se va a decidir se resuelve con la accion de
   referencia, bateria parada y ningun recorte, y da V0;
2. la matriz de sensibilidades S se calcula en ese mismo punto, con el
   jacobiano del flujo de cargas;
3. la capa resuelve el programa cuadratico de proyeccion con V0, S, la
   matriz D y las cotas de la accion, que dependen del estado de carga;
4. el entorno aplica la accion proyectada y resuelve el flujo de cargas
   completo, y el wrapper registra el error entre la tension predicha y
   la calculada.

Con matriz="aproximada" la capa usa la matriz fija de la resistencia del
camino comun, lo que permite comparar las dos en los ejercicios.

La diferencia clave frente a ppo_baseline.py es que el agente aprende
en presencia del filtro, de modo que las violaciones de tension son
mucho mas raras durante el entrenamiento.

Uso:
    python3 parte3_safedrl/agents/safe_ppo_projection.py --steps 100000
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.vec_env import VecMonitor

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from parte3_safedrl.env.env_5bus_curtailment import FiveBusCurtailmentEnv  # noqa: E402
from parte3_safedrl.safety.proyeccion import CapaProyeccion  # noqa: E402
from parte3_safedrl.safety.sensibilidades import (  # noqa: E402
    aproximada, por_jacobiano, tensiones_bt)


class SafetyProjectionWrapper(gym.Wrapper):
    """Wrapper que proyecta la accion antes de pasarla al entorno base."""

    def __init__(self, env: FiveBusCurtailmentEnv, matriz: str = "exacta"):
        super().__init__(env)
        if matriz not in ("exacta", "aproximada"):
            raise ValueError("matriz debe ser 'exacta' o 'aproximada'")
        self.matriz = matriz
        self.S_aprox = aproximada()
        self.capa = CapaProyeccion()
        self.proyecciones_episodio = 0
        self.no_garantizadas_episodio = 0

    def reset(self, **kwargs):
        self.proyecciones_episodio = 0
        self.no_garantizadas_episodio = 0
        return super().reset(**kwargs)

    def step(self, action):
        base = self.env.unwrapped
        # 1 y 2: punto de referencia de la hora y sensibilidades en el
        net = base.red_en_referencia()
        V0 = tensiones_bt(net)
        S = por_jacobiano(net) if self.matriz == "exacta" else self.S_aprox
        # 3: proyeccion
        u_min, u_max = base.cotas_accion()
        u, info = self.capa.proyectar(np.asarray(action, dtype=float), V0, S,
                                      base.matriz_D(), u_min, u_max)
        self.proyecciones_episodio += int(info["proyectada"])
        self.no_garantizadas_episodio += int(not info["garantizada"])
        # 4: paso real y error del modelo lineal
        obs, r, term, trunc, env_info = self.env.step(u.astype(np.float32))
        info["error_modelo_pu"] = float(np.max(np.abs(env_info["v_bt_pu"] - info["v_predicha"])))
        env_info["projection"] = info
        if term:
            env_info["proyecciones_episodio"] = self.proyecciones_episodio
            env_info["no_garantizadas_episodio"] = self.no_garantizadas_episodio
        return obs, r, term, trunc, env_info


def make_safe_env(seed: int = 0, matriz: str = "exacta"):
    def _thunk():
        base = FiveBusCurtailmentEnv(seed=seed, stochastic=True)
        return SafetyProjectionWrapper(base, matriz=matriz)
    return _thunk


def train(steps: int, save_path: Path, log_dir: Path, seed: int = 0,
          matriz: str = "exacta"):
    env = make_vec_env(make_safe_env(seed=seed, matriz=matriz), n_envs=2)  # cada paso resuelve un QP
    env = VecMonitor(env, str(log_dir / "monitor_safeppo.csv"))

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
    model.learn(total_timesteps=steps, tb_log_name="safe_ppo")
    model.save(str(save_path))
    return model


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=200_000)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--matriz", choices=["exacta", "aproximada"], default="exacta")
    args = parser.parse_args()

    out_root = ROOT / "parte3_safedrl" / "runs"
    out_root.mkdir(exist_ok=True)
    nombre = "safe_ppo" if args.matriz == "exacta" else "safe_ppo_aprox"
    save_path = args.out or (out_root / f"{nombre}_s{args.seed}")
    log_dir = out_root / "logs"
    log_dir.mkdir(exist_ok=True)

    print(f"Entrenando Safe PPO con proyeccion durante {args.steps} pasos (seed={args.seed})")
    train(args.steps, save_path, log_dir, seed=args.seed, matriz=args.matriz)
    print(f"Modelo guardado en {save_path}.zip")
    return 0


if __name__ == "__main__":
    sys.exit(main())

# Herramientas para redes eléctricas, código del libro: Instanciación de PPO sobre el entorno de cinco nudos
from stable_baselines3 import PPO
from stable_baselines3.common.env_util import make_vec_env
from parte3_safedrl.agents.ppo_baseline import make_env

env = make_vec_env(make_env(seed=0), n_envs=4)
model = PPO('MlpPolicy', env,
            learning_rate=3e-4, n_steps=512, batch_size=128,
            gamma=0.99, gae_lambda=0.95, clip_range=0.2,
            seed=0, verbose=1)
model.learn(total_timesteps=200_000)

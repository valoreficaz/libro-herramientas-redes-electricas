# Herramientas para redes eléctricas, código del libro: Entrenamiento y evaluación de PPO en el entorno de la batería
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy
from bateria_nudo import BateriaNudo      # el código anterior, en bateria_nudo.py

env = BateriaNudo()
modelo = PPO("MlpPolicy", env, n_steps=240, batch_size=60, gamma=0.99,
             learning_rate=3e-4, seed=0, verbose=0)
modelo.learn(total_timesteps=30_000)
media, desv = evaluate_policy(modelo, env, n_eval_episodes=1, deterministic=True)
print(f"recompensa del agente: {media:.2f}")

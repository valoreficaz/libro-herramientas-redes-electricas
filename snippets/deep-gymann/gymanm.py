# Herramientas para redes eléctricas, código del libro: Uso elemental de Gym-ANM
# Se instala con: python3 -m pip install gym-anm
import gym_anm                    # registra los entornos de Gym-ANM
import gymnasium as gym

env = gym.make('ANM6Easy-v0')
obs, info = env.reset(seed=0)
for t in range(96):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        break
env.close()

# Ejemplo del libro, parte de aprendizaje por refuerzo seguro. Comprobado el 13/12/2026.
import numpy as np
import gymnasium as gym
from gymnasium import spaces

class BateriaNudo(gym.Env):
    """Un nudo con fotovoltaica, demanda y batería, en pasos de una hora.
    Excedente por encima del límite de exportación se recorta."""

    def __init__(self, e_max=50.0, p_max=20.0, p_export=30.0, seed=None):
        self.e_max, self.p_max, self.p_export = e_max, p_max, p_export
        horas = np.arange(24)
        self.fv = 100 * np.clip(np.sin(np.pi * (horas - 6) / 12), 0, None)   # kW
        self.demanda = 20 + 10 * (horas >= 19)                               # kW
        self.action_space = spaces.Box(-1.0, 1.0, shape=(1,), dtype=np.float32)
        self.observation_space = spaces.Box(0.0, 1.0, shape=(3,), dtype=np.float32)

    def _obs(self):
        return np.array([self.t / 23, self.e / self.e_max,
                         self.fv[self.t] / 100], dtype=np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.t, self.e = 0, 0.5 * self.e_max
        return self._obs(), {}

    def step(self, accion):
        p_bat = float(np.clip(accion[0], -1, 1)) * self.p_max   # >0 carga
        p_bat = min(p_bat, self.e_max - self.e)                  # no pasar de lleno
        p_bat = max(p_bat, -self.e)                              # ni de vacío
        self.e += p_bat
        neto = self.fv[self.t] - self.demanda[self.t] - p_bat    # >0 exporta
        recorte = max(0.0, neto - self.p_export)
        compra = max(0.0, -neto)
        recompensa = -(recorte + 2.0 * compra) / 100             # escala ~1
        self.t += 1
        terminado = self.t == 24
        if terminado:
            self.t = 23                                          # última observación válida
        return self._obs(), recompensa, terminado, False, {"recorte": recorte}

if __name__ == "__main__":
    from gymnasium.utils.env_checker import check_env
    env = BateriaNudo()
    check_env(env)
    for nombre, politica in [("pasiva", lambda o: [0.0]),
                             ("aleatoria", lambda o: env.action_space.sample()),
                             ("regla", lambda o: [1.0 if o[2] > 0.5 else -1.0])]:
        obs, _ = env.reset(seed=0); env.action_space.seed(0)
        total, rec = 0.0, 0.0
        terminado = False
        while not terminado:
            obs, r, terminado, _, info = env.step(politica(obs))
            total += r; rec += info["recorte"]
        print(f"{nombre:10s} recompensa {total:6.2f}  recorte {rec:5.1f} kWh")

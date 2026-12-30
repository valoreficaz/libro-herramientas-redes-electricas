# Herramientas para redes eléctricas, código del libro: Espacios del entorno de cinco nudos (extracto)
class FiveBusCurtailmentEnv(gym.Env):
    def __init__(self, seed=None, stochastic=True, horizon_steps=24):
        # ...
        self.action_space = spaces.Box(
            low =np.array([-1.0, 0.0, 0.0], dtype=np.float32),
            high=np.array([+1.0, 1.0, 1.0], dtype=np.float32),
            dtype=np.float32,
        )
        self.observation_space = spaces.Box(low=obs_low, high=obs_high,
                                             dtype=np.float32)

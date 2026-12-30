# Herramientas para redes eléctricas, código del libro: Carga del perfil 24 h y muestreo estocástico
import numpy as np, pandas as pd

profiles  = pd.read_csv('data/profiles_24h.csv')
load_base = profiles['load_factor'].to_numpy()
pv_base   = profiles['pv_factor'].to_numpy()

# Ruido gaussiano sobre los valores de una hora
t        = 13
rng      = np.random.default_rng(seed=0)
load_now = load_base[t] * (1.0 + 0.05 * rng.standard_normal())
pv_now   = pv_base[t]   * (1.0 + 0.10 * rng.standard_normal())

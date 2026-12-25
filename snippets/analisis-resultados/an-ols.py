# Herramientas para redes eléctricas, código del libro: Regresión de la tensión máxima frente a la potencia instalada
import numpy as np
import statsmodels.api as sm

rng = np.random.default_rng(5)
# 40 casos simulados: potencia FV instalada (kWp) y tensión máxima (pu)
p = rng.uniform(0, 200, 40)
v = 1.000 + 2.4e-4 * p + rng.normal(0, 0.003, 40)

modelo = sm.OLS(v, sm.add_constant(p)).fit()
b0, b1 = modelo.params
lo, hi = modelo.conf_int(0.05)[1]
print(f"pendiente {b1 * 100:.4f} pu/100 kWp, IC [{lo * 100:.4f}, {hi * 100:.4f}]")
print(f"R2 {modelo.rsquared:.3f}, P para 1,05 pu: {(1.05 - b0) / b1:.0f} kWp")

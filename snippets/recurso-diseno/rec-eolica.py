# Herramientas para redes eléctricas, código del libro: Factor de capacidad de una turbina con una distribución de Weibull
import math
import numpy as np
from scipy import stats
from windpowerlib import WindTurbine

turbina = WindTurbine(turbine_type="E-126/4200", hub_height=135)
curva = turbina.power_curve                     # wind_speed en m/s, value en W

v10, alfa = 5.5, 0.14                           # media a 10 m y exponente de cizalladura
v_buje = v10 * (135 / 10) ** alfa               # ley potencial
k = 2.0                                         # forma de Weibull; con k = 2 es Rayleigh
c = v_buje / math.gamma(1 + 1 / k)              # escala que da la media v_buje

v = np.linspace(0, 30, 3001)
f = stats.weibull_min.pdf(v, k, scale=c)
p = np.interp(v, curva.wind_speed, curva.value, left=0, right=0)
fc = np.trapezoid(p * f, v) / turbina.nominal_power
print(f"{v_buje:.2f} m/s en el buje, factor de capacidad {fc:.3f}")

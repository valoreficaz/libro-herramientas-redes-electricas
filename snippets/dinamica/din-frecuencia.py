# Herramientas para redes eléctricas, código del libro: Respuesta de frecuencia ante la pérdida de un 5 % de la generación
import numpy as np
from scipy.integrate import solve_ivp

H, D, R, T = 4.0, 1.0, 0.05, 6.0    # inercia s, amortiguamiento, estatismo, retraso s
dP, f0 = -0.05, 50.0                # perdida de generacion en pu, frecuencia nominal

def modelo(t, x):
    df, pm = x                      # desvio de frecuencia y de potencia mecanica, pu
    return [(pm + dP - D * df) / (2 * H), (-df / R - pm) / T]

sol = solve_ivp(modelo, (0, 30), [0.0, 0.0], max_step=0.01)
df = sol.y[0] * f0
print(f"RoCoF inicial {dP / (2 * H) * f0:.3f} Hz/s")
print(f"Minimo {f0 + df.min():.3f} Hz a los {sol.t[df.argmin()]:.1f} s")
print(f"Final {f0 + df[-1]:.3f} Hz")

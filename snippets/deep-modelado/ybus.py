# Herramientas para redes eléctricas, código del libro: Matriz de admitancias del alimentador de media tensión
import numpy as np

V_KV, S_MVA = 20.0, 10.0
Z_BASE = V_KV**2 / S_MVA                      # ohm
r, x, c_nf, L = 0.307, 0.39, 9.0, 4.0         # ohm/km, ohm/km, nF/km, km
w = 2 * np.pi * 50
z = (r + 1j * x) * L / Z_BASE                 # impedancia serie del tramo, pu
b = w * c_nf * 1e-9 * L * Z_BASE              # susceptancia total del tramo, pu

n = 4
Y = np.zeros((n, n), dtype=complex)
for i in range(n - 1):                        # tramos 1-2, 2-3 y 3-4
    j = i + 1
    y = 1 / z
    Y[i, i] += y + 1j * b / 2
    Y[j, j] += y + 1j * b / 2
    Y[i, j] -= y
    Y[j, i] -= y
print(np.round(Y, 2))

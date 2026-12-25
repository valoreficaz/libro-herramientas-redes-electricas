# Herramientas para redes eléctricas, código del libro: Barrido hacia atrás y hacia delante en el alimentador de media tensión
import numpy as np

z = (0.307 + 0.39j) * 4.0 / 40.0             # tramo de 4 km en pu (20 kV, 10 MVA)
ysh = 1j * 2*np.pi*50 * 9e-9 * 4.0 * 40.0 / 2 # media susceptancia del tramo, pu
p = np.array([0.0, 2.0, 2.5, 1.5]) / 10.0     # demanda en pu; nudo 1 = subestacion
s = p + 1j * p * np.tan(np.arccos(0.97))
y_nudo = np.array([1, 2, 2, 1]) * ysh         # capacidad concentrada en cada nudo

V = np.full(4, 1.03 + 0j)
for it in range(20):
    i_nudo = np.conj(s / V) + y_nudo * V       # hacia atras: corriente de cada nudo
    i_tramo = np.cumsum(i_nudo[::-1])[::-1][1:]  # tramo k alimenta los nudos k+1...
    V_nueva = V.copy()
    for k in range(3):                         # hacia delante: caida de cada tramo
        V_nueva[k + 1] = V_nueva[k] - z * i_tramo[k]
    if np.max(np.abs(V_nueva - V)) < 1e-10:
        break
    V = V_nueva
perdidas = np.sum(np.abs(i_tramo)**2 * z.real) * 10e3   # kW
print(np.round(np.abs(V), 4), round(perdidas, 1))       # 0,9826 pu y 180,3 kW

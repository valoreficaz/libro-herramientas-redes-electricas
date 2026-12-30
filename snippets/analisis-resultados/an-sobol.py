# Herramientas para redes eléctricas, código del libro: Índices de Sobol del coste nivelado
import numpy as np
from SALib.sample import sobol as muestreo
from SALib.analyze import sobol
# lcoe() es la función de an-ic.py, que se copia aquí

problema = {"num_vars": 3,
            "names": ["produccion", "inversion", "tasa"],
            "bounds": [[1450, 1850], [500, 700], [0.03, 0.08]]}
X = muestreo.sample(problema, 1024, seed=1)      # 1024 x (2*3 + 2) = 8192 casos
Y = np.array([lcoe(*x) for x in X])
Si = sobol.analyze(problema, Y, seed=1)
for nombre, s1, st in zip(problema["names"], Si["S1"], Si["ST"]):
    print(f"{nombre:11s} S1 = {s1:.2f}  ST = {st:.2f}")

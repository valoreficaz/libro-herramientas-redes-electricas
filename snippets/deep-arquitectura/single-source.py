# Herramientas para redes eléctricas, código del libro: Una sola descripción de la red para tres usos
from data import network_5bus as nw
print(nw.summary())                     # número de nudos, líneas, cargas...

# Consumidor 1: flujo de cargas con pandapower (parte1_simulacion)
net = build_network()                   # lee nw y crea la red de pandapower
# Consumidor 2: flujo óptimo en Pyomo o CVXPY (parte2_optimizacion)
datos_opf = build_opf_data(load_scale=1.0, pv_scale=1.0)
# Consumidor 3: entorno de aprendizaje (parte3_safedrl)
env = FiveBusCurtailmentEnv()

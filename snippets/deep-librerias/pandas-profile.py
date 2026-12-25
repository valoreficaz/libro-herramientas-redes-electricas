# Herramientas para redes eléctricas, código del libro: Carga de un perfil temporal
import pandas as pd

perfil = pd.read_csv('data/load.csv', parse_dates=['timestamp'])
perfil = perfil.set_index('timestamp')
diario = perfil.resample('D').mean()
print(diario.head())

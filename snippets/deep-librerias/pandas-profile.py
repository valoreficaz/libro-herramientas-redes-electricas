# Herramientas para redes eléctricas, código del libro: Carga de un perfil horario
import pandas as pd

perfil = pd.read_csv('data/profiles_24h.csv', index_col='hour')
print(perfil.head())
print(perfil.agg(['mean', 'max']))                        # media y máximo del día
print('Hora de más sol:', perfil['pv_factor'].idxmax())

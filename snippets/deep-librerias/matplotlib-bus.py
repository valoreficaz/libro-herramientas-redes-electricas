# Herramientas para redes eléctricas, código del libro: Gráfico de tensiones por nudo
import matplotlib.pyplot as plt

nudos     = [1, 2, 3, 4, 5]                          # red de cinco nudos, mediodía
tensiones = [1.028, 1.042, 1.060, 1.038, 1.030]

fig, ax = plt.subplots(figsize=(5, 3))
ax.bar(nudos, tensiones, color='#1f3a5f')
ax.axhline(1.05, color='red', linestyle='--', label='V_max')
ax.axhline(0.95, color='red', linestyle='--', label='V_min')
ax.set_ylim(0.90, 1.10)
ax.set_xlabel('Nudo'); ax.set_ylabel('V (pu)')
ax.legend()
fig.tight_layout()
fig.savefig('tensiones.pdf')

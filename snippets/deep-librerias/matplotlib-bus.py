# Herramientas para redes eléctricas, código del libro: Gráfico de tensiones por bus
import matplotlib.pyplot as plt

buses     = list(range(1, 7))
tensiones = [1.00, 0.98, 1.02, 0.97, 1.04, 1.01]

fig, ax = plt.subplots(figsize=(5, 3))
ax.bar(buses, tensiones, color='#1f3a5f')
ax.axhline(1.05, color='red', linestyle='--', label='V_max')
ax.axhline(0.95, color='red', linestyle='--', label='V_min')
ax.set_xlabel('Bus'); ax.set_ylabel('V (p.u.)')
ax.legend()
fig.tight_layout()
fig.savefig('voltages.pdf')

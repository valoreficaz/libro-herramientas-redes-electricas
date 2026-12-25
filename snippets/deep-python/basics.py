# Herramientas para redes eléctricas, código del libro: Tipos básicos y control de flujo
# Calculo de impedancia equivalente serie
resistencias = [0.5, 1.2, 2.0]      # ohmios
inductancias = [1e-3, 2e-3, 5e-3]   # henrios
frecuencia   = 50.0                 # Hz

omega   = 2 * 3.14159 * frecuencia
z_total = 0.0 + 0.0j
for r, l in zip(resistencias, inductancias):
    z_total += complex(r, omega * l)

print(f'Z = {z_total:.3f} ohm')
print(f'|Z| = {abs(z_total):.3f} ohm')

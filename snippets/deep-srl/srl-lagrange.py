# Herramientas para redes eléctricas, código del libro: Ascenso primal y dual en un problema de un parámetro
# x: fracción de potencia inyectada; recompensa J = x, coste Jc = x**2
x, lam, eps = 1.0, 0.0, 0.25
eta_x, eta_lam = 0.1, 0.5
for k in range(301):
    if k in (0, 1, 2, 3, 5, 10, 20, 50, 100, 300):
        print(f"k={k:3d}  x={x:.3f}  coste={x**2:.3f}  lambda={lam:.3f}")
    x = min(1.0, max(0.0, x + eta_x * (1 - lam * 2 * x)))   # mejora la política
    lam = max(0.0, lam + eta_lam * (x**2 - eps))            # ajusta el precio

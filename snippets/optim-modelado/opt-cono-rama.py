# Herramientas para redes eléctricas, código del libro: Una rama del alimentador como problema cónico, con CVXPY y Clarabel
import cvxpy as cp
r, x = 0.30094, 0.03891          # linea de 300 m de LA-56, pu en 250 kVA
p, q = 0.12, 0.04                # carga de 30 kW y 10 kvar, pu
v0 = 1.0                         # tension de cabecera al cuadrado
P, Q, l, v1 = cp.Variable(), cp.Variable(), cp.Variable(), cp.Variable()
restricciones = [
    P - r*l == p,                                    # balance de activa
    Q - x*l == q,                                    # balance de reactiva
    v1 == v0 - 2*(r*P + x*Q) + (r**2 + x**2)*l,      # caida de tension
    cp.SOC(l + v0, cp.hstack([2*P, 2*Q, l - v0])),   # cono rotado P^2+Q^2 <= v0*l
]
problema = cp.Problem(cp.Minimize(P), restricciones)  # minimizar la potencia importada
problema.solve(solver=cp.CLARABEL)
print(f"l = {l.value:.5f}  |V1| = {v1.value**0.5:.4f} pu  perdidas = {r*l.value*250:.2f} kW")
print(f"holgura del cono v0*l - P^2 - Q^2 = {v0*l.value - P.value**2 - Q.value**2:.1e}")

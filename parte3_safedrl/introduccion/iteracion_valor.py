# Ejemplo del libro, parte de aprendizaje por refuerzo seguro. Comprobado el 13/12/2026.
# Estado: (franja, carga) con franja 0 = sol, 1 = noche y carga 0, 1 o 2 unidades
# Acción: 0 = cargar una unidad, 1 = esperar, 2 = descargar una unidad
estados = [(f, e) for f in (0, 1) for e in (0, 1, 2)]
gamma = 0.9

def paso(f, e, a):
    """Devuelve el estado siguiente y la recompensa."""
    if a == 0 and e < 2:            # cargar
        e2, r = e + 1, (1.0 if f == 0 else -1.0)   # sol: excedente; noche: compra
    elif a == 2 and e > 0:          # descargar
        e2, r = e - 1, (2.0 if f == 1 else 0.0)    # noche: evita comprar
    else:                           # esperar o acción imposible
        e2, r = e, 0.0
    return (1 - f, e2), r           # la franja alterna

def validas(f, e):
    """Acciones posibles: esperar siempre, cargar si no está llena,
    descargar si no está vacía."""
    return [1] + ([0] if e < 2 else []) + ([2] if e > 0 else [])

V = {s: 0.0 for s in estados}
for it in range(200):
    V_nuevo = {s: max(r + gamma * V[s2] for s2, r in
                      (paso(*s, a) for a in validas(*s))) for s in estados}
    if max(abs(V_nuevo[s] - V[s]) for s in estados) < 1e-6:
        break
    V = V_nuevo

nombres = ["cargar", "esperar", "descargar"]
for s in estados:
    q = {a: r + gamma * V[s2] for a in validas(*s) for s2, r in [paso(*s, a)]}
    print(f"franja {'sol  ' if s[0] == 0 else 'noche'} carga {s[1]}: "
          f"V = {V[s]:5.2f}  mejor acción: {nombres[max(q, key=q.get)]}")
print("iteraciones:", it)

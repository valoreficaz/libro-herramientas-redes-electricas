# Herramientas para redes eléctricas, código del libro: Fases 2 y 3: capacidad del nudo 3 por bisección
def admisible(net, v):
    return (v.iloc[1:].max() <= nw.V_MAX_PU
            and net.res_line.loading_percent.max() <= 100
            and net.res_trafo.loading_percent.max() <= 100)

def capacidad(net, fp=1.0, fd=0.76, p2=10.0):
    tan = (1/fp**2 - 1)**0.5
    a, b = 0.0, 250.0                # kW: a cumple y b no
    while b - a > 0.01:
        p = (a + b)/2
        v, _ = resolver(net, fd, p2, p, -p*tan)
        if admisible(net, v):
            a = p
        else:
            b = p
    return a

for fp in (1.0, 0.95, 0.90):
    print(fp, round(capacidad(red, fp), 1))

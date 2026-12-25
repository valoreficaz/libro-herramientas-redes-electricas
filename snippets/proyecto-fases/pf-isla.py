# Herramientas para redes eléctricas, código del libro: Fase 4: salto de tensión y frecuencia en isla
con = resolver(red, 0.76, 10.0, 120.0)[0]
sin = resolver(red, 0.76, 10.0, 0.0)[0]
print((100*(con - sin)).round(1))            # % de la nominal

def isla(escalon_kw, sn=30.0, he=2.0, mp=0.02, dt=1e-3, t_fin=1.0):
    """Frecuencia tras conectar una carga, en Hz."""
    w, f = 0.0, []
    for _ in range(int(t_fin/dt)):
        f.append(nw.F_HZ*(1 + w))
        w += dt*(-escalon_kw/sn - w/mp)/(2*he)
    return np.array(f)

f = isla(10.0)
print((f[1] - f[0])/1e-3, f[-1])             # Hz/s y Hz

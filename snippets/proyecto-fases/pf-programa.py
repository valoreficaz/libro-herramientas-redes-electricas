# Herramientas para redes eléctricas, código del libro: Fase 5: programa de un día con Pyomo y HiGHS
def linealizar(net, h, fp):
    """Tensiones de la hora h y su cambio por kW recortado y cargado."""
    fd, fv = perfil.load_factor[h], perfil.pv_factor[h]
    tan = (1/fp**2 - 1)**0.5
    p = 120*fv
    v0 = resolver(net, fd, 10*fv, p, -p*tan)[0]
    sr = resolver(net, fd, 10*fv, p - 1, -(p - 1)*tan)[0] - v0
    sb = resolver(net, fd, 10*fv, p, -p*tan, 1.0)[0] - v0
    return v0, sr, sb

def programar(net, pbat=30.0, ebat=50.0, fp=1.0, perdidas=1.0):
    b = nw.BESS_UNITS[0]
    H, N = range(24), [x.name for x in nw.BUSES[1:]]
    m = pe.ConcreteModel()
    m.r = pe.Var(H, bounds=lambda m, h: (0, 120*perfil.pv_factor[h]))
    m.c = pe.Var(H, bounds=(0, pbat))
    m.d = pe.Var(H, bounds=(0, pbat))
    m.e = pe.Var(H, bounds=(b.soc_min*ebat, b.soc_max*ebat))
    m.falta = pe.Var(H, domain=pe.NonNegativeReals)
    m.soc = pe.Constraint(H, rule=lambda m, h: m.e[(h + 1) % 24]
                          == m.e[h] + b.eta_ch*m.c[h] - m.d[h]/b.eta_dis)
    m.v = pe.ConstraintList()
    for h in H:
        v0, sr, sb = linealizar(net, h, fp)
        for n in N:
            v = v0[n] + sr[n]*m.r[h] + sb[n]*(m.c[h] - m.d[h])
            m.v.add(v <= nw.V_MAX_PU)
            m.v.add(v >= nw.V_MIN_PU - m.falta[h])
    m.obj = pe.Objective(expr=sum(
        m.r[h] + 1e5*m.falta[h]
        + perdidas*((1 - b.eta_ch)*m.c[h] + (1/b.eta_dis - 1)*m.d[h])
        + 0.01*(m.c[h] + m.d[h]) for h in H))
    pe.SolverFactory('appsi_highs').solve(m)
    datos = dict(recorte=m.r, carga=m.c, descarga=m.d, energia=m.e)
    return pd.DataFrame({k: [pe.value(x[h]) for h in H]
                         for k, x in datos.items()})

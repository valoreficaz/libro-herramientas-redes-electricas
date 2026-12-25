# Herramientas para redes eléctricas, código del libro: Fase 1: comprobación con un barrido propio
def barrido(fd, p2=0.0, p3=0.0, q3=0.0, pb=0.0):
    t = nw.TRAFO
    zt = t.vkr_percent + 1j*(t.vk_percent**2 - t.vkr_percent**2)**0.5
    z = [zt/100/(1e3*t.sn_mva)]              # pu en base de 1 kVA
    z += [l.length_km*(l.r_ohm_per_km + 1j*l.x_ohm_per_km)/160.0
          for l in nw.LINES]                 # 400**2/1000 = 160 ohm
    s = np.zeros(6, complex)                 # consumo de cada nudo, kVA
    for c in nw.LOADS:
        s[int(c.bus[-1])] += fd*(c.p_kw + 1j*c.q_kvar)
    s[2] -= p2
    s[3] -= p3 + 1j*q3
    s[4] += pb
    v = np.full(6, nw.V_SLACK_PU, complex)
    for _ in range(50):
        i = np.conj(s/v)                     # hacia atras
        for k in range(1, 6):                # hacia delante
            v[k] = v[k-1] - z[k-1]*i[k:].sum()
    return abs(v)

for caso in ((1.00, 0.0, 0.0), (0.76, 10.0, 120.0)):
    dif = barrido(*caso) - resolver(red, *caso)[0].to_numpy()
    print(f'mayor diferencia: {abs(dif).max():.5f} pu')

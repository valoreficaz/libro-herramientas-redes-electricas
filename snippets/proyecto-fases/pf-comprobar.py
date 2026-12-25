# Herramientas para redes eléctricas, código del libro: Fase 5: comprobación en alterna del programa
def comprobar(net, plan, fp=1.0):
    tan = (1/fp**2 - 1)**0.5
    v = []
    for h in range(24):
        fd, fv = perfil.load_factor[h], perfil.pv_factor[h]
        p = 120*fv - plan.recorte[h]
        bat = plan.carga[h] - plan.descarga[h]
        v.append(resolver(net, fd, 10*fv, p, -p*tan, bat)[0].iloc[1:])
    return max(x.max() for x in v), min(x.min() for x in v)

disponible = 120*perfil.pv_factor.sum()
opciones = {'recorte': dict(pbat=0.0),
            'recorte y reactiva': dict(pbat=0.0, fp=0.95),
            'bateria': dict(),
            'bateria y reactiva': dict(fp=0.95),
            'bateria de 60 kW y 200 kWh': dict(pbat=60.0, ebat=200.0)}
for nombre, o in opciones.items():
    plan = programar(red, **o)
    vmax, vmin = comprobar(red, plan, o.get('fp', 1.0))
    print(f'{nombre:28s} {100*plan.recorte.sum()/disponible:5.1f} % '
          f'{vmax:.4f} {vmin:.4f}')

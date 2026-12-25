# Herramientas para redes eléctricas, código del libro: Datos personales, hoja de resultados y corrección
def factores(a):
    return 0.90 + 0.02*(a % 11), 0.90 + 0.02*((a//11) % 11)

def fase2(a):
    k1, k2 = factores(a)
    net = construir_red()
    cap = capacidad(net, 1.0, 0.76*k1, 10*k2)
    v, perdidas = resolver(net, 0.76*k1, 10*k2, cap)
    filas = [('F2.1', 'Capacidad del nudo 3', 'kW', cap, 0.02*cap),
             ('F2.2', 'Tension del nudo 3', 'pu', v['Bus3'], 0.002),
             ('F2.3', 'Perdidas', 'kW', perdidas, 0.05*perdidas)]
    return pd.DataFrame(filas, columns=['codigo', 'magnitud', 'unidad',
                                        'valor', 'tolerancia'])

def corregir(entrega, a):
    ref = fase2(a).set_index('codigo')
    val = entrega.set_index('codigo').valor.reindex(ref.index)
    return (val - ref.valor).abs() <= ref.tolerancia

hoja = fase2(60)
hoja.to_csv('fase2_60.csv', index=False)
print(hoja.round(3))
print(corregir(pd.read_csv('fase2_60.csv'), 60))

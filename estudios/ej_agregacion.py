"""Agregación compensatoria frente a no compensatoria con tres subíndices, capítulo
«Sensibilidad, robustez y decisión con varios criterios».

Uso, desde la raíz del repositorio:
    python3 estudios/ej_agregacion.py

Imprime las cifras del ejemplo y guarda fig_exp_agregacion en figs/.
"""
import numpy as np
import matplotlib.pyplot as plt
from estilo import ANCHO, AZUL, GRANATE, ejes, guardar, num

w = np.array([1, 1, 1]) / 3
sis = {'A': np.array([0.70, 0.70, 0.70]),
       'B': np.array([0.98, 0.97, 0.20]),
       'C': np.array([0.85, 0.60, 0.55])}


def arit(p, w=w):
    return float(np.dot(w, p))


def geo(p, w=w):
    return float(np.prod(p ** w))


def mini(p, w=w):
    return float(np.min(p))


def potencia(p, r, w=w):
    if r == 0:
        return geo(p, w)
    return float(np.dot(w, p ** r) ** (1 / r))


for s, p in sis.items():
    print(s, p, 'arit %.3f geo %.3f min %.3f  M_-2 %.3f' % (arit(p), geo(p), mini(p), potencia(p, -2)))
for nom, f in (('arit', arit), ('geo', geo), ('min', mini)):
    orden = sorted(sis, key=lambda s: -f(sis[s]))
    print(nom, 'orden', orden)

# compensación desde A: cae phi3 en 0,1 y en la mitad
A = sis['A']
for nuevo3 in (0.6, 0.35):
    d = A[2] - nuevo3
    # aritmética: incremento necesario repartido en phi1 y phi2 a partes iguales
    inc_ar = d / 2
    # geométrica: phi1*phi2 = 0,49*0,7/nuevo3 con phi1=phi2
    v = np.sqrt(0.49 * 0.7 / nuevo3)
    print('phi3 de 0,70 a %.2f: aritmetica phi1=phi2=%.3f (+%.3f); geometrica phi1=phi2=%.3f (+%.3f)' % (
        nuevo3, 0.7 + inc_ar, inc_ar, v, v - 0.7))
    # solo con phi1
    print('   solo con phi1: aritmetica %.3f, geometrica %.3f' % (0.7 + d, 0.7 * 0.7 / nuevo3))

# tasa marginal de sustitucion en C: dphi1/dphi3 a agregado constante
C = sis['C']
print('TMS aritmetica: %.3f; geometrica en C: %.3f' % (-w[2] / w[0], -(w[2] / w[0]) * (C[0] / C[2])))
# derivada composicional del peso
for s, p in sis.items():
    M = geo(p)
    print(s, 'dM/dw_k =', np.round(M * np.log(p / M), 4))
# comprobación numérica de la derivada con renormalización proporcional
p = sis['C']
for kk in range(3):
    dlt = 1e-6
    e = np.zeros(3); e[kk] = 1
    wp = (w + dlt * e) / (1 + dlt)
    print('  num k=%d: %.4f' % (kk, (geo(p, wp) - geo(p)) / dlt))
# invarianza de la ordenación geométrica ante reescalado de un subíndice
cfac = 0.5
for s in sis:
    q = sis[s].copy(); q[0] *= cfac
    print('reescalado phi1 x0,5', s, 'geo %.3f arit %.3f' % (geo(q), arit(q)))

# --- figura: curvas de nivel en el plano (phi1, phi3) con phi2 = 0,7 ---------------------------
g = np.linspace(0.001, 1, 400)
P1, P3 = np.meshgrid(g, g)
fig, axs = plt.subplots(1, 3, figsize=(ANCHO, 1.75))
niveles = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
paneles = (('a', (P1 + 0.7 + P3) / 3),
           ('b', (P1 * 0.7 * P3) ** (1 / 3)),
           ('c', np.minimum(np.minimum(P1, 0.7), P3)))
# posición de los rótulos: sobre la diagonal, donde las curvas están separadas
for ax, (letra, Z) in zip(axs, paneles):
    ax.contour(P1, P3, Z, levels=niveles, colors=AZUL, linewidths=0.9)
    ax.set_aspect('equal')
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([0, 0.5, 1])
    ax.set_yticks([0, 0.5, 1])
    zd = np.diag(Z)
    for niv in niveles:
        if niv >= zd.max() - 1e-9 or niv <= zd.min():
            continue
        x = np.interp(niv, zd, g)
        if abs(x - 0.7) < 0.04:         # ahí está el punto del sistema A
            continue
        ax.text(x, x, num(niv, 1), fontsize=5.4, color=AZUL, ha='center', va='center',
                bbox=dict(facecolor='white', edgecolor='none', pad=0.6))
    if letra != 'c':                    # la curva de 0,7 pasa por el punto
        x = 0.88
        y = 1.4 - x if letra == 'a' else 0.49 / x
        ax.text(x, y, num(0.7, 1), fontsize=5.4, color=AZUL, ha='center', va='center',
                bbox=dict(facecolor='white', edgecolor='none', pad=0.6))
    ax.plot(0.7, 0.7, 'o', color=GRANATE, ms=4, mec='white', mew=0.6)
    ejes(ax, '$\\Phi_1$', '$\\Phi_3$', letra, rejilla=False)
fig.subplots_adjust(left=0.075, right=0.985, bottom=0.14, top=0.9, wspace=0.32)
guardar(fig, 'fig_exp_agregacion')

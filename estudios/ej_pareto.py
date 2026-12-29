"""Ejemplo de frente de Pareto y divergencia de óptimos, capítulo
«Sensibilidad, robustez y decisión con varios criterios».

Modelo sintético: cielo despejado todo el año en Sevilla, generador de 3 kWp, demanda residencial
con punta vespertina. Es un modelo simplificado que muestra la forma del frente.

Uso, desde la raíz del repositorio:
    python3 estudios/ej_pareto.py

Imprime las cifras del ejemplo y guarda fig_exp_pareto en figs/.
"""
import numpy as np
import matplotlib.pyplot as plt
from estilo import ANCHO, AZUL, GRANATE, GRIS, OCRE, ejes, guardar

PHI = np.radians(37.4)
PNOM = 3.0          # kWp
PR = 0.85

n = np.arange(1, 366)
h = np.arange(24)
N, Hh = np.meshgrid(n, h, indexing='ij')
dec = np.radians(23.45 * np.sin(np.radians(360 * (284 + N) / 365)))
w = np.radians(15 * (Hh + 0.5 - 12))
cosz = np.sin(PHI) * np.sin(dec) + np.cos(PHI) * np.cos(dec) * np.cos(w)
sol = cosz > 0.02
am = np.where(sol, 1 / np.maximum(cosz, 0.02), np.inf)
Gbn = np.where(sol, 1100 * 0.7 ** (am ** 0.678), 0.0)
Gdh = 0.12 * Gbn * np.maximum(cosz, 0)

perfil = np.array([.3]*7 + [.5, .5] + [.35]*5 + [1.3]*5 + [.8]*4 + [.4])
D = np.tile(perfil, (365, 1))
Edem = D.sum()


def gen(beta, gam):
    b, g = np.radians(beta), np.radians(gam)
    ct = (np.sin(dec) * np.sin(PHI) * np.cos(b) - np.sin(dec) * np.cos(PHI) * np.sin(b) * np.cos(g)
          + np.cos(dec) * np.cos(PHI) * np.cos(b) * np.cos(w)
          + np.cos(dec) * np.sin(PHI) * np.sin(b) * np.cos(g) * np.cos(w)
          + np.cos(dec) * np.sin(b) * np.sin(g) * np.sin(w))
    poa = Gbn * np.maximum(ct, 0) + Gdh * (1 + np.cos(b)) / 2
    return PNOM * PR * poa / 1000


def objetivos(beta, gam):
    P = gen(beta, gam)
    E = P.sum()
    Eaut = np.minimum(P, D).sum()
    Eexp = E - Eaut
    return E, Eaut / E, Eaut / Edem, Eexp


B = np.arange(0, 91, 5)
G = np.arange(-90, 91, 5)
filas = []
for bb in B:
    for gg in G:
        E, scr, ssr, eexp = objetivos(bb, gg)
        filas.append((bb, gg, E, scr, ssr, eexp))
A = np.array(filas)
iE = A[:, 2].argmax(); iS = A[:, 4].argmax(); iC = A[:, 3].argmax()
print('malla', len(A), 'Edem', round(Edem))
print('optimo E', A[iE, :2], 'E=%.0f SCR=%.3f SSR=%.3f' % tuple(A[iE, 2:5]))
print('optimo SSR', A[iS, :2], 'E=%.0f SCR=%.3f SSR=%.3f' % tuple(A[iS, 2:5]))
print('optimo SCR', A[iC, :2], 'E=%.0f SCR=%.3f SSR=%.3f' % tuple(A[iC, 2:5]))


def no_dominados(F):
    """F: matriz (N, q) de objetivos a maximizar. Devuelve máscara de no dominados."""
    nd = np.ones(len(F), bool)
    for i in range(len(F)):
        dom = np.all(F >= F[i], axis=1) & np.any(F > F[i], axis=1)
        nd[i] = not dom.any()
    return nd


nd2 = no_dominados(A[:, [2, 4]])
nd3 = no_dominados(A[:, [2, 3, 4]])
print('no dominados (E,SSR):', nd2.sum(), ' (E,SCR,SSR):', nd3.sum())
print('E opt en ND2', nd2[iE], 'SSR opt en ND2', nd2[iS])
# gradiente en el óptimo energético refinado: buscar óptimo continuo de E con malla fina
from scipy.optimize import minimize
r = minimize(lambda x: -objetivos(x[0], x[1])[0], x0=[30, 0], method='Nelder-Mead',
             options={'xatol': 1e-3, 'fatol': 1e-6})
bE, gE = r.x
E0, scr0, ssr0, ex0 = objetivos(bE, gE)
print('optimo continuo E: beta=%.2f gamma=%.2f E=%.1f SSR=%.4f' % (bE, gE, E0, ssr0))
d = 1.0
for nombre, (db, dg) in {'beta': (d, 0), 'gamma': (0, d)}.items():
    Ep, _, sp, xp = objetivos(bE + db, gE + dg)
    Em, _, sm, xm = objetivos(bE - db, gE - dg)
    dE = (Ep - Em) / (2 * d); dS = (sp - sm) / (2 * d); dX = (xp - xm) / (2 * d)
    print('d/d%s: dE=%.3f kWh/grado  dSSR=%.7f /grado  -dEexp/Edem=%.7f' % (nombre, dE, dS, -dX / Edem))
rS = minimize(lambda x: -objetivos(x[0], x[1])[2], x0=[40, 45], method='Nelder-Mead',
              options={'xatol': 1e-3, 'fatol': 1e-8})
bS, gS = rS.x
ES_, scrS, ssrS, _ = objetivos(bS, gS)
print('optimo continuo SSR: beta=%.2f gamma=%.2f E=%.1f SSR=%.4f' % (bS, gS, ES_, ssrS))
print('perdida de E relativa en optimo SSR: %.2f %%; ganancia SSR %.2f pp' % (100 * (ES_ / E0 - 1), 100 * (ssrS - ssr0)))

# punto de compromiso por suma ponderada normalizada sobre la malla
Fn = (A[:, [2, 4]] - A[:, [2, 4]].min(0)) / (A[:, [2, 4]].max(0) - A[:, [2, 4]].min(0))
for wE in (0.5,):
    k = (wE * Fn[:, 0] + (1 - wE) * Fn[:, 1]).argmax()
    print('suma ponderada w=0.5:', A[k, :2], 'E=%.0f SSR=%.4f' % (A[k, 2], A[k, 4]))
# compromiso más cercano al ideal (Tchebycheff normalizado)
ideal = np.array([1, 1])
k = np.max(ideal - Fn, axis=1).argmin()
print('Tchebycheff:', A[k, :2], 'E=%.0f SSR=%.4f' % (A[k, 2], A[k, 4]))

# frente (E, SSR) ordenado, con el coste marginal entre puntos consecutivos
P = A[nd2][np.argsort(-A[nd2, 2])]
for a_, b_ in zip(P[:-1], P[1:]):
    print('frente: (%2d,%3d)->(%2d,%3d) dSSR=%.2f pp dE=%.0f kWh' % (a_[0], a_[1], b_[0], b_[1], 100 * (b_[4] - a_[4]), a_[2] - b_[2]))
F2 = A[:, [3, 4]]
print('orientaciones que dominan al optimo E en (SCR,SSR):', int((np.all(F2 >= F2[iE], 1) & np.any(F2 > F2[iE], 1)).sum()))

# --- figura -------------------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(ANCHO, 2.1))
ax = axs[0]
ax.scatter(A[:, 2] / 1000, 100 * A[:, 4], s=2.5, color=GRIS, alpha=0.6, lw=0, label='malla evaluada')
o = np.argsort(A[nd2, 2])
ax.plot(A[nd2, 2][o] / 1000, 100 * A[nd2, 4][o], 'o-', ms=2.2, color=AZUL, lw=0.9, label='no dominados')
ax.plot(A[iE, 2] / 1000, 100 * A[iE, 4], 's', color=GRANATE, ms=4.5, mec='white', mew=0.5,
        label='óptimo de energía')
ax.plot(A[iS, 2] / 1000, 100 * A[iS, 4], 'D', color=OCRE, ms=4.5, mec='white', mew=0.5,
        label='óptimo de autosuficiencia')
lo = A[:, 2].max() / 1000
ax.set_xlim(lo * 0.70, lo * 1.01)
ax.set_ylim(10, 41)                 # hueco abajo para la leyenda
ax.set_yticks([20, 25, 30, 35, 40])
ax.set_xticks([3.5, 4, 4.5])
ax.legend(loc='lower left', bbox_to_anchor=(-0.03, -0.03), ncol=2, columnspacing=0.6,
          handletextpad=0.5)
ejes(ax, 'energía anual [MWh]', 'autosuficiencia [%]', 'a')

ax = axs[1]
x = np.linspace(0, 1, 201)
f1, f2 = x, 1 - x ** 2
ax.plot(f1, f2, color=GRIS, lw=1, label='frente no convexo')
pesos = np.linspace(0, 1, 11)
ws = sorted({int((p * f1 + (1 - p) * f2).argmin()) for p in pesos})
es = []
for e in np.linspace(0, 1, 11):
    ok = f2 <= e + 1e-12
    es.append(np.where(ok)[0][f1[ok].argmin()])
ax.plot(f1[es], f2[es], 'o', mfc='white', mec=AZUL, ms=4.2, mew=0.9, label='restricción épsilon')
ax.plot(f1[ws], f2[ws], 'x', color=GRANATE, ms=5, mew=1.2, clip_on=False, label='suma ponderada')
ax.set_xticks([0, 0.5, 1])
ax.set_yticks([0, 0.5, 1])
ax.legend(loc='lower left', bbox_to_anchor=(0.0, 0.05))
ejes(ax, '$f_1$', '$f_2$', 'b')
print('suma ponderada encuentra', len(ws), 'puntos distintos; epsilon', len(set(es)))
fig.subplots_adjust(left=0.075, right=0.985, bottom=0.16, top=0.89, wspace=0.18)
guardar(fig, 'fig_exp_pareto')

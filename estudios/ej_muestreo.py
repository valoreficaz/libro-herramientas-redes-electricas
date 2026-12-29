"""Error de muestreo de semanas alternas frente al año completo, sobre una serie sintética.

Año bisiesto de 366 días (8784 h). Recorte horario c = max(0, A - (D - F)), con A la renovable
disponible, D la demanda y F el suelo de producción síncrona. Un criterio de seguridad sube el suelo
de F0 a F1. Se estima la tasa de recorte (cociente de sumas) y su incremento. Capítulo
«Diseño de casos de simulación».

Uso, desde la raíz del repositorio:
    python3 estudios/ej_muestreo.py

Imprime las cifras del ejemplo y guarda fig_exp_muestreo en figs/.
"""
import numpy as np
import matplotlib.pyplot as plt
from estilo import ANCHO, AZUL, CLARO, GRANATE, OCRE, ejes, guardar

rng = np.random.default_rng(20261006)
DIAS = 366
H = DIAS * 24
t = np.arange(H)
dia = t // 24
hora = t % 24
doy = dia + 1

# demanda: estacional (punta en invierno y verano), diaria y semanal
est = 1 + 0.10 * np.cos(2 * np.pi * (doy - 15) / 366) + 0.06 * np.cos(4 * np.pi * (doy - 15) / 366)
diaria = 0.80 + 0.20 * np.sin(np.pi * np.clip(hora - 6, 0, 16) / 16) + 0.08 * np.exp(-((hora - 20) / 2.0) ** 2)
semana = np.where((dia % 7) >= 5, 0.88, 1.0)
D = 1000 * est * diaria * semana * (1 + 0.02 * rng.standard_normal(H))

# solar: forma de cielo despejado por hora y estación por nubosidad diaria AR(1)
dur = 12 + 2.5 * np.sin(2 * np.pi * (doy - 80) / 366)
x = (hora + 0.5 - 12) / (dur / 2)
forma = np.clip(np.cos(np.pi * x / 2), 0, None) * (0.75 + 0.25 * np.sin(2 * np.pi * (doy - 80) / 366))
nub = np.zeros(DIAS)
for d in range(1, DIAS):
    nub[d] = 0.6 * nub[d - 1] + 0.8 * rng.standard_normal()
claridad = 1 / (1 + np.exp(-(1.2 + nub)))
solar = 900 * forma * claridad[dia]

# eólica: AR(1) horario con persistencia de varios días y media invernal mayor
z = np.zeros(H)
for k in range(1, H):
    z[k] = 0.97 * z[k - 1] + 0.243 * rng.standard_normal()
media = 0.32 + 0.08 * np.cos(2 * np.pi * (doy - 15) / 366)
eol = 800 * np.clip(media + 0.22 * z, 0, 1)
A = solar + eol

F0, F1 = 260.0, 340.0


def recorte(F):
    return np.maximum(0.0, A - (D - F))


c0, c1 = recorte(F0), recorte(F1)
semana_idx = dia // 7          # 0..52 (la 52 tiene 2 días)
nsem = semana_idx.max() + 1


def tasa(mask, c):
    return 100 * c[mask].sum() / A[mask].sum()


todo = np.ones(H, bool)
L_true = tasa(todo, c0)
I_true = tasa(todo, c1) - L_true
pares = (semana_idx % 2) == 0
impares = ~pares
print('horas', H, 'semanas', nsem, 'dias pares', pares.sum() // 24, 'impares', impares.sum() // 24)
print('penetracion media %.1f %%' % (100 * A.sum() / D.sum()))
print('año completo: recorte %.2f %%, incremento %.2f pp' % (L_true, I_true))
for nom, m in (('pares', pares), ('impares', impares)):
    L = tasa(m, c0); I = tasa(m, c1) - L
    print('%s: recorte %.2f (err %+.2f), incremento %.2f (err %+.2f)' % (nom, L, L - L_true, I, I - I_true))
Lp, Li = tasa(pares, c0), tasa(impares, c0)
Ip, Ii = tasa(pares, c1) - Lp, tasa(impares, c1) - Li
print('semidiferencia pares-impares: nivel %.2f, incremento %.2f' % (abs(Lp - Li) / 2, abs(Ip - Ii) / 2))

# muestras aleatorias de 26 semanas (de las 53) y estratificadas (una de cada par)
NR = 20000
errL_a, errI_a, errL_e, errI_e = [], [], [], []
semanas = np.arange(nsem)
# suma por semana para vectorizar
sA = np.bincount(semana_idx, A, nsem)
s0 = np.bincount(semana_idx, c0, nsem)
s1 = np.bincount(semana_idx, c1, nsem)
for r in range(NR):
    sel = rng.choice(nsem, 26, replace=False)
    L = 100 * s0[sel].sum() / sA[sel].sum(); I = 100 * s1[sel].sum() / sA[sel].sum() - L
    errL_a.append(L - L_true); errI_a.append(I - I_true)
    sel = np.array([2 * k + rng.integers(0, 2) for k in range(26)] + ([52] if rng.integers(0, 2) else []))
    L = 100 * s0[sel].sum() / sA[sel].sum(); I = 100 * s1[sel].sum() / sA[sel].sum() - L
    errL_e.append(L - L_true); errI_e.append(I - I_true)
errL_a, errI_a, errL_e, errI_e = map(np.array, (errL_a, errI_a, errL_e, errI_e))
for nom, eL, eI in (('aleatoria', errL_a, errI_a), ('estratificada', errL_e, errI_e)):
    print('%s: nivel sd %.3f p95|e| %.3f ; incremento sd %.3f p95|e| %.3f' % (
        nom, eL.std(), np.quantile(abs(eL), 0.95), eI.std(), np.quantile(abs(eI), 0.95)))
# media de las semanas: tasa de recorte por semana y la del incremento
w0 = 100 * s0 / sA; w1 = 100 * s1 / sA - w0
print('dispersión entre semanas: sd nivel %.2f, sd incremento %.2f, corr %.2f' % (w0.std(), w1.std(), np.corrcoef(w0, w1)[0, 1]))
print('tasas semanales: sd sin criterio %.1f, con criterio %.1f, corr %.3f' % (
    w0.std(), (w0 + w1).std(), np.corrcoef(w0, w0 + w1)[0, 1]))

# bootstrap por bloques semanales sobre la muestra de semanas pares (lo que haría quien solo
# tiene la submuestra)
selp = np.arange(0, nsem, 2)
B = 5000
bL, bI = [], []
for b in range(B):
    sel = rng.choice(selp, len(selp), replace=True)
    L = 100 * s0[sel].sum() / sA[sel].sum(); I = 100 * s1[sel].sum() / sA[sel].sum() - L
    bL.append(L); bI.append(I)
bL, bI = np.array(bL), np.array(bI)
print('bootstrap semanas pares: sd nivel %.3f, IC95 nivel [%.2f, %.2f]; sd incr %.3f, IC95 incr [%.2f, %.2f]' % (
    bL.std(), *np.quantile(bL, [0.025, 0.975]), bI.std(), *np.quantile(bI, [0.025, 0.975])))

# figura
fig, axs = plt.subplots(1, 2, figsize=(ANCHO, 2.0))
for ax, eA, eE, ep, ei, letra in ((axs[0], errL_a, errL_e, Lp - L_true, Li - L_true, 'a'),
                                  (axs[1], errI_a, errI_e, Ip - I_true, Ii - I_true, 'b')):
    lim = max(abs(np.quantile(eA, [0.001, 0.999]))) * 1.05
    bins = np.linspace(-lim, lim, 61)
    ax.hist(eA, bins, color=CLARO, density=True, label='26 semanas al azar')
    ax.hist(eE, bins, histtype='step', color=AZUL, lw=1, density=True, label='una semana de cada par')
    ax.axvline(ep, color=GRANATE, lw=1, label='semanas pares')
    ax.axvline(ei, color=OCRE, lw=1, ls='--', label='semanas impares')
    ejes(ax, 'error frente al año completo [puntos]', None, letra)
h, l = axs[0].get_legend_handles_labels()
orden = [l.index(t) for t in ('26 semanas al azar', 'una semana de cada par',
                              'semanas pares', 'semanas impares')]
fig.legend([h[i] for i in orden], [l[i] for i in orden], loc='upper center', ncol=4,
           columnspacing=1.6)
fig.subplots_adjust(left=0.075, right=0.985, bottom=0.17, top=0.82, wspace=0.16)
guardar(fig, 'fig_exp_muestreo')

"""Cuantil empírico, cobertura de un margen calibrado y su garantía finita, capítulo
«Márgenes medidos y comparación entre métodos».

Uso, desde la raíz del repositorio:
    python3 estudios/ej_cobertura.py

Imprime las cifras del ejemplo y guarda fig_exp_cobertura en figs/.
"""
import math
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
from estilo import ANCHO, AZUL, CLARO, GRANATE, OCRE, ejes, guardar

rng = np.random.default_rng(8)
ALFA = 0.10
n = 19
k = math.ceil((n + 1) * (1 - ALFA))
print('n=%d alfa=%.2f k=%d (estadistico de orden k-esimo)' % (n, ALFA, k))

# residuo de optimismo del estimador rapido en ms: Gamma(2, 10) - 5
dist_N = stats.gamma(a=2, scale=10, loc=-5)
dist_X = stats.gamma(a=2, scale=18, loc=-5)     # otra region de operacion
q90 = dist_N.ppf(0.9)
print('cuantil 0,90 verdadero (normal): %.2f ms; media %.2f' % (q90, dist_N.mean()))

# una muestra concreta para el texto
muestra = np.round(dist_N.rvs(n, random_state=rng), 1)
orden = np.sort(muestra)
m = orden[k - 1]
print('muestra ordenada:', orden.tolist())
print('margen = %d-esimo = %.1f ms; cobertura verdadera de ese margen F(m)=%.3f; en la otra region %.3f' % (
    k, m, dist_N.cdf(m), dist_X.cdf(m)))

# garantia marginal y condicional
print('cobertura marginal exacta k/(n+1) = %.3f; cota superior 1-alfa+1/(n+1) = %.3f' % (k / (n + 1), 1 - ALFA + 1 / (n + 1)))
beta = stats.beta(k, n + 1 - k)
print('Cobertura condicional ~ Beta(%d,%d): media %.3f, P(cov<0,90)=%.3f, P(cov<0,80)=%.3f, cuantil 5 %% = %.3f' % (
    k, n + 1 - k, beta.mean(), beta.cdf(0.9), beta.cdf(0.8), beta.ppf(0.05)))
bmax = stats.beta(n, 1)
print('con el maximo (k=n=%d): marginal %.3f, P(cov<0,90)=%.3f' % (n, n / (n + 1), bmax.cdf(0.9)))
print('Wilks: n=59 con el maximo: P(cov>=0,95) = %.4f' % (1 - 0.95 ** 59))
for nn in (22, 28, 29, 45, 46):
    kk = math.ceil((nn + 1) * 0.9)
    print('n=%d k=%d  P(cov>=0.9)=%.3f' % (nn, kk, 1 - stats.beta(kk, nn + 1 - kk).cdf(0.9)))
# menor n con P(cov >= 0.9) >= 0.9 usando k = n - j (se busca el mayor k <= n que cumple)
for nn in range(10, 120):
    ok = [kk for kk in range(1, nn + 1) if 1 - stats.beta(kk, nn + 1 - kk).cdf(0.9) >= 0.9]
    if ok:
        print('menor n con P(cov>=0,90)>=0,90: n=%d con k=%d (el %s mayor)' % (nn, min(ok), nn - min(ok) + 1))
        break
for nn in range(10, 200):
    ok = [kk for kk in range(1, nn + 1) if 1 - stats.beta(kk, nn + 1 - kk).cdf(0.9) >= 0.9]
    if ok and nn - min(ok) + 1 >= 2:
        print('menor n que lo cumple con el segundo mayor: n=%d (k=%d)' % (nn, min(ok)))
        break

# simulacion de muchas calibraciones
R = 20000
cal = dist_N.rvs((R, n), random_state=rng)
mm = np.sort(cal, axis=1)[:, k - 1]
covN = dist_N.cdf(mm)
covX = dist_X.cdf(mm)
print('simulado: cobertura media normal %.3f (P<0,9: %.3f); en la otra region media %.3f (P<0,9: %.3f)' % (
    covN.mean(), (covN < 0.9).mean(), covX.mean(), (covX < 0.9).mean()))
# calibracion agrupada: 15 residuos normales + 4 de la otra region, aplicada a las dos
calA = np.hstack([dist_N.rvs((R, 15), random_state=rng), dist_X.rvs((R, 4), random_state=rng)])
mA = np.sort(calA, axis=1)[:, k - 1]
print('agrupada (15+4): cobertura normal media %.3f, otra region media %.3f (P<0,9: %.3f), margen medio %.1f frente a %.1f' % (
    dist_N.cdf(mA).mean(), dist_X.cdf(mA).mean(), (dist_X.cdf(mA) < 0.9).mean(), mA.mean(), mm.mean()))

# suma de dos cuantiles como cota (dos errores independientes)
e1 = stats.norm(0, 2.0)          # error de linealizacion
e2 = dist_N                      # error de la forma cerrada
q1, q2 = e1.ppf(0.95), e2.ppf(0.95)
S = e1.rvs(400000, random_state=rng) + e2.rvs(400000, random_state=rng)
print('suma de cuantiles 0,95: %.2f + %.2f = %.2f; cobertura de la suma %.4f; cuantil 0,90 de la suma %.2f' % (
    q1, q2, q1 + q2, (S <= q1 + q2).mean(), np.quantile(S, 0.90)))
# caso adversario: errores en contrafase (comonotonos) -> cobertura minima?
U = rng.random(400000)
Sc = e1.ppf(U) + e2.ppf(U)
print('comonotonos: cobertura %.4f' % (Sc <= q1 + q2).mean())

# --- figura ---------------------------------------------------------------------------------
fig, axs = plt.subplots(1, 3, figsize=(ANCHO, 1.75))
ax = axs[0]
x = np.linspace(0.5, 1, 400)
ax.hist(covN, bins=np.linspace(0.5, 1, 51), density=True, color=CLARO, label='simulación')
ax.plot(x, beta.pdf(x), color=AZUL, lw=1.2, label='Beta(%d, %d)' % (k, n + 1 - k))
ax.axvline(0.9, color=GRANATE, lw=0.8, ls='--')
ax.set_xticks([0.5, 0.7, 0.9])
ax.legend(loc='upper left', bbox_to_anchor=(-0.05, 1.0))
ejes(ax, 'cobertura de un margen', None, 'a')

ax = axs[1]
ns = np.arange(9, 101)
marg = [math.ceil((v + 1) * 0.9) / (v + 1) for v in ns]
pc = [1 - stats.beta(math.ceil((v + 1) * 0.9), v + 1 - math.ceil((v + 1) * 0.9)).cdf(0.9) for v in ns]
ax.plot(ns, marg, color=AZUL, lw=1, label='cobertura marginal')
ax.plot(ns, pc, color=OCRE, lw=1, label='P(cobertura ≥ 0,9)')
ax.axhline(0.9, color=GRANATE, lw=0.8, ls='--')
ax.set_ylim(0.2, 1.0)
ax.set_xticks([10, 40, 70, 100])
ax.legend(loc='lower left', bbox_to_anchor=(-0.02, -0.03))
ejes(ax, 'número de residuos, n', '', 'b')

ax = axs[2]
bins = np.linspace(0.3, 1, 57)
ax.hist(covN, bins, density=True, color=CLARO, label='calibración')
ax.hist(covX, bins, density=True, histtype='step', color=GRANATE, lw=1, label='otra región')
ax.axvline(0.9, color=GRANATE, lw=0.8, ls='--')
ax.set_ylim(0, ax.get_ylim()[1] * 1.22)
ax.set_xticks([0.3, 0.5, 0.7, 0.9])
ax.legend(loc='upper left', bbox_to_anchor=(-0.05, 1.05))
ejes(ax, 'cobertura de un margen', None, 'c')
fig.subplots_adjust(left=0.075, right=0.985, bottom=0.2, top=0.88, wspace=0.3)
guardar(fig, 'fig_exp_cobertura')

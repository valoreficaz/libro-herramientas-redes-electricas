# Herramientas para redes eléctricas, código del libro: Intervalo de confianza del coste nivelado
import numpy as np
from scipy import stats

def lcoe(yield_kwh_kwp, capex, tasa, opex=12.0, vida=25, degr=0.005):
    anos = np.arange(1, vida + 1)
    desc = (1 + tasa) ** -anos
    energia = yield_kwh_kwp * (1 - degr) ** (anos - 1)
    return 1000 * (capex + opex * desc.sum()) / (energia * desc).sum()  # EUR/MWh

rng = np.random.default_rng(2027)
n = 30
y = rng.normal(1650, 80, n)            # kWh/kWp, años meteorológicos distintos
c = rng.uniform(550, 650, n)           # EUR/kWp
r = rng.uniform(0.04, 0.07, n)
L = np.array([lcoe(*v) for v in zip(y, c, r)])

media, s = L.mean(), L.std(ddof=1)
ic_t = stats.t.interval(0.95, n - 1, loc=media, scale=s / np.sqrt(n))
boot = stats.bootstrap((L,), np.mean, confidence_level=0.95,
                       n_resamples=5000, method="percentile", random_state=rng)
print(f"media {media:.1f}, s {s:.1f}")
print(f"IC t         [{ic_t[0]:.1f}, {ic_t[1]:.1f}]")
print(f"IC bootstrap [{boot.confidence_interval.low:.1f}, "
      f"{boot.confidence_interval.high:.1f}]")

# Herramientas para redes eléctricas, código del libro: Coste nivelado, valor actual neto y tasa interna de retorno
import numpy as np
import numpy_financial as npf

P, capex, opex = 100.0, 600.0, 12.0          # kWp, EUR/kWp, EUR/kWp y ano
y0, degr, n, r = 1650.0, 0.005, 25, 0.06     # kWh/kWp, degradacion, anos, tasa
precio = 0.055                               # EUR/kWh vendido

anos = np.arange(1, n + 1)
energia = P * y0 * (1 - degr) ** (anos - 1)
desc = (1 + r) ** -anos
lcoe = (capex * P + np.sum(opex * P * desc)) / np.sum(energia * desc)
flujos = np.concatenate(([-capex * P], energia * precio - opex * P))
print(f"LCOE {lcoe * 1000:.1f} EUR/MWh, VAN {npf.npv(r, flujos):,.0f} EUR, "
      f"TIR {npf.irr(flujos) * 100:.1f} %")

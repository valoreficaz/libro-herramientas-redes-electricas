# Herramientas para redes eléctricas, código del libro: Núcleo de la capa de proyección
V = self.V0 + self.M @ self.u            # tension predicha, M = S D
distancia = cp.sum_squares(self.u - self.u_prop)
cotas = [self.u >= self.u_min, self.u <= self.u_max]

self.estricto = cp.Problem(cp.Minimize(distancia),
    cotas + [V >= nw.V_MIN_PU, V <= nw.V_MAX_PU])

h = cp.Variable(5, nonneg=True)          # holguras, siempre factible
self.relajado = cp.Problem(
    cp.Minimize(distancia + penalizacion * cp.sum(h)),
    cotas + [V >= nw.V_MIN_PU - h, V <= nw.V_MAX_PU + h])

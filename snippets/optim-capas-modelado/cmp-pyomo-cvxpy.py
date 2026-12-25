# Herramientas para redes eléctricas, código del libro: Misma restricción SOC en Pyomo y CVXPY
# Version Pyomo (QCP convexa)
m.cone = pe.Constraint(m.L, rule=lambda mo, k:
    mo.P[k]**2 + mo.Q[k]**2 <= mo.v[branches[k][0]] * mo.l[k])

# Version CVXPY (cono de segundo orden estandar)
constraints += [cp.SOC(l[k] + v[i],
                        cp.vstack([2*P[k], 2*Q[k], l[k] - v[i]]))
                for k, (i, _) in enumerate(branches)]

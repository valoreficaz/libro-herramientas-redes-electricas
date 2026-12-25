# Herramientas para redes eléctricas, código del libro: Balance de activa del DistFlow en Pyomo (extracto)
def power_balance_p_rule(mo, i):
    if i == data.slack_idx:
        return pe.Constraint.Skip
    out_flow = sum(mo.P[k] for k in incident_out[i])
    in_flow  = sum(mo.P[k] - data.r_pu[k] * mo.l[k]
                   for k in incident_in[i])
    return in_flow - out_flow == -net_p_injection(mo, i)

m.balance_P = pe.Constraint(m.B, rule=power_balance_p_rule)

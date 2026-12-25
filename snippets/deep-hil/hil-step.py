# Herramientas para redes eléctricas, código del libro: Punto de sustitución del simulador
def _run_pf(self):
    try:
        pp.runpp(self.net, algorithm='nr', numba=False)
    except pp.LoadflowNotConverged:
        return np.full(len(nw.BUSES), 0.85), 0.0, 1.0
    v_pu       = self.net.res_bus['vm_pu'].to_numpy()
    p_loss_kw  = float(self.net.res_line['pl_mw'].sum() * 1000.0)
    v_violation = compute_voltage_violation(v_pu)
    return v_pu, p_loss_kw, v_violation

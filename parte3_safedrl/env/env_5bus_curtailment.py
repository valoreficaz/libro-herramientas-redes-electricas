"""Entorno Gymnasium para la red de cinco nudos del libro.

El entorno representa un episodio de 24 horas en la red radial de baja
tension descrita en ``data/network_5bus.py``. En cada paso de una hora
el agente decide tres acciones: la potencia neta del BESS y el
curtailment fraccional de cada uno de los dos PV. El simulador resuelve
un flujo de potencia con pandapower y observa los nuevos estados de
tension y carga del BESS.

Las condiciones de cada hora, demanda y produccion fotovoltaica
disponible, se fijan al empezar la hora y forman parte de la
observacion, de modo que el agente decide conociendo la hora que va a
gobernar. Los metodos ``red_en_referencia``, ``cotas_accion`` y
``matriz_D`` dan a la capa de seguridad lo que necesita de esa misma
hora antes de aplicar la accion.

La firma de la API sigue Gymnasium 0.29 y se integra directamente con
Stable-Baselines3.

Espacio de observacion (16 dimensiones):
    - hora del dia normalizada en [0, 1]            (1)
    - tension en pu de cada uno de los 5 nudos LV   (5)
    - SOC del BESS en [0, 1]                        (1)
    - potencia PV disponible en cada PV, pu         (2)
    - demanda en cada nudo con carga, pu            (3)
    - factor solar y de carga del periodo           (2)
    - acumulado de violaciones desde inicio episodio, pu (1)
    - acumulado de curtailment, en fraccion de la energia
      fotovoltaica disponible en el dia de los perfiles (1)

Todas las componentes quedan del orden de la unidad. Las potencias se
dividen por la base de la red, 250 kVA. El entorno las normaliza porque
Stable-Baselines3 no lo hace: con observaciones vectoriales solo aplana
el vector, y normalizarlas exige el envoltorio VecNormalize.

Espacio de accion (3 dimensiones, continuas):
    - p_bess in [-1, 1], reescalado a [-P_max, P_max]
    - curt_pv1 in [0, 1], fraccion de curtailment del PV grande
    - curt_pv2 in [0, 1], fraccion de curtailment del PV pequenio
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import gymnasium as gym
import numpy as np
import pandapower as pp
import pandas as pd
from gymnasium import spaces

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from data import network_5bus as nw  # noqa: E402

PROFILES_CSV = ROOT / "data" / "profiles_24h.csv"


@dataclass
class EpisodeStats:
    voltage_violations: float = 0.0   # suma de excedentes |V - V_lim| pu
    curtailment_kWh: float = 0.0
    losses_kWh: float = 0.0
    bess_cycle_kWh: float = 0.0


class FiveBusCurtailmentEnv(gym.Env):
    """Entorno de la red 5-bus para Safe DRL.

    Args:
        seed: semilla para reproducibilidad.
        stochastic: si True, anade ruido gaussiano a los perfiles base.
        horizon_steps: numero de pasos (1 por hora, 24 por defecto).
    """

    metadata = {"render_modes": ["human"], "render_fps": 1}

    def __init__(self, seed: Optional[int] = None,
                 stochastic: bool = True,
                 horizon_steps: int = 24):
        super().__init__()
        self.rng = np.random.default_rng(seed)
        self.stochastic = stochastic
        self.horizon_steps = horizon_steps

        # Cargar perfiles base
        profiles = pd.read_csv(PROFILES_CSV)
        self.load_profile_base = profiles["load_factor"].to_numpy()
        self.pv_profile_base = profiles["pv_factor"].to_numpy()
        assert len(self.load_profile_base) >= horizon_steps

        # Construir red pandapower una sola vez y mutar P/Q por paso
        self._build_network()

        # Espacios
        self.action_space = spaces.Box(
            low=np.array([-1.0, 0.0, 0.0], dtype=np.float32),
            high=np.array([+1.0, 1.0, 1.0], dtype=np.float32),
            dtype=np.float32,
        )
        # Escalas de la observacion: todas las componentes del orden de la unidad
        self.s_base_kw = nw.S_BASE_MVA * 1000.0
        self.e_pv_dia_kwh = (sum(pv.p_kw_peak for pv in nw.PVS)
                             * float(self.pv_profile_base[:horizon_steps].sum()))
        obs_low = np.array([0.0] + [0.0] * 5 + [0.0] + [0.0] * 2 + [0.0] * 3 + [0.0, 0.0] + [0.0, 0.0],
                           dtype=np.float32)
        obs_high = np.array([1.5] + [1.5] * 5 + [1.0] + [1.0] * 2 + [1.0] * 3 + [2.0, 2.0]
                            + [float(horizon_steps), 2.0],
                            dtype=np.float32)
        self.observation_space = spaces.Box(low=obs_low, high=obs_high, dtype=np.float32)

        # Parametros internos
        self.dt_h = 1.0
        self.t = 0
        self.soc = 0.5
        self.stats = EpisodeStats()
        self.last_obs = None

    # --------------------- API Gym ----------------------------------------
    def reset(self, *, seed: Optional[int] = None, options=None):
        super().reset(seed=seed)
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        self.t = 0
        self.soc = nw.BESS_UNITS[0].soc_init
        self.stats = EpisodeStats()
        self.last_obs = None
        self._period_factors_cached = self._factors()
        obs = self._observe(p_bess=0.0, curt_kw=(0.0, 0.0))
        self.last_obs = obs
        return obs, {}

    def step(self, action: np.ndarray):
        action = np.asarray(action, dtype=np.float32)
        action = np.clip(action,
                         self.action_space.low,
                         self.action_space.high)

        p_bess_kw, curt_kw, curt_frac = self._apply_action(action)

        # Resolver flujo de potencia
        v_pu, p_loss_kw, v_violation = self._run_pf()

        # Recompensa
        load_kw = self._current_load_kw()
        pv_avail_kw = self._current_pv_avail_kw()
        total_curt = sum(curt_kw)
        # Coste de degradacion BESS (proxy: |P|*dt)
        bess_cycle_kwh = abs(p_bess_kw) * self.dt_h

        # Recompensa = - (perdidas + curtailment + ciclado + penalizacion violaciones)
        violation_penalty = 100.0 * v_violation  # peso grande
        reward = -(0.01 * p_loss_kw + 0.05 * total_curt
                   + 0.005 * bess_cycle_kwh + violation_penalty)

        # Actualizar acumuladores
        self.stats.losses_kWh += p_loss_kw * self.dt_h
        self.stats.curtailment_kWh += total_curt * self.dt_h
        self.stats.voltage_violations += v_violation
        self.stats.bess_cycle_kWh += bess_cycle_kwh

        # Avanzar reloj
        self.t += 1
        terminated = self.t >= self.horizon_steps
        truncated = False
        if not terminated:
            # Condiciones de la hora siguiente, que el agente vera en la observacion
            self._period_factors_cached = self._factors()

        obs = self._observe(p_bess=p_bess_kw, curt_kw=curt_kw)
        info = {
            "p_loss_kw": p_loss_kw, "violation": v_violation,
            "curtailment_kw": total_curt, "p_bess_kw": p_bess_kw,
            "v_min_pu": float(np.min(v_pu)), "v_max_pu": float(np.max(v_pu)),
            "v_bt_pu": v_pu[1:].copy(),
        }
        if terminated:
            info["episode_stats"] = self.stats.__dict__
        self.last_obs = obs
        return obs, float(reward), terminated, truncated, info

    # --------------------- internals --------------------------------------
    def _build_network(self):
        """Construye la red pandapower comun a todos los pasos."""
        net = pp.create_empty_network(sn_mva=nw.S_BASE_MVA, f_hz=nw.F_HZ)
        bus_idx = {}
        for b in nw.BUSES:
            idx = pp.create_bus(net, vn_kv=b.vn_kv, name=b.name)
            if b.bus_type == "slack":
                pp.create_ext_grid(net, bus=idx, vm_pu=nw.V_SLACK_PU)
            bus_idx[b.name] = idx

        t = nw.TRAFO
        pp.create_transformer_from_parameters(
            net, hv_bus=bus_idx[t.hv_bus], lv_bus=bus_idx[t.lv_bus],
            sn_mva=t.sn_mva, vn_hv_kv=t.vn_hv_kv, vn_lv_kv=t.vn_lv_kv,
            vk_percent=t.vk_percent, vkr_percent=t.vkr_percent,
            pfe_kw=t.pfe_kw, i0_percent=t.i0_percent,
        )
        for ln in nw.LINES:
            pp.create_line_from_parameters(
                net, from_bus=bus_idx[ln.from_bus], to_bus=bus_idx[ln.to_bus],
                length_km=ln.length_km,
                r_ohm_per_km=ln.r_ohm_per_km, x_ohm_per_km=ln.x_ohm_per_km,
                c_nf_per_km=ln.c_nf_per_km, max_i_ka=ln.max_i_ka,
            )
        # Cargas
        self._load_idx = {}
        for ld in nw.LOADS:
            self._load_idx[ld.bus] = pp.create_load(
                net, bus=bus_idx[ld.bus],
                p_mw=ld.p_kw / 1000.0, q_mvar=ld.q_kvar / 1000.0,
            )
        # PV como sgen
        self._pv_idx = {}
        for pv in nw.PVS:
            if pv.p_kw_peak <= 0:
                continue
            self._pv_idx[pv.bus] = pp.create_sgen(
                net, bus=bus_idx[pv.bus], p_mw=0.0, q_mvar=0.0, name=pv.name,
            )
        # BESS como sgen aparte
        b = nw.BESS_UNITS[0]
        self._bess_idx = pp.create_sgen(
            net, bus=bus_idx[b.bus], p_mw=0.0, q_mvar=0.0, name=b.name,
        )
        self.net = net
        self.bus_name_to_idx = bus_idx

    def _factors(self) -> Tuple[float, float]:
        """Factor de carga y factor solar para el periodo actual con ruido."""
        load_f = float(self.load_profile_base[self.t])
        pv_f = float(self.pv_profile_base[self.t])
        if self.stochastic:
            load_f *= float(1.0 + 0.05 * self.rng.standard_normal())
            pv_f   *= float(1.0 + 0.10 * self.rng.standard_normal())
            load_f = max(0.0, load_f)
            pv_f = max(0.0, pv_f)
        return load_f, pv_f

    def _current_load_kw(self) -> dict:
        load_f, _ = self._period_factors_cached
        return {ld.bus: ld.p_kw * load_f for ld in nw.LOADS}

    def _current_pv_avail_kw(self) -> dict:
        _, pv_f = self._period_factors_cached
        return {pv.bus: pv.p_kw_peak * pv_f for pv in nw.PVS if pv.p_kw_peak > 0}

    # --------------------- servicios para la capa de seguridad --------------
    def ir_a_hora(self, hora: int) -> None:
        """Salta a una hora del dia sin aplicar acciones; util para pruebas."""
        self.t = int(hora)
        self._period_factors_cached = self._factors()

    def red_en_referencia(self):
        """Red de la hora actual con la accion de referencia u0 = 0, ya resuelta.

        Bateria parada y ningun recorte, con la demanda y la produccion de
        la hora que se va a decidir. No cambia el estado de carga.
        """
        soc = self.soc
        self._apply_action(np.zeros(3, dtype=np.float32))
        self.soc = soc
        pp.runpp(self.net, algorithm="nr", numba=False, init="auto")
        return self.net

    def cotas_accion(self) -> Tuple[np.ndarray, np.ndarray]:
        """Cotas de la accion en la hora actual; las de la bateria dependen del SOC."""
        b = nw.BESS_UNITS[0]
        max_dis_kw = max(0.0, (self.soc - b.soc_min) * b.e_kwh / self.dt_h * b.eta_dis)
        max_ch_kw = max(0.0, (b.soc_max - self.soc) * b.e_kwh / self.dt_h / b.eta_ch)
        u_min = np.array([-min(b.p_kw_max, max_ch_kw) / b.p_kw_max, 0.0, 0.0])
        u_max = np.array([+min(b.p_kw_max, max_dis_kw) / b.p_kw_max, 1.0, 1.0])
        return u_min, u_max

    def matriz_D(self) -> np.ndarray:
        """Paso de la accion u a inyecciones en pu de S_base: dp = D du."""
        _, pv_f = self._period_factors_cached
        s_base_kw = nw.S_BASE_MVA * 1000.0
        return np.diag([
            nw.BESS_UNITS[0].p_kw_max,
            -nw.PVS[1].p_kw_peak * pv_f,     # PV grande, nudo 3
            -nw.PVS[0].p_kw_peak * pv_f,     # PV pequenia, nudo 2
        ]) / s_base_kw

    # --------------------- dinamica ------------------------------------------
    def _apply_action(self, action: np.ndarray) -> Tuple[float, Tuple[float, float], Tuple[float, float]]:
        """Aplica la accion al pandapower y devuelve P_bess, curtailment, fracciones."""
        load_f, pv_f = self._period_factors_cached

        # Actualizar cargas
        for ld in nw.LOADS:
            idx = self._load_idx[ld.bus]
            self.net.load.at[idx, "p_mw"] = ld.p_kw * load_f / 1000.0
            self.net.load.at[idx, "q_mvar"] = ld.q_kvar * load_f / 1000.0

        # PV disponible y aplicado tras curtailment
        # Asumimos PV grande es PV_Bus3 y pequenio es PV_Bus2
        pv_grande_bus = "Bus3"; pv_peq_bus = "Bus2"
        pv_grande_avail = nw.PVS[1].p_kw_peak * pv_f  # PV_Bus3
        pv_peq_avail = nw.PVS[0].p_kw_peak * pv_f     # PV_Bus2
        curt_grande_kw = float(action[1]) * pv_grande_avail
        curt_peq_kw = float(action[2]) * pv_peq_avail
        p_grande_kw = pv_grande_avail - curt_grande_kw
        p_peq_kw = pv_peq_avail - curt_peq_kw
        self.net.sgen.at[self._pv_idx[pv_grande_bus], "p_mw"] = p_grande_kw / 1000.0
        self.net.sgen.at[self._pv_idx[pv_peq_bus],    "p_mw"] = p_peq_kw / 1000.0

        # BESS: signo positivo = inyecta (descarga)
        b = nw.BESS_UNITS[0]
        p_bess_kw = float(action[0]) * b.p_kw_max
        # Limitar por SOC
        if p_bess_kw > 0:  # descarga
            max_dis_kw = max(0.0, (self.soc - b.soc_min) * b.e_kwh / self.dt_h * b.eta_dis)
            p_bess_kw = float(min(p_bess_kw, max_dis_kw))
        elif p_bess_kw < 0:  # carga
            max_ch_kw = max(0.0, (b.soc_max - self.soc) * b.e_kwh / self.dt_h / b.eta_ch)
            p_bess_kw = float(max(p_bess_kw, -max_ch_kw))
        self.net.sgen.at[self._bess_idx, "p_mw"] = p_bess_kw / 1000.0

        # Actualizar SOC
        if p_bess_kw > 0:
            self.soc -= p_bess_kw * self.dt_h / b.e_kwh / b.eta_dis
        else:
            self.soc -= p_bess_kw * self.dt_h / b.e_kwh * b.eta_ch  # p_bess negativo
        self.soc = float(np.clip(self.soc, b.soc_min, b.soc_max))

        return p_bess_kw, (curt_grande_kw, curt_peq_kw), (action[1], action[2])

    def _run_pf(self):
        try:
            pp.runpp(self.net, algorithm="nr", numba=False, init="auto")
        except pp.LoadflowNotConverged:
            # Fallback severo: devolver tensiones colapsadas
            v_pu = np.array([0.85] * len(nw.BUSES))
            return v_pu, 0.0, 1.0

        v_pu = self.net.res_bus["vm_pu"].to_numpy()
        # Perdidas de las lineas y del transformador, como en el flujo optimo
        p_loss_kw = float((self.net.res_line["pl_mw"].sum()
                           + self.net.res_trafo["pl_mw"].sum()) * 1000.0)
        # Magnitud de violacion sumando excesos en todos los nudos LV (no slack)
        lv_v = v_pu[1:]
        excess_high = np.maximum(0.0, lv_v - nw.V_MAX_PU)
        excess_low = np.maximum(0.0, nw.V_MIN_PU - lv_v)
        v_violation = float((excess_high + excess_low).sum())
        return v_pu, p_loss_kw, v_violation

    def _observe(self, p_bess: float, curt_kw: tuple) -> np.ndarray:
        load_f, pv_f = getattr(self, "_period_factors_cached", (0.5, 0.0))
        if self.last_obs is not None:
            v_pu = self.net.res_bus["vm_pu"].to_numpy()[1:]
        else:
            v_pu = np.ones(5)
        pv_avail_arr = np.array([
            nw.PVS[1].p_kw_peak * pv_f,
            nw.PVS[0].p_kw_peak * pv_f,
        ]) / self.s_base_kw
        load_arr = np.array([ld.p_kw * load_f for ld in nw.LOADS]) / self.s_base_kw
        obs = np.concatenate([
            [self.t / max(1, self.horizon_steps - 1)],
            v_pu.astype(np.float32),
            [self.soc],
            pv_avail_arr.astype(np.float32),
            load_arr.astype(np.float32),
            [pv_f, load_f],
            [self.stats.voltage_violations,
             self.stats.curtailment_kWh / self.e_pv_dia_kwh],
        ]).astype(np.float32)
        return obs

    def render(self):
        if self.last_obs is None:
            return
        print(f"t={self.t}  V_LV={self.last_obs[1:6]}  SOC={self.soc:.2f}")


# --------------------------- prueba rapida --------------------------------
if __name__ == "__main__":
    env = FiveBusCurtailmentEnv(seed=0, stochastic=False)
    obs, _ = env.reset()
    print(f"Observacion inicial: shape={obs.shape}")
    print(f"Espacio de accion: {env.action_space}")
    total_reward = 0.0
    for _ in range(24):
        a = env.action_space.sample()
        obs, r, term, _, info = env.step(a)
        total_reward += r
        if term:
            break
    print(f"Recompensa total con accion aleatoria: {total_reward:.2f}")
    print(f"Estadisticas episodio: {env.stats}")

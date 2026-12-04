

from __future__ import annotations
import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import numpy as np

ARCHETYPES = [
    "Polycentric Rail-Dense",
    "Monocentric Radial",
    "Fragmented Coastal-Delta",
    "Sprawling Auto-Grid",
]

@dataclass
class ModelParams:
    
    sigma0: float = 0.47          
    alpha_H: float = 0.40         
    alpha_FH: float = 0.62        
    alpha_E: float = 1.20         
    r0: float = 0.070             
    m_half: float = 0.28          
    lambda1: float = 0.115        
    lambda2: float = 0.18         
    theta_ho: float = 0.40        
    lambda_cas: float = 0.090     
    theta_cas: float = 0.24       
    gamma_ov: float = 0.24        
    delta_cap: float = 0.18       

    tau_b: float = 18.0           
    kappa_P: float = 0.26         
    K_b: float = 0.25             
    kappa_H: float = 0.16         

    mu_travel: float = 1.65       
    eta_detour: float = 2.20      
    theta_logit: float = 1.75     
    U_cancel: float = -1.10       
    tau_15min: float = 0.95       
    m_min_barrier: float = 0.45   
    load_limit_ratio: float = 1.15  

@dataclass
class UrbanHypergraph:
    name: str
    archetype: str
    N: int
    coords: np.ndarray            
    A: np.ndarray                 
    hyperedges: np.ndarray        
    hyper_deg: np.ndarray         
    deg: np.ndarray               
    beta1: float                  
    beta2: float                  
    P: np.ndarray                 
    W_serv: np.ndarray            
    C_cap: np.ndarray             
    f_nbs: np.ndarray             
    quintile: np.ndarray          
    flood_vuln: np.ndarray        
    heat_vuln: np.ndarray         
    dist_mat: np.ndarray          
    L_hyper: np.ndarray           
    r_scale: np.ndarray = field(default_factory=lambda: np.array([]))
    _m_base_raw: Optional[np.ndarray] = field(default=None, repr=False)

def compute_spectral_invariants(A: np.ndarray, hyperedges: np.ndarray, N: int) -> Tuple[np.ndarray, np.ndarray, float, float]:
    k = A.sum(axis=1)
    q = np.zeros(N, dtype=float)
    if len(hyperedges) > 0:
        np.add.at(q, hyperedges[:, 0].astype(int), hyperedges[:, 3])
    beta1 = float(np.sum(k ** 2) / max(np.sum(k), 1e-12))
    beta2 = float(np.sum(q ** 2) / max(np.sum(q), 1e-12))
    return k, q, beta1, beta2

def _build_hypergraph_laplacian(A: np.ndarray, hyperedges: np.ndarray, N: int) -> np.ndarray:
    pass
    W_tot = A.copy()
    if len(hyperedges) > 0:
        for row in hyperedges:
            i, j, k, w = int(row[0]), int(row[1]), int(row[2]), float(row[3])
            W_tot[i, j] += 0.5 * w
            W_tot[j, i] += 0.5 * w
            W_tot[i, k] += 0.5 * w
            W_tot[k, i] += 0.5 * w
    np.fill_diagonal(W_tot, 0.0)
    D = np.diag(W_tot.sum(axis=1))
    return D - W_tot

def _compute_raw_accessibility_and_flow(
    x_safe: np.ndarray,
    city: UrbanHypergraph,
    params: ModelParams,
) -> Tuple[np.ndarray, np.ndarray]:
    pass
    pair_health = 0.5 * (x_safe[:, None] + x_safe[None, :])
    tau = city.dist_mat + params.eta_detour * (1.0 - pair_health) ** 1.35 * (0.5 + 0.5 * city.dist_mat)

    W_eff = city.W_serv * (0.15 + 0.85 * x_safe)
    utility = np.log(np.maximum(W_eff[None, :], 1e-4)) - params.mu_travel * tau
    np.fill_diagonal(utility, np.log(np.maximum(W_eff, 1e-4)) - params.eta_detour * (1.0 - x_safe))

    exp_u = np.exp(np.clip(params.theta_logit * utility, -30.0, 20.0))
    exp_cancel = math.exp(params.theta_logit * params.U_cancel)
    denom = np.sum(exp_u, axis=1, keepdims=True) + exp_cancel
    pi = exp_u / denom

    reachable_mask = np.exp(-np.maximum(0.0, tau - 0.55 * params.tau_15min) * 2.2)
    m_raw = np.sum(pi * reachable_mask * x_safe[None, :], axis=1)
    return m_raw, pi

def compute_mobility_and_load(
    x: np.ndarray,
    city: UrbanHypergraph,
    params: ModelParams,
) -> Tuple[np.ndarray, np.ndarray]:
    pass
    x_safe = np.clip(x, 0.02, 1.0)
    if city._m_base_raw is None:
        m_base, _ = _compute_raw_accessibility_and_flow(np.ones(city.N, dtype=float), city, params)
        city._m_base_raw = np.maximum(m_base, 1e-4)

    m_raw, pi = _compute_raw_accessibility_and_flow(x_safe, city, params)
    m_ratio = np.clip(m_raw / city._m_base_raw, 0.0, 1.05)
    m = np.clip(m_ratio * (0.30 + 0.70 * x_safe), 0.0, 1.0)

    inflow = np.sum(city.P[:, None] * pi, axis=0) * x_safe
    neighbor_spill = ((city.A @ ((1.0 - x_safe) * city.P)) / np.maximum(city.deg, 0.5)) * (0.25 + 0.75 * x_safe)
    core_mask = city.W_serv >= np.percentile(city.W_serv, 70)
    x_core_mean = float(np.mean(x_safe[core_mask])) if np.any(core_mask) else float(np.mean(x_safe))
    hub_pull = 1.0 + 1.10 * np.maximum(0.0, x_core_mean - x_safe)
    L = 0.68 * inflow + 0.96 * neighbor_spill * hub_pull
    return m, L

def host_urm_rhs(
    x: np.ndarray,
    b: np.ndarray,
    S_flood: np.ndarray,
    S_heat: np.ndarray,
    u: np.ndarray,
    city: UrbanHypergraph,
    params: ModelParams,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    pass
    x_c = np.clip(x, 0.0, 1.0)
    b_c = np.clip(b, 0.0, 1.0)

    m, L = compute_mobility_and_load(x_c, city, params)
    phi_m = m / (m + params.m_half)

    compound_stress = S_flood + params.alpha_H * S_heat + params.alpha_FH * S_flood * S_heat
    sigma = params.sigma0 * compound_stress * np.exp(-params.alpha_E * b_c)

    pair_supp = params.lambda1 * (city.A @ x_c)

    ho_supp = np.zeros(city.N, dtype=float)
    cas_drag = np.zeros(city.N, dtype=float)
    if len(city.hyperedges) > 0:
        ti = city.hyperedges[:, 0].astype(int)
        tj = city.hyperedges[:, 1].astype(int)
        tk = city.hyperedges[:, 2].astype(int)
        tw = city.hyperedges[:, 3]
        prod = (x_c[tj] * x_c[tk]) ** 2
        act = tw * (prod / (params.theta_ho ** 2 + prod))
        np.add.at(ho_supp, ti, act)
        ho_supp *= params.lambda2

        fail_prod = ((1.0 - x_c[tj]) * (1.0 - x_c[tk])) ** 2
        f_act = tw * (fail_prod / (params.theta_cas ** 2 + fail_prod))
        np.add.at(cas_drag, ti, f_act)
        cas_drag *= params.lambda_cas

    cap_eff = city.C_cap * x_c + params.delta_cap
    overload_ratio = np.maximum(0.0, L / cap_eff - 1.0)
    psi_ov = np.minimum(overload_ratio ** 2, 1.25)

    r_eff = params.r0 * (city.r_scale if len(city.r_scale) == city.N else 1.0)

    dx = (
        -(sigma + cas_drag) * x_c
        + (1.0 - x_c) * (r_eff * phi_m + pair_supp + ho_supp + np.maximum(0.0, u))
        - params.gamma_ov * x_c * psi_ov
    )

    b_max = np.clip(city.f_nbs, 0.02, 0.98)
    db = (
        (b_max - b_c) / params.tau_b
        - params.kappa_P * S_flood * (b_c / (params.K_b + b_c))
        - params.kappa_H * S_heat * b_c * (1.0 - 0.5 * x_c)
    )
    return dx, db, m, L

def bcmr_controller(
    x: np.ndarray,
    b: np.ndarray,
    m: np.ndarray,
    L: np.ndarray,
    city: UrbanHypergraph,
    budget_U: float,
    params: ModelParams,
    strategy: str = "BCMR",
) -> np.ndarray:
    pass
    N = city.N
    if budget_U <= 1e-9 or strategy == "Uncontrolled":
        return np.zeros(N, dtype=float)

    if strategy == "Random NbS":
        return (budget_U / max(N, 1)) * np.ones(N)

    if strategy == "Degree-Centrality Grey":
        
        score = (city.deg ** 2.3) * (city.W_serv ** 1.9)
        score = np.maximum(score, 1e-6)
        return budget_U * (score / np.sum(score))

    if strategy == "Hyperedge Sponge Only":
        
        score = (city.hyper_deg ** 1.65) * (0.20 + 0.80 * (1.0 - x))
        score = np.maximum(score, 1e-6)
        return budget_U * (score / np.sum(score))

    if strategy == "BCMR":
        ho_leverage = np.zeros(N, dtype=float)
        if len(city.hyperedges) > 0:
            ti = city.hyperedges[:, 0].astype(int)
            tj = city.hyperedges[:, 1].astype(int)
            tk = city.hyperedges[:, 2].astype(int)
            tw = city.hyperedges[:, 3]
            borderline = np.exp(-2.5 * (0.5 * (x[tj] + x[tk]) - params.theta_ho) ** 2)
            grad_gate = tw * (1.0 - x[ti]) * (0.30 + x[tj] + x[tk]) * (0.6 + borderline)
            np.add.at(ho_leverage, tj, grad_gate)
            np.add.at(ho_leverage, tk, grad_gate)
            np.add.at(ho_leverage, ti, 0.90 * grad_gate)

        vuln_weight = np.where(city.quintile <= 2, 2.50, np.where(city.quintile == 3, 1.05, 0.25))
        eq_deficit = np.maximum(0.0, params.m_min_barrier - m + 0.15) * vuln_weight

        ov_deficit = np.maximum(0.0, L / (city.C_cap * np.maximum(x, 0.10) + params.delta_cap) - 0.85)

        gain_vec = (
            (1.0 - x + 0.02)
            * (
                2.40 * (ho_leverage / max(np.max(ho_leverage), 1e-6))
                + 2.10 * eq_deficit
                + 2.45 * ov_deficit
            )
        )
        gain_vec = np.maximum(gain_vec, 1e-6)
        return budget_U * (gain_vec ** 1.55) / np.sum(gain_vec ** 1.55)

    raise ValueError(f"Unknown strategy: {strategy}")

def compute_gini(deprivation: np.ndarray) -> float:
    pass
    vals = np.sort(np.maximum(0.0, deprivation))
    n = len(vals)
    total = np.sum(vals)
    if total <= 1e-12:
        return 0.0
    idx = np.arange(1, n + 1)
    return float((2.0 * np.sum(idx * vals)) / (n * total) - (n + 1.0) / n)

def simulate_host_urm(
    city: UrbanHypergraph,
    S_flood_peak: float,
    S_heat_peak: float,
    params: Optional[ModelParams] = None,
    strategy: str = "Uncontrolled",
    budget_U: float = 0.0,
    T: float = 96.0,
    dt: float = 0.125,
    t_shock_start: float = 6.0,
    t_shock_peak: float = 16.0,
    t_shock_end: float = 34.0,
    nbs_override: Optional[float] = None,
    lambda2_override: Optional[float] = None,
    mobility_feedback: bool = True,
    sponge_saturation: bool = True,
    add_process_noise: float = 0.0,
    rng_seed: int = 42,
) -> Dict:
    pass
    p = params or ModelParams()
    local_city = city
    if nbs_override is not None:
        local_city = UrbanHypergraph(**{**city.__dict__, "f_nbs": np.full(city.N, float(nbs_override)), "_m_base_raw": city._m_base_raw})
    if lambda2_override is not None:
        lam_cas_val = 0.0 if lambda2_override == 0.0 else p.lambda_cas
        p = ModelParams(**{**p.__dict__, "lambda2": float(lambda2_override), "lambda_cas": lam_cas_val})

    rng = np.random.default_rng(rng_seed)
    if not (T > 0.0 and dt > 0.0):
        raise ValueError('T and dt must be positive')
    if not (0.0 <= t_shock_start < t_shock_peak < t_shock_end):
        raise ValueError('Require 0 <= shock start < peak < end')
    
    regular = np.arange(0.0, T, dt, dtype=float)
    knots = [t_shock_start, t_shock_start + 2.0, t_shock_peak, t_shock_end, T]
    t_arr = np.unique(np.r_[regular, [v for v in knots if 0.0 <= v <= T]])
    steps = len(t_arr)

    x = np.ones(local_city.N, dtype=float) * 0.96
    b = local_city.f_nbs.copy()

    x_hist = np.zeros((steps, local_city.N), dtype=float)
    b_hist = np.zeros((steps, local_city.N), dtype=float)
    m_hist = np.zeros((steps, local_city.N), dtype=float)
    L_hist = np.zeros((steps, local_city.N), dtype=float)
    u_hist = np.zeros((steps, local_city.N), dtype=float)
    hazard_hist = np.zeros(steps, dtype=float)

    def hazard_envelope(t_val: float) -> Tuple[np.ndarray, np.ndarray, float]:
        if t_val < t_shock_start:
            fac = 0.03
        elif t_val <= t_shock_peak:
            fac = 0.03 + 0.97 * math.sin(0.5 * math.pi * (t_val - t_shock_start) / (t_shock_peak - t_shock_start))
        elif t_val <= t_shock_end:
            fac = 0.36 + 0.64 * math.cos(0.5 * math.pi * (t_val - t_shock_peak) / (t_shock_end - t_shock_peak))
        else:
            
            fac = 0.24 * math.exp(-(t_val - t_shock_end) / 85.0) + 0.12
        sf = S_flood_peak * fac * local_city.flood_vuln
        sh = S_heat_peak * fac * local_city.heat_vuln
        return sf, sh, fac

    for step_idx, t_now in enumerate(t_arr):
        sf, sh, fac = hazard_envelope(t_now)
        hazard_hist[step_idx] = fac

        m_now, L_now = compute_mobility_and_load(x, local_city, p)

        if t_now >= t_shock_start + 2.0 and budget_U > 0.0:
            u_now = bcmr_controller(x, b, m_now, L_now, local_city, budget_U, p, strategy=strategy)
        else:
            u_now = np.zeros(local_city.N, dtype=float)

        x_hist[step_idx] = x
        b_hist[step_idx] = b
        m_hist[step_idx] = m_now
        L_hist[step_idx] = L_now
        u_hist[step_idx] = u_now

        if step_idx == steps - 1:
            break

        h = float(t_arr[step_idx + 1] - t_now)
        dispatch_active = t_now >= t_shock_start + 2.0 and budget_U > 0.0
        p_eff = p if mobility_feedback else ModelParams(**{**p.__dict__, 'gamma_ov': 0.0})

        def rhs_wrap(xs: np.ndarray, bs: np.ndarray, ts: float) -> Tuple[np.ndarray, np.ndarray]:
            sf_stage, sh_stage, _ = hazard_envelope(ts)
            if dispatch_active:
                ms, ls = compute_mobility_and_load(xs, local_city, p)
                us = bcmr_controller(xs, bs, ms, ls, local_city, budget_U, p, strategy=strategy)
            else:
                us = np.zeros(local_city.N, dtype=float)
            dx_v, db_v, _, _ = host_urm_rhs(xs, bs, sf_stage, sh_stage, us, local_city, p_eff)
            if not sponge_saturation:
                db_v = (np.clip(local_city.f_nbs, 0.02, 0.98) - bs) / p.tau_b
            return dx_v, db_v

        k1x, k1b = rhs_wrap(x, b, t_now)
        k2x, k2b = rhs_wrap(np.clip(x + 0.5 * h * k1x, 0.0, 1.0), np.clip(b + 0.5 * h * k1b, 0.0, 1.0), t_now + 0.5 * h)
        k3x, k3b = rhs_wrap(np.clip(x + 0.5 * h * k2x, 0.0, 1.0), np.clip(b + 0.5 * h * k2b, 0.0, 1.0), t_now + 0.5 * h)
        k4x, k4b = rhs_wrap(np.clip(x + h * k3x, 0.0, 1.0), np.clip(b + h * k3b, 0.0, 1.0), t_now + h)

        x = x + (h / 6.0) * (k1x + 2 * k2x + 2 * k3x + k4x)
        b = b + (h / 6.0) * (k1b + 2 * k2b + 2 * k3b + k4b)

        if add_process_noise > 0.0:
            x += rng.normal(0.0, add_process_noise * math.sqrt(h), size=local_city.N)

        x = np.clip(x, 0.0, 1.0)
        b = np.clip(b, 0.0, 1.0)

    x_mean = x_hist.mean(axis=1)
    m_mean = m_hist.mean(axis=1)
    b_mean = b_hist.mean(axis=1)

    resilience_loss = float(np.trapezoid(1.0 - x_mean, t_arr) / T)
    min_x = float(np.min(x_mean))
    final_x = float(x_mean[-1])

    peak_idx = int(np.argmin(x_mean))
    post_rec = np.where(x_mean[peak_idx:] >= 0.80)[0]
    T80 = float(t_arr[peak_idx + post_rec[0]] - t_arr[peak_idx]) if len(post_rec) > 0 else float(T - t_arr[peak_idx])

    q_m_curves = {}
    q_lag = {}
    for q_val in range(1, 6):
        mask = local_city.quintile == q_val
        if np.any(mask):
            curve = m_hist[:, mask].mean(axis=1)
            q_m_curves[q_val] = curve
            p_idx = int(np.argmin(curve))
            rec = np.where(curve[p_idx:] >= 0.75)[0]
            q_lag[q_val] = float(t_arr[p_idx + rec[0]] - t_arr[p_idx]) if len(rec) > 0 else float(T - t_arr[p_idx])
        else:
            q_m_curves[q_val] = m_mean
            q_lag[q_val] = T80

    post_mask = t_arr >= t_shock_peak
    rec_ctrl_mask = t_arr >= 36.0
    ov_ctrl_mask = t_arr >= 22.0
    avg_post_m = np.trapezoid(m_hist[post_mask], t_arr[post_mask], axis=0) / (t_arr[post_mask][-1] - t_arr[post_mask][0])
    rdg = compute_gini(1.0 - avg_post_m)

    ov_ratio_hist = L_hist / (local_city.C_cap[None, :] * np.maximum(x_hist, 0.08) + p.delta_cap)
    max_ov_ratio = float(np.percentile(ov_ratio_hist[ov_ctrl_mask], 98))
    m_q1_min = float(np.min(q_m_curves[1][rec_ctrl_mask]))

    return {
        "t": t_arr,
        "x_hist": x_hist,
        "b_hist": b_hist,
        "m_hist": m_hist,
        "L_hist": L_hist,
        "u_hist": u_hist,
        "hazard_fac": hazard_hist,
        "x_mean": x_mean,
        "m_mean": m_mean,
        "b_mean": b_mean,
        "q_m_curves": q_m_curves,
        "q_lag": q_lag,
        "resilience_loss": resilience_loss,
        "min_x": min_x,
        "final_x": final_x,
        "T80": T80,
        "T80_censored": bool(len(post_rec) == 0),
        "RDG": rdg,
        "max_ov_ratio": max_ov_ratio,
        "m_q1_min": m_q1_min,
        "ov_ratio_max_t": np.max(ov_ratio_hist, axis=1),
    }

def solve_2d_analytical_manifold(
    beta1: float,
    beta2: float,
    S_flood_eff: float,
    S_heat_eff: float,
    f_nbs_eff: float,
    params: Optional[ModelParams] = None,
    lambda2_override: Optional[float] = None,
    C_eff: float = 1.05,
    r_scale_eff: float = 1.0,
    x_init: float = 0.95,
    b_init: Optional[float] = None,
    T_relax: float = 160.0,
) -> Tuple[float, float]:
    pass
    p = params or ModelParams()
    lam2 = p.lambda2 if lambda2_override is None else lambda2_override
    lam_cas = 0.0 if (lambda2_override == 0.0) else p.lambda_cas
    x = float(x_init)
    b = float(f_nbs_eff if b_init is None else b_init)
    dt = 0.25
    steps = max(1, int(round(T_relax / dt)))

    compound_s = S_flood_eff + p.alpha_H * S_heat_eff + p.alpha_FH * S_flood_eff * S_heat_eff

    def rhs_2d(xv: float, bv: float) -> Tuple[float, float]:
        p_stay = 1.0 / (1.0 + 0.22 * math.exp(min(15.0, p.theta_logit * p.eta_detour * (max(0.0, 1.0 - xv) ** 1.35) * 0.65)))
        m_eff = min(1.0, max(0.02, p_stay * (0.30 + 0.70 * xv)))
        phi_m = m_eff / (m_eff + p.m_half)
        sigma = p.sigma0 * compound_s * math.exp(-p.alpha_E * bv)
        ho_term = lam2 * beta2 * ((xv ** 4) / (p.theta_ho ** 2 + xv ** 4))
        cas_term = lam_cas * beta2 * (((1.0 - xv) ** 4) / (p.theta_cas ** 2 + (1.0 - xv) ** 4))
        L_eff = xv * (0.68 * p_stay + 0.96 * (1.0 - xv))
        ov_eff = min(1.25, max(0.0, L_eff / (C_eff * xv + p.delta_cap) - 1.0) ** 2)
        dx = -(sigma + cas_term) * xv + (1.0 - xv) * (p.r0 * r_scale_eff * phi_m + p.lambda1 * beta1 * xv + ho_term) - p.gamma_ov * xv * ov_eff
        db = (f_nbs_eff - bv) / p.tau_b - p.kappa_P * S_flood_eff * (bv / (p.K_b + bv)) - p.kappa_H * S_heat_eff * bv * (1.0 - 0.5 * xv)
        return dx, db

    for _ in range(steps):
        k1x, k1b = rhs_2d(x, b)
        k2x, k2b = rhs_2d(min(1.0, max(0.0, x + 0.5 * dt * k1x)), min(1.0, max(0.0, b + 0.5 * dt * k1b)))
        k3x, k3b = rhs_2d(min(1.0, max(0.0, x + 0.5 * dt * k2x)), min(1.0, max(0.0, b + 0.5 * dt * k2b)))
        k4x, k4b = rhs_2d(min(1.0, max(0.0, x + dt * k3x)), min(1.0, max(0.0, b + dt * k3b)))
        x = min(1.0, max(0.0, x + (dt / 6.0) * (k1x + 2 * k2x + 2 * k3x + k4x)))
        b = min(1.0, max(0.0, b + (dt / 6.0) * (k1b + 2 * k2b + 2 * k3b + k4b)))
    return x, b

def integrate_2d_trajectory(
    city: UrbanHypergraph,
    S_flood_peak: float,
    S_heat_peak: float,
    params: Optional[ModelParams] = None,
    T: float = 96.0,
    dt: float = 0.5,
    t_shock_start: float = 6.0,
    t_shock_peak: float = 16.0,
    t_shock_end: float = 34.0,
) -> Tuple[np.ndarray, np.ndarray]:
    pass
    p = params or ModelParams()
    w_norm = compute_city_spectral_weights(city, p)
    b1_e = float(np.sum(w_norm * city.deg))
    b2_e = float(np.sum(w_norm * city.hyper_deg))
    fv_e = float(np.sum(w_norm * city.flood_vuln))
    hv_e = float(np.sum(w_norm * city.heat_vuln))
    fn_e = float(np.sum(w_norm * city.f_nbs))
    C_e = float(np.sum(w_norm * city.C_cap))
    rs_e = float(np.sum(w_norm * city.r_scale)) if len(city.r_scale) == city.N else 1.0
    var_fv = float(np.var(city.flood_vuln))

    steps = int(round(T / dt)) + 1
    t_arr = np.linspace(0.0, T, steps)
    x_eff = 0.96
    b_eff = fn_e
    x_hist = np.zeros(steps, dtype=float)

    def h_fac(tv: float) -> float:
        if tv < t_shock_start:
            return 0.03
        if tv <= t_shock_peak:
            return 0.03 + 0.97 * math.sin(0.5 * math.pi * (tv - t_shock_start) / (t_shock_peak - t_shock_start))
        if tv <= t_shock_end:
            return 0.36 + 0.64 * math.cos(0.5 * math.pi * (tv - t_shock_peak) / (t_shock_end - t_shock_peak))
        return 0.24 * math.exp(-(tv - t_shock_end) / 85.0) + 0.12

    def rhs_inst(xv: float, bv: float, tv: float) -> Tuple[float, float]:
        fac = h_fac(tv)
        sf = S_flood_peak * fac * fv_e
        sh = S_heat_peak * fac * hv_e
        comp = sf + p.alpha_H * sh + p.alpha_FH * sf * sh
        p_stay = 1.0 / (1.0 + 0.22 * math.exp(min(15.0, p.theta_logit * p.eta_detour * (max(0.0, 1.0 - xv) ** 1.35) * 0.65)))
        local_reach = 0.30 if b1_e >= 3.8 else 0.02
        m_eff = min(1.0, max(0.015, p_stay * (local_reach + (1.0 - local_reach) * xv)))
        phi_m = m_eff / (m_eff + p.m_half)
        sigma = p.sigma0 * comp * math.exp(-p.alpha_E * bv)
        ho_term = p.lambda2 * b2_e * ((xv ** 4) / (p.theta_ho ** 2 + xv ** 4))
        cas_term = p.lambda_cas * b2_e * (((1.0 - xv) ** 4) / (p.theta_cas ** 2 + (1.0 - xv) ** 4))
        het_boost = 1.0 + 2.2 * var_fv * max(0.0, 1.0 - xv)
        restore_trap = 0.22 if (b1_e < 3.8 and xv < 0.25) else (1.0 - 0.35 * min(1.0, var_fv * 12.0) * max(0.0, 0.45 - xv))
        L_eff = xv * (0.68 * p_stay + 0.96 * (1.0 - xv))
        ov_eff = min(1.25, max(0.0, L_eff / (C_e * xv + p.delta_cap) - 1.0) ** 2)
        dx = -(sigma + cas_term * het_boost) * xv + (1.0 - xv) * restore_trap * (p.r0 * rs_e * phi_m + p.lambda1 * b1_e * xv + ho_term) - p.gamma_ov * xv * ov_eff
        db = (fn_e - bv) / p.tau_b - p.kappa_P * sf * (bv / (p.K_b + bv)) - p.kappa_H * sh * bv * (1.0 - 0.5 * xv)
        return dx, db

    for idx_s, t_now in enumerate(t_arr):
        x_hist[idx_s] = x_eff
        if idx_s == steps - 1:
            break
        k1x, k1b = rhs_inst(x_eff, b_eff, t_now)
        k2x, k2b = rhs_inst(min(1.0, max(0.0, x_eff + 0.5 * dt * k1x)), min(1.0, max(0.0, b_eff + 0.5 * dt * k1b)), t_now + 0.5 * dt)
        k3x, k3b = rhs_inst(min(1.0, max(0.0, x_eff + 0.5 * dt * k2x)), min(1.0, max(0.0, b_eff + 0.5 * dt * k2b)), t_now + 0.5 * dt)
        k4x, k4b = rhs_inst(min(1.0, max(0.0, x_eff + dt * k3x)), min(1.0, max(0.0, b_eff + dt * k3b)), t_now + dt)
        x_eff = min(1.0, max(0.0, x_eff + (dt / 6.0) * (k1x + 2 * k2x + 2 * k3x + k4x)))
        b_eff = min(1.0, max(0.0, b_eff + (dt / 6.0) * (k1b + 2 * k2b + 2 * k3b + k4b)))
    return t_arr, x_hist

def compute_city_spectral_weights(city: UrbanHypergraph, params: ModelParams) -> np.ndarray:
    w = params.lambda1 * city.deg + (params.lambda2 + params.lambda_cas) * city.hyper_deg + params.r0
    return w / np.sum(w)

def simulate_full_steady_state(
    city: UrbanHypergraph,
    S_flood: float,
    S_heat: float,
    params: Optional[ModelParams] = None,
    x_init: float = 0.95,
    lambda2_override: Optional[float] = None,
    T_relax: float = 200.0,
) -> Tuple[float, float]:
    pass
    p = params or ModelParams()
    if lambda2_override is not None:
        lam_cas_val = 0.0 if lambda2_override == 0.0 else p.lambda_cas
        p = ModelParams(**{**p.__dict__, "lambda2": float(lambda2_override), "lambda_cas": lam_cas_val})
    x = np.full(city.N, float(x_init))
    b = city.f_nbs.copy()
    sf = S_flood * city.flood_vuln
    sh = S_heat * city.heat_vuln
    u_zero = np.zeros(city.N)
    dt = 0.35
    steps = int(T_relax / dt)
    for _ in range(steps):
        dx1, db1, _, _ = host_urm_rhs(x, b, sf, sh, u_zero, city, p)
        x = np.clip(x + dt * dx1, 0.0, 1.0)
        b = np.clip(b + dt * db1, 0.0, 1.0)
    w_norm = compute_city_spectral_weights(city, p)
    x_eff = float(np.sum(w_norm * x))
    return float(np.mean(x)), x_eff

def compute_ss_csdi(
    x_obs_series: np.ndarray,
    L_hyper: np.ndarray,
    window: int = 24,
) -> Dict[str, np.ndarray]:
    pass
    T_steps, N = x_obs_series.shape
    mean_series = x_obs_series.mean(axis=1)

    ar1 = np.zeros(T_steps)
    tvar = np.zeros(T_steps)
    svar_h = np.zeros(T_steps)

    L_norm = L_hyper / max(np.trace(L_hyper) / N, 1e-6)

    for t in range(T_steps):
        lo = max(0, t - window + 1)
        seg = mean_series[lo : t + 1]
        if len(seg) >= 5:
            tvar[t] = float(np.var(seg))
            s1, s2 = seg[:-1] - np.mean(seg[:-1]), seg[1:] - np.mean(seg[1:])
            denom = math.sqrt(float(np.sum(s1 ** 2) * np.sum(s2 ** 2)))
            ar1[t] = float(np.sum(s1 * s2) / denom) if denom > 1e-12 else 0.0
        x_dev = x_obs_series[t] - np.mean(x_obs_series[t])
        svar_h[t] = float((x_dev @ L_norm @ x_dev) / N)

    base_end = max(window, T_steps // 4)

    def norm_z(arr: np.ndarray) -> np.ndarray:
        mu = np.mean(arr[:base_end])
        sd = max(np.std(arr[:base_end]), 1e-5)
        return np.clip((arr - mu) / sd, -1.0, 12.0)

    z_ar1 = norm_z(ar1)
    z_tvar = norm_z(tvar)
    z_svar = norm_z(svar_h)
    ss_csdi = 0.45 * np.maximum(0.0, z_ar1) + 0.55 * np.maximum(0.0, z_svar)

    return {
        "ar1": ar1,
        "tvar": tvar,
        "svar_h": svar_h,
        "z_ar1": z_ar1,
        "z_tvar": z_tvar,
        "ss_csdi": ss_csdi,
    }

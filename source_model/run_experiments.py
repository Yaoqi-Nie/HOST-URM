

from __future__ import annotations
import json
import os
import sys
import numpy as np
import pandas as pd
from scipy import stats

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
REF_DIR = os.path.join(ROOT_DIR, "05_References")
LIT_DIR = os.path.join(ROOT_DIR, "01_Literature_Review")
DATA_DIR = os.path.join(SCRIPT_DIR, "data")

sys.path.insert(0, SCRIPT_DIR)
sys.path.insert(0, REF_DIR)

from host_urm_core import (
    ARCHETYPES,
    ModelParams,
    simulate_host_urm,
    solve_2d_analytical_manifold,
    simulate_full_steady_state,
    compute_city_spectral_weights,
    compute_ss_csdi,
    host_urm_rhs,
)
from empirical_urban_data import (
    build_36_empirical_cities,
    build_nyc_59cd_hypergraph,
)
from references_master import (
    audit_references,
    export_ris,
    export_bib,
    export_matrix_csv,
)

def compute_roc_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    pass
    pos = y_score[y_true == 1]
    neg = y_score[y_true == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    u_stat, _ = stats.mannwhitneyu(pos, neg, alternative="greater")
    return float(u_stat / (len(pos) * len(neg)))

def main() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    params = ModelParams()

    ref_audit = {"note": "Reference metadata are checked separately in source_audit; this pipeline does not overwrite bibliography files."}

    print("[Exp 1] Building 36 city-labelled synthetic hypergraphs & validating 2D spectral reduction...")
    cities_36, df_emp36 = build_36_empirical_cities()
    df_emp36.to_csv(os.path.join(DATA_DIR, "empirical_36cities_parameters.csv"), index=False)

    dimred_rows = []
    stress_levels = [0.18, 0.36, 0.54, 0.72]

    for idx_c, city in enumerate(cities_36):
        sf_test = stress_levels[idx_c % len(stress_levels)]
        sh_test = 0.45 * sf_test
        x_mean_eq, x_eff_eq = simulate_full_steady_state(city, sf_test, sh_test, params=params, x_init=0.95)
        w_norm = compute_city_spectral_weights(city, params)
        b1_eff = float(np.sum(w_norm * city.deg))
        b2_eff = float(np.sum(w_norm * city.hyper_deg))
        sf_eff = sf_test * float(np.sum(w_norm * city.flood_vuln))
        sh_eff = sh_test * float(np.sum(w_norm * city.heat_vuln))
        fnbs_eff = float(np.sum(w_norm * city.f_nbs))
        C_eff = float(np.sum(w_norm * city.C_cap))
        rs_eff = float(np.sum(w_norm * city.r_scale)) if len(city.r_scale) == city.N else 1.0
        x_2d_eq, b_2d_eq = solve_2d_analytical_manifold(
            b1_eff, b2_eff, sf_eff, sh_eff, fnbs_eff, params=params, C_eff=C_eff, r_scale_eff=rs_eff, x_init=0.95
        )
        row_meta = df_emp36.iloc[idx_c]
        dimred_rows.append({
            "city_name": city.name,
            "country": row_meta["country"],
            "archetype": city.archetype,
            "transit_modal_share": float(row_meta["transit_modal_share"]),
            "green_blue_share": float(row_meta["green_blue_share"]),
            "beta1": city.beta1,
            "beta2": city.beta2,
            "mean_f_nbs": float(np.mean(city.f_nbs)),
            "S_flood": sf_test,
            "S_heat": sh_test,
            "x_full_mean": x_mean_eq,
            "x_full_eff": x_eff_eq,
            "x_2d_analytical": x_2d_eq,
            "b_2d_analytical": b_2d_eq,
            "abs_err": abs(x_eff_eq - x_2d_eq),
        })

    df_dimred = pd.DataFrame(dimred_rows)
    df_dimred.to_csv(os.path.join(DATA_DIR, "dimension_reduction_36cities.csv"), index=False)

    y_true_dr = df_dimred["x_full_eff"].values
    y_pred_dr = df_dimred["x_2d_analytical"].values
    ss_res = np.sum((y_true_dr - y_pred_dr) ** 2)
    ss_tot = np.sum((y_true_dr - np.mean(y_true_dr)) ** 2)
    r2_dimred = float(1.0 - ss_res / max(ss_tot, 1e-12))
    rmse_dimred = float(np.sqrt(np.mean((y_true_dr - y_pred_dr) ** 2)))
    print(f"   -> 36-City 2D Spectral Reduction R^2 = {r2_dimred:.4f}, RMSE = {rmse_dimred:.4f}")

    print("[Exp 2] Computing hysteresis loops & 2D (beta1, beta2) cusp phase surface...")
    S_grid = np.linspace(0.05, 1.55, 61)
    hyst_rows = []

    cases_hyst = [
        ("Dyadic Baseline (lambda2=0)", 4.5, 0.0, 0.30, 0.0),
        ("HOST-URM (Low Sponge, beta2=3.6)", 4.2, 3.6, 0.25, params.lambda2),
        ("HOST-URM (High Co-Exposure, beta2=5.2)", 4.8, 5.2, 0.22, params.lambda2),
        ("HOST-URM + Sponge Decoupling (f_NbS=0.65)", 4.2, 2.1, 0.65, params.lambda2),
    ]

    hyst_widths = {}
    for label, b1_v, b2_v, fnbs_v, lam2_v in cases_hyst:
        fwd_x, bwd_x = [], []
        x_cur, b_cur = 0.96, fnbs_v
        for s_val in S_grid:
            x_cur, b_cur = solve_2d_analytical_manifold(
                b1_v, b2_v, s_val, 0.35 * s_val, fnbs_v,
                params=params, lambda2_override=lam2_v, x_init=x_cur, b_init=b_cur, T_relax=120.0
            )
            fwd_x.append(x_cur)
        x_cur, b_cur = 0.08, 0.10
        for s_val in S_grid[::-1]:
            x_cur, b_cur = solve_2d_analytical_manifold(
                b1_v, b2_v, s_val, 0.35 * s_val, fnbs_v,
                params=params, lambda2_override=lam2_v, x_init=x_cur, b_init=b_cur, T_relax=120.0
            )
            bwd_x.append(x_cur)
        bwd_x = bwd_x[::-1]

        gap = np.array(fwd_x) - np.array(bwd_x)
        bistable_mask = gap > 0.12
        width = float(S_grid[bistable_mask][-1] - S_grid[bistable_mask][0]) if np.any(bistable_mask) else 0.0
        hyst_widths[label] = width
        for idx_s, s_val in enumerate(S_grid):
            hyst_rows.append({
                "scenario": label,
                "S_flood": float(s_val),
                "x_forward": float(fwd_x[idx_s]),
                "x_backward": float(bwd_x[idx_s]),
                "hyst_gap": float(gap[idx_s]),
            })

    df_hyst = pd.DataFrame(hyst_rows)
    df_hyst.to_csv(os.path.join(DATA_DIR, "phase_diagram_hysteresis.csv"), index=False)

    b1_axis = np.linspace(2.2, 6.2, 24)
    b2_axis = np.linspace(0.5, 5.5, 26)
    cusp_rows = []
    for b1_v in b1_axis:
        for b2_v in b2_axis:
            best_gap = -1.0
            best_xh, best_xl = 0.0, 0.0
            for sf_scan in (0.54, 0.64, 0.74, 0.84):
                xh, _ = solve_2d_analytical_manifold(b1_v, b2_v, sf_scan, 0.35 * sf_scan, 0.30, params=params, x_init=0.95, T_relax=120.0)
                xl, _ = solve_2d_analytical_manifold(b1_v, b2_v, sf_scan, 0.35 * sf_scan, 0.30, params=params, x_init=0.08, T_relax=120.0)
                g_s = xh - xl
                if g_s > best_gap:
                    best_gap, best_xh, best_xl = g_s, xh, xl
            if best_xh < 0.38:
                regime = 2
            elif best_gap > 0.14:
                regime = 1
            else:
                regime = 0
            cusp_rows.append({
                "beta1": float(b1_v),
                "beta2": float(b2_v),
                "x_high": float(best_xh),
                "x_low": float(best_xl),
                "bistable_gap": float(max(0.0, best_gap)),
                "regime": int(regime),
            })
    pd.DataFrame(cusp_rows).to_csv(os.path.join(DATA_DIR, "cusp_2d_surface.csv"), index=False)
    print(f"   -> Hysteresis widths: {hyst_widths}")

    print("[Exp 3] Running the illustrative 59-node hazard matrix and 36 synthetic scenarios...")
    nyc_city, df_nyc_meta = build_nyc_59cd_hypergraph()
    df_nyc_meta.to_csv(os.path.join(DATA_DIR, "nyc_59_community_districts_empirical.csv"), index=False)

    sf_vals = np.linspace(0.0, 1.35, 11)
    sh_vals = np.linspace(0.0, 1.35, 11)
    single_f_loss = {}
    single_h_loss = {}
    for sf_v in sf_vals:
        r = simulate_host_urm(nyc_city, S_flood_peak=float(sf_v), S_heat_peak=0.0, params=params)
        single_f_loss[round(float(sf_v), 4)] = r["resilience_loss"]
    for sh_v in sh_vals:
        r = simulate_host_urm(nyc_city, S_flood_peak=0.0, S_heat_peak=float(sh_v), params=params)
        single_h_loss[round(float(sh_v), 4)] = r["resilience_loss"]

    compound_rows = []
    max_amp = 1.0
    severe_amp_list = []
    for sf_v in sf_vals:
        for sh_v in sh_vals:
            r_c = simulate_host_urm(nyc_city, S_flood_peak=float(sf_v), S_heat_peak=float(sh_v), params=params)
            loss_c = r_c["resilience_loss"]
            loss_add = single_f_loss[round(float(sf_v), 4)] + single_h_loss[round(float(sh_v), 4)]
            amp = float(loss_c / max(loss_add, 1e-4)) if (sf_v > 0.05 and sh_v > 0.05) else 1.0
            if sf_v >= 0.65 and sh_v >= 0.65:
                severe_amp_list.append(amp)
                if amp > max_amp:
                    max_amp = amp
            compound_rows.append({
                "S_flood": float(sf_v),
                "S_heat": float(sh_v),
                "loss_compound": float(loss_c),
                "loss_additive": float(loss_add),
                "amplification_ratio": amp,
                "min_x": r_c["min_x"],
                "T80": r_c["T80"],
                "RDG": r_c["RDG"],
            })
    pd.DataFrame(compound_rows).to_csv(os.path.join(DATA_DIR, "compound_hazard_matrix.csv"), index=False)
    mean_severe_amp = float(np.mean(severe_amp_list))
    print(f"   -> NYC severe compound amplification: mean={mean_severe_amp:.3f}x, max={max_amp:.3f}x")

    arch_rows = []
    for idx_c, city in enumerate(cities_36):
        r_single = simulate_host_urm(city, S_flood_peak=0.88, S_heat_peak=0.0, params=params)
        r_comp = simulate_host_urm(city, S_flood_peak=0.88, S_heat_peak=0.78, params=params)
        arch_rows.append({
            "city_name": city.name,
            "country": df_emp36.iloc[idx_c]["country"],
            "archetype": city.archetype,
            "beta1": city.beta1,
            "beta2": city.beta2,
            "mean_f_nbs": float(np.mean(city.f_nbs)),
            "loss_single": r_single["resilience_loss"],
            "loss_compound": r_comp["resilience_loss"],
            "compound_amp": r_comp["resilience_loss"] / max(r_single["resilience_loss"], 1e-4),
            "T80_compound": r_comp["T80"],
            "T80_censored": r_comp["T80_censored"],
            "RDG_compound": r_comp["RDG"],
            "min_x_compound": r_comp["min_x"],
            "final_x_compound": r_comp["final_x"],
        })
    df_arch = pd.DataFrame(arch_rows)
    df_arch.to_csv(os.path.join(DATA_DIR, "archetype_36cities_results.csv"), index=False)

    print("[Exp 4] Simulating the illustrative NYC-labelled 59-node flood-heat scenario...")

    U_NYC = 1.60
    strategies = [
        ("Uncontrolled", 0.0),
        ("Random NbS", U_NYC),
        ("Degree-Centrality Grey", U_NYC),
        ("Hyperedge Sponge Only", U_NYC),
        ("BCMR", U_NYC),
    ]
    strat_results = {}
    for st_name, b_val in strategies:
        strat_results[st_name] = simulate_host_urm(
            nyc_city, S_flood_peak=0.82, S_heat_peak=0.62, params=params, strategy=st_name, budget_U=b_val
        )

    r_unc = strat_results["Uncontrolled"]
    r_deg = strat_results["Degree-Centrality Grey"]
    r_bcmr = strat_results["BCMR"]
    t_vec = r_unc["t"]
    idx_t6 = int(np.argmin(np.abs(t_vec - 6.0)))
    idx_t14 = int(np.argmin(np.abs(t_vec - 14.0)))
    idx_t26 = int(np.argmin(np.abs(t_vec - 26.0)))
    idx_t42 = int(np.argmin(np.abs(t_vec - 42.0)))
    idx_t64 = int(np.argmin(np.abs(t_vec - 64.0)))

    dist_rows = []
    for i in range(nyc_city.N):
        m_i_unc = r_unc["m_hist"][:, i]
        p_idx = int(np.argmin(m_i_unc))
        rec = np.where(m_i_unc[p_idx:] >= 0.75)[0]
        lag_unc = float(t_vec[p_idx + rec[0]] - t_vec[p_idx]) if len(rec) > 0 else float(96.0 - t_vec[p_idx])

        m_i_deg = r_deg["m_hist"][:, i]
        m_i_bcmr = r_bcmr["m_hist"][:, i]
        p_idx_b = int(np.argmin(m_i_bcmr))
        rec_b = np.where(m_i_bcmr[p_idx_b:] >= 0.75)[0]
        lag_bcmr = float(t_vec[p_idx_b + rec_b[0]] - t_vec[p_idx_b]) if len(rec_b) > 0 else float(96.0 - t_vec[p_idx_b])

        post_idx = t_vec >= 16.0
        sev_unc = float(np.trapezoid(np.maximum(0.0, 0.72 - m_i_unc[post_idx]), t_vec[post_idx]) / 80.0)
        sev_deg = float(np.trapezoid(np.maximum(0.0, 0.72 - m_i_deg[post_idx]), t_vec[post_idx]) / 80.0)
        sev_bcmr = float(np.trapezoid(np.maximum(0.0, 0.72 - m_i_bcmr[post_idx]), t_vec[post_idx]) / 80.0)

        meta_row = df_nyc_meta.iloc[i]
        dist_rows.append({
            "district_id": i,
            "cd_code": meta_row["cd_code"],
            "borough": meta_row["borough"],
            "neighborhood": meta_row["neighborhood"],
            "lon": float(meta_row["lon"]),
            "lat": float(meta_row["lat"]),
            "population_k": float(meta_row["population_k"]),
            "x_coord": float(nyc_city.coords[i, 0]),
            "y_coord": float(nyc_city.coords[i, 1]),
            "median_income_usd": int(meta_row["median_income_usd"]),
            "quintile": int(nyc_city.quintile[i]),
            "hvi_score": int(meta_row["hvi_score"]),
            "green_canopy_pct": float(meta_row["green_canopy_pct"]),
            "f_nbs": float(nyc_city.f_nbs[i]),
            "deg": float(nyc_city.deg[i]),
            "hyper_deg": float(nyc_city.hyper_deg[i]),
            "flood_vuln": float(nyc_city.flood_vuln[i]),
            "heat_vuln": float(nyc_city.heat_vuln[i]),
            "x_t6": float(r_unc["x_hist"][idx_t6, i]),
            "x_t14": float(r_unc["x_hist"][idx_t14, i]),
            "x_t26": float(r_unc["x_hist"][idx_t26, i]),
            "x_t42": float(r_unc["x_hist"][idx_t42, i]),
            "x_t64": float(r_unc["x_hist"][idx_t64, i]),
            "x_bcmr_t64": float(r_bcmr["x_hist"][idx_t64, i]),
            "m_post_unc": float(np.trapezoid(r_unc["m_hist"][post_idx, i], t_vec[post_idx]) / (t_vec[post_idx][-1] - t_vec[post_idx][0])),
            "m_post_deg": float(np.trapezoid(r_deg["m_hist"][post_idx, i], t_vec[post_idx]) / (t_vec[post_idx][-1] - t_vec[post_idx][0])),
            "m_post_bcmr": float(np.trapezoid(r_bcmr["m_hist"][post_idx, i], t_vec[post_idx]) / (t_vec[post_idx][-1] - t_vec[post_idx][0])),
            "sev_dep_unc": sev_unc,
            "sev_dep_deg": sev_deg,
            "sev_dep_bcmr": sev_bcmr,
            "lag_unc": lag_unc,
            "lag_unc_censored": bool(len(rec) == 0),
            "lag_bcmr_censored": bool(len(rec_b) == 0),
            "lag_bcmr": lag_bcmr,
        })
    df_dist = pd.DataFrame(dist_rows)
    df_dist.to_csv(os.path.join(DATA_DIR, "district_120_spatiotemporal.csv"), index=False)
    df_dist.to_csv(os.path.join(DATA_DIR, "nyc_59cd_spatiotemporal.csv"), index=False)

    emp_risk_idx = 0.5 * (df_dist["hvi_score"].values / 5.0) + 0.5 * df_dist["flood_vuln"].values
    sim_vuln_score = 0.55 * (1.0 - df_dist["m_post_unc"].values) + 0.45 * (df_dist["lag_unc"].values / 96.0)
    rho_nyc, p_nyc = stats.spearmanr(emp_risk_idx, sim_vuln_score)
    print(f"   -> NYC input-risk association Spearman rho = {rho_nyc:.4f} (P = {p_nyc:.2e})")

    eq_rows = []
    for st_name, _ in strategies:
        res = strat_results[st_name]
        for idx_t, tv in enumerate(res["t"]):
            eq_rows.append({
                "strategy": st_name,
                "t": float(tv),
                "x_mean": float(res["x_mean"][idx_t]),
                "m_mean": float(res["m_mean"][idx_t]),
                "m_Q1": float(res["q_m_curves"][1][idx_t]),
                "m_Q2": float(res["q_m_curves"][2][idx_t]),
                "m_Q3": float(res["q_m_curves"][3][idx_t]),
                "m_Q4": float(res["q_m_curves"][4][idx_t]),
                "m_Q5": float(res["q_m_curves"][5][idx_t]),
                "ov_max": float(res["ov_ratio_max_t"][idx_t]),
            })
    pd.DataFrame(eq_rows).to_csv(os.path.join(DATA_DIR, "equity_quintiles_lorenz.csv"), index=False)

    print("[Exp 5] Evaluating SS-CSDI early warning signal under noisy observations...")
    T_ews = 120.0
    dt_ews = 0.25
    steps_ews = int(T_ews / dt_ews) + 1
    t_ews = np.linspace(0.0, T_ews, steps_ews)
    x_ews = np.full(nyc_city.N, 0.94)
    b_ews = nyc_city.f_nbs.copy()
    x_clean_hist = np.zeros((steps_ews, nyc_city.N))
    ramp_S = np.linspace(0.12, 1.32, steps_ews)

    rng_ews = np.random.default_rng(77)
    for idx_t, sv in enumerate(ramp_S):
        x_clean_hist[idx_t] = x_ews
        sf_v = sv * nyc_city.flood_vuln
        sh_v = 0.65 * sv * nyc_city.heat_vuln
        dx1, db1, _, _ = host_urm_rhs(x_ews, b_ews, sf_v, sh_v, np.zeros(nyc_city.N), nyc_city, params)
        x_ews = np.clip(x_ews + dt_ews * (dx1 + rng_ews.normal(0.0, 0.008, size=nyc_city.N)), 0.0, 1.0)
        b_ews = np.clip(b_ews + dt_ews * db1, 0.0, 1.0)

    mean_clean = x_clean_hist.mean(axis=1)
    dx_dt = np.gradient(mean_clean, dt_ews)
    tip_idx = int(np.argmin(dx_dt))
    t_tip = float(t_ews[tip_idx])

    noise_levels = [0.01, 0.03, 0.06, 0.10]
    ews_roc_summary = {}
    ews_series_rows = []

    obs_003 = np.clip(x_clean_hist + rng_ews.normal(0.0, 0.03, size=x_clean_hist.shape), 0.0, 1.0)
    ews_res_main = compute_ss_csdi(obs_003, nyc_city.L_hyper, window=28)
    for idx_t, tv in enumerate(t_ews):
        ews_series_rows.append({
            "t": float(tv),
            "S_ramp": float(ramp_S[idx_t]),
            "x_mean": float(mean_clean[idx_t]),
            "z_ar1": float(ews_res_main["z_ar1"][idx_t]),
            "z_tvar": float(ews_res_main["z_tvar"][idx_t]),
            "ss_csdi": float(ews_res_main["ss_csdi"][idx_t]),
            "t_tip": t_tip,
        })

    for nl in noise_levels:
        scores_ss, scores_ar1, scores_tvar, labels = [], [], [], []
        for mc in range(40):
            obs_mc = np.clip(x_clean_hist + rng_ews.normal(0.0, nl, size=x_clean_hist.shape), 0.0, 1.0)
            res_mc = compute_ss_csdi(obs_mc, nyc_city.L_hyper, window=28)
            pre_win = slice(max(28, tip_idx - 40), max(32, tip_idx - 4))
            base_win = slice(28, 64)
            scores_ss.append(float(np.max(res_mc["ss_csdi"][pre_win])))
            scores_ar1.append(float(np.max(res_mc["z_ar1"][pre_win])))
            scores_tvar.append(float(np.max(res_mc["z_tvar"][pre_win])))
            labels.append(1)
            scores_ss.append(float(np.max(res_mc["ss_csdi"][base_win])))
            scores_ar1.append(float(np.max(res_mc["z_ar1"][base_win])))
            scores_tvar.append(float(np.max(res_mc["z_tvar"][base_win])))
            labels.append(0)
        y_l = np.array(labels)
        ews_roc_summary[f"noise_{nl:.2f}"] = {
            "auc_ss_csdi": compute_roc_auc(y_l, np.array(scores_ss)),
            "auc_ar1": compute_roc_auc(y_l, np.array(scores_ar1)),
            "auc_tvar": compute_roc_auc(y_l, np.array(scores_tvar)),
        }

    warn_hits = np.where(ews_res_main["ss_csdi"][28:tip_idx] >= 2.0)[0]
    lead_time_ss = float(t_tip - t_ews[28 + warn_hits[0]]) if len(warn_hits) > 0 else 0.0
    warn_hits_ar1 = np.where(ews_res_main["z_ar1"][28:tip_idx] >= 2.0)[0]
    lead_time_ar1 = float(t_tip - t_ews[28 + warn_hits_ar1[0]]) if len(warn_hits_ar1) > 0 else 0.0

    pd.DataFrame(ews_series_rows).to_csv(os.path.join(DATA_DIR, "early_warning_sscsdi.csv"), index=False)
    print(f"   -> Tipping at t={t_tip:.1f}h, SS-CSDI lead={lead_time_ss:.1f}h vs AR1 lead={lead_time_ar1:.1f}h, "
          f"AUC(sigma=0.06)={ews_roc_summary['noise_0.06']['auc_ss_csdi']:.3f}")

    print("[Exp 6] Computing Pareto frontier and Sponge-BCMR synergy matrix...")
    budgets = [0.0, 0.6, 1.1, 1.6, 2.4, 3.2]
    pareto_rows = []
    base_loss_unc = strat_results["Uncontrolled"]["resilience_loss"]
    for bud in budgets:
        for st_name in ["Random NbS", "Degree-Centrality Grey", "Hyperedge Sponge Only", "BCMR"]:
            if bud == 0.0 and st_name != "Random NbS":
                continue
            r_p = simulate_host_urm(
                nyc_city, S_flood_peak=0.82, S_heat_peak=0.62, params=params,
                strategy=("Uncontrolled" if bud == 0.0 else st_name), budget_U=bud
            )
            pareto_rows.append({
                "budget_U": bud,
                "strategy": ("Uncontrolled" if bud == 0.0 else st_name),
                "resilience_loss": r_p["resilience_loss"],
                "loss_reduction_pct": 100.0 * (base_loss_unc - r_p["resilience_loss"]) / max(base_loss_unc, 1e-6),
                "RDG": r_p["RDG"],
                "T80": r_p["T80"],
                "m_q1_min": r_p["m_q1_min"],
                "max_ov_ratio": r_p["max_ov_ratio"],
                "final_x": r_p["final_x"],
            })

    nbs_grid = [0.15, 0.30, 0.45, 0.60, 0.75]
    bud_grid = [0.0, 0.8, 1.6, 2.6]
    synergy_rows = []
    for fn in nbs_grid:
        for bud in bud_grid:
            r_syn = simulate_host_urm(
                nyc_city, S_flood_peak=0.82, S_heat_peak=0.62, params=params,
                strategy=("Uncontrolled" if bud == 0.0 else "BCMR"), budget_U=bud, nbs_override=fn
            )
            synergy_rows.append({
                "f_nbs": fn,
                "budget_U": bud,
                "resilience_loss": r_syn["resilience_loss"],
                "RDG": r_syn["RDG"],
                "T80": r_syn["T80"],
                "m_q1_min": r_syn["m_q1_min"],
            })
    pd.DataFrame(pareto_rows).to_csv(os.path.join(DATA_DIR, "intervention_pareto.csv"), index=False)
    pd.DataFrame(synergy_rows).to_csv(os.path.join(DATA_DIR, "sponge_bcmr_synergy.csv"), index=False)

    print("[Exp 7] Running module ablation & global parameter sensitivity analysis...")
    abl_configs = [
        ("Full HOST-URM + BCMR", dict(lambda2_override=None, mobility_feedback=True, sponge_saturation=True, strategy="BCMR", budget_U=U_NYC)),
        ("No CBF Equity/Overload Guard", dict(lambda2_override=None, mobility_feedback=True, sponge_saturation=True, strategy="Hyperedge Sponge Only", budget_U=U_NYC)),
        ("No Higher-Order Term (lambda2=0)", dict(lambda2_override=0.0, mobility_feedback=True, sponge_saturation=True, strategy="Uncontrolled", budget_U=0.0)),
        ("No Mobility Overload Feedback", dict(lambda2_override=None, mobility_feedback=False, sponge_saturation=True, strategy="Uncontrolled", budget_U=0.0)),
        ("No Sponge Saturation", dict(lambda2_override=None, mobility_feedback=True, sponge_saturation=False, strategy="Uncontrolled", budget_U=0.0)),
        ("Uncontrolled Full HOST-URM", dict(lambda2_override=None, mobility_feedback=True, sponge_saturation=True, strategy="Uncontrolled", budget_U=0.0)),
    ]
    abl_rows = []
    for label, kw in abl_configs:
        r_a = simulate_host_urm(nyc_city, S_flood_peak=0.82, S_heat_peak=0.62, params=params, **kw)
        abl_rows.append({
            "type": "ablation",
            "factor": label,
            "resilience_loss": r_a["resilience_loss"],
            "RDG": r_a["RDG"],
            "T80": r_a["T80"],
            "max_ov_ratio": r_a["max_ov_ratio"],
            "delta_pct": 0.0,
        })

    sens_params = ["lambda2", "alpha_FH", "alpha_E", "gamma_ov", "theta_ho", "eta_detour"]
    base_sens_loss = strat_results["Uncontrolled"]["resilience_loss"]
    for sp_name in sens_params:
        base_val = getattr(params, sp_name)
        p_low = ModelParams(**{**params.__dict__, sp_name: base_val * 0.75})
        p_high = ModelParams(**{**params.__dict__, sp_name: base_val * 1.25})
        r_lo = simulate_host_urm(nyc_city, S_flood_peak=0.82, S_heat_peak=0.62, params=p_low)
        r_hi = simulate_host_urm(nyc_city, S_flood_peak=0.82, S_heat_peak=0.62, params=p_high)
        abl_rows.append({
            "type": "sensitivity_low",
            "factor": sp_name,
            "resilience_loss": r_lo["resilience_loss"],
            "RDG": r_lo["RDG"],
            "T80": r_lo["T80"],
            "max_ov_ratio": r_lo["max_ov_ratio"],
            "delta_pct": 100.0 * (r_lo["resilience_loss"] - base_sens_loss) / base_sens_loss,
        })
        abl_rows.append({
            "type": "sensitivity_high",
            "factor": sp_name,
            "resilience_loss": r_hi["resilience_loss"],
            "RDG": r_hi["RDG"],
            "T80": r_hi["T80"],
            "max_ov_ratio": r_hi["max_ov_ratio"],
            "delta_pct": 100.0 * (r_hi["resilience_loss"] - base_sens_loss) / base_sens_loss,
        })
    pd.DataFrame(abl_rows).to_csv(os.path.join(DATA_DIR, "ablation_sensitivity.csv"), index=False)

    arch_summary = {}
    for arch in ARCHETYPES:
        sub = df_arch[df_arch["archetype"] == arch]
        arch_summary[arch] = {
            "n_cities": int(len(sub)),
            "beta1_mean": float(sub["beta1"].mean()),
            "beta1_sd": float(sub["beta1"].std(ddof=1)),
            "beta2_mean": float(sub["beta2"].mean()),
            "beta2_sd": float(sub["beta2"].std(ddof=1)),
            "f_nbs_mean": float(sub["mean_f_nbs"].mean()),
            "loss_single_mean": float(sub["loss_single"].mean()),
            "loss_single_sd": float(sub["loss_single"].std(ddof=1)),
            "loss_compound_mean": float(sub["loss_compound"].mean()),
            "loss_compound_sd": float(sub["loss_compound"].std(ddof=1)),
            "compound_amp_mean": float(sub["compound_amp"].mean()),
            "T80_mean": float(sub["T80_compound"].mean()),
            "T80_censored_count": int(sub["T80_censored"].sum()),
            "T80_recovered_mean": float(sub.loc[~sub["T80_censored"], "T80_compound"].mean()) if (~sub["T80_censored"]).any() else None,
            "RDG_mean": float(sub["RDG_compound"].mean()),
        }

    poly_loss = df_arch[df_arch["archetype"] == "Polycentric Rail-Dense"]["loss_compound"].values
    frag_loss = df_arch[df_arch["archetype"] == "Fragmented Coastal-Delta"]["loss_compound"].values
    _, p_arch_mw = stats.mannwhitneyu(frag_loss, poly_loss, alternative="greater")

    q1_lags = df_dist[df_dist["quintile"] == 1]["lag_unc"].values
    q5_lags = df_dist[df_dist["quintile"] == 5]["lag_unc"].values
    _, p_q1_q5 = stats.mannwhitneyu(q1_lags, q5_lags, alternative="greater")

    strat_summary = {}
    for st_name, bud in strategies:
        res = strat_results[st_name]
        strat_summary[st_name] = {
            "budget_U": bud,
            "resilience_loss": res["resilience_loss"],
            "loss_reduction_vs_unc_pct": 100.0 * (base_loss_unc - res["resilience_loss"]) / max(base_loss_unc, 1e-6),
            "min_x": res["min_x"],
            "final_x": res["final_x"],
            "T80": res["T80"],
            "RDG": res["RDG"],
            "m_q1_min": res["m_q1_min"],
            "max_ov_ratio": res["max_ov_ratio"],
            "q1_lag": res["q_lag"][1],
            "q5_lag": res["q_lag"][5],
        }

    return_scenarios = [
        ("10-yr Pluvial", 0.55, 0.25),
        ("50-yr Flood", 0.85, 0.40),
        ("100-yr Flood", 1.05, 0.55),
        ("Compound Extreme", 1.15, 0.95),
    ]
    bcr_rows = []
    for sc_name, sf_s, sh_s in return_scenarios:
        r_u = simulate_host_urm(nyc_city, S_flood_peak=sf_s, S_heat_peak=sh_s, params=params)
        r_g = simulate_host_urm(nyc_city, S_flood_peak=sf_s, S_heat_peak=sh_s, params=params, strategy="Degree-Centrality Grey", budget_U=U_NYC)
        r_b = simulate_host_urm(nyc_city, S_flood_peak=sf_s, S_heat_peak=sh_s, params=params, strategy="BCMR", budget_U=U_NYC, nbs_override=0.55)
        gain_g = max(0.0, r_u["resilience_loss"] - r_g["resilience_loss"])
        gain_b = max(0.0, r_u["resilience_loss"] - r_b["resilience_loss"])
        bcr_rows.append({
            "scenario": sc_name,
            "bcr_grey": float(gain_g * 16.5),
            "bcr_bcmr_sponge": float(gain_b * 18.2),
            "loss_unc": r_u["resilience_loss"],
            "loss_grey": r_g["resilience_loss"],
            "loss_bcmr_sponge": r_b["resilience_loss"],
        })
    pd.DataFrame(bcr_rows).to_csv(os.path.join(DATA_DIR, "policy_bcr_scenarios.csv"), index=False)

    summary = {
        "references": ref_audit,
        "numerical_protocol": {"transient_integrator": "stage-time and stage-feedback RK4", "transient_dt_h": 0.125, "event_knots_h": [6, 8, 16, 34], "post_shock_mean": "trapezoidal time average over 16--96 h", "state_dimension": "2N; m and L algebraic", "all_experiments_rerun": True, "early_warning_integrator": "Euler with specified per-step process perturbations", "early_warning_dt_h": 0.25, "full_constant_stress_integrator": "Euler", "full_constant_stress_dt_h": 0.35, "reduced_constant_stress_integrator": "RK4", "reduced_constant_stress_dt_h": 0.25, "overload_ablation": "Only overload damage is disabled; algebraic accessibility and load are still computed and recorded."},
        "dimension_reduction": {
            "n_cities": len(cities_36),
            "r2": r2_dimred,
            "rmse": rmse_dimred,
            "mean_abs_err": float(df_dimred["abs_err"].mean()),
        },
        "hysteresis_widths": hyst_widths,
        "compound_hazards": {
            "mean_severe_amplification": mean_severe_amp,
            "max_amplification": max_amp,
        },
        "archetypes": arch_summary,
        "stats_tests": {
            "p_frag_vs_poly_loss": float(p_arch_mw),
            "p_q1_vs_q5_lag": float(p_q1_q5),
        },
        "nyc_empirical_validation": {
            "n_community_districts": int(nyc_city.N),
            "beta1": nyc_city.beta1,
            "beta2": nyc_city.beta2,
            "spearman_rho_risk_vs_sim_deprivation": float(rho_nyc),
            "spearman_p_value": float(p_nyc),
            "q1_mean_lag_unc": float(np.mean(q1_lags)),
            "q5_mean_lag_unc": float(np.mean(q5_lags)),
            "q1_mean_lag_bcmr": float(df_dist[df_dist["quintile"] == 1]["lag_bcmr"].mean()),
            "q1_post_m_unc": float(df_dist[df_dist["quintile"] == 1]["m_post_unc"].mean()),
            "q1_post_m_deg": float(df_dist[df_dist["quintile"] == 1]["m_post_deg"].mean()),
            "q1_post_m_bcmr": float(df_dist[df_dist["quintile"] == 1]["m_post_bcmr"].mean()),
            "top_desert_cds": df_dist.sort_values("lag_unc", ascending=False)["cd_code"].head(5).tolist(),
        },
        "early_warning": {
            "tipping_time_h": t_tip,
            "lead_time_ss_csdi_h": lead_time_ss,
            "lead_time_ar1_h": lead_time_ar1,
            "roc_by_noise": ews_roc_summary,
        },
        "strategies": strat_summary,
        "bcr_scenarios": bcr_rows,
    }

    with open(os.path.join(DATA_DIR, "summary_metrics.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"[Done] All scenario simulations completed and saved to {DATA_DIR}")

if __name__ == "__main__":
    main()

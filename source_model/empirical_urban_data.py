

from __future__ import annotations
import os
import sys
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

from host_urm_core import (
    UrbanHypergraph,
    compute_spectral_invariants,
    _build_hypergraph_laplacian,
)

GLOBAL_36_CITIES: List[Tuple[str, str, str, float, float, float, float, float, float]] = [
    
    ("Tokyo", "Japan", "Polycentric Rail-Dense", 0.48, 0.24, 0.58, 0.55, 5.45, 1.48),
    ("Osaka-Kobe", "Japan", "Polycentric Rail-Dense", 0.44, 0.22, 0.62, 0.58, 5.10, 1.55),
    ("Seoul", "South Korea", "Polycentric Rail-Dense", 0.52, 0.28, 0.54, 0.52, 5.25, 1.42),
    ("Shanghai", "China", "Polycentric Rail-Dense", 0.45, 0.31, 0.66, 0.62, 5.05, 1.68),
    ("Shenzhen", "China", "Polycentric Rail-Dense", 0.49, 0.41, 0.60, 0.72, 4.95, 1.45),
    ("Singapore", "Singapore", "Polycentric Rail-Dense", 0.58, 0.47, 0.52, 0.78, 5.30, 1.32),
    ("Hong Kong", "China", "Polycentric Rail-Dense", 0.67, 0.42, 0.59, 0.70, 5.40, 1.52),
    ("Zurich", "Switzerland", "Polycentric Rail-Dense", 0.41, 0.36, 0.42, 0.35, 4.75, 1.28),
    ("Amsterdam", "Netherlands", "Polycentric Rail-Dense", 0.38, 0.34, 0.64, 0.34, 4.85, 1.62),

    ("Paris", "France", "Monocentric Radial", 0.49, 0.21, 0.52, 0.50, 4.55, 2.75),
    ("London", "UK", "Monocentric Radial", 0.40, 0.24, 0.56, 0.42, 4.45, 2.55),
    ("Madrid", "Spain", "Monocentric Radial", 0.38, 0.19, 0.40, 0.68, 4.25, 2.65),
    ("Berlin", "Germany", "Monocentric Radial", 0.36, 0.29, 0.44, 0.44, 4.35, 2.38),
    ("Vienna", "Austria", "Monocentric Radial", 0.42, 0.32, 0.45, 0.46, 4.40, 2.30),
    ("Milan", "Italy", "Monocentric Radial", 0.37, 0.18, 0.48, 0.60, 4.15, 2.78),
    ("Beijing", "China", "Monocentric Radial", 0.46, 0.25, 0.49, 0.62, 4.60, 2.88),
    ("Moscow", "Russia", "Monocentric Radial", 0.56, 0.27, 0.42, 0.36, 4.50, 2.95),
    ("Mexico City", "Mexico", "Monocentric Radial", 0.44, 0.16, 0.63, 0.56, 3.95, 3.12),

    ("New York City", "USA", "Fragmented Coastal-Delta", 0.35, 0.22, 0.78, 0.62, 4.25, 3.88),
    ("Guangzhou", "China", "Fragmented Coastal-Delta", 0.46, 0.36, 0.74, 0.76, 4.40, 3.45),
    ("Jakarta", "Indonesia", "Fragmented Coastal-Delta", 0.18, 0.11, 0.88, 0.84, 3.45, 4.35),
    ("Bangkok", "Thailand", "Fragmented Coastal-Delta", 0.22, 0.14, 0.86, 0.86, 3.55, 4.22),
    ("Rotterdam", "Netherlands", "Fragmented Coastal-Delta", 0.33, 0.28, 0.72, 0.38, 4.10, 3.35),
    ("Ho Chi Minh City", "Vietnam", "Fragmented Coastal-Delta", 0.16, 0.13, 0.85, 0.84, 3.35, 4.15),
    ("New Orleans", "USA", "Fragmented Coastal-Delta", 0.08, 0.20, 0.90, 0.78, 3.25, 4.10),
    ("Miami", "USA", "Fragmented Coastal-Delta", 0.09, 0.18, 0.84, 0.82, 3.40, 3.95),
    ("Boston", "USA", "Fragmented Coastal-Delta", 0.28, 0.25, 0.70, 0.52, 4.05, 3.50),

    ("Houston", "USA", "Sprawling Auto-Grid", 0.02, 0.17, 0.76, 0.82, 2.95, 3.35),
    ("Los Angeles", "USA", "Sprawling Auto-Grid", 0.05, 0.14, 0.54, 0.74, 3.15, 3.10),
    ("Phoenix", "USA", "Sprawling Auto-Grid", 0.03, 0.11, 0.42, 0.96, 2.85, 3.25),
    ("Dallas", "USA", "Sprawling Auto-Grid", 0.02, 0.16, 0.56, 0.82, 2.90, 3.18),
    ("Atlanta", "USA", "Sprawling Auto-Grid", 0.04, 0.28, 0.52, 0.72, 3.10, 2.75),
    ("Charlotte", "USA", "Sprawling Auto-Grid", 0.03, 0.26, 0.49, 0.68, 3.05, 2.72),
    ("Las Vegas", "USA", "Sprawling Auto-Grid", 0.03, 0.10, 0.40, 0.94, 2.80, 3.20),
    ("Brisbane", "Australia", "Sprawling Auto-Grid", 0.11, 0.30, 0.64, 0.70, 3.35, 2.68),
    ("Perth", "Australia", "Sprawling Auto-Grid", 0.10, 0.25, 0.45, 0.72, 3.25, 2.62),
]

NYC_59_CDS: List[Tuple[str, str, str, float, float, float, int, float, int, float]] = [
    
    ("MN01", "Manhattan", "Financial District / Tribeca", -74.009, 40.713, 78.0, 168000, 0.14, 1, 0.86),
    ("MN02", "Manhattan", "Greenwich Village / SoHo", -74.000, 40.730, 92.0, 152000, 0.16, 1, 0.58),
    ("MN03", "Manhattan", "Lower East Side / Chinatown", -73.986, 40.718, 163.0, 48000, 0.15, 4, 0.88),
    ("MN04", "Manhattan", "Chelsea / Hell's Kitchen", -73.998, 40.754, 131.0, 128000, 0.12, 2, 0.64),
    ("MN05", "Manhattan", "Midtown", -73.983, 40.755, 63.0, 146000, 0.11, 2, 0.52),
    ("MN06", "Manhattan", "Murray Hill / Stuyvesant", -73.976, 40.742, 155.0, 134000, 0.15, 2, 0.74),
    ("MN07", "Manhattan", "Upper West Side", -73.975, 40.785, 222.0, 142000, 0.27, 2, 0.48),
    ("MN08", "Manhattan", "Upper East Side", -73.956, 40.774, 228.0, 158000, 0.22, 1, 0.55),
    ("MN09", "Manhattan", "Manhattanville / West Harlem", -73.954, 40.816, 110.0, 56000, 0.24, 3, 0.60),
    ("MN10", "Manhattan", "Central Harlem", -73.946, 40.812, 130.0, 52000, 0.19, 4, 0.68),
    ("MN11", "Manhattan", "East Harlem", -73.940, 40.796, 125.0, 39000, 0.18, 5, 0.84),
    ("MN12", "Manhattan", "Washington Heights / Inwood", -73.932, 40.852, 198.0, 58000, 0.26, 3, 0.62),

    ("BX01", "Bronx", "Mott Haven / Melrose", -73.914, 40.814, 102.0, 31000, 0.12, 5, 0.85),
    ("BX02", "Bronx", "Hunts Point / Longwood", -73.891, 40.816, 58.0, 32000, 0.11, 5, 0.91),
    ("BX03", "Bronx", "Morrisania / Crotona", -73.902, 40.833, 94.0, 33000, 0.15, 5, 0.72),
    ("BX04", "Bronx", "Highbridge / Concourse", -73.922, 40.837, 150.0, 36000, 0.16, 5, 0.76),
    ("BX05", "Bronx", "Fordham / University Heights", -73.905, 40.857, 138.0, 35000, 0.14, 5, 0.70),
    ("BX06", "Bronx", "Belmont / East Tremont", -73.888, 40.850, 89.0, 34000, 0.17, 5, 0.74),
    ("BX07", "Bronx", "Kingsbridge / Bedford Park", -73.890, 40.870, 146.0, 44000, 0.19, 4, 0.66),
    ("BX08", "Bronx", "Riverdale / Fieldston", -73.906, 40.892, 108.0, 76000, 0.36, 2, 0.56),
    ("BX09", "Bronx", "Soundview / Parkchester", -73.860, 40.827, 188.0, 43000, 0.18, 4, 0.88),
    ("BX10", "Bronx", "Throgs Neck / Co-op City", -73.825, 40.840, 126.0, 68000, 0.25, 3, 0.86),
    ("BX11", "Bronx", "Morris Park / Pelham Pkwy", -73.854, 40.856, 122.0, 61000, 0.23, 3, 0.64),
    ("BX12", "Bronx", "Williamsbridge / Baychester", -73.848, 40.884, 163.0, 56000, 0.24, 4, 0.68),

    ("BK01", "Brooklyn", "Williamsburg / Greenpoint", -73.952, 40.718, 204.0, 98000, 0.14, 3, 0.82),
    ("BK02", "Brooklyn", "Downtown Brooklyn / Fort Greene", -73.982, 40.692, 145.0, 118000, 0.20, 2, 0.62),
    ("BK03", "Brooklyn", "Bedford-Stuyvesant", -73.942, 40.686, 173.0, 64000, 0.15, 4, 0.64),
    ("BK04", "Brooklyn", "Bushwick", -73.919, 40.695, 122.0, 58000, 0.13, 5, 0.72),
    ("BK05", "Brooklyn", "East New York / Starrett City", -73.880, 40.666, 200.0, 44000, 0.14, 5, 0.89),
    ("BK06", "Brooklyn", "Park Slope / Red Hook", -73.996, 40.674, 116.0, 138000, 0.22, 2, 0.86),
    ("BK07", "Brooklyn", "Sunset Park / Windsor Terrace", -74.006, 40.648, 138.0, 62000, 0.16, 4, 0.78),
    ("BK08", "Brooklyn", "Crown Heights North", -73.948, 40.671, 108.0, 68000, 0.17, 4, 0.60),
    ("BK09", "Brooklyn", "Crown Heights South / Lefferts", -73.949, 40.659, 104.0, 65000, 0.19, 4, 0.62),
    ("BK10", "Brooklyn", "Bay Ridge / Dyker Heights", -74.022, 40.625, 136.0, 82000, 0.23, 2, 0.68),
    ("BK11", "Brooklyn", "Bensonhurst / Bath Beach", -73.994, 40.608, 198.0, 64000, 0.15, 3, 0.74),
    ("BK12", "Brooklyn", "Borough Park / Kensington", -73.988, 40.634, 198.0, 56000, 0.13, 3, 0.72),
    ("BK13", "Brooklyn", "Coney Island / Brighton Beach", -73.979, 40.578, 112.0, 46000, 0.17, 4, 0.96),
    ("BK14", "Brooklyn", "Flatbush / Midwood", -73.961, 40.633, 164.0, 63000, 0.18, 4, 0.75),
    ("BK15", "Brooklyn", "Sheepshead Bay / Gerritsen", -73.944, 40.594, 168.0, 72000, 0.20, 3, 0.88),
    ("BK16", "Brooklyn", "Brownsville / Ocean Hill", -73.911, 40.663, 99.0, 35000, 0.12, 5, 0.78),
    ("BK17", "Brooklyn", "East Flatbush", -73.928, 40.646, 146.0, 59000, 0.14, 4, 0.76),
    ("BK18", "Brooklyn", "Canarsie / Flatlands", -73.906, 40.632, 212.0, 71000, 0.21, 3, 0.92),

    ("QN01", "Queens", "Astoria / Long Island City", -73.923, 40.768, 196.0, 84000, 0.15, 3, 0.79),
    ("QN02", "Queens", "Sunnyside / Woodside", -73.918, 40.744, 138.0, 78000, 0.13, 3, 0.82),
    ("QN03", "Queens", "Jackson Heights / E. Elmhurst", -73.882, 40.757, 179.0, 65000, 0.14, 4, 0.85),
    ("QN04", "Queens", "Elmhurst / Corona", -73.872, 40.741, 181.0, 61000, 0.13, 4, 0.89),
    ("QN05", "Queens", "Ridgewood / Maspeth", -73.894, 40.713, 178.0, 79000, 0.18, 3, 0.74),
    ("QN06", "Queens", "Forest Hills / Rego Park", -73.848, 40.722, 121.0, 88000, 0.23, 2, 0.68),
    ("QN07", "Queens", "Flushing / Whitestone", -73.816, 40.766, 256.0, 62000, 0.22, 3, 0.86),
    ("QN08", "Queens", "Fresh Meadows / Briarwood", -73.792, 40.724, 165.0, 78000, 0.26, 3, 0.65),
    ("QN09", "Queens", "Woodhaven / Richmond Hill", -73.842, 40.695, 151.0, 74000, 0.21, 3, 0.78),
    ("QN10", "Queens", "Ozone Park / Howard Beach", -73.843, 40.668, 132.0, 76000, 0.19, 3, 0.93),
    ("QN11", "Queens", "Bayside / Little Neck", -73.765, 40.762, 121.0, 96000, 0.34, 1, 0.64),
    ("QN12", "Queens", "Jamaica / St. Albans", -73.791, 40.691, 256.0, 64000, 0.20, 4, 0.86),
    ("QN13", "Queens", "Queens Village / Rosedale", -73.748, 40.682, 199.0, 88000, 0.25, 3, 0.82),
    ("QN14", "Queens", "The Rockaways / Broad Channel", -73.812, 40.583, 124.0, 52000, 0.18, 4, 1.02),

    ("SI01", "Staten Island", "St. George / Port Richmond", -74.095, 40.634, 189.0, 72000, 0.31, 3, 0.84),
    ("SI02", "Staten Island", "Mid-Island / New Dorp", -74.128, 40.586, 140.0, 94000, 0.38, 2, 0.76),
    ("SI03", "Staten Island", "Tottenville / South Shore", -74.198, 40.532, 166.0, 108000, 0.42, 1, 0.79),
]

def build_36_empirical_cities() -> Tuple[List[UrbanHypergraph], pd.DataFrame]:
    pass
    cities: List[UrbanHypergraph] = []
    meta_rows = []
    N = 60

    for idx, (cname, country, arch, transit, green, fl_exp, heat_cdd, tk, tq) in enumerate(GLOBAL_36_CITIES):
        rng = np.random.default_rng(500 + idx * 17)
        if arch == "Polycentric Rail-Dense":
            centers = np.array([[-0.45, -0.32], [0.45, 0.34], [-0.25, 0.45], [0.38, -0.38]])
            idx_c = rng.integers(0, len(centers), size=N)
            coords = np.clip(centers[idx_c] + rng.normal(0.0, 0.21, size=(N, 2)), -1.0, 1.0)
            r = np.linalg.norm(coords, axis=1)
            inc_score = 0.65 - 0.28 * r + 0.18 * rng.normal(size=N)
        elif arch == "Monocentric Radial":
            ang = rng.uniform(0, 2 * np.pi, size=N)
            rad = np.clip(rng.beta(1.5, 2.2, size=N) * 1.04, 0.03, 1.0)
            coords = np.column_stack([rad * np.cos(ang), rad * np.sin(ang)])
            r = rad
            inc_score = 0.82 - 0.62 * r + 0.14 * rng.normal(size=N)
        elif arch == "Fragmented Coastal-Delta":
            side = rng.choice([-1.0, 1.0], size=N, p=[0.48, 0.52])
            coords = np.column_stack([side * rng.uniform(0.14, 0.92, size=N), rng.uniform(-0.92, 0.92, size=N)])
            r = np.linalg.norm(coords, axis=1)
            inc_score = 0.72 - 0.55 * r + 0.20 * (coords[:, 1] > 0) + 0.14 * rng.normal(size=N)
        else:  
            gn = int(np.ceil(np.sqrt(N)))
            xs = np.linspace(-0.9, 0.9, gn)
            gx, gy = np.meshgrid(xs, xs)
            pts = np.column_stack([gx.ravel(), gy.ravel()])[:N]
            coords = np.clip(pts + rng.normal(0.0, 0.06, size=(N, 2)), -1.0, 1.0)
            r = np.linalg.norm(coords, axis=1)
            inc_score = 0.60 - 0.40 * r + 0.18 * rng.normal(size=N)

        ranks = np.argsort(np.argsort(inc_score))
        quintile = np.clip((ranks * 5) // N + 1, 1, 5).astype(int)

        f_nbs = np.clip(green * 1.38 + 0.06 * (quintile - 3) + 0.04 * rng.normal(size=N), 0.06, 0.82)
        flood_vuln = np.clip(fl_exp * (0.75 + 0.35 * (1.0 - f_nbs) + 0.12 * rng.normal(size=N)), 0.18, 1.12)
        heat_vuln = np.clip(heat_cdd * (0.78 + 0.32 * (1.0 - f_nbs) + 0.10 * rng.normal(size=N)), 0.18, 1.10)

        diff = coords[:, None, :] - coords[None, :, :]
        dist_mat = np.sqrt(np.sum(diff ** 2, axis=2)) + 1e-6
        np.fill_diagonal(dist_mat, 0.0)

        A = np.zeros((N, N), dtype=float)
        for i in range(N):
            order = np.argsort(dist_mat[i])
            nn = 6 if arch == "Polycentric Rail-Dense" else (4 if arch != "Sprawling Auto-Grid" else 4)
            for j in order[1 : nn + 1]:
                w = float(np.exp(-1.1 * dist_mat[i, j]))
                A[i, j] = A[j, i] = w

        if arch == "Polycentric Rail-Dense":
            for i in range(0, N, 5):
                j = (i + 17) % N
                if i != j:
                    A[i, j] = A[j, i] = 0.85 + 0.3 * transit
        elif arch == "Monocentric Radial":
            core = np.argsort(np.linalg.norm(coords, axis=1))[:8]
            for c in core:
                for j in rng.choice(N, size=4, replace=False):
                    if c != j:
                        A[c, j] = A[j, c] = 0.80
        elif arch == "Fragmented Coastal-Delta":
            left = np.where(coords[:, 0] < 0)[0]
            right = np.where(coords[:, 0] >= 0)[0]
            for b_i in range(min(4, len(left), len(right))):
                li = left[np.argmin(np.abs(coords[left, 1] - (-0.6 + 0.4 * b_i)))]
                rj = right[np.argmin(np.abs(coords[right, 1] - (-0.6 + 0.4 * b_i)))]
                A[li, rj] = A[rj, li] = 0.95

        mk = np.mean(A.sum(axis=1))
        if mk > 1e-9:
            A *= (tk / mk)

        hyper_list = []
        for i in range(N):
            nbrs = np.where(A[i] > 0)[0]
            if len(nbrs) < 2:
                continue
            added = 0
            for a1 in range(len(nbrs)):
                for a2 in range(a1 + 1, len(nbrs)):
                    j, k_n = int(nbrs[a1]), int(nbrs[a2])
                    sp = float(np.exp(-0.7 * dist_mat[j, k_n]))
                    mb = 1.0
                    if arch == "Monocentric Radial":
                        mb = 1.0 + 1.2 * np.exp(-2.2 * np.linalg.norm(coords[i]))
                    elif arch == "Fragmented Coastal-Delta":
                        mb = 1.0 + 1.4 * np.exp(-((np.abs(coords[i, 0]) - 0.20) ** 2) / 0.10)
                    elif arch == "Sprawling Auto-Grid":
                        mb = 1.0 + 0.45 * (1.0 - f_nbs[i])
                    hyper_list.append([float(i), float(j), float(k_n), sp * mb])
                    added += 1
                    if added >= 6:
                        break
                if added >= 6:
                    break

        hyperedges = np.array(hyper_list, dtype=float)
        q_raw = np.zeros(N, dtype=float)
        np.add.at(q_raw, hyperedges[:, 0].astype(int), hyperedges[:, 3])
        if np.mean(q_raw) > 1e-9:
            hyperedges[:, 3] *= (tq / float(np.mean(q_raw)))

        k, q, beta1, beta2 = compute_spectral_invariants(A, hyperedges, N)
        r_c = np.linalg.norm(coords, axis=1)
        P = 0.65 + 0.65 * np.exp(-1.5 * r_c ** 2) + 0.15 * rng.uniform(size=N)
        P /= np.mean(P)
        W_serv = np.exp(-1.3 * r_c ** 2) * (0.62 + 0.15 * quintile)
        W_serv /= np.mean(W_serv)
        C_cap = (1.05 + 0.85 * transit) * (0.68 + 0.10 * quintile + 0.22 * (k / max(np.mean(k), 1e-6)))
        L_h = _build_hypergraph_laplacian(A, hyperedges, N)
        r_scale = 0.76 + 0.08 * quintile

        city_obj = UrbanHypergraph(
            name=cname,
            archetype=arch,
            N=N,
            coords=coords,
            A=A,
            hyperedges=hyperedges,
            hyper_deg=q,
            deg=k,
            beta1=beta1,
            beta2=beta2,
            P=P,
            W_serv=W_serv,
            C_cap=C_cap,
            f_nbs=f_nbs,
            quintile=quintile,
            flood_vuln=flood_vuln,
            heat_vuln=heat_vuln,
            dist_mat=dist_mat,
            L_hyper=L_h,
            r_scale=r_scale,
        )
        cities.append(city_obj)
        meta_rows.append({
            "city_name": cname,
            "country": country,
            "archetype": arch,
            "transit_modal_share": transit,
            "green_blue_share": green,
            "empirical_flood_exposure": fl_exp,
            "empirical_heat_cdd_norm": heat_cdd,
            "beta1": beta1,
            "beta2": beta2,
            "mean_f_nbs": float(np.mean(f_nbs)),
        })

    return cities, pd.DataFrame(meta_rows)

def build_nyc_59cd_hypergraph() -> Tuple[UrbanHypergraph, pd.DataFrame]:
    pass
    N = len(NYC_59_CDS)
    assert N == 59, f"Expected 59 NYC CDs, got {N}"

    codes = [r[0] for r in NYC_59_CDS]
    code_to_idx = {c: i for i, c in enumerate(codes)}
    boroughs = np.array([r[1] for r in NYC_59_CDS])
    neighborhoods = [r[2] for r in NYC_59_CDS]
    lons = np.array([r[3] for r in NYC_59_CDS], dtype=float)
    lats = np.array([r[4] for r in NYC_59_CDS], dtype=float)
    pops = np.array([r[5] for r in NYC_59_CDS], dtype=float)
    incomes = np.array([r[6] for r in NYC_59_CDS], dtype=float)
    canopy = np.array([r[7] for r in NYC_59_CDS], dtype=float)
    hvi = np.array([r[8] for r in NYC_59_CDS], dtype=float)
    fl_emp = np.array([r[9] for r in NYC_59_CDS], dtype=float)

    x_norm = 1.90 * (lons - lons.min()) / (lons.max() - lons.min()) - 0.95
    y_norm = 1.90 * (lats - lats.min()) / (lats.max() - lats.min()) - 0.95
    coords = np.column_stack([x_norm, y_norm])

    ranks = np.argsort(np.argsort(incomes))
    quintile = np.clip((ranks * 5) // N + 1, 1, 5).astype(int)

    f_nbs = np.clip(canopy * 1.45, 0.12, 0.65)
    
    infra_factor = 1.18 - 0.06 * quintile
    
    heat_vuln = np.clip((0.32 + 0.13 * hvi + 0.15 * (1.0 - f_nbs)) * infra_factor, 0.35, 1.12)
    flood_vuln = np.clip(fl_emp * infra_factor, 0.35, 1.15)

    dx = (lons[:, None] - lons[None, :]) * 84.0
    dy = (lats[:, None] - lats[None, :]) * 111.0
    km_dist = np.sqrt(dx ** 2 + dy ** 2)
    dist_mat = km_dist / 16.0  
    np.fill_diagonal(dist_mat, 0.0)

    A = np.zeros((N, N), dtype=float)
    
    for i in range(N):
        same_b = np.where(boroughs == boroughs[i])[0]
        if len(same_b) > 1:
            dists_b = [(km_dist[i, j], j) for j in same_b if j != i]
            dists_b.sort()
            for d_km, j in dists_b[: min(4, len(dists_b))]:
                w = float(np.exp(-0.18 * d_km))
                A[i, j] = A[j, i] = w

    cross_corridors = [
        ("MN01", "BK02", 1.15), ("MN01", "BK06", 0.95), ("MN03", "BK01", 1.10),
        ("MN06", "BK01", 0.90), ("MN05", "QN02", 1.10), ("MN06", "QN01", 1.05),
        ("MN08", "QN01", 0.92), ("MN11", "BX01", 1.05), ("MN10", "BX04", 0.95),
        ("MN12", "BX07", 0.88), ("MN12", "BX08", 0.85), ("BX01", "QN01", 0.78),
        ("BX10", "QN07", 0.85), ("BK18", "QN14", 0.95), ("QN10", "QN14", 1.05),
        ("BK10", "SI01", 0.95), ("MN01", "SI01", 0.88), ("SI02", "BK10", 0.92),
        ("SI02", "BK13", 0.85), ("SI03", "SI01", 0.92), ("SI03", "BK10", 0.88),
        ("BK04", "QN05", 0.95), ("BK05", "QN09", 0.90), ("BK05", "QN10", 0.88),
    ]
    cross_nodes = set()
    for c1, c2, w_c in cross_corridors:
        i1, i2 = code_to_idx[c1], code_to_idx[c2]
        A[i1, i2] = A[i2, i1] = w_c
        cross_nodes.add(i1)
        cross_nodes.add(i2)

    for i in range(N):
        if np.sum(A[i] > 0) < 4:
            order_all = np.argsort(km_dist[i])
            for j in order_all[1:]:
                if A[i, j] == 0:
                    w = float(np.exp(-0.12 * km_dist[i, j]))
                    A[i, j] = A[j, i] = max(0.35, w)
                if np.sum(A[i] > 0) >= 4:
                    break

    mk = np.mean(A.sum(axis=1))
    if mk > 1e-9:
        A *= (4.25 / mk)

    hyper_list = []
    for i in range(N):
        nbrs = np.where(A[i] > 0)[0]
        if len(nbrs) < 2:
            continue
        added = 0
        exp_comp = 0.40 + 0.85 * (0.5 * flood_vuln[i] + 0.5 * heat_vuln[i])
        for a1 in range(len(nbrs)):
            for a2 in range(a1 + 1, len(nbrs)):
                j, k_n = int(nbrs[a1]), int(nbrs[a2])
                sp = float(np.exp(-0.55 * dist_mat[j, k_n]))
                choke_boost = 1.45 if (i in cross_nodes or j in cross_nodes) else 1.0
                hyper_list.append([float(i), float(j), float(k_n), sp * choke_boost * exp_comp])
                added += 1
                if added >= 6:
                    break
            if added >= 6:
                break

    hyperedges = np.array(hyper_list, dtype=float)
    q_raw = np.zeros(N, dtype=float)
    np.add.at(q_raw, hyperedges[:, 0].astype(int), hyperedges[:, 3])
    if np.mean(q_raw) > 1e-9:
        hyperedges[:, 3] *= (3.88 / float(np.mean(q_raw)))

    k, q, beta1, beta2 = compute_spectral_invariants(A, hyperedges, N)

    P = pops / np.mean(pops)
    
    is_core = np.array([1.35 if b == "Manhattan" else (1.05 if c in ("BK02", "BK06", "QN01", "QN07", "BX04") else 0.75)
                        for c, b in zip(codes, boroughs)])
    W_serv = is_core * (0.65 + 0.14 * quintile)
    W_serv /= np.mean(W_serv)

    C_cap = 1.04 * (0.45 + 0.48 * W_serv + 0.06 * quintile + 0.22 * (k / max(np.mean(k), 1e-6)))
    L_h = _build_hypergraph_laplacian(A, hyperedges, N)
    r_scale = 0.76 + 0.08 * quintile

    nyc_city = UrbanHypergraph(
        name="NewYorkCity-59CD",
        archetype="Fragmented Coastal-Delta",
        N=N,
        coords=coords,
        A=A,
        hyperedges=hyperedges,
        hyper_deg=q,
        deg=k,
        beta1=beta1,
        beta2=beta2,
        P=P,
        W_serv=W_serv,
        C_cap=C_cap,
        f_nbs=f_nbs,
        quintile=quintile,
        flood_vuln=flood_vuln,
        heat_vuln=heat_vuln,
        dist_mat=dist_mat,
        L_hyper=L_h,
        r_scale=r_scale,
    )

    df_nyc = pd.DataFrame({
        "cd_code": codes,
        "borough": boroughs,
        "neighborhood": neighborhoods,
        "lon": lons,
        "lat": lats,
        "population_k": pops,
        "median_income_usd": incomes,
        "quintile": quintile,
        "green_canopy_pct": canopy,
        "f_nbs": f_nbs,
        "hvi_score": hvi,
        "flood_vuln": flood_vuln,
        "heat_vuln": heat_vuln,
        "deg": k,
        "hyper_deg": q,
    })
    return nyc_city, df_nyc

NYC_SURROUNDING_LAND: Dict[str, List[Tuple[float, float]]] = {
    "NewJersey": [
        (-74.26, 40.48), (-74.26, 40.94), (-73.92, 40.94), (-73.945, 40.865),
        (-73.972, 40.785), (-74.018, 40.735), (-74.032, 40.708), (-74.065, 40.665),
        (-74.110, 40.648), (-74.160, 40.642), (-74.205, 40.605), (-74.212, 40.555),
        (-74.26, 40.505),
    ],
    "NassauLongIsland": [
        (-73.760, 40.585), (-73.730, 40.635), (-73.732, 40.688), (-73.715, 40.745),
        (-73.738, 40.798), (-73.68, 40.85), (-73.68, 40.57),
    ],
}

NYC_BOROUGH_POLYGONS: Dict[str, List[Tuple[float, float]]] = {
    "Manhattan": [
        (-74.018, 40.701), (-74.014, 40.735), (-73.998, 40.772), (-73.970, 40.812),
        (-73.945, 40.852), (-73.927, 40.877), (-73.911, 40.873), (-73.928, 40.848),
        (-73.934, 40.812), (-73.930, 40.795), (-73.943, 40.778), (-73.968, 40.746),
        (-73.974, 40.713), (-73.998, 40.702),
    ],
    "Bronx": [
        (-73.927, 40.879), (-73.915, 40.914), (-73.855, 40.903), (-73.788, 40.892),
        (-73.782, 40.858), (-73.790, 40.812), (-73.816, 40.806), (-73.848, 40.812),
        (-73.882, 40.802), (-73.924, 40.802), (-73.930, 40.818), (-73.922, 40.852),
        (-73.911, 40.875),
    ],
    "BK_QN_Main": [
        
        (-74.041, 40.618), (-74.018, 40.662), (-74.012, 40.694), (-73.988, 40.706),
        
        (-73.964, 40.718), (-73.956, 40.742), (-73.942, 40.768), (-73.918, 40.784),
        (-73.888, 40.785), (-73.852, 40.792), (-73.838, 40.798), (-73.785, 40.796),
        (-73.760, 40.780),
        
        (-73.732, 40.745), (-73.726, 40.692), (-73.735, 40.642), (-73.758, 40.608),
        
        (-73.790, 40.635), (-73.838, 40.646), (-73.886, 40.636), (-73.918, 40.608),
        (-73.946, 40.578), (-73.998, 40.573), (-74.035, 40.594),
    ],
    "Rockaway": [
        (-73.942, 40.556), (-73.862, 40.576), (-73.748, 40.598),
        (-73.746, 40.612), (-73.858, 40.594), (-73.938, 40.570),
    ],
    "Staten Island": [
        (-74.256, 40.500), (-74.212, 40.555), (-74.202, 40.604), (-74.162, 40.642),
        (-74.072, 40.648), (-74.056, 40.610), (-74.088, 40.578), (-74.132, 40.554),
        (-74.198, 40.514),
    ],
}

def _clip_polygon_halfplane(
    poly: List[Tuple[float, float]],
    nx: float,
    ny: float,
    c: float,
) -> List[Tuple[float, float]]:
    pass
    if not poly:
        return []
    out: List[Tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        da = nx * ax + ny * ay - c
        db = nx * bx + ny * by - c
        if da <= 1e-12:
            out.append((ax, ay))
            if db > 1e-12:
                t = da / (da - db)
                out.append((ax + t * (bx - ax), ay + t * (by - ay)))
        elif db <= 1e-12:
            t = da / (da - db)
            out.append((ax + t * (bx - ax), ay + t * (by - ay)))
    return out

def get_nyc_59cd_polygons(df_nyc: pd.DataFrame) -> List[np.ndarray]:
    pass
    polys: List[np.ndarray] = [np.empty((0, 2)) for _ in range(len(df_nyc))]

    def region_of(code: str, boro: str) -> str:
        if code == "QN14":
            return "Rockaway"
        if boro in ("Brooklyn", "Queens"):
            return "BK_QN_Main"
        return boro

    groups: Dict[str, List[int]] = {}
    for idx, row in df_nyc.iterrows():
        reg = region_of(str(row["cd_code"]), str(row["borough"]))
        groups.setdefault(reg, []).append(int(idx))

    lons = df_nyc["lon"].values
    lats = df_nyc["lat"].values
    for reg, idxs in groups.items():
        base_poly = NYC_BOROUGH_POLYGONS[reg]
        if len(idxs) == 1:
            polys[idxs[0]] = np.array(base_poly, dtype=float)
            continue
        for i in idxs:
            cell = list(base_poly)
            xi, yi = float(lons[i]), float(lats[i])
            for j in idxs:
                if i == j:
                    continue
                xj, yj = float(lons[j]), float(lats[j])
                nx, ny = xj - xi, yj - yi
                mx, my = 0.5 * (xi + xj), 0.5 * (yi + yj)
                c = nx * mx + ny * my
                cell = _clip_polygon_halfplane(cell, nx, ny, c)
                if not cell:
                    break
            polys[i] = np.array(cell if len(cell) >= 3 else base_poly, dtype=float)
    return polys

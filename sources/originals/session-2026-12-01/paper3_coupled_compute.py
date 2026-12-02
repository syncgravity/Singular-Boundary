#!/usr/bin/env python3
"""
Paper 3 — Recompute with Coupled Z⁵ Laplacian
===============================================

Uses Paper 6's coupled Z⁵ Laplacian construction for ALL Paper 3 results.
Computes missing sizes 7, 10, 12; loads existing 15-25 from Paper 6 data.
Recomputes: one-loop ratios, γ(s) scaling exponents, s*, d_eff, 3D product.
"""

import numpy as np
from scipy.linalg import eigvalsh
from collections import defaultdict
import json, os, time

# ================================================================
# Constants
# ================================================================
PHI = (1 + np.sqrt(5)) / 2
GRID_ANGLES = np.array([2 * np.pi * j / 5 for j in range(5)])
E_NORMALS = np.column_stack([np.cos(GRID_ANGLES), np.sin(GRID_ANGLES)])
ZETA = E_NORMALS.copy()
OMEGA = np.exp(2j * np.pi / 5)

OUTPUT_DIR = '/home/claude/paper3_coupled_data'
os.makedirs(OUTPUT_DIR, exist_ok=True)

P6_DATA = '/home/claude/p6data/paper6_data'
P3_DATA = '/home/claude/p3data/paper3_v3_data'


# ================================================================
# Tiling Construction (identical in both scripts)
# ================================================================

def make_generic_gamma():
    g = np.array([(j * np.sqrt(2) + j**2 * np.sqrt(3)) % 1 for j in range(5)])
    g -= np.mean(g)
    g[4] = -np.sum(g[:4])
    return g

GAMMA_GENERIC = make_generic_gamma()


def build_penrose_tiling(N_grid, gamma=None):
    if gamma is None:
        gamma = GAMMA_GENERIC.copy()
    vertex_dict = {}
    tiles = []
    adjacency = defaultdict(set)
    n_range = np.arange(-N_grid, N_grid + 1)
    for j in range(5):
        for k in range(j + 1, 5):
            A = np.array([E_NORMALS[j], E_NORMALS[k]])
            det_A = A[0, 0]*A[1, 1] - A[0, 1]*A[1, 0]
            if abs(det_A) < 1e-12:
                continue
            inv_det = 1.0 / det_A
            for n_j in n_range:
                b_j = n_j + gamma[j]
                for n_k in n_range:
                    b_k = n_k + gamma[k]
                    rx = (b_j*A[1, 1] - b_k*A[0, 1]) * inv_det
                    ry = (A[0, 0]*b_k - A[1, 0]*b_j) * inv_det
                    r = np.array([rx, ry])
                    base_K = [0] * 5
                    for f in range(5):
                        if f == j or f == k:
                            continue
                        val = np.dot(r, E_NORMALS[f]) - gamma[f]
                        base_K[f] = int(np.ceil(val - 1e-9))
                    cell_mis = []
                    all_valid = True
                    for dj in [0, 1]:
                        for dk in [0, 1]:
                            mi = list(base_K)
                            mi[j] = n_j + dj
                            mi[k] = n_k + dk
                            if not (1 <= sum(mi) <= 4):
                                all_valid = False
                                break
                            cell_mis.append(tuple(mi))
                        if not all_valid:
                            break
                    if not all_valid or len(cell_mis) != 4:
                        continue
                    for mi_tuple in cell_mis:
                        if mi_tuple not in vertex_dict:
                            pos = sum(mi_tuple[f] * ZETA[f] for f in range(5))
                            vertex_dict[mi_tuple] = pos
                    diff = min((k - j) % 5, (j - k) % 5)
                    ttype = 'thin' if diff == 2 else 'thick'
                    tiles.append({
                        'mi_vertices': [cell_mis[0], cell_mis[2], cell_mis[3], cell_mis[1]],
                        'families': (j, k), 'type': ttype,
                    })
    all_mis = list(vertex_dict.keys())
    mi_to_idx = {mi: i for i, mi in enumerate(all_mis)}
    positions = np.array([vertex_dict[mi] for mi in all_mis])
    for tile in tiles:
        v_indices = [mi_to_idx[mi] for mi in tile['mi_vertices']]
        tile['vertices'] = v_indices
        tile['positions'] = positions[v_indices]
        for i_v in range(4):
            vi, vj = v_indices[i_v], v_indices[(i_v + 1) % 4]
            adjacency[vi].add(vj)
            adjacency[vj].add(vi)
    return {
        'vertices': positions, 'multi_indices': all_mis,
        'mi_to_idx': mi_to_idx, 'tiles': tiles,
        'adjacency': dict(adjacency),
        'n_vertices': len(all_mis), 'n_tiles': len(tiles), 'N_grid': N_grid,
    }


def select_interior_vertices(tiling, r_frac=0.35):
    center = np.mean(tiling['vertices'], axis=0)
    tile_centers = np.array([np.mean(t['positions'], axis=0) for t in tiling['tiles']])
    tile_dists = np.linalg.norm(tile_centers - center, axis=1)
    r_cut = np.max(tile_dists) * r_frac
    interior_tiles = set(np.where(tile_dists < r_cut)[0].tolist())
    vertex_tiles = {}
    for t_idx, tile in enumerate(tiling['tiles']):
        for v in tile['vertices']:
            vertex_tiles.setdefault(v, []).append(t_idx)
    return sorted(v for v, ts in vertex_tiles.items()
                  if all(t in interior_tiles for t in ts))


def fibonacci_hopping(level, t_A=1.0, t_B=None):
    if t_B is None:
        t_B = t_A / PHI**2
    return t_A if int(np.floor((level + 1) / PHI)) != int(np.floor(level / PHI)) else t_B


# ================================================================
# Coupled Z⁵ Laplacian (from Paper 6)
# ================================================================

def build_coupled_z5_laplacian(tiling, interior_verts, t_A=1.0, t_B=None):
    if t_B is None:
        t_B = t_A / PHI**2
    N = len(interior_verts)
    vmap = {old: new for new, old in enumerate(interior_verts)}
    mi_list = tiling['multi_indices']
    mi_to_global = {mi: i for i, mi in enumerate(mi_list)}
    W = np.zeros((N, N))
    n_edges = n_tA = n_tB = 0
    for new_i, old_i in enumerate(interior_verts):
        mi_i = mi_list[old_i]
        for j in range(5):
            for delta in [+1, -1]:
                mi_n = list(mi_i)
                mi_n[j] += delta
                mi_n = tuple(mi_n)
                old_j = mi_to_global.get(mi_n)
                if old_j is None or old_j not in vmap:
                    continue
                new_j = vmap[old_j]
                if new_j <= new_i:
                    continue
                level = mi_i[j] if delta == +1 else mi_i[j] + delta
                t_val = fibonacci_hopping(level, t_A, t_B)
                W[new_i, new_j] = t_val
                W[new_j, new_i] = t_val
                n_edges += 1
                if np.isclose(t_val, t_A): n_tA += 1
                else: n_tB += 1
    D = np.diag(np.sum(W, axis=1))
    return D - W, N, n_edges, n_tA, n_tB


def build_periodic_laplacian(N, t_avg):
    L_side = int(np.sqrt(N))
    N_per = L_side * L_side
    W = np.zeros((N_per, N_per))
    for i in range(L_side):
        for j_c in range(L_side):
            idx = i * L_side + j_c
            neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            if i % 2 == 0: neighbors += [(-1, 1), (1, 1)]
            else: neighbors += [(-1, -1), (1, -1)]
            for di, dj in neighbors:
                ni, nj = i + di, j_c + dj
                if 0 <= ni < L_side and 0 <= nj < L_side:
                    W[idx, ni * L_side + nj] = t_avg
    D = np.diag(np.sum(W, axis=1))
    return D - W, N_per


# ================================================================
# Z⁵ Coordinate Extraction (for compact direction analysis)
# ================================================================

def extract_z5_coordinates(tiling, interior_verts):
    mis = tiling['multi_indices']
    z1 = np.zeros(len(interior_verts), dtype=complex)
    z2 = np.zeros(len(interior_verts), dtype=complex)
    for idx, v in enumerate(interior_verts):
        mi = mis[v]
        z1[idx] = sum(mi[j] * OMEGA**j for j in range(5))
        z2[idx] = sum(mi[j] * OMEGA**(2*j) for j in range(5))
    return z1.real, z1.imag, z2.real, z2.imag


def analyze_compact_direction(values, t_A=1.0, t_B=None):
    """Build 1D QC Laplacian on compact direction levels."""
    if t_B is None:
        t_B = t_A / PHI**2
    sorted_vals = np.sort(np.unique(np.round(values, 10)))
    N = len(sorted_vals)
    if N < 5:
        return None, None, N
    spacings = np.diff(sorted_vals)
    median_sp = np.median(spacings)
    W = np.zeros((N, N))
    for i in range(N - 1):
        t_val = t_A if spacings[i] >= median_sp else t_B
        W[i, i+1] = t_val
        W[i+1, i] = t_val
    D = np.diag(np.sum(W, axis=1))
    L_qc = D - W
    lam_qc = np.sort(eigvalsh(L_qc))
    # Periodic comparison
    t_avg = (t_A + t_B) / 2
    W_per = np.diag(np.full(N-1, t_avg), 1) + np.diag(np.full(N-1, t_avg), -1)
    D_per = np.diag(np.sum(np.abs(W_per), axis=1))
    lam_per = np.sort(eigvalsh(D_per - W_per))
    return lam_qc, lam_per, N


# ================================================================
# Analysis Functions
# ================================================================

def compute_oneloop_ratio(lam_qc, lam_per, s_eval=-0.5, m2=1e-4):
    lam_qc_nz = lam_qc[lam_qc > 1e-10]
    lam_per_nz = lam_per[lam_per > 1e-10]
    zeta_qc = np.mean((lam_qc_nz + m2) ** (-s_eval))
    zeta_per = np.mean((lam_per_nz + m2) ** (-s_eval))
    return zeta_qc / zeta_per


def compute_spectral_dimension(eigenvalues, sigma_values=None):
    if sigma_values is None:
        sigma_values = np.logspace(-3, 2, 500)
    P = np.array([np.mean(np.exp(-s * eigenvalues)) for s in sigma_values])
    log_s = np.log(sigma_values)
    log_P = np.log(np.clip(P, 1e-300, None))
    ds = np.zeros(len(sigma_values) - 2)
    for i in range(1, len(sigma_values) - 1):
        ds[i-1] = -2 * (log_P[i+1] - log_P[i-1]) / (log_s[i+1] - log_s[i-1])
    return sigma_values[1:-1], ds


# ================================================================
# Main Computation
# ================================================================

def main():
    t_A = 1.0
    t_B = t_A / PHI**2
    t_avg = (t_A + t_B) / 2
    m2 = 1e-4
    
    ALL_SIZES = [7, 10, 12, 15, 18, 20, 23, 25]
    COMPUTE_SIZES = [7, 10, 12]  # Missing from Paper 6 data
    LOAD_SIZES = [15, 18, 20, 23, 25]  # Have from Paper 6 data
    
    # Storage for all eigenvalues
    lam_coupled = {}
    lam_periodic = {}
    N_int = {}
    
    # --- Compute missing sizes ---
    for ng in COMPUTE_SIZES:
        print(f"\n{'='*60}")
        print(f"  Computing coupled Z⁵ Laplacian for N_grid = {ng}")
        print(f"{'='*60}")
        t0 = time.time()
        
        tiling = build_penrose_tiling(ng)
        print(f"  Tiling: {tiling['n_vertices']} verts, {tiling['n_tiles']} tiles")
        
        interior = select_interior_vertices(tiling)
        print(f"  Interior vertices: {len(interior)}")
        
        L_c, N_c, n_edges, n_tA, n_tB = build_coupled_z5_laplacian(tiling, interior, t_A, t_B)
        print(f"  Coupled Z⁵: {N_c} vertices, {n_edges} edges, tA/tB={n_tA}/{n_tB}")
        
        lam_c = np.sort(eigvalsh(L_c))
        n_zero = np.sum(lam_c < 1e-10)
        print(f"  Eigenvalues: {len(lam_c)}, zeros: {n_zero}, range [{lam_c[0]:.6f}, {lam_c[-1]:.4f}]")
        
        L_p, N_p = build_periodic_laplacian(N_c, t_avg)
        lam_p = np.sort(eigvalsh(L_p))
        
        lam_coupled[ng] = lam_c
        lam_periodic[ng] = lam_p
        N_int[ng] = N_c
        
        # Save
        np.save(f'{OUTPUT_DIR}/lam_coupled_{ng}.npy', lam_c)
        np.save(f'{OUTPUT_DIR}/lam_per_{ng}.npy', lam_p)
        
        # Also extract compact direction eigenvalues for 3D product
        x, y, u, v_time = extract_z5_coordinates(tiling, interior)
        lam_u_qc, lam_u_per, n_u = analyze_compact_direction(u, t_A, t_B)
        if lam_u_qc is not None:
            np.save(f'{OUTPUT_DIR}/lam_u_qc_{ng}.npy', lam_u_qc)
            np.save(f'{OUTPUT_DIR}/lam_u_per_{ng}.npy', lam_u_per)
            print(f"  Compact u: {n_u} levels")
        
        r_half = compute_oneloop_ratio(lam_c, lam_p, -0.5)
        r_one = compute_oneloop_ratio(lam_c, lam_p, -1.0)
        print(f"  ζ(-½) ratio: {r_half:.4f} ({(1-r_half)*100:.1f}%)")
        print(f"  ζ(-1) ratio: {r_one:.4f} ({(1-r_one)*100:.1f}%)")
        print(f"  Time: {time.time()-t0:.1f}s")
    
    # --- Load existing sizes ---
    for ng in LOAD_SIZES:
        lam_coupled[ng] = np.sort(np.load(f'{P6_DATA}/lam_coupled_{ng}.npy'))
        lam_periodic[ng] = np.sort(np.load(f'{P6_DATA}/lam_per_{ng}.npy'))
        N_int[ng] = len(lam_coupled[ng])
        print(f"\n  Loaded N_grid={ng}: {N_int[ng]} coupled eigenvalues")
    
    # ================================================================
    # TABLE 1: One-loop ratios (all 8 sizes)
    # ================================================================
    print(f"\n{'='*70}")
    print("  TABLE 1: One-Loop Ratios (Coupled Z⁵ Laplacian)")
    print(f"{'='*70}")
    print(f"  {'Ng':>4s}  {'N_int':>7s}  {'zeros':>5s}  {'ζ_QC/ζ_Per|s=-½':>16s}  {'ζ_QC/ζ_Per|s=-1':>16s}")
    print(f"  {'-'*60}")
    
    ratios_half = []
    ratios_one = []
    for ng in ALL_SIZES:
        lc = lam_coupled[ng]
        lp = lam_periodic[ng]
        nz = np.sum(lc < 1e-10)
        r_h = compute_oneloop_ratio(lc, lp, -0.5)
        r_1 = compute_oneloop_ratio(lc, lp, -1.0)
        ratios_half.append(r_h)
        ratios_one.append(r_1)
        print(f"  {ng:4d}  {len(lc):7d}  {nz:5d}  {r_h:16.4f}  {r_1:16.4f}")
    
    rh = np.array(ratios_half)
    ro = np.array(ratios_one)
    print(f"  {'-'*60}")
    print(f"  Mean ± std:                  {np.mean(rh):.4f} ± {np.std(rh):.4f}   {np.mean(ro):.4f} ± {np.std(ro):.4f}")
    print(f"  Suppression:                 {(1-np.mean(rh))*100:.1f}% ± {np.std(rh)*100:.1f}%   {(1-np.mean(ro))*100:.1f}% ± {np.std(ro)*100:.1f}%")
    
    # ================================================================
    # TABLE 2: Scaling exponent γ(s) (all 8 sizes)
    # ================================================================
    print(f"\n{'='*70}")
    print("  TABLE 2: Scaling Exponent γ(s)")
    print(f"{'='*70}")
    
    s_values = np.array([-0.50, 0.17, 0.50, 0.74, 1.00, 1.50])
    
    # Collect ζ(s) at each size for both QC and periodic
    sizes_arr = np.array([N_int[ng] for ng in ALL_SIZES])
    log_sizes = np.log(sizes_arr)
    
    zeta_qc_by_s = {s: [] for s in s_values}
    zeta_per_by_s = {s: [] for s in s_values}
    
    for ng in ALL_SIZES:
        lc_nz = lam_coupled[ng][lam_coupled[ng] > 1e-10]
        lp_nz = lam_periodic[ng][lam_periodic[ng] > 1e-10]
        for s in s_values:
            zeta_qc_by_s[s].append(np.mean(lc_nz ** (-s)))
            zeta_per_by_s[s].append(np.mean(lp_nz ** (-s)))
    
    print(f"  {'s':>6s}  {'γ_QC':>8s}  {'γ_Per':>8s}  {'ζ_QC(25)':>10s}  {'ζ_Per(25)':>10s}")
    print(f"  {'-'*50}")
    
    gamma_qc = {}
    gamma_per = {}
    for s in s_values:
        log_zq = np.log(np.array(zeta_qc_by_s[s]))
        log_zp = np.log(np.array(zeta_per_by_s[s]))
        g_qc = np.polyfit(log_sizes, log_zq, 1)[0]
        g_per = np.polyfit(log_sizes, log_zp, 1)[0]
        gamma_qc[s] = g_qc
        gamma_per[s] = g_per
        # Largest-size ζ values
        zq_25 = zeta_qc_by_s[s][-1]
        zp_25 = zeta_per_by_s[s][-1]
        print(f"  {s:6.2f}  {g_qc:8.3f}  {g_per:8.3f}  {zq_25:10.3f}  {zp_25:10.3f}")
    
    # Find s* (zero-crossing of γ)
    s_fine = np.linspace(-0.5, 1.5, 200)
    gamma_qc_fine = []
    gamma_per_fine = []
    for s in s_fine:
        zq = [np.mean(lam_coupled[ng][lam_coupled[ng] > 1e-10] ** (-s)) for ng in ALL_SIZES]
        zp = [np.mean(lam_periodic[ng][lam_periodic[ng] > 1e-10] ** (-s)) for ng in ALL_SIZES]
        g_qc = np.polyfit(log_sizes, np.log(zq), 1)[0]
        g_per = np.polyfit(log_sizes, np.log(zp), 1)[0]
        gamma_qc_fine.append(g_qc)
        gamma_per_fine.append(g_per)
    
    gamma_qc_fine = np.array(gamma_qc_fine)
    gamma_per_fine = np.array(gamma_per_fine)
    
    # QC s*
    for i in range(len(s_fine)-1):
        if gamma_qc_fine[i] * gamma_qc_fine[i+1] < 0:
            s_star_qc = s_fine[i] - gamma_qc_fine[i] * (s_fine[i+1] - s_fine[i]) / (gamma_qc_fine[i+1] - gamma_qc_fine[i])
            break
    else:
        s_star_qc = None
    
    # Per s*
    for i in range(len(s_fine)-1):
        if gamma_per_fine[i] * gamma_per_fine[i+1] < 0:
            s_star_per = s_fine[i] - gamma_per_fine[i] * (s_fine[i+1] - s_fine[i]) / (gamma_per_fine[i+1] - gamma_per_fine[i])
            break
    else:
        s_star_per = None
    
    print(f"\n  s*_QC  = {s_star_qc:.2f}  →  d_eff = {2*s_star_qc:.2f}" if s_star_qc else "  s*_QC = not found")
    print(f"  s*_Per = {s_star_per:.2f}  →  d_eff = {2*s_star_per:.2f}" if s_star_per else "  s*_Per = not found")
    
    # ================================================================
    # TABLE 3: 3D Product Construction
    # ================================================================
    print(f"\n{'='*70}")
    print("  TABLE 3: 3D Product Construction")
    print(f"{'='*70}")
    print(f"  {'Ng':>4s}  {'2D ratio':>9s}  {'3D ratio':>9s}  {'3D suppr':>9s}")
    print(f"  {'-'*40}")
    
    for ng in ALL_SIZES:
        # Try to load compact direction eigenvalues
        u_qc_path = f'{OUTPUT_DIR}/lam_u_qc_{ng}.npy'
        u_per_path = f'{OUTPUT_DIR}/lam_u_per_{ng}.npy'
        if not os.path.exists(u_qc_path):
            u_qc_path = f'{P3_DATA}/lam_u_qc_{ng}.npy'
            u_per_path = f'{P3_DATA}/lam_u_per_{ng}.npy'
        
        if not os.path.exists(u_qc_path):
            print(f"  {ng:4d}  {compute_oneloop_ratio(lam_coupled[ng], lam_periodic[ng], -0.5):9.4f}  {'—':>9s}  {'—':>9s}")
            continue
        
        lam_u_qc = np.load(u_qc_path)
        lam_u_per = np.load(u_per_path)
        
        lc = lam_coupled[ng]
        lp = lam_periodic[ng]
        
        # Product eigenvalues
        n_sample_2d = min(500, len(lc))
        n_sample_1d = min(200, len(lam_u_qc))
        idx_2d = np.linspace(0, len(lc)-1, n_sample_2d, dtype=int)
        idx_1d = np.linspace(0, len(lam_u_qc)-1, n_sample_1d, dtype=int)
        
        prod_qc = np.add.outer(lc[idx_2d], lam_u_qc[idx_1d]).flatten()
        
        idx_2d_p = np.linspace(0, len(lp)-1, n_sample_2d, dtype=int)
        idx_1d_p = np.linspace(0, len(lam_u_per)-1, n_sample_1d, dtype=int)
        prod_per = np.add.outer(lp[idx_2d_p], lam_u_per[idx_1d_p]).flatten()
        
        r_2d = compute_oneloop_ratio(lc, lp, -0.5)
        r_3d = compute_oneloop_ratio(prod_qc, prod_per, -0.5)
        print(f"  {ng:4d}  {r_2d:9.4f}  {r_3d:9.4f}  {(1-r_3d)*100:8.1f}%")
    
    # ================================================================
    # Spectral dimension
    # ================================================================
    print(f"\n{'='*70}")
    print("  Spectral Dimension (heat kernel)")
    print(f"{'='*70}")
    sigma = np.logspace(-3, 2, 500)
    print(f"  {'Ng':>4s}  {'d_s QC':>8s}  {'d_s Per':>8s}  {'Δd_s':>7s}")
    print(f"  {'-'*35}")
    for ng in ALL_SIZES:
        lc_nz = lam_coupled[ng][lam_coupled[ng] > 1e-10]
        lp_nz = lam_periodic[ng][lam_periodic[ng] > 1e-10]
        _, ds_qc = compute_spectral_dimension(lc_nz, sigma)
        _, ds_per = compute_spectral_dimension(lp_nz, sigma)
        peak_qc = np.max(ds_qc)
        peak_per = np.max(ds_per)
        print(f"  {ng:4d}  {peak_qc:8.3f}  {peak_per:8.3f}  {peak_per - peak_qc:7.3f}")
    
    # ================================================================
    # Summary JSON
    # ================================================================
    summary = {
        'construction': 'coupled_z5',
        'sizes': ALL_SIZES,
        'N_int': {str(ng): N_int[ng] for ng in ALL_SIZES},
        'oneloop_ratio_s_half': {str(ng): float(compute_oneloop_ratio(lam_coupled[ng], lam_periodic[ng], -0.5)) for ng in ALL_SIZES},
        'oneloop_ratio_s_one': {str(ng): float(compute_oneloop_ratio(lam_coupled[ng], lam_periodic[ng], -1.0)) for ng in ALL_SIZES},
        'mean_ratio_s_half': float(np.mean(rh)),
        'std_ratio_s_half': float(np.std(rh)),
        'mean_ratio_s_one': float(np.mean(ro)),
        'std_ratio_s_one': float(np.std(ro)),
        's_star_qc': float(s_star_qc) if s_star_qc else None,
        's_star_per': float(s_star_per) if s_star_per else None,
        'd_eff_qc': float(2*s_star_qc) if s_star_qc else None,
        'd_eff_per': float(2*s_star_per) if s_star_per else None,
    }
    
    with open(f'{OUTPUT_DIR}/summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n\nAll results saved to {OUTPUT_DIR}/")
    print("Done.")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Paper 3 v3 — Full Z⁵ Lattice Computation
=========================================

Recomputes ALL numerical results for Paper 3 using the validated
Paper 2 infrastructure:
  - Generic gamma offsets (no triple intersections)
  - Graph Laplacian (not adjacency)
  - Interior vertex selection via tile distance
  - Fibonacci-modulated hopping t_A/t_B = φ²

Pipeline:
  A. Penrose tilings at multiple sizes → eigenvalues
  B. Z⁵ coordinate extraction → compact u,v directions
  C. Compact direction spectral analysis (u-chain, v-chain)
  D. Spectral zeta function → s*, γ(s), d_eff
  E. One-loop effective action ratios (2D and 3D product)
  F. Configuration space sampling (T² universality)
  G. 4D isotropy verification
  H. Lapidus complex dimension analysis

Persists results after each size to avoid recomputation.
"""

import numpy as np
from scipy.linalg import eigvalsh
from collections import defaultdict
import json, os, time, sys

# ================================================================
# Constants
# ================================================================
PHI = (1 + np.sqrt(5)) / 2
GRID_ANGLES = np.array([2 * np.pi * j / 5 for j in range(5)])
E_NORMALS = np.column_stack([np.cos(GRID_ANGLES), np.sin(GRID_ANGLES)])
ZETA = E_NORMALS.copy()
OMEGA = np.exp(2j * np.pi / 5)

OUTPUT_DIR = '/home/claude/paper3_v3_data'
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ================================================================
# Tiling Construction (from paper2_definitive.py, validated)
# ================================================================

def make_generic_gamma():
    g = np.array([(j * np.sqrt(2) + j**2 * np.sqrt(3)) % 1 for j in range(5)])
    g -= np.mean(g)
    g[4] = -np.sum(g[:4])
    return g

GAMMA_GENERIC = make_generic_gamma()


def make_gamma_from_perp(gamma_perp_2d):
    """Construct γ from a 2D perpendicular-space position (T² sampling)."""
    e_perp = np.column_stack([
        np.cos(4 * np.pi * np.arange(5) / 5),
        np.sin(4 * np.pi * np.arange(5) / 5)
    ])
    gamma = e_perp @ gamma_perp_2d
    gamma -= np.mean(gamma)
    gamma[4] = -np.sum(gamma[:4])
    return gamma


def build_penrose_tiling(N_grid, gamma=None):
    """Build Penrose P3 tiling via de Bruijn pentagrid. Returns structured data."""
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
                        'families': (j, k),
                        'type': ttype,
                        'grid_indices': (n_j, n_k),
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
        'vertices': positions,
        'multi_indices': all_mis,
        'mi_to_idx': mi_to_idx,
        'tiles': tiles,
        'adjacency': dict(adjacency),
        'n_vertices': len(all_mis),
        'n_tiles': len(tiles),
        'N_grid': N_grid,
    }


# ================================================================
# Laplacian Construction
# ================================================================

def fibonacci_hopping(level, t_A=1.0, t_B=None):
    if t_B is None:
        t_B = t_A / PHI**2
    return t_A if int(np.floor((level + 1) / PHI)) != int(np.floor(level / PHI)) else t_B


def build_penrose_laplacian(tiling, t_A=1.0, t_B=None, r_frac=0.35):
    """Build graph Laplacian for interior Penrose vertices with Fibonacci hopping."""
    if t_B is None:
        t_B = t_A / PHI**2

    center = np.mean(tiling['vertices'], axis=0)

    edge_info = {}
    for i in range(tiling['n_vertices']):
        mi_i = tiling['multi_indices'][i]
        for j_idx in tiling['adjacency'].get(i, set()):
            if j_idx > i:
                mi_j = tiling['multi_indices'][j_idx]
                for f in range(5):
                    d = mi_j[f] - mi_i[f]
                    if d != 0:
                        edge_info[(i, j_idx)] = (f, mi_i[f] if d == 1 else mi_j[f])
                        break

    tile_centers = np.array([np.mean(t['positions'], axis=0) for t in tiling['tiles']])
    tile_dists = np.linalg.norm(tile_centers - center, axis=1)
    r_cut = np.max(tile_dists) * r_frac
    interior_tiles = set(np.where(tile_dists < r_cut)[0].tolist())

    vertex_tiles = {}
    for t_idx, tile in enumerate(tiling['tiles']):
        for v in tile['vertices']:
            vertex_tiles.setdefault(v, []).append(t_idx)

    interior_verts = sorted(v for v, ts in vertex_tiles.items()
                            if all(t in interior_tiles for t in ts))
    N = len(interior_verts)
    vmap = {old: new for new, old in enumerate(interior_verts)}

    W = np.zeros((N, N))
    n_tA = n_tB = 0
    for old_i in interior_verts:
        new_i = vmap[old_i]
        for old_j in tiling['adjacency'].get(old_i, set()):
            if old_j in vmap:
                key = (min(old_i, old_j), max(old_i, old_j))
                if key in edge_info:
                    fam, lev = edge_info[key]
                    t_val = fibonacci_hopping(lev, t_A, t_B)
                else:
                    t_val = (t_A + t_B) / 2
                W[new_i, vmap[old_j]] = t_val
                if vmap[old_j] > new_i:
                    if np.isclose(t_val, t_A):
                        n_tA += 1
                    else:
                        n_tB += 1

    D = np.diag(np.sum(W, axis=1))
    L = D - W
    return L, N, n_tA, n_tB, interior_verts


def build_regular_laplacian(N_target, lattice_type='triangular', t=None):
    if t is None:
        t = (1.0 + 1.0 / PHI**2) / 2
    L_side = int(np.sqrt(N_target))
    N = L_side * L_side
    W = np.zeros((N, N))
    for i in range(L_side):
        for j_c in range(L_side):
            idx = i * L_side + j_c
            if lattice_type == 'triangular':
                neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0)]
                if i % 2 == 0:
                    neighbors += [(-1, 1), (1, 1)]
                else:
                    neighbors += [(-1, -1), (1, -1)]
            else:
                neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            for di, dj in neighbors:
                ni, nj = i + di, j_c + dj
                if 0 <= ni < L_side and 0 <= nj < L_side:
                    W[idx, ni * L_side + nj] = t
    D = np.diag(np.sum(W, axis=1))
    return D - W, N


# ================================================================
# Spectral Analysis
# ================================================================

def compute_spectral_dimension(eigenvalues, sigma_values=None):
    if sigma_values is None:
        sigma_values = np.logspace(-3, 2, 500)
    P = np.array([np.mean(np.exp(-s * eigenvalues)) for s in sigma_values])
    log_s = np.log(sigma_values)
    log_P = np.log(np.clip(P, 1e-300, None))
    ds = np.zeros(len(sigma_values) - 2)
    for i in range(1, len(sigma_values) - 1):
        ds[i - 1] = -2 * (log_P[i + 1] - log_P[i - 1]) / (log_s[i + 1] - log_s[i - 1])
    return sigma_values[1:-1], ds, P


def fibonacci_laplacian_1d(n_gen, t_A=1.0, t_B=None):
    if t_B is None:
        t_B = t_A / PHI**2
    seq = ['S']
    for _ in range(n_gen):
        new = []
        for s in seq:
            new.extend(['L'] if s == 'S' else ['L', 'S'])
        seq = new
    hoppings = np.array([t_A if s == 'L' else t_B for s in seq])
    N = len(hoppings)
    W = np.diag(hoppings[:-1], 1) + np.diag(hoppings[:-1], -1)
    D = np.diag(np.sum(np.abs(W), axis=1))
    return D - W, N


def regular_laplacian_1d(N, t=None):
    if t is None:
        t = (1.0 + 1.0 / PHI**2) / 2
    W = np.diag(np.full(N - 1, t), 1) + np.diag(np.full(N - 1, t), -1)
    D = np.diag(np.sum(np.abs(W), axis=1))
    return D - W


# ================================================================
# Z⁵ Coordinate Extraction
# ================================================================

def extract_z5_coordinates(tiling, interior_verts):
    """
    Extract the full Z⁵ → C₁ ⊕ C₂ coordinates for each interior vertex.
    z₁ = Σ mⱼ ωʲ  (physical plane)
    z₂ = Σ mⱼ ω²ʲ (perpendicular plane → 3rd spatial + time)
    """
    mis = tiling['multi_indices']
    z1_vals = np.zeros(len(interior_verts), dtype=complex)
    z2_vals = np.zeros(len(interior_verts), dtype=complex)
    trivial_vals = np.zeros(len(interior_verts))

    for idx, v in enumerate(interior_verts):
        mi = mis[v]
        z1 = sum(mi[j] * OMEGA**j for j in range(5))
        z2 = sum(mi[j] * OMEGA**(2*j) for j in range(5))
        z1_vals[idx] = z1
        z2_vals[idx] = z2
        trivial_vals[idx] = sum(mi) / np.sqrt(5)

    x = z1_vals.real
    y = z1_vals.imag
    u = z2_vals.real   # compact 3rd spatial
    v_time = z2_vals.imag  # compact imaginary time (ict)

    return x, y, u, v_time, trivial_vals


def analyze_compact_direction(values, label, t_A=1.0, t_B=None):
    """
    Analyze a compact QC direction: extract spacings, build 1D Laplacian,
    compute spectral dimension.
    """
    if t_B is None:
        t_B = t_A / PHI**2

    sorted_vals = np.sort(np.unique(np.round(values, 10)))
    n_levels = len(sorted_vals)
    extent = sorted_vals[-1] - sorted_vals[0]

    spacings = np.diff(sorted_vals)
    unique_spacings = np.unique(np.round(spacings, 8))
    n_spacing_types = len(unique_spacings)

    # Dominant ratio
    if len(unique_spacings) >= 2:
        sorted_sp = np.sort(unique_spacings)
        # Most common spacing pair ratio
        hist_sp, bin_edges = np.histogram(spacings, bins=50)
        top2_bins = np.argsort(hist_sp)[-2:]
        sp_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
        sp1, sp2 = sorted(sp_centers[top2_bins])
        dominant_ratio = sp2 / sp1 if sp1 > 0 else 0
    else:
        dominant_ratio = 0

    # Build 1D Laplacian on these levels with Fibonacci-type hopping
    N = n_levels
    if N < 5:
        return {'label': label, 'n_levels': N, 'extent': extent,
                'n_spacing_types': n_spacing_types, 'dominant_ratio': dominant_ratio,
                'd_s': None, 'd_s_periodic': None, 'delta_ds': None}

    # Classify spacings as long/short relative to median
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
    L_per = regular_laplacian_1d(N, t_avg)
    lam_per = np.sort(eigvalsh(L_per))

    # Fibonacci comparison
    n_gen = max(5, int(np.log(N) / np.log(PHI)))
    while True:
        L_fib, N_fib = fibonacci_laplacian_1d(n_gen, t_A, t_B)
        if N_fib >= N:
            break
        n_gen += 1
    lam_fib = np.sort(eigvalsh(L_fib))[:N]  # truncate to match

    sigma = np.logspace(-3, 2, 500)
    _, ds_qc, _ = compute_spectral_dimension(lam_qc, sigma)
    _, ds_per, _ = compute_spectral_dimension(lam_per, sigma)
    _, ds_fib, _ = compute_spectral_dimension(lam_fib, sigma)

    peak_qc = np.max(ds_qc)
    peak_per = np.max(ds_per)
    peak_fib = np.max(ds_fib)

    return {
        'label': label,
        'n_levels': N,
        'extent': extent,
        'n_spacing_types': n_spacing_types,
        'dominant_ratio': dominant_ratio,
        'd_s': peak_qc,
        'd_s_periodic': peak_per,
        'd_s_fibonacci': peak_fib,
        'delta_ds': peak_per - peak_qc,
        'eigenvalues_qc': lam_qc,
        'eigenvalues_per': lam_per,
        'eigenvalues_fib': lam_fib,
    }


# ================================================================
# Spectral Zeta Analysis
# ================================================================

def compute_spectral_zeta(eigenvalues_by_size, s_values):
    """Compute ζ(s) at multiple sizes, extract γ(s) and s*."""
    zeta_by_size = []
    sizes = []

    for N, lam in eigenvalues_by_size:
        lam_nz = lam[lam > 1e-10]
        zeta_s = np.array([np.mean(lam_nz ** (-s)) for s in s_values])
        zeta_by_size.append(zeta_s)
        sizes.append(N)

    sizes = np.array(sizes)
    log_sizes = np.log(sizes)

    gamma_s = np.zeros(len(s_values))
    for j in range(len(s_values)):
        log_zeta = np.log(np.array([z[j] for z in zeta_by_size]))
        if len(sizes) >= 2:
            coeffs = np.polyfit(log_sizes, log_zeta, 1)
            gamma_s[j] = coeffs[0]

    # Find s* where γ(s*) = 0
    zero_crossings = []
    for j in range(len(s_values) - 1):
        if gamma_s[j] * gamma_s[j+1] < 0:
            s_star = s_values[j] - gamma_s[j] * (s_values[j+1] - s_values[j]) / (gamma_s[j+1] - gamma_s[j])
            zero_crossings.append(s_star)

    s_star = zero_crossings[0] if zero_crossings else None

    return {
        's_values': s_values.tolist(),
        'gamma_s': gamma_s.tolist(),
        's_star': s_star,
        'd_eff': 2 * s_star if s_star else None,
        'zeta_largest': zeta_by_size[-1].tolist() if zeta_by_size else [],
        'sizes': sizes.tolist(),
    }


# ================================================================
# 4D Isotropy Verification
# ================================================================

def verify_4d_isotropy(tiling):
    """Verify all Z⁵ basis vectors have equal 4D length √2."""
    distances_4d = []
    for j in range(5):
        ej_4d = np.array([
            np.cos(2*np.pi*j/5), np.sin(2*np.pi*j/5),
            np.cos(4*np.pi*j/5), np.sin(4*np.pi*j/5)
        ])
        distances_4d.append(np.linalg.norm(ej_4d))

    # Check edges in the tiling
    edge_lengths_4d = []
    for i, neighbors in tiling['adjacency'].items():
        mi_i = tiling['multi_indices'][i]
        for j_idx in neighbors:
            if j_idx > i:
                mi_j = tiling['multi_indices'][j_idx]
                dm = np.array(mi_j) - np.array(mi_i)
                # 4D displacement
                dz1 = sum(dm[k] * OMEGA**k for k in range(5))
                dz2 = sum(dm[k] * OMEGA**(2*k) for k in range(5))
                d4 = np.sqrt(abs(dz1)**2 + abs(dz2)**2)
                edge_lengths_4d.append(d4)

    edge_lengths_4d = np.array(edge_lengths_4d)
    return {
        'basis_lengths': distances_4d,
        'mean_edge_4d': float(np.mean(edge_lengths_4d)),
        'std_edge_4d': float(np.std(edge_lengths_4d)),
        'n_edges': len(edge_lengths_4d),
        'all_sqrt2': bool(np.all(np.abs(edge_lengths_4d - np.sqrt(2)) < 1e-10)),
    }


# ================================================================
# One-Loop Effective Action
# ================================================================

def compute_oneloop_ratio(lam_qc, lam_per, s_eval=-0.5, m2=1e-4):
    """Compute ζ_QC(s)/ζ_Per(s) at the one-loop evaluation point."""
    lam_qc_nz = lam_qc[lam_qc > 1e-10]
    lam_per_nz = lam_per[lam_per > 1e-10]

    zeta_qc = np.mean((lam_qc_nz + m2) ** (-s_eval))
    zeta_per = np.mean((lam_per_nz + m2) ** (-s_eval))

    ratio = zeta_qc / zeta_per
    suppression = (1 - ratio) * 100

    return {
        's_eval': s_eval,
        'zeta_qc': float(zeta_qc),
        'zeta_per': float(zeta_per),
        'ratio': float(ratio),
        'suppression_pct': float(suppression),
    }


# ================================================================
# Main Pipeline
# ================================================================

def run_size(N_grid, t_A=1.0, t_B=None, gamma=None):
    """Run full analysis for one N_grid size. Returns all results."""
    if t_B is None:
        t_B = t_A / PHI**2
    t_avg = (t_A + t_B) / 2
    sigma = np.logspace(-3, 2, 500)

    print(f"\n{'='*60}")
    print(f"  N_grid = {N_grid}")
    print(f"{'='*60}")

    t0 = time.time()

    # --- Build tiling ---
    print(f"  Building tiling...", end=' ', flush=True)
    tiling = build_penrose_tiling(N_grid, gamma)
    print(f"{tiling['n_vertices']} verts, {tiling['n_tiles']} tiles [{time.time()-t0:.1f}s]")

    # --- 4D Isotropy ---
    print(f"  Verifying 4D isotropy...", end=' ', flush=True)
    isotropy = verify_4d_isotropy(tiling)
    print(f"all √2: {isotropy['all_sqrt2']}, σ={isotropy['std_edge_4d']:.2e}")

    # --- Build Laplacian ---
    print(f"  Building Laplacian...", end=' ', flush=True)
    t1 = time.time()
    L_pen, N_pen, nA, nB, interior_verts = build_penrose_laplacian(tiling, t_A, t_B)
    print(f"N_interior={N_pen}, tA/tB={nA}/{nB}={nA/max(nB,1):.3f} [{time.time()-t1:.1f}s]")

    # --- Eigenvalues ---
    print(f"  Computing eigenvalues ({N_pen}x{N_pen})...", end=' ', flush=True)
    t1 = time.time()
    lam_pen = np.sort(eigvalsh(L_pen))
    print(f"done [{time.time()-t1:.1f}s]")

    # --- Comparison triangular ---
    L_tri, N_tri = build_regular_laplacian(N_pen, 'triangular', t_avg)
    lam_tri = np.sort(eigvalsh(L_tri))

    # --- Spectral dimension ---
    _, ds_pen, _ = compute_spectral_dimension(lam_pen, sigma)
    _, ds_tri, _ = compute_spectral_dimension(lam_tri, sigma)
    peak_pen = float(np.max(ds_pen))
    peak_tri = float(np.max(ds_tri))
    delta_ds = peak_tri - peak_pen

    print(f"  d_s: Pen={peak_pen:.3f}, Tri={peak_tri:.3f}, Δd_s={delta_ds:.3f}")

    # --- Z⁵ coordinates ---
    print(f"  Extracting Z⁵ coordinates...", end=' ', flush=True)
    x, y, u, v_time, triv = extract_z5_coordinates(tiling, interior_verts)
    print(f"u ∈ [{u.min():.3f}, {u.max():.3f}], v ∈ [{v_time.min():.3f}, {v_time.max():.3f}]")

    # --- Compact direction analysis ---
    print(f"  Analyzing compact u-direction...")
    u_analysis = analyze_compact_direction(u, 'u_compact', t_A, t_B)
    print(f"    u: {u_analysis['n_levels']} levels, {u_analysis['n_spacing_types']} spacing types, "
          f"ratio={u_analysis['dominant_ratio']:.3f}, d_s={u_analysis['d_s']:.3f}")

    print(f"  Analyzing compact v-direction...")
    v_analysis = analyze_compact_direction(v_time, 'v_time', t_A, t_B)
    print(f"    v: {v_analysis['n_levels']} levels, {v_analysis['n_spacing_types']} spacing types, "
          f"d_s={v_analysis['d_s']:.3f}")

    # --- One-loop ratios ---
    oneloop_2d = compute_oneloop_ratio(lam_pen, lam_tri, s_eval=-0.5)
    oneloop_2d_s1 = compute_oneloop_ratio(lam_pen, lam_tri, s_eval=-1.0)
    print(f"  One-loop 2D: ζ_ratio={oneloop_2d['ratio']:.4f}, "
          f"suppression={oneloop_2d['suppression_pct']:.1f}%")

    # --- 3D product construction ---
    # Product eigenvalues: λ_3D = λ_2D + λ_1D (for each pair)
    if u_analysis['eigenvalues_qc'] is not None and len(u_analysis['eigenvalues_qc']) > 5:
        lam_u_qc = u_analysis['eigenvalues_qc']
        lam_u_per = u_analysis['eigenvalues_per']

        # Sample product eigenvalues
        n_sample = min(500, len(lam_pen))
        idx_pen = np.linspace(0, len(lam_pen)-1, n_sample, dtype=int)
        idx_u = np.linspace(0, len(lam_u_qc)-1, min(200, len(lam_u_qc)), dtype=int)

        prod_qc = np.add.outer(lam_pen[idx_pen], lam_u_qc[idx_u]).flatten()
        prod_per = np.add.outer(lam_tri[np.linspace(0, len(lam_tri)-1, n_sample, dtype=int)],
                                lam_u_per[np.linspace(0, len(lam_u_per)-1, min(200, len(lam_u_per)), dtype=int)]).flatten()

        oneloop_3d = compute_oneloop_ratio(prod_qc, prod_per, s_eval=-0.5)
        oneloop_3d_s1 = compute_oneloop_ratio(prod_qc, prod_per, s_eval=-1.0)
        print(f"  One-loop 3D product: ζ_ratio={oneloop_3d['ratio']:.4f}, "
              f"suppression={oneloop_3d['suppression_pct']:.1f}%")
    else:
        oneloop_3d = oneloop_3d_s1 = None
        print(f"  One-loop 3D: skipped (insufficient u-levels)")

    elapsed = time.time() - t0
    print(f"  Total time: {elapsed:.1f}s")

    results = {
        'N_grid': N_grid,
        'N_pen': N_pen,
        'N_tri': N_tri,
        'peak_ds_pen': peak_pen,
        'peak_ds_tri': peak_tri,
        'delta_ds': delta_ds,
        'n_tA': nA,
        'n_tB': nB,
        'tA_tB_ratio': nA / max(nB, 1),
        'isotropy': isotropy,
        'u_analysis': {k: v for k, v in u_analysis.items() if k != 'eigenvalues_qc' and k != 'eigenvalues_per' and k != 'eigenvalues_fib'},
        'v_analysis': {k: v for k, v in v_analysis.items() if k != 'eigenvalues_qc' and k != 'eigenvalues_per' and k != 'eigenvalues_fib'},
        'oneloop_2d': oneloop_2d,
        'oneloop_2d_s1': oneloop_2d_s1,
        'oneloop_3d': oneloop_3d,
        'oneloop_3d_s1': oneloop_3d_s1,
        'elapsed': elapsed,
    }

    # Save eigenvalues and results
    np.save(f'{OUTPUT_DIR}/lam_pen_{N_grid}.npy', lam_pen)
    np.save(f'{OUTPUT_DIR}/lam_tri_{N_grid}.npy', lam_tri)
    if u_analysis.get('eigenvalues_qc') is not None:
        np.save(f'{OUTPUT_DIR}/lam_u_qc_{N_grid}.npy', u_analysis['eigenvalues_qc'])
        np.save(f'{OUTPUT_DIR}/lam_u_per_{N_grid}.npy', u_analysis['eigenvalues_per'])

    with open(f'{OUTPUT_DIR}/results_{N_grid}.json', 'w') as f:
        json.dump(results, f, indent=2, default=str)

    print(f"  Saved to {OUTPUT_DIR}/")
    return results, lam_pen, lam_tri


# ================================================================
# Configuration Space Sampling
# ================================================================

def run_config_space_sampling(N_grid=10, n_samples=12, t_A=1.0, t_B=None):
    """Sample T² configuration space to verify universality."""
    if t_B is None:
        t_B = t_A / PHI**2
    t_avg = (t_A + t_B) / 2
    sigma = np.logspace(-3, 2, 500)

    print(f"\n{'='*60}")
    print(f"  Configuration Space Sampling (N_grid={N_grid}, {n_samples} samples)")
    print(f"{'='*60}")

    results = []
    for i in range(n_samples):
        theta1 = 2 * np.pi * i * PHI
        theta2 = 2 * np.pi * i * (PHI ** 2)
        gamma_perp = 0.3 * np.array([np.cos(theta1), np.sin(theta2)])
        gamma = make_gamma_from_perp(gamma_perp)

        try:
            tiling = build_penrose_tiling(N_grid, gamma)
            L_pen, N_pen, nA, nB, _ = build_penrose_laplacian(tiling, t_A, t_B)
            if N_pen < 100:
                continue
            lam_pen = np.sort(eigvalsh(L_pen))
            L_tri, _ = build_regular_laplacian(N_pen, 'triangular', t_avg)
            lam_tri = np.sort(eigvalsh(L_tri))
            _, ds_pen, _ = compute_spectral_dimension(lam_pen, sigma)
            _, ds_tri, _ = compute_spectral_dimension(lam_tri, sigma)
            peak_pen = float(np.max(ds_pen))
            peak_tri = float(np.max(ds_tri))
            delta = peak_tri - peak_pen

            # One-loop ratio
            ol = compute_oneloop_ratio(lam_pen, lam_tri)

            results.append({
                'sample': i, 'N_pen': N_pen, 'delta_ds': delta,
                'peak_pen': peak_pen, 'peak_tri': peak_tri,
                'suppression_pct': ol['suppression_pct'],
            })
            print(f"  Sample {i:2d}: N={N_pen:5d}, Δd_s={delta:.3f}, "
                  f"suppr={ol['suppression_pct']:.1f}%")
        except Exception as e:
            print(f"  Sample {i:2d}: FAILED ({e})")

    if results:
        deltas = [r['delta_ds'] for r in results]
        supprs = [r['suppression_pct'] for r in results]
        print(f"\n  Summary: Δd_s = {np.mean(deltas):.3f} ± {np.std(deltas):.3f}")
        print(f"           Suppression = {np.mean(supprs):.1f}% ± {np.std(supprs):.1f}%")
        print(f"           σ/μ(Δd_s) = {np.std(deltas)/np.mean(deltas)*100:.1f}%")

    with open(f'{OUTPUT_DIR}/config_space.json', 'w') as f:
        json.dump(results, f, indent=2)

    return results


# ================================================================
# Hausdorff Dimension & Gap Analysis
# ================================================================

def analyze_spectral_gaps(lam, label=""):
    """Analyze the gap structure of the spectrum."""
    lam_nz = np.sort(lam[lam > 1e-10])
    gaps = np.diff(lam_nz)
    gap_std_mean = float(np.std(gaps) / np.mean(gaps)) if np.mean(gaps) > 0 else 0

    # Box-counting dimension
    E_sorted = lam_nz
    E_min, E_max = E_sorted[0], E_sorted[-1]
    eps_values = np.logspace(np.log10((E_max - E_min)/2),
                             np.log10(max((E_max - E_min)/len(lam_nz), 1e-10)), 20)
    box_counts = []
    for eps in eps_values:
        boxes = set()
        for E in E_sorted:
            boxes.add(int(np.floor((E - E_min) / eps)))
        box_counts.append(len(boxes))

    box_counts = np.array(box_counts, dtype=float)
    log_eps = np.log(1.0 / eps_values)
    log_N = np.log(box_counts)
    n_fit = max(len(log_eps) // 2, 3)
    start = len(log_eps) // 4
    end = min(start + n_fit, len(log_eps))
    coeffs = np.polyfit(log_eps[start:end], log_N[start:end], 1)
    d_box = float(coeffs[0])

    return {
        'label': label,
        'gap_std_mean': gap_std_mean,
        'd_box': d_box,
        'n_eigenvalues': len(lam_nz),
    }


# ================================================================
# RUN EVERYTHING
# ================================================================

if __name__ == '__main__':
    t_A = 1.0
    t_B = 1.0 / PHI**2
    sigma = np.logspace(-3, 2, 500)

    print("=" * 60)
    print("PAPER 3 v3 — FULL Z⁵ COMPUTATION")
    print("=" * 60)
    print(f"φ = {PHI:.10f}")
    print(f"t_A/t_B = {t_A/t_B:.6f} (φ² = {PHI**2:.6f})")

    # ---- Stage 1: Multiple sizes ----
    grid_sizes = [7, 10, 12, 15]
    all_results = {}
    pen_eig_list = []
    tri_eig_list = []

    for ng in grid_sizes:
        results, lam_p, lam_t = run_size(ng, t_A, t_B)
        all_results[ng] = results
        pen_eig_list.append((results['N_pen'], lam_p))
        tri_eig_list.append((results['N_tri'], lam_t))
        sys.stdout.flush()

    # ---- Stage 2: Spectral zeta analysis (multi-size) ----
    print(f"\n{'='*60}")
    print("SPECTRAL ZETA ANALYSIS (multi-size)")
    print(f"{'='*60}")

    s_values = np.linspace(-0.5, 2.0, 200)
    pen_zeta = compute_spectral_zeta(pen_eig_list, s_values)
    tri_zeta = compute_spectral_zeta(tri_eig_list, s_values)

    print(f"  s*(Penrose)    = {pen_zeta['s_star']}")
    print(f"  s*(Triangular) = {tri_zeta['s_star']}")
    print(f"  d_eff(Pen) = {pen_zeta['d_eff']}")
    print(f"  d_eff(Tri) = {tri_zeta['d_eff']}")

    with open(f'{OUTPUT_DIR}/spectral_zeta.json', 'w') as f:
        json.dump({'penrose': pen_zeta, 'triangular': tri_zeta}, f, indent=2)

    # ---- Stage 3: Gap structure analysis ----
    print(f"\n{'='*60}")
    print("GAP STRUCTURE ANALYSIS")
    print(f"{'='*60}")

    _, lam_p_last = pen_eig_list[-1]
    _, lam_t_last = tri_eig_list[-1]
    pen_gaps = analyze_spectral_gaps(lam_p_last, 'Penrose')
    tri_gaps = analyze_spectral_gaps(lam_t_last, 'Triangular')
    print(f"  Penrose:    gap σ/μ = {pen_gaps['gap_std_mean']:.2f}, d_box = {pen_gaps['d_box']:.2f}")
    print(f"  Triangular: gap σ/μ = {tri_gaps['gap_std_mean']:.2f}, d_box = {tri_gaps['d_box']:.2f}")

    with open(f'{OUTPUT_DIR}/gap_analysis.json', 'w') as f:
        json.dump({'penrose': pen_gaps, 'triangular': tri_gaps}, f, indent=2)

    # ---- Stage 4: Configuration space ----
    config_results = run_config_space_sampling(N_grid=10, n_samples=12, t_A=t_A, t_B=t_B)

    # ---- Stage 5: 1D Fibonacci baseline ----
    print(f"\n{'='*60}")
    print("1D FIBONACCI BASELINE")
    print(f"{'='*60}")

    fib_eig_list = []
    reg_eig_list = []
    for n_gen in [10, 12, 14, 16]:
        L_fib, N_fib = fibonacci_laplacian_1d(n_gen, t_A, t_B)
        lam_fib = np.sort(eigvalsh(L_fib))
        L_reg = regular_laplacian_1d(N_fib, (t_A+t_B)/2)
        lam_reg = np.sort(eigvalsh(L_reg))
        _, ds_fib, _ = compute_spectral_dimension(lam_fib, sigma)
        _, ds_reg, _ = compute_spectral_dimension(lam_reg, sigma)
        peak_fib = float(np.max(ds_fib))
        peak_reg = float(np.max(ds_reg))
        delta = peak_reg - peak_fib
        print(f"  gen={n_gen}: N={N_fib}, d_s(Fib)={peak_fib:.3f}, "
              f"d_s(Reg)={peak_reg:.3f}, Δd_s={delta:.3f}")
        fib_eig_list.append((N_fib, lam_fib))
        reg_eig_list.append((N_fib, lam_reg))

    fib_zeta = compute_spectral_zeta(fib_eig_list, s_values)
    reg_zeta = compute_spectral_zeta(reg_eig_list, s_values)
    print(f"  s*(Fibonacci) = {fib_zeta['s_star']}")
    print(f"  s*(Regular)   = {reg_zeta['s_star']}")

    with open(f'{OUTPUT_DIR}/fib_zeta.json', 'w') as f:
        json.dump({'fibonacci': fib_zeta, 'regular': reg_zeta}, f, indent=2)

    # ---- Stage 6: Trace map predictions ----
    print(f"\n{'='*60}")
    print("TRACE MAP PREDICTIONS (DIMENSIONAL LADDER)")
    print(f"{'='*60}")
    ln_phi = np.log(PHI)
    ln_2 = np.log(2)
    for d in [1, 2, 3]:
        M_trace = round(PHI**(2*d) + PHI**(-2*d))
        gamma_avg = 2 * d * ln_phi
        d_H = ln_2 / (ln_2 + gamma_avg)
        s_star = d_H / 2
        print(f"  d={d}: Tr(M)={M_trace}, γ_avg={gamma_avg:.4f}, "
              f"d_H={d_H:.4f}, s*={s_star:.4f}, d_eff={2*s_star:.4f}")

    # ---- FINAL SUMMARY ----
    print(f"\n{'='*60}")
    print("FINAL SUMMARY — PAPER 3 v3 NUMBERS")
    print(f"{'='*60}")

    print(f"\n  Spectral dimension (2D, largest size N_grid={grid_sizes[-1]}):")
    r = all_results[grid_sizes[-1]]
    print(f"    d_s(Pen) = {r['peak_ds_pen']:.3f}")
    print(f"    d_s(Tri) = {r['peak_ds_tri']:.3f}")
    print(f"    Δd_s = {r['delta_ds']:.3f}")

    print(f"\n  Spectral zeta critical exponents:")
    print(f"    s*(Pen) = {pen_zeta['s_star']}")
    print(f"    s*(Tri) = {tri_zeta['s_star']}")
    print(f"    d_eff(Pen) = {pen_zeta['d_eff']}")

    print(f"\n  One-loop suppression (2D):")
    print(f"    ζ_QC/ζ_Per at s=-1/2: {r['oneloop_2d']['ratio']:.4f} "
          f"({r['oneloop_2d']['suppression_pct']:.1f}%)")

    if r.get('oneloop_3d'):
        print(f"\n  One-loop suppression (3D product):")
        print(f"    ζ_QC/ζ_Per at s=-1/2: {r['oneloop_3d']['ratio']:.4f} "
              f"({r['oneloop_3d']['suppression_pct']:.1f}%)")

    print(f"\n  Compact u-direction:")
    print(f"    {r['u_analysis']['n_levels']} levels, "
          f"{r['u_analysis']['n_spacing_types']} spacing types, "
          f"ratio={r['u_analysis']['dominant_ratio']:.3f}")
    print(f"    d_s(u_QC)={r['u_analysis']['d_s']:.3f}, "
          f"d_s(per)={r['u_analysis']['d_s_periodic']:.3f}, "
          f"Δd_s={r['u_analysis']['delta_ds']:.3f}")

    print(f"\n  4D Isotropy:")
    print(f"    All edges √2: {r['isotropy']['all_sqrt2']}")
    print(f"    σ(d_4D) = {r['isotropy']['std_edge_4d']:.2e}")

    if config_results:
        deltas = [cr['delta_ds'] for cr in config_results]
        supprs = [cr['suppression_pct'] for cr in config_results]
        print(f"\n  Configuration space (T²):")
        print(f"    {len(config_results)} samples, Δd_s = {np.mean(deltas):.3f} ± {np.std(deltas):.3f}")
        print(f"    σ/μ = {np.std(deltas)/np.mean(deltas)*100:.1f}%")
        print(f"    Suppression = {np.mean(supprs):.1f}% ± {np.std(supprs):.1f}%")

    print(f"\n  Gap structure:")
    print(f"    Pen: σ/μ={pen_gaps['gap_std_mean']:.2f}, d_box={pen_gaps['d_box']:.2f}")
    print(f"    Tri: σ/μ={tri_gaps['gap_std_mean']:.2f}, d_box={tri_gaps['d_box']:.2f}")

    # Save master summary
    summary = {
        'sizes': {str(k): v for k, v in all_results.items()},
        'spectral_zeta': {'penrose': pen_zeta, 'triangular': tri_zeta},
        'fib_zeta': {'fibonacci': fib_zeta, 'regular': reg_zeta},
        'gap_analysis': {'penrose': pen_gaps, 'triangular': tri_gaps},
        'config_space': config_results,
    }
    with open(f'{OUTPUT_DIR}/master_summary.json', 'w') as f:
        json.dump(summary, f, indent=2, default=str)

    print(f"\n  All results saved to {OUTPUT_DIR}/")

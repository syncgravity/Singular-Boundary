#!/usr/bin/env python3
"""P0: two-cells of the coupled-Z5 graph read as a graph on 4D points (x, y, u, v).

Uses the repository's direct cut-and-project builder (PF-I9, no pentagrid) and the author's generic
phason offset from sources/originals/session-2026-12-01/paper3_coupled_compute.py.
Vertices: accepted Z5 labels. Links: pairs m, m+e_j both accepted. Candidate two-cell rule R1: every unit
square of Z5 with all four corners accepted. Reports faces per link, the face rank and Euler characteristic.
Combinatorial and geometric facts only; no gauge theory, no mass gap.
"""
import importlib.util, itertools, json, os, pathlib, collections
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "research/evidence/PF_P0_COUPLED_SPACETIME_TWO_CELLS_2026_12_01.json"

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    real = os.makedirs
    os.makedirs = lambda *a, **k: None   # the author's script makes directories outside the repository at import
    try:
        spec.loader.exec_module(mod)
    finally:
        os.makedirs = real
    return mod

i9 = load("i9", ROOT / "research/scripts/verify_pf_i9_source_cut_project_bridge.py")
src = load("src", ROOT / "sources/originals/session-2026-12-01/paper3_coupled_compute.py")
gamma = src.GAMMA_GENERIC.copy()
E5 = np.eye(5, dtype=int)
OM = np.exp(2j * np.pi / 5)

def p4(m):
    z1 = sum(m[j] * OM ** j for j in range(5)); z2 = sum(m[j] * OM ** (2 * j) for j in range(5))
    return np.array([z1.real, z1.imag, z2.real, z2.imag])

def add(k, *js):
    return tuple(int(x) for x in np.array(k) + sum((E5[j] for j in js), np.zeros(5, dtype=int)))

def case(rad):
    d = i9.build_direct(rad + 4, gamma)
    S = d["labels"]
    inner = {k for k in S if np.linalg.norm(np.asarray(k) @ i9.PAR) < rad}
    V = sorted(inner); idx = {v: i for i, v in enumerate(V)}
    links = [(k, j) for k in V for j in range(5) if add(k, j) in inner]
    eidx = {e: i for i, e in enumerate(links)}
    sq = [(k, j, h) for k in V for j, h in itertools.combinations(range(5), 2)
          if all(x in inner for x in (add(k, j), add(k, h), add(k, j, h)))]
    tile = d["faces"]
    nonface = [s for s in sq if frozenset((s[0], add(s[0], s[1]), add(s[0], s[1], s[2]), add(s[0], s[2]))) not in tile]
    per_link = collections.Counter()
    for k, j, h in sq:
        for e in [(k, j), (add(k, h), j), (k, h), (add(k, j), h)]:
            per_link[e] += 1
    deep = [e for e in links if np.linalg.norm(np.asarray(e[0]) @ i9.PAR) < rad - 3]
    deep_hist = collections.Counter(per_link.get(e, 0) for e in deep)
    cubes = sum(1 for k in S for a, b, c in itertools.combinations(range(5), 3)
                if all(add(k, *s) in S for s in [(a,), (b,), (c,), (a, b), (a, c), (b, c), (a, b, c)]))
    par = list(range(len(V)))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for k, j in links:
        par[find(idx[k])] = find(idx[add(k, j)])
    comps = len({find(i) for i in range(len(V))})
    piv = {}; rank = 0
    for k, j, h in sq:
        r = 0
        for e in [(k, j), (add(k, h), j), (k, h), (add(k, j), h)]:
            r |= 1 << eidx[e]
        while r:
            b = r.bit_length() - 1
            if b in piv:
                r ^= piv[b]
            else:
                piv[b] = r; rank += 1; break
    L = [np.linalg.norm(p4(add(k, j)) - p4(k)) for k, j in links]
    assert not nonface, "accepted square that is not a tile face"
    assert set(deep_hist) == {2}, deep_hist
    assert max(per_link.values()) == 2
    assert cubes == 0 and comps == 1
    assert rank == len(links) - len(V) + comps and len(V) - len(links) + len(sq) == 1
    assert abs(min(L) - 2 ** .5) < 1e-9 and abs(max(L) - 2 ** .5) < 1e-9
    return dict(radius=rad, accepted_labels=len(S), vertices=len(V), links=len(links), two_cells=len(sq),
                accepted_squares_not_tile_faces=len(nonface), faces_per_link_deep=dict(deep_hist),
                max_faces_per_link=max(per_link.values()), accepted_cubes=cubes, components=comps,
                euler_characteristic=len(V) - len(links) + len(sq), face_rank_gf2=rank,
                cycle_space_dim=len(links) - len(V) + comps, edge_4d_length_min=float(min(L)), edge_4d_length_max=float(max(L)))

def main():
    # all pairs of basis vectors have the same 4D inner product -1/2, so the rhombus angle is the same for every pair
    G = np.array([[p4(E5[i]) @ p4(E5[j]) for j in range(5)] for i in range(5)])
    off = [G[i, j] for i in range(5) for j in range(5) if i != j]
    assert max(abs(np.array(off) + 0.5)) < 1e-12 and max(abs(np.diag(G) - 2)) < 1e-12
    rows = [case(8.0), case(14.0)]
    # vacuum-gap inputs: r = 4 coordinate-oriented rhombi (A = 4), D = 2
    b_over_a = 1 / 50000
    s = 4 * 2 * b_over_a
    R = (3 / 16) * (1 - (1 - 32 * s / 3) ** .5)
    res = dict(scope="combinatorial and geometric facts about the two-cells of the coupled-Z5 graph; no gauge theory",
               gamma=gamma.tolist(), rows=rows, gram_4d_offdiag=-0.5, gram_4d_diag=2.0,
               vac_gap=dict(D=2, A_face=4, threshold_b_over_a=3 / 256, at_b_over_a=b_over_a, s_over_a=s, R_over_a=R,
                            rho_over_a_lower=0.5 - 2 * R))
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print("PASS:", [(r["radius"], r["vertices"], r["links"], r["two_cells"], r["accepted_squares_not_tile_faces"],
                     r["faces_per_link_deep"], r["euler_characteristic"]) for r in rows])
    print(f"VAC-GAP inputs: D = 2, A = 4, threshold b/a <= 3/256; at b/a = 1/50000: rho/a > {0.5 - 2 * R:.6f}")

if __name__ == "__main__":
    main()

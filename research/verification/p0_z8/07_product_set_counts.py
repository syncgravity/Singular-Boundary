"""P0-Z8M step 1: the product of two coupled-Z5 vertex sets (repository builder), exact cell counts.

Each factor is the Z5 patch of the P0-2CELL record (vertices = accepted labels in a ball, links = accepted +e_j, 2-cells = accepted Z5 unit squares).
The product complex has cells (c1 x c2). Counts, faces per link, the GF(2) rank of the face boundary map and the Euler
characteristic are computed from the explicit product, not from a formula. Run from the repository root.
"""
import sys, itertools, collections, json, pathlib
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/verification"))
import verify_p0_coupled_spacetime_two_cells_2026_12_01 as m

def factor(rad, gamma):
    d = m.i9.build_direct(rad + 4, gamma); S = d["labels"]
    inner = {k for k in S if np.linalg.norm(np.asarray(k) @ m.i9.PAR) < rad}
    V = sorted(inner)
    links = [(k, j) for k in V for j in range(5) if m.add(k, j) in inner]
    faces = [(k, j, h) for k in V for j, h in itertools.combinations(range(5), 2)
             if all(x in inner for x in (m.add(k, j), m.add(k, h), m.add(k, j, h)))]
    return dict(V=V, E=links, F=faces)

def gf2_rank(rows):
    piv = {}; rank = 0
    for r in rows:
        while r:
            b = r.bit_length() - 1
            if b in piv: r ^= piv[b]
            else: piv[b] = r; rank += 1; break
    return rank

def product_counts(A, B, do_rank=True):
    nV = len(A["V"]) * len(B["V"])
    nE = len(A["E"]) * len(B["V"]) + len(A["V"]) * len(B["E"])
    nF_pure = len(A["F"]) * len(B["V"]) + len(A["V"]) * len(B["F"])
    nF_mixed = len(A["E"]) * len(B["E"])
    nC3 = len(A["F"]) * len(B["E"]) + len(A["E"]) * len(B["F"])
    nC4 = len(A["F"]) * len(B["F"])
    chi = nV - nE + (nF_pure + nF_mixed) - nC3 + nC4
    # faces per link, from the explicit incidence
    degA = collections.Counter(); degB = collections.Counter()
    for k, j in A["E"]: degA[k] += 1; degA[m.add(k, j)] += 1
    for k, j in B["E"]: degB[k] += 1; degB[m.add(k, j)] += 1
    fA = collections.Counter()
    for k, j, h in A["F"]:
        for e in [(k, j), (m.add(k, h), j), (k, h), (m.add(k, j), h)]: fA[e] += 1
    fB = collections.Counter()
    for k, j, h in B["F"]:
        for e in [(k, j), (m.add(k, h), j), (k, h), (m.add(k, j), h)]: fB[e] += 1
    hist = collections.Counter()
    for e in A["E"]:
        for v in B["V"]:
            hist[fA[e] + degB[v]] += 1       # rhombi in factor 1 plus one mixed square per link of factor 2 at v
    for e in B["E"]:
        for v in A["V"]:
            hist[fB[e] + degA[v]] += 1
    out = dict(vertices=nV, links=nE, faces_pure=nF_pure, faces_mixed=nF_mixed, cubes=nC3, four_cells=nC4,
               euler_characteristic_full_complex=chi, faces_per_link_histogram=dict(sorted(hist.items())),
               max_faces_per_link=max(hist))
    if do_rank:
        ia = {v: i for i, v in enumerate(A["V"])}; ib = {v: i for i, v in enumerate(B["V"])}
        eid = {}
        for k, j in A["E"]:
            for v in B["V"]: eid[("A", k, j, v)] = len(eid)
        for k, j in B["E"]:
            for v in A["V"]: eid[("B", v, k, j)] = len(eid)
        rows = []
        for k, j, h in A["F"]:
            for v in B["V"]:
                rows.append(sum(1 << eid[x] for x in [("A", k, j, v), ("A", m.add(k, h), j, v), ("A", k, h, v), ("A", m.add(k, j), h, v)]))
        for k, j, h in B["F"]:
            for v in A["V"]:
                rows.append(sum(1 << eid[x] for x in [("B", v, k, j), ("B", v, m.add(k, h), j), ("B", v, k, h), ("B", v, m.add(k, j), h)]))
        for ka, ja in A["E"]:
            for kb, jb in B["E"]:
                rows.append(sum(1 << eid[x] for x in [("A", ka, ja, kb), ("A", ka, ja, m.add(kb, jb)), ("B", ka, kb, jb), ("B", m.add(ka, ja), kb, jb)]))
        # components via union-find on product vertices
        par = {}
        def find(x):
            par.setdefault(x, x)
            while par[x] != x: par[x] = par[par[x]]; x = par[x]
            return x
        for k, j in A["E"]:
            for v in B["V"]: par[find((k, v))] = find((m.add(k, j), v))
        for k, j in B["E"]:
            for v in A["V"]: par[find((v, k))] = find((v, m.add(k, j)))
        comps = len({find((a, b)) for a in A["V"] for b in B["V"]})
        rk = gf2_rank(rows); cyc = nE - nV + comps
        out.update(components=comps, cycle_space_dim=cyc, gf2_rank_of_faces=rk, faces_span_cycle_space=(rk == cyc))
    return out

if __name__ == "__main__":
    res = {}
    for rad, rank in ((3.0, True), (4.0, True), (8.0, False)):
        for tag, g2 in (("same_gamma", None), ("two_gammas", "alt")):
            g1 = m.gamma.copy()
            if g2 is None: g2v = g1
            else:
                PHI = (1 + 5 ** .5) / 2
                import importlib.util
                spec = importlib.util.spec_from_file_location("p", m.ROOT / "sources/originals/session-2026-12-01/paper3_compute.py")
                pm = importlib.util.module_from_spec(spec)
                import os; real = os.makedirs; os.makedirs = lambda *a, **k: None
                try: spec.loader.exec_module(pm)
                finally: os.makedirs = real
                g2v = pm.make_gamma_from_perp(0.3 * np.array([np.cos(2 * np.pi * PHI), np.sin(2 * np.pi * PHI ** 2)]))
            A = factor(rad, g1); B = A if g2 is None else factor(rad, g2v)
            c = product_counts(A, B, do_rank=rank)
            c.update(factor_vertices=[len(A["V"]), len(B["V"])], factor_links=[len(A["E"]), len(B["E"])], factor_faces=[len(A["F"]), len(B["F"])])
            res[f"radius{rad}_{tag}"] = c
            print(f"radius {rad} {tag}: V={c['vertices']} E={c['links']} F pure={c['faces_pure']} mixed={c['faces_mixed']} "
                  f"cubes={c['cubes']} 4-cells={c['four_cells']} chi={c['euler_characteristic_full_complex']} "
                  f"max faces/link={c['max_faces_per_link']} hist={c['faces_per_link_histogram']}"
                  + (f" comps={c['components']} cyc={c['cycle_space_dim']} rank={c['gf2_rank_of_faces']} span={c['faces_span_cycle_space']}" if rank else ""))
    out = ROOT / "research/evidence/PF_P0_Z8_PRODUCT_SET_2026_12_02.json"
    out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")

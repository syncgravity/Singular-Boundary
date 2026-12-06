"""Twisted-holonomy plaquette test on the Kogut-Susskind clusters (uses script 21).
Magnetic term of plaquette p:  w_p (2 - (e^{i th_p} T_p + e^{-i th_p} T_p^dagger)/2),  T_p = Tr U_p,  th_p = 2 pi k_p / 5,
k_p = C5 class of the plaquette (sum of the integer Z^5 coordinates of its base vertex, both factors for a mixed square, mod 5; my rule, built in script 14 as `pcls`).
FACT (checked in `validate`): T_p is Hermitian in the truncated basis (|T - T^dagger| ~ 1e-15), so the twist is exactly w_p cos(th_p) (2 - T_p) up to a constant energy 2 w_p (1 - cos th_p):
the gaps depend on the twist only through SIGNED weights w_p cos(th_p) (cos = 1, 0.309, -0.809, -0.809, 0.309 for k = 0..4). A U(1) phase cannot add anything beyond that. A non-central SU(2)
element g_p inserted in the loop would break Gauss's law at the base vertex, so it is not used.
NULL (fixed before any gap was read): the twist angles are permuted among plaquettes of the SAME KIND (pure with pure, mixed with mixed) inside the cluster, with the link/plaquette weights w_p left attached to their plaquettes;
`tw_pure` twists only pure squares (mixed untwisted) and permutes among pure; `tw_mixed` the reverse; `tw_all` twists all and permutes within each kind. NSEED permutations (default 10), so the multiset of cos(th) per kind is preserved exactly.
Run (repository root):  python3 research/verification/p0_z8/22_ks_twist_null.py validate | run [n] [Lmax]    env: KS_JMAX2 (default 2), KS_BASES (uniform,fib_all), KS_INVG2, KS_NSEED
"""
import sys, os, json, time, importlib.util, pathlib, itertools
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
def _load(name, fname):
    s = importlib.util.spec_from_file_location(name, str(HERE/fname)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
K21 = _load("ks21", "21_ks_j1.py"); K = K21.K
NSEED = int(os.environ.get("KS_NSEED", 10)); JM = int(os.environ.get("KS_JMAX2", 2))
INVG = [float(x) for x in os.environ.get("KS_INVG2", "0.8,1.6,2.5").split(",")]
BASES = os.environ.get("KS_BASES", "uniform,fib_all").split(","); TYPES = ("tw_all", "tw_pure", "tw_mixed")

def masks(kind_c, typ):
    return {"tw_all": np.ones(len(kind_c), bool), "tw_pure": kind_c == 0, "tw_mixed": kind_c == 1}[typ]
def theta_vec(k_c, kind_c, typ, perm_rng=None):
    th = 2*np.pi*np.asarray(k_c, float)/5; sel = masks(kind_c, typ); out = np.zeros(len(k_c))
    out[sel] = th[sel]
    if perm_rng is not None:
        for kd in (0, 1):
            idx = np.where(sel & (kind_c == kd))[0]
            out[idx] = out[perm_rng.permutation(idx)]
    return out

def validate():
    sys.path.insert(0, str(HERE)); ok = True
    lk, pq = [(0, 1), (1, 2), (3, 2), (0, 3)], [[(0, 1), (1, 1), (2, -1), (3, -1)]]
    for jm in (1, 2):
        R = K21.Reduced1(lk, pq, jm); R.prepare(); print(f"j cutoff {jm}: |T - T^dagger| = {abs(R.T[0]-R.T[0].conj().T).max():.1e}")
        for th in (2*np.pi/5, 4*np.pi/5):
            a = R.spectrum(1.0, [1.0], k=R.D, theta=[th]); b = R.spectrum(1.0, [np.cos(th)], k=R.D) + 2*(1-np.cos(th))
            f, gl = K21.full_space(lk, pq, 1.0, [1.0], jm, k=R.D, theta=[th])
            print(f"   theta={th:.3f}: twisted {np.round(a,6)}  signed-weight + constant {np.round(b,6)}  full space {np.round(f,6)}  diffs {abs(a-b).max():.1e} / {abs(a-f).max():.1e}")
            ok &= abs(a-b).max() < 1e-9 and abs(a-f).max() < 1e-7
    print("VALIDATION", "PASSED" if ok else "FAILED")

def run(n, Lmax):
    maxdim = int(os.environ.get("KS_MAXDIM", 150000)); cx, cp, kind, cl = K21.candidates(n, Lmax); res = []
    kcls = cx["pcls"]
    for ps, R in cl:
        R.jmax2 = JM
        if R.dimension() > maxdim: print("skip", ps); continue
        kind_c = np.array([kind[p] for p in ps]); k_c = np.array([kcls[p] for p in ps]); t0 = time.time(); R.prepare()
        rec = {"plaquettes": ps, "kinds": kind_c.tolist(), "k": k_c.tolist(), "D": R.D}
        for base in BASES:
            w = np.array(K.weights(base, ps, cp, kind))
            for g in INVG:
                g2 = 1/g; v = R.spectrum(g2, list(w), k=3); rec[f"{base}_untwisted_{g}"] = float(v[1]-v[0])
                for typ in TYPES:
                    sel = masks(kind_c, typ)
                    v = R.spectrum(g2, list(w), k=3, theta=list(theta_vec(k_c, kind_c, typ))); gt = float(v[1]-v[0])
                    nulls = []
                    for sd in range(NSEED):
                        th = theta_vec(k_c, kind_c, typ, np.random.default_rng(1000+sd)); v = R.spectrum(g2, list(w), k=3, theta=list(th)); nulls.append(float(v[1]-v[0]))
                    # trivial = no permutation can change anything (fewer than 2 distinct classes within every kind)
                    triv = all(len(set(k_c[sel & (kind_c == kd)])) < 2 for kd in (0, 1))
                    rec[f"{base}_{typ}_{g}"] = {"twist": gt, "nulls": nulls, "trivial": bool(triv)}
        res.append(rec); print(ps, "kinds", kind_c.tolist(), "k", k_c.tolist(), "D", R.D, f"({time.time()-t0:.0f}s)", flush=True)
        json.dump(res, open(f"ks_twist_n{n}_j{JM}_{'_'.join(BASES)}.json", "w"), indent=1)

def summary(path):
    d = json.load(open(path)); bases = sorted({k.split("_tw_")[0] for r in d for k in r if "_tw_" in k})
    for base in bases:
        for typ in TYPES:
            for g in INVG:
                diffs, sds, ranks, un = [], [], [], []
                for r in d:
                    x = r.get(f"{base}_{typ}_{g}")
                    if x is None or x["trivial"]: continue
                    nl = np.array(x["nulls"]); diffs.append(x["twist"]-nl.mean()); sds.append(nl.std()); ranks.append(((nl < x["twist"]).sum()+0.5*(nl == x["twist"]).sum())/len(nl))
                    un.append(x["twist"]-r[f"{base}_untwisted_{g}"])
                if diffs: print(f"{base:9s} {typ:9s} 1/g2={g}: clusters {len(diffs)}  twist-null mean {np.mean(diffs):+.3f}  null sd {np.mean(sds):.3f}  mean rank {np.mean(ranks):.2f}  twist-untwisted {np.mean(un):+.3f}")

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validate"
    if cmd == "validate": validate()
    elif cmd == "run": run(int(sys.argv[2]) if len(sys.argv) > 2 else 6, int(sys.argv[3]) if len(sys.argv) > 3 else 19)
    elif cmd == "summary": summary(sys.argv[2])

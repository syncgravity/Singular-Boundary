"""RG campaign `rg_inflation_m2` -- script 00: PRE-REGISTERED PLAN + feasibility table.  NO sweep is run by this script (2026-12-09; base: main at 1f4fd5e, PR #139 merged).

SCOPE GUARDRAIL: tests scale-refinement behaviour of zero-field single-particle spectral observables of the E8->H4 model-set graph across phi-inflation generations on FINITE patches.  It does not by itself establish
a continuum Yang-Mills limit, Osterwalder-Schrader reflection positivity, or a non-perturbative mass gap, and a 'scale-invariance candidate' below is NOT an RG fixed point of couplings.
Prior (already recorded, p2 Test 3 / script 04): D0 is scale-covariant exactly and trivially under I=(p,y)->(phi p, phi' y) (unit directions n_xy), M1^2=M1+I with det 1 verified to 1e-15; k1 over R=1.618,2.618,4.236 =
 0.370, 0.299, 0.262 and k4 = 0.231, 0.168, 0.139 -> NOT CONVERGING under the weak 3-point rule; 4 exact zero modes at every R <= 2.618 (R=4.236 not computed).  The mean degree also grows with R (35.8 at R=2.0, 37.5 at 2.618, 49.8 at 4.236),
 so part of that drift can be coordination growth: this campaign separates it.
LADDER (phi-steps; patch |x_par|<=R, same builder/LP window test as p2/p3):  series A: R = 1.0, 1.618, 2.618, 4.236 (N=1,121,961,7561; 6.854 predicted N~5e4 -> UNDETERMINED a priori);
 series B: R = 0.764, 1.236, 2.0, 3.236 (N=1,121,241 from p2 Test 3; R=3.236 estimated N~2e3 by R^4 scaling from R=2.618, +-20%; 5.236 predicted N~2e4 -> UNDETERMINED a priori, like A's 6.854).
 Every radius is run twice in the analysis: TOTAL patch and INTERIOR sample P = {sites with |x_par| <= R/phi^2} (distance >= 0.618 R from the boundary, so the same shell-depth fraction at every generation); the SHELL is the rest.
 Boundary fraction f_b = 1 - N_P/N is reported at every R, and bulk-vs-total drift is never mixed.
OBSERVABLES (smooth only; no sharp near-zero cutoff, n0 dropped).  For a patch with mean degree dbar the exact second moment is <E^2> = dbar/4 (each link block squares to 1/4), so use the dimensionless diffusion scale
 t~ in {0.25, 1, 4} with t = t~ / <E^2> = 4 t~/dbar (equal t~ = equal fraction of the spectral width across patches, removing the first-order coordination effect).
 k_tot(t~) = Tr exp(-t D0^2)/(4N);  k_P(t~) = Tr[P exp(-t D0^2)]/(4 N_P)  (P = interior projector);  k_shell likewise.  Dense eigh for N<=961 (exact, P by eigenvector weights); KPM (Jackson, NM=400, NV=1600, block
 Hutchinson with probes supported on P for k_P) for larger N.  KPM VALIDATION GATE (before any KPM radius is used): relative error vs dense <= 0.2% at R=2.0 and 2.618 for every t~ and for both k_tot and k_P; a t~ failing is dropped for KPM radii and declared so (as t=20 was).
 Secondary, REPORT-ONLY (no verdict): Atas ratio r and lowest levels at dense radii; Papers 2/3 graph-Laplacian spectral zeta ratio R(s=-1/2) as defined in p4 script 00.
COMPARATORS (matched size AND coordination, same Dirac construction, unit n_xy, zero field):
 C1 = Z^4 nearest-neighbour ball (degree 8); C2 = Z^4 ball with links |r|^2<=2 (bulk degree 32); each with the integer-radius ball whose N is closest to the E8 patch (mismatch >5% is recorded and the ratio flagged).
 Q_c(t~,R) = k_E8(t~,R)/k_Zc(t~,R), total and interior (Z^4 interior uses the same R/phi^2 fraction of its own radius).  Comparator ratios are the coordination-controlled flow variable.
SCALE-INVARIANCE-CANDIDATE CRITERIA (fixed now).  For each observable q in {k_tot(t~), k_P(t~), Q_c(t~)} and each series, with consecutive generations q_n: step shift delta_n = |q_{n+1}-q_n|/|q_{n+1}|.
 CANDIDATE: the last available step has delta < 2%, delta_last <= 0.5 delta_prev, and the sign of (q_{n+1}-q_n) is the same as the previous step's (monotone approach), in BOTH series.
 DRIFTING: delta_last >= 2% with the sign constant over >=2 steps and delta_last > 0.5 delta_prev.   OSCILLATING: the sign alternates (discrete shell counts / commensurability).   INDETERMINATE: fewer than 3 generations, or a radius undetermined.
 A verdict is per (observable, t~, region); no pooling.  Direct statement: three or four points is weak evidence; labels only, no extrapolation to R->infinity.
STOP RULES (fixed now): dense eigh only for dim=4N<=4000 with 600 s wall-clock per radius; KPM only for N<=8000 with 7200 s wall-clock and 6 GB RSS (the R=4.236 shift-invert OOM-killed at 7 GB in p2, so no shift-invert here);
 a radius exceeding a stop rule is recorded UNDETERMINED with the reason and the verdict uses the radii that finished.  Zero-mode counts via exact methods are reported only where dense eigh ran.
Usage: python3 00_rg_inflation_plan.py   (prints the feasibility table; run scripts 01+ (not yet written) only after this plan is merged)
"""
import json
PHI=(1+5**.5)/2
KNOWN={1.0:1,0.764:1,1.236:121,1.618:121,2.0:241,2.618:961,4.236:7561}
def feas():
    rows=[]
    for series,Rs in (("A",(1.0,1.618,2.618,4.236,6.854)),("B",(0.764,1.236,2.0,3.236,5.236))):
        for R in Rs:
            N=KNOWN.get(round(R,3));est=False
            if N is None:
                ks=[k for k in KNOWN if k<R and KNOWN[k]>1];k0=max(ks);N=int(round(KNOWN[k0]*(R/k0)**4));est=True
            dim=4*N;path="dense eigh" if dim<=4000 else ("KPM" if N<=8000 else "UNDETERMINED (N>8000, no solver within stop rules)")
            rows.append(dict(series=series,R=R,N=N,N_estimated=est,dim=dim,path=path,Rin=round(R/PHI**2,3)))
    return rows
if __name__=="__main__":
    for r in feas():print(r)
    json.dump(feas(),open("rg_inflation_feasibility.json","w"),indent=1)

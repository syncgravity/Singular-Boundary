"""AMENDMENT 2026-12-12 (made after the first R2 runs, before any verdict): strata whose Omega is constant to 1e-9 are dropped.  The first version tested ptp(Omega) > 0 and therefore counted strata whose Omega differs only by 1e-16 rounding noise (Omega is exactly constant on each G-orbit shell); every stratified result produced with the first version (first runs of 14, 15, 16) is VOID.
Shared statistics for E8-X-GRAV-R2 (scripts 14-16): stratified (within exact degree / volume strata) dependence tests.
Pre-registered criteria (fixed before any R2 run; the same rule is applied to every observable):
 RESOLVED  : n-weighted mean within-stratum Spearman rho(Q, Omega) over strata with n >= 30 has |rho| >= 0.15, permutation p < 0.01 (2000 permutations of Omega inside strata, seed 20261212),
             at least 75% of the strata with n >= 50 have the same sign as the mean, and the sign is the same in the inner and outer shell halves of the sample (split at the median |x|).
 BOUNDED   : |rho| < 0.10 (with at least 3 strata of n >= 30).
 otherwise : MIXED (neither criterion).
Verdict for E8-X-GRAV-R2: 'Confirmed' if any PRIMARY observable is RESOLVED; 'Refuted-Bounded' if every PRIMARY observable is BOUNDED; otherwise 'Inconclusive (mixed)'.
PRIMARY observables: Regge scalar curvature (alpha = 0), Ollivier-Ricci kappa on the Delaunay 1-skeleton (alpha = 0), the exact fourth-moment ratio m4/m2^2 of D0, the N_a N^a perpendicular gradient (variant P1), the small-t heat-kernel slope."""
import numpy as np
from scipy.stats import spearmanr
def strat_rho(q,om,strata,min_n=30):
    out=[]
    for s in np.unique(strata):
        m=strata==s
        if m.sum()>=min_n and np.ptp(q[m])>0 and np.ptp(om[m])>1e-9:out.append((s,int(m.sum()),float(spearmanr(q[m],om[m])[0])))
    return out
def wmean(res):
    n=np.array([r[1] for r in res],float);r=np.array([r[2] for r in res]);return float((n*r).sum()/n.sum()) if len(n) else float("nan")
def strat_test(q,om,strata,shell,nperm=2000,seed=20261212,min_n=30):
    q=np.asarray(q,float);om=np.asarray(om,float);ok=np.isfinite(q)&np.isfinite(om);q,om,strata,shell=q[ok],om[ok],np.asarray(strata)[ok],np.asarray(shell)[ok]
    res=strat_rho(q,om,strata,min_n);rho=wmean(res)
    if not res:return dict(status="NO_STRATA")
    rng=np.random.default_rng(seed);idx={s:np.where(strata==s)[0] for s,_,_ in res};cnt=0
    ranks={s:None for s in idx}
    for _ in range(nperm):
        tot=0.;nn=0
        for s,n,_r in res:
            ii=idx[s];tot+=n*spearmanr(q[ii],rng.permutation(om[ii]))[0];nn+=n
        if abs(tot/nn)>=abs(rho)-1e-15:cnt+=1
    p=(cnt+1)/(nperm+1)
    big=[r for r in res if r[1]>=50];sgn=float(np.mean([np.sign(r[2])==np.sign(rho) for r in big])) if big else float("nan")
    med=np.median(shell);halves=[]
    for h in (shell<=med,shell>med):
        rr=strat_rho(q[h],om[h],strata[h],15);halves.append(wmean(rr) if rr else float("nan"))
    same=bool(np.all(np.sign(halves)==np.sign(rho)))
    st="RESOLVED" if (abs(rho)>=0.15 and p<0.01 and sgn>=0.75 and same) else ("BOUNDED" if (abs(rho)<0.10 and len(res)>=3) else "MIXED")
    return dict(status=st,rho_weighted=rho,perm_p=p,n_strata=len(res),n_in_strata=int(sum(r[1] for r in res)),sign_consistency=sgn,half_rho=halves,strata=[dict(stratum=float(s) if np.isscalar(s) else str(s),n=n,rho=r) for s,n,r in res][:40])

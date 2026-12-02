import numpy as np, itertools
phi=(1+5**.5)/2
# H4 Coxeter system, diagram 5-3-3: Gram = -cos(pi/m)
m={(0,1):5,(1,2):3,(2,3):3}
G=np.eye(4)
for (i,j),k in m.items(): G[i,j]=G[j,i]=-np.cos(np.pi/k)
Lc=np.linalg.cholesky(G); V=Lc  # rows: unit simple roots with Gram G
S=[np.eye(4)-2*np.outer(v,v) for v in V]
c=S[0]@S[1]@S[2]@S[3]
ev=np.linalg.eigvals(c); ang=sorted(np.round(np.angle(ev)/(2*np.pi)*30,6))
print("Coxeter element eigen-exponents (x/30):",ang)
# generate group
key=lambda M:tuple(np.round(M.ravel(),5))
seen={key(np.eye(4)):np.eye(4)}; fr=[np.eye(4)]
while fr:
    nf=[]
    for g in fr:
        for s in S:
            h=g@s; k=key(h)
            if k not in seen: seen[k]=h; nf.append(h)
    fr=nf
print("group order",len(seen))
# order-5 elements: eigenvalue angle multisets (in units of 1/5)
from collections import Counter
cnt=Counter()
for g in seen.values():
    if np.allclose(np.linalg.matrix_power(g,5),np.eye(4),atol=1e-6) and not np.allclose(g,np.eye(4),atol=1e-6):
        a=tuple(sorted(np.round(np.abs(np.angle(np.linalg.eigvals(g)))/(2*np.pi)*5,4)))
        cnt[a]+=1
for a,n in cnt.items(): print("order-5 eigen-angles (units 2pi/5):",a,"count",n)

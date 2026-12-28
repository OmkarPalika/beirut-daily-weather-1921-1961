# date check by physics: humidity (page 2) must match vapour pressure / saturation pressure at that hour's temperature (page 1 from 1929)
import json,numpy as np
from common import *
A={(k,n,r):v for k,n,r,v,w in json.load(open("accepted.json"))["out"] if v}
ms=sorted({k[:7] for k,_,_ in A}); units={};bad=[];res=[]
for y in ms:
    D=nd(y+"_1"); f=lambda n,r:next((float(A[y+s,n,r]) for s in("_1","_2") if (y+s,n,r) in A),None)
    def err(tl,hl,u):
        e=[]
        for r in range(D):
            for j in "123":
                if not(0<=r+tl<D and 0<=r+hl<D): continue
                t,v,h=f("t"+j,r+tl),f("v"+j,r),f("h"+j,r+hl)
                if None not in(t,v,h): e.append(abs(100*v/u/es(t)-h))
        return (np.median(e),len(e)) if len(e)>15 else (99,0)
    u=min((1,1.3332),key=lambda u:err(0,0,u)[0]); units[y]="mm" if u==1 else "mbar"
    e0,n=err(0,0,u); T={l:err(l,0,u)[0] for l in range(-6,7)}; H={l:err(0,l,u)[0] for l in range(-6,7)}
    res.append(e0)
    if n==0 or min(T,key=T.get)!=0 or min(H,key=H.get)!=0 or e0>2.5: bad.append((y,n,round(e0,1),min(T,key=T.get),min(H,key=H.get)))
print("months",len(ms),"median mismatch in humidity points",round(float(np.median(res)),2),"| months failing date check",len(bad)); print(*bad,sep="\n")
c=[(m,units[m]) for i,m in enumerate(ms) if i==0 or units[m]!=units[ms[i-1]]]; print("vapour unit changes",c[:20])

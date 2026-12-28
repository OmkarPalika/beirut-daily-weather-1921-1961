import json,numpy as np
from common import *
from decide3 import greedy
K=[tuple(k) for k in json.load(open("keys.json"))];Z=np.load("lp.npz");A=dict(zip(K,greedy(Z["main"].astype("float32"))[0]));O=dict(zip(K,greedy(Z["out"].astype("float32"))[0]))
J={(k,n,r):v for k,n,r,v,w in json.load(open("accepted.json"))["out"]}
X=[]
for q in K:
    if q[1] in("w1","w2","w3") and q[2]<nd(q[0]) and A[q]==O[q] and ok(q[1],A[q]):
        t,v,h=(day(J,q[0],c+q[1][1],q[2]) for c in "tvh")
        if t and v and h: X.append((float(t),float(A[q]),float(v),float(h),int(q[0][:4]),int(q[1][1])))
X=np.array(X);t,w,v,h=X[:,:4].T;E=lambda x:4.5825*np.exp(17.27*x/(x+237.3))
print(len(X),"h vs v/es(t):",np.percentile(100*v/E(t)-h,[5,25,50,75,95]).round(2))
d=237.3/(17.27/np.log(v/4.5825)-1);dep=t-d
g=dep/np.maximum(t-w,.1)
for lo in range(6,34,3):
    m=(t>=lo)&(t<lo+3)&(t-w>1)
    if m.sum()>50: print("t",lo,"n",m.sum(),"(t-dew)/(t-wet)",np.percentile(g[m],[5,25,50,75,95]).round(3),"psychro coef",np.percentile(((E(w)-v)/(t-w))[m],[5,25,50,75,95]).round(3))
# is the table a clean function of (t,w)? compare readings with near-identical t and w
from collections import defaultdict
D=defaultdict(list)
for a,b,c in zip(t,w,v): D[a,b].append(c)
s=[np.ptp(x) for x in D.values() if len(x)>2];print("same t and w: spread of v",np.percentile(s,[25,50,75,90]).round(2),len(s)); print([(k,sorted(x)) for k,x in D.items() if len(x)>6][:8])

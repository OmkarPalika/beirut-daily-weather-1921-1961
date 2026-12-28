import json,numpy as np,re
from collections import Counter,defaultdict
from common import *
from decide3 import greedy
K=[tuple(k) for k in json.load(open("keys.json"))];Z=np.load("lp.npz");a,ca=greedy(Z["main"].astype("float32"));o,co=greedy(Z["out"].astype("float32"));A=dict(zip(K,a));O=dict(zip(K,o));C=dict(zip(K,np.exp(co)))
J={(k,n,r):v for k,n,r,v,w in json.load(open("accepted.json"))["out"]}
R=defaultdict(list)
for q in K:
    if q[1] in("w1","w2","w3") and q[2]<nd(q[0]) and A[q]==O[q] and ok(q[1],A[q]):
        t,v=day(J,q[0],"t"+q[1][1],q[2]),day(J,q[0],"v"+q[1][1],q[2])
        if t and v: R[q[0][:4]].append((float(t)-float(A[q]),es(float(A[q]))-float(v)))
for y,x in sorted(R.items()):
    x=np.array(x);s=np.median(x[:,1]/np.maximum(x[:,0],.5));e=x[:,1]-s*x[:,0];print(y,len(x),"coef",round(s,3),"resid pct",np.percentile(e,[5,25,50,75,95]).round(2), "at .5", np.percentile(x[:,1]-.5*x[:,0],[25,50,75]).round(2))
for n in("rain","wind"):
    q=[k for k in K if k[1]==n and k[2]<nd(k[0]) and k not in J]; print(n,len(q),"disagree",sum(A[k]!=O[k] for k in q),"illegal",sum(not ok(n,A[k]) for k in q),"conf",np.percentile([C[k] for k in q],[10,50,90]).round(2),[(k[0],k[2]+1,A[k],O[k],round(float(C[k]),2)) for k in q[::max(1,len(q)//25)]])

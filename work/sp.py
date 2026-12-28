import json,numpy as np
from PIL import Image
from collections import Counter
from common import *
from fit import splice
if __name__=="__main__":
    M,K,X=load();IX={k:i for i,k in enumerate(K)}
    L={(a,b,c):v for a,b,c,v in json.load(open("lab.json"))}
    P={k:v for k,v in L.items() if k[1] not in SOLO and k[2]<nd(k[0])}
    Y,T,s=splice(X,K,P,IX,seed=0);print(len(Y),"cells from",len(set(s)),"pages of",len(M),Counter(x[:3] for x in set(s)))
    j=np.random.default_rng(0).choice(len(Y),60,False);print([T[i] for i in j])
    im=np.concatenate([np.concatenate([np.pad(Y[j[r*6+c]],2,constant_values=128) for c in range(6)],1) for r in range(10)]);Image.fromarray(im).save("x_sp.png")
    print("labels rain/wind",Counter((k[1],len(v)) for k,v in L.items() if k[1] in("rain","wind") and k[2]<nd(k[0])))
    A={tuple(q[:3]) for q in json.load(open("accepted.json"))["out"]}
    bad=[]
    for k,m in M.items():
        c=[(k,n,r) in A for i,n in enumerate(m["names"]) if n not in("rain","wind") for r in range(nd(k)) if m["rows"][i][r]]
        nocell=sum(m["rows"][i][r] is None for i,n in enumerate(m["names"]) if n!="rain" for r in range(nd(k)))
        if np.mean(c)<.95 or nocell>3: bad.append((k,round(100*np.mean(c)),nocell))
    print(len(bad),bad)

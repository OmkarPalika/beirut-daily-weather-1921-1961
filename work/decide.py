# Decides which readings to accept. Rules fixed before scoring:
#  A  row's three readings average to the printed mean
#  B  one digit-level repair makes A true and is clearly the likeliest repair
#  C  whole column averages (or sums) to the printed monthly figure
#  D  no row or column proof: two independent readers agree, high confidence, shape legal, physically possible
#  E  no ink: accepted as blank
import json,itertools,sys,numpy as np,torch
from train import M,GR,ok,group_ok,CH
def beam(lp,w=16):
    B=[("",0.0,False)]                      # slots run right to left; once empty, stays empty
    for t in range(lp.shape[0]):
        N=[]
        for s,p,end in B:
            N.append((s,p+lp[t,0],True))
            if not end: N+=[(CH[c-1]+s,p+lp[t,c],False) for c in range(1,12) if lp[t,c]>-10]
        B=sorted(N,key=lambda x:-x[1])[:w]
    return [(s,float(p)) for s,p,_ in B]
def run():
    D=torch.load("lp0.pt"); keys=[tuple(k) for k in D["keys"]]; lp=torch.stack(D["lp"]).logsumexp(0)-np.log(len(D["lp"])); lp=lp.numpy()
    C={k:beam(lp[i]) for i,k in enumerate(keys)}; r1=json.load(open("read1.json")); out={}; prov={}
    for k in M:
        N=M[k]["names"]; nd=30 if k.startswith("1949-04") else 31
        for g in GR:
            if not all(n in N for n in g): continue
            for r in range(nd):
                if not all((k,n,r) in C for n in g): continue
                c=[[x for x in C[k,n,r] if ok(n,x[0])][:6] for n in g]
                if not all(c): continue
                s=[x[0][0] for x in c]
                if group_ok(g,s): why="A"
                else:
                    z=sorted(((sum(x[1] for x in q),[x[0] for x in q]) for q in itertools.product(*c) if group_ok(g,[x[0] for x in q])),key=lambda x:-x[0])
                    if not z: continue
                    base=sum(x[0][1] for x in c); ch=sum(a!=b for a,b in zip(z[0][1],s))
                    if ch>1 or base-z[0][0]>7 or (len(z)>1 and z[0][0]-z[1][0]<2): continue
                    s=z[0][1]; why="B"
                for n,v in zip(g,s): out[k,n,r]=v; prov[k,n,r]=why
        best=lambda n,r:next((x for x in C.get((k,n,r),[]) if ok(n,x[0])),None)
        for i,n in enumerate(N):
            v=[out.get((k,n,r)) or (best(n,r) or ("",0))[0] for r in range(nd)]; ink=[M[k]["rows"][i][r] is not None for r in range(nd)]
            tot=C.get((k,n,nd),[("",0)])[0][0]
            for r in range(nd):
                if not ink[r]: out[k,n,r]=""; prov[k,n,r]="E"
            if n in("tx","tn","sun","wind","w1","w2","w3","rain","t1","t2","t3","tm","v1","v2","v3","vm","h1","h2","h3","hm"):
                try: T=float(tot); X=[float(x) for x,q in zip(v,ink) if q]
                except ValueError: T=None
                if T is not None and (len(X)>=nd-1):
                    tol=.051 if "." in tot and len(tot.split(".")[1])==1 else .0076
                    if abs(np.mean(X)-T)<=tol:
                        for r in range(nd):
                            if ink[r] and (k,n,r) not in prov: out[k,n,r]=v[r]; prov[k,n,r]="C"
            for r in range(nd):
                if (k,n,r) in prov or n[0] in "ptvh" and n not in("tx","tn","tg"): continue
                b=best(n,r)
                if b and b[1]>np.log(.97) and r1[k].get(n,[["",0]]*40)[r][0].strip(".")==b[0]:
                    x=float(b[0]); t=[float(out[k,m,r]) for m in("t1","t2","t3") if out.get((k,m,r))]
                    if n=="tx" and t and x<max(t)-.3 or n=="tn" and t and x>min(t)+.3: continue
                    out[k,n,r]=b[0]; prov[k,n,r]="D"
    return C,out,prov
if __name__=="__main__":
    from collections import Counter
    C,out,prov=run(); pop=[(k,n,r) for k in M for n in M[k]["names"] for r in range(30 if k.startswith("1949-04") else 31)]
    ink=[p for p in pop if M[p[0]]["rows"][M[p[0]]["names"].index(p[1])][p[2]]]
    print("daily cells",len(pop),"with a number",len(ink),"accepted numbers",sum(p in prov for p in ink),f"= {100*sum(p in prov for p in ink)/len(ink):.1f}%",Counter(prov.values()))
    for k in M: 
        z=[p for p in ink if p[0]==k]; print(k,len(z),f"{100*sum(p in prov for p in z)/len(z):.0f}%",{n:sum(p[1]==n and p not in prov for p in z) for n in M[k]["names"] if any(p[1]==n and p not in prov for p in z)})
    json.dump(dict(out=[[*k,v,prov[k]] for k,v in out.items()]),open("accepted.json","w"))

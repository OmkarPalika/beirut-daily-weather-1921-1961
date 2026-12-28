# Version 2. "Outside" reader = trained without ever seeing that bulletin. Rules frozen before the second answer key is drawn.
#  A row average holds AND both readers agree on the cell      B row average holds after one repair both readers rate likely
#  C column matches printed monthly figure AND readers agree   D both readers agree, outside confidence over a threshold set on proven rows, physically possible
#  E no ink: blank
import json,itertools,numpy as np,torch
from collections import Counter
from train import M,GR,ok,group_ok,CH
from decide import beam
D=torch.load("lp0.pt"); keys=[tuple(k) for k in D["keys"]]; F=[torch.load(f"fold{i}.pt") for i in(0,1)]
main=D["lp"][0].numpy(); fl=[f["lp"].numpy() for f in F]; out_i=[0 if k[0][:7] in F[0]["held"] else 1 for k in keys]
fold=np.stack([fl[o][i] for i,o in enumerate(out_i)])
Cm={k:beam(main[i]) for i,k in enumerate(keys)}; Cf={k:beam(fold[i]) for i,k in enumerate(keys)}; Cj={k:beam((main[i]+fold[i])/2) for i,k in enumerate(keys)}
def best(C,k): return next(((s,p) for s,p in C.get(k,[]) if ok(k[1],s)),("",-99))
nd=lambda k:30 if k.startswith("1949-04") else 31
proven={}
for k in M:
    for g in GR:
        if all(n in M[k]["names"] for n in g):
            for r in range(nd(k)):
                if all((k,n,r) in Cm for n in g):
                    s=[best(Cm,(k,n,r))[0] for n in g]
                    if all(s) and group_ok(g,s): proven.update({(k,n,r):v for n,v in zip(g,s)})
# threshold: lowest outside-confidence at which outside reading matches proven value at least 99.7% of the time
z=sorted(((best(Cf,k)[1],best(Cf,k)[0]==v) for k,v in proven.items()),reverse=True); th=0;good=0
for i,(p,o) in enumerate(z,1):
    good+=o
    if i>200 and good/i>=.997: th=p
print("outside reader vs proven cells:",round(100*good/len(z),2),"% of",len(z),"| threshold",round(float(np.exp(th)),3),"covers",round(100*sum(p>=th for p,_ in z)/len(z)),"%")
out={};prov={}
for k in M:
    N=M[k]["names"]
    for g in GR:
        if not all(n in N for n in g): continue
        for r in range(nd(k)):
            if not all((k,n,r) in Cj for n in g): continue
            m=[best(Cm,(k,n,r))[0] for n in g]; f=[best(Cf,(k,n,r))[0] for n in g]
            if m==f and all(m) and group_ok(g,m): s=m;why="A"
            else:
                c=[[x for x in Cj[k,n,r] if ok(n,x[0])][:6] for n in g]
                if not all(c): continue
                q=sorted(((sum(x[1] for x in y),[x[0] for x in y]) for y in itertools.product(*c) if group_ok(g,[x[0] for x in y])),key=lambda x:-x[0])
                if not q or sum(x[0][1] for x in c)-q[0][0]>5: continue
                s=q[0][1]; alt=q[1][0] if len(q)>1 else -99; why="B"
                if q[0][0]-alt<1.5:            # which cell is in doubt? keep the settled ones only
                    for j,n in enumerate(g):
                        if m[j]==f[j]==s[j] and all(y[1][j]==s[j] for y in q if q[0][0]-y[0]<1.5): out[k,n,r]=s[j];prov[k,n,r]="B"
                    continue
            for n,v in zip(g,s): out[k,n,r]=v;prov[k,n,r]=why
    for i,n in enumerate(N):
        ink=[M[k]["rows"][i][r] is not None for r in range(nd(k))]; v=[out.get((k,n,r)) or best(Cj,(k,n,r))[0] for r in range(nd(k))]
        for r in range(nd(k)):
            # only rain is left blank on single days; elsewhere a lone gap means a missed number, so leave it undecided
            if not ink[r] and (n=="rain" or not any(ink)): out[k,n,r]="";prov[k,n,r]="E"
        T=[Cx.get((k,n,nd(k)),[("",0)])[0][0] for Cx in(Cm,Cf)]; X=[float(x) for x,q in zip(v,ink) if q and x]; hit=False
        if n[0]!="p" and len(X)==nd(k):
            for t in set(T):
                try: hit|=abs(np.mean(X)-float(t))<=(.0076 if len(t.split(".")[-1])==2 else .051)
                except ValueError: pass
        for r in range(nd(k)):
            if (k,n,r) in prov or not ink[r]: continue
            a,b=best(Cm,(k,n,r)),best(Cf,(k,n,r))
            if a[0]!=b[0] or not a[0]: continue
            if hit: out[k,n,r]=a[0];prov[k,n,r]="C";continue
            if n in("tx","tn","tg","sun","wind","rain","w1","w2","w3") and b[1]>=th:
                x=float(a[0]); t=[float(out[k2,m,r]) for k2 in(k,k[:-1]+"1",k[:-1]+"2") for m in("t1","t2","t3") if out.get((k2,m,r))]
                if n=="tx" and t and x<max(t)-.3 or n=="tn" and t and x>min(t)+.3: continue
                if n[0]=="w" and n!="wind" and out.get((k,"t"+n[1],r)) and x>float(out[k,"t"+n[1],r])+.05: continue
                if n=="sun" and x>14.5: continue
                out[k,n,r]=a[0];prov[k,n,r]="D"
if __name__=="__main__":
    ink=[(k,n,r) for k in M for i,n in enumerate(M[k]["names"]) for r in range(nd(k)) if M[k]["rows"][i][r]]
    print("numbers",len(ink),"accepted",sum(p in prov for p in ink),f"= {100*sum(p in prov for p in ink)/len(ink):.1f}%",Counter(prov.values()))
    print("set aside by column",Counter(p[1] for p in ink if p not in prov).most_common()); print("by page",{k:sum(p[0]==k and p not in prov for p in ink) for k in M})
    json.dump(dict(out=[[*k,v,prov[k]] for k,v in out.items()]),open("accepted.json","w"))

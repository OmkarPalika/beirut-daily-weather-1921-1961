# Acceptance rules, full run. main = reader taught on every month; out = reader never shown that month.
#  A row average adds up and both readers agree        F wet bulb agrees with same-hour temperature and vapour pressure, readers agree
#  B row average adds up after repairing one cell that at least one reader doubted
#  N readers both sure of every cell in the row, but the printed average does not add up: kept as printed
#  C column average/sum equals the printed monthly figure, readers agree
#  D readers agree, outside reader above a confidence set on proven cells, physically possible, format fits the column
#  E no ink: blank (rain, or a wholly empty column)
import sys,json,itertools,numpy as np
from collections import Counter,defaultdict
from multiprocessing import Pool
from common import *
def beam(lp,w=12):
    B=[("",0.0,False)]
    for t in range(SL):
        N=[]
        for s,p,end in B:
            N.append((s,p+lp[t,0],True))
            if not end: N+=[(CH[c-1]+s,p+lp[t,c],False) for c in range(1,12) if lp[t,c]>-10]
        B=sorted(N,key=lambda x:-x[1])[:w]
    return [(s,float(p)) for s,p,_ in B]
def beams(a): return [beam(x) for x in a]
def greedy(lp):
    a=lp.argmax(2); p=lp.max(2).sum(1); return ["".join(CH[c-1] for c in r[::-1] if c) for r in a],p.astype(float)
RX["r"]=re.compile(r"\d{1,3}\.\d{1,3}"); TR=float(np.log(.6))      # rain and wind: own readers, own confidence bar
if __name__=="__main__":
    M={}
    for f in sorted(glob.glob("p/*_[12].npz")):
        z=np.load(f)
        if len(z["K"]): M[f.replace("\\","/")[2:-4]]=json.loads(str(z["m"]))
    K=[tuple(k) for k in json.load(open("keys.json"))]; lm=np.load("main.npz")["lp"].astype("float32"); O=[np.load(f"out{h}.npz") for h in(0,1)]; lo=np.where(O[0]["held"][:,None,None],O[0]["lp"],O[1]["lp"]).astype("float32"); IX={k:i for i,k in enumerate(K)}; M={k:m for k,m in M.items() if any((k,m["names"][0],r) in IX for r in range(31))}
    gm,pm=greedy(lm); go,po=greedy(lo); a=dict(zip(K,gm)); o=dict(zip(K,go)); ca=dict(zip(K,pm)); co=dict(zip(K,po)); PA=proven(M,a)
    Q=[np.load(f"rw{h}.npz") for h in(0,1)]; J=Q[0]["J"]; from hashlib import md5; hf=np.array([md5(K[i][0][:7].encode()).digest()[0]&1 for i in J])
    for dic,cd,side in((o,co,hf),(a,ca,1-hf)):          # o = the reader that never saw this month
        g,p=greedy(np.where(side[:,None,None]==0,Q[0]["lp"],Q[1]["lp"]).astype("float32"))
        for i,x,y in zip(J,g,p): dic[K[i]]=x; cd[K[i]]=float(y)
    z=sorted(((co[k],o[k]==v) for k,v in PA.items()),reverse=True); g=0;th=0
    for i,(p,q) in enumerate(z,1):
        g+=q
        if i>200 and g/i>=.9990: th=p
    print("outside reader right on",round(100*g/len(z),2),"% of",len(z),"proven cells | threshold",round(float(np.exp(th)),3),"covers",round(100*np.mean([p>=th for p,_ in z]),1),"%")
    agree=lambda q:a.get(q)==o.get(q) and bool(a.get(q)) and ok(q[1],a[q])
    bar=lambda q:TR if q[1] in("rain","wind") else th
    sure=lambda q:agree(q) and co[q]>=bar(q) and ca[q]>=bar(q)
    empty=lambda q:q in IX and a[q]==o[q]=="" and co[q]>=TR and ca[q]>=TR
    out={};why={}
    # rows
    todo=[]
    for k,m in M.items():
        for g in GR:
            if g[0] not in m["names"]: continue
            for r in range(nd(k)):
                q=[(k,n,r) for n in g]
                if any(x not in IX for x in q): continue
                if all(agree(x) for x in q) and group_ok(g,[a[x] for x in q]):
                    for x in q: out[x]=a[x];why[x]="A"
                else: todo.append((g,q))
    need=sorted({IX[x] for g,q in todo for x in q}); lj=(lm+lo)/2
    with Pool(8) as p: R=[b for c in p.map(beams,[lj[need[i:i+400]] for i in range(0,len(need),400)]) for b in c]
    BM={K[i]:b for i,b in zip(need,R)}; print("rows needing repair",len(todo))
    for g,q in todo:
        s=[sure(x) for x in q]
        if all(s):
            for x in q: out[x]=a[x];why[x]="N"
            continue
        # cells both readers are sure of are fixed; the rest may take any likely reading
        c=[[(a[x],0.0)] if t else [y for y in BM[x] if ok(x[1],y[0])][:6] for x,t in zip(q,s)]
        for x,t in zip(q,s):
            if t: out[x]=a[x];why[x]="D"
        if not all(c): continue
        v=sorted(((sum(y[1]-w[0][1] for y,w in zip(t,c)),[y[0] for y in t]) for t in itertools.product(*c) if group_ok(g,[y[0] for y in t])),key=lambda t:-t[0])
        if v and v[0][0]>-4 and (len(v)==1 or v[0][0]-v[1][0]>1.5):
            for x,y in zip(q,v[0][1]): 
                if x not in out: out[x]=y;why[x]="B"
    # monthly figures
    val=lambda k,n,r:out.get((k,n,r)) or (a[k,n,r] if agree((k,n,r)) else None)
    flag={}
    for k,m in M.items():
        D=nd(k)
        for i,n in enumerate(m["names"]):
            ink=[m["rows"][i][r] is not None for r in range(D)]
            for r in range(D):
                if not ink[r] and (n=="rain" or not any(ink)) or n=="rain" and empty((k,n,r)): out[k,n,r]="";why[k,n,r]="E"
            t=total(M,{(k,n,r):val(k,n,r) for r in range(D)},k,n) if n!="rain" else (lambda v:None if None in v or not any(v) else sum(float(x) for x in v if x)/D)([out.get((k,n,r)) or (a[k,n,r] if agree((k,n,r)) else None) if out.get((k,n,r))!="" else "" for r in range(D)]); hit=None
            if t is not None:
                for y in {a.get((k,n,D)),o.get((k,n,D))}:
                    if n=="rain" and y and re.fullmatch(r"\d+\.\d+",y): e=min(abs(t-float(y)),abs(t*D-float(y))); hit=bool(hit) or e<=.0062; continue
                    if y and re.fullmatch(r"\d+(\.\d+)?",y): e=abs(t-float(y))<=(.0062 if len(y.split(".")[-1])==2 and "." in y else .051 if "." in y else .51); hit=bool(hit) or e
                if hit is False and not(agree((k,n,D)) or (a.get((k,n,D))==o.get((k,n,D)) and co[k,n,D]>=th)): hit=None       # the printed figure itself was unclear
            flag[k,n]=hit
            if n not in SOLO: continue
            V=[a[k,n,r] for r in range(D) if agree((k,n,r))]; fmt=Counter(len(v.split(".")[1]) if "." in v else 0 for v in V); mode=fmt.most_common(1)[0][0] if fmt else None; med=np.median([float(v) for v in V]) if V else 0
            for r in range(D):
                q=(k,n,r)
                if q in out or not agree(q): continue
                x=float(a[q])
                if hit: out[q]=a[q];why[q]="C";continue
                if n[0]=="w" and n!="wind":
                    T,W=day(out,k,"t"+n[1],r),day(out,k,"v"+n[1],r)
                    if T and W:
                        if x<=float(T)+.05 and abs(wet_resid(float(T),x,float(W)))<.3: out[q]=a[q];why[q]="F"
                        continue          # physics disagrees: leave for a person
                    if T and x>float(T)+.05: continue
                if not sure(q): continue
                if n in("rain","wind","sun","tx","tn","w1","w2","w3") and (len(a[q].split(".")[1]) if "." in a[q] else 0)!=mode: continue
                T=[float(v) for v in(day(out,k,"t%d"%j,r) for j in(1,2,3)) if v]
                if n=="tx" and T and x<max(T)-.3 or n=="tn" and T and x>min(T)+.3: continue
                if n in("tx","tn") and abs(x-med)>14 or n=="sun" and x>14.5 or n=="wind" and not 5<=x<=2000: continue
                out[q]=a[q];why[q]="D"
    num=[(k,m["names"][i],r) for k,m in M.items() for i in range(len(m["names"])) for r in range(nd(k)) if m["rows"][i][r]]
    print("pages",len(M),"numbers",len(num),"accepted",sum(q in out for q in num),f"= {100*np.mean([q in out for q in num]):.1f}%",Counter(why.values()))
    c=defaultdict(lambda:[0,0])
    for q in num: c[q[1]][0]+=1;c[q[1]][1]+=q in out
    print("accepted by column"," ".join(f"{n}:{100*y/x:.0f}" for n,(x,y) in c.items()))
    c=defaultdict(lambda:[0,0])
    for q in num: c[q[0]][0]+=1;c[q[0]][1]+=q in out
    print("worst pages",[(k,round(100*y/x)) for k,(x,y) in sorted(c.items(),key=lambda t:t[1][1]/t[1][0])[:16]])
    print("monthly figure check",Counter(flag.values()),"by column",{n:Counter(v for (k,m),v in flag.items() if m==n)[False] for n in c0} if (c0:=sorted({n for _,n in flag})) else "")
    lab=[[*q,v] for q,v in out.items() if q[1] in("rain","wind") and flag[q[:2]] and why[q]=="C" or q[1]=="rain" and v=="" and q in IX]; json.dump(lab,open("rwlab.json","w")); print("rain/wind numbers proven by monthly figure",len(lab))
    json.dump(dict(out=[[*q,v,why[q]] for q,v in out.items()],flag=[[*q,v] for q,v in flag.items()]),open("accepted.json","w"))

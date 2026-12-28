import json,re,glob,calendar,math,numpy as np
CH="0123456789."; SL=6
GR=[("p1","p2","p3","pm"),("t1","t2","t3","tm"),("v1","v2","v3","vm"),("h1","h2","h3","hm")]
SOLO=("tx","tn","tg","sun","wind","rain","w1","w2","w3")
PAT={"p":r"(7\d\d|[4-7]?\d)\.\d","t":r"\d?\d\.\d","v":r"\d?\d\.\d","w":r"\d?\d\.\d","h":r"(\d\d|100)(\.\d)?","s":r"1?\d\.\d","r":r"\d{1,3}\.\d\d","W":r"\d{2,4}(\.\d)?"}
RX={k:re.compile(v) for k,v in PAT.items()}
def ok(n,s): return RX[{"sun":"s","rain":"r","wind":"W"}.get(n,n[0])].fullmatch(s) is not None
def group_ok(g,s):
    if not all(ok(n,x) for n,x in zip(g,s)): return False
    v=[float(x) for x in s]
    if g[0][0]=="p": m=v[3]%10; return abs(sum(((x-m+5)%10)-5 for x in v[:3])/3)<=.071
    if g[0][0]=="h": return abs(sum(v[:3])/3-v[3])<=(.071 if "." in s[3] else .67)
    return abs(sum(v[:3])/3-v[3])<=.071
def nd(k): return calendar.monthrange(int(k[:4]),int(k[5:7]))[1]
def es(w): return 4.5825*math.exp(17.27*w/(w+237.3))
GT=([7.5,10.5,13.5,16.5,19.5,22.5,25.5,28.5,31.5,34.5],[2.124,2.034,1.944,1.888,1.834,1.771,1.726,1.692,1.66,1.64])
def wet_resid(t,w,v): return es(t-float(np.interp(t,*GT))*(t-w))-v      # the bulletins follow Glaisher's dew-point factors (medians of 16,285 readings); mmHg
def load():
    M={};K=[];X=[]
    for f in sorted(glob.glob("p/*_[12].npz")):
        z=np.load(f); m=json.loads(str(z["m"])); k=f.replace("\\","/")[2:-4]
        if len(z["K"])==0: continue
        M[k]=m; K+=[(k,m["names"][i],int(r)) for i,r in z["K"]]; X.append(z["X"])
    return M,K,np.concatenate(X)
def twin(k): return k[:-1]+("2" if k[-1]=="1" else "1")
def day(rd,k,n,r): return rd.get((k,n,r)) or rd.get((twin(k),n,r))
def proven(M,rd):
    """values proven by the bulletin's own arithmetic (rows) or physics (wet bulb)"""
    P={}
    for k in M:
        N=set(M[k]["names"])
        for g in GR:
            if g[0] in N:
                for r in range(nd(k)):
                    s=[rd.get((k,n,r)) for n in g]
                    if all(s) and group_ok(g,s): P.update({(k,n,r):v for n,v in zip(g,s)})
    for k in M:
        for n in("w1","w2","w3"):
            if n in M[k]["names"]:
                for r in range(nd(k)):
                    w,t,v=rd.get((k,n,r)),day(P,k,"t"+n[1],r),day(P,k,"v"+n[1],r)
                    if w and t and v and ok(n,w) and float(w)<=float(t)+.05 and abs(wet_resid(float(t),float(w),float(v)))<.3: P[k,n,r]=w
    return P
def total(M,rd,k,n):
    """monthly figure implied by the daily values (daily average, also for rain), or None"""
    D=nd(k); v=[rd.get((k,n,r)) for r in range(D)]; i=M[k]["names"].index(n); ink=[M[k]["rows"][i][r] is not None for r in range(D)]
    if n[0]=="p" or any(q and not x for q,x in zip(ink,v)) or (n!="rain" and not all(ink)) or not any(ink): return None
    try: x=[float(a) for a,q in zip(v,ink) if q]
    except ValueError: return None
    return sum(x)/D

import sys,json,csv,glob,tarfile,numpy as np
from collections import Counter,defaultdict
from common import *
D=sys.argv[1];A={tuple(q[:3]):q[3:] for q in json.load(open("frozen_v2.json"))["out"]}
NM={"p":"pressure","t":"dry_bulb","w":"wet_bulb","v":"vapour","h":"humidity"};X=dict(tx="temp_max",tn="temp_min",tg="grass_min",sun="sunshine_hours",wind="wind_km",rain="rain")
name=lambda n:X.get(n) or NM[n[0]]+("_mean" if n[1]=="m" else "_obs"+n[1])
c=Counter();R=[]
for f in sorted(glob.glob("p/*.npz")):
    k=f.replace("\\","/")[2:-4];m=json.loads(str(np.load(f)["m"]))
    for i,n in enumerate(m["names"]):
        for r in range(nd(k)):
            a=A.get((k,n,r));ink=m["rows"][i][r] is not None
            s="undecided" if a is None and ink else "not_found" if a is None else "blank" if a[0]=="" else "check" if a[1]=="N" else "ok"
            c[s]+=1;R.append((f"{k[:7]}-{r+1:02d}",name(n),a[0] if a else "",s,a[1] if a else ""))
assert len({x[:2] for x in R})==len(R)
R.sort(key=lambda x:x[0])
with open(D+"/beirut-1921-1961.csv","w",newline="",encoding="utf-8") as f:w=csv.writer(f);w.writerow("date measure value_as_printed status rule".split());w.writerows(R)
print(len(R),dict(c),R[0][0],R[-1][0],"days",len({x[0] for x in R}),"months",len({x[0][:7] for x in R}))
print("not found",Counter((x[0][:4],x[1]) for x in R if x[3]=="not_found").most_common(25))
# independent comparison: monthly mean of max and min against the monthly record already in GHCN-monthly
V=defaultdict(list);g={}
for d,n,v,s,_ in R:
    if n in("temp_max","temp_min") and s=="ok": V[d[:7],n].append(float(v))
for n in tarfile.open("../wx/gm.tgz"):
    if n.name.endswith(".dat"):
        for l in tarfile.open("../wx/gm.tgz").extractfile(n).read().decode().splitlines():
            if l.startswith("LEXLT566783"):
                for i in range(12):
                    x=int(l[19+8*i:24+8*i]);
                    if x!=-9999: g[f"{l[11:15]}-{i+1:02d}"]=x/100
        print(n.name,len(g));
E=[]
for y in sorted({a for a,_ in V}):
    a,b=V[y,"temp_max"],V[y,"temp_min"];N=nd(y+"_1")
    if y in g and len(a)>=N-2 and len(b)>=N-2:E.append((y,(np.mean(a)+np.mean(b))/2-g[y]))
e=np.array([x for _,x in E]);print("compared",len(e),"months; median difference",round(float(np.median(e)),2),"| within .1:",(abs(e)<=.1).mean().round(3),"within .5:",(abs(e)<=.5).mean().round(3),"over 1:",(abs(e)>1).sum())
print("large",[(y,round(float(x),1)) for y,x in E if abs(x)>1][:40]);B=defaultdict(list);[B[y[:3]].append(x) for y,x in E];print({k:(len(v),round(float(np.median(v)),2)) for k,v in B.items()})
q=[(y,x) for y,x in E if y<"1951"];z=np.array([x for _,x in q]);print("before 1951:",len(z),"within .1",(abs(z)<=.1).sum(),"within .5",(abs(z)<=.5).sum(),"over .5",[(y,round(float(x),1)) for y,x in q if abs(x)>.5])
have={x[0][:7] for x in R};print("missing months",[f"{a}-{b:02d}" for a in range(1921,1962) for b in range(1,13) if (a,b)>=(1921,8) and f"{a}-{b:02d}" not in have])
for y in("1922-11","1926-07","1931-05","1949-05"):print(y,"max",round(np.mean(V[y,"temp_max"]),2),"min",round(np.mean(V[y,"temp_min"]),2),"GHCN",g[y],"same month other years",[g.get(f"{int(y[:4])+j}{y[4:]}") for j in(-2,-1,1,2)])
print("1946 start vs GHCN",[(y,round(float(x),2)) for y,x in E if y in("1946-01","1946-02","1922-12")])

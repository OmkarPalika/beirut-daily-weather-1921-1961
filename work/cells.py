import numpy as np, calendar, json, glob, sys
from PIL import Image, ImageDraw
from grid import vlines, runs
P=["p1","p2","p3","pm"]; T=["t1","t2","t3","tm"]; W=["w1","w2","w3"]; V=["v1","v2","v3","vm"]; H=["h1","h2","h3","hm"]
def layout(k):
    y=int(k[:4])
    if k[-1]=="1": return P+["tx","tn","tg","sun","rain"] if y<1929 else P+["tx","tn"]+T
    if y<1929: return T+W+V+H
    if y<1938: return W+V+H+["sun","rain"]
    return V+H+["sun","wind"]+(["rain"])
def columns(im,k):
    x=[a for a,_ in vlines(im)]; m=[x[0]]
    for a in x[1:]:
        if a-m[-1]<26: m[-1]=(a+m[-1])//2
        else: m.append(a)
    g=[v for v in np.diff(m) if 90<v<200]; med=np.median(g) if len(g) else 131; out=[m[0]]
    for a in m[1:]:
        b=out[-1]; w=a-b
        if w>1.5*med:
            n=int(w/med+.25); rest=w-n*med
            out+=[round(a-med*(n-j)) for j in range(0 if rest>35 else 1,n)]
        out.append(a)
    c=[(a,b) for a,b in zip(out,out[1:]) if b-a>70]; L=layout(k)
    while len(c)>len(L) and c[-1][1]>1885: c.pop()
    while len(c)>len(L) and c[0][1]-c[0][0]<125: c.pop(0)
    # a scan can crop the outer rule: add the missing outside column if there is print where it should be
    d=np.asarray(im)<150; h=im.height; med=np.median([b-a for a,b in c]) if c else 0
    for _ in range(2):
        if c and len(c)==len(L)-1:
            q=[]
            for a,b in((max(0,round(c[0][0]-med)),c[0][0]),(c[-1][1],min(im.width,round(c[-1][1]+med)))): q.append(len(bands(d,a,b,int(h*.25),int(h*.75),24)) if b-a>85 else 0)
            if max(q)>=20: c=[(max(0,round(c[0][0]-med)),c[0][0])]+c if q[0]>=q[1] else c+[(c[-1][1],min(im.width,round(c[-1][1]+med)))]
    return c,L
def bands(d,x0,x1,y0,y1,minw=0):
    p=d[y0:y1,x0+10:x1-10].sum(1); o=[]
    for a,b in runs(p>1,1):
        if b-a>=11: 
            # strip a separator rule stuck to the digits
            q=p[a:b+1]; full=q>.62*(x1-x0-20); 
            idx=[i for i in range(len(q)) if not full[i]]
            if idx and idx[-1]-idx[0]>=11: o.append((a+y0+idx[0],a+y0+idx[-1]))
    def wid(r):
        w=np.where(d[r[0]:r[1]+1,x0+10:x1-10].any(0))[0]; return w[-1]-w[0]
    return [r for r in o if r[1]-r[0]<48 and (not minw or wid(r)>=minw)]
def frame(d,c,h):
    e=d.copy(); e[1:]|=d[:-1]; e[:-1]|=d[1:]; e[2:]|=d[:-2]; ys=[]
    for x0,x1 in c:
        f=e[int(h*.5):int(h*.85),max(x0-15,0):x1+15].mean(1); w=np.where(f>.95)[0]
        ys.append(w[0]+int(h*.5) if len(w) else None)
    v=[y for y in ys if y]; med=int(np.median(v)) if v else int(h*.75)
    return [y if y and abs(y-med)<40 else med for y in ys]
def rows(d,c,nd,h,rot=False):
    fr=frame(d,c,h); B=[bands(d,a,b,int(h*.15),y-2,40 if rot else 0) for (a,b),y in zip(c,fr)]
    cand={}; n=nd if rot else nd+1
    for i,b in enumerate(B):
        m=np.array([(p+q)/2 for p,q in b])
        for e in range(len(m),n-1,-1) if rot else [len(m)]:
            if e<n: break
            v=m[e-n:e]; g=np.diff(v); k=np.median(g)
            if g[:-1].max()<1.6*k and g[:-1].min()>(.75 if rot else .6)*k and k>30: cand[i]=v; break
    if not cand: return None,fr,B,0
    ends=np.median([v[0] for v in cand.values()]); cand={i:v for i,v in cand.items() if abs(v[0]-ends)<30}
    t=np.median(list(cand.values()),0); i0=min(cand,key=lambda i:abs(cand[i]-t).mean()); out=[None]*len(B); t=cand[i0]
    off0={i0:0}
    for i in sorted(range(len(B)),key=lambda i:abs(i-i0)):
        b=B[i]; near=min(off0,key=lambda j:abs(j-i)); off=off0[near]; first=None; r=[]; offs=[]
        for y in t:
            z=min([(abs((p+q)/2-y-off),p,q) for p,q in b] or [(99,0,0)])
            if z[0]<18: r.append((z[1],z[2])); o=(z[1]+z[2])/2-y; offs.append(o); off=.6*off+.4*o
            else: r.append(None)
        off0[i]=float(np.mean(offs[:6])) if len(offs)>20 else off0[near]
        out[i]=r+([None] if rot else [])
    return t,fr,out,len(cand)
if __name__=="__main__":
    sheet=[]; meta={}
    for f in sorted(glob.glob("19*_[12]_g.png")):
        k=f[:-6]; im=Image.open(f); d=np.asarray(im)<150; c,L=columns(im,k); nd=calendar.monthrange(int(k[:4]),int(k[5:7]))[1]
        t,fr,R,nc=rows(d,c,nd,im.height,k[-1]=='2' and 1924<=int(k[:4])<1932)
        print(k,"cols",len(c),"/",len(L),"templates",nc,"" if t is None else [sum(x is not None for x in r) for r in R])
        if t is None: continue
        meta[k]=dict(cols=c,names=L,rows=R)
        q=im.convert("RGB"); w=ImageDraw.Draw(q)
        for (a,b),r in zip(c,R):
            for z in r:
                if z: w.rectangle((a+8,z[0]-2,b-8,z[1]+2),outline=(255,0,0),width=3)
        q=q.crop((0,int(im.height*.1),1900,int(im.height*.82))); q.thumbnail((330,380)); sheet.append(q)
    json.dump(meta,open("meta.json","w"),default=int)
    s=Image.new("RGB",(8*335,3*385),"white"); [s.paste(q,((i%8)*335,(i//8)*385)) for i,q in enumerate(sheet)]; s.save("boxes.png")

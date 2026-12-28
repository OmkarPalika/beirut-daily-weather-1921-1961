# Assign bands of ink to days. The tables leave a wider gap after days 5, 10, 15, 20, 25, which fixes which row is which day.
import numpy as np
from cells import bands,frame
from grid import runs
def design(n): r=np.arange(n); return np.stack([np.ones(n),r,np.minimum(r//5,5)],1)
def track(m,y0,b,c,n):
    A=design(n); p=A@np.array([y0,b,c]); off=0; hit=np.full(n,np.nan)
    for r in range(n):
        if len(m)==0: break
        j=np.abs(m-p[r]-off).argmin(); e=m[j]-p[r]-off
        if abs(e)<.42*b: hit[r]=m[j]; off+=.5*e
    return hit
def fitcol(m,y0,b,c,n):
    A=design(n); par=np.array([y0,b,c],float); best=None
    for _ in range(3):
        h=track(m,*par,n); g=~np.isnan(h)
        if g.sum()<12: return 1e3,par,h
        # keep pitch and gap near the page values; only a mild refit is allowed
        W=np.vstack([A[g],[0,8,0],[0,0,3]]); par=np.linalg.lstsq(W,np.r_[h[g],8*b,3*c],rcond=None)[0]
    res=np.where(np.isnan(h),10,np.minimum(np.abs(np.nan_to_num(h)-A@par),12)); return float((res**2).mean()),par,h
def pagefit(B,n,fr):
    C=[np.array([(p+q)/2 for p,q in b]) for b in B]; G=np.concatenate([np.diff(m) for m in C if len(m)>20] or [np.array([40.])]); G=G[(G>22)&(G<75)]; b=np.median(np.sort(G)[:int(len(G)*.8)]); big=G[(G>b*1.12)&(G<b*1.8)]; c=np.median(big)-b if len(big)>5 else .25*b
    cand=[]
    span=(n-1)*b+(5 if n>25 else 4)*c
    for m,bot in zip(C,fr):          # day 1 must leave room for the whole month above the table's bottom line
        L=[(fitcol(m,y,b,c,n)) for y in np.arange(bot-span-7*b,bot-span+6*b,b/2)] if (m>bot-span-7*b).sum()>=.8*n else []      # sparse columns (rain) follow their neighbours
        cand.append([(e,par[0],par,h) for e,par,h in L if e<900])
    # smooth path of day-1 heights across the page
    ys=sorted({round(x[1]) for L in cand for x in L})
    if not ys: return None
    idx=[i for i,L in enumerate(cand) if L]; D=[];bk=[]
    for t,i in enumerate(idx):
        row=[];bb=[]
        for x in cand[i]:
            if t==0: row.append(x[0]);bb.append(0);continue
            pr=[D[-1][j]+min((abs(x[1]-y[1])/ (6*(i-idx[t-1])**.5))**2*3,400) for j,y in enumerate(cand[idx[t-1]])]; j=int(np.argmin(pr)); row.append(pr[j]+x[0]); bb.append(j)
        D.append(row);bk.append(bb)
    j=int(np.argmin(D[-1])); pick={}
    for t in range(len(idx)-1,-1,-1): pick[idx[t]]=cand[idx[t]][j]; j=bk[t][j]
    # how much worse is the best whole-page alternative shifted by one day?
    alt=[]
    for s in(-6,-5,-4,-3,-2,-1,1,2,3,4,5,6): 
        e=[]
        for i in idx:
            y=pick[i][1]+s*b+(5*c/5 if abs(s)>4 else 0)*np.sign(s)*(abs(s)>4)/1; q=[x[0] for x in cand[i] if abs(x[1]-y)<.4*b]; e.append(min(q) if q else 100.)
        alt.append(np.mean(e))
    cost=np.mean([pick[i][0] for i in idx]); return pick,b,c,cost,min(alt)-cost
def rows2(d,c,n,h,sideways):
    fr=frame(d,c,h); B=[bands(d,a,b,int(h*.12),int(h*.9),0) for a,b in c]; P=pagefit(B,n,fr)
    if P is None: return None,[],0,0
    pick,pb,pc,cost,margin=P; A=design(n); R=[]
    for i,((x0,x1),b) in enumerate(zip(c,B)):
        if i in pick and pick[i][0]<60: par=pick[i][2]
        else: j=min((k for k in pick if pick[k][0]<60),key=lambda k:abs(k-i),default=min(pick)); par=pick[j][2]
        m=np.array([(p+q)/2 for p,q in b]); y=A@par; hit=track(m,*par,n) if len(m) else np.full(n,np.nan); r=[]; off=0
        for t in range(n):
            if not np.isnan(hit[t]): z=b[int(np.abs(m-hit[t]).argmin())]; off=.6*off+.4*(hit[t]-y[t]); r.append((int(z[0]),int(z[1]))); continue
            # no clean band: look for ink where the row should be
            a=int(y[t]+off-pb*.42); e=int(y[t]+off+pb*.42); q=d[max(a,0):e,x0+12:x1-12].copy(); q[q.mean(1)>.45]=False
            # drop flat separator strokes left behind
            ys=np.where(q.sum(1)>1)[0]; tall=(q.shape[0]-q.argmax(0)-q[::-1].argmax(0))[q.any(0)] if len(ys) else np.zeros(1)
            if len(ys)>=12 and (tall>=13).sum()>=8: r.append((a+int(ys[0]),a+int(ys[-1])))
            else: r.append(None)
        tot=None
        if not sideways:
            last=hit[~np.isnan(hit)]; t0=y[-1]+off; w=[z for z in b if t0+.7*pb<(z[0]+z[1])/2<t0+2.3*pb]
            if w: tot=(int(w[0][0]),int(w[0][1]))
        R.append(r+[tot])
    return R,[round(float(pick[i][0]),1) if i in pick else None for i in range(len(c))],round(float(cost),1),round(float(margin),1)

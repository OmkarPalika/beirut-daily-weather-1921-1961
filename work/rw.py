# separate reader for rain and wind. It practises only on numbers spliced from proven digits (plus rain/wind numbers proven by the printed
# monthly figure in later rounds), with the paper background removed so practice and real cells look alike.
# usage: rw.py FOLD ROUND   FOLD's reader never sees a page of the months it later judges
import sys,json,time,numpy as np,torch
from common import *
import fit
from fit import Net,dev,enc,logp,greedy,half
import torch.nn.functional as F
FM=["1.2","2.2","3.0","2.0","1.3","2.3","3f","2f","1f","3","2","1","4.0","4","3.2"]; PR=np.array([16,16,13,6,7,7,8,3,5,8,3,1,3,1,3])/100
def clean(x): return np.clip((x.astype("int16")-60)*2,0,255).astype("uint8")
def splice(Xn,K,P,IX,per,seed):
    rng=np.random.default_rng(seed);by={};Y=[];T=[];src=[]
    for q,v in P.items(): by.setdefault(q[0],[]).append((q,v))
    for k,L in by.items():
        bank={c:[] for c in CH};gaps=[]
        for j in rng.permutation(len(L))[:140]:
            q,v=L[j];x=Xn[IX[q]];on=np.r_[0,((x>70).sum(0)>0).astype(int),0];e=np.flatnonzero(np.diff(on));s=e[::2];t=e[1::2];w=t-s>=2;s=s[w];t=t[w]
            if len(s)!=len(v) or any((c=='.')!=(b-a<=8 and x[:20,a:b].max()<=90) for c,a,b in zip(v,s,t)): continue
            for c,a,b in zip(v,s,t): bank[c].append(x[:,max(a-1,0):b+1])
            gaps+=list(np.maximum(s[1:]-t[:-1]-2,0))
        if min(len(bank[c]) for c in CH)<2 or not gaps: continue
        for _ in range(per):
            y=np.zeros((40,128),"uint8")
            if rng.random()<.05:                                  # empty cell: smudge or separator rule
                t=""
                if rng.random()<.6: a=rng.integers(0,60);h=rng.integers(3,36);y[h:h+rng.integers(1,4),a:a+rng.integers(20,70)]=rng.integers(120,230)
                else: a=rng.integers(0,120);h=rng.integers(0,34);y[h:h+rng.integers(2,6),a:a+rng.integers(2,8)]=rng.integers(80,220)
            else:
                f=rng.choice(FM,p=PR);n=int(f[0]);w=(str(rng.integers(1,10)) if n>1 else str(rng.integers(0,10)))+"".join(str(z) for z in rng.integers(0,10,n-1));u=f[1:]
                t=w+{".2":f".{rng.integers(0,100):02d}",".3":f".{rng.integers(0,1000):03d}",".0":".0","f":f".{rng.integers(0,10)}","":""}[u]
                o=np.zeros((40,190),"uint8");p=2
                for c in t:
                    g=bank[c][rng.integers(len(bank[c]))];m=g.shape[1]
                    if p+m>=188: break
                    o[:,p:p+m]=np.maximum(o[:,p:p+m],g);p+=m+int(gaps[rng.integers(len(gaps))])
                if p>126: continue
                a=int(np.clip((128-p)//2+rng.integers(-14,15),0,128-p));y[:,a:a+p]=o[:,:p]
                for side in(rng.integers(0,max(a-1,1)),rng.integers(min(a+p,126),127)):   # leftover column rule
                    if rng.random()<.2: y[5:36,side:side+rng.integers(1,3)]=rng.integers(80,190)
            Y.append(y);T.append(t);src.append(k)
    return np.array(Y),T,src
if __name__=="__main__":
    h,rd=int(sys.argv[1]),int(sys.argv[2]);M,K,Xn=load();IX={k:i for i,k in enumerate(K)};t0=time.time()
    P={(a,b,c):v for a,b,c,v in json.load(open("lab.json")) if b not in SOLO and c<nd(a) and half(a)!=h}
    Y,T,src=splice(Xn,K,P,IX,220,50+h+10*rd);assert all(half(s)!=h for s in src);Xc=clean(Xn)
    n=len(Y)//20;Yt=torch.tensor(clean(Y[-n:]),device=dev);Y=torch.tensor(clean(Y),device=dev);X=torch.tensor(Xc,device=dev)
    real=[(k,v) for *k,v in json.load(open("rwlab.json")) if half(k[0])!=h] if rd else []
    if real: Z=X[torch.tensor([IX[tuple(k)] for k,_ in real],device=dev)];TZ=torch.tensor([enc(v) for _,v in real],device=dev)
    TT=torch.tensor([enc(t) for t in T],device=dev);torch.manual_seed(h+10*rd);net=Net().to(dev);steps=3000;N=len(Y)-n;B=256
    opt=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=.02);sc=torch.optim.lr_scheduler.OneCycleLR(opt,2e-3,total_steps=steps+1);net.train()
    for s in range(steps):
        r=96 if real else 0;b=torch.randint(N,(B-r,),device=dev);x=Y[b];y=TT[b]
        if r: c=torch.randint(len(Z),(r,),device=dev);x=torch.cat([x,Z[c]]);y=torch.cat([y,TZ[c]])
        th=torch.zeros(B,2,3,device=dev);u=lambda a:(torch.rand(B,device=dev)*2-1)*a
        th[:,0,0]=1+u(.12);th[:,0,1]=u(.06);th[:,1,1]=1+u(.12);th[:,1,0]=u(.04);th[:,0,2]=u(.06);th[:,1,2]=u(.12)
        with torch.autocast("cuda",torch.bfloat16):
            x=x.float()[:,None]/255;x=F.grid_sample(x,F.affine_grid(th,x.shape,align_corners=False).to(x.dtype),align_corners=False);x=x*(1+u(.3))[:,None,None,None]+torch.randn_like(x)*.04;o=net(x)
        loss=F.cross_entropy(o.float().flatten(0,1),y.flatten(),label_smoothing=.02);opt.zero_grad();loss.backward();opt.step();sc.step()
    J=[i for i,k in enumerate(K) if k[1] in("rain","wind")];lp=logp(net,X[torch.tensor(J,device=dev)])
    print("fold",h,"round",rd,"practice",N,"real",len(real),"held-back practice right",round(float(np.mean([a==b for a,b in zip(greedy(logp(net,Yt)),T[-n:])])),4),round(time.time()-t0),"s")
    np.savez(f"rw{h}.npz",J=np.array(J),lp=lp.numpy().astype("float16"))

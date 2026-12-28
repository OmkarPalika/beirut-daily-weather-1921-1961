# self-teaching: start from the 12-month reader, learn only from proven numbers; then two outside readers, each never shown half the months
import os,torch,torch.nn as nn,torch.nn.functional as F,sys,time,json,hashlib,numpy as np
from common import *
dev="cuda"; torch.backends.cudnn.benchmark=True
class Net(nn.Module):
    def __init__(s):
        super().__init__(); c=lambda a,b:nn.Sequential(nn.Conv2d(a,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.ReLU(),nn.Conv2d(b,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.ReLU(),nn.MaxPool2d(2))
        s.f=nn.Sequential(c(1,32),c(32,64),c(64,96),nn.Flatten(),nn.Dropout(.3),nn.Linear(96*5*16,512),nn.ReLU(),nn.Dropout(.3),nn.Linear(512,SL*12))
    def forward(s,x): return s.f(x).view(-1,SL,12)
def enc(t): return [CH.index(c)+1 for c in t[::-1]]+[0]*(SL-len(t))
def splice(Xn,K,P,IX,per=130,seed=0):
    """practice cells in rain, wind and monthly-figure formats, spliced from proven digits of the same page"""
    rng=np.random.default_rng(seed); by={}
    for q,v in P.items(): by.setdefault(q[0],[]).append((q,v))
    Y=[];T=[];src=[]
    for k,L in by.items():
        bank={c:[] for c in CH}; gaps=[]
        for j in rng.permutation(len(L))[:140]:
            q,v=L[j]; x=Xn[IX[q]]; on=np.r_[0,((x>70).sum(0)>0).astype(int),0]; e=np.flatnonzero(np.diff(on)); s=e[::2];t=e[1::2]; keep=t-s>=2; s=s[keep];t=t[keep]
            if len(s)!=len(v): continue
            if any((c=='.')!=(b-a<=8 and x[:20,a:b].max()<=90) for c,a,b in zip(v,s,t)): continue
            for c,a,b in zip(v,s,t): bank[c].append(x[:,max(a-1,0):b+1])
            gaps+=list(np.maximum(s[1:]-t[:-1]-2,0))
        if min(len(bank[c]) for c in CH)<2 or not gaps: continue
        for _ in range(per):
            f=rng.choice(["1.2","2.2","3.0","3f","3","2","2f","4.0","3.2"],p=[.2,.24,.2,.06,.1,.05,.03,.02,.1]); n=int(f[0]); w=str(rng.integers(1,10))+"".join(str(z) for z in rng.integers(0,10,n-1)) if n>1 else str(rng.integers(0,10))
            t=w+({".2":f".{rng.integers(0,100):02d}",".0":".0","f":f".{rng.integers(0,10)}","":""}[f[1:]]); o=np.zeros((40,170),"uint8"); p=2
            for c in t:
                g=bank[c][rng.integers(len(bank[c]))]; m=g.shape[1]
                if p+m>=168: break
                o[:,p:p+m]=np.maximum(o[:,p:p+m],g); p+=m+int(gaps[rng.integers(len(gaps))])
            if p>126: continue
            y=np.zeros((40,128),"uint8"); a=(128-p)//2; y[:,a:a+p]=o[:,:p]; Y.append(y);T.append(t);src.append(k)
    return np.array(Y),T,src
def fit(X,idx,lab,seed,steps,net=None,extra=None):
    torch.manual_seed(seed); net=net or Net().to(dev); idx=torch.tensor(idx,device=dev); T=torch.tensor([enc(t) for t in lab],device=dev); B=256; Ye=torch.tensor(extra[0],device=dev); Te=torch.tensor([enc(t) for t in extra[1]],device=dev)
    opt=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=.02); sc=torch.optim.lr_scheduler.OneCycleLR(opt,2e-3,total_steps=steps+1); net.train(); t0=time.time()
    for s in range(steps):
        b=torch.randint(len(idx),(192,),device=dev); c=torch.randint(len(Te),(64,),device=dev); x=torch.cat([X[idx[b]],Ye[c]]).float()[:,None]/255; y=torch.cat([T[b],Te[c]]); n=B; th=torch.zeros(n,2,3,device=dev); u=lambda a:(torch.rand(n,device=dev)*2-1)*a
        th[:,0,0]=1+u(.08); th[:,0,1]=u(.08); th[:,1,1]=1+u(.1); th[:,1,0]=u(.04); th[:,0,2]=u(.12); th[:,1,2]=u(.12)
        with torch.autocast("cuda",torch.bfloat16):
            x=F.grid_sample(x,F.affine_grid(th,x.shape,align_corners=False).to(x.dtype),align_corners=False); x=x*(1+u(.35))[:,None,None,None]+torch.randn_like(x)*.05; o=net(x)
        loss=F.cross_entropy(o.float().flatten(0,1),y.flatten(),label_smoothing=.02); opt.zero_grad(); loss.backward(); opt.step(); sc.step()
    print("   trained",steps,"steps on",len(idx),"loss",round(loss.item(),3),round(time.time()-t0),"s",flush=True); return net
@torch.no_grad()
def logp(net,X):
    net.eval(); torch.cuda.empty_cache()                       # large batches spill out of 8 GB and crawl
    with torch.autocast("cuda",torch.bfloat16): return torch.cat([net(x.float()[:,None]/255).float().log_softmax(2).cpu() for x in X.split(512)])
def greedy(lp): return ["".join(CH[c-1] for c in r[::-1] if c) for r in lp.argmax(2).tolist()]
def half(k): return hashlib.md5(k[:7].encode()).digest()[0]&1
def labels(M,K,lp):
    g=greedy(lp); c=lp.max(2).values.sum(1).exp().tolist(); rd=dict(zip(K,g)); P=proven(M,rd); L=dict(P)
    for k,t,p in zip(K,g,c):                                  # columns without row arithmetic: only very sure, legal readings
        if k[1] in SOLO and k[2]<nd(k[0]) and k not in L and p>.8 and ok(k[1],t): L[k]=t
    for k in M:                                               # monthly figures: label = what the days imply, if the reading is close to it
        for n in M[k]["names"]:
            q=(k,n,nd(k))
            if q in rd:
                m=total(M,rd,k,n)
                if m is not None:
                    for t in(f"{m:.2f}",f"{m:.1f}"):
                        if len(t)==len(rd[q]) and sum(a!=b for a,b in zip(t,rd[q]))<=1: L[q]=t
    return P,L
if __name__=="__main__":
    M,K,Xn=load(); IX={k:i for i,k in enumerate(K)}; X=torch.tensor(Xn).to(dev); t0=time.time(); steps=int(sys.argv[1]); stage=sys.argv[2]
    tot=sum(1 for k in M for g in GR if g[0] in M[k]["names"] for r in range(nd(k)))*4; say=lambda *a:print(stage,*a,round(time.time()-t0),"s",flush=True)
    net=Net().to(dev); start="net.pt" if stage in("0","1") or stage=="main" else None
    if stage=="main":
        net.load_state_dict(torch.load("net1.pt" if os.path.exists("net1.pt") else "net.pt")); lp=logp(net,X); P,L=labels(M,K,lp); say(len(M),"pages",len(K),"cells, proven",len(P),"of",tot,"labels",len(L))
        for it in range(1):
            net=fit(X,[IX[k] for k in L],list(L.values()),it,steps,extra=splice(Xn,K,P,IX,seed=it)[:2]); lp=logp(net,X); P,L=labels(M,K,lp); say("round",it,"proven",len(P),"labels",len(L))
        torch.save(net.state_dict(),"net1.pt"); np.savez("main.npz",lp=lp.numpy().astype("float16")); json.dump(K,open("keys.json","w")); json.dump([[*k,v] for k,v in L.items()],open("lab.json","w"))
    else:
        h=int(stage); L={(a,b,c):v for a,b,c,v in json.load(open("lab.json"))}; L={k:v for k,v in L.items() if half(k[0])!=h}
        e=splice(Xn,K,{k:v for k,v in L.items() if k[1] not in SOLO and k[2]<nd(k[0])},IX,seed=9+h); assert all(half(s)!=h for s in e[2])
        n2=fit(X,[IX[k] for k in L],list(L.values()),10+h,steps,extra=e[:2]); np.savez(f"out{h}.npz",lp=logp(n2,X).numpy().astype("float16"),held=np.array([half(k[0])==h for k in K])); say("done")

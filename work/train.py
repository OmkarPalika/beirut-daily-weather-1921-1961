import json,re,sys,time,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
from PIL import Image
from read1 import cell,M,I
torch.backends.cudnn.benchmark=True; dev="cuda"; CH="0123456789."
GR=[("p1","p2","p3","pm"),("t1","t2","t3","tm"),("v1","v2","v3","vm"),("h1","h2","h3","hm")]
PAT={"p":r"(7\d\d|[4-7]?\d)\.\d","t":r"\d?\d\.\d","v":r"\d?\d\.\d","w":r"\d?\d\.\d","h":r"(\d\d|100)(\.\d)?","s":r"1?\d\.\d","r":r"\d?\d\d?\.\d\d","W":r"\d{1,4}(\.\d)?"}
def pat(n): return PAT[{"sun":"s","rain":"r","wind":"W"}.get(n,n[0])]
def ok(n,s): return re.fullmatch(pat(n),s) is not None
def group_ok(g,s):
    if not all(ok(n,x) for n,x in zip(g,s)): return False
    v=[float(x) for x in s]
    if g[0][0]=="p": m=v[3]%10; w=[((x-m+5)%10)-5 for x in v[:3]]; return abs(sum(w)/3)<=.071
    if g[0][0]=="h": return abs(sum(v[:3])/3-v[3])<=(.071 if "." in s[3] else .67)
    return abs(sum(v[:3])/3-v[3])<=.071
KEYS=[(k,n,r) for k in M for n in M[k]["names"] for r in range(len(M[k]["rows"][0])) if M[k]["rows"][M[k]["names"].index(n)][r]]
def img(k,n,r):
    i=M[k]["names"].index(n); q=np.asarray(cell(I[k],M[k]["cols"][i],M[k]["rows"][i][r]),dtype="float32"); q=1-q/255
    o=np.zeros((60,192),"float32"); h,w=q.shape; h=min(h,60); w=min(w,192); y=(60-h)//2; x=(192-w)//2; o[y:y+h,x:x+w]=q[:h,:w]; return np.asarray(Image.fromarray(o).resize((128,40),Image.BILINEAR))
def validated(rd):
    lab={}
    for k in M:
        N=M[k]["names"]
        for g in GR:
            if all(n in N for n in g):
                for r in range(31):
                    if all((k,n,r) in rd for n in g) and group_ok(g,[rd[k,n,r] for n in g]):
                        for n in g: lab[k,n,r]=rd[k,n,r]
    return lab
SL=6
class Net(nn.Module):
    def __init__(s):
        super().__init__(); c=lambda a,b:nn.Sequential(nn.Conv2d(a,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.ReLU(),nn.Conv2d(b,b,3,padding=1,bias=False),nn.BatchNorm2d(b),nn.ReLU(),nn.MaxPool2d(2))
        s.f=nn.Sequential(c(1,32),c(32,64),c(64,96),nn.Flatten(),nn.Dropout(.3),nn.Linear(96*5*16,512),nn.ReLU(),nn.Dropout(.3),nn.Linear(512,SL*12))
    def forward(s,x): return s.f(x).view(-1,SL,12)
def enc(t): return [CH.index(c)+1 for c in t[::-1]]+[0]*(SL-len(t))
def fit(X,lab,seed,ep,net=None):
    torch.manual_seed(seed); net=net or Net().to(dev); ks=list(lab); idx=torch.tensor([IDX[k] for k in ks],device=dev); T=torch.tensor([enc(lab[k]) for k in ks],device=dev)
    B=128; opt=torch.optim.AdamW(net.parameters(),1e-3,weight_decay=.02); sc=torch.optim.lr_scheduler.OneCycleLR(opt,2e-3,total_steps=ep*(len(ks)//B+1)+1); net.train()
    for e in range(ep):
        ls=[]
        for b in torch.randperm(len(ks),device=dev).split(B):
            x=X[idx[b]]; n=len(b); th=torch.zeros(n,2,3,device=dev); u=lambda a:(torch.rand(n,device=dev)*2-1)*a
            th[:,0,0]=1+u(.08); th[:,0,1]=u(.08); th[:,1,1]=1+u(.1); th[:,1,0]=u(.04); th[:,0,2]=u(.12); th[:,1,2]=u(.12)
            x=F.grid_sample(x,F.affine_grid(th,x.shape,align_corners=False),align_corners=False); x=x*(1+u(.35))[:,None,None,None]+torch.randn_like(x)*.05
            loss=F.cross_entropy(net(x).flatten(0,1),T[b].flatten(),label_smoothing=.02); opt.zero_grad(); loss.backward(); opt.step(); sc.step(); ls.append(loss.detach())
        if e%10==9: print("   ",e+1,round(torch.stack(ls).mean().item(),3),flush=True)
    return net
@torch.no_grad()
def logp(net,X): net.eval(); return torch.cat([net(x).log_softmax(2) for x in X.split(512)])
def greedy(lp): return ["".join(CH[c-1] for c in r[::-1] if c) for r in lp.argmax(2).tolist()]
IDX={k:i for i,k in enumerate(KEYS)}
if __name__=="__main__":
    t0=time.time(); X=torch.tensor(np.stack([img(*k) for k in KEYS]))[:,None].to(dev); print(len(KEYS),"cells",round(time.time()-t0,1),"s",flush=True)
    r1=json.load(open("read1.json")); rd={(k,n,r):r1[k][n][r][0] for k,n,r in KEYS if n in r1[k]}
    tot=sum(1 for k in M for g in GR if all(n in M[k]["names"] for n in g) for r in range(31) if all((k,n,r) in IDX for n in g))
    lab=validated(rd); print("rows proven by Tesseract",len(lab)//4,"/",tot,flush=True)
    seedlab=dict(lab)
    # let ungrouped columns join in only when Tesseract is confident and the shape is legal
    for k,n,r in KEYS:
        if n in("wind","rain","sun","w1","w2","w3","tx","tn") and r<31 and n in r1[k] and ok(n,r1[k][n][r][0]) and r1[k][n][r][1]>(88 if n in("wind","rain") else 93): seedlab[k,n,r]=r1[k][n][r][0]
    extra={k:v for k,v in seedlab.items() if k not in lab}
    for it in range(3):
        net=fit(X,{**extra,**lab},it,40 if it==0 else 25); rd=dict(zip(KEYS,greedy(logp(net,X)))); new=validated(rd)
        old=lab; lab={**old,**new}; extra={k:rd[k] for k in KEYS if k not in lab and k[1] in("wind","rain","sun","w1","w2","w3","tx","tn") and k[2]<31 and ok(k[1],rd[k]) and k[1] in r1[k[0]] and r1[k[0]][k[1]][k[2]][0].strip(".")==rd[k]}
        print("round",it,"rows proven",len(new)//4,"ever",len(lab)//4,"/",tot,"extra",len(extra),round(time.time()-t0),"s",flush=True)
    torch.save(net.state_dict(),"net0.pt"); LP=[logp(net,X).cpu()]
    json.dump([[list(k),v] for k,v in {**extra,**lab}.items()],open("labels.json","w"))
    torch.save(dict(keys=KEYS,lp=LP),"lp0.pt")

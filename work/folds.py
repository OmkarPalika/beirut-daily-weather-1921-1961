import sys,json,numpy as np,torch
from train import *
f=int(sys.argv[1]); X=torch.tensor(np.stack([img(*k) for k in KEYS]))[:,None].to(dev); bl=sorted({k[:7] for k in M}); held=set(bl[f::2])
lab={tuple(k):v for k,v in json.load(open("labels.json"))}; tr={k:v for k,v in lab.items() if k[0][:7] not in held}; print("fold",f,"held out",held,"train",len(tr),flush=True)
net=fit(X,tr,10+f,40); lp=logp(net,X).cpu(); g=dict(zip(KEYS,greedy(lp))); te=[k for k in lab if k[0][:7] in held and k[1][0] in "ptvh" and k[1] not in("tx","tn","tg")]
print("fold",f,"accuracy on arithmetic-proven cells of unseen bulletins",round(100*sum(g[k]==lab[k] for k in te)/len(te),2),"% of",len(te)); torch.save(dict(held=held,lp=lp),f"fold{f}.pt")

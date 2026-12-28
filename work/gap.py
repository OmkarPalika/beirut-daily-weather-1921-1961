import json,numpy as np,torch
from PIL import Image,ImageDraw
from common import *
from fit import *
M,K,Xn=load();net=Net().to("cuda");net.load_state_dict(torch.load("net1.pt"))
IX={k:i for i,k in enumerate(K)};L={(a,b,c):v for a,b,c,v in json.load(open("lab.json"))}
P={k:v for k,v in L.items() if k[1] not in SOLO and k[2]<nd(k[0])}
Y,T,s=splice(Xn,K,P,IX,per=10,seed=77);g=greedy(logp(net,torch.tensor(Y).cuda()));print("fresh practice cells right",np.mean([a==b for a,b in zip(g,T)]))
rng=np.random.default_rng(5);S=[]
for n in("rain","wind"): S+=[int(i) for i in rng.choice([i for i,k in enumerate(K) if k[1]==n and k[2]<nd(k[0])],36,False)]
g=greedy(logp(net,torch.tensor(Xn[S]).cuda()));im=Image.new("L",(8*150,9*62));d=ImageDraw.Draw(im)
for j,i in enumerate(S): im.paste(Image.fromarray(Xn[i]),(j%8*150,j//8*62));d.text((j%8*150+4,j//8*62+44),K[i][0]+" "+g[j],fill=255)
im.save("x_gap.png")

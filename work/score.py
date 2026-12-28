import json,sys
from math import comb
from PIL import Image,ImageDraw
Z=json.load(open("sample.json"));K=[x for l in open("keytext.txt") for x in l.strip("\n").split(",")];assert len(K)==720,len(K)
A={tuple(q[:3]):(q[3],q[4]) for q in json.load(open(sys.argv[1]))["out"]}
def low(k,n):                                      # exact one-sided 95% lower limit
    if n==0:return 0
    lo,hi=0,1
    for _ in range(50):
        p=(lo+hi)/2
        if sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))<.05: lo=p
        else: hi=p
    return lo
o=0;W=[]
for g in("all","rain","wind","wet"):
    S=Z["S"][g];n=c=0;u=0
    for j,(k,i,m,r,z) in enumerate(S):
        t=K[o+j];a=A.get((k,m,r))
        if a is None:u+=1;W.append((g,j,k,m,r,z,t,"-undecided","")) if g=="all" else 0;continue
        n+=1;e=a[0]==t;c+=e
        if not e:W.append((g,j,k,m,r,z,t,a[0],a[1]))
    o+=len(S);print(g,"accepted",n,"of",len(S),"| right",c,"=",f"{100*c/n:.2f}%","lower limit",f"{100*low(c,n):.1f}%")
for w in W:print(*w[:5],"key",w[6],"computer",w[7],w[8])
D=open("datekey.txt").read().strip().split(",");assert len(D)==120
b=[(j,d,s[0],s[3]+1) for j,(d,s) in enumerate(zip(D,Z["S"]["date"])) if d!="x" and int(d)!=s[3]+1]
print("dates right",120-D.count("x")-len(b),"of",120-D.count("x"),b)
print("blank rain cells marked blank",sum(A.get((s[0],"rain",s[3]),("?",))[0]=="" for s in Z["S"]["blank"]),"of 120")
# context pictures for every disagreement and two doubtful blanks
C=[(w[0]+str(w[1])+" key "+w[6]+" / "+w[7],w[2],w[3],w[4],w[5]) for w in W]+[("blank%d"%j,)+tuple(Z["S"]["blank"][j][x] for x in(0,2,3,4)) for j in(7,57,29)]
c=Image.new("RGB",(1500,190*((len(C)+4)//5)),"white");d=ImageDraw.Draw(c);import numpy as np
for q,(t,k,m,r,z) in enumerate(C):
    M=json.loads(str(np.load(f"p/{k}.npz")["m"]));i=M["names"].index(m);a,b=M["cols"][i];im=Image.open(f"p/{k}.png").convert("RGB").crop((a-90,z[0]-45,b+20,z[1]+45));im.thumbnail((295,160));c.paste(im,(q%5*300,q//5*190+22));d.text((q%5*300+3,q//5*190+3),f"{t} {k} {m} day{r+1}",fill=(200,0,0))
c.save("dis.png")

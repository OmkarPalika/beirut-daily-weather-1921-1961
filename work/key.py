# fresh random answer key, drawn only after accepted.json is frozen. key.py SEED
import json,glob,random,hashlib,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
from common import nd
F=ImageFont.truetype("arial.ttf",17);M={}
for f in sorted(glob.glob("p/*.npz")):
    M[f.replace("\\","/")[2:-4]]=json.loads(str(np.load(f)["m"]))
P=[(k,i,n,r,m["rows"][i][r]) for k,m in M.items() for i,n in enumerate(m["names"]) for r in range(nd(k)) if m["rows"][i][r]]
random.seed(int(sys.argv[1]));S=dict(all=random.sample(P,480))
for n,t in(("rain",("rain",)),("wind",("wind",)),("wet",("w1","w2","w3"))): S[n]=random.sample([p for p in P if p[2] in t],80)
# rain days marked blank: strip at the height of the neighbouring column's number
B=[]
for k,m in M.items():
    if "rain" in m["names"]:
        i=m["names"].index("rain")
        B+=[(k,i,"rain",r,m["rows"][0][r]) for r in range(nd(k)) if not m["rows"][i][r] and m["rows"][0][r]]
S["blank"]=random.sample(B,120)
dates=[(k,-1,"date",r,m["rows"][0][r]) for k,m in M.items() for r in range(nd(k)) if m["rows"][0][r]];S["date"]=random.sample(dates,120)
json.dump(dict(sha=hashlib.sha256(open("accepted.json","rb").read()).hexdigest(),S=S),open("sample.json","w"))
L=S["all"]+S["rain"]+S["wind"]+S["wet"];pages=[L[i:i+120] for i in range(0,len(L),120)]+[S["blank"],S["date"]]
for s,G in enumerate(pages):
    c=Image.new("RGB",(1800,1200),"white");w=ImageDraw.Draw(c)
    for j,(k,i,n,r,z) in enumerate(G):
        q=Image.open(f"p/{k}.png");a,b=M[k]["cols"][i] if i>=0 else (max(0,M[k]["cols"][0][0]-85),M[k]["cols"][0][0]+4)
        q=q.crop((max(a-4,0),z[0]-22,b+4,z[1]+22)).convert("RGB");q.thumbnail((176,78));x,y=(j%10)*180,(j//10)*100
        c.paste(q,(x+2,y+20));w.text((x+4,y),str(j),fill=(200,0,0),font=F);w.rectangle((x,y,x+179,y+99),outline=(170,170,220))
    c.save(f"key{s}.png")
print(len(P),"numbers;",len(pages),"sheets")

import json,random,numpy as np
from PIL import Image,ImageDraw
out=json.load(open("frozen.json"))["out"];N=[q[:3] for q in out if q[4]=="N"];random.seed(77);S=random.sample(N,120);json.dump(S,open("samplen.json","w"))
c=Image.new("RGB",(1800,1200),"white");w=ImageDraw.Draw(c)
for j,(k,n,r) in enumerate(S):
    m=json.loads(str(np.load(f"p/{k}.npz")["m"]));i=m["names"].index(n);a,b=m["cols"][i];z=m["rows"][i][r]
    q=Image.open(f"p/{k}.png").crop((max(a-4,0),z[0]-14,b+4,z[1]+14)).convert("RGB");q.thumbnail((176,78));x,y=(j%10)*180,(j//10)*100
    c.paste(q,(x+2,y+20));w.text((x+4,y+4),str(j),fill=(200,0,0));w.rectangle((x,y,x+179,y+99),outline=(170,170,220))
c.save("keyn.png");print(len(N))

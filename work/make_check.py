# builds human-check.html: 100 random accepted numbers, pictures only. The computer's answers go to a separate key file, never into the page.
# run in the folder that holds p/ and frozen_v2.json:  python make_check.py OUTPUT_FOLDER
import sys,json,random,io,base64,hashlib,numpy as np
from PIL import Image,ImageDraw
D=sys.argv[1];out=json.load(open("frozen_v2.json"))["out"]
used={(s[0].replace("1922-11","1922-12"),s[2],s[3]) for g in json.load(open("sample.json"))["S"].values() for s in g}|{(k.replace("1922-11","1922-12"),n,r) for k,n,r in json.load(open("samplen.json"))}
P=sorted(q for q in out if q[3] and tuple(q[:3]) not in used)
S=random.Random(20261229).sample(P,100);im=[]
for k,n,r,_,_ in S:
    m=json.loads(str(np.load(f"p/{k}.npz")["m"]));i=m["names"].index(n);a,b=m["cols"][i];z=m["rows"][i][r];y=(z[0]+z[1])//2
    c=Image.open(f"p/{k}.png").convert("L").crop((a-6,y-48,b+6,y+48));o=Image.new("RGB",(c.width+56,96),"white");o.paste(c,(28,0));d=ImageDraw.Draw(o)
    for t in((4,38,4,58,22,48),(o.width-5,38,o.width-5,58,o.width-23,48)): d.polygon(t,fill=(190,30,30))
    f=io.BytesIO();o.quantize(32).save(f,"PNG",optimize=True);im.append("data:image/png;base64,"+base64.b64encode(f.getvalue()).decode())
sid=hashlib.sha256(json.dumps([q[:3] for q in S]).encode()).hexdigest()[:8]
json.dump(dict(id=sid,cells=S),open(D+"/work/human-check-key.json","w"))
t=open(D+"/work/check_template.html",encoding="utf-8").read();open(D+"/human-check.html","w",encoding="utf-8").write(t.replace("__IMAGES__",json.dumps(im)).replace("__ID__",sid));print(len(P),"to draw from; id",sid)

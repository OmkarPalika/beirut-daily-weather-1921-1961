import sys,json,numpy as np
from PIL import Image,ImageDraw
ks=sys.argv[2:]; s=Image.new("RGB",(len(ks)*700,980),"white")
for i,k in enumerate(ks):
    z=np.load("p/"+k+".npz"); m=json.loads(str(z["m"])); q=Image.open("p/"+k+".png").convert("RGB"); w=ImageDraw.Draw(q)
    for j,((a,b),r) in enumerate(zip(m["cols"],m["rows"])):
        w.line((a,0,a,q.height),fill=(0,0,255),width=4); w.line((b,0,b,q.height),fill=(0,0,255),width=4)
        for y in r:
            if y: w.rectangle((a+8,y[0]-2,b-8,y[1]+2),outline=(255,0,0),width=3)
    q=q.resize((690,round(q.height*690/q.width))).crop((0,40,690,1000)); s.paste(q,(i*700,20)); ImageDraw.Draw(s).text((i*700+5,4),k+" "+str(len(m["cols"]))+"/"+str(len(m["names"]))+" nc"+str(m["templates"]),fill=0)
s.save(sys.argv[1])

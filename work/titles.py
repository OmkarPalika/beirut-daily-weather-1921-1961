# printed month title of every page, for reading by eye
import glob,json,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw
def t(f):
    k=f.replace("\\","/")[2:-4];im=Image.open("p/"+k+".png").convert("L");m=json.loads(str(np.load(f)["m"]));c=m["cols"];top=min(r[0][0] for r in m["rows"] if r[0]) if any(r[0] for r in m["rows"]) else 700
    x=(c[0][0]+c[-1][1])//2;q=im.crop((max(x-330,0),max(top-640,0),x+330,max(top-300,60)));return k,q.resize((q.width*2//5,q.height*2//5))
if __name__=="__main__":
    with Pool(8) as p:T=p.map(t,sorted(glob.glob("p/*.npz")))
    n=0
    for s in range(0,len(T),90):
        S=Image.new("L",(9*200,10*150),255);d=ImageDraw.Draw(S)
        for j,(k,q) in enumerate(T[s:s+90]):
            x,y=j%9*200,j//9*150;w=min(q.width,196);S.paste(q.crop((0,0,w,136)) if q.width<=196 else q.resize((196,q.height*196//q.width)),(x,y+12));d.text((x+2,y),k,fill=0)
        S.save(f"tt{n}.png");n+=1
    print(n)

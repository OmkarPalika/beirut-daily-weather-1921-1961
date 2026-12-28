# how often print is cut by a column line
import glob,json,numpy as np
from PIL import Image
from multiprocessing import Pool
def f(p):
    z=np.load(p);m=json.loads(str(z["m"]));k=p.replace("\\","/")[2:-4]
    if m["rows"] is None: return k,99,[]
    d=np.asarray(Image.open("p/"+k+".png"))<130;o=[]
    for (a,b),R,n in zip(m["cols"],m["rows"],m["names"]):
        for s,x in(("L",a),("R",b)):
            v=[]
            for r in R[:28]:
                if r:
                    g=d[r[0]:r[1]+1,max(x-7,0):x+8]
                    if g.shape[1]<15: continue
                    c=g.sum(0); c=np.where(c>.85*len(g),0,c)   # ignore the printed rule
                    v.append((c>=4).sum()>=9)
            if len(v)>7 and np.mean(v)>.12:o.append((n+s,round(float(np.mean(v)),2)))
    return k,max([q for _,q in o],default=0),o
if __name__=="__main__":
    with Pool(8) as p:R=p.map(f,sorted(glob.glob("p/*.npz")))
    R=[r for r in R if r[1]];print(len(R));[print(*r) for r in sorted(R,key=lambda r:-r[1])]

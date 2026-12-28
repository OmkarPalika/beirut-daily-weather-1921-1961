# wrong column lines: line the page up with the most similar good page of the same period, borrow its columns, then nudge each line off the print
import json,glob,os,numpy as np
from PIL import Image
from multiprocessing import Pool
from cells import layout
from grid import load,deskew
BAD="1925-06_2 1925-08_2 1925-10_2 1933-05_1 1961-09_2 1946-03_2 1945-07_2 1943-02_2 1943-11_2 1942-07_2 1943-12_2 1942-08_2 1943-06_1 1943-12_1 1944-06_2 1955-01_2 1957-02_2 1961-11_2 1955-07_2 1958-09_2 1961-12_2 1931-09_2".split()
def img(k):
    if not os.path.exists(f"p/{k}.png"): im,_=deskew(load(k+".jpg")); im.save(f"p/{k}.png")
    return Image.open(f"p/{k}.png")
def prof(k):
    d=np.asarray(img(k))<140;h=len(d);return d[int(h*.17):int(h*.8)].mean(0).astype(float)
def sm(p,w): return np.convolve(p,np.ones(w)/w,"same")
def one(k):
    y=int(k[:4]);L=layout(k);t=prof(k);T=sm(np.minimum(t,.5),9);best=(-9,)
    for f in sorted(glob.glob("p/*_"+k[-1]+".npz")):
        q=f.replace("\\","/")[2:-4]
        if abs(int(q[:4])*12+int(q[5:7])-y*12-int(k[5:7]))>14 or q in BAD or layout(q)!=L: continue
        m=json.loads(str(np.load(f)["m"]));c=m["cols"]
        if len(c)!=len(L): continue
        P=sm(np.minimum(prof(q),.5),9);X=np.arange(len(T))
        for s in np.arange(.93,1.08,.01):
            R=np.interp(X/s,np.arange(len(P)),P,0,0)
            a=np.fft.irfft(np.fft.rfft(T-T.mean(),4096)*np.conj(np.fft.rfft(R-R.mean(),4096)))/len(T)/T.std()/R.std()
            sh=np.r_[0:500,-500:0];j=sh[a[sh].argmax()]
            if a[j]>best[0]: best=(a[j],q,s,int(j),c)
    r,q,s,j,c=best;ln=[c[0][0]]+[b for _,b in c];ln=[a*s+j for a in ln]
    d=sm(np.where(t>.45,0,t),7);o=[]
    for x in ln:
        z=[i for i in range(int(x)-22,int(x)+23) if 0<=i<len(d)]; o.append(int(min(z,key=lambda i:d[i]+.0008*abs(i-x))) if z else max(0,min(1899,int(x))))
    return k,o,q,round(float(r),2),round(float(s),2)
if __name__=="__main__":
    with Pool(8) as p:R=p.map(one,BAD,1)
    json.dump({r[0]:r[1] for r in R},open("recol.json","w"));[print(*r) for r in R]

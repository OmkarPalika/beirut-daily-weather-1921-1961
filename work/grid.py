import numpy as np, sys, glob
from PIL import Image, ImageFilter, ImageDraw
def load(f):
    im=Image.open(f).convert("L"); W=1900; im=im.resize((W,round(im.height*W/im.width)),Image.LANCZOS)
    bg=im.resize((W//8,im.height//8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).resize(im.size)
    a=np.clip(np.asarray(im,float)/np.maximum(np.asarray(bg,float),1),0,1)
    return Image.fromarray((a*255).astype("uint8"))
def deskew(im):
    s=im.resize((im.width//2,im.height//2)); best=(-1,0)
    for t in np.arange(-2,2.01,.1):
        d=np.asarray(s.rotate(t,fillcolor=255))<140; h,w=d.shape; p=d[h//5:3*h//4].sum(0).astype(float); v=np.sort(p)[-12:].sum()
        best=max(best,(v,t))
    return im.rotate(best[1],resample=Image.BICUBIC,fillcolor=255),best[1]
def runs(m,gap=0):
    o=[];s=None
    for i,x in enumerate(list(m)+[0]*(gap+1)):
        if x: 
            if s is None:s=i
            e=i
        elif s is not None and i-e>gap: o.append((s,e));s=None
    return o
def vlines(im):
    d=np.asarray(im)<150; h,w=d.shape
    # tolerant to wobble: widen 2px, bridge small breaks
    m=d.copy()
    for k in(1,2): m[:,k:]|=d[:,:-k]; m[:,:-k]|=d[:,k:]
    y0,y1=int(h*.28),int(h*.66); band=m[y0:y1]
    L=np.zeros(w)
    for x in range(w):
        r=runs(band[:,x],6); L[x]=sum(e-s for s,e in r if e-s>90)/(y1-y0)
    return [((a+b)//2,L[a:b+1].max()) for a,b in runs(L>.45,4)]
if __name__=="__main__":
    fs=sorted(f for f in glob.glob("19*_[12].jpg")); out=[]
    for f in fs:
        im,t=deskew(load(f)); im.save(f[:-4]+"_g.png"); v=vlines(im); print(f[:-4],round(t,1),im.size,[x for x,_ in v])
        c=im.convert("RGB"); q=ImageDraw.Draw(c); [q.line((x,0,x,im.height),fill=(255,0,0),width=5) for x,_ in v]; c.thumbnail((330,520)); out.append(c)
    s=Image.new("RGB",(8*335,3*525),"white"); [s.paste(c,((i%8)*335,(i//8)*525)) for i,c in enumerate(out)]; s.save("lines.png")

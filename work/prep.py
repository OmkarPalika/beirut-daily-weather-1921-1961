# page image -> straightened page, column/row boxes, cell crops. One file per page, so it can resume.
import sys,os,glob,calendar,json,numpy as np
from multiprocessing import Pool
from PIL import Image
from grid import load,deskew
from cells import columns,layout
from rowfit import rows2
def nd(k): return calendar.monthrange(int(k[:4]),int(k[5:7]))[1]
def cell(im,c,z,pad=5):
    a,b=c; g=np.asarray(im.crop((a+5,z[0]-pad,b-5,z[1]+pad+1))).copy(); d=g<150
    for x in list(range(16))+list(range(d.shape[1]-16,d.shape[1])):
        if 0<=x<d.shape[1] and d[:,x].mean()>.8: g[:,max(0,x-2):x+3]=255
    return g
def crop(g):
    q=255-g; o=np.zeros((60,192),"uint8"); h,w=q.shape; h=min(h,60); w=min(w,192); y=(60-h)//2; x=(192-w)//2; o[y:y+h,x:x+w]=q[:h,:w]; return np.asarray(Image.fromarray(o).resize((128,40),Image.BILINEAR))
HAND={"1950-10_2":(75,119,171,219,268,318,370,418,467,527,588,651),"1945-08_2":(47,95,141,192,243,293,340,392,443,495,560,623)}   # column lines set by eye, in 690-wide pixels
RC=json.load(open("recol.json")) if os.path.exists("recol.json") else {}
def page(f):
    k=f[:-4]
    if os.path.exists("p/"+k+".npz"): return None
    try:
        
        if os.path.exists("p/"+k+".png"): im=Image.open("p/"+k+".png"); im.load(); t=0
        else: im,t=deskew(load(f)); im.save("p/"+k+".tmp.png"); os.replace("p/"+k+".tmp.png","p/"+k+".png")
        d=np.asarray(im)<150; c,L=(None,None) if k in RC else columns(im,k)
        if k in RC: L=layout(k); c=list(zip(RC[k],RC[k][1:]))
        if k in HAND: v=[round(x*1900/690) for x in HAND[k]]; c=list(zip(v,v[1:]))
        if len(c)>len(L) and all(b-a_<180 for a_,b in c): c=c[:len(L)]          # stray strip at the page edge
        sideways=k[-1]=="2" and 1924<=int(k[:4])<1932; R,ce,cost,margin=rows2(d,c,nd(k),im.height,False)
        m=dict(cols=c,names=L,rows=R,cost=cost,margin=margin,colcost=ce,templates=0,angle=round(float(t),1)); K=[];X=[]
        if R is not None and len(c)==len(L):
            for i,r in enumerate(R):
                for j,z in enumerate(r):
                    if z: K.append((i,j)); X.append(crop(cell(im,c[i],z)))
        np.savez_compressed("p/"+k+".tmp.npz",X=np.array(X,"uint8"),K=np.array(K),m=json.dumps(m,default=int)); os.replace("p/"+k+".tmp.npz","p/"+k+".npz")
        return k,len(c),len(L),cost,margin,len(K)
    except Exception as e: return k,"ERR",repr(e)[:90]
if __name__=="__main__":
    os.makedirs("p",exist_ok=True); fs=sorted(f for f in glob.glob("19??-??_[12].jpg") if not f.startswith("1945-12"))   # Dec 1945: tables missing from the scan
    with Pool(8) as p:
        for r in p.imap_unordered(page,fs): 
            if r and (r[1]=="ERR" or r[1]!=r[2] or r[3]>20 or r[4]<6): print(*r,flush=True)
    print("pages done",len(glob.glob("p/*.npz")),"of",len(fs))

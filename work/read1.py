import json,subprocess,io,csv,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
TS=r"C:\Program Files\Tesseract-OCR\tesseract.exe"; M=json.load(open("meta.json")); RH=70
def cell(im,c,z,pad=5):
    a,b=c; g=np.asarray(im.crop((a+5,z[0]-pad,b-5,z[1]+pad+1))).copy(); d=g<150; h=d.shape[0]
    for x in list(range(16))+list(range(d.shape[1]-16,d.shape[1])):   # wipe leftover ruling at the sides
        if d[:,x].mean()>.8: g[:,max(0,x-2):x+3]=255
    return Image.fromarray(g)
def job(a):
    k,i=a; m=M[k]; im=I[k]; c=m["cols"][i]; R=m["rows"][i]; W=c[1]-c[0]+60
    s=Image.new("L",(W,RH*len(R)+20),255)
    for r,z in enumerate(R):
        if z: q=cell(im,c,z); s.paste(q,(30,10+r*RH+(RH-q.height)//2))
    b=io.BytesIO(); s=s.resize((s.width*3//2,s.height*3//2)); s.save(b,"PNG",dpi=(300,300))
    o=subprocess.run([TS,"-","-","--psm","6","-c","tessedit_char_whitelist=0123456789.","tsv"],input=b.getvalue(),capture_output=True,env={"OMP_THREAD_LIMIT":"1","SYSTEMROOT":r"C:\Windows"}).stdout.decode()
    out=[["",0] for _ in R]
    for w in csv.DictReader(io.StringIO(o),delimiter="\t",quoting=csv.QUOTE_NONE):
        if w["text"] and w["text"].strip():
            r=int(((int(w["top"])+int(w["height"])/2)/1.5-10)//RH)
            if 0<=r<len(R): out[r][0]+=w["text"].strip(); out[r][1]=float(w["conf"])
    return k,m["names"][i],out
I={k:Image.open(k+"_g.png") for k in M}; [x.load() for x in I.values()]
if __name__=="__main__":
    J=[(k,i) for k in M for i in range(len(M[k]["names"])) if any(M[k]["rows"][i])]; res={}
    with ThreadPoolExecutor(6) as ex:
        for k,n,o in ex.map(job,J): res.setdefault(k,{})[n]=o
    json.dump(res,open("read1.json","w"))
    for k in("1922-03_1","1936-08_1","1957-07_1"): 
        for n in("p1","p2","p3","pm","tx"): print(k,n," ".join(x[0] or "_" for x in res[k][n]))

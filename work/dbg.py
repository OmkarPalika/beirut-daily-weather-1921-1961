import sys; from rowfit import *; from cells import columns; from PIL import Image; from common import nd
for k in sys.argv[1:]:
    im=Image.open("p/"+k+".png"); d=np.asarray(im)<150; c,L=columns(im,k); h=im.height; fr=frame(d,c,h); B=[bands(d,a,b,int(h*.12),y-2,0) for (a,b),y in zip(c,fr)]; n=nd(k)
    m=np.array([(p+q)/2 for p,q in B[3]]); G=np.diff(m); print(k,"h",h,"frame",fr[:5],"n",len(m)); print(np.round(m).astype(int)); print(G.round().astype(int))
    P,b,cc,cost,mar=pagefit(B,n,fr); print("b,c",b,cc,cost,mar,"pick y0",[round(P[i][1]) for i in P])
    print([(round(y),round(fitcol(m,y,b,cc,n)[0],1),[round(float(v),1) for v in fitcol(m,y,b,cc,n)[1]]) for y in m[:16]])

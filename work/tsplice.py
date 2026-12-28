from fit import *; from PIL import Image
M,K,Xn=load(); ks=[k for k in M if k in("1923-05_1","1929-10_2","1946-05_2","1961-01_2")]; IX={k:i for i,k in enumerate(K)}
X=torch.tensor(np.stack([Xn[IX[q]] for q in K if q[0] in ks])).to(dev); K2=[q for q in K if q[0] in ks]; n=Net().to(dev); n.load_state_dict(torch.load("net.pt")); P=proven({k:M[k] for k in ks},dict(zip(K2,greedy(logp(n,X)))))
Y,T,s=splice(Xn,K,P,IX,per=20); print(len(Y),T[:10]); Image.fromarray(np.vstack([np.hstack(list(Y[i:i+10])) for i in range(0,80,10)])).save("v.png"); print(T[:80])

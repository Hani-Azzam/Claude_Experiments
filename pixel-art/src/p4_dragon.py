"""AI video -> real pixel art. Input: frames already resampled to the still's true 192x144 grid."""
import numpy as np, math, random, sys
from px import *
W,H=192,144; RAW=os.path.join(OUT,'raw'); K=26
def load(n): return np.array(Image.open(os.path.join(RAW,n)).convert('RGB'))
F=[]
for s in range(4):
    a=load(f'd{s}.png'); assert a.shape==(H*3,W*4,3),a.shape
    F+=[a[r*H:r*H+H,c*W:c*W+W] for r in range(3) for c in range(4)]
F[0]=load('ref.png'); F=np.stack(F); N=len(F)
key=np.minimum(F[...,0],F[...,2]).astype(int)-F[...,1]; A=key<70
def lab(c):  # OKLab
    c=np.asarray(c,float)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    l=c@np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]).T
    return np.cbrt(l)@np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]]).T
# drop specks smaller than 6 px
def clean(m):
    m=m.copy(); seen=np.zeros_like(m)
    for y,x in zip(*np.nonzero(m)):
        if seen[y,x]: continue
        st=[(y,x)]; seen[y,x]=1; comp=[]
        while st:
            a,b=st.pop(); comp.append((a,b))
            for u in (-1,0,1):
                for v in (-1,0,1):
                    p,q=a+u,b+v
                    if 0<=p<H and 0<=q<W and m[p,q] and not seen[p,q]: seen[p,q]=1; st.append((p,q))
        if len(comp)<6:
            for a,b in comp: m[a,b]=False
    return m
A=np.stack([clean(a) for a in A])
# palette: k-means over the still (x6), plus breath and open-mouth frames
R=np.random.default_rng(1); px_=np.vstack([F[0][A[0]]]*6+[F[i][A[i]] for i in (11,14,20,22,26)]); L=lab(px_)
C=[L[0]]
for _ in range(K-1): d=np.min([((L-c)**2).sum(1) for c in C],0); C.append(L[d.argmax()])   # farthest-point init keeps accents
C=np.array(C)
for _ in range(25):
    k=((L[:,None]-C[None])**2).sum(-1).argmin(1); C=np.array([L[k==i].mean(0) if (k==i).any() else C[i] for i in range(K)])
PAL=np.array([np.median(px_[k==i],0) for i in range(K)]).astype(np.uint8); CL=lab(PAL); dark=int(CL[:,0].argmin())
# map with hysteresis: a pixel keeps last frame's palette colour unless the change is real
LF=lab(F); idx=np.zeros((N,H,W),int); prev=None
for f in list(range(N))+list(range(N)):
    d=np.sqrt(((LF[f][:,:,None]-CL)**2).sum(-1)); b=d.argmin(-1)
    if prev is not None and f:
        dp=np.take_along_axis(d,prev[...,None],-1)[...,0]; keep=A[f]&A[f-1]&(dp<d.min(-1)+.045); b=np.where(keep,prev,b)
    idx[f]=b; prev=b
# strays -> repair one-pixel outline gaps on the body (not on the frost)
for f in range(N):
    a=np.pad(A[f],1); inner=a[2:,1:-1]&a[:-2,1:-1]&a[1:-1,2:]&a[1:-1,:-2]; edge=A[f]&~inner
    frost=(PAL[idx[f]][...,2]>225)&(CL[idx[f]][...,0]>.75); near=np.zeros((H,W),bool); near[:,:76]=True
    body=edge&~frost&(CL[idx[f]][...,0]<.62); idx[f][body]=dark
spr=np.zeros((N,H,W,4),np.uint8); spr[...,:3]=PAL[idx]; spr[...,3]=A*255; spr[~A]=0
chg=lambda X:np.mean([(np.any(X[i]!=X[i+1],-1)&A[i]&A[i+1]).sum()/(A[i]&A[i+1]).sum() for i in range(24,36)])
print('pixels changing per frame while holding the breath: raw %.0f%% -> final %.0f%%'%(100*chg(F),100*chg(spr)),'| colours',K)
if __name__=='__main__':
    np.savez_compressed(os.path.join(RAW,'sprite.npz'),spr=spr)
    pv=[]
    for i in (0,8,12,16,20,30): b=np.full((H,W,3),(74,58,96),np.uint8); b[A[i]]=spr[i][A[i]][:,:3]; pv.append(b)
    sheet(pv,sys.argv[1],3,3)

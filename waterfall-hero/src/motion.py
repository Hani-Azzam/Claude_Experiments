"""Measures which way the water runs: shift that best matches two moments of the same picture. Also writes a short film of three zones."""
import numpy as np, view, palette as PL, shots, sys
from PIL import Image
L=view.loadall(); w=L['world']
def lum(x0,x1,y0,y1,ms): a=PL.turned(PL.at((x0+x1)/2),ms)[w[y0:y1,x0:x1]].astype(float); return a@[.3,.59,.11]
def flow(x0,x1,y0,y1,dt=40,axis=0,R=9):
    a=lum(x0,x1,y0,y1,0); b=lum(x0,x1,y0,y1,dt); best=[]
    for s in range(-R,R+1):
        if axis==0: p,q=(a[:-s or None],b[s:]) if s>=0 else (a[-s:],b[:s])
        else: p,q=(a[:,:-s or None],b[:,s:]) if s>=0 else (a[:,-s:],b[:,:s])
        best.append((np.mean((p-q)**2),s))
    e=dict((s,v) for v,s in best); return min(best)[1],round(e[min(best)[1]]/e[0],3) if e[0] else 0
def down(x0,x1,y0,y1):
    """inside a falling-water cycle the palette index must grow downward: then the colours walk down when the palette turns"""
    a=w[y0:y1,x0:x1].astype(int); up=dn=0; st=[]
    for s_,n in ((PL.WF,16),(PL.WD,16),(PL.PO,16)):
        p,q=a[:-1],a[1:]; m=(p>=s_)&(p<s_+n)&(q>=s_)&(q<s_+n); d=((q-p)[m]+n//2)%n-n//2; dn+=(d>0).sum(); up+=(d<0).sum(); st+=list(d)
    g=np.mean([z for z in st if abs(z)<4]); return dn/(dn+up),16*6/3.84/g
for n,b in (('first fall',(88,110,148,190)),('zone 1 small fall',(441,452,232,268)),('far-shore fall',(1303,1316,218,262)),('cave curtain',(1536,1590,80,236)),('cave thread',(2122,2132,80,240)),('great falls left',(3300,3366,110,150)),('great falls mid',(3380,3440,110,240)),('great falls right',(3776,3820,130,250)),('push thread',(3940,3956,130,280))):
    r,v=down(*b); s_,q=flow(*b); print(f'{n:18s} {r*100:5.1f} % of the steps run down, mean speed {v:4.0f} px/s; picture matching at 40 ms says {s_:+d} px (residual {q})')
def out(cx,cy,x0,x1,y0,y1):
    a=w[y0:y1,x0:x1].astype(int); Y,X=np.mgrid[y0:y1,x0:x1]; g=0; n=0
    for dy,dx in ((0,4),(3,0)):
        p=a[:a.shape[0]-dy or None,:a.shape[1]-dx or None]; q=a[dy:,dx:]; m=(p>=PL.PO)&(p<PL.PO+16)&(q>=PL.PO)&(q<PL.PO+16); d=((q-p)+8)%16-8; s_=np.sign((X-cx) if dx else (Y-cy))[:p.shape[0],:p.shape[1]]; o=(d*s_)[m&(d!=0)&(np.abs(d)<6)]; g+=(o>0).sum(); n+=len(o)
    return g/n
for n,b in (('first pool',(98,239,40,160,246,296)),('river below the sill',(950,266,960,1080,270,300)),('cave stream at its thread',(2126,258,2062,2134,262,300))): print(f'{n:26s} {out(*b)*100:5.1f} % of the ripple steps run outward')
if len(sys.argv)>1:
    fr=[]
    for f in range(32):
        ms=f*60; a=[shots.port(36,'sit',ms=ms),shots.port(3475,'idle',fy=138,ms=ms),shots.port(1985,'idle',fy=198,ms=ms)]; fr.append(Image.fromarray(np.hstack(a)).resize((552*2,640),0))
    fr[0].save('../work/motion.gif',save_all=True,append_images=fr[1:],duration=60,loop=0)

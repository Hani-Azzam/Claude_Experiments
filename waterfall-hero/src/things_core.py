"""Tools for the things of the reactive world: solid bodies that are redrawn for every direction, so that edges stay crisp and the moon always shines from the upper left.
A body lives in its own coordinates (u right, v down, origin = centre of mass). For each step every screen pixel asks the body what it is there; nothing is ever turned as a picture."""
import numpy as np, math, random
from scipy import ndimage as nd
from paint import *
LUX=(-.62,-.78)                                   # towards the moon
RAMP=dict(rock=[6,7,8,9,10,11,12],timber=[211,212,213,214,227],bark=[211,212,213,214],clay=[28,29,30,31,227],earth=[20,211,212,213,214],moss=[16,17,18,19],needle=[22,16,17,18,19],iron=[20,6,7,8,9,10,11],cream=[213,27,26,25,24],cryst=[215,216,216,217,230],char=[20,21,22,211,212,23],ash=[21,211,212,23,9])
RAMP={k:np.array(v,np.uint8) for k,v in RAMP.items()}
Q={8:[0,45],16:[0,26.565,45,63.435],32:[0,14.036,26.565,36.87,45,53.13,63.435,75.964]}
def angles(n): return [round(90*k+a,3) for k in range(4) for a in Q[n]]
S={}                                              # name -> sprite
def reg(name,frames,ax,ay,ms=100,loop=True,**k):
    assert name not in S,name; S[name]=dict(frames=[np.asarray(f,np.uint8) for f in frames],ax=ax,ay=ay,ms=ms,loop=loop,**k); return S[name]
def cv(w,h): return np.full((h,w),255,np.uint8)
def dz(h,w,ox=0,oy=0): Y,X=np.mgrid[:h,:w]; return B8[(Y+oy)%8,(X+ox)%8]
def rng(s): return random.Random(s)
def smooth(n,s,seed): return n1(n,s,seed)
class Ctx:
    """everything a shader may ask: object coordinates, screen coordinates, mask, edges, dither, light"""
    def __init__(c,R,th,cx=0.,cy=0.):
        n=2*R; c.R=R; Y,X=np.mgrid[:n,:n]; c.X=X-R+.5; c.Y=Y-R+.5; t=math.radians(th); c.co,c.si=math.cos(t),math.sin(t); c.th=th
        c.u=c.co*c.X+c.si*c.Y+cx; c.v=-c.si*c.X+c.co*c.Y+cy; c.D=B8[Y%8,X%8]; c.lu=c.co*LUX[0]+c.si*LUX[1]; c.lv=-c.si*LUX[0]+c.co*LUX[1]   # the moon in object coordinates
    def edges(c,m):
        p=np.pad(m,1); c.m=m; c.up=m&~p[:-2,1:-1]; c.dn=m&~p[2:,1:-1]; c.lf=m&~p[1:-1,:-2]; c.rt=m&~p[1:-1,2:]; c.e=c.up*.9+c.lf*.6-c.dn*1.1-c.rt*.8
    def lit(c,nu,nv): return nu*c.lu+nv*c.lv
def tidy(m):
    """no lonely pixels, no one pixel spurs, no pin holes"""
    for _ in range(2):
        p=np.pad(m,1).astype(int); k=p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]; m=(m&(k>=2))|(~m&(k==4))
    l,n=nd.label(m)
    if n>1: z=nd.sum(m,l,range(1,n+1)); m=l==1+int(np.argmax(z))
    return m
def crop(fr):
    """one common anchor, each frame cut to what it needs is done by pack(); here only all frames to the same smallest box"""
    return fr
class Body:
    """inside(u,v)->bool ; shade(ctx)->indices"""
    def __init__(b,inside,shade,R,cx=0.,cy=0.,clean=True,post=None): b.inside,b.shade,b.R,b.cx,b.cy,b.clean,b.post=inside,shade,int(R),cx,cy,clean,post
    def draw(b,th=0.):
        c=Ctx(b.R,th,b.cx,b.cy); m=b.inside(c.u,c.v)
        if b.clean and th: m=tidy(m)
        c.edges(m); a=np.where(m,b.shade(c),255).astype(np.uint8)
        if b.post: b.post(a,c)
        return a
    def strip(b,n): return [b.draw(t) for t in angles(n)]
def turn(name,b,n=16,**k): return reg(name,b.strip(n),b.R,b.R,turn=n,**k)
def quant(c,v,ramp,lo=0,hi=None,k=.55): r=RAMP[ramp]; return r[np.clip(np.floor(v+c.D*k-.25),lo,len(r)-1 if hi is None else hi).astype(int)]
# ---- shapes
def box(x0,y0,x1,y1): return lambda u,v:(u>x0)&(u<x1)&(v>y0)&(v<y1)
def poly(P):
    P=np.array(P,float)
    def f(u,v):
        r=np.zeros(u.shape,bool); j=len(P)-1
        for i in range(len(P)):
            xi,yi=P[i]; xj,yj=P[j]; q=((yi>v)!=(yj>v)); r^=q&(u<(xj-xi)*(v-yi)/((yj-yi) or 1e-9)+xi); j=i
        return r
    return f
def minus(f,*discs): return lambda u,v:f(u,v)&~np.any([((u-x)/a)**2+((v-y)/b)**2<1 for x,y,a,b in discs],0)
def blob(rx,ry,seed,n=9,rough=.16,flat=0.):
    """an angular stone outline: a few straight cut edges"""
    r=rng(seed); P=[]
    for i in range(n):
        a=(i+r.uniform(-.28,.28))/n*2*math.pi; k=1-r.random()*rough; y=math.sin(a)*k*ry; P.append((math.cos(a)*k*rx,min(y,ry*(1-flat))))
    X=max(abs(p[0]) for p in P); Yy=max(abs(p[1]) for p in P); return [(x*rx/X,y*ry/Yy) for x,y in P]
# ---- stone: facets with a slope of their own, which catch or lose the moon as the stone turns
class Facets:
    def __init__(f,w,h,cell,seed,cy=None,groups=None):
        r=rng(seed); cy=cy or cell; A=[]
        for j in range(-int(h/cy/2)-2,int(h/cy/2)+3):
            for i in range(-int(w/cell/2)-2,int(w/cell/2)+3): A.append(((i+r.random())*cell,(j+r.random())*cy))
        f.P=np.array(A); f.cell,f.cy=cell,cy; n=len(A); g=np.random.default_rng(seed); a=g.uniform(0,2*math.pi,n); k=g.uniform(.25,1.,n); f.N=np.stack([np.cos(a)*k,np.sin(a)*k],1); f.g=None
        f.N=f.N*.62+f.P/max(w,h)*(1.5 if cell<w/2.5 else 1.)          # the planes of a stone lean outwards
        if isinstance(groups,int): f.split(groups,w,h,seed)
        elif groups is not None: G=np.array(groups,float); f.g=np.argmin(np.hypot(*(f.P[:,None]-G[None]).transpose(2,0,1)),1)
    def prune(f,inside,w,h,least):
        """planes that would show only as a sliver at the edge are left out, so the edge belongs to whole planes"""
        y,x=np.mgrid[-h//2:h//2,-w//2:w//2]+.5
        for _ in range(3):
            m=inside(x,y); i=f.at(x,y)[0]; a=np.bincount(i[m],minlength=len(f.P)); k=(a==0)|(a>=least)
            if k.all(): break
            if k.sum()<4: break
            f.P,f.N=f.P[k],f.N[k]
        return f
    def split(f,n,w,h,seed,inside=None):
        """n pieces of similar size, made of whole facets"""
        y,x=np.mgrid[-h//2:h//2,-w//2:w//2]+.5; m=((x/(w/2-4))**2+(y/(h/2-4))**2<1) if inside is None else inside(x,y); i=f.at(x,y)[0]; X,Yy=x[m],y[m]; I=i[m]; best=None; r=np.random.default_rng(seed)
        for _ in range(160):
            C=np.stack([X,Yy],1)[r.integers(0,len(X),n)]
            for _ in range(3): k=np.argmin(np.hypot(X[:,None]-C[:,0],Yy[:,None]-C[:,1]),1); C=np.array([[X[k==q].mean(),Yy[k==q].mean()] if (k==q).any() else C[q] for q in range(n)])
            g=np.argmin(np.hypot(f.P[:,None,0]-C[:,0],f.P[:,None,1]-C[:,1]),1); a=np.bincount(g[I],minlength=n); b=[]
            for q in range(n):
                mm=m&(g[i]==q); l,z=nd.label(mm); b.append(0 if z!=1 else a[q]/(1+.02*max(np.ptp(x[mm]),np.ptp(y[mm]))**2/a[q]*10))
            if best is None or min(b)>best[0]: best=(min(b),g)
        f.g=best[1]
    def at(f,u,v):
        dx=np.abs(u[...,None]-f.P[:,0])/f.cell; dy=np.abs(v[...,None]-f.P[:,1])/f.cy; d=dx+dy+.35*np.hypot(dx,dy); o=np.argpartition(d,1,-1)[...,:2]; a=np.take_along_axis(d,o,-1); sw=a[...,0]>a[...,1]
        i0=np.where(sw,o[...,1],o[...,0]); i1=np.where(sw,o[...,0],o[...,1]); return i0,i1,np.abs(a[...,1]-a[...,0])
def stone(F,rx,ry,moss=None,crack=None,bias=0.,seed=3,volume=1.,dirt=None,rim=1.,ramp='rock',hewn=None,hi=6):
    """moss: array of thickness by u (index u+64) with the top line; crack 0..1: how far the lines between the later pieces have opened; dirt: v below which the stone is earthy"""
    nz=noise(160,160,4,4,seed)
    def sh(c):
        i,j,s=F.at(c.u,c.v); px,py=F.P[i,0],F.P[i,1]; du,dv=(c.u-px)/F.cell,(c.v-py)/F.cy
        q=c.lit(F.N[i,0],F.N[i,1]); g=c.lit(du,dv); v=2.95+q*1.3+g*1.15+c.lit((c.u-c.cx0)/rx,(c.v-c.cy0)/ry)*1.05*volume+bias+(nz[(c.v+80).astype(int)%160,(c.u+80).astype(int)%160]-.5)*.5
        if hewn:                                  # a block cut by hands: flat face, bevelled edges, only faint seams
            hu,hv=hewn; U=c.u+(c.cx0 if hewn and False else 0); nu=np.clip((np.abs(c.u0)-hu+3.2)/3.2,0,1)*np.sign(c.u0); nv=np.clip((np.abs(c.v0)-hv+3.)/3.,0,1)*np.sign(c.v0)
            v=2.75+bias+c.lit(nu*.9,nv)*2.3+q*.42+g*.5+(nz[(c.v0*2+80).astype(int)%160,(c.u0*.5+80).astype(int)%160]-.5)*1.3-(s<.07)*.9+c.e*.5
        else: v=np.where(s<.13,v-1.5*(g<.1)-.5,np.where((s<.34)&(g>.12),v+.8,v))+c.e*rim          # a dark seam in the shade of a plane, a light ridge where the next plane turns to the moon
        if crack and F.g is not None:
            k=F.g[i]!=F.g[j]; v=np.where(k&(s<.07+.10*crack),-.5 if crack>.5 else v-1.6,v); v=np.where(k&(s>=.07+.10*crack)&(s<.3)&(c.lit(du,dv)<0),v+.7*crack,v)
        a=quant(c,v,ramp,0,hi)
        if dirt is not None:
            d=c.v-dirt+(nz[(c.v*2+80).astype(int)%160,(c.u+80).astype(int)%160]-.5)*7; a=np.where(d>0,quant(c,v*.72+.35,'earth'),a)
        if moss is not None:
            T,G=moss; k=np.clip((c.u+64).astype(int),0,127); d=c.v-T[k]; g=G[k]; mm=(d<g)&(g>0)
            w=np.where((d<1.1)&(c.up|c.lf),3.,np.where(d<2.1,2.,1.))+np.where(c.e<-.5,-1,0)+(c.lit(0,-1)-.6)*.6; a=np.where(mm,RAMP['moss'][np.clip(np.round(w),0,3).astype(int)],a)
        return a
    def wrap(c): c.cx0,c.cy0=getattr(sh,'c0',(0.,0.)); o=getattr(sh,'o',(0.,0.)); c.u0,c.v0=c.u+o[0],c.v+o[1]; return sh(c)
    wrap.sh=sh; return wrap
def topline(inside,R):
    u=np.arange(-64,64)+.5; T=np.full(128,99.); 
    for v in np.arange(R,-R,-1.)-.5: k=inside(u,np.full(128,v)); T[k]=v-.5
    return T
def mosscap(inside,R,seed,thick=3.5,keep=.5,x0=-99,x1=99):
    """moss on the upper side: thicker and thinner, with a few hanging strands"""
    T=topline(inside,R); n=smooth(128,5,seed); r=rng(seed); G=np.zeros(128)
    for k in range(128):
        u=k-64
        if T[k]<90 and x0<=u<=x1 and n[k]>1-keep-.35: G[k]=1.2+n[k]*thick+(r.randint(2,6) if r.random()<.2 else 0)
    # no single pixel islands
    for k in range(1,127):
        if G[k] and not G[k-1] and not G[k+1]: G[k]=0
    return T,G
def pieces(name,inside,pid,mk,R,turnn=16,turns=None,names=None):
    """cuts a body by a rule pid(u,v)->number, or along its facets. mk(k,centre)->shader. Returns the list for json. At angle 0 the pieces refill the whole exactly."""
    if isinstance(pid,Facets): F=pid; pid=lambda u,v:F.g[F.at(u,v)[0]]
    c=Ctx(R,0.); I=inside(c.u,c.v); g=pid(c.u,c.v); out=[]
    for k in range(int(g[I].max())+1):
        m=I&(g==k)
        if not m.any(): continue
        cx,cy=int(round(c.u[m].mean())),int(round(c.v[m].mean())); rr=int(math.ceil(np.hypot(c.u[m]-cx,c.v[m]-cy).max()))+2
        nm=names[k] if names else f'{name}_p{k}'; u,v=c.u[m]-cx,c.v[m]-cy
        turn(nm,Body(lambda u,v,k=k:inside(u,v)&(pid(u,v)==k),mk(k,(cx,cy)),rr,cx,cy),turns[k] if turns else turnn,r=round(math.sqrt(m.sum()/math.pi),1),col=[int(math.floor(u.min())),int(math.floor(v.min())),int(math.ceil(u.max())),int(math.ceil(v.max()))],mass=int(m.sum())); out.append([nm,cx,cy])
    return out
def fits(whole,ps):
    """True when the pieces refill the silhouette of the whole exactly, without overlap"""
    w=S[whole]; a=w['frames'][0]!=255; n=np.zeros((a.shape[0]+40,a.shape[1]+40),int); n0=n.copy(); n0[20:-20,20:-20]=a
    for p,dx,dy in ps: s=S[p]; f=s['frames'][0]!=255; y=20+w['ay']+dy-s['ay']; x=20+w['ax']+dx-s['ax']; n[y:y+f.shape[0],x:x+f.shape[1]]+=f
    return bool((n==n0).all())
# ---- looking
PALV=None
def rgb(a,bg=(17,38,64),zone=0,ms=0):
    import json; global PALV
    z=zone_bases(); P=turned(z[zone][1],ms).astype(np.uint8); o=P[a]; o[a==255]=bg; return o
def sheet(names,path,scale=3,width=420,bg=(17,38,64),zone=0,only=None):
    from PIL import Image
    rows=[]; x=y=h=0; pos=[]
    for n in names:
        fr=S[n]['frames']; fr=[fr[i] for i in only if i<len(fr)] if only else fr
        for f in fr:
            t=f!=255; yy=np.flatnonzero(t.any(1)); xx=np.flatnonzero(t.any(0))
            if len(yy)==0: continue
            f=f[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1]
            if x+f.shape[1]+2>width: x=0; y+=h+2; h=0
            pos.append((x,y,f)); x+=f.shape[1]+3; h=max(h,f.shape[0])
    a=np.full((y+h+2,width),255,np.uint8)
    for x,y,f in pos: s=a[y:y+f.shape[0],x:x+f.shape[1]]; s[f!=255]=f[f!=255]
    q=Image.fromarray(rgb(a,bg,zone)); q.resize((q.width*scale,q.height*scale),0).save(path); return a.shape

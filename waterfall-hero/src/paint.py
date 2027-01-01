"""Paint box: the rock facets, moss, vines, pines, falls, mist and dither of the original picture, made to work on any layer at any size."""
import numpy as np, math, random
from numba import njit
from scipy import ndimage as nd
from palette import *
B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64
def noise(w,h,sx,sy,seed,x0=0,y0=0):
    r=np.random.default_rng(seed); W_=int((x0+w)/sx)+3; g=r.random((int((y0+h)/sy)+3,W_)) if x0==0 else np.random.default_rng(seed).random((int((y0+h)/sy)+3,max(W_,int(6000/sx)+3)))
    y,x=np.mgrid[y0:y0+h,x0:x0+w]; fy,fx=y/sy,x/sx; iy,ix=fy.astype(int),fx.astype(int); u,v=fx-ix,fy-iy; u=u*u*(3-2*u); v=v*v*(3-2*v)
    return (g[iy,ix]*(1-u)+g[iy,ix+1]*u)*(1-v)+(g[iy+1,ix]*(1-u)+g[iy+1,ix+1]*u)*v
def n1(n,s,seed): return noise(n,1,s,1,seed)[0]
@njit(cache=True)
def _h(a,b,s):
    h=np.uint32(a*374761393+b*668265263+s*2147483647+s*7919); h=np.uint32((h^(h>>np.uint32(13)))*np.uint32(1274126177)); h=np.uint32(h^(h>>np.uint32(16))); h=np.uint32(h*np.uint32(2654435761)); return np.float64(np.uint32(h^(h>>np.uint32(15))))/4294967296.
@njit(cache=True)
def _facet(x0,y0,w,h,sx,sy,seed,skip,crack):
    out=np.zeros((h,w))
    for j in range(h):
        for i in range(w):
            x=(x0+i)/sx; y=(y0+j)/sy; cx=int(math.floor(x)); cy=int(math.floor(y)); b=9.;s=9.;bx=by=0;px=py=0.
            for q in range(-3,4):
                for p in range(-3,4):
                    if _h(cx+p,cy+q,seed+3)<skip: continue
                    ax=cx+p+_h(cx+p,cy+q,seed); ay=cy+q+_h(cx+p,cy+q,seed+1); dx=abs(x-ax); dy=abs(y-ay); d=dx+dy+.35*math.sqrt(dx*dx+dy*dy)
                    if d<b: s=b;b=d;bx=cx+p;by=cy+q;px=ax;py=ay
                    elif d<s: s=d
            t=_h(bx,by,seed+5); tl=_h(bx,by,seed+6)*.9-.45; v=1.9+t*1.5-(y-py)*1.5-(x-px)*(1.3+tl)
            if s-b<.13: v-=crack
            out[j,i]=v
    return out
@njit(cache=True)
def _fall(im,x0,Lx,Rx,y0,y1,st,jit,nz,mac,D,WF,WD,MI,edge,clip,seed):
    for y in range(y0,y1):
        a=max(0,int(math.ceil(Lx[y-y0]))); b=min(im.shape[1]-1,int(math.floor(Rx[y-y0])))
        for x in range(a,b+1):
            if clip is not None and not clip[y,x]: continue
            ph=(y-y0)*st+jit[x-x0]*.9+nz[y-y0,x-x0]; e=min(x-Lx[y-y0],Rx[y-y0]-x); d=D[y%8,x%8]
            if e<=edge and d>=.5: im[y,x]=MI+int(ph)%12
            else: im[y,x]=(WF if mac[y-y0,x-x0]>d*.34+.33 else WD)+int(ph)%16
@njit(cache=True)
def _sheet(im,x0,L,R,y0,y1,st,off,lev,fine,nz,mac,D,WF,WD,PO,MI,clip):
    """a wide wall of water: strands of a few columns share one phase, so the eye reads long falling threads; three depths of tone"""
    for y in range(y0,y1):
        for x in range(max(0,int(math.ceil(L[y-y0]))),min(im.shape[1]-1,int(R[y-y0]))+1):
            if not clip[y,x]: continue
            i=x-x0; d=D[y%8,x%8]; e=min(x-L[y-y0],R[y-y0]-x); ph=(y-y0)*st+off[i]+fine[i]+nz[y-y0,i]; v=lev[i]*.55+mac[y-y0,i]*.75-.15; k=int(ph)%16
            if e<2 and d>.5: im[y,x]=MI+int(ph)%12
            elif v>.52+d*.16: im[y,x]=WF+k
            elif v>.27+d*.14: im[y,x]=WD+k
            else: im[y,x]=PO+k if d<.8 else WD+k
class Layer:
    def __init__(s,w,h=320,fill=CLEAR,seed=7):
        s.w,s.h=w,h; s.im=np.full((h,w),fill,np.uint8); s.Y,s.X=np.mgrid[:h,:w]; s.D=B8[s.Y%8,s.X%8]; s.r=random.Random(seed)
    # -- single pixels / simple shapes
    def px(s,x,y,c):
        x,y=int(x),int(y)
        if 0<=x<s.w and 0<=y<s.h: s.im[y,x]=c
    def rect(s,x0,y0,x1,y1,c): s.im[max(0,y0):max(0,y1),max(0,x0):max(0,x1)]=c
    def ascii(s,x,y,art,m):
        for j,r in enumerate(art.strip('\n').split('\n')):
            for i,ch in enumerate(r):
                if ch in m: s.px(x+i,y+j,m[ch])
    def win(s,x0,x1,y0,y1): x0,x1=max(0,int(x0)),min(s.w,int(x1)); y0,y1=max(0,int(y0)),min(s.h,int(y1)); return x0,x1,y0,y1
    # -- rock
    def shade(s,m,v,x0,y0,ramp=ROCK,lo=0,hi=6):
        h,w=m.shape; q=ramp+np.clip(np.floor(v+s.D[y0:y0+h,x0:x0+w]*.55-.25),lo,hi).astype(int); s.im[y0:y0+h,x0:x0+w][m]=q[m]
    def facet(s,x0,x1,y0,y1,sx,sy,seed,skip=.22,crack=1.8): return _facet(x0,y0,x1-x0,y1-y0,float(sx),float(sy),seed,skip,crack)
    def rockmass(s,m,x0,y0,sx=11,sy=17,seed=21,bias=0.,ramp=ROCK,lo=0,hi=6,light=1.2,deep=.014,crack=1.8,mix=True,skip=.22):
        """m: boolean window. Facets of two sizes, lit from the upper left, dark in the depth."""
        h,w=m.shape; v=s.facet(x0,x0+w,y0,y0+h,sx,sy,seed,skip,crack)
        if mix:
            v2=s.facet(x0,x0+w,y0,y0+h,sx*.6,sy*.55,seed+40,skip,crack); q=noise(w,h,26,30,seed+3,x0,y0)>.62; v=np.where(q,v2-.15,v)
        p=np.pad(m,16,mode='edge'); occ=np.zeros((h,w))
        for k in range(1,13): occ+=p[16-k:16-k+h,16-int(k*.8):16-int(k*.8)+w]
        dep=np.minimum(nd.distance_transform_edt(np.pad(m,1,mode='edge'))[1:-1,1:-1],110)
        s.shade(m,v+(1-occ/12)*light-.25-dep*deep+bias,x0,y0,ramp,lo,hi)
    def boulder(s,cx,cy,rx,ry,sd,moss=2,bias=0.,ramp=ROCK):
        x0,x1,y0,y1=s.win(cx-rx*1.4-2,cx+rx*1.4+3,cy-ry*1.4-2,cy+ry*1.4+3); X,Y=s.X[y0:y1,x0:x1],s.Y[y0:y1,x0:x1]
        m=((X-cx)/rx)**2+((Y-cy)/ry)**2+.25*noise(x1-x0,y1-y0,4,4,sd,x0,y0)<1.12; v=2.6-(Y-cy)/ry*1.6-(X-cx)/rx*1.2+noise(x1-x0,y1-y0,5,4,sd+1,x0,y0)*1.2-.4+bias
        s.shade(m,v,x0,y0,ramp); e=m&~np.roll(m,1,0); W=s.im[y0:y1,x0:x1]
        if moss: W[e]=MOSS+2; W[m&np.roll(e,1,0)]=MOSS+1
        if moss>2: W[m&np.roll(e,2,0)&(s.D[y0:y1,x0:x1]<.6)]=MOSS+1
        return m,x0,y0
    # -- moss lip on a surface given as {x:y}
    def moss(s,x0,tops,bright=1,vines=.22,vlen=(4,17),grass=.16,seed=8,thick=4,skipx=None,flowers=.0,over=None):
        n=n1(s.w,5,seed); r=random.Random(int(seed)*1000+int(x0))
        for i,y in enumerate(tops):
            x=x0+i
            if y is None or not(0<=x<s.w) or (skipx and skipx(x)): continue
            g=2+int(n[x]*thick)
            for j in range(0,g): s.px(x,y+j,MOSS+((3 if bright else 2) if j<1 else 2 if j<2 and bright else 1 if j<g-1 else 0))
            if r.random()<vines:
                for j in range(r.randint(*vlen)):
                    if y+g+j<s.h and s.im[y+g+j,x]<WF or (y+g+j<s.h and s.im[y+g+j,x]>=MID and s.im[y+g+j,x]<CR): s.px(x,y+g+j,MOSS+(1 if j%3 else 2))
            if r.random()<grass:
                h=r.randint(1,3)
                for j in range(1,h+1): s.px(x,y-j,MOSS+(2 if j<h else 3 if r.random()<.5 else 2))
            if flowers and r.random()<flowers: s.px(x,y-2,PET+1); s.px(x,y-1,MOSS+2)
    # -- plants
    def pine(s,cx,by,h,c0=MOSS,c1=MOSS+1,tier=6,spread=1.,trunk=3):
        for t in range(h):
            q=t%tier*(6/tier); w=(1+q*.7*(tier/6)+t*.19)*spread
            for x in range(int(cx-w),int(cx+w)+1): s.px(x,by-h+t,c1 if x<cx-w*.3 and q>1 else c0)
        for t in range(trunk): s.px(cx,by+t,c0); s.px(cx-1,by+t,c0)
    def fern(s,x,y,n=5,l=14,c0=SIL+1,c1=None,seed=0):
        r=random.Random(seed+int(x)*7)
        for k in range(n):
            a=-1+2*k/(n-1)+r.uniform(-.12,.12); L=l*r.uniform(.7,1.1)
            for t in range(int(L)):
                u=t/L; X_=x+a*L*.95*u; Y_=y-L*.9*(u-.75*u*u*abs(a)-.12*u); c=c1 if c1 is not None and a<-.05 else c0; s.px(X_,Y_,c)
                if t%2==0 and 2<t<L-1:
                    q=int(3*(1-u)+1)
                    for z in range(1,q+1): s.px(X_-z*(.3 if a<0 else -.3),Y_+z,c); s.px(X_+(1 if a>=0 else -1),Y_-z+1,c)
    def reed(s,x,y,h,c=SIL+1,rim=None,head=True):
        for t in range(h): s.px(x+(t/h)**2*2,y-t,c)
        if head:
            for t in range(9): s.px(x+1,y-h+2+t,c); s.px(x+2,y-h+2+t,c); s.px(x+3,y-h+3+t,c) if 0<t<7 else None
            if rim is not None:
                for t in range(8): s.px(x+1,y-h+3+t,rim)
    # -- water
    def fall(s,Lf,Rf,y0,y1,st=.62,seed=5,macro=1.,edge=1.2,nx=3,ny=26,clip=None,amp=10,mx=9,my=70,wob=1.,jt=.9):
        y0,y1=int(y0),int(y1); ys=np.arange(y0,y1); w1=1.5*np.sin(ys*.17)+np.sin(ys*.41+1); L=np.array([Lf(y) for y in ys],float)+w1*wob; R=np.array([Rf(y) for y in ys],float)+w1*.7*wob
        x0=max(0,int(L.min())-1); x1=min(s.w,int(R.max())+2); w=x1-x0; g=np.random.default_rng(seed); jit=np.cumsum(g.integers(-3,4,s.w))[x0:x1]*jt/.9
        nz=noise(w,y1-y0,nx,ny,seed,x0)*amp; mac=noise(w,y1-y0,mx,my,seed+9,x0)*.6+noise(w,y1-y0,3.3,my*.7,seed+11,x0)*.4+macro*.4-.02
        _fall(s.im,x0,L,R,y0,y1,st,jit,nz,mac,B8,WF,WD,MI,edge,clip,seed)
    def sheet(s,Lf,Rf,y0,y1,st,seed,clip,bright=0.,swidth=(2,7)):
        ys=np.arange(y0,y1); L=np.array([Lf(y) for y in ys],float)+1.5*np.sin(ys*.13)+np.sin(ys*.37+1); R=np.array([Rf(y) for y in ys],float)+1.5*np.sin(ys*.15+2); x0=max(0,int(L.min())-1); w=min(s.w,int(R.max())+2)-x0; r=random.Random(seed)
        off=np.zeros(w); lev=np.zeros(w); i=0
        while i<w:
            k=r.randint(*swidth); o=r.uniform(0,16); l=r.random(); off[i:i+k]=o; lev[i:i+k]=l; i+=k
        fine=np.random.default_rng(seed).uniform(-1.6,1.6,w); nz=noise(w,y1-y0,5,70,seed,x0)*7; mac=noise(w,y1-y0,16,190,seed+1,x0)*.65+noise(w,y1-y0,5,60,seed+2,x0)*.35+bright
        _sheet(s.im,x0,L,R,y0,y1,st,off,lev,fine,nz,mac,B8,WF,WD,PO,MI,clip)
    def foam(s,cx,cy,rx,ry,k=1.5,pw=1.):
        x0,x1,y0,y1=s.win(cx-rx,cx+rx+1,cy-ry,cy+ry+1); X,Y=s.X[y0:y1,x0:x1],s.Y[y0:y1,x0:x1]; q=1-np.hypot((X-cx)/rx,(Y-cy)/ry); m=(q>0)&(s.D[y0:y1,x0:x1]<q**pw*k)
        s.im[y0:y1,x0:x1][m]=(MI+(np.hypot(X-cx,(Y-cy)*2)*.6+np.random.default_rng(int(cx)).integers(0,3,X.shape)).astype(int)%12)[m]
    def splashline(s,x0,x1,y,half=3,k=.75):
        for x in range(int(x0),int(x1)):
            y0=y+int(2*math.sin(x*.7))
            for q in range(-half,half):
                if 0<=x<s.w and B8[(y0+q)%8,x%8]<k-abs(q)*.17: s.px(x,y0+q,MI+s.r.randrange(12))
    def pool(s,x0,x1,y0,y1,src,seed=14,per=.62,flat=1.9,mask=None,sq=.62):
        """ripples run outward from the sources [(x,y,strength)] ; each pixel follows its nearest source"""
        x0,x1,y0,y1=s.win(x0,x1,y0,y1); X,Y=s.X[y0:y1,x0:x1],s.Y[y0:y1,x0:x1]; d=np.full(X.shape,1e9)
        for a,b,*_ in src: d=np.minimum(d,np.hypot((X-a)*sq,(Y-b)*flat))
        nn=noise(x1-x0,y1-y0,7,3,seed,x0,y0)*5; q=PO+((d*per+nn).astype(int)%16); m=np.ones(X.shape,bool) if mask is None else mask[y0:y1,x0:x1]; s.im[y0:y1,x0:x1][m]=q[m]
    def ring(s,cx,cy,rx,ry):      # broken foam where a stone stands in water, front side only
        for x in range(int(cx-rx),int(cx+rx)+1):
            u=(x-cx)/rx; y=int(round(cy+ry*math.sqrt(max(0,1-u*u))))
            if noise_at(x*2,y,5)>.42: s.px(x,y,MI+(x//2)%12)
            if noise_at(x*2+40,y,6)>.6: s.px(x,y+1,PO+(x//2)%16)
    def glow(s,cx,cy,steps,base,n,only=None):
        R=steps[0][0]; x0,x1,y0,y1=s.win(cx-R-1,cx+R+2,cy-R-1,cy+R+2); X,Y=s.X[y0:y1,x0:x1],s.Y[y0:y1,x0:x1]; W=s.im[y0:y1,x0:x1]
        for r,t in steps: m=(np.hypot(X-cx-.5,Y-cy)<r)&(s.D[y0:y1,x0:x1]<t)&(W!=CLEAR)&((W<WF)|(W>=LG)); W[m]=base+((X+Y)%n)[m]
    # -- wood
    def limb(s,pts,w0,w1,ramp=BARK,n=4,seed=1,bias=0.,mossy=.35,smooth=True):
        """a trunk or branch along points; lit on the upper left side, bark runs along it"""
        P=np.array(pts,float); k=len(P); u=np.linspace(0,k-1,int(sum(np.hypot(*(P[i+1]-P[i])) for i in range(k-1))*1.6)+2)
        if smooth and k>2:
            from scipy.interpolate import CubicSpline
            cs=CubicSpline(np.arange(k),P); Q=cs(u); T=cs(u,1)
        else: Q=np.stack([np.interp(u,np.arange(k),P[:,j]) for j in (0,1)],1); T=np.gradient(Q,axis=0)
        L=len(Q); g=np.random.default_rng(seed); bn=noise(64,L+4,2.2,16,seed)
        for i in range(L):
            t=i/(L-1); r=(w0+(w1-w0)*t**.8)/2; tx,ty=T[i]/max(1e-6,np.hypot(*T[i])); nx,ny=ty,-tx
            if nx*-.7+ny*-.7<0: nx,ny=-nx,-ny
            cx,cy=Q[i]; R=int(r)+1
            for y in range(int(cy)-R,int(cy)+R+1):
                for x in range(int(cx)-R,int(cx)+R+1):
                    dx,dy=x-cx,y-cy
                    if dx*dx+dy*dy>r*r+.3 or not(0<=x<s.w and 0<=y<s.h): continue
                    q=(dx*nx+dy*ny)/max(r,.7); v=1.5+q*1.6+(bn[i,int((q+1)*20)%64]-.5)*2.4+bias; v=int(np.clip(math.floor(v+B8[y%8,x%8]*.7-.2),0,n-1)); c=ramp+v
                    if mossy and q>.45 and noise_at(x,y,seed)<mossy: c=MOSS+(2 if q>.8 else 1)
                    s.im[y,x]=c
    def leaves(s,cx,cy,rx,ry,seed,bias=0.,ramp=MOSS,flat=.55,tops=True,cl=5.,blossom=None):
        """a cloud of needles or leaves: clumps lit from the upper left, ragged edge, flat underside"""
        x0,x1,y0,y1=s.win(cx-rx*1.6-6,cx+rx*1.6+7,cy-ry*1.6-6,cy+ry*1.6+7)
        if x1<=x0 or y1<=y0: return
        X,Y=s.X[y0:y1,x0:x1],s.Y[y0:y1,x0:x1]; w,h=x1-x0,y1-y0; n=noise(w,h,cl,cl*.7,seed,x0,y0); n2=noise(w,h,2.1,1.6,seed+1,x0,y0)
        dy=(Y-cy)/ry; dy=np.where(dy>0,dy/flat,dy); d=np.hypot((X-cx)/rx,dy); m=d+(n-.5)*.75+(n2-.5)*.35<1
        nu=np.roll(np.roll(n,1,0),1,1); nd_=np.roll(np.roll(n,-1,0),-1,1); v=1.55-dy*.75-(X-cx)/rx*.7+(nd_-nu)*-3.2+(n2-.5)*1.3+bias
        q=np.clip(np.floor(v+s.D[y0:y1,x0:x1]*.7-.2),-1,3).astype(int); W=s.im[y0:y1,x0:x1]; c=np.where(q<0,SIL+2,ramp+q)
        if blossom is not None: c=np.where(q<0,CR,np.where(q==0,CR+1,blossom+np.clip(3-q,0,2)))
        W[m]=c[m]; return m
    def strands(s,x0,x1,yf,lo,hi,seed,dens=.55,c=MOSS):
        r=random.Random(seed); n=n1(s.w,9,seed)
        for x in range(int(x0),int(x1)):
            if r.random()>dens: continue
            L=int(lo+(hi-lo)*(.55*n[x]+.45*r.random())); y=yf(x) if callable(yf) else yf
            for t in range(L):
                k=1 if t%5 else 2
                if t>L-4: k=2
                if t<L*.25: k=0 if t%3 else 1
                s.px(x+(1 if t>L*.6 and r.random()<.1 else 0),y+t,c+k)
_NC={}
def noise_at(x,y,seed):
    if seed not in _NC: _NC[seed]=noise(128,128,6,6,seed+77)
    return _NC[seed][y%128,x%128]
def save(a,path):
    from PIL import Image
    im=Image.fromarray(a,'P'); im.putpalette(turned(base(),0).tobytes()); im.save(path,optimize=True,transparency=255)

"""Drawing tools for the hero: muscles, cloth and steel set pixel by pixel on one grid. A picture is an array of colour numbers, 255 = empty.
The feet stand on row GY-1 at column GX. The moon shines from the upper left; LIGHT=-1 lights the picture from the right instead,
so that it is right again after it has been mirrored for a hero who faces left."""
import numpy as np, math
FW,FH,GX,GY=152,112,76,86
Y_,X_=np.mgrid[:FH,:FW].astype(float)
LIGHT=[1]
OUT=0
new=lambda: np.full((FH,FW),255,np.uint8)
rgb=lambda h: tuple(int(h[i:i+2],16) for i in (1,3,5))
class Pal:
    """named ramps, dark to light"""
    def __init__(s,out,**r):
        s.c=[rgb(out)]; s.r={}; s.n={}; s.dark=np.arange(256).astype(np.uint8); s.down=s.dark.copy(); s.up=s.dark.copy()
        for k,v in r.items():
            i=len(s.c); s.r[k]=i; v=v.split(); s.n[k]=len(v); s.c+=[rgb(h) for h in v]
            for j in range(len(v)): s.dark[i+j]=i; s.down[i+j]=i+max(0,j-1); s.up[i+j]=i+min(len(v)-1,j+1)
    def __call__(s,k,j=0): return s.r[k]+max(0,min(s.n[k]-1,j))
    def table(s): return np.array(s.c+[(0,0,0)]*(256-len(s.c)),np.uint8)
def grow(m):
    n=m.copy(); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]; return n
def over(c,l,P=None,sep=None):
    """put layer l on c; sep: what the covered picture gets along the edge: 'line' its darkest tone, 'step' one tone darker, 'out' the outline colour"""
    m=l!=255
    if sep:
        e=grow(m)&~m&(c!=255); c[e]=P.dark[c[e]] if sep=='line' else P.down[c[e]] if sep=='step' else OUT
    c[m]=l[m]; return c
def outline(c): m=c!=255; c[grow(m)&~m]=OUT; return c
def tidy(l,rounds=2):
    """single stray pixels take the tone of their neighbours"""
    for _ in range(rounds):
        p=np.pad(l,1,constant_values=255); N=np.stack([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]); D=np.stack([p[:-2,:-2],p[:-2,2:],p[2:,:-2],p[2:,2:]])
        lone=(l!=255)&(N!=l).all(0)&((D==l).sum(0)<2)
        for y,x in zip(*np.nonzero(lone)):
            v=[q for q in N[:,y,x] if q!=255]
            if v: l[y,x]=max(set(v),key=v.count)
    return l
def flesh(P,ramp,B,th,bias=0.,n=5,base=1,clean=True):
    """B: muscles, (x0,y0,r0,x1,y1,r1,z) a tapering limb or ('e',x,y,rx,ry,z,turn) an egg. The one nearest the eye wins; its roundness gives the tone."""
    LX,LY,LZ=-.60*LIGHT[0],-.62,.50; z=np.full((FH,FW),-99.); s=np.zeros((FH,FW))
    for b in B:
        if b[0]=='e':
            _,cx,cy,rx,ry,z0=b[:6]; a=math.radians(b[6]) if len(b)>6 else 0; dx,dy=X_-cx,Y_-cy; u=(dx*math.cos(a)+dy*math.sin(a))/rx; v=(-dx*math.sin(a)+dy*math.cos(a))/ry; nx=u*math.cos(a)-v*math.sin(a); ny=u*math.sin(a)+v*math.cos(a); r=min(rx,ry)
        else:
            x0,y0,r0,x1,y1,r1,z0=b; L=(x1-x0)**2+(y1-y0)**2+1e-9; t=np.clip(((X_-x0)*(x1-x0)+(Y_-y0)*(y1-y0))/L,0,1); r=r0+(r1-r0)*t; nx=(X_-x0-(x1-x0)*t)/r; ny=(Y_-y0-(y1-y0)*t)/r
        d=nx*nx+ny*ny; ok=d<=1.0; nz=np.sqrt(np.clip(1-d,0,1)); zz=z0+nz*r; w=ok&(zz>z); z[w]=zz[w]; s[w]=(nx*LX+ny*LY+nz*LZ)[w]
    l=new(); m=z>-90; k=np.zeros((FH,FW),int)
    for t in th: k+=(s+bias)>t
    l[m]=(P(ramp,0)+np.clip(k+base,0,P.n[ramp]-1))[m]; return tidy(l) if clean else l
def ik(a,b,l1,l2,side):
    """elbow or knee between a and b; the two bones never change their length"""
    dx,dy=b[0]-a[0],b[1]-a[1]; d=max(1e-6,math.hypot(dx,dy)); D=max(abs(l1-l2)+.01,min(d,(l1+l2)*.999)); q=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-q*q)); ux,uy=dx/d,dy/d
    return (a[0]+ux*q-uy*h*side,a[1]+uy*q+ux*h*side),(a[0]+ux*D,a[1]+uy*D)
def stamp(l,rows,x,y,m):
    """a small hand-set picture, top left at x,y; '.' leaves what is there"""
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch not in '. ' and 0<=y+j<FH and 0<=x+i<FW: l[y+j,x+i]=m[ch]
    return l
def sheet(top,bot,tone,sag=(0,0),n=110,clean=True):
    """cloth between two curves; tone(p,q): p across 0..1, q down 0..1"""
    l=new(); T=np.array(top,float); B=np.array(bot,float); u=np.linspace(0,1,n); f=lambda A: np.stack([np.interp(u,np.linspace(0,1,len(A)),A[:,k]) for k in (0,1)],1); T=f(T); B=f(B); acc={}
    for i in range(n):
        for j in range(n):
            q=j/(n-1); b=4*q*(1-q); x=T[i,0]+(B[i,0]-T[i,0])*q+sag[0]*b; y=T[i,1]+(B[i,1]-T[i,1])*q+sag[1]*b; k=(int(round(y)),int(round(x)))
            if 0<=k[0]<FH and 0<=k[1]<FW:
                d=abs(y-k[0])+abs(x-k[1])
                if d<acc.get(k,(9,))[0]: acc[k]=(d,u[i],q)
    for k,(d,p,q) in acc.items():
        v=tone(p,q)
        if v is not None: l[k]=v
    return tidy(l) if clean else l
def along(fn,hx,hy,ang):
    """fn(u,v)->colour or None; u runs from the hand to the tip, v across"""
    l=new(); a=math.radians(ang); ca,sa=math.cos(a),-math.sin(a)
    for y in range(max(0,int(hy)-40),min(FH,int(hy)+41)):
        for x in range(max(0,int(hx)-40),min(FW,int(hx)+41)):
            dx,dy=x-hx,y-hy; k=fn(dx*ca+dy*sa,-dx*sa+dy*ca)
            if k is not None: l[y,x]=k
    return l

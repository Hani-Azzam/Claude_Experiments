"""Drawing tools for the three hero samples: muscles, cloth, blades and swooshes, all drawn pixel by pixel on one grid.
A frame is 96 x 64; the body stands at column 48 and row 60 is the first row BELOW the feet. Every picture is an array of colour numbers, 255 = empty."""
import numpy as np, math
FW,FH,GX,GY=96,64,48,60
Y_,X_=np.mgrid[:FH,:FW].astype(float)
LX,LY,LZ=-.56,-.64,.53                                # the moon: upper left, a little in front
OUT=0                                                # outline is colour 0 of every hero
new=lambda: np.full((FH,FW),255,np.uint8)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
class Pal:
    """named colour ramps, dark to light"""
    def __init__(s,**r):
        s.c=[rgb(r.pop('out','#140b1a'))]; s.r={}; s.dark=np.arange(256).astype(np.uint8); s.down=s.dark.copy()
        for k,v in r.items():
            i=len(s.c); s.r[k]=i; s.c+=[rgb(h) for h in v.split()]; n=len(v.split())
            for j in range(n): s.dark[i+j]=i; s.down[i+j]=i+max(0,j-1)
    def __call__(s,k,j=0): return s.r[k]+j
    def table(s): return np.array(s.c+[(0,0,0)]*(256-len(s.c)),np.uint8)
def grow(m):
    n=m.copy(); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]; return n
def over(c,l,P=None,sep=None):
    """put layer l on c; sep: 'line' = the covered picture gets its darkest tone along the edge, 'step' = one tone darker, 'out' = outline colour"""
    m=l!=255
    if sep:
        e=grow(m)&~m&(c!=255); c[e]=P.dark[c[e]] if sep=='line' else P.down[c[e]] if sep=='step' else OUT
    c[m]=l[m]; return c
def outline(c):
    m=c!=255; c[grow(m)&~m]=OUT; return c
def tidy(l):
    """single stray pixels take the tone of their neighbours: clean clusters"""
    for _ in range(2):
        p=np.pad(l,1,constant_values=255); N=np.stack([p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]); D=np.stack([p[:-2,:-2],p[:-2,2:],p[2:,:-2],p[2:,2:]])
        lone=(l!=255)&(N!=l).all(0)&((D==l).sum(0)<2)
        for y,x in zip(*np.nonzero(lone)):
            v=[q for q in N[:,y,x] if q!=255]
            if v: l[y,x]=max(set(v),key=v.count)
    return l
TH=(-.42,.02,.5,.86)                                 # where the tones change
def flesh(P,ramp,B,th=TH,base=1,bias=0.,n=5,clean=True):
    """B: muscles. (x0,y0,r0,x1,y1,r1,z) a tapering limb, or ('e',x,y,rx,ry,z) an egg. The one nearest the eye wins; its roundness gives the tone."""
    z=np.full((FH,FW),-99.); s=np.zeros((FH,FW))
    for b in B:
        if b[0]=='e':
            _,cx,cy,rx,ry,z0=b[:6]; a=math.radians(b[6]) if len(b)>6 else 0; dx,dy=X_-cx,Y_-cy; u=(dx*math.cos(a)+dy*math.sin(a))/rx; v=(-dx*math.sin(a)+dy*math.cos(a))/ry; nx=u*math.cos(a)-v*math.sin(a); ny=u*math.sin(a)+v*math.cos(a); r=min(rx,ry)
        else:
            x0,y0,r0,x1,y1,r1,z0=b; L=(x1-x0)**2+(y1-y0)**2+1e-9; t=np.clip(((X_-x0)*(x1-x0)+(Y_-y0)*(y1-y0))/L,0,1); r=r0+(r1-r0)*t; nx=(X_-x0-(x1-x0)*t)/r; ny=(Y_-y0-(y1-y0)*t)/r
        d=nx*nx+ny*ny; ok=d<=1.02; nz=np.sqrt(np.clip(1-d,0,1)); zz=z0+nz*r; w=ok&(zz>z); z[w]=zz[w]; s[w]=(nx*LX+ny*LY+nz*LZ)[w]
    l=new(); m=z>-90; k=np.zeros((FH,FW),int)
    for t in th: k+=(s+bias)>t
    l[m]=(P(ramp,base)+np.minimum(k,n-1))[m]; return tidy(l) if clean else l
def ik(a,b,l1,l2,side):
    """elbow or knee between a and b"""
    dx,dy=b[0]-a[0],b[1]-a[1]; d=max(1e-6,math.hypot(dx,dy)); D=min(d,(l1+l2)*.999); q=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-q*q)); ux,uy=dx/d,dy/d
    return (a[0]+ux*q-uy*h*side,a[1]+uy*q+ux*h*side),(a[0]+ux*D,a[1]+uy*D)
def stamp(c,art,x,y,m):
    """small hand-set picture, top left at x,y; '.' leaves what is there"""
    for j,r in enumerate(art.strip('\n').split('\n')):
        for i,ch in enumerate(r):
            if ch not in '. ' and 0<=y+j<FH and 0<=x+i<FW: c[y+j,x+i]=m[ch]
    return c
def sheet(top,bot,tone,sag=(0,0),n=90):
    """cloth between two curves (lists of points); tone(p,q)->colour, p across 0..1, q down 0..1; sag bends the middle"""
    l=new(); T=np.array(top,float); B=np.array(bot,float); u=np.linspace(0,1,n); f=lambda A: np.stack([np.interp(u,np.linspace(0,1,len(A)),A[:,k]) for k in (0,1)],1); T=f(T); B=f(B); acc={}
    for i in range(n):
        for j in range(n):
            q=j/(n-1); b=4*q*(1-q); x=T[i,0]+(B[i,0]-T[i,0])*q+sag[0]*b; y=T[i,1]+(B[i,1]-T[i,1])*q+sag[1]*b; k=(int(round(y)),int(round(x)))
            if 0<=k[0]<FH and 0<=k[1]<FW: d=abs(y-k[0])+abs(x-k[1]); acc[k]=min(acc.get(k,(9,0)),(d,tone(u[i],q)))
    for k,(d,v) in acc.items():
        if v is not None: l[k]=v
    return tidy(l)
def blade(fn,hx,hy,ang,shape=(FH,FW)):
    """fn(u,v)->colour or None; u runs from the hand to the tip, v across (v<0 is the left side seen from the hand)."""
    l=np.full(shape,255,np.uint8); a=math.radians(ang); ca,sa=math.cos(a),-math.sin(a)
    for y in range(shape[0]):
        for x in range(shape[1]):
            dx,dy=x-hx,y-hy
            if abs(dx)+abs(dy)>60: continue
            u=dx*ca+dy*sa; v=-dx*sa+dy*ca; k=fn(u,v)
            if k is not None: l[y,x]=k
    return l
def swoosh(cx,cy,R,a0,a1,w,cols,sq=1.,tilt=0.,tail=.75,shape=(FH,FW),streak=0):
    """a fat crescent from angle a0 (old, thin) to a1 (new, thick); cols outside to inside; sq flattens it, tilt turns the flattened circle"""
    l=np.full(shape,255,np.uint8); t=math.radians(tilt); sgn=1 if a1>a0 else -1; span=abs(a1-a0)
    for y in range(shape[0]):
        for x in range(shape[1]):
            dx,dy=x-cx,cy-y; u=dx*math.cos(t)+dy*math.sin(t); v=(-dx*math.sin(t)+dy*math.cos(t))/sq; r=math.hypot(u,v); a=math.degrees(math.atan2(v,u)); f=((a-a0)*sgn)%360
            if f>span: continue
            f/=span; th=w*min(1,f**tail)*(1 if f<.93 else max(0,(1-f)/.07)**.5); d=R-r
            if 0<=d<=th:
                if streak and d>th*.55 and int(r)%3==0 and f<streak: continue
                l[y,x]=cols[min(len(cols)-1,int(d/max(th,.01)*len(cols)*(1.15-.15*f)))]
    return l

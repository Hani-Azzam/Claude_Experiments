"""Drawing tools for the skeletons: bones set pixel by pixel on one grid. A picture is an array of colour numbers, 255 = empty.
The feet stand on row GY-1 at column GX. The moon shines from the upper left; LIGHT[0]=-1 lights from the right instead (for pictures that are mirrored later)."""
import numpy as np, math
FW,FH,GX,GY=136,104,64,76
LIGHT=[1]
E=255
new=lambda: np.full((FH,FW),E,np.uint8)
rgb=lambda h: tuple(int(h[i:i+2],16) for i in (1,3,5))
RAMPS=dict(out='#0b0e20',
 bone='#1c3542 #3c6470 #7aa39f #bccdb6 #ece9cf #fffef2',      # the swordsman: cool ivory, blue-green shadows
 old='#26343c #52695f #93a185 #cfc794 #f0e2ae #fffadb',       # the archer: older, yellower
 crack='#7c4634 #c08552',
 iron='#26324a #536a84 #93abb9 #dcebea', rust='#6e3a2e #b0653c',
 wood='#3a2026 #74402f #b3703f #e0ab6a', string='#a9c4c6', fletch='#4c7f93 #a8dbe0',
 cold='#3f86ad #93d6ea #ecfdff',
 eyes='#3fc8e8 #d9ffff', eyea='#c4481c #ffa238')
C=[]; R={}; N={}
for k,v in RAMPS.items(): v=v.split(); R[k]=len(C); N[k]=len(v); C+=[rgb(h) for h in v]
col=lambda k,j=0: R[k]+max(0,min(N[k]-1,j))
OUT=0
table=lambda: np.array(C+[(0,0,0)]*(256-len(C)),np.uint8)
down=np.arange(256).astype(np.uint8); dark=down.copy()
for k in R:
    for j in range(N[k]): down[R[k]+j]=R[k]+max(0,j-1); dark[R[k]+j]=R[k]
def grow(m):
    n=m.copy(); n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]; return n
def over(c,l,sep='out'):
    """lay l on c; a thin dark seam where it covers something keeps the bones apart"""
    m=l!=E
    if sep:
        e=grow(m)&~m&(c!=E); c[e]=OUT if sep=='out' else dark[c[e]]
    c[m]=l[m]; return c
def outline(c,open_=None):
    """dark line outside; holes that were kept open (between ribs) stay open"""
    m=c!=E; e=grow(m)&~m
    if open_ is not None: e&=~open_
    c[e]=OUT; return c
def put(l,x,y,v):
    if 0<=y<FH and 0<=x<FW: l[y,x]=v
rnd=lambda v: int(math.floor(v+.5))

# ---- a hand-set bone: rows of letters. B bone (toned by the light), 1-6 fixed tone, k hole, o see-through, e eye, c C crack, t tooth, d seam
def turn90(a,k): return np.rot90(a,-k)
def chars(rows):
    w=max(map(len,rows)); return np.array([list(r.ljust(w,'.')) for r in rows])
def tone(a,ramp,far=0,flat=.0,bias=0.,lx=None):
    """light a mask: roundness of the whole bone plus its edges; returns colours and the see-through map"""
    L=LIGHT[0] if lx is None else lx; h,w=a.shape; out=np.full((h,w),E,np.uint8); hole=a=='o'; solid=(a!='.')&~hole; cy,cx=(h-1)/2,(w-1)/2; bony=np.isin(a,list('BtcCd'))
    sol=lambda y,x: 0<=y<h and 0<=x<w and solid[y,x] and a[y,x]!='k'
    for y in range(h):
        for x in range(w):
            ch=a[y,x]
            if ch in '.o': continue
            if ch=='k': out[y,x]=OUT; continue
            if ch in 'eE': out[y,x]=('E',ch)[0] and (250 if ch=='e' else 251); continue
            nx,ny=(x-cx)/(w/2+.3),(y-cy)/(h/2+.3); s=(-.62*L*nx-.66*ny)*(1-flat)+bias
            t=4+(s>.52)-(s<-.34)-(s<-.66)
            if not sol(y+1,x): t-=1
            if not sol(y,x+L) and s<.2: t-=1
            t=max(2,t)
            if ch=='t': t=5 if s>-.5 else 4
            if ch=='d': t=1
            if ch.isdigit(): t=int(ch)-1
            if ch in 'cC': out[y,x]=col('crack',(1 if t>2 else 0) if ch=='c' else 0); continue
            out[y,x]=col(ramp,max(0,t-far))
    return out,hole
def stampc(l,hole,pic,ph,x,y):
    h,w=pic.shape
    for j in range(h):
        for i in range(w):
            if 0<=y+j<FH and 0<=x+i<FW:
                if pic[j,i]!=E: l[y+j,x+i]=pic[j,i]
                elif ph[j,i]: hole[y+j,x+i]=True
def line(x0,y0,x1,y1):
    """clean one-pixel line, without doubled corners"""
    x0,y0,x1,y1=map(rnd,(x0,y0,x1,y1)); dx,dy=x1-x0,y1-y0; n=max(abs(dx),abs(dy),1)
    return [(x0+rnd(dx*i/n-1e-6*(dx>0)),y0+rnd(dy*i/n-1e-6*(dy>0))) for i in range(n+1)]
def longbone(l,x0,y0,x1,y1,ramp,far=0,k0=1.5,k1=1.3,thick=2,loose=False):
    """shaft with knobby ends: one light line, a shadow line on the side away from the moon"""
    L=LIGHT[0]; pts=line(x0,y0,x1,y1); dx,dy=x1-x0,y1-y0; steep=abs(dy)>=abs(dx); sh=(L,0) if steep else (0,1)
    if thick==2:
        for x,y in pts: put(l,x+sh[0],y+sh[1],col(ramp,2-far))
    for x,y in pts: put(l,x,y,col(ramp,4-far))
    def knob(p,r):
        cx,cy=p; cells=[(0,0),(1,0),(0,1),(1,1)] if r<1.3 else [(0,0),(1,0),(0,1),(1,1),(-1,0),(0,-1)] if r<1.5 else [(a,b) for a in(-1,0,1) for b in(-1,0,1)]
        for a,b in cells: put(l,cx+a*L,cy+b,col(ramp,(5 if a+b<=0 and r>=1.5 else 4 if a+b<=1 and a<1 else 3 if a+b<2 else 2)-far))
    if not loose: knob(pts[0],k0); knob(pts[-1],k1); return
    for p,o in ((pts[0],-1),(pts[-1],1)):                     # a bone that lies about shows its two knuckles at each end
        x,y=p
        if abs(abs(dx)-abs(dy))<=1.5: sx,sy=(1 if dx>0 else -1)*o,(1 if dy>0 else -1)*o; cells=[(0,0,4),(sx,0,4),(0,sy,4),(-sx,sy,4),(sx,-sy,4)]
        elif steep: cells=[(-L,0,5),(0,0,4),(L,0,3),(2*L,0,2)]
        else: cells=[(0,-1,5),(0,0,4),(0,1,3),(0,2,2)]
        for a,b,t in cells: put(l,x+a,y+b,col(ramp,t-far))
def ik(a,b,l1,l2,side):
    dx,dy=b[0]-a[0],b[1]-a[1]; d=max(1e-6,math.hypot(dx,dy)); D=max(abs(l1-l2)+.01,min(d,(l1+l2)*.999)); q=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(0,l1*l1-q*q)); ux,uy=dx/d,dy/d
    return (a[0]+ux*q-uy*h*side,a[1]+uy*q+ux*h*side),(a[0]+ux*D,a[1]+uy*D)
def along(fn,hx,hy,ang,reach=34):
    """fn(u,v) -> colour or None; u from the hand to the tip, v across; ang: 0 forward, 90 up"""
    l=new(); a=math.radians(ang); ca,sa=math.cos(a),-math.sin(a)
    for y in range(max(0,int(hy)-reach),min(FH,int(hy)+reach+1)):
        for x in range(max(0,int(hx)-reach),min(FW,int(hx)+reach+1)):
            dx,dy=x-hx,y-hy; k=fn(dx*ca+dy*sa,-dx*sa+dy*ca)
            if k is not None: l[y,x]=k
    return l

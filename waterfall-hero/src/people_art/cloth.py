"""The soft end of the cap: a little chain that is really simulated, and drawn in clean pixels. cap.js is the same thing for the game.
Every point feels still air (drag), weight, a wave that runs along the cloth while it moves, and its neighbours (bend). Distances in true pixels, seconds."""
from body import *
DT=.015; COMB=2600
class Chain:
    def __init__(s,V,ax,ay,side=-1):
        s.V=V; s.t=0.; n=V['links']; L=V['link']; s.p=[[ax+side*i*L*.45,ay+i*L*.85] for i in range(n+1)]; s.q=[a[:] for a in s.p]; s.a=(ax,ay)
    def step(s,ax,ay,back,head,ground=None):
        """ax,ay: where the cloth is sewn on; back: -1 if the back of his head is to the left, 1 to the right; head: (x,y,r) the cloth never goes into it"""
        V=s.V; p,q=s.p,s.q; n=V['links']; L=V['link']; s.t+=DT; keep=max(0,1-V['drag']*DT); p[0][0],p[0][1]=ax,ay
        for i in range(1,n+1):
            a=p[i]; vx,vy=a[0]-q[i][0],a[1]-q[i][1]; q[i][0],q[i][1]=a[0],a[1]; u=i/n; sp=min(1,math.hypot(vx,vy)/DT/110); b=p[i-1]; dx,dy=a[0]-b[0],a[1]-b[1]; d=math.hypot(dx,dy) or 1
            w=V['wave']*(.12*V.get('calm',1.)+sp)*(.35+.65*u)*math.sin(s.t*V['beat']-i*V['lag'])*DT*DT
            if (a[0]-head[0])*back<2 and a[1]<head[1]+head[2]: vx+=back*COMB*DT*DT        # cloth that lies over the wrong side of his head slides to the back
            a[0]+=vx*keep-dy/d*w; a[1]+=vy*keep+V['weight']*DT*DT+dx/d*w
        r=V['root']; k=r[2]; p[1][0]+=(ax+back*r[0]*L-p[1][0])*k; p[1][1]+=(ay+r[1]*L-p[1][1])*k
        for i in range(2,n+1):                                                  # bend: every link wants to go on like the one before
            a,b,c=p[i-2],p[i-1],p[i]; k=V['bend']; z=V.get('curl',0)*back; dx,dy=b[0]-a[0],b[1]-a[1]; c[0]+=(b[0]+dx*math.cos(z)-dy*math.sin(z)-c[0])*k; c[1]+=(b[1]+dx*math.sin(z)+dy*math.cos(z)-c[1])*k
        for _ in range(6):
            for i in range(1,n+1):
                a,b=p[i-1],p[i]; dx,dy=b[0]-a[0],b[1]-a[1]; d=math.hypot(dx,dy) or 1; z=(d-L)/d
                if i==1: b[0]-=dx*z; b[1]-=dy*z
                else: a[0]+=dx*z*.4; a[1]+=dy*z*.4; b[0]-=dx*z*.6; b[1]-=dy*z*.6
            for i in range(2,n+1):
                b=p[i]; dx,dy=b[0]-head[0],b[1]-head[1]; d=math.hypot(dx,dy) or 1
                if d<head[2]: b[0]+=dx/d*(head[2]-d)*.5; b[1]+=dy/d*(head[2]-d)*.5
                if ground is not None and b[1]>ground-1.5: b[1]=ground-1.5
def curve(p,k=5):
    """a smooth line through the points"""
    o=[]; n=len(p)
    for i in range(n-1):
        a,b,c,d=p[max(0,i-1)],p[i],p[i+1],p[min(n-1,i+2)]
        for j in range(k):
            t=j/k; o.append(tuple(.5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-d[m])*t*t+(3*b[m]-a[m]-3*c[m]+d[m])*t*t*t) for m in (0,1)))
    return o+[tuple(p[-1])]
def width(V,s):
    w=V['wide']; u=s*(len(w)-1); i=min(len(w)-2,int(u)); return w[i]+(w[i+1]-w[i])*(u-i)
def ribbon(ch,ox,oy,V=None):
    """picture of the cloth; ox,oy: the place in the world that is pixel 0,0 of the picture"""
    V=V or ch.V; C=curve([(x-ox,y-oy) for x,y in ch.p]); N=len(C)-1; l=new(); xs=[a[0] for a in C]; ys=[a[1] for a in C]; A=P('cap',0)
    for y in range(max(1,int(min(ys))-6),min(FH-1,int(max(ys))+7)):
        for x in range(max(1,int(min(xs))-6),min(FW-1,int(max(xs))+7)):
            best=1e9
            for i in range(N):
                ax,ay=C[i]; dx,dy=C[i+1][0]-ax,C[i+1][1]-ay; LL=dx*dx+dy*dy or 1e-9; tq=((x-ax)*dx+(y-ay)*dy)/LL; u=max(0,min(1,tq)); ex,ey=x-ax-dx*u,y-ay-dy*u; d=ex*ex+ey*ey-i*1e-6
                if d<best: best=d; s=(i+u)/N; E=(ex,ey); side=1 if dx*ey-dy*ex>0 else -1; over_=(tq-1)*math.sqrt(LL) if i==N-1 else 0
            r=width(V,s); d=math.sqrt(max(0,best))
            if V.get('fur'): r+=V['fur']*((s*V['tufts'])%1-.5)*(1 if side*(1 if C[-1][0]<C[0][0] else -1)<0 else .4)
            if d>r or over_>V.get('round',9): continue
            if V.get('fork') and s>V['fork'] and d<(s-V['fork'])/(1-V['fork'])*r*.75: continue      # swallow tail
            nx,ny=E[0]/r,E[1]/r; z=math.sqrt(max(0,1-nx*nx-ny*ny)); k=-.60*nx-.62*ny+.50*z+V['fold']*math.sin(s*V['folds']*6.2832-ch.t*V['beat']*.5)
            tone=(k>-.42)+(k>.06)+(k>.62); q=A+tone
            for s0,s1,ramp,dt in V.get('bands',()):
                if s0<=s<s1: q=P(ramp,max(0,min(P.n[ramp]-1,tone+dt)))
            l[y,x]=q
    return calm(l)
def calm(l):
    """a single stray pixel takes the tone most of its neighbours have (first of up, down, left, right if they differ)"""
    o=l.copy()
    for y,x in zip(*np.nonzero(l!=255)):
        v=l[y,x]; N=[l[y-1,x],l[y+1,x],l[y,x-1],l[y,x+1]]; D=[l[y-1,x-1],l[y-1,x+1],l[y+1,x-1],l[y+1,x+1]]
        if v in N or sum(d==v for d in D)>=2: continue
        N=[n for n in N if n!=255]
        if N: o[y,x]=max(N,key=N.count)
    return o
def dress(c,l,keep=('cap',)):
    """cloth on the finished picture of the man: its dark outline never cuts the cap itself, so that cap and cloth are one piece"""
    o=c.copy(); m=l!=255; e=grow(m)&~m; A=P('cap',0); e&=~((c>A)&(c<A+4)); o[e]=OUT; o[m]=l[m]; return o

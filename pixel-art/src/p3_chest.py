"""3D -> pixel art: a signed-distance-field scene ray-marched at 112x158, one ray per pixel, then
snapped to hand-picked colour ramps with depth/material outlines. No drawing at all."""
import numpy as np, math, random, sys
from multiprocessing import Pool
from px import *
W,H,N,MS=112,158,64,60; PPU=25.; PITCH=.46
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
YY,XX=np.mgrid[:H,:W]; D=B4[YY%4,XX%4]
RAMP=[[rgb(c) for c in r.split()] for r in (
 '#2a1226 #54203a #8a3540 #bd5a3f #e58a4b #ffc27a',   # 0 wood
 '#33204a #6b3a4e #b8702f #eaa52f #ffd84f #fff6b8',   # 1 gold trim
 '#5a2a3a #b8602f #f09c2b #ffcf45 #ffec8a #fffbe0',   # 2 treasure + coins
 '#1a1538 #2c2658 #453d80 #6660a8 #948fd0 #c9c6f0',   # 3 stone
 '#16306a #1f64b4 #2aa6de #5fe0ee #b4fbf0 #ffffff',   # 4 gem
 '#120a20 #1e1030 #341a3c #5c2c40 #a85a3a #f0a848')]  # 5 chest inside
PAL=np.array(RAMP,np.uint8)
L=np.array([-.55,.72,.55]); L/=np.linalg.norm(L)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def back(t): t=min(1,max(0,t)); return 1+2.4*(t-1)**3+1.4*(t-1)**2
def rot(a,b,t): c,s=math.cos(t),math.sin(t); return a*c-b*s,a*s+b*c
def box(x,y,z,hx,hy,hz,r=0):
    qx,qy,qz=abs(x)-hx+r,abs(y)-hy+r,abs(z)-hz+r
    return np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2+np.maximum(qz,0)**2)+np.minimum(np.maximum(qx,np.maximum(qy,qz)),0)-r
def pose(f):
    p=dict(yaw=-.52+2*math.pi*ss(1,15,f)+.10*math.sin(2*math.pi*f/N)); p['hop']=max(0,1.0*4*((f-2)/13)*(1-(f-2)/13)) if 2<=f<=15 else 0
    sq={15:.80,16:.86,17:1.06,18:.97,19:.92,20:.84,21:.82,22:1.16,23:1.12,24:1.02,25:.97,57:.88,58:.94,59:1.05,60:1.01,0:.96,1:.86,2:1.1,3:1.08}; p['sq']=sq.get(f,1)
    p['lid']=1.72*back((f-21)/6) if f<50 else 1.72*(1-ss(50,57,f)**1.5)
    p['open']=ss(21,24,f)*(1-ss(50,56,f)); g=back((f-22)/9)*(1-ss(46,54,f)); p['gem']=(0.75+2.45*g+.07*math.sin(f*.45),   .1+.50*min(1,max(0,(f-22)/5))*(1-ss(48,54,f)), f*.196) if 22<=f<=54 else None
    p['coins']=[]
    r=random.Random(11)
    for i in range(13):
        a=i/13*2*math.pi+r.uniform(-.2,.2); sp=r.uniform(.055,.105); v=r.uniform(.22,.32); t=f-22-r.randint(0,3); y=1.0+v*t-.0125*t*t
        sx,sz,ph,ws=math.cos(a)*sp,math.sin(a)*sp*.8,r.random()*6,r.uniform(.35,.6)
        if t>=0 and y>-2.6: p['coins'].append((sx*t,y,sz*t,ph+ws*t,ph*2+.2*t))
    return p
def scene(x,y,z,p,mat=False):
    ds=[];ids=[]
    def put(d,m): ds.append(d); ids.append(m)
    # pedestal
    r=np.hypot(x,z); oc=np.maximum(np.maximum(abs(x),abs(z)),(abs(x)+abs(z))*.7071)
    put(np.maximum(oc-1.62,abs(y+.17)-.17),3); put(np.maximum(oc-1.86,abs(y+.62)-.28),3); put(np.maximum(oc-1.5,abs(y+1.9)-1.1),3)
    s=p['sq']; X,Z=rot(x,z,p['yaw']); q=s**-.5; X,Z,Y=X/q,Z/q,(y-p['hop'])/s
    k=min(s,q)
    outer=box(X,Y-.5,Z,1.05,.5,.68,.05); inner=box(X,Y-.75,Z,.92,.66,.55)
    body=np.maximum(outer,-inner)
    band=(abs(abs(X)-.62)<.11)|(Y<.1)|(Y>.88)|((abs(X)>.93)&(abs(Z)>.5))
    m=np.where(inner<.03,5,np.where(band,1,0)) if mat else 0
    put(body*k,m)
    put((np.maximum(box(X,Y-.8,Z-.72,.17,.2,.07,.03),-box(X,Y-.77,Z-.8,.045,.09,.05)))*k,1)
    # treasure heap inside
    heap=(np.sqrt((X/.95)**2+((Y-.45)/.42)**2+(Z/.6)**2)-1)*.4+.035*np.sin(X*17)*np.sin(Z*17+X*5); put(np.maximum(heap,inner)*k,2)
    # lid: half barrel hinged at the back
    a=p['lid']; ly,lz=Y-1.0,Z+.68; lz,ly=rot(lz,ly,-a); lz=lz-.68
    rr=np.sqrt((ly/.86)**2+lz**2)*.9; o=np.maximum(np.maximum(rr-.70*.9,abs(X)-1.08),-ly); inn=np.maximum(np.maximum(rr-.56*.9,abs(X)-.94),-ly-.1)
    lid=np.maximum(o,-inn); band=(abs(abs(X)-.62)<.11)|(abs(X)>.97)|(ly<.11)
    put(lid*k,np.where(inn<.03,5,np.where(band,1,0)) if mat else 0)
    put(box(X,ly-.02,lz-.72,.13,.13,.06,.03)*k,1)
    if p['gem']:
        gy,gs,ga=p['gem']; y_,z_=rot(y-gy,z,-.16); u,w=rot(x,z_,ga); v=y_; g=v-.62*gs
        for i in range(6):
            c,sn=math.cos(i*math.pi/3),math.sin(i*math.pi/3); h=u*c+w*sn
            g=np.maximum(g,np.maximum(h*.84-v*.543-.62*gs,h*.66+v*.751-.66*gs))
        put(g,4)
    for cx,cy,cz,a1,a2 in p['coins']:
        u,v=rot(x-cx,y-cy,a2); v,w=rot(v,z-cz,a1); put(np.maximum(np.hypot(u,v)-.17,abs(w)-.035),2)
    dd=np.stack(ds)
    if not mat: return dd.min(0)
    i=dd.argmin(0); mm=np.stack([np.broadcast_to(m,x.shape) for m in ids]); return dd.min(0),np.take_along_axis(mm,i[None],0)[0],i
cp,sp=math.cos(PITCH),math.sin(PITCH)
def render(f):
    p=pose(f); sx=(XX-W/2+.5)/PPU; sy=(107-YY)/PPU
    # orthographic camera looking down by PITCH
    shake=(1 if f in(16,22) else -1 if f in(17,23) else 0)/PPU
    ox,oy,oz=sx,(sy+shake)*cp+6*sp,-(sy+shake)*sp+6*cp; dy,dz=-sp,-cp
    t=np.zeros((H,W)); hit=np.zeros((H,W),bool); act=np.ones((H,W),bool)
    for _ in range(90):
        d=scene(ox[act],oy[act]+dy*t[act],oz[act]+dz*t[act],p); ta=t[act]+d*.8; t[act]=ta
        h=np.zeros_like(act); h[act]=d<.004; hit|=h; act&=~h; act&=t<13
        if not act.any(): break
    hit|=(act&(t<13)); x,y,z=ox,oy+dy*t,oz+dz*t; e=.012
    m=np.full((H,W),-1); pid=np.full((H,W),-1); n=np.zeros((H,W,3))
    q=(x[hit],y[hit],z[hit]); _,m[hit],pid[hit]=scene(*q,p,True)
    g=np.stack([scene(q[0]+e*(i==0),q[1]+e*(i==1),q[2]+e*(i==2),p)-scene(q[0]-e*(i==0),q[1]-e*(i==1),q[2]-e*(i==2),p) for i in range(3)],-1); n[hit]=g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-6)
    dif=np.maximum(n@L,0); v=.16+.62*dif+.10*n[...,1]
    # hard shadow ray (keeps crisp shapes)
    sh=np.ones(hit.sum()); st=np.full(hit.sum(),.06)
    for _ in range(26):
        d=scene(q[0]+L[0]*st,q[1]+L[1]*st,q[2]+L[2]*st,p); sh[d<.006]=0; st+=np.clip(d,.03,.4)
    S=np.ones((H,W)); S[hit]=sh; v=v-.30*(1-S)*(dif>0)
    # treasure glow: warm light from the open chest and cool light from the gem
    O=p['open']; gv=np.stack([-x,1.25-y,-z],-1); dl=np.linalg.norm(gv,axis=-1); gl=np.maximum((n*gv).sum(-1)/np.maximum(dl,.1),0)/(1+dl**2*.5)
    v=v+O*np.where(m==5,.55,np.where(m==2,.12,.35))*np.where(m==5,.3+gl,gl)
    ang=np.arctan2(z,x)
    v=np.where(m==0,v-.10*((np.floor((y-p['hop'])*5.2)%2)==0)+.0,v)
    half=n@np.array([L[0],L[1]+sp,L[2]+cp])/np.linalg.norm([L[0],L[1]+sp,L[2]+cp]); v=np.where((m==1)|(m==2),v+.35*np.maximum(half,0)**14,v)
    if p['gem']:
        v=np.where(m==4,.36+.42*(n[...,0]*-.75+n[...,1]*.55+n[...,2]*.25)+.13*np.sin(n[...,0]*8+f*.0),v)
    v=np.where((m==2)&(pid<=8),v-.06+.10*np.sin(x*19+z*7)*np.sin(z*23),v)
    im=background(f,p); lv=np.clip(np.floor(v*6+(D-.5)*np.where(m==3,.8,np.where(m==4,0,.35))),0,5).astype(int)
    im[hit]=PAL[m[hit],lv[hit]]
    # runes on the pedestal light up when it opens
    a8=(ang+math.pi/8)%(math.pi/4)-math.pi/8; rune=hit&(m==3)&(y<-.42)&(y>-.82)&(n[...,1]<.3)&(z>0)
    fa=np.round(ang/(math.pi/4))*math.pi/4; ax=x*-np.sin(fa)+z*np.cos(fa); ry=y+.62; ru=rune&(((abs(abs(ax)+abs(ry)*1.0-.15)<.034))|((abs(ax)<.025)&(abs(ry)<.05)))
    im[ru]=rgb('#5fe0ee') if O>.6 else rgb('#2aa6de') if O>.15 else rgb('#1f64b4')
    # outlines: silhouette + depth breaks dark, convex top edges bright
    T=np.where(hit,t,99); edge=np.zeros((H,W),bool); 
    for ax_,s in ((0,1),(0,-1),(1,1),(1,-1)):
        o=np.roll(T,s,ax_); po=np.roll(pid,s,ax_); mo=np.roll(m,s,ax_)
        edge|=hit&(T-o>.13)&(po!=pid)          # farther pixel next to a nearer object
        im[hit&(o==99)&(m!=4)]=rgb('#160c24')
        gm=hit&(m==4)&(o==99); im[gm]=rgb('#16306a')
        crease=hit&(mo!=m)&(m==0)&(np.abs(T-o)<.13); im[crease]=PAL[0,0]
    im[edge]=rgb('#160c24')
    for ax_ in (0,1):   # bright facet edges on the gem
        o=np.roll(n,1,ax_); im[(m==4)&(np.roll(m,1,ax_)==4)&((o*n).sum(-1)<.93)&~edge]=PAL[4,4]
    im[(m==4)&(n[...,1]>.93)]=PAL[4,4]
    up=np.roll(n[...,1],1,0); top=hit&(m==3)&(n[...,1]<.5)&(up>.8)&(np.abs(np.roll(T,1,0)-T)<.12); im[top]=PAL[3,5 if O>.5 else 4]
    fx(im,f,p); return im
def background(f,p):
    im=np.zeros((H,W,3),np.uint8); cs=[rgb(h) for h in ('#1c1033','#26153f','#34194d','#4a2159','#6b2d60')]
    cx,cy=W/2,66; d=np.hypot(XX-cx+.5,(YY-cy)); O=p['open']; v=2.6-d/26+O*1.3
    a=np.arctan2(YY-cy,XX-cx+.5); ray=((a/(2*math.pi)*12+f/N*2)%1)<.5
    v=v+np.where(ray,.95*O,0)*np.clip(1.6-d/70,0,1); i=np.clip(np.floor(v+D*.9-.45),0,4).astype(int); im[:]=np.array(cs,np.uint8)[i]
    if O>.3:
        w=np.array([rgb('#6b2d60'),rgb('#a8485e'),rgb('#e07c54')],np.uint8); r=ray&(d<62*O); k=np.clip(np.floor(2.7-d/24+D*.9-.4),-1,2).astype(int); g=r&(k>=0); im[g]=w[k[g]]
    return im
r_=random.Random(3); SP=[(r_.randint(8,W-9),r_.randint(8,100),r_.randint(23,46),r_.choice(('#fff6b8','#b4fbf0'))) for _ in range(20)]
def fx(im,f,p):
    def dot(x,y,c):
        if 0<=x<W and 0<=y<H: im[y,x]=c
    for x,y,t0,c in SP:
        a=f-t0
        if 0<=a<7:
            R=(0,1,2,3,2,1,0)[a]; c1=rgb(c)
            for k in range(-R,R+1): dot(x+k,y,c1); dot(x,y+k,c1)
            if R==3: dot(x+1,y+1,c1);dot(x-1,y-1,c1);dot(x+1,y-1,c1);dot(x-1,y+1,c1)
    if 22<=f<27:    # burst ring
        R=(f-21)*13; 
        for i in range(24):
            a=i/24*2*math.pi+.1; 
            for q in range(4 if i%2 else 7): dot(int(W/2+(R+q)*math.cos(a)),int(72+(R+q)*math.sin(a)*.9),rgb('#fff6b8' if f<25 else '#ffc27a'))
    for t0 in (15,57):   # landing dust
        a=f-t0
        if 0<=a<6:
            for s in (-1,1):
                for q in range(4):
                    x=int(W/2+s*(27+a*2.2+q*3)); y=int(110-q*1.2-a*.8); r=max(0,2-(a+q)//3)
                    for i in range(-r,r+1):
                        for j in range(-r,r+1):
                            if abs(i)+abs(j)<=r: dot(x+i,y+j,rgb('#c9c6f0') if j<0 else rgb('#948fd0'))
if __name__=='__main__':
    with Pool(4) as P_: fr=P_.map(render,range(N))
    gif(fr,'3_loot_chest.gif',5,MS)
    sheet([fr[i] for i in (0,7,16,21,23,26,31,38,51,57)],sys.argv[1],5,3)

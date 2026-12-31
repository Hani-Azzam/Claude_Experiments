"""The performance: fox puppet, fire, marshmallow, smoke.  Every pose is re-voxelised on the
one shared grid (no rotated cubes), 100 poses at 12.5 poses/s = 8.0 s loop."""
import numpy as np, math
from scene import *
N=100; CAMAZ=29
smooth=lambda u:u*u*(3-2*u)
def kf(t,keys):
    """eased looping keyframes; a key (f,v,'s') snaps (no ease-in: fast out), default smoothstep"""
    t%=N; ks=[k if len(k)==3 else (*k,'e') for k in keys]
    if t<ks[0][0]: a,b=ks[-1],ks[0]; f0=a[0]-N; f1=b[0]
    else:
        for i,k in enumerate(ks):
            if k[0]<=t: a=k; b=ks[(i+1)%len(ks)]; f0=a[0]; f1=b[0] if i+1<len(ks) else b[0]+N
    u=(t-f0)/max(f1-f0,1e-6); u={'e':smooth(u),'s':1-(1-u)**2.2,'l':u,'h':0. if u<1 else 1.}[b[2]]
    A,B=np.array(a[1],float),np.array(b[1],float); r=A+(B-A)*u
    return float(r) if r.ndim==0 else r
def held(t,keys):
    t%=N; v=keys[-1][1]
    for f,x in keys:
        if f<=t: v=x
    return v
R=lambda v:int(math.floor(v+.5))
# ---------------------------------------------------------------- key poses
# story beats: toast | catches fire | startle, hold | big breath | puff | regard the charcoal | bite, tug, gulp | chew | bag | skewer | back
IGN,OUT,BITE1,BITE2,RISE,PUSH=20,46,61,65,73,83
def breath(t):
    """short inhale, longer exhale, 5 per loop, one of them shallower"""
    u=(t%20)/20; b=math.sin(math.pi*u/.4) if u<.4 else -.55*math.sin(math.pi*(u-.4)/.6); return b*(.7 if 80<=t%N else 1)
def pose(t):
    p={}
    calm=lambda t:kf(t,[(0,1),(18,1),(22,0),(49,0),(53,1),(57,0),(90,0),(95,1),(99,1)])
    big=lambda t:kf(t,[(0,0),(33,0),(38,1.6),(41,1.7),(46,-.9),(51,0)])
    p['breath']=breath(t)*calm(t)+big(t)                    # chest leads, shoulders follow one pose later, head another
    p['breath1']=breath(t-1)*calm(t)+big(t-1); b2=breath(t-2)*calm(t)
    p['bob']=kf(t,[(0,0),(19,0),(22,-2),(24,5,'s'),(27,3),(32,3),(35,0),(38,2),(41,3),(43,-1,'s'),(46,-2),(49,0),(56,0),(60,1),(61,0),(63,1),(65,-1,'s'),(67,0),(83,0),(85,-2),(87,1),(89,0)])+(b2>.45)
    if 66<=t<77: p['bob']-=(1 if (t-66)%4>1 else 0)           # chewing
    p['hy']=kf(t,[(0,0),(10,0),(15,-1),(19,-1),(22,-2),(24,3,'s'),(32,3),(35,1),(38,4),(41,5),(43,-3,'s'),(46,-3),(48,-1),(50,-2),(54,-1),(57,-1),(60,-2),(61,-2),(63,0),(65,-2,'s'),(68,0)])
    p['hx']=kf(t,[(0,0),(41,0),(43,-1,'s'),(47,-1),(50,0),(60,0),(61,-1),(63,2),(65,-1,'s'),(68,0),(70,0),(73,2),(77,2),(81,0)])
    p['turn']=R(kf(t,[(0,-1),(20,-1),(22,-1),(24,-2,'s'),(57,-2),(66,-1),(70,0),(73,2),(77,2),(81,0),(86,0),(90,-1)]))
    p['tilt']=kf(t,[(0,0),(2,0),(6,1.6),(16,1.6),(19,0),(48,0),(51,-1.8),(55,-1.8),(58,0),(67,0),(69,1.4),(71,1.4),(73,-1.2),(78,-1.2),(82,0)])
    p['eyes']=held(t,[(0,'open'),(7,'half'),(8,'shut'),(9,'half'),(10,'open'),(13,'half'),(14,'happy'),(22,'open'),(23,'wide'),(35,'open'),(37,'half'),(41,'squeeze'),(47,'open'),(52,'shut'),(53,'open'),(61,'squeeze'),(64,'open'),(65,'squeeze'),(67,'happy'),(74,'open'),(84,'happy'),(88,'open'),(93,'shut'),(94,'open')])
    p['mouth']=held(t,[(0,'smile'),(23,'gasp'),(34,'small'),(41,'blow'),(47,'small'),(55,'smile'),(58,'open'),(61,'flat'),(64,'open'),(65,'flat'),(67,'chewA'),(77,'smile')])
    if 66<=t<77: p['mouth']='chewB' if (t-66)%4>1 else 'chewA'
    p['cheek']=held(t,[(0,0),(35,1),(37,2),(43,1),(46,0),(61,1),(64,0),(65,2),(76,1),(78,0)])
    if 67<=t<76: p['cheek']=2 if (t-66)%4<2 else 1
    # ears: (lift, sideways) per ear
    e=kf(t,[(0,0),(20,0),(22,-1.5),(24,2,'s'),(32,2),(36,0),(42,-2.5),(47,-2.5),(51,0)])
    p['earL']=[e,0.]; p['earR']=[e,0.]                       # L = +x ear (camera side)
    p['earL'][1]=held(t,[(0,0),(3,2.4),(4,1),(5,2.4),(6,1),(7,0)])
    p['earR'][1]=held(t,[(0,0),(54,2.2),(55,.8),(56,2.2),(57,0),(95,2.2),(96,.8),(97,2.2),(98,0)])
    # tail
    p['tph']=2*math.pi*(kf(t,[(0,0),(21,1.0,'l'),(32,1.15,'l'),(50,1.7,'l'),(62,2.2,'l'),(80,4.0,'l'),(99.999,5,'l')]))
    p['tamp']=kf(t,[(0,2.6),(19,2.6),(23,.4),(33,.5),(50,2),(63,3.4),(78,3.4),(86,2.6)])
    p['tlift']=kf(t,[(0,0),(20,0),(22,-2),(25,5,'s'),(33,4),(41,2),(50,0)])
    p['tpuff']=kf(t,[(0,0),(22,0),(24,1.6,'s'),(34,1.4),(45,0)])
    p['wind']=kf(t,[(0,0),(22,0),(25,4,'s'),(32,2),(41,2),(44,-1),(51,0)])
    # stick: rear paw & tip in world space.  The tip works high and clear of the campfire's own column
    p['hand']=kf(t,[(0,(41,33,G+12)),(20,(41,33,G+12)),(22,(41,33,G+11)),(24,(41,35,G+15),'s'),(33,(41,35,G+14)),(38,(41,35,G+14)),(43,(40,34,G+13)),(50,(40,34,G+13)),(56,(39,33,G+12)),(60,(37,32,G+12)),(61,(38,32,G+12)),(65,(39,32,G+12)),(69,(33,31,G+13)),(85,(33,31,G+13)),(89,(38,32,G+12)),(94,(41,33,G+12))])
    toast=(30,20,G+20)
    p['tip']=kf(t,[(0,toast),(13,toast),(16,(30,20,G+19)),(20,(30,20,G+19)),(22,(30,20,G+18)),(24,(24,23,G+32),'s'),(27,(24,23,G+30)),(33,(24,23,G+30)),(38,(25,24,G+28)),(41,(25,24,G+28)),(44,(25,23,G+27)),(47,(26,24,G+26)),(56,(27,25,G+25)),(60,(32,29,G+22)),(61,(33,29,G+22)),(63,(32,29,G+22)),(65,(35,30,G+22),'s'),(66,(35,29,G+21)),(70,(46,28,G+15)),(82,(46,28,G+15)),(83,(45,28,G+15)),(85,(46,28,G+15)),(89,(41,19,G+19)),(94,(30,20,G+21)),(97,toast)])
    if 25<=t<32: p['tip']=p['tip']+np.array([(-1)**t*.6,0,0])
    # near paw: 0 = on the stick; otherwise it follows 'paw' through the bag and back
    p['free']=kf(t,[(0,0),(65,0),(68,1),(86,1),(89,0)])
    p['pawk']=kf(t,[(0,(46,33,G+12)),(65,(46,33,G+12)),(69,(55,35,G+13)),(71,(55,36,G+6),'s'),(73,(55,36,G+4)),(77,(55,34,G+12)),(82,(51,27,G+12)),(83,(46,27,G+12),'s'),(84,(46,27,G+12)),(87,(47,30,G+12)),(89,(46,33,G+12))])
    p['foot']=1 if (t%20) in(4,5,14,15) and (t<19 or t>92) else 0
    if 66<=t<80: p['foot']=1 if t%4<2 else 0
    if 23<=t<30: p['foot']=3
    return p
# ---------------------------------------------------------------- fox
def head(V,cx,cy,cz,p):
    v=np.zeros((44,40,44),np.uint8); O=np.array([22,20,6]); o=ID
    X,Y,Z=np.mgrid[:44,:40,:44].astype(float); X-=O[0];Y-=O[1];Z-=O[2]; A=abs(X)
    m=((A/10.6)**2.7+(abs(Z-7.3)/8.0)**2.7)**(4/2.7)+(abs(Y)/8.3)**np.where(Y<0,8,4)<=1
    v[m]=o['orange']; v[m&(Z<=2)]=o['oshade']
    top=m&(Z>=11)&(Y<=1)&(A<=1+(Z<14)*.5); v[top]=o['olight']                       # small forehead blaze
    cr=m&(Y<=0)&(Z<=3.2+np.clip(A-3.5,0,9)*.5+(Y<-6)*0); v[cr]=o['cream']; v[cr&(Z<=0)]=o['creamsh']
    ck=p['cheek']
    for a,z0,z1 in((9,1,7),(10,1,8),(11,2,7),(12,3,7),(13,5,6)):       # cheek tufts
        v[(A==a)&(Z>=z0)&(Z<=z1)&(Y>=-5)&(Y<=0-(a>11))]=o['cream']
    if ck:
        r=(2.9,3.9)[ck-1]; q=((A-7)/r)**2+((Y+6)/(r-.3))**2+((Z-2.4)/(r-.8))**2<=1; v[q&(v!=o['cream'])]=o['cream']
        if ck==2: v[q&(abs(A-8)<=1)&(abs(Z-3)<=.5)]=o['pink']
    tx=p['turn']; XX=X-tx; AA=abs(XX)
    # muzzle: one rounded block that grows straight out of the cheeks
    mz=(AA<=3)&(Y>=-11)&(Y<=-5)&(Z>=-1)&(Z<=4)&~((AA>=3)&((Z>=4)|(Z<=-1))); v[mz]=o['cream']
    v[(AA<=5)&(Y>=-8)&(Y<=-5)&(Z>=-1)&(Z<=3)&(v==0)]=o['cream']
    v[mz&(Z<=-1)]=o['creamsh']
    v[(AA<=1.2)&(Y<=-7)&(Y>=-9)&(Z>=4)&(Z<=5)&(v>0)]=o['orange']
    v[(AA<=1)&(Y<=-10)&(Y>=-12)&(Z>=3)&(Z<=4)]=o['ink']
    def face(x,z,c):
        x=int(x)+O[0]; z=int(z)+O[2]; ys=np.nonzero(v[x,:,z])[0]
        if len(ys): v[x,ys[0],z]=o[c]
    mo=p['mouth']
    if mo=='smile':
        for x,z in((-2,2),(-1,1),(0,1),(1,1),(2,2)): face(x+tx,z,'ink')
    if mo in('flat','chewA'):
        for x in(-1,0,1): face(x+tx,1,'ink')
    if mo=='small': face(tx,1,'ink'); face(tx,0,'ink')
    if mo=='blow':
        for x in(-1,0,1):
            for z in(0,1,2): face(x+tx,z,'ink' if x==0 and z==1 else 'mouth')
    if mo in('gasp','open','chewB'):
        w,d=dict(gasp=(1,3),open=(1,3),chewB=(1,1))[mo]; a,b=tx-w+O[0],tx+w+1+O[0]; zt=1+O[2]
        # a narrow lower jaw drops away at the front; the cheeks keep their shape
        v[a:b,O[1]-10:O[1]-5,zt-d-1:zt+1]=o['mouth']; v[a:b,O[1]-11:O[1]-5,zt-d-1]=o['creamsh']; v[a:b,O[1]-12:O[1]-10,zt-d:zt+1]=0
        for x in range(-w,w+1):
            for z in range(1-d,2): face(x+tx,z,'mouth')
            if d>1: face(x+tx,1-d,'pink')
    # eyes & brows (a = distance from the nose line)
    ey=p['eyes']; q=max(-1,min(1,tx))
    for s in(-1,1):
        E=lambda a,z,c:face(s*a+q,z,c)
        cx_=s*5.5+q                                            # eye centre: spans 4 voxels
        if ey=='open':
            for a in(4,5,6,7):
                for z in range(5,11):
                    if a in(4,7) and z in(5,10): continue
                    E(a,z,'ink')
            for dx,z in((-1.5,9),(-.5,9),(-1.5,8),(-.5,8)): face(R(cx_+dx),z,'white')
            face(R(cx_+.5),6,'white')
        elif ey=='half':
            for a in(3,4,5,6,7,8): E(a,8,'brown')
            for a in(4,5,6,7):
                for z in(6,7): E(a,z,'ink')
        elif ey=='wide':
            for a in range(3,9):
                for z in range(4,12):
                    if a in(3,8) and z in(4,11): continue
                    E(a,z,'white')
            for dx in(-1.5,-.5,.5):
                for z in(6,7,8,9): face(R(cx_+dx),z,'ink')
            face(R(cx_-1.5),9,'white')
        elif ey=='shut':
            for dx,z in((-2.5,7),(-1.5,6),(-.5,5),(.5,5),(1.5,6),(2.5,7),(-1.5,5),(1.5,5)): face(R(cx_+dx),z,'ink')
        elif ey=='happy':
            for dx,zz in((-2.5,(5,6)),(-1.5,(7,8)),(-.5,(8,9)),(.5,(8,9)),(1.5,(8,9)),(2.5,(6,7))):   # arcs, skewed to look level from the camera
                for z in zz: face(R(cx_+dx),z,'ink')
        elif ey=='squeeze':
            for a,z in((8,9),(7,9),(6,8),(5,7),(4,7),(6,6),(7,5),(8,5),(7,8),(5,8),(7,6),(5,6)): E(a,z,'ink')
        bz=12 if ey!='wide' else 13
        for a in(5,6): E(a,bz,'olight')
    # ears: true triangles, one orange outline all the way to the point
    for s,(lift,side) in((1,p['earL']),(-1,p['earR'])):
        bk=max(-lift,0); n=14+R(max(lift,0)*.8)-R(bk*.8)
        for k in range(-4,n):
            u=max(0,k)/(n-1); hw=4.3*(1-u)+.25; ct=6.7+u*(1.5+bk*1.5)+side*u*1.4
            lo,hi=R(ct-hw),R(ct+hw)
            if k==n-1: lo=hi=R(ct)
            y0=-4+R(u*1.4+bk*2.4*u); y1=y0+(4 if u<.3 else 3 if u<.6 else 2 if u<.85 else 1)
            for a in range(lo,hi+1):
                for y in range(y0,y1+1):
                    if k<2 and v[s*a+O[0],y+O[1],13+k+O[2]]: continue
                    c='orange'
                    if k>=2 and lo+1<=a<=hi-1 and hi-lo>=3:
                        if y==y0: continue
                        if y==y0+1: c='pink' if lo+2<=a<=hi-2 or hi-lo<5 else 'brown'
                    v[s*a+O[0],y+O[1],13+k+O[2]]=o[c]
    # blit with integer row shear for head tilt
    for z in range(44):
        lay=v[:,:,z]
        if not lay.any(): continue
        q=z-O[2]; q=-3 if q<4 else 2.5 if q<12 else 7 if q<17 else 11 if q<22 else 15      # rows move in bands so eyes and mouth stay intact
        dx=R(p['tilt']*(q-1)/9.); xs,ys=np.nonzero(lay)
        for x,y in zip(xs,ys):
            a,b,c=cx+x-O[0]+dx,cy+y-O[1],cz+z-O[2]
            if 0<=a<NX and 0<=b<NY and 0<=c<NZ: V.v[a,b,c]=lay[x,y]
def tail(V,p,fx,fy,z0):
    """a full brush curling up beside the body, clear of log and pack"""
    n=30
    for i in range(n+1):
        u=i/n; sw=math.sin(p['tph']-u*2.0)*p['tamp']*u**1.2
        x=fx+5+15.5*math.sin(u*1.75)+sw*.95; y=fy+4.5+2.5*u+sw*.5
        z=z0+3.2+18.5*u**1.75+p['tlift']*u*.9-abs(sw)*.12
        r=1.8+3.9*math.sin(math.pi*min(1,u*1.32)*.5)**1.4 if u<.70 else 5.7*max(0,1-((u-.70)/.36)**2.1)
        r=max(r+p['tpuff']*math.sin(math.pi*min(1,u*1.1))**.7,1.0)
        cy=y
        def fur(X,Y,Z):
            zig=.03*(np.abs(np.floor(X-Y)%6-2.5)-1.5)/1.5            # ragged border between orange and cream
            return np.where(u+zig>.72,ID['tcream'],ID['orange']).astype(np.uint8)
        V.ell((x,y,z),(r,r,r),fur)
        if .1<u<.60: V.ell((x+r*.25,y,z-r*.55),(r*.75,r*.7,r*.5),'oshade')
def scarf(V,p,nx,ny,nz,t):
    for a in np.linspace(0,2*math.pi,120):
        for k,(rr,c) in enumerate(((8.6,'dteal'),(9.4,'teal'),(9.4,'teal'),(8.8,'teal'))):
            for q in(0,1,2): V.set(nx+math.cos(a)*(rr-q),ny+math.sin(a)*(rr-1.4-q)-.6,nz+k-2,c)
    V.ell((nx+7,ny-6,nz-.5),(2.1,1.8,2.1),'teal',p=3)            # knot
    ph=2*math.pi*t/N*6
    for i in range(10):                                         # front end hangs from the knot and sways
        u=i/9; x=nx+7.5+math.sin(ph-u*1.8)*1.5*u+p['wind']*.9*u+u*1.0; y=ny-7.6-.6*math.sin(u*3)+math.cos(ph-u*1.6)*.8*u; z=nz-2-i*(1-.05*abs(p['wind']))
        for q in(-1,0,1): V.set(x+q,y,z,'dteal' if i in(7,) or (i==9 and q==0) else 'teal'); V.set(x+q,y+1,z,'dteal')
    fur={ID[c] for c in('orange','oshade','tcream')}
    for i in range(9):                                          # back end lifts off in the breeze and never enters the tail
        u=i/8; x=nx+8+i*.95; y=ny-1+math.sin(ph-i*.5)*(.16*i); z=nz+2.2+i*.28+math.sin(ph-i*.6+1.7)*(.22*i)+p['wind']*u*1.1
        a,b=R(x),R(y)
        for _ in range(12):
            if a>=NX or not any(V.v[a,b+e,R(z)-q] in fur for e in(0,1) for q in range(4)): break
            z+=1
        for q in range(3): c='dteal' if q==2 or i==7 else 'teal'; V.set(x,y,z-q,c); V.set(x,y+1,z-q,c)
def fox(V,t,p,rest=False):
    fx,fy=FOX; z0=G+7; b=p['breath']; ln=p['hy']
    lean=lambda z:ln*.55*max(0,z)/12.
    tail(V,p,fx,fy,z0)
    # legs hang over the log, boots near the ground
    for s in(-1,1):
        k=p['foot'] if (s==1 or p['foot']==3) else 0
        V.cap((fx+s*4.5,fy+1,z0+3),(fx+s*5.5,fy-6.5,z0+2.6),3.1,2.7,'orange')
        fz=k; 
        V.cap((fx+s*5.5,fy-7,z0+1.5),(fx+s*5.7,fy-7.5-k*.5,z0-3+fz),2.1,1.9,'brown')
        V.ell((fx+s*5.7,fy-9.2-k*.6,z0-5+fz),(2.6,3.9,1.9),'dbrown',p=3)
    # torso (sheared by lean), cream belly
    for z in range(0,15):
        r=1-((z-5.6)/10.4)**2
        if r<=0: continue
        r=math.sqrt(r); rx=(7.2+b*.7)*r; ry=(5.6+b*.7)*r; cy=fy+lean(z)
        for x in range(-9,10):
            for y in range(-9,9):
                if (abs(x)/rx)**2.5+(abs(y)/ry)**2.5<=1:
                    c='cream' if y<-1 and abs(x)<=4.2-(z<2) else 'orange'
                    if z<=1 and c=='orange': c='oshade'
                    V.set(fx+x,cy+y,z0+z,c)
    b1=p['breath1']; hz=z0+13+R(p['bob']); hx=fx+R(p['hx']); hy=fy-1+R(ln)
    scarf(V,p,fx+R(p['hx']*.5),fy+R(ln*.6),hz-1,t)
    head(V,hx,hy,hz,p)
    return dict(mouth=np.array([hx+p['turn'],hy-12,hz+1]),tilt=p['tilt'],sh=[(fx-6.5,fy-1+lean(9),z0+9+b1*.6),(fx+6.5,fy-1+lean(9),z0+9+b1*.6)],chin=hz)
def rod(V,a,b,top,under):
    """face-connected one-voxel stick, light on top with a dark underside"""
    a=np.array(a,float); b=np.array(b,float); n=int(np.abs(b-a).max()*4)+1; q=None
    for i in range(n+1):
        c=[R(v) for v in a+(b-a)*i/n]
        if q is not None:
            while q!=c:
                k=max(range(3),key=lambda k:abs(c[k]-q[k])); q=list(q); q[k]+=1 if c[k]>q[k] else -1
                V.set(q[0],q[1],q[2]-1,under,over=False); V.set(*q,top)
        else: q=c; V.set(*q,top)
def arms(V,t,p,info):
    H,T=p['hand'],p['tip']; d=T-H; L=np.linalg.norm(d); d=d/L
    rod(V,H-d*2.5,T+d*(2.6 if not BITE2<=t<PUSH else 0),'stick','stick2')
    two=1-min(1,p['free']); near=H-d*.3+np.array([.4,0,-.2]); far=H+d*(5.2*two+.0)+np.array([-.2,0,-.5])
    q=near+(p['pawk']-near)*smooth(min(1,p['free'])); p['paw']=q
    for s,sh,w in((-1,info['sh'][0],far),(1,info['sh'][1],q)):
        sh=np.array(sh); el=(sh+w)/2+np.array([s*2.6,.6,-2.2]); wr=el+(w-el)*.62
        V.cap(sh,el,2.1,1.8,'orange'); V.cap(el,wr,1.7,1.5,'orange'); V.cap(wr,w,1.6,1.6,'brown'); V.ell(w,(1.9,1.9,1.9),'brown',p=2.6)
    rod(V,H+d*(7.4 if two>.5 else 2.),T,'stick','stick2')
# ---------------------------------------------------------------- marshmallow
SCR_R=np.array([math.cos(math.radians(CAMAZ)),math.sin(math.radians(CAMAZ)),0.]); _e=math.radians(29)
SCR_F=np.array([-math.sin(math.radians(CAMAZ))*math.cos(_e),math.cos(math.radians(CAMAZ))*math.cos(_e),-math.sin(_e)]); SCR_U=np.cross(SCR_R,SCR_F)
def marsh(V,t,p,emit,info):
    T=p['tip']; M=info['mouth']; held_=RISE<=t<PUSH; loaded=not(BITE2<=t<PUSH)
    if not(loaded or held_): return
    c=p['paw']+np.array([0,1.2,3.4]) if held_ else T; c=np.array([R(q) for q in c]); tt=t
    heat=kf(t,[(0,.35),(4,1.0),(9,1.9),(14,2.6),(20,3.3),(24,3.6),(38,4.6),(65,4.6)]) if t<=BITE2 else kf(t,[(66,-.4),(93,-.4),(99.9,.32)])
    burnt=t>=34 and t<66; sq=t==PUSH; bag={ID['paper'],ID['paper2'],ID['cap']}
    for x in range(-3,4):
        for y in range(-3,4):
            for z in range(-3,5):
                hx,hy,z0,z1=(1,3,-3,4) if sq else (2,2,-2,3)
                if abs(x)>hx or abs(y)>hy or not z0<=z<=z1: continue
                e=(abs(x)==hx)+(abs(y)==hy)+(z in(z0,z1))
                if e>=3 or (abs(x)==hx and abs(y)==hy): continue
                if BITE1<=t<BITE2 and x>=(1 if (y+z)%2 else 0): continue               # bitten half, ragged edge
                q=(c[0]+x,c[1]+y,c[2]+z)
                if held_ and 0<=q[2]<NZ and V.v[q] in bag: continue
                h=heat+(hsh(x+5,y+5,z+5)-.5)*1.1+(.45 if z<=-1 else 0)+(-.4 if z>=2 else 0)
                col='mm%d'%max(0,min(3,int(h)))
                if heat>3.5:
                    k=(heat-3.5)/1.1; col='char' if hsh(x+5,y+7,z//2+5)<.35+.75*k else col
                    if col=='char' and hsh(x+1,y+3,z+4)<.16: col='char2'
                    # crust splits on the camera side: a melting cream patch
                    if burnt and ((x==2 and y<=0) or (y==-2 and x>=0)) and z in(0,1) and not(x<1 and z==1): col='goo'
                if BITE1<=t<BITE2 and x>=-1 and col.startswith('char') and abs(y)<2 and -2<z<3: col='mm0'
                V.set(*q,col)
                if burnt and OUT-1<=t<BITE1 and col.startswith('char') and e>=1:
                    s=hsh(x+3,y+8,z+2)
                    if s<.24*(1-max(0,t-OUT)/17)*(.75+.25*math.sin(t*1.3+x)): V.set(*q,'coal'); emit.append((*q,0,'e'))
    if burnt and t>=OUT and t<BITE1: V.set(c[0]+2,c[1]-1,c[2]-1,'goo'); V.set(c[0]+2,c[1]-1,c[2]-2,'goo') if t>47 else None; V.set(c[0]+2,c[1]-1,c[2]-3,'goo') if t>50 else None   # drip
    if t in(62,63):                                             # gooey strand from the bite to the lips
        a=np.array([c[0]+1,c[1],c[2]+1.]); b=M+np.array([-2,1,0.]); rod(V,a,b,'mm0','mm0' if t==62 else 'mm1')
    if held_ or t in(PUSH,PUSH+1,PUSH+2):                       # mitten cups it from below and in front
        w=c+np.array([0,-1.2,-3.4]); V.ell(w,(2.7,2.2,1.6),'brown',p=2.6)
        for x,z in((-1,-2),(0,-2),(1,-2),(-1,-1),(1,-1),(2,-2)): V.set(c[0]+x,c[1]-3,c[2]+z,'brown')
    # it catches fire: a small, paler flame with a blue foot, rooted on the top and back faces
    if IGN<=t<OUT:
        s=held(t,[(IGN,.35),(21,.6),(22,.8),(23,.95),(24,1.2),(26,1.0),(29,1.08),(33,.95),(38,1.0),(42,.9),(43,.95),(44,.85),(45,.5)])
        bend=held(t,[(IGN,(0,0,0)),(24,(1,2,0)),(25,(.5,1,0)),(26,(0,0,0)),(41,(1.5,1,0)),(42,(-1,-.5,0)),(43,(-7,-3.5,.62)),(44,(-9,-4.5,.75)),(45,(-9,-4,.6))])
        F=[]
        for i,(ox,oy,h,r,ph) in enumerate(((-.5,.8,11.,2.0,0),(-2.2,-.4,5.5,1.2,2),(1.4,1.8,6.5,1.2,4))):
            k=(math.sin(t*1.9+ph)+1)*.5; hh=h*s*(.72+.4*k); rr=r*min(1.15,.7+.4*s)
            for z in np.arange(0,hh,.4):
                u=max(0,z)/max(hh,.1); w=rr*(1-u)**.85*(1+.12*math.sin(z*1.3-t*2+ph))+.3; zz=z*(1-bend[2]*min(1,u*1.6))
                F.append((c[0]+ox*(1-u*.5)+bend[0]*u+math.sin(z*.8-t*1.7+ph)*u*.8,c[1]+oy*(1-u*.5)+bend[1]*u,c[2]+3.4+zz,w))
        flame(V,F,emit,'m',0,c,t)
        if t==45 or t==44:
            for i in range(9): q=c+np.array([-4-hsh(i,1)*7*(t-43)*.6,-2-hsh(i,2)*4,3+hsh(i,3)*6]); q=[R(v) for v in q]; V.set(*q,'ember',over=False); emit.append((*q,2,'e'))
def flame(V,F,emit,tag,heat=0.,clear=None,t=0):
    """rasterise a flame out of discs; hotter colour where the fire is thick towards the viewer.
    'clear' keeps the space between that point and the camera free of flame"""
    m=np.zeros((NX,NY,NZ),bool)
    for x,y,z,w in F:
        k=R(z)
        if not 0<=k<NZ: continue
        for i in range(int(x-w),int(x+w)+2):
            for j in range(int(y-w),int(y+w)+2):
                if 0<=i<NX and 0<=j<NY and (i-x)**2+(j-y)**2<=w*w: m[i,j,k]=1
    m&=V.v==0
    P=np.argwhere(m)
    if len(P)==0: return
    if clear is not None:
        q=P-np.array(clear)-np.array([0,0,.5]); ok=~((abs(q@SCR_R)<=3.6)&(q@SCR_U<=4.2)&(q@SCR_U>=-4.4)&(q@SCR_F<1.5)); m[tuple(P[~ok].T)]=0; P=P[ok]
        if len(P)==0: return
    zmin,zmax=P[:,2].min(),P[:,2].max()
    d=np.array([-math.sin(math.radians(CAMAZ))*.87,math.cos(math.radians(CAMAZ))*.87,-.5])
    thick=np.zeros(len(P))
    for s in np.arange(-9,9.5,.75):
        q=np.floor(P+.5+d*s).astype(int); ok=((q>=0)&(q<[NX,NY,NZ])).all(1); q=np.clip(q,0,[NX-1,NY-1,NZ-1]); thick+=(m[q[:,0],q[:,1],q[:,2]]&ok)*.75
    u=(P[:,2]-zmin)/max(zmax-zmin,1)
    if tag=='c':
        n=np.array([hsh(x//2,y//2,((z-2*t)//4)%10,1)-.5 for x,y,z in P])     # hot patches ride upwards with the gas
        h=thick/8.4+(1-u)*.40-.17+heat+n*.24; cs=['f_dred','f_red','f_org','f_yel','f_white']; lv=np.digitize(h,[.10,.38,.98,1.36])
    else:
        h=thick/5.4+(1-u)*.33; lv=np.digitize(h,[.24,.52,.95,1.12]); cs=['f_red','f_org','f_yel','f_yel','f_pale']
    for (x,y,z),l,uu in zip(P,lv,u):
        V.v[x,y,z]=ID[cs[l]]; emit.append((x,y,z,l,tag))
    if tag=='m':
        lo={}                                                    # lowest visible flame voxels burn blue
        for x,y,z in P: lo[(x,y)]=min(lo.get((x,y),99),z)
        for (x,y),z in lo.items():
            if clear[2]+3<=z<=clear[2]+4 and t<43: V.v[x,y,z]=ID['f_blue']
# ---------------------------------------------------------------- campfire
# (dx,dy, height, radius, period, phase): three tall separate tongues over a low bed, small ones between
TONG=[(-3.9,-.8,19,2.5,20,0),(4.1,.6,17,2.4,20,8),(.6,3.0,14.5,2.2,20,14),(-.4,-3.0,9.5,2.1,10,3),(1.9,-1.8,8.5,1.9,10,8),(5.4,-1.4,7.5,1.3,10,5),(-5.4,1.6,7,1.3,10,1),(-1.6,2.6,10,1.6,10,6)]
def campfire(V,t,emit,p):
    fx,fy=FIRE; F=[]
    gust=kf(t,[(0,0),(14,0),(18,1.3),(21,.6),(25,0),(42,0),(44,-1.6),(47,.4),(51,0)])
    for z in np.arange(0,4.5,.5): F.append((fx,fy,G+1+z,4.9*(1-z/6.2)**.6))      # bed of fire
    for i,(ox,oy,h,r,T,ph) in enumerate(TONG):
        c=(t+ph)//T%(N//T); u=((t+ph)%T)/T; sd=hsh(i,c); sd2=hsh(i,c,9)
        # each tongue swells, licks up, pinches off a flying tip and sinks back
        grow=math.sin(math.pi*u)**.75
        hh=(h*(.42+.62*grow)*(.85+.25*sd)+(2.5*gust if i<2 else 0)*(gust>0)); lean=(sd2-.5)*3*u
        def at(v,z):
            sway=math.sin(z*.42-t*2*math.pi/10+i*1.9)*(.25+min(z,15)*.085)
            return fx+ox*(1.0-v*.12)+sway+lean*v,fy+oy*(1.0-v*.12)+math.cos(z*.38-t*2*math.pi/10+i)*(.2+min(z,15)*.06)+gust*v*2.2
        for z in np.arange(0,hh,.5):
            v=z/hh; w=r*(1-v)**.62*(.72+.55*math.sin(min(1,v*2.2+.25)*math.pi*.5))*(.78+.25*grow); F.append((*at(v,z),G+1+z,max(w,.55)))
        if i<3 and .5<u<.95:                                      # the lick that breaks free
            k=(u-.5)/.45; zb=h*.95+k*9; rb=2.3*(1-k)**.55
            for z in np.arange(-rb*1.3,rb*2.2,.5): F.append((*at(1,zb),G+1+zb+z,max(.5,rb*(1-max(0,z)/(rb*2.3)-(abs(min(0,z))/(rb*2)))+.1)))
    flame(V,F,emit,'c',0,[R(q) for q in p['tip']] if (t<IGN+4 or t>90) else None,t)
    # embers
    for i in range(11):
        L=25 if i%2 else 20; k=(t+i*7)%L; c=(t+i*7)//L%(N//L); u=k/L; s=hsh(i,c,3); s2=hsh(i,c,4)
        if u<.12 or u>.62+.36*s: continue
        z=G+12+u*(26+16*s); a=u*7+s2*6
        x=fx-1+(s-.5)*9+math.sin(a)*2.0-u*9*s2; y=fy+(s2-.5)*7+math.cos(a*1.2)*2
        q=(R(x),R(y),R(z))
        if q[2]<NZ and V.v[q]==0: V.v[q]=ID['ember' if u<.6 else 'f_red']; emit.append((*q,2,'e'))
def smoke(V,t,p,info):
    # each puff: born, swells, breaks up.  One fat ball when the flame dies, then thinning wisps
    births=[(16,.5),(18,.6),(45,2.1),(46,1.5),(48,1.2),(50,1.0),(53,.9),(56,.7)]
    empty=lambda u:lambda X,Y,Z:(V.v[int(X.min()):int(X.max())+1,int(Y.min()):int(Y.max())+1,int(Z.min()):int(Z.max())+1]==0)&~((u>.74)&((X+Y+Z)%2==0))
    for i,(b,s) in enumerate(births):
        k=t-b; life=17 if s>1.4 else 13
        if not 0<=k<life: continue
        u=k/life; T=pose(b)['tip']; r=s*(1.0+.75*math.sin(math.pi*min(1,u*1.25)))*(1 if u<.7 else (1-u)/.3)
        if r<.45: continue
        blown=-6*(1-math.exp(-k*.6)) if b in(45,46) else 0
        c=(T[0]+math.sin(k*.45+i*2)*1.1-u*3+blown,T[1]+blown*.4+math.cos(k*.4+i)*.8,T[2]+5+k*1.25); lat=empty(u)
        V.ell(c,(r,r,r),'smoke1' if i%3 else 'smoke2',cond=lat)
        if r>1.1:
            for j in(0,1):
                a=i*2.4+k*.25+j*2.6; q=(c[0]+math.sin(a)*r*.95,c[1]+math.cos(a)*r*.95,c[2]+(-.6 if j else .5)*r); V.ell(q,(r*.72,)*3,'smoke1' if j else 'smoke2',cond=lat)
    # the breath: one connected cone that shoots from the lips to the flame, then lets go of the mouth
    if 42<=t<48:
        A=info['mouth'].astype(float)+np.array([0,-1,0]); B=p['tip']+np.array([1.5,-1,2.5]); D=B-A; L=np.linalg.norm(D); D/=L
        lead,trail=[(.45,0),(.85,0),(1.05,0),(1.25,.25),(1.45,.55),(1.6,1.0)][t-42]
        e1=np.cross(D,[0,0,1.]); e1/=np.linalg.norm(e1); e2=np.cross(e1,D)
        for s in np.arange(trail*L,lead*L,.5):
            r=.35+2.0*(s/L)**1.2; fr=s/L
            for a in np.arange(-3,3.1,.5):
                for b in np.arange(-3,3.1,.5):
                    if a*a+b*b>r*r: continue
                    q=[R(v) for v in A+D*s+e1*a+e2*b]
                    if a*a+b*b>(r-.9)**2 and hsh(*q,t)<.30+.35*max(0,fr-.7): continue
                    if hsh(*q,t,5)<max(0,fr-.95)*1.5+max(0,.2-(fr-trail))*(t>44): continue
                    V.set(*q,'puff' if a+b>-1.2 else 'smoke1',over=False)
    for b0,n in((BITE1,5),(BITE2,7)):                            # crumbs of crust
        if b0<=t<b0+4:
            for i in range(n):
                k=t-b0+1; q=info['mouth']+np.array([-2+(hsh(i,1,b0)-.5)*3*k,-1-hsh(i,2)*1.3*k,1+hsh(i,3)*2*k-.7*k*k]); V.set(*q,'char' if i%3 else 'mm0',over=False)
_S=None
def frame(t):
    """returns voxel volume and list of glowing voxels for pose t"""
    global _S
    if _S is None: _S=build().v
    V=Vol(_S.copy()); p=pose(t); emit=[]
    # coals pulse
    for i,(x,y,z) in enumerate(np.argwhere(V.v==ID['coal'])):
        if math.sin(2*math.pi*(t/N*5+hsh(i,1)))<-.35: V.v[x,y,z]=ID['charlog']
    info=fox(V,t,p); arms(V,t,p,info); marsh(V,t,p,emit,info)
    if 69<=t<80:                                                # whatever reaches into the paper bag stays behind its walls
        b=np.zeros(V.v.shape,bool); b[51:60,30:34,:G+8]=1; b[52:59,34:39,:G+8]=np.isin(_S[52:59,34:39,:G+8],[ID['paper'],ID['paper2'],ID['cap']]); V.v[b]=_S[b]
    campfire(V,t,emit,p); smoke(V,t,p,info)
    return V.v,emit,p

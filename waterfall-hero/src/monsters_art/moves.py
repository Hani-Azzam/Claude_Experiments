"""Every pose of both skeletons, frame by frame. MOVES[name] = list of (milliseconds, list of bones). N / F: near and far hand, seen from their shoulder;
n / f: near and far foot (x, height, 0 flat 1 on the toes -1 on the heel); sw: direction of the sword, 0 = forward, 90 = up."""
from skeletons import *
D=lambda *a,**k: {**{q:w for d in a for q,w in d.items()},**k}
MOVES={}; META={}; LOOP=set(); PX={}
def add(name,frames):
    w=name[0]; MOVES[name]=[]; META[name]=[]
    for ms,p in frames: it,m=pose(w,**p); MOVES[name].append((ms,it)); META[name].append((m,p))
# ==== the swordsman: broad, bent forward, drags his blade =================================================================================
SI=dict(hip=(-1,.6),ch=(2,0),sh=1,n=(-5,0,0),f=(5,0,0),N=(-5.5,8.4),nb=1,nh='fist',sw=180+27,F=(5,9),fb=-1)
s1=D(SI,ch=(2,.6),N=(-5.5,8),F=(5,8.6)); s2=D(SI,ch=(2.6,1),hd=(0,.4),N=(-6,7.6),F=(4.6,8.6)); s3=D(SI,ch=(1.6,0),hd=(-.6,0),F=(5.4,9))
add('s_idle',[(200,SI),(130,s1),(220,s2),(130,D(s1,jaw=1)),(110,D(SI,hd=(0,0),jaw=0)),(110,D(s3,jaw=1)),(200,s3),(130,D(s3,hd=(0,0)))]); LOOP.add('s_idle')
FT=[(8,0,-1),(4,0,0),(0,0,0),(-4,0,0),(-8,0,1),(-7,3.4,1),(-1,4.6,1),(5,3,0)]
def walk(feet,base,sway,bob,i):
    a=math.cos(i/8*2*math.pi); return D(base,n=feet[i],f=feet[(i+4)%8],hip=(base['hip'][0],bob[i%4]))
f=[]
for i in range(8):
    a=math.cos(i/8*2*math.pi); q=walk(FT,SI,0,(1.6,1.2,.2,.6),i)
    q.update(ch=(2.6+.6*(i%4==1),.6 if i%4==1 else 0),hd=((0,.6,0,-.6)[i%4],0),hs=(0,1,0,-1)[i//2],F=(4.5-3.5*a,9-1.2*abs(a)),fb=-1,N=(-5.5,8.2-(1.6,1.2,.2,.6)[i%4]+.6),jaw=1 if i%4==1 else 0); f.append((75,q))
add('s_walk',f); LOOP.add('s_walk'); PX['s_walk']=4
add('s_turn',[(60,D(SI,flip=1,hd=(-4,0),hs=-1)),(60,D(SI,front=1,hip=(0,.4),ch=(0,0),sh=0,hd=(-2.5,0),n=(-4,0,0),f=(4,0,0),N=(-3,10),sw=180+30,F=(3,10),fb=1)),(60,D(SI,hip=(0,1.4),ch=(3,.6),hd=(1,.6),jaw=1,F=(3,9),N=(-6.5,7.4)))])
add('s_wind',[(70,D(SI,hip=(-2,1.2),ch=(.6,0),sh=0,N=(-8.5,4.5),sw=180+4,F=(5.5,8))),
 (70,D(SI,hip=(-2.6,1.2),ch=(-.6,0),sh=-1,N=(-9,-2),sw=152,F=(7,6),hd=(0,0))),
 (80,D(SI,hip=(-3,1),ch=(-1.4,0),sh=-1,N=(-6.5,-7.5),sw=128,F=(8,3.5),hd=(.4,0),jaw=1,f=(4,1,-1))),
 (80,D(SI,hip=(-3,.8),ch=(-2,-.4),sh=-2,N=(-4.5,-9.6),sw=118,F=(9,2),hd=(1,0),jaw=2,f=(3.5,2,-1))),
 (150,D(SI,hip=(-3.4,1.2),ch=(-2.2,0),sh=-2,N=(-5.5,-9.4),sw=126,F=(9.4,1.4),hd=(1,0),jaw=2,f=(3.5,2.6,-1)))])
add('s_swing',[(40,D(SI,hip=(0,1.2),ch=(1.6,0),sh=1,N=(4,-10),nb=-1,sw=63,F=(2,8),hd=(1,.5),jaw=2,f=(7,0,-1),n=(-7,0,1))),
 (40,D(SI,hip=(1.5,2.6),ch=(4,.8),sh=2,N=(9,3.6),nb=-1,tw=2,sw=-3,F=(-3,8),hd=(1,-1),jaw=2,f=(8,0,0),n=(-8,0,1))),
 (40,D(SI,hip=(1.5,3),ch=(4.6,1.4),sh=2,N=(8.4,7),nb=-1,tw=2,sw=-27,F=(-5,6),hd=(1,-.4),jaw=1,f=(8,0,0),n=(-8,0,1)))])
low=dict(hip=(1,2.8),ch=(4.4,1.4),sh=2,nb=-1,f=(8,0,0),n=(-8,0,1),F=(1,9),tw=2)
add('s_rest',[(130,D(SI,low,N=(8.6,7.4),sw=-28,hd=(1,.4),jaw=0)),(190,D(SI,low,N=(8.2,7.8),sw=-30,hd=(0,0),hs=-1,jaw=1,F=(3,9.4))),
 (150,D(SI,hip=(0,1.8),ch=(3,.8),sh=1,nb=-1,N=(11,2),tw=2,sw=27,f=(7,0,0),n=(-6,0,0),F=(3,9),hd=(0,.6))),
 (140,D(SI,hip=(-.6,1),ch=(1.6,0),sh=0,N=(1,-10.4),nb=-1,sw=104,F=(5,8),f=(6,0,0),hd=(0,0))),
 (140,D(SI,hip=(-1.4,1),ch=(1,0),sh=0,N=(-8.6,3.4),sw=172,F=(5.5,8.4)))])
add('s_hurt',[(70,D(SI,hip=(-2.4,1),ch=(-1.6,.4),sh=-2,hd=(-2,-1),hs=-1,jaw=2,N=(-8,4),sw=180,F=(8,-2),fb=1,fh='open',n=(-6,0,0),f=(4,1.4,-1))),
 (110,D(SI,hip=(-2.6,1.6),ch=(-1.6,.8),sh=-1,hd=(-2,-4.4),hs=-1,jaw=3,N=(-8.6,5),sw=184,F=(8,1),fb=1,fh='open',n=(-7,0,0),f=(4,0,0))),
 (120,D(SI,hip=(-1.6,1.4),ch=(.6,.6),hd=(-.6,.4),hs=1,jaw=1,F=(6,7)))])
add('s_fall',[(90,D(SI,hip=(0,-1),ch=(.6,0),sh=0,hd=(0,-1.6),jaw=2,N=(-8,-5),sw=150,F=(8,-6),fb=1,fh='open',n=(-4,1,1),f=(4,3,0))),(90,D(SI,hip=(0,-1),ch=(.6,0),sh=0,hd=(0,-2.4),jaw=3,N=(-8,-3.5),sw=156,F=(8.4,-4),fb=1,fh='open',n=(-5,2,1),f=(5,2,0)))]); LOOP.add('s_fall')
# ==== the archer: tall, thin, upright, skull on one side ====================================================================================
RA=((-3.5,-4.5,-63),(-6,-2.5,-27))
AI=dict(hip=(0,0),ch=(-1,0),sh=0,n=(-4,0,0),f=(4,0,0),N=(-2.4,11.4),nb=1,nh='fist',F=(8.5,6.5),fb=-1,fh='fist',bow=(-8,0),hs=-1,ribarrows=RA,arr=('hand',-76,1))
a1=D(AI,ch=(-1,.6),N=(-2.4,11),F=(8.5,6.2)); a2=D(AI,ch=(-1.4,1),N=(-2.6,10.6),hd=(-.4,0)); a3=D(AI,ch=(-.6,0),hs=0,hd=(.4,0))
add('b_idle',[(260,AI),(150,a1),(260,a2),(150,D(a1,hs=-1)),(200,a3),(110,D(a3,jaw=1)),(200,D(a3,hs=1,hd=(.8,0))),(130,D(a3))]); LOOP.add('b_idle')
FA=[(6,0,-1),(3,0,0),(0,0,0),(-3,0,0),(-6,0,1),(-5.5,3,1),(-1,4.4,1),(4,2.6,0)]
def stalk(feet,lean,back):
    o=[]
    for i in range(8):
        a=math.cos(i/8*2*math.pi); b=(1,.9,0,.4)[i%4]; o.append((100,D(AI,n=feet[i],f=feet[(i+4)%8],hip=(0,b),ch=(lean,.6 if i%4==1 else 0),hs=(-1,-1,0,0,1,1,0,0)[i] if not back else (-1,0,0,-1)[i%4],hd=((0,.5,0,-.5)[i%4],0),N=(-2+2.4*a,11-b*.6),F=(8.5,6.4-b*.5))))
    return o
add('b_walk',stalk(FA,-.2,0)); LOOP.add('b_walk'); PX['b_walk']=3
add('b_back',stalk([(x,h,(0 if t==-1 else t)) for x,h,t in FA[::-1][-1:]+FA[::-1][:-1]],-1.8,1)); LOOP.add('b_back'); PX['b_back']=3
add('b_turn',[(60,D(AI,flip=1,hd=(-2.4,0))),(60,D(AI,front=1,ch=(0,0),hd=(-1,0),hs=0,F=(4,8),bow=(-20,0),N=(-3,11.4))),(60,D(AI,ch=(.6,.6),hd=(.6,.6),hs=1,jaw=1))])
def aim(deg,pull,**k):
    """bow arm stretched towards deg, string hand where the string is"""
    r=math.radians(deg); c,s=math.cos(r),math.sin(r); tw=.22*pull; F=(12.3*c,-12.3*s+1.2); gx,gy=F[0]+c,F[1]-s; u=-pull-3.2; w=7.8-2*tw+gx+(u+.6)*c,gy-(u+.6)*s
    N=(w[0]-1*c,w[1]+1*s); ne=(N[0]-6.6*c,N[1]+6.6*s-.4) if pull>=8 else None
    q=D(AI,hip=(-.6,.4),ch=(-.6-.06*deg/3,0),sh=0,N=N,nb=1,ne=ne,tw=tw,F=F,fb=1,bow=(deg,pull),arr=('string',),hs=0,hd=(1.2,.4 if deg<=0 else -.2),n=(-6,0,0),f=(6,0,0)); q.update(k); return q
for suf,deg in (('',0),('_u',18.43),('_d',-18.43)):
    add('b_draw'+suf,[(110,D(AI,hip=(-.3,.3),F=(10,3.5),bow=(deg*.4-4,0),arr=('string',),N=(8,6),nb=1,n=(-5,0,0),f=(5,0,0),hs=0)),
     (120,aim(deg,0)),(130,aim(deg,3,ch=(-.8,0))),(130,aim(deg,5.5,ch=(-1,0))),(140,aim(deg,8,ch=(-1.4,0))),(270,aim(deg,10,ch=(-1.6,0),hd=(1.6,.6 if deg<=0 else 0),jaw=1))])
    L=aim(deg,0,arr=None,ch=(-1.6,0))
    add('b_loose'+suf,[(40,D(L,N=(1,1.6),nh='open',hd=(1,0),jaw=2)),(50,D(L,N=(-4,1),nh='open',ch=(-2,0),hd=(.4,0),jaw=1)),(70,D(L,N=(-5,5),nh='claw',ch=(-1.6,0),hd=(.4,.4)))])
NK=D(AI,arr=None,nh='claw')
add('b_nock',[(130,D(NK,F=(9.6,4.4),bow=(-4,0),N=(-5.4,6),n=(-5,0,0),f=(5,0,0))),(140,D(NK,N=(-5.6,-4),nb=1,nh='fist',hs=-2,hd=(.6,0))),
 (130,D(NK,N=(-6,-9.5),nb=1,nh='fist',arr=('hand',-63,4.5),ribarrows=RA[1:],hs=-1,jaw=1)),(150,D(NK,N=(-7,3),nh='fist',arr=('hand',-27,3.5),hs=0)),(150,D(AI,N=(-3,10.6),hs=-1,ch=(-1,.6)))])
add('b_hurt',[(70,D(AI,hip=(-2.4,1),ch=(-2,.4),sh=-1,hd=(-2,-1),hs=-1,jaw=2,N=(-7,5),F=(9,-2),bow=(18,0),n=(-5,0,0),f=(4,1.4,-1))),
 (110,D(AI,hip=(-2.6,1.4),ch=(-2,.8),sh=-1,hd=(-2,-4.6),hs=-2,jaw=3,N=(-7.6,6),F=(9,0),bow=(10,0),n=(-6,0,0),f=(4,0,0))),(120,D(AI,hip=(-1.2,1),hs=1,jaw=1,F=(8.5,5.6)))])
add('b_fall',[(90,D(AI,hip=(0,-1),hd=(0,-1.6),jaw=2,N=(-7,-5),arr=('hand',20,2),F=(8,-4),bow=(10,0),n=(-4,1,1),f=(4,3,0))),(90,D(AI,hip=(0,-1),hd=(0,-2.4),jaw=3,N=(-7,-3),arr=('hand',10,2),F=(8.4,-2.4),bow=(4,0),n=(-5,2,1),f=(5,2,0)))]); LOOP.add('b_fall')

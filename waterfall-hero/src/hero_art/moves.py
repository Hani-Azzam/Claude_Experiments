"""Every pose of the hero, frame by frame. MOVES[name] = list of (milliseconds, pose). The hit frames and times are those of POSES in hero-sim.js.
N / F: near and far hand, seen from their shoulder; n / f: near and far foot (x, height, 0 flat 1 on the toes -1 on the heel); sw: direction of the sword in degrees."""
D=lambda *a,**k: {**{q:w for d in a for q,w in d.items()},**k}
HIP=dict(F=(.2,8.2),fb=-1,fl='f')                              # far fist on the hip
STAND=D(HIP,hip=(0,-.5),ch=(.3,0),tw=-.12,n=(-5,0,0),f=(7,0,0))
REST=D(STAND,N=(-5,3.4),nb=1,sw=116.57,sl='b',face='grin')          # the sword stands ready in his fist, clear of his body
S1,S2,S3,S4=14.04,26.57,45,63.43                                # only slopes that give clean steps
MOVES={}
# ---- standing ----------------------------------------------------------------------------------------------------------
up=D(REST,ch=(.3,-1),F=(.2,9.2)); mid=D(REST,ch=(.3,-.45),F=(.2,8.7))
heft=D(REST,N=(-5.6,4.4),sw=143.13,ch=(.3,.4),F=(.2,7.8)); flick=D(up,N=(-4.6,2.4),sw=104.04)
MOVES['idle']=[(460,REST),(150,mid),(430,D(up,hair='b')),(150,D(mid,hair='b')),
 (380,D(REST,face='smile')),(110,D(mid,face='blink')),(440,D(up,face='smile',hair='b')),(150,D(mid,face='smile',hair='b')),
 (460,D(REST,face='smile')),(150,D(mid,face='smile')),(430,D(up,face='smile',hair='b')),(150,D(mid,hair='b')),
 (120,heft),(70,D(REST,sw=126.87)),(80,flick),                      # weighs the blade in his hand; light runs along it, and he winks
 (60,D(up,shine=7,hair='b',face='wink')),(60,D(up,shine=14,hair='b',face='wink')),(60,D(up,shine=21,hair='b',face='wink')),(300,D(up,face='wink'))]
# the hand is empty: it hangs loose, then it opens behind him before the blade is there, without a look
W=D(STAND,N=(-3.5,9),nb=1)
wu=dict(ch=(.3,-1),F=(.2,9.2),N=(-3.5,9.4))
MOVES['idle_e']=[(260,D(W,face='grin')),(150,D(W,f=(7,0,-1),face='grin')),(260,D(W,wu,hair='b',face='grin')),(150,D(W,wu,f=(7,0,-1),face='grin'))]
MOVES['reach']=[(70,D(STAND,hip=(-1,.2),ch=(0,.2),tw=-.3,N=(-7,6.5),nb=1,face='smile')),(200,D(STAND,hip=(-2,.5),ch=(-.3,.2),tw=-.45,N=(-8.5,4),nb=1,face='grin',hair='b'))]
MOVES['reach_front']=[(70,D(STAND,hip=(-1,.4),ch=(-.5,.2),tw=0,N=(7,6),nb=1,F=(5,6),fb=1,fl='b',face='grin')),(200,D(STAND,hip=(-1.6,.6),ch=(-1,.2),tw=-.1,N=(9.3,3.6),nb=1,F=(7,3),fb=1,fl='b',face='grin',hair='b'))]
# from a run, or from a strike, back to the stance
MOVES['stop']=[(60,dict(hip=(-2,1.8),ch=(-.8,.3),tw=-.3,N=(-8,5.5),nb=-1,sw=180+S2,sl='b',F=(6,5),fb=1,fl='b',n=(-6,0,0),f=(8,0,-1),skirt=-.4,face='grin')),(60,D(STAND,hip=(-1,.4),N=(-7.5,3.5),nb=1,sw=180-S2,sl='b',face='grin',hair='b'))]
MOVES['stop_e']=[(60,D(MOVES['stop'][0][1],sw=None,N=(-6.5,6))),(60,D(STAND,hip=(-1,.4),N=(-5,8),nb=1,face='grin',hair='b'))]
MOVES['ready']=[(50,D(STAND,hip=(.8,.6),ch=(1,.2),tw=.3,N=(8.5,3),nb=1,sw=S3,sl='f',face='grin')),(50,D(STAND,N=(-3.4,-.5),nb=1,sw=90,sl='b',face='grin',hair='b'))]
MOVES['look']=[(300,D(REST,N=(-.5,10),nb=-1,sw=-S2,sl='f',hd=(-1,-1),face='up')),(500,D(REST,N=(-.5,10),nb=-1,sw=-S2,sl='f',hd=(-1,-1),face='up',hair='b'))]
# ---- running: contact, down, push, fly, twice. The foot on the ground goes back exactly PX pixels a frame: it stands still on the earth ------
FOOT=[(8,0,-1),(0,0,0),(-8,0,1),(-9.5,4,1),(-9,9,1),(-3,9,1),(4,7,0),(9,3.5,-1)]
BOB=[1,1.9,.5,-1.2]
import math
def run(kind):
    o=[]; far=lambda p,d: (p[0]+d,p[1],p[2])
    for i in range(8):
        a=math.cos(i/8*2*math.pi); q=dict(hip=(.5,BOB[i%4]),ch=(3.6,.3 if i%4==1 else 0),n=far(FOOT[i],-1.8),f=far(FOOT[(i+4)%8],1.8),hd=(1,0),hair='ab'[(i//2)%2],face='grin' if kind!='carry' else 'grit',skirt=.55+.25*(i%4>1),hem=.5)
        if kind=='sword': q.update(tw=.04-.18*a,N=(-8-.6*a,6.2),nb=-1,sw=180+S1 if i%4 in(0,1) else 180+S2,sl='b',F=(1.2+5.2*a,5.2-1.8*abs(a)),fb=1,fl='b' if a<.3 else 'f')
        if kind=='empty': q.update(tw=.06-.3*a,N=(-.5-5*a,7-2.2*abs(a)),nb=1,F=(1.2+5.2*a,5.2-1.8*abs(a)),fb=1,fl='b' if a<.3 else 'f')
        if kind=='catch': q.update(tw=.3,N=(9.2,4),nb=1,sw=S2,sl='f',F=(1.2+5.2*a,5.2-1.8*abs(a)),fb=1)
        if kind=='carry': q.update(ch=(1.5,0),tw=0,N=(-.5,-10),nb=-1,F=(1.5,-10),fb=1,back=1)
        o.append((70,q))
    return o
MOVES['run']=run('sword'); MOVES['run_e']=run('empty'); MOVES['catch_run']=run('catch')
MOVES['turn']=[(70,dict(hip=(-2,2.2),ch=(2.5,.6),tw=-.35,N=(-8,5.5),nb=-1,sw=180+S2,sl='b',F=(6,4),fb=1,n=(-8.5,0,0),f=(5,0,0),hd=(1,0),hair='b',skirt=-.5,face='grit'))]
MOVES['turn_e']=[(70,D(MOVES['turn'][0][1],sw=None))]
# ---- in the air --------------------------------------------------------------------------------------------------------------
j0=dict(hip=(0,-1.5),ch=(2,-.5),tw=-.2,N=(-7,7.2),nb=-1,sw=180+S3,sl='b',F=(4.5,-8),fb=1,fl='b',n=(-5,0,1),f=(5,7,0),hd=(.5,0),skirt=.3,face='grit')
j1=dict(hip=(0,-2),ch=(1.5,-.5),tw=-.2,N=(-7.5,6.5),nb=-1,sw=180+S3,sl='b',F=(4,-9.5),fb=1,fl='b',n=(-6,1,1),f=(5,8,0),hd=(.5,0),hair='b',skirt=.5,face='grin')
ap=dict(hip=(0,-2),ch=(1,0),tw=-.25,N=(-8,1),nb=1,sw=180,sl='b',F=(8,1),fb=1,fl='b',n=(-5,5,1),f=(5,7,0),face='grin',skirt=.2)
f0=dict(hip=(0,-2),ch=(.5,0),tw=-.35,N=(-6.5,-5.5),nb=1,sw=180-S2,sl='b',F=(7.5,-5),fb=1,fl='b',n=(-6,3,1),f=(4.5,4,0),hair='b',hem=1.4,skirt=.5,face='smile')
MOVES['jump']=[(50,j0),(90,j1)]; MOVES['apex']=[(90,ap)]; MOVES['fall']=[(90,f0),(90,D(f0,hair='a',n=(-5.5,2.4,1),f=(5,4.6,0),F=(7.3,-5.6),N=(-6.3,-6)))]
la=dict(hip=(0,5),ch=(2.5,1),tw=-.2,N=(-8,5),nb=-1,sw=180+S1,sl='b',F=(6.5,6),fb=1,n=(-7,0,0),f=(7,0,0),skirt=.5,hem=-.3,face='grit')
MOVES['land']=[(60,la),(70,D(la,hip=(-.5,2.4),ch=(1.5,.4),F=(4,7.5),hair='b',face='grin'))]
# he comes down on one knee, fist in the ground
k0=dict(hip=(-2,6.2),ch=(5.5,2.2),tw=-.3,N=(-8,-3),nb=1,sw=180-S3,sl='b',F=(4,10),fb=1,fl='f',n=(-11,0,1),f=(6.5,0,0),kn=-1,skirt=-.2,hem=.8,hd=(1,1),face='grit')
MOVES['slam']=[(90,k0),(90,D(k0,hair='b',hip=(-2,5.8),ch=(5,1.9),N=(-8,-2.4))),(90,D(k0,hip=(-1,3.6),ch=(3,1),n=(-8,0,1),F=(4,8),N=(-7.5,3),sw=180-S1,face='grin',hd=(0,0)))]
# struck by a monster, and down on one knee, leaning on his sword (used by monsters.js)
MOVES['hurt']=[(120,dict(hip=(-2.5,1.4),ch=(-2,.6),tw=-.2,N=(-8,4.5),nb=-1,sw=180+S2,sl='b',F=(6,-1),fb=1,fl='b',n=(-7,0,0),f=(5,1,-1),hd=(-1,0),hair='b',face='grit',skirt=-.5))]
kn=dict(hip=(-3,6),ch=(2.5,1.6),tw=.1,N=(9,2.5),nb=1,sw=-S3,sl='f',F=(5.5,4),fb=1,fl='b',n=(-11,0,1),f=(5.5,0,0),kn=-1,hem=.6,hd=(1,2),face='blink')
MOVES['kneel']=[(120,D(MOVES['hurt'][0][1],hip=(-2,3.4),ch=(1,1))),(260,kn),(400,D(kn,ch=(2.3,1.2),hair='b'))]
for k in ('jump','apex','hurt','kneel','fall','land','slam'): MOVES[k+'_e']=[(ms,D(p,sw=None)) for ms,p in MOVES[k]]
# ---- the sword ----------------------------------------------------------------------------------------------------------------
MOVES['swing1']=[                                                # down from the shoulder
 (50,dict(hip=(-3,1.4),ch=(-1.5,.3),tw=-.7,N=(-6.5,-5),nb=1,sw=180-S2,sl='b',F=(7,1),fb=1,fl='b',n=(-7,0,0),f=(5,0,-1),hair='b',face='grit',skirt=-.3)),
 (28,dict(hip=(1,1.4),ch=(1.5,-.4),tw=.3,N=(6,-8.6),nb=-1,sw=90-S2,sl='b',nl='b',F=(1,5),fb=1,fl='b',n=(-7.5,0,1),f=(8,1,-1),hd=(1,0),face='shout',skirt=.4)),
 (20,dict(hip=(2.8,2),ch=(3.4,.2),tw=.9,N=(10.3,-1),nb=1,sw=S1,sl='f',F=(-3,5),fb=1,fl='b',n=(-8.5,0,1),f=(9.5,0,0),hd=(1,0),face='shout',skirt=.8)),
 (22,dict(hip=(3.5,2.8),ch=(4,1),tw=1.1,N=(9,5.5),nb=1,sw=-S2,sl='f',F=(-4.5,5),fb=1,fl='b',n=(-9,0,1),f=(9.5,0,0),hd=(1,0),face='shout',skirt=.9)),
 (70,dict(hip=(3.5,3),ch=(4,1.3),tw=1.1,N=(8,6.6),nb=1,sw=-S2,sl='f',F=(-5,4),fb=1,fl='b',n=(-9,0,1),f=(9.5,0,0),hd=(1,0),hair='b',face='grit',skirt=.5)),
 (110,dict(hip=(1.5,1.8),ch=(2,.5),tw=.6,N=(5.5,7.4),nb=1,sw=-S1,sl='f',F=(1,6.5),fb=1,fl='b',n=(-7,0,0),f=(7.5,0,0),face='grin',skirt=.1))]
MOVES['swing2']=[                                                # back up, finished on his toes
 (40,dict(hip=(0,2.6),ch=(.5,1),tw=-.5,N=(-8,6),nb=-1,sw=180+S2,sl='b',F=(6.5,3),fb=1,fl='b',n=(-7,0,0),f=(6,0,0),hair='b',face='grit')),
 (23,dict(hip=(3,2.4),ch=(3,.6),tw=.8,N=(9.3,5),nb=1,sw=-S2,sl='f',F=(-3,5),fb=1,fl='b',n=(-8,0,1),f=(8.5,0,0),hd=(1,0),face='shout',skirt=.6)),
 (23,dict(hip=(3.5,.8),ch=(3,-.4),tw=.9,N=(10.3,-2),nb=1,sw=S3,sl='f',F=(-6,4),fb=1,fl='b',n=(-8,0,1),f=(8,0,0),hd=(1,-1),face='shout',skirt=.9)),
 (24,dict(hip=(3,-.6),ch=(1.5,-1),tw=.6,N=(5,-9.4),nb=-1,sw=90-S2,sl='b',nl='b',F=(-7,4.5),fb=1,fl='b',n=(-7,0,1),f=(7.5,0,0),hd=(0,-1),face='shout',skirt=.8)),
 (80,dict(hip=(2.5,-1),ch=(1,-1),tw=.4,N=(.5,-10.4),nb=-1,sw=90+S1,sl='b',nl='b',F=(-7,5),fb=1,fl='b',n=(-6,0,1),f=(7,0,0),hd=(0,-1),hair='b',face='grin',skirt=.5)),
 (110,dict(hip=(.5,0),ch=(.5,-.4),tw=0,N=(-4.5,-3),nb=1,sw=90+S2,sl='b',F=(-1,8.5),fb=1,fl='b',n=(-4.5,0,0),f=(6,0,0),face='grin',skirt=.1))]
MOVES['swing3']=[                                                # the finisher: both hands, all his weight
 (60,dict(hip=(-1,-.6),ch=(-.5,-1),tw=-.3,N=(1,-10.2),nb=-1,sw=90+S2,sl='b',nl='b',F=(-7.5,-8),fb=1,fl='b',n=(-5,0,1),f=(5,1,0),hair='b',face='grit')),
 (50,dict(hip=(-3,-1),ch=(-2.5,-.4),tw=-.5,N=(-3.5,-9),nb=1,sw=180,sl='b',F=(-9,-6.5),fb=1,fl='b',n=(-6.5,0,0),f=(6,6,0),hd=(-1,0),face='shout',skirt=-.5)),
 (40,dict(hip=(2.5,-.6),ch=(2,-1),tw=.3,N=(4,-9.8),nb=-1,sw=90+S1,sl='b',nl='b',F=(-4,-9),fb=1,fl='b',n=(-7,1,1),f=(9.5,3.5,-1),hd=(1,0),face='shout',skirt=.6)),
 (25,dict(hip=(5,3),ch=(4.6,.6),tw=.8,N=(10.5,-1),nb=1,sw=S1,sl='f',F=(5,0),fb=1,fl='f',n=(-8.6,0,1),f=(11.5,0,0),hd=(1,0),face='shout',skirt=1.2)),
 (25,dict(hip=(6,5),ch=(5.5,1.8),tw=.9,N=(10,4.5),nb=1,sw=-S2,sl='f',F=(5.5,5),fb=1,fl='f',n=(-9,0,1),f=(12,0,0),hd=(1,0),face='shout',skirt=1.2)),
 (140,dict(hip=(6,6),ch=(5.5,2.6),tw=.9,N=(9.8,2.4),nb=1,sw=-S2,sl='f',F=(5,3.2),fb=1,fl='f',n=(-9,0,1),f=(12,0,0),hd=(1,0),hair='b',face='grit',skirt=.5)),
 (120,dict(hip=(3,3),ch=(2,.8),tw=.5,N=(6,6),nb=1,sw=-S1,sl='f',F=(2,7.5),fb=1,fl='b',n=(-7,0,0),f=(9,0,0),face='grin',skirt=.1))]
air=dict(hip=(0,-2),n=(-6,5,1),f=(5,7,0),air=1)
MOVES['air']=[                                                   # one full turn of the blade round him
 (30,D(air,ch=(-.5,0),tw=-.6,N=(-7,-4),nb=1,sw=180-S2,sl='b',F=(7,-1),fb=1,fl='b',face='grit',hair='b')),
 (25,D(air,ch=(1,0),tw=.3,N=(5,-9),nb=-1,sw=90-S1,sl='b',nl='b',F=(-4,4),fb=1,fl='b',face='shout',skirt=.6,n=(-7,6,1))),
 (25,D(air,ch=(2.5,.4),tw=.95,N=(10.2,2.5),nb=1,sw=-S2,sl='f',F=(-6,2),fb=1,fl='b',face='shout',skirt=1,n=(-9,7,1),f=(3,6,0))),
 (25,D(air,ch=(1.5,.6),tw=.3,N=(-2,9.8),nb=1,sw=-90-S1,sl='f',F=(-4,-4),fb=1,fl='b',face='shout',skirt=.6,n=(-8,8,1),f=(5,7,0),hair='b')),
 (25,D(air,ch=(1,0),tw=-.2,N=(-8.5,5),nb=-1,sw=180+S2,sl='b',F=(6,-4),fb=1,fl='b',face='shout',skirt=.5)),
 (150,D(air,ch=(1,0),tw=-.3,N=(-9,2),nb=-1,sw=180,sl='b',F=(7.5,-3),fb=1,fl='b',face='grin',skirt=.4,hair='b'))]
# ---- the throw: held level like a spear, and off it goes ---------------------------------------------------------------------
def throw(legs):
    L=legs
    return [(45,D(L[0],ch=(-1,.4),tw=-.7,N=(-6,2.5),nb=1,sw=0,sl='o',F=(8.5,1),fb=1,fl='b',hair='b',face='calm')),
     (35,D(L[1],ch=(-2,.6),tw=-.95,N=(-8.5,1.8),nb=1,sw=0,sl='o',F=(9.5,0),fb=1,fl='b',hd=(-.4,0),face='grit',skirt=-.4)),
     (50,D(L[2],ch=(5,.6),tw=1.3,N=(10.6,.8),nb=1,F=(-8,4),fb=1,fl='b',hd=(1,0),face='shout',skirt=1)),
     (190,D(L[3],ch=(5,1.6),tw=1.25,N=(8.4,6.5),nb=1,F=(-9,1),fb=1,fl='b',hd=(1,0),hair='b',face='grin',skirt=.7))]
MOVES['throw']=throw([dict(hip=(-3,1.6),n=(-7,0,0),f=(6,0,0)),dict(hip=(-4.5,2.2),n=(-7.5,0,0),f=(5.5,4,-1)),dict(hip=(5,2.6),n=(-8.5,0,1),f=(11,0,0)),dict(hip=(6,2.2),n=(-9,6,1),f=(10,0,0))])
MOVES['throw_air']=throw([D(air),D(air,n=(-7,4,1),f=(6,8,-1)),D(air,n=(-9,7,1),f=(6,4,0)),D(air,n=(-9,8,1),f=(5,3,0))])
# ---- the catch: it passes beside him, point first, and he takes it by the grip --------------------------------------------------
def catch(L,end):
    return [(50,D(L[0],ch=(-.5,0),tw=-.45,N=(-6.5,4.5),nb=1,sw=0,sl='o',F=(.2,8.2),fb=-1,fl='f',face='wink')),
     (55,D(L[1],ch=(2,.3),tw=.5,N=(9.5,3.5),nb=1,sw=S1,sl='f',F=(-1,7),fb=1,fl='b',hair='b',face='grin',skirt=.6)),
     (55,D(L[1],ch=(1,-.6),tw=.3,N=(6,-8.6),nb=-1,sw=90-S2,sl='b',nl='b',F=(0,8),fb=1,fl='b',face='grin',skirt=.4)),
     (70,D(L[2],ch=(.5,-.6),tw=-.05,N=(-3.4,-.5),nb=1,sw=90+S1,sl='b',F=(.2,8.7),fb=-1,fl='f',hair='b',face='grin'))]
G=[dict(hip=(-2,.6),n=(-5,0,0),f=(6,0,0)),dict(hip=(1.5,1),n=(-6,0,0),f=(7.5,0,0)),dict(hip=(0,-.3),n=(-5,0,0),f=(7,0,0))]
MOVES['catch']=catch(G,0); MOVES['catch_air']=catch([air,air,air],0)
def front(L):
    return [(50,D(L[0],ch=(-1.5,.2),tw=-.3,N=(9,4),nb=1,sw=180,sl='b',F=(8,-1),fb=1,fl='b',face='wink')),       # it comes at his face: he lets it pass and takes the grip
     (55,D(L[1],ch=(-1.5,.3),tw=-.6,N=(-8.5,3.5),nb=-1,sw=180-S1,sl='b',F=(7,4),fb=1,fl='b',hair='b',face='grin',skirt=-.5)),
     (55,D(L[1],ch=(-.5,0),tw=-.4,N=(-3,-2.5),nb=1,sw=180-S2,sl='b',F=(4,7),fb=1,fl='b',face='grin')),
     (70,D(L[2],ch=(.5,-.6),tw=-.1,N=(-4.6,2.4),nb=1,sw=126.87,sl='b',F=(.2,8.7),fb=-1,fl='f',hair='b',face='grin'))]
MOVES['catch_front']=front([dict(hip=(-2,.8),n=(-6,0,0),f=(5,0,0)),dict(hip=(-3,1.2),n=(-7,0,0),f=(5,0,-1)),G[2]]); MOVES['catch_front_air']=front([air,air,air])
# ---- the ground slam: a small rise while the sword turns over, a blink at the top, straight down, one knee and the blade deep in the ground -----
# _e: with fists and knees; carry_slam_*: with what he carries (hold as in HOLD of grab.js)
sa=dict(air=1,fb=1,by='n'); tuck=dict(hip=(-.5,-2),n=(-7,7,1),f=(4,9,0))
MOVES['slam_up']=[(40,D(sa,hip=(0,-1),ch=(1,-.3),tw=.2,N=(3.5,-9),nb=-1,sw=90-S2,sl='b',nl='b',F=(-4,-8),fl='b',n=(-6,4,1),f=(4,7,0),face='grit',hair='b',skirt=.3)),
 (35,D(sa,tuck,ch=(1.5,-.6),tw=.8,N=(9.5,-4.6),nb=-1,sw=S1,sl='o',nl='b',F=(.8,-7),fl='b',hd=(-2,-1),face='shout',skirt=.6)),
 (35,D(sa,tuck,ch=(1.8,-.8),tw=.95,N=(9.4,-5),nb=-1,sw=-S4,sl='o',nl='b',F=(2,-7.6),fl='b',hd=(-2.6,-1),face='shout',skirt=.7,hair='b'))]
top=D(sa,hip=(-1,-2.4),ch=(2.4,-1.2),tw=1,N=(9.2,-6.4),nb=-1,sw=-90,sl='o',nl='b',F=(1.6,-9),fl='b',n=(-10,8,1),f=(-1,10,1),hd=(-3,-1),face='shout',skirt=.4)
MOVES['slam_top']=[(35,D(top,shine=8)),(35,D(top,shine=17,hair='b',N=(8.8,-7.4),F=(1.4,-9.8)))]
dv=D(sa,hip=(-1,-3),ch=(1.6,.4),tw=1,N=(9.4,4.6),nb=1,sw=-90,sl='f',F=(3.4,1.4),fl='b',n=(-7.5,8,1),f=(1,10.5,0),hd=(-1,1),face='grit',hem=3.2,skirt=-.1,hair='up')
MOVES['slam_dive']=[(40,dv),(40,D(dv,hair='up2',hem=2.4,n=(-7,9,1),face='shout'))]
sk=dict(hip=(-3,7),ch=(5,2.4),tw=.9,N=(10,3.4),nb=1,sw=-90,sl='f',F=(4.4,.4),fb=1,fl='b',n=(-12.5,0,1),f=(4,0,0),kn=-1,hd=(-1.4,1.4),hem=.7,skirt=.2,face='grit')
MOVES['slam_hit']=[(50,D(sk,hair='up')),(90,D(sk,hip=(-3,6.5),ch=(4.8,2.2))),(110,D(sk,hip=(-2.8,6),ch=(4.4,1.8),N=(10,2.8),F=(4.4,-.2),hair='b')),(60,D(sk,hip=(-2.4,5.2),ch=(3.8,1.2),N=(10.2,2),F=(4.6,-1),face='shout'))]
MOVES['slam_out']=[(60,D(sk,hip=(-1,2.6),ch=(2.2,.4),tw=.9,N=(10,1),F=(4.4,-2),n=(-8,0,0),f=(6.5,0,0),hd=(-1.4,0),hem=0,face='grin',hair='b')),(50,MOVES['ready'][0][1])]
fist=dict(sw=None); MOVES['slam_up_e']=[(ms,D(p,fist,N=n_,F=f_,tw=.2,hd=(0,-1))) for (ms,p),n_,f_ in zip(MOVES['slam_up'],((-4,-8),(-2,-10),(0,-10.4)),((3,-8),(2,-10),(1,-10.6)))]
MOVES['slam_top_e']=[(ms,D(p,fist,ch=(0,-1),tw=.3,N=(1,-10.6),F=(1,-10.6),shine=-9,hd=(0,0))) for ms,p in MOVES['slam_top']]
MOVES['slam_dive_e']=[(ms,D(p,fist,N=(2,9.4),nb=-1,F=(2.5,9.6),n=(-10,5,1),f=(-7,7,1),kn=-1,kf=-1,ch=(2.5,1.2))) for ms,p in MOVES['slam_dive']]
MOVES['slam_hit_e']=[(ms,D(p,fist,N=(6,11),nb=-1,F=(5,11),f=(-8,0,1),n=(-13,0,1),hip=(-2.4,p['hip'][1]+.6),ch=(p['ch'][0]+1,p['ch'][1]+1.4))) for ms,p in MOVES['slam_hit']]
MOVES['slam_out_e']=[(60,D(MOVES['slam_out'][0][1],fist,N=(0,9.5),nb=1,F=(4,8))),(70,D(W,hip=(0,.6),face='grin'))]
# ---- victory, and put back at a lantern ------------------------------------------------------------------------------------------
v=D(HIP,hip=(0,-.5),ch=(.3,-1),n=(-5,0,0),f=(7,0,0),F=(.2,9.2))
MOVES['victory']=[(120,D(v,ch=(1,.6),hip=(-.5,1.6),tw=.2,N=(6,5),nb=1,sw=0,sl='f',F=(.2,7.6),face='grin')),(120,D(v,tw=.15,N=(6,-8.6),nb=-1,sw=90-S2,sl='b',nl='b',face='shout',hair='b')),(420,D(v,tw=0,N=(1,-10),nb=-1,sw=90,sl='b',nl='b',hd=(0,-1),face='shout')),(420,D(v,tw=0,N=(1,-10.4),nb=-1,sw=90,sl='b',nl='b',hd=(0,-1),face='grin',hair='b'))]
MOVES['back']=[(200,D(k0,F=(4,10),N=(-8,5),nb=-1,sw=180+S1,face='blink',hair='b')),(110,D(k0,hip=(-1,4),ch=(3,1),F=(4,8),N=(-8,5),nb=-1,sw=180+S1,face='blink',hd=(-1,0))),(90,D(la,hip=(-.5,2),ch=(1,0),F=(4,7.5),hair='b',face='blink',hd=(1,0))),(90,D(la,hip=(-.5,1),ch=(.5,0),F=(3,8),face='blink',hd=(-1,0))),(160,D(REST,N=(-4.4,2),face='grin',hair='b'))]
MOVES['back_e']=[(ms,D(p,sw=None) if i<4 else D(W,face='grin')) for i,(ms,p) in enumerate(MOVES['back'])]
# ---- carrying: the sword hangs on his back. hold = the under side of the thing, the same numbers as HOLD in grab.js -----------------------
C=dict(back=1,nb=-1,fb=1,fl='b'); deep=D(C,hip=(-2,6.5),ch=(6,3),tw=.25,nb=1,n=(-5,0,0),f=(7,0,0),hd=(1,1),face='grit')
MOVES['pull']=[(120,D(deep,hold=(8,-5))),(90,D(deep,hip=(-2.6,5.8),ch=(5,2.4),hold=(8,-6),hair='b',face='shout')),(90,D(deep,hip=(-3.2,5.2),ch=(4.6,2),hold=(8,-7)))]
MOVES['lift']=[(60,D(deep,hip=(-1.5,4),ch=(3,1.5),hold=(9,-12))),(60,D(C,hip=(-1,2),ch=(.5,0),tw=.1,nb=1,n=(-5,0,0),f=(6.5,0,0),hold=(7,-24),hair='b',face='shout')),(70,D(C,hip=(-.5,2.2),ch=(0,.4),n=(-5,0,0),f=(6,0,0),hold=(1,-33),face='grin'))]
ci=D(C,hip=(-.6,.6),ch=(.3,0),n=(-5,0,0),f=(6.5,0,0),hd=(0,1),face='grin')
MOVES['carry_idle']=[(420,D(ci,hold=(0,-34))),(160,D(ci,ch=(.3,-.4),hold=(0,-34))),(400,D(ci,ch=(.3,-.8),hold=(0,-35),hair='b')),(160,D(ci,ch=(.3,-.4),hold=(0,-34),hair='b'))]
MOVES['carry_run']=[(70,D({k:v for k,v in p.items() if k not in('N','F')},C,hold=(1,(-34,-33,-34,-36)[i%4]),hd=(0,1))) for i,(ms,p) in enumerate(run('carry'))]
MOVES['carry_jump']=[(90,D(C,hip=(0,-1.8),ch=(1,0),n=(-6,1,1),f=(5,8,0),hold=(0,-36),hd=(0,1),face='grit',skirt=.5,hair='b'))]
MOVES['carry_fall']=[(90,D(C,hip=(0,-1.8),ch=(.5,0),n=(-6,3,1),f=(4.5,4,0),hold=(0,-36),hd=(0,1),face='grin',skirt=.4,hem=1.3))]
MOVES['hurl']=[(60,D(C,hip=(-3.5,1.6),ch=(-2,.3),tw=-.3,n=(-7,0,0),f=(5.5,4,-1),hold=(-7,-34),face='grit',hair='b')),
 (50,D(C,hip=(4,2),ch=(4.5,.5),tw=.6,nb=1,n=(-8.5,0,1),f=(10,0,0),hd=(1,0),hold=(13,-26),face='shout',skirt=1)),
 (150,D(C,hip=(4,2.6),ch=(4,1.5),tw=.6,nb=1,n=(-9,5,1),f=(9,0,0),hd=(1,0),hold=(12,-16),face='grin',skirt=.7,hair='b'))]
MOVES['set_down']=[(70,D(C,hip=(-1,1.6),ch=(1.5,.3),tw=.2,nb=1,n=(-5,0,0),f=(7,0,0),hold=(7,-26),face='smile')),(80,D(deep,hold=(9,-8),face='grin')),(90,D(deep,hip=(-1.5,3),ch=(2.5,1),hold=(7,-10),hair='b',face='grin'))]
MOVES['bash']=[(70,D(C,hip=(-3,-.6),ch=(-1.5,-.4),tw=-.3,n=(-6,0,1),f=(6,5,0),hold=(-4,-36),face='shout',hair='b')),
 (45,D(C,hip=(4,2),ch=(4,.3),tw=.5,nb=1,n=(-8,1,1),f=(10,0,0),hd=(1,0),hold=(10,-28),face='shout',skirt=1)),
 (130,D(C,hip=(5,5.5),ch=(6,2.6),tw=.6,nb=1,n=(-9,0,1),f=(11.5,0,0),hd=(1,1),hold=(13,-8),face='grit',skirt=.6,hair='b')),
 (110,D(C,hip=(2,2.6),ch=(2,.8),tw=.2,nb=1,n=(-7,0,0),f=(8.5,0,0),hold=(4,-14),face='grin'))]
MOVES['carry_slam_up']=[(60,D(C,hip=(0,-1),ch=(.5,-.4),n=(-6,4,1),f=(4,7,0),hold=(0,-36),hd=(0,1),face='grit',air=1,hair='b')),(90,D(C,hip=(0,-2.4),ch=(-.5,-1),n=(-8,8,1),f=(2,10,0),hold=(-1,-38),hd=(0,1),face='shout',air=1))]
MOVES['carry_slam_dive']=[(40,D(C,hip=(0,-3),ch=(3.5,1),tw=.3,nb=1,n=(-7,8,1),f=(1,10,0),hold=(10,-15),hd=(1,1),face='grit',air=1,hem=3,hair='up')),(40,D(C,hip=(0,-3),ch=(3.5,1),tw=.3,nb=1,n=(-6.5,9,1),f=(1,10,0),hold=(10,-15),hd=(1,1),face='shout',air=1,hem=2.3,hair='up2'))]
MOVES['carry_slam_hit']=[(60,D(MOVES['bash'][2][1],hair='up')),(160,MOVES['bash'][2][1]),(100,MOVES['bash'][3][1])]
PX={'run':8,'run_e':8,'catch_run':8,'carry_run':8}
LOOP={'slam_dive','slam_dive_e','carry_slam_dive','idle','idle_e','look','fall','fall_e','run','run_e','catch_run','carry_idle','carry_run'}

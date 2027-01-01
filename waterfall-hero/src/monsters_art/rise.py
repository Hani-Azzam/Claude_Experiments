"""The sleeping heap and the rise: every bone has a place in the heap, a moment when it leaves and a moment when it snaps on."""
from moves import *
key=lambda q: q['k']+('F' if q.get('far') else '')
# heap: back to front. x from the middle, y = middle of the bone above the ground (negative), a = direction (clockwise), st = turning step
HEAP=dict(
 s=[('ribs',-5.5,-5,dict(st=7)),('pelvis',7,-4.5,dict(st=1)),('thighF',-8,-2.5,dict(a=25)),('sword',9.4,-7.4,dict(a=196)),('uparmF',6,-3,dict(a=-30)),
    ('skull',.5,-7,dict(st=0)),('spine',-4,-1.6,dict(st=2)),('jaw',5.5,-2.2,dict(st=0)),('shinF',8.6,-1.2,dict(a=10)),('loarmF',-9,-1,dict(a=180)),
    ('thigh',-3,-1.6,dict(a=14)),('uparm',3.5,-.8,dict(a=-8)),('loarm',-6.5,-3.8,dict(a=-38)),('shin',-1.2,-.4,dict(a=0)),('footF',10,-.5,dict(st=0)),('handF',9.6,-4,dict(st=1)),('foot',-10.4,-.5,dict(st=0)),('hand',6.4,-.6,dict(st=0))],
 b=[('bow',-2,-3.4,dict(a=68)),('ribs',5.6,-4.4,dict(st=1)),('pelvis',-7,-4,dict(st=7)),('arrow',5,-6.4,dict(a=148)),('arrow2',7,-4,dict(a=168)),('thighF',-7.6,-1.8,dict(a=-20)),('uparmF',8,-1.6,dict(a=20)),
    ('skull',-1,-6.2,dict(st=7)),('spine',5,-1.4,dict(st=2)),('jaw',3.4,-3.4,dict(st=1)),('shinF',-9,-.6,dict(a=0)),('loarmF',8.4,-.6,dict(a=180)),
    ('thigh',-4,-1.2,dict(a=-10)),('uparm',3,-.6,dict(a=8)),('loarm',-6,-2.6,dict(a=32)),('shin',-1.5,-.4,dict(a=0)),('footF',-9.8,-.5,dict(st=0)),('handF',9.4,-3,dict(st=3)),('foot',9.8,-.5,dict(st=0)),('hand',-9.6,-3,dict(st=5)),('arrow3',1,-2.2,dict(a=10))])
def heap(who,jig=None,only=None):
    o=[]
    for n,x,y,d in HEAP[who]:
        if only is not None and n not in only: continue
        k=n.rstrip('F').rstrip('23'); j=(jig or {}).get(n,{}); q=dict(k=k,x=GX+x*(.92 if who=='b' else 1)+j.get('x',0),y=GY-1+y+j.get('y',0),far=n.endswith('F'),id=n,**d)
        if 'a' in j: q['a']=q['a']+j['a']
        if 'st' in j: q['st']=(q['st']+j['st'])%8
        if 'eye' in j: q['eye']=j['eye']
        if k=='arrow': q['n']=5 if n!='arrow3' else AL
        o.append(q)
    return o
for w in 'sb': MOVES[w+'_pile']=[(1000,heap(w))]
J=lambda **k: k
MOVES['s_stir']=[(90,heap('s',J(skull=J(y=-1)))),(80,heap('s',J(jaw=J(y=1),skull=J(y=-1,eye=1)))),(90,heap('s',J(skull=J(eye=2)))),(90,heap('s',J(jaw=J(y=1),skull=J(y=-1,eye=2),handF=J(x=1,y=1,st=1)))),
 (90,heap('s',J(skull=J(eye=1),handF=J(x=2,y=2.6,st=2)))),(110,heap('s',J(handF=J(x=2.6,y=3.2,st=3)))),(90,heap('s',J(jaw=J(y=.6),handF=J(x=2,y=3.2,st=2))))]
MOVES['b_stir']=[(90,heap('b',J(jaw=J(y=.7)))),(80,heap('b',J(skull=J(st=1,y=-.6)))),(140,heap('b',J(skull=J(st=1,y=-.6,eye=1)))),(170,heap('b',J(skull=J(st=1,y=-.6,eye=2),hand=J(x=-.6,y=-1,st=1)))),
 (80,heap('b',J(skull=J(st=1,y=-.6,eye=1),hand=J(st=2,y=.6,x=-1)))),(90,heap('b',J(jaw=J(y=.7),hand=J(x=-1.2,y=1.6,st=3)))),(90,heap('b',J(hand=J(x=-.6,y=1,st=2))))]
def lerp(a,b,u): return a+(b-a)*u
def turn(a,b,u,spin=0): d=((b-a+180)%360)-180+360*spin; return a+d*u
def rise(who,F,sched,jig,side):
    """F: one (ms, pose, extra) per frame. sched[bone]=(frame it leaves, frame it is on, height of the hop, extra turns)"""
    fr=[]; H={q['id']:q for q in heap(who)}; order=[q['id'] for q in heap(who)]
    for i,(ms,p,*ex) in enumerate(F):
        its,m=pose(who,**p); T={}; narr=0
        for q in its:
            n=key(q)
            if q['k']=='arrow': narr+=1; n='arrow'+('',2,3)[narr-1].__str__()
            T[n]=q; q['id']=n
        body=[]; rest=[]; fly=[]; ex=ex[0] if ex else {}
        for q in its:
            if i>=sched[q['id']][1]: q.update(ex.get(q['id'],{})); body.append(q)
        for n in order:
            t0,t1,h,sp=sched[n]
            if i>=t1: continue
            s=dict(H[n]); j=jig(n,i)
            if n=='skull':                                   # first it rolls off the heap, so that the legs can be seen
                sx,sy,st,f0,f1=side; u=max(0,min(1,(i-f0+1)/(f1-f0+1))); s.update(x=lerp(s['x'],GX+sx,u),y=lerp(s['y'],GY-1+sy,u*u),st=int(round(s['st']+(st-s['st'])*u))%8)
            if i<t0: q=dict(s,x=s['x']+j[0],y=s['y']+j[1])
            else:
                u=(i-t0+.6)/(t1-t0+.6); g=T.get(n,s); q=dict(s); q['x']=lerp(s['x'],g['x'],u); q['y']=lerp(s['y'],g['y'],u)-h*4*u*(1-u)
                if 'a' in s: q['a']=turn(s['a'],g['a'],u,sp)
                elif 'st' in s: d=((g.get('st',0)-s['st']+4)%8)-4+8*sp; q['st']=int(round(s['st']+d*u))%8
            e=ex.get(n,{}); q.update(e); (fly if i>=t0 or n=='skull' and i>=side[3] else rest).append(q)
        loose=fly; body=rest+body
        fr.append((ms,body+loose)); META.setdefault(who+'_rise',[]).append((m,p))
    return fr
rattle=lambda until: (lambda n,i: (((hash_(n)+i)%3-1)*(.9 if n not in('skull',) else 0),-((hash_(n)//3+i)%2)*(1 if n!='skull' else .9)) if i<until else (0,0))
def hash_(n): return sum(ord(c)*(k+3) for k,c in enumerate(n))
# ---- the swordsman: everything hops by itself, the skull jumps on with a full turn, then he tears the blade out of the ground
C0=D(SI,hip=(0,2.4),ch=(.6,.3),sh=0,n=(-5,0,0),f=(5,0,0),sw=196,N=(-4,10),F=(4,10),nh='claw',eye=0)
C1=D(C0,hip=(0,1.4)); C2=D(C0,hip=(0,1),ch=(.5,0)); C3=D(C2,ch=(1.2,0),sh=1,F=(4,9)); up=D(C3,N=(-7,-2),F=(7,-2),fb=1,nb=1,nh='open',fh='open')
grab=D(C0,hip=(.6,3),ch=(2.6,2.4),sh=2,N=(11,7),nb=-1,tw=1,nh='fist',F=(3,9),hd=(1,-.6),jaw=0,eye=1,sw=196)
pull=D(SI,hip=(-1,1.8),ch=(.6,.4),sh=0,N=(-5,5.4),sw=184,F=(7,6),hd=(.4,0),jaw=1,eye=2)
men=D(SI,hip=(-.4,.8),ch=(2.6,0),sh=2,N=(-7.4,-6.4),sw=133,F=(8.5,3),fb=1,fh='open',hd=(1.4,-.4),jaw=2,eye=2,n=(-6,0,0),f=(6,0,0))
SF=[(75,C0),(75,C0),(65,C0),(65,C0),(65,C0),(65,C1),(60,C1),(65,D(C1,ch=(.6,-.6)),dict(ribs=dict(open=2))),(70,C2),(60,C2),(65,C2),(75,D(C3,N=(-5,9),F=(5,9))),(70,up),(80,D(up,hip=(0,2),ch=(1.2,1),N=(-7,1),F=(7,1),jaw=1,eye=1)),(95,grab),(75,pull),(200,men)]
SS=dict(foot=(1,2,1,0),footF=(1,3,1,0),shin=(2,3,3,0),shinF=(2,4,4,0),thigh=(3,4,5,0),thighF=(3,5,5,0),pelvis=(3,5,7,0),spine=(4,6,5,0),ribs=(5,7,7,0),uparm=(7,9,8,0),uparmF=(7,8,7,0),loarm=(8,10,8,0),loarmF=(8,9,7,0),hand=(9,11,7,1),handF=(9,10,8,1),jaw=(10,12,7,0),skull=(10,13,11,1),sword=(99,14,0,0))
MOVES['s_rise']=rise('s',SF,SS,rattle(3),(16,-4.5,8,1,4))
MARK={'s_rise':dict(feet=2,legs=4,hips=5,ribs=8,arms=9,skull=13,weapon=14)}
# ---- the archer: his arms are on first; he picks up his own skull and puts it on, crooked
A0=D(AI,hip=(0,3.6),ch=(0,.4),n=(-5,0,0),f=(5,0,0),N=(-3,11),F=(3.4,11.4),nh='claw',fh='claw',bow=(22,0),eye=0,arr=('hand',-76,1)); A1=D(A0,hip=(0,1.4)); A2=D(A0,hip=(0,.6))
low_=D(A0,hip=(-1.4,3.2),ch=(-3,2.4),sh=-2,N=(-6,8.6),nb=1,nh='open',F=(6,10)); lift=D(A0,hip=(-.4,1),ch=(-1,0),sh=0,N=(-10,-3),nb=1,nh='open',F=(3.6,11))
on=D(AI,nl='b',hip=(0,1.6),ch=(-1,.8),N=(1.6,-11),nb=1,nh='open',F=(4,11),fh='claw',bow=(22,0),eye=1,hs=-2,jaw=0)
get=D(AI,hip=(0,3.2),ch=(2.4,2.2),sh=1,N=(-3,10),nh='claw',F=(7,9.6),bow=(40,0),eye=2,hs=-1,hd=(.5,.4)); menb=D(AI,hip=(-.4,.2),ch=(-1.4,-.4),N=(-4.4,8.6),F=(10.4,2),fb=-1,bow=(8,0),jaw=2,hs=-1,hd=(.6,-.3),n=(-5,0,0),f=(5,0,0))
BF=[(75,A0),(75,A0),(65,A0),(65,A0),(65,A0),(65,A1),(60,A1),(65,D(A1,ch=(0,-.6)),dict(ribs=dict(open=2))),(70,A2),(60,A2),(65,A2),(85,low_,dict(skull=dict(x=GX-14,y=GY-6,st=7))),(80,lift,dict(skull=dict(x=GX-11.5,y=GY-25,st=6))),(95,on),(90,get),(75,D(AI,hip=(0,1),ch=(-.4,0),F=(10,4),bow=(0,0),N=(-3,10))),(200,menb)]
BS=dict(foot=(1,3,1,0),footF=(1,2,1,0),shin=(2,4,4,0),shinF=(2,3,3,0),thigh=(3,5,5,0),thighF=(3,4,5,0),pelvis=(3,5,7,0),spine=(4,6,5,0),ribs=(5,7,7,0),arrow=(6,8,9,0),arrow2=(7,9,9,0),uparm=(7,8,7,0),uparmF=(7,9,8,0),loarm=(8,9,7,0),loarmF=(8,10,8,0),hand=(9,10,7,1),handF=(9,11,8,1),jaw=(10,12,3,0),skull=(11,13,0,0),bow=(99,14,0,0),arrow3=(13,15,3,0))
MOVES['b_rise']=rise('b',BF,BS,rattle(3),(-14,-5,-1,1,4))
MARK['b_rise']=dict(feet=2,legs=4,hips=5,ribs=8,arms=9,skull=13,weapon=14)

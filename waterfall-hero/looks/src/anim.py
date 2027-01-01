"""Every pose of the three heroes. A frame is (pose, milliseconds, swoosh or None). Swoosh: centre from the near shoulder, radius, from, to, width, flatten, tilt."""
from body import *
import hero_a,hero_b,hero_c
A,B,C=hero_a.H,hero_b.H,hero_c.H
def foot(p,s,lift):
    p%=1
    if p<.42: t=p/.42; return (s*(1-2*t),0),(1 if t>.8 else 0)
    t=(p-.42)/.58; x=-s*math.cos(t*math.pi)*1.; y=lift*math.sin(min(1,t*1.25)*math.pi)**.8 if t<.8 else 0.6*(1-t)*5
    return (x,y),(1 if t<.55 else 0)
def run(n,s,lift,bob,hero):
    o=[]
    for i in range(n):
        ph=i/n; fn,tn=foot(ph,s,lift); ff,tf=foot(ph+.5,s,lift); u=.5-.5*math.cos(4*math.pi*(ph-.12)); a=math.sin(2*math.pi*ph+.4)      # a>0: near arm forward
        o.append((dict(fn=fn,ff=ff,toe_n=tn,toe_f=tf,lift=round(bob*(1-u)) if bob else 0,**hero(ph,a,u)),70,None))
    return o
rA=lambda ph,a,u: dict(hip=(0,0),chest=(4,1),tw=.15-.25*a,hs=(-7+2*a,8),sword=195-6*a,slay='back',hfs=(5.5+4*a*-1*-1,3-3*a),bf=-1,cape=.8+.12*math.sin(2*math.pi*(2*ph)),face='grin',head=(1,0),breath=ph*6.28)
rB=lambda ph,a,u: dict(hip=(0,0),chest=(3,0),tw=.1-.3*a,hs=(-7+2.5*a,6.5),sword=207-8*a,slay='back',hfs=(5+4*-a,3+3*a),bf=-1,cape=.75+.2*math.sin(4*math.pi*ph),face='calm',head=(1,0),breath=ph*12.6,skirt=.6)
rC=lambda ph,a,u: dict(hip=(0,0),chest=(3,0),tw=0,hs=(4,4.5),bn=-1,sword=152+4*(u-.5),slay='back',hfs=(4-5*a,8),bf=-1,cape=.6+.12*math.sin(4*math.pi*ph),face='calm',breath=-3*u,head=(0,0))
def idle(f): return [(f(i),[260,200,260,200][i],None) for i in range(4)]
U=[0,-.5,-1,-.5]
iA=lambda i: dict(hs=(-5.5,9.5+[0,0,1,1][i]*.5),hfs=(4.5,9.5),bf=-1,chest=(0,[0,0,1,1][i]),sword=112,slay='back',cape=.12+[0,.06,.1,.05][i],breath=i*1.2,face='calm')
iB=lambda i: dict(hip=(1,0),chest=(-1,[0,0,1,1][i]),hs=(-3.5,9.5),hfs=(1,8.5),bf=-1,sword=216,slay='back',cape=.25+[0,.1,.2,.1][i],breath=i*1.57,face=['calm','calm','grin','grin'][i],fn=(-4,0),ff=(6,0))
iC=lambda i: dict(hs=(4,5),bn=-1,sword=[150,150,148,149][i],slay='back',hfs=(1,9.5),bf=-1,chest=(0,[0,0,1,1][i]),cape=.1+[0,.04,.08,.04][i],breath=[0,1,2,1][i],face='calm')
ANIM={}
ANIM['a']=dict(
 idle=idle(iA), run=run(8,10.5,6.5,2,rA),
 swing=[
  (dict(hip=(-2,1),chest=(-1,1),tw=-.5,hs=(-7,2),bn=1,hfs=(-4,5),bf=-1,sword=127,slay='back',cape=.2,fn=(-8,0),ff=(6,0),face='calm'),70,None),
  (dict(hip=(-4,2),chest=(-2,1),tw=-.6,hs=(-4,-8),bn=1,hfs=(-3,-4),bf=-1,sword=153,slay='back',cape=-.1,fn=(-9,0),ff=(7,2),toe_f=-1,face='grin'),120,None),
  (dict(hip=(3,1),chest=(3,0),tw=.6,hs=(7,-7),bn=-1,hfs=(6,-7),bf=1,sword=48,slay='front',cape=.7,fn=(-9,0),ff=(11,0),toe_n=1,face='shout'),40,(2,-1,35,190,40,17,.94,20)),
  (dict(hip=(5,3),chest=(4,1),tw=1.4,hs=(10.5,3),bn=1,hfs=(8,3),bf=1,sword=-20,slay='front',cape=1,fn=(-10,0),ff=(12,0),toe_n=1,face='shout'),60,(2,0,35.5,150,-26,24,.94,20)),
  (dict(hip=(5,3),chest=(4,2),tw=1.4,hs=(9.5,4.6),bn=1,hfs=(6,5),bf=1,sword=-26,slay='front',cape=.9,fn=(-10,0),ff=(12,0),toe_n=1,face='shout'),70,(2,0,35.5,62,-34,12,.94,20)),
  (dict(hip=(4,3),chest=(3,2),tw=1.2,hs=(9,4.6),bn=1,hfs=(6,5),bf=1,sword=-26,slay='front',cape=.45,fn=(-10,0),ff=(11,0),toe_n=1,face='grin'),110,None),
  (dict(hip=(1,1),chest=(1,1),tw=.1,hs=(-6,8),hfs=(4,9),bf=-1,sword=127,slay='back',cape=.15,fn=(-7,0),ff=(8,0),face='grin'),90,None)],
 throw=[
  (dict(hip=(-3,1),chest=(-1,1),tw=-.5,hs=(-8,1),bn=1,hfs=(7,-2),bf=1,sword=143,slay='back',cape=.1,fn=(-8,0),ff=(6,0),face='calm'),80,None),
  (dict(hip=(-3,2),chest=(-2,1),tw=-.6,hs=(-4,-9),bn=1,hfs=(9,-3),bf=1,sword=153,slay='back',cape=-.1,fn=(-9,0),ff=(6,4),toe_f=-1,face='grin'),150,None),
  (dict(hip=(5,2),chest=(4,0),tw=1.7,hs=(11,-1.5),bn=1,hfs=(-6,5),bf=-1,cape=.9,fn=(-10,0),ff=(12,0),toe_n=1,face='shout'),60,(-1,0,24,160,6,8,.8,12)),
  (dict(hip=(5,3),chest=(4,2),tw=1.6,hs=(10,4),bn=1,hfs=(-6,6),bf=-1,cape=1,fn=(-10,0),ff=(12,0),toe_n=1,face='shout'),130,None)],
 wait=[
  (dict(hip=(0,0),chest=(0,0),tw=-.1,hs=(-2,8.5),bn=1,hfs=(1.5,8.5),bf=-1,cape=.3,face='grin'),200,None),
  (dict(hip=(0,0),chest=(0,1),tw=-.1,hs=(-2,8),bn=1,hfs=(1.5,8),bf=-1,cape=.4,face='grin'),200,None)],
 catch=[
  (dict(hip=(-1,1),chest=(-1,0),tw=-.4,hs=(-10,-4),bn=1,hfs=(6,6),bf=-1,cape=.2,fn=(-7,0),ff=(6,0),face='grin'),120,None),
  (dict(hip=(2,2),chest=(1,1),tw=-.2,hs=(-7,-8),bn=1,hfs=(8,3),bf=-1,sword=128,slay='back',cape=.7,fn=(-7,0),ff=(9,0),face='shout'),70,(-17,-9,27,265,130,9,1,0)),
  (dict(hip=(1,1),chest=(1,0),tw=0,hs=(1,-9),bn=-1,hfs=(6,7),bf=-1,sword=76,slay='back',cape=.5,fn=(-7,0),ff=(8,0),face='shout'),330,(-7,-10,27,140,78,7,1,0)),
  (dict(hip=(0,0),hs=(-5,7),hfs=(5,9),bf=-1,sword=104,slay='back',cape=.25,face='grin'),120,None)],
 jump=[(dict(hip=(0,0),chest=(3,0),tw=-.2,hs=(-8,5),sword=200,slay='back',hfs=(6,-7),bf=-1,lift=3,fn=(-8,3),ff=(7,8),toe_n=1,cape=.6,face='grin'),90,None)],
 fall=[(dict(hip=(0,0),chest=(1,0),hs=(-7,-8),bn=1,sword=140,slay='back',hfs=(8,-6),bf=1,lift=3,fn=(-5,4),ff=(6,2),toe_n=1,cape=.6,face='shout'),90,None)],
 land=[(dict(hip=(1,4),chest=(2,1),hs=(-7,7),sword=186,slay='back',hfs=(5,8),bf=-1,fn=(-8,0),ff=(8,0),cape=-.1,face='grin'),100,None)])
ANIM['b']=dict(
 idle=idle(iB), run=run(8,11,7.5,2,rB),
 swing=[   # a rising cut, finished like a winner
  (dict(hip=(-1,1),chest=(-1,0),tw=-.3,hs=(-6,7),bn=1,hfs=(5,2),bf=1,sword=205,slay='back',cape=.2,fn=(-6,0),ff=(6,0),face='calm'),70,None),
  (dict(hip=(-3,3),chest=(-1,1),tw=-.4,hs=(-7,6),bn=1,hfs=(8,-1),bf=1,sword=194,slay='back',cape=0,fn=(-9,0),ff=(6,0),face='grin'),120,None),
  (dict(hip=(2,2),chest=(2,0),tw=.6,hs=(7,8),bn=1,hfs=(-5,4),bf=-1,sword=-28,slay='front',cape=.7,fn=(-9,0),ff=(9,0),toe_n=1,face='shout'),40,(1,1,37,-170,-42,15,.55,8)),
  (dict(hip=(4,0),chest=(3,0),tw=1,hs=(9.5,-4),bn=1,hfs=(-7,4),bf=-1,sword=42,slay='front',cape=1,fn=(-9,1),ff=(10,0),toe_n=1,face='shout'),60,(1,1,37,-110,38,23,.86,18)),
  (dict(hip=(4,-1),chest=(2,0),tw=.9,hs=(6,-7),bn=-1,hfs=(-7,5),bf=-1,sword=76,slay='front',cape=.9,fn=(-7,2),ff=(8,0),toe_n=1,face='shout'),70,(1,1,36,-25,66,12,.9,18)),
  (dict(hip=(3,-1),chest=(1,0),tw=.6,hs=(1,-7.5),bn=-1,hfs=(-6,6),bf=-1,sword=104,slay='back',cape=.5,fn=(-6,1),ff=(7,0),toe_n=1,face='wink'),150,None),
  (dict(hip=(1,0),chest=(0,0),hs=(-6,4),bn=-1,hfs=(1,8.5),bf=-1,sword=165,slay='back',cape=.3,fn=(-4,0),ff=(6,0),face='grin'),80,None)],
 throw=[
  (dict(hip=(-2,1),chest=(-1,0),tw=-.4,hs=(-7,-2),bn=1,hfs=(8,-3),bf=1,sword=143,slay='back',cape=.1,fn=(-7,0),ff=(6,0),face='calm'),80,None),
  (dict(hip=(-4,2),chest=(-2,0),tw=-.6,hs=(-5,-7),bn=1,hfs=(10,-4),bf=1,sword=153,slay='back',cape=0,fn=(-8,0),ff=(6,5),toe_f=-1,face='wink'),150,None),
  (dict(hip=(5,1),chest=(3,0),tw=1.7,hs=(10.5,-3),bn=1,hfs=(-7,3),bf=-1,cape=.9,fn=(-10,2),ff=(11,0),toe_n=1,face='shout'),60,(-1,0,24,150,4,8,.75,10)),
  (dict(hip=(6,1),chest=(4,1),tw=1.6,hs=(9,4),bn=1,hfs=(-8,0),bf=-1,cape=1,fn=(-11,5),ff=(9,0),toe_n=1,face='grin'),130,None)],
 wait=[
  (dict(hip=(1,0),chest=(-1,0),tw=0,hs=(-1,8),bn=1,hfs=(3,-3),bf=-1,cape=.3,fn=(-4,0),ff=(6,0),face='calm'),200,None),
  (dict(hip=(1,0),chest=(-1,0),tw=0,hs=(-1,8),bn=1,hfs=(1.5,-5),bf=-1,cape=.45,breath=2,fn=(-4,0),ff=(6,0),face='wink'),260,None)],
 catch=[
  (dict(hip=(1,0),chest=(-1,0),tw=-.3,hs=(-10,-2),bn=1,hfs=(1,8.5),bf=-1,cape=.3,fn=(-4,0),ff=(6,0),face='wink'),120,None),
  (dict(hip=(2,1),chest=(0,0),tw=-.2,hs=(-9,-5),bn=1,hfs=(1,8.5),bf=-1,sword=140,slay='back',cape=.8,fn=(-5,0),ff=(7,0),face='wink'),70,(-15,-6,29,265,142,8,1,0)),
  (dict(hip=(1,0),chest=(0,0),tw=0,hs=(-3,-7.5),bn=1,hfs=(1,8.5),bf=-1,sword=90,slay='back',cape=.6,fn=(-4,0),ff=(6,0),face='grin'),330,(-9,-9,27,150,96,6,1,0)),
  (dict(hip=(1,0),chest=(-1,0),hs=(-7,5),hfs=(1,8.5),bf=-1,sword=180,slay='back',cape=.35,fn=(-4,0),ff=(6,0),face='grin'),120,None)],
 jump=[(dict(chest=(2,0),tw=-.2,hs=(-7,5),sword=212,slay='back',hfs=(5,-8),bf=-1,lift=3,fn=(-9,4),ff=(6,9),toe_n=1,cape=.6,face='grin'),90,None)],
 fall=[(dict(chest=(0,0),hs=(-7,-5),bn=1,sword=150,slay='back',hfs=(8,-3),bf=1,lift=3,fn=(-5,5),ff=(4,2),toe_n=1,cape=.7,skirt=1,face='grin'),90,None)],
 land=[(dict(hip=(0,4),chest=(2,0),hs=(-8,5),sword=190,slay='back',hfs=(6,4),bf=1,fn=(-7,0),ff=(7,0),cape=0,skirt=1,face='calm'),100,None)])
ANIM['c']=dict(
 idle=idle(iC), run=run(8,9,5,1,rC),
 swing=[   # one hand, straight down, the other on his hip
  (dict(hip=(-1,0),chest=(-1,0),tw=-.1,hs=(1,-3),bn=-1,hfs=(1,9.5),bf=-1,sword=138,slay='back',cape=.1,face='calm'),80,None),
  (dict(hip=(-3,1),chest=(-2,0),tw=-.3,hs=(-5,-10),bn=1,hfs=(1,9.5),bf=-1,sword=146,slay='back',cape=-.1,breath=2,fn=(-8,0),ff=(6,3),toe_f=-1,face='stern'),130,None),
  (dict(hip=(2,1),chest=(2,0),tw=.5,hs=(8,-8),bn=-1,hfs=(1,9),bf=-1,sword=55,slay='front',cape=.6,fn=(-8,0),ff=(10,0),face='stern'),40,(3,0,34,178,58,18,1,0)),
  (dict(hip=(4,3),chest=(3,2),tw=.9,hs=(11,4),bn=1,hfs=(0,9),bf=-1,sword=-14,slay='front',cape=1,fn=(-9,0),ff=(11,0),face='stern'),60,(3,0,35,150,-22,26,1,0)),
  (dict(hip=(4,3),chest=(3,2),tw=.8,hs=(10,6),bn=1,hfs=(0,9),bf=-1,sword=-16,slay='front',cape=.8,breath=2,fn=(-9,0),ff=(11,0),face='calm'),80,(3,0,35,60,-27,13,1,0)),
  (dict(hip=(4,3),chest=(3,2),tw=.8,hs=(10,6),bn=1,hfs=(0,9),bf=-1,sword=-16,slay='front',cape=.3,fn=(-9,0),ff=(11,0),face='calm'),140,None),
  (dict(hip=(1,0),chest=(0,0),tw=.2,hs=(4,-1),bn=-1,hfs=(1,9.5),bf=-1,sword=127,slay='back',cape=.1,face='calm'),90,None)],
 throw=[   # underhand, like a flat stone over a pond
  (dict(hip=(-1,0),chest=(-1,0),tw=-.3,hs=(-5,4),bn=1,hfs=(2,9),bf=-1,sword=153,slay='back',cape=.1,face='calm'),90,None),
  (dict(hip=(-2,2),chest=(-1,1),tw=-.3,hs=(-4,7.4),bn=1,hfs=(7,4),bf=-1,sword=207,slay='back',cape=-.1,fn=(-8,0),ff=(6,2),toe_f=-1,face='stern'),150,None),
  (dict(hip=(4,2),chest=(2,0),tw=1.6,hs=(12,0),bn=1,hfs=(-3,8),bf=-1,cape=.9,fn=(-9,0),ff=(11,0),face='stern'),60,(4,-3,27,-135,6,10,1,0)),
  (dict(hip=(4,2),chest=(2,0),tw=1.4,hs=(11,-4),bn=1,hfs=(-1,9),bf=-1,cape=.8,fn=(-9,0),ff=(11,0),face='calm'),130,None)],
 wait=[    # waiting for it is the dull part
  (dict(hs=(3,10),bn=-1,hfs=(1,9.5),bf=-1,cape=.15,breath=1,face='yawn'),320,None),
  (dict(hs=(4.5,9),bn=-1,hfs=(1,9.5),bf=-1,chest=(0,-1),cape=.2,breath=3,face='yawn'),320,None)],
 catch=[
  (dict(tw=-.2,hs=(-10,-5),bn=1,hfs=(1,9.5),bf=-1,cape=.15,breath=1,face='yawn'),120,None),
  (dict(hip=(1,1),tw=-.1,hs=(-9,-7),bn=1,hfs=(1,9.5),bf=-1,sword=150,slay='back',cape=.7,face='calm'),80,(-17,-8,30,265,150,10,1,0)),
  (dict(hip=(1,1),chest=(0,1),hs=(-3,-7),bn=1,hfs=(1,9.5),bf=-1,sword=118,slay='back',cape=.5,face='laugh'),200,(-11,-11,29,175,118,7,1,0)),
  (dict(hs=(4,4),bn=-1,hfs=(1,9.5),bf=-1,sword=146,slay='back',cape=.2,breath=2,face='laugh'),200,None)],
 jump=[(dict(chest=(2,0),hs=(4,4.5),sword=150,slay='back',hfs=(8,-3),bf=1,lift=3,fn=(-7,3),ff=(7,8),toe_n=1,cape=.5,face='calm'),90,None)],
 fall=[(dict(chest=(0,0),hs=(3,2),sword=146,slay='back',hfs=(9,-5),bf=1,lift=3,fn=(-5,4),ff=(6,3),toe_n=1,cape=.8,face='laugh'),90,None)],
 land=[(dict(hip=(0,4),chest=(1,1),hs=(4,6),sword=156,slay='back',hfs=(6,8),bf=-1,fn=(-8,0),ff=(8,0),cape=-.1,breath=3,face='stern'),120,None)])
HERO=dict(a=A,b=B,c=C)
def frame(k,an,i):
    """body, swoosh, whole picture, milliseconds, hand"""
    H=HERO[k]; p,ms,s=ANIM[k][an][i]; p=dict(p); 
    if 'sword' in p: p['sword']=near(p['sword'])
    c,q=pose(H,**p); w=new()
    if s:
        dx,dy,R,a0,a1,wd,sq,ti=s; w=swoosh(q['cx']+dx,q['cy']+dy,R,a0,a1,wd,[H.P('sw',j) for j in (0,0,1,1,2,3)],sq,ti); w=tidy(w)
    full=w.copy(); over(full,c); return c,w,full,ms,q['wrist']
NICE=[0,14.04,26.57,36.87,45,53.13,63.43,75.96,90]; NICE=[a+90*b for b in range(-6,7) for a in NICE[:-1]]
def near(a): return min(NICE,key=lambda b:abs(a-b))       # only slopes that give clean steps: 1:4, 1:2, 3:4, 1:1 ...
def spin(k,n=8):
    """the flying blade: drawn at n angles round its own middle, with the trail it cuts"""
    H=HERO[k]; L=dict(a=10.5,b=11.2,c=11.5)[k]; out=[]
    for i in range(n):
        a=-360/n*i; r=math.radians(a); s=H.sword(32-L*math.cos(r),32+L*math.sin(r),near(a) if n<=16 else a)[:,:]; s=s[:64,:64]; outline(s)
        R=dict(a=17.5,b=18.5,c=20.5)[k]; w=np.full((64,64),255,np.uint8)
        for o in (0,180): 
            t=swoosh(32,32,R,a+o+118,a+o+8,6.5,[H.P('sw',j) for j in (0,1,2,3)],shape=(64,64)); w[t!=255]=t[t!=255]
        w=tidy(w); full=w.copy(); full[s!=255]=s[s!=255]; out.append((s,w,full))
    return out

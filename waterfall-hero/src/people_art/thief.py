"""The running thief, round four: the red cap. The same lean man of round two (b), his cap drawn anew three times, his colours calmer.
b1 the Phrygian cap   b2 the banner   b3 the fox (Thracians in old Greece really wore caps of fox skin with the tail on)
T(kind,**pose) -> the man with his cap but WITHOUT the soft end; INFO['sew'],INFO['head'],INFO['back'] tell where the cloth hangs on (cloth.py draws it)."""
from cloth import *
B1=dict(hip=15,torso=7.8,sw=4.2,hw=1.6,thigh=7.4,shin=7.6,up=5.7,fore=5.8,leg=(2.3,1.7,1.1),arm=(1.95,1.5,1.25),nk=2.0)
# sew: column,row in the head picture (12 wide, row 0 = top of CROWN rows), he looks to the right
CAPS=dict(
 b1=dict(name='The Phrygian cap',red='#4c1a2b #8e3441 #c0574d #e7a07c',sew=(3.4,1.5),links=5,link=2.7,wide=[3.0,2.8,2.3,2.0,2.2,2.0],curl=.42,weight=330,drag=9,wave=420,beat=15,lag=.95,bend=.08,root=(.85,-.5,.25),fold=.16,folds=1.5),
 b2=dict(name='The banner',red='#3f1631 #76294a #ae4b63 #dc9290',sew=(1.2,2.4),links=12,link=2.7,wide=[2.1,1.7,1.6,1.7,1.9,2.1,1.9,.6],calm=2.5,weight=210,drag=9,wave=620,beat=14,lag=.62,bend=.012,root=(.95,-.25,.15),fold=.30,folds=2.2,bands=[(.70,.75,'cap',-1),(.88,1.01,'och',0)]),
 b3=dict(name='The fox',red='#481a1c #8c352d #c05b43 #e79d72',sew=(1.0,3.7),links=8,link=2.7,wide=[1.5,2.0,2.9,3.4,3.5,3.0,2.0,.5],weight=300,drag=9,wave=380,beat=12,lag=.75,bend=.022,root=(.9,-.3,.12),fold=.0,folds=1,fur=.9,tufts=7,bands=[(.10,.19,'och',0),(.62,.84,'cap',-1),(.84,1.01,'snd',0)]))
def table(kind):
    """the colours of this version"""
    t=P.table().copy(); t[P('cap',0):P('cap',0)+4]=[rgb(h) for h in CAPS[kind]['red'].split()]; return t
CROWN=dict(
 b1=["....>^^.....",
     "..>^~~^^....",
     ".>^~~^^^^...",
     ".>^~^^^^^>..",
     ".>^^^^^^>>>.",
     "<>>>>>>>>><."],
 b2=["............",
     "...>^^^.....",
     ".>^~~~^^^...",
     ".^~~^^^^^^>.",
     "<<>>>>>>>><.",
     ">^~~^^^^^>>."],
 b3=["............",
     "...>^^>>....",
     ".>^~~^^^>>..",
     ".^~~^^^^^^>.",
     ">>>>>>>>><<.",
     "){{}}{{{))).",])
BAND=dict(b1="){}}{{){{)..",b2="hHH345555...",b3="hHH345555...")       # the lowest row of the cap, on his forehead
FACE=dict(
 sly=["hHH345555...","HHh4hhh5hhh.",".4h34wk5wk..",".4334445555.","..3h1444h5..","..hh4111h...","...hh4h45...","....hHhh...."],
 grin=["hHH345555h..","HHh4hhh5h...",".4h34wk5wk..",".4334445555.","..3h1444h5..","..hh4ttt5...","...hhhh45...","....hHh....."],
 yell=["hHH345555...","HHh4hhh5hhh.",".4h34wk5wk..",".4334445555.","..3h44445...","..hhtttt....","...hhMM5....","....hHh....."],
 fear=["hHH3455hh...","HHh4hh55hh..",".4h34wk5wk..",".4334445555.","..3h44445...","..hhtktt5...","...hhhh5....","....hHh....."],
 dizzy=["hHH345555...","HHh4k4k5k...",".4h34k545...",".433k4k5k55.","..3h44445...","..hh4mm5....","...hhmm5....","....hHh....."])
FACE['back']=FACE['grin']
def head_rows(kind,face): return CROWN[kind]+[BAND[kind]]+FACE[face][1:]
def purse(c,w):
    x,y=int(round(w[0])),int(round(w[1])); r=["..YyY....",".yYSyYy..","..iJIi...",".9889....","98788990.","98899990.","99999900.",".900000.."]
    over(c,paste(new(),relight(figure_rows(r,'ska')),x-3,y-2),P,'out')
def pants(c,k,s,ramp,far,ln,r):
    h,kn,an=k['h'+s],k['k'+s],k['a'+s]; z=ln-1; e2=(kn[0]+(an[0]-kn[0])*z,kn[1]+(an[1]-kn[1])*z)
    over(c,cloth([(*h,r[0],*kn,r[1],0),(*kn,r[1],*e2,r[2],.3)],ramp,-.38 if far else 0.),P,'line')
INFO={}
def T(kind='b1',**p):
    q=dict(DEF,purse='n',wind=0,face='sly'); bad=set(p)-set(q); assert not bad,bad; q.update(p); c=new(); k=solve(B1,q); hx,hy=k['hip']; cx,cy=k['ch']; nx,ny=k['nk']; bx,by=k['bx']
    hdx,hdy=nx+q['hd'][0],ny+q['hd'][1]-(1 if q['rot']==0 else 0); lie=q['rot']!=0; s=-1 if q['flip'] else 1
    ar=lambda z,far,**o: arm(c,B1,k,z,'ska',far,**{**dict(sleeve='och',slen=.62,wide=.25),**o})
    def put(z,far): ar(z,far); q['purse']==z and purse(c,k[z+'w'])
    if q['fl']=='b': put('f',True)
    if q['nl']=='b': put('n',False)
    for z,far in (('f',True),('n',False)): leg(c,B1,k,z,'ska',far,'boot'); pants(c,k,z,'nig',far,1.62,(3.0,2.35,1.7))
    if q['purse']=='b': purse(c,(hx-4.5*bx,hy+.5))
    over(c,cloth([('e',hx,hy+.6,3.5,2.7,1)],'nig'),P,'line'); over(c,skin([(cx,cy,1.6,nx,ny-1,1.6,0)],'ska',-.5))
    l=cloth([('e',cx,cy+.8,4.3,3.4,1,0),(cx,cy+2,3.3,hx,hy-1.2,2.6,.5)],'och'); U,V=k['U'],k['V']
    shade(l,(np.floor(V*1.1+U*.35+20)%3==0)&(U<5)&(V<1.5)); reramp(l,(V-(U-5)*.55>1.1)&(U>3.4),'och','ska'); over(c,l,P,'line'); belt(c,k,0,3.1,3.2,'lea',2,'och')
    r=head_rows(kind,q['face']); w,h=12,len(r)
    if lie: head(c,r,hdx,hdy,'ska',q['flip'],q['rot']); X,Y=int(round(hdx-h+1)),int(round(hdy-w/2)); at=lambda i,j: (X+j,Y+w-1-i)
    else: a,b=hdx+.8*s,hdy+.2; head(c,r,a,b,'ska',q['flip'],0); X,Y=int(round(a-w/2)),int(round(b-h+1)); at=lambda i,j: (X+(w-1-i if s<0 else i),Y+j)
    INFO.update(sew=at(*CAPS[kind]['sew']),head=at(5.5,7.5),back=-s)
    if q['wind']: INFO.update(sew=at(5.5,CAPS[kind]['sew'][1]-.6),back=s)          # he runs one way and looks the other: the cloth flies over the top of his head
    if q['fl']=='f': put('f',True)
    if q['nl']=='f': put('n',False)
    if q['nl']=='o': ar('n',False,fist=False); palm(c,k['nw'],'ska')
    if q['fl']=='o': ar('f',True,fist=False); palm(c,k['fw'],'ska',far=True)
    if not q['air']: c[GY:]=255
    outline(c); return c
R1F=[(9.5,0,-1),(1,0,0),(-8,0,1),(-11.5,5,1),(-9.5,10.5,1),(-2,11,1),(6.5,8.5,0),(11.5,4,-1)]; BOB=[.8,1.8,.2,-1.8]
def run(face='sly',back=False):
    o=[]
    for i in range(8):
        a=math.cos(i/8*2*math.pi)
        q=dict(hip=(0,BOB[i%4]),lean=20 if not back else 10,tw=-.25*a,hd=(.8,0),n=tuple(x-(1.2 if j==0 else 0) for j,x in enumerate(R1F[i])),f=tuple(x+(1.2 if j==0 else 0) for j,x in enumerate(R1F[(i+4)%8])),
         N=(-3.5-4.5*a,5.5-2.5*abs(a)),nb=1,F=(2.5+6*a,4.5-3.5*abs(a)),fb=1,fl='b' if a<.4 else 'f',face=face)
        if back: q.update(flip=True,hd=(-.9,0),face='back',wind=1)
        o.append(q)
    return o
GRAB=[dict(lean=12,hip=(-2,1),n=(-6,0,0),f=(5,0,-1),N=(-4,7),F=(9,4),fb=1,fl='o',purse=None),
 dict(lean=26,hip=(-1,2.2),n=(-8,0,1),f=(6,0,0),N=(-4,6),F=(9.5,6.5),fb=1,fl='f',purse=None),
 dict(lean=4,hip=(-2,.8),n=(-6,0,0),f=(5,0,-1),N=(-5,3),nb=1,F=(8.5,-3),fb=-1,fl='f',purse='f',face='grin'),
 dict(lean=-4,hip=(-1,0),n=(-6,0,0),f=(6.5,0,-1),N=(-5,8),nb=1,F=(10,-5),fb=-1,fl='f',purse='f',face='grin')]
REACH=[dict(lean=14,hip=(-1,.6),n=(-7,0,0),f=(5,0,-1),N=(-4,7),F=(11,-1),fb=1,fl='o',purse=None),GRAB[2]]
MOCK=[dict(lean=-4,hip=(0,.4),n=(-6,0,0),f=(6,0,0),N=(-9,-1),nb=1,purse='n',F=(5,8),fb=1,fl='f',face='back',flip=True,hd=(-.6,0)),
 dict(lean=-6,hip=(0,1),n=(-6,0,0),f=(6,0,0),N=(-9.5,-5),nb=1,purse='n',F=(5,8),fb=1,fl='f',face='back',flip=True,hd=(-.6,0))]
SHOVE=[dict(lean=-14,hip=(-2,1.2),n=(-7,0,0),f=(4,1,-1),N=(4,5),nb=1,F=(4,5),fb=1,nl='f',fl='f',purse='b'),
 dict(lean=24,hip=(2,2),n=(-9,0,1),f=(8,0,0),N=(13,4),nb=-1,F=(13,2.5),fb=-1,nl='o',fl='o',purse='b',face='yell'),
 dict(lean=14,hip=(1,1.2),n=(-7,0,0),f=(7,0,0),N=(11,4),nb=-1,F=(9,1),fb=-1,nl='o',fl='o',purse='b',face='grin')]
HELD=[dict(lean=-6,lift=3,n=(-6,5,1),f=(4,3,1),kn=-1,N=(-9,2),nb=-1,F=(9,1),fb=1,nl='o',fl='o',purse=None,face='fear',air=1,hd=(0,.8)),
 dict(lean=-2,lift=3,n=(-3,3,1),f=(6,6,1),N=(-8,6),nb=-1,F=(9,5),fb=1,nl='o',fl='o',purse=None,face='fear',air=1,hd=(0,.8))]
DOWN=[dict(lean=-90,rot=1,hip=(-2,11),face='dizzy',n=(12,0,2),f=(14,0,2),kn=-1,kf=-1,N=(-6,-3),F=(-4,2),purse=None)]
JUMP=[dict(lean=14,n=(-9,3,1),f=(7,7,0),N=(-9,0),nb=1,F=(8,-2),fb=1,fl='b',air=1),dict(lean=6,n=(-5,2,1),f=(6,3,1),N=(-9,-4),nb=1,F=(8,-5),fb=-1,fl='b',air=1)]
# new: the brake and the turn (he looks where he came from, then goes), and the long fall
TURN=[dict(lean=-16,hip=(-3,1.4),n=(-3,0,0),f=(8,0,-1),N=(-8,2),nb=1,F=(7,1),fb=1,fl='f'),
 dict(lean=-8,hip=(-2,3.2),n=(-6,0,1),f=(6.5,0,0),N=(-6,4),nb=1,F=(5,5),fb=1,fl='f',flip=True,hd=(-.6,0),face='sly')]
FALL=[dict(lean=4,n=(-6,5,1),f=(6,8,1),N=(-9,-5),nb=1,F=(8,-6),fb=-1,fl='b',air=1),dict(lean=2,n=(-7,7,1),f=(5,5,1),N=(-9,-7),nb=1,F=(9,-4),fb=-1,fl='b',air=1)]
LAND=[dict(lean=24,hip=(-1,5),n=(-7,0,1),f=(6,0,0),N=(-8,3),nb=1,F=(6,5),fb=1,fl='f')]
MOVES=dict(run=run(),back=run('back',True),steal=REACH,grab=GRAB,mock=MOCK,shove=SHOVE,held=HELD,jump=JUMP,fall=FALL,land=LAND,turn=TURN,down=DOWN)
def dropped():
    c=new(); purse(c,(GX-1,GY-7)); coin(c,GX+7,GY-2,0); c[GY:]=255; outline(c); return c
memo={}
def man(kind,move,i=0,left=False):
    """picture without the cloth, and where it is sewn on: dict(sew,head,back) as offsets from his feet"""
    k=(kind,move,i,left)
    if k not in memo:
        q=MOVES[move][i]
        if left: LIGHT[0]=-1
        c=T(kind,**q); LIGHT[0]=1; n={a:(b[0]-GX,b[1]-GY) if a!='back' else b for a,b in INFO.items()}
        if left: c=np.roll(c[:,::-1],1-(FW-2*GX),1); n=dict(sew=(-n['sew'][0],n['sew'][1]),head=(-n['head'][0],n['head'][1]),back=-n['back'])
        memo[k]=(c,n)
    return memo[k]
class Actor:
    """plays him: every tick give place, move and picture; the cloth follows by itself. tick() -> (picture with cloth, x, y)"""
    def __init__(s,kind): s.k=kind; s.ch=None; s.last=None
    def tick(s,x,y,move,i=0,left=False,ms=60,draw=True,ground=0):
        c,n=man(s.k,move,i,left); a=(x+n['sew'][0],y+n['sew'][1]); h=(x+n['head'][0],y+n['head'][1]); V=CAPS[s.k]
        if s.ch is None: s.ch=Chain(V,*a,side=n['back']); s.last=(a,h)
        m=max(1,round(ms/1000/DT)); (a0,h0)=s.last
        for j in range(1,m+1):
            u=j/m; g=lambda A,B: A+(B-A)*u
            s.ch.step(g(a0[0],a[0]),g(a0[1],a[1]),n['back'],(g(h0[0],h[0]),g(h0[1],h[1]),5.5+V['wide'][0]*.6),ground)
        s.last=(a,h)
        if not draw: return None
        X,Y=round(x),round(y); return dress(c,ribbon(s.ch,X-GX,Y-GY)),X,Y

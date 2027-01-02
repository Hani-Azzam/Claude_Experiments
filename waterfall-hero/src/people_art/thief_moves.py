"""All moves of the running thief (b1, the old Greek cap) and the shopkeeper. thief(): name -> [pictures, for every picture where the cap's cloth hangs]
Whatever stands still wears the cap flat and soft (crown b1s, cloth rule 'still'): no peak."""
from tween import *; import thief as TH, beggar as BE, keeper as KE
CROWN=TH.CROWN; B=TH.B1
CROWN['b1s']=["............","............","............","...>^^^>....",".>^~~^^^^>..","<>^^^^^^>>>."]
TH.BAND['b1s']=TH.BAND['b1']
TH.CAPS['b1s']=dict(TH.CAPS['b1'],sew=(1.6,3.2),wide=[1.9,2.1,2.1,1.5],links=3,link=2.1,curl=.0,weight=420,wave=120,root=(.95,.22,.5),bend=.05,calm=.5)
S=dict(n=(-5,0,0),f=(5,0,0))
R1F,BOB=TH.R1F,TH.BOB
def step(i,n=8): return math.cos(i/n*2*math.pi)
def walk():
    """strolls, both hands behind his back, whistling"""
    W=[(5,0,-1),(2.5,0,0),(0,0,0),(-2.5,0,0),(-5.5,0,1),(-4,2.5,1),(0,3,0),(3.5,1.5,-1)]
    return [dict(hip=(0,.2+.6*(i%4==1)-.5*(i%4==3)),lean=-5,hd=(0,-.3*(i%4==3)),n=W[i],f=W[(i+4)%8],N=(-5.5,7.5),nb=1,F=(-4,8),fb=1,fl='b',nl='f',purse='b',face='sly',tw=.1*step(i)) for i in range(8)]
def tired():
    """runs heavily, one hand at his side, the head hangs"""
    o=[]
    for i,q in enumerate(TH.run('yell')): q=dict(q); q.update(lean=27,hip=(0,BOB[i%4]*.7+1.6),hd=(.8,1.2+.5*(i%4==1)),n=(q['n'][0]*.8,q['n'][1]*.62,q['n'][2]),f=(q['f'][0]*.8,q['f'][1]*.62,q['f'][2]),F=(2.6,7),fb=1,fl='f',N=(-2+1.5*step(i),8)); o.append(q)
    return o
STAND=D(S,hip=(0,.4),N=(-4,8),nb=1,F=(5,6.5),fb=1,fl='b')
STANDb=D(STAND,hip=(0,1),lean=2,N=(-4,8.5),F=(5,7))
PANT=dict(hip=(-3,2.2),lean=44,n=(-6,0,0),f=(4,0,0),N=(1.5,9.5),nb=-1,F=(3.5,9),fb=-1,fl='b',purse='b',face='yell',hd=(.4,1.4))
PANTb=D(PANT,lean=36,hip=(-3,1.6),hd=(.2,.4))
LAUGH=dict(S,lean=-13,hip=(0,.6),N=(3,7),nb=1,F=(4.5,6.5),fb=1,fl='f',purse='b',face='grin',hd=(-.6,0),n=(-5,0,0),f=(6,0,0))
LAUGHb=D(LAUGH,lean=-4,hip=(0,1.6),hd=(0,1),N=(4,7),face='yell')
COUNT=D(STAND,purse='n',F=(8,3),fb=1,fl='f')
NOSE=D(STAND,lean=-3,F=(8.5,-6.5),fb=-1,fl='o',N=(7.5,-5),nb=-1,nl='o',purse='b',face='grin')
NOSEb=D(NOSE,lean=6,F=(10,-5.5),N=(8.5,-4.5),hip=(1,1))
COWER=dict(hip=(0,3),lean=6,n=(-3.5,0,0),f=(3.5,0,0),kn=-1,kf=-1,N=(-5,-8),nb=1,F=(7,-8),fb=-1,nl='o',fl='o',purse=None,face='fear',hd=(0,.8))
SIT=dict(hip=(-2,15.5),lean=4,n=(6,-7,0),f=(8,-7,0),N=(-4,7),nb=1,F=(5,7),fb=1,fl='b',purse='b',face='grin',air=1)
ROPE=dict(S,lean=-4,hip=(0,0),N=(4,-11),nb=1,F=(6,-10),fb=-1,nl='f',fl='f',purse='b',face='sly')
ROPEb=dict(S,lean=-16,hip=(-4,3.4),n=(-7,0,0),f=(6,0,-1),N=(7,1),nb=1,F=(9,2),fb=1,nl='f',fl='f',purse='b',face='yell')
TRIP=[dict(lean=34,hip=(0,1),n=(-10,4,1),f=(5,0,0),N=(8,-4),nb=-1,F=(10,-2),fb=-1,nl='o',fl='o',purse='b',face='fear'),
 dict(lean=52,hip=(0,4),n=(-11,5,1),f=(-4,1,1),N=(9,3),nb=-1,F=(11,3),fb=-1,nl='o',fl='o',purse='b',face='fear'),
 dict(lean=84,hip=(-3,11),n=(-13,2,1),f=(-11,0,1),N=(7,1),nb=-1,F=(9,0),fb=-1,nl='o',fl='o',purse=None,face='yell',hd=(1.5,2))]
LIEF=dict(lean=86,hip=(-4,12),n=(-14,0,1),f=(-12,0,1),N=(5,1),nb=-1,F=(7,0),fb=-1,purse=None,face='dizzy',hd=(1.5,2.4))
UP=dict(lean=50,hip=(-3,6),n=(-8,0,1),f=(3,0,0),N=(4,8),nb=1,F=(5,8),fb=1,fl='b',purse='b',face='yell',hd=(.6,1))
DOWN=TH.DOWN[0]; G=TH.GRAB
def hide(t):
    """squats under a grey cloak; the tip of the cap and the purse show"""
    c=new(); b=[0,.5,1,.5][t%4]; x,y=GX,GY
    l=cloth([('e',x-2,y-8+b*.3,8.6,9,0),('e',x+5,y-4.6,7.6,5.4,1),('e',x-5,y-3.4,7.4,4.2,.5),(x-2,y-12+b*.3,6.2,x+1,y-15+b,4.6,1)],'gry'); l[GY:]=255
    for i in range(x-16,x+16):
        if (i*7)%5<2 and l[GY-1,i]!=255: l[GY-1,i]=255
    shade(l,(abs((X_-x+4)*.9+(Y_-y+9)*.55)<.6)&(Y_>y-12)); over(c,l,P,'line')
    hy=y-18+b; h=cloth([('e',x+1,hy,6.2,5.8,0),(x-3,hy-2,4,x-5,hy+.5,1.6,-1),('e',x+1,hy+5,5.5,3,-.5)],'gry'); over(c,h,P,'line')
    over(c,cloth([('e',x+.5,hy-4.4,4.2,2.2,0),(x-2,hy-4.8,2.0,x-5.6,hy-2.4,1.5,1)],'cap'),P,'line')
    o=new(); o[((X_-x-3.6)/3.7)**2+((Y_-hy-1)/3.6)**2<1]=OUT; over(c,o); ix,iy=int(x+3),int(round(hy)); e=t%4!=3
    for d in (0,3): c[iy+1,ix+d]=P('wht',1) if e else P('ska',1); c[iy+1,ix+d-1]=P('wht',0) if e else P('ska',1)
    c[iy+3,ix+1]=c[iy+3,ix+2]=P('ska',1); TH.purse(c,(x+9,y-7)); c[GY:]=255; outline(c); return c
def coinat(k,y):
    def f(c,k_=None): coin(c,int(k[0]),int(y),0)
    return f
STILL={'stand','walk','pant','laugh','count','nose','mock','cower','sit','rope','hide','steal','held','down','lie','shove'}
def moves():
    w=lambda *k: way(B,*k); H=TH.HELD; M=TH.MOCK; J=TH.JUMP; Fa=TH.FALL; Sh=TH.SHOVE
    M=[dict(q,wind=0) for q in M]
    run0=TH.run()
    return dict(run=(run0,60),back=(TH.run('back',True),60),tired=(tired(),80),walk=(walk(),100),
     stand=(wave(B,STAND,STANDb,8),150),pant=(wave(B,PANT,PANTb,6),90),laugh=(wave(B,LAUGH,LAUGHb,6),70),
     count=([mix(B,COUNT,D(COUNT,F=(8,-1)),u) for u in (0,.4,1,.5,0,0,0,.1)],70),nose=(wave(B,NOSE,NOSEb,6),80),
     mock=(wave(B,M[0],M[1],6),90),cower=([mix(B,COWER,D(COWER,hip=(.7*(-1)**i,3.5),hd=(.4*(-1)**i,.8),n=(-3.5,0,0)),1) for i in range(4)],50),
     sit=([D(SIT,n=(6+2.5*math.sin(i/8*6.283),-7+.6*math.cos(i/8*6.283),0),f=(8-2.5*math.sin(i/8*6.283),-7-.6*math.cos(i/8*6.283),0),hip=(-2,15.5+.4*(i>3))) for i in range(8)],110),
     rope=(w(ROPE,[0,.5,1],ROPEb,[.4,.8,1],ROPEb),90),
     steal=(w(STAND,[.4],TH.REACH[0],[0,.1,.5,1],G[2],[.5,1],G[3]),90),grab=(w(G[0],[0,.5,1],G[1],[.35,.75,1],G[2],[.6,1],G[3]),90),
     shove=(w(run0[2],[.5],Sh[0],[0,.5,1],Sh[1],[.15,1],Sh[2],[.6,1],Sh[2]),60),
     held=([mix(B,H[0],H[1],.5-.5*math.cos(i/6*6.283)) for i in range(6)],80),
     jump=(w(run0[2],[.6],J[0],[0,.5,1],J[1]),70),fall=(wave(B,Fa[0],Fa[1],4),70),land=(w(Fa[0],[.7],TH.LAND[0],[0,.5],run0[1]),60),
     turn=(w(TH.TURN[0],[0,.5,1],TH.TURN[1]),60),trip=(w(run0[0],[.4],TRIP[0],[0,.5,1],TRIP[1],[.5,1],TRIP[2]),60),
     lie=([LIEF,D(LIEF,hd=(1.5,2)),D(LIEF,hd=(1.8,1.6)),D(LIEF,hd=(1.5,2))],160),up=(w(LIEF,[.3,.65,1],UP,[.5],run0[1]),80),
     down=([DOWN,D(DOWN,N=(-6,-3.6)),D(DOWN,N=(-6,-4.2),n=(12,.7,2)),D(DOWN,N=(-6,-3.6))],160))
def thief():
    out={}; seen={}
    for m,(qs,ms) in moves().items():
        kind='b1s' if m in STILL else 'b1'; fr=[]; sew=[]
        for i,q in enumerate(qs):
            q=dict(q); TH.INFO.clear(); a,b=both(lambda **z: TH.T(kind,**z),q); I=TH.INFO
            if m=='count':                                        # the coin flies up out of his hand
                h=[0,0,6,12,15,12,6,1][i]; 
                for c in (a,b): coin(c,GX+10,GY-23-h,i)
            sew.append([round(float(I['sew'][0]-GX),2),round(float(I['sew'][1]-GY),2),round(float(I['head'][0]-GX),2),round(float(I['head'][1]-GY),2),I['back']]); fr.append((a,b))
        out['thief_b_'+m]=dict(fr=fr,ms=ms,sew=sew)
    a=[both(lambda t: hide(t),dict(t=i)) for i in range(4)]; out['thief_b_hide']=dict(fr=a,ms=260)
    p=new(); TH.purse(p,(GX-1,GY-7)); p[GY:]=255; outline(p); out['purse']=dict(fr=[(p,None)],ms=100)
    cs=[]
    for t in (0,1,2,1): c=new(); coin(c,GX,GY-2,t); cs.append((c,None))
    out['coin']=dict(fr=cs,ms=70,loop=1)
    return out
def rule(k): V=TH.CAPS[k]; c={a:b for a,b in V.items() if a not in('name','red','sew')}; c['head']=round(5.5+V['wide'][0]*.6,3) if k=='b1' else 6.4; return c
def keeper():
    K,Bk=KE.K,KE.B; w=lambda *k: way(Bk,*k); s=KE.S; cryless=lambda q: {k:v for k,v in q.items() if k!='fx'}
    idle=D(s,N=(-4,8),nb=1,F=(5,7),fb=1,fl='f'); G=KE.GASP; UPA=D(s,lean=-4,hip=(0,-.5),N=(-7,-8),nb=1,nl='o',F=(8,-9),fb=-1,fl='o',face='shout',hd=(0,-1))
    sh=[cryless(q) for q in KE.SHOUT]; wp=KE.WEEP[0]
    M=dict(stand=(wave(Bk,idle,D(idle,hip=(0,.6),N=(-4,8.5)),6),180),sell=(wave(Bk,KE.SELL[0],KE.SELL[1],6),150),proud=(wave(Bk,KE.PROUD[0],KE.PROUD[1],6),150),
     gasp=(w(idle,[.5],G,[0,1],D(G,hip=(-1,.8),N=(-8,-6),F=(9,-6))),90),shout=(w(G,[.5],UPA,[0,.5,1,.6],D(UPA,lean=8,N=(-6,-10),F=(9,-11),hip=(1,.6))),90),
     fish=(wave(Bk,sh[0],sh[1],6),70),weep=(wave(Bk,wp,D(wp,hip=(0,1),lean=8,N=(4,1)),6),130))
    out={}
    for m,(qs,ms) in M.items(): out['keeper_'+m]=dict(fr=[both(K,q) for q in qs],ms=ms)
    for n,co in (('keeper_stall',1),('keeper_stall_robbed',0)): c=new(); KE.stall(c,GX-27,co); outline(c); out[n]=dict(fr=[(c,None)],ms=100)
    return out

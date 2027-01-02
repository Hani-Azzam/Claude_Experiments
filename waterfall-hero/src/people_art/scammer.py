"""The fire pot scammer, round two: the tall pedlar of design 1 (robe, wool cloth over one shoulder, moustache), who juggles three burning pots and throws out of the juggle.
His pointed felt cap is the one of design 1. Robe a = dark blue, b = dark green: the same four places of the colour table (GREEN swaps them)."""
from body import *
D=lambda *a,**k: {**{q:w for d in a for q,w in d.items()},**k}
GREEN=P.table(); GREEN[P('rob',0):P('rob',0)+4]=[rgb(h) for h in '#06201c #0d3f30 #186040 #459a5a'.split()]
LIE=dict(lean=-90,rot=1,N=(-6,-3),F=(-4,2),n=(10,0,2),f=(12,0,2),kn=-1,kf=-1)
B1=dict(hip=16.4,torso=9,sw=3.9,hw=1.4,thigh=7.5,shin=7.6,up=5.8,fore=6.2,leg=(2.1,1.6,1.1),arm=(1.7,1.4,1.2),nk=2.4)
HAT=["....EE......",
     "...eEEe.....",
     "..eeEEee....",
     ".NeeEEeeN...",
     ".NeeeEeeeN..",
     "NNeeeeeeeeN.",
     ".nNNeeeNNnn."]
BARE=["....HHHH....","..hHjjHHHh..",".hHHHHHHHHh."]
F1=dict(
 smug=["hHh3225222..",
       "HjH345k5k5..",
       ".4H345k5k55.",
       "..345455555.",
       "..H4HHHHhH.H",
       ".hH344mm5hh.",
       "....3hHh....",
       ".....hH....."],
 grin=["hHh3452222..",
       "HjH345k5k5..",
       ".4H345k5k55.",
       "..345455555.",
       "..H4HHHHhH.H",
       ".hH3mttm5hh.",
       "....3hHh....",
       ".....hH....."],
 throw=["hHh3424522..",
       "HjH342k2k5..",
       ".4H345k5k55.",
       "..345455555.",
       "..HHHHHHHHHH",
       ".hH3mmmm5.h.",
       "....3hHh....",
       ".....hH....."],
 ouch=["hHh3245522..",
       "HjH3k4k4k5..",
       ".4H34k5k555.",
       "..345455555.",
       ".HHHHHHhHHHH",
       "H..3mmmm5..H",
       "....3hHh....",
       ".....hH....."],
 dizzy=["hHh34h4hhh..",
       "HjHk4k4k4k..",
       ".4H3k555k55.",
       "..3k5k4k4k45",
       "..H4HHHHhH..",
       ".hH344mm5hh.",
       "....3hHh....",
       ".....hH....."])

def hat(c,x,y,rot=0,flip=False):
    """x,y: the middle of the brim's underside"""
    a=relight(figure_rows(HAT,'ska',flip)); a=np.rot90(a,rot); l=paste(new(),a,x-a.shape[1]/2+.5,y-a.shape[0]+1 if rot%2==0 else y-a.shape[0]/2); over(c,l,P,'line')
def bag(c,x,y,n=2):
    """a sling bag at the hip, the necks of spare pots look out"""
    for a in (-1.5,2)[:n]: over(c,paste(new(),figure_rows(["oQo","OQo","OQo"],'ska'),x+a-1,y-5),P,'line')
    over(c,paste(new(),relight(figure_rows([".iIIIi.","IJJJIIi","IJJIIIi","iIIIIi.",".iiii.."],'ska')),x-3,y-2),P,'line')
def smoke(c,x,y,t):
    a=[["..Z.",".Zz.","..z.",".z.."],[".Z..","..Z.",".zz.","..z."],["...Z","..Z.","..z.",".z.."]][t%3]; paste(c,figure_rows(a,'ska'),int(x)-2,int(y)-4)
def C(**p):
    q=dict(DEF,pn=None,pf=None,pots=(),ft=0,st=None,face='smug',fx=None,cap=1,sway=0.,bg=2,hat=None,sm=None); bad=set(p)-set(q); assert not bad,bad; q.update(p); c=new(); k=solve(B1,q); hx,hy=k['hip']; cx,cy=k['ch']; nx,ny=k['nk']; hdx,hdy=nx+q['hd'][0],ny+q['hd'][1]; L=LIGHT[0]; lie=abs(q['lean'])>60
    def ar(s,far):
        v=q['p'+s]; v is not None and pot(c,k[s+'w'][0],k[s+'w'][1]-4,1,q['ft']+v); arm(c,B1,k,s,'ska',far,'rob',slen=.95,wide=1.1)
    if q['fl']=='b': ar('f',True)
    if q['nl']=='b': ar('n',False)
    leg(c,B1,k,'f','ska',True); leg(c,B1,k,'n','ska',False)
    if not lie:                                             # the long robe: from the shoulders down to the ankles
        a0,a1=sorted((k['an'][0],k['af'][0])); yb=min(GY-6.5,max(k['an'][1],k['af'][1])-4)
        def tone(p,v):
            pl=p if L>0 else 1-p
            if v>.90: return P('saf',2 if pl<.55 else 1)
            g=(p*4.2+.15+v*.25)%1; t=1+(pl<.62)+(pl<.24)-(1 if g>.74 else 0)-(1 if pl>.84 else 0); return P('rob',max(0,t))
        over(c,cloth([(hx,hy,2.6,k['kf'][0],k['kf'][1],2.6,0),(hx,hy,2.6,k['kn'][0],k['kn'][1],2.6,0)],'rob',-.3),P,'line')
        l=sheet([(hx-3.0,hy-3),(hx+3.4,hy-3)],[(a0-2.6-q['flare']*2+q['sway'],yb-q['flare']),((a0+a1)/2+q['sway'],yb+1),(a1+2.8+q['sway'],yb)],tone,n=90); over(c,l,P,'line')
    else:
        l=cloth([(hx,hy,3.6,k['kn'][0],k['kn'][1],3,0),(hx,hy,3.6,k['kf'][0],k['kf'][1],3,0),(k['kn'][0],k['kn'][1],3,k['kn'][0]+1,k['kn'][1],2.9,.1),(k['kf'][0],k['kf'][1],3,k['kf'][0]+1,k['kf'][1],2.9,.1)],'rob'); over(c,l,P,'line')
    l=cloth([('e',cx,cy+.8,4.2,3.5,1,0),(cx,cy+2,3.3,hx,hy-1,2.9,.5)],'rob',-.12); shade(l,(np.floor(k['V']*1.1+k['U']*.3+20)%3==0)&(k['U']<6)); reramp(l,(k['U']>7)&(abs(k['V']-1.5)<(k['U']-6.6)*.5),'rob','ska'); m=abs(k['V']-(k['U']-5)*.6+.5)<.9; reramp(l,m,'rob','saf'); over(c,l,P,'line')
    belt(c,k,.4,3.4,3.6,'cly',1)
    if not lie:                                             # the himation: a wool cloth over the near shoulder, round the hip, its end hangs down in front
        sx,sy=k['sn']; L2=new()
        over(L2,sheet([(sx-1.6,sy-2.2),(sx+2.2,sy-2.6)],[(hx+1.8,hy+1.0),(hx+4.8,hy-.8)],lambda p,v:P('snd',3 if p<.35 else 2 if p<.75 else 1),n=70))
        over(L2,sheet([(hx-4.0,hy-1.6),(hx+4.8,hy-1.0)],[(hx-4.8+q['sway']*.5,hy+2.6),(hx+.5,hy+4.0),(hx+4.6+q['sway']*.5,hy+1.6)],lambda p,v:P('cly',2 if p<.5 else 1) if v>.78 else P('snd',max(1,(3 if (p*3+v*.9)%1<.35 else 2)-(p>.72))),n=90),P,'line'); over(c,L2,P,'line')
        if q['bg']: bag(c,hx-5.2+q['sway']*.4,hy+3.2,q['bg'])
    head(c,BARE+F1[q['face']],hdx+.5,hdy+1,'ska',q['flip'],q['rot'])
    if q['cap'] and not lie: hat(c,hdx+.9,hdy-7.0)
    if q['hat']: hat(c,GX+q['hat'][0],GY+q['hat'][1],q['hat'][2])
    if q['fl']=='f': ar('f',True)
    if q['nl']=='f': ar('n',False)
    for i,(a,b) in enumerate(q['pots']): pot(c,GX+a,GY+b,1,q['ft']+i)
    if not q['air']: c[GY:]=255
    outline(c)
    if q['sm'] is not None: smoke(c,hdx+1,hdy-14,q['sm'])
    if q['st'] is not None: stars(c,int(hdx-5),int(hdy-9 if q['rot'] else hdy-18),q['st'])
    if q['fx']: q['fx'](c,k)
    return c
Ca=lambda **q: C(**q)
Ca.__name__='Ca'
S=dict(n=(-4,0,0),f=(4,0,0))
def jug(i,n=12,lean=0.,face=None):
    """three pots on one round, a third of it apart; the hands take and throw. They fly in an arc from the far hand over the hat to the near hand, and go back low from hand to hand"""
    o=[]; N=F=None
    for j in range(3):
        u=(i/n+j/3)%1
        if u<.66: v=u/.66; x=14-28*v; y=-24-44*4*v*(1-v)
        else: v=(u-.66)/.34; x=-14+28*v; y=-24+6*math.sin(v*math.pi)
        o.append((round(x),round(y)))
        if u>=.66 or u<.08:
            if u>=.83 or u<.08: F=(min(14,x),-y-5)
            else: N=(max(-14,x),-y-5)
    w=math.sin(i/n*6*math.pi); return D(S,hip=(0,.4+.4*w),lean=lean,NA=N or (-13,18),nb=1,nl='f',FA=F or (13,18),fb=-1,fl='f',pots=o,face=face or ('grin' if i%12<6 else 'smug'),ft=i,sway=.5*w)
JUG=[jug(i) for i in range(12)]
# out of the juggle: one pot stays in the throwing hand behind his ear, one in the other hand, the third is still in the air
WIND=[D(S,lean=-8,hip=(-2,.6),N=(-7,0),nb=1,pn=1,F=(10,3),fb=-1,fl='f',pf=2,pots=((3,-64),),ft=1,face='throw',n=(-6,0,0),f=(5,0,0),sway=-1),
 D(S,lean=-17,hip=(-3,1.2),N=(-9,-5),nb=1,pn=1,F=(10,2),fb=-1,fl='f',pf=2,pots=((5,-58),),ft=2,face='throw',n=(-6,0,0),f=(5,3,-1),sway=-1.5)]
LOOSE=[D(S,lean=15,hip=(2,1),N=(12,-2),nb=-1,nl='f',F=(7,6),fb=-1,fl='b',pf=2,ft=3,face='throw',n=(-7,0,1),f=(6,0,0),sway=1,flare=.6,pots=((-6,-54),)),
 D(S,lean=15,hip=(3,1.6),N=(11,6),nb=-1,hd=(1,-1),F=(-9,2),fb=1,fl='b',pf=2,ft=0,face='throw',n=(-7,0,1),f=(7,0,0),sway=1,flare=.6)]
TAKE=D(S,lean=-2,hip=(0,.4),N=(-3,8),nb=1,F=(8,0),fb=-1,fl='f',pf=1,ft=1,face='smug',bg=1,pots=((3,-58),))          # a new pot out of the bag
HURT=D(S,lean=-20,hip=(-3,.6),N=(-8,-3),nb=1,F=(7,-6),fb=-1,fl='f',n=(-5,0,0),f=(5,2,-1),face='ouch',cap=0,hat=(-3,-52,0),pots=((-15,-50),(14,-54),(18,-34)),ft=1,sway=-1)
FLY=dict(lean=-66,rot=1,hip=(-4,4),lift=3,n=(14,10,2),f=(15,14,2),N=(-2,-7),F=(5,-6),face='ouch',air=1,cap=0,hat=(-16,-46,1))
LIE1=D(LIE,hip=(-3,13),face='dizzy',n=(13,0,2),f=(15,0,2),cap=0,hat=(28,-1,0))
STAND=D(S,N=(-4,10),nb=1,nl='f',F=(6,9),fb=1,fl='b')
# ---- what the pot does -------------------------------------------------------------------------------------------------------------------
def turning(c,x,y,t,vx=1,vy=0):
    """the pot in flight, a quarter turn a picture; its flame streams behind: vx,vy = where it flies to"""
    d=math.hypot(vx,vy) or 1; ux,uy=vx/d,vy/d
    for i,(k,r) in enumerate(((11,1),(9,1),(7,2),(5,2.4),(3,2.6))):
        for dx in range(-3,4):
            for dy in range(-3,4):
                if dx*dx+dy*dy<=r*r+.3: X=int(round(x-ux*k-uy*math.sin(t*2+i)*1.2))+dx; Y=int(round(y-uy*k+ux*math.sin(t*2+i)*1.2))+dy; c[Y,X]=P('fir',min(3,i-1+(dx*dx+dy*dy<1)) if i else 0)
    a=figure_rows(["..oQo..","..OQo..",".QQOOo.","QDQOOOo","QQyySyo","OQOOOo.",".oOOo.."],'ska'); a=np.rot90(a,-t); r=paste(new(),a,x-3,y-3); over(c,r,P,'out')
def fire(c,x,y,w,h,t):
    """tongues of fire on the ground, w wide, h high"""
    for i in range(-w,w+1):
        e=(1-abs(i/(w+.5))**2)**.5; n=.55+.25*math.sin(i*1.7+t*2.3)+.2*math.sin(i*.8-t*1.9); H=h*e*n
        for j in range(int(H+.5)):
            f=(j+.5)/H; v=3 if f<.28 and e>.55 else 2 if f<.55 and e>.35 else 1 if f<.82 else 0
            c[y-1-j,x+i]=P('fir',v)
    for k in range(3):
        a=(t*3+k*5)%11; X=x+int(round(math.sin(k*2.1+t*.7)*w*.6)); Y=int(y-int(h*.7)-a)
        if a<8: c[Y,X]=P('fir',2 if a<4 else 0)
BUR=[(5,7),(9,17),(9,14),(8,12),(8,13),(7,11),(6,9),(5,6),(3,4)]
def burst(c,x,y,t):
    """bursts on the ground: flash, a tongue of fire, small flames that burn for a moment, smoke"""
    if t<len(BUR): fire(c,x,y,*BUR[t],t)
    if t==0: hitstar(c,x,y-5,8)
    S=[[(-5,-5),(5,-6),(0,-9),(-8,-2),(8,-3)],[(-9,-9),(9,-10),(-2,-17),(-13,-4),(13,-5)],[(-12,-8),(13,-9),(-3,-20),(-16,-2),(17,-3)]]
    for a,b in S[t] if t<3 else [(-14,-1),(15,-1),(-19,-1),(19,-1)]:
        for i,j,z in ((0,0,2),(1,0,1),(0,-1,1)): c[y+b+j,x+a+i]=P('cly',z)
    if t>=len(BUR)-2:
        for k in range(3): c[y-6-2*t%7-k*3,x-3+k*3]=P('gry',2)

"""The beggar who is none. 1 = the bundle: a hooded grey cloak, two eyes that follow you; under it a cut-purse in green with a crooked knife.
2 = the old man: straw hat, a white beard on a string, a stick; the beard comes off and the stick is a sheath."""
from body import *
D=lambda *a,**k: {**{q:w for d in a for q,w in d.items()},**k}
LIE=dict(lean=-90,rot=1,n=(13,0,2),f=(14,1,2),kn=-1,kf=-1,N=(-4,-4),F=(4,-3))
# ---- 1 ----------------------------------------------------------------------------------------------------------------------------------
B1=dict(hip=13,torso=8,sw=4.6,hw=1.8,thigh=6.4,shin=6.6,up=5.2,fore=5.4,leg=(2.5,1.8,1.2),arm=(1.9,1.5,1.25),nk=1.8)
SKULL=["..j.H.H.....",
       "j.HHjHHh....",
       "HjHHHhh4555.",
       ".HhHh4455555"]
F1=dict(
 mean=["hHh322222...",
       "43145k5k5...",
       ".3344k5k555.",
       "..3444554545",
       "..322Mtkt5..",
       "...222244..."],
 stab=["hHh335533...",
       "43345k5k5...",
       ".3344k5k555.",
       "..3444554545",
       "..34mttttm..",
       "...3mmmm4..."],
 ouch=["hHh25552....",
       "4334k5k45...",
       ".33445k5k55.",
       "..3444554545",
       "..3444mm5...",
       "...34mmm4..."],
 dizzy=["hHh555555...",
       "433k5k5k5k..",
       ".3344k555k5.",
       "..34k4k5k4k5",
       "..34444455..",
       "...344mm4..."])
def S1(eye=0,glint_=0,bowl=0,peek=0,coin_=None,breath=0,hand_=0):
    """he sits: eye -1 shut, 0 down, 1 ahead at you, 2 up at you; peek: the hood lifts; glint_: the knife under the hem; hand_: it goes back to the knife"""
    c=new(); b=breath; x,y=GX,GY
    l=cloth([('e',x-2,y-8+b*.3,8.6,9,0),('e',x+5,y-4.6,7.6,5.4,1),('e',x-5,y-3.4,7.4,4.2,.5),(x-2,y-12+b*.3,6.2,x+1,y-15+b,4.6,1)],'gry'); l[GY:]=255
    for i in range(x-16,x+16):                              # the worn hem
        if (i*7)%5<2 and l[GY-1,i]!=255: l[GY-1,i]=255
    shade(l,(abs((X_-x+4)*.9+(Y_-y+9)*.55)<.6)&(Y_>y-12)); shade(l,(abs((X_-x-3)*.5-(Y_-y+7)*.9)<.55)&(X_>x-3)); over(c,l,P,'line')
    for px,py,w,h,r in ((x-8,y-8,5,4,'snd'),(x+5,y-5,4,4,'cly')):
        s=new(); s[py:py+h,px:px+w]=P(r,1); s[py:py+h-1,px:px+w-1]=P(r,2)
        for i in range(0,w,2): s[py-1,px+i]=P('snd',3); s[py+h,px+i]=P('snd',3)
        over(c,s)
    hy=y-18+b-peek*.6; h=cloth([('e',x+1,hy,6.2,5.8,0),(x-3,hy-2,4,x-6,hy+.5,1.6,-1),('e',x+1,hy+5,5.5,3,-.5)],'gry'); over(c,h,P,'line')
    o=new(); m=((X_-x-3.6)/3.7)**2+((Y_-hy-1)/3.9)**2<1; o[m]=OUT; over(c,o)
    ix=int(x+3); iy=int(round(hy)); s='ska'
    c[iy+2,ix+3]=c[iy+2,ix+4]=P(s,2); c[iy+3,ix+3]=P(s,2); c[iy+3,ix+1]=c[iy+3,ix+2]=P(s,1); c[iy+3,ix]=P(s,1)
    if eye>=0:
        for d in (0,2+(eye>0)): 
            if eye==0: c[iy+1,ix+d]=P(s,1)
            else: c[iy+(1 if eye==1 else 0),ix+d]=P('wht',1); c[iy+(1 if eye==1 else 0),ix+d-1]=P('wht',0)
    else: c[iy+1,ix]=c[iy+1,ix+2]=P(s,1)
    w=(x+12,y-7-bowl+b*.5); over(c,cloth([(x+5,y-9+b*.5,3,w[0]-2,w[1]+.5,2.1,0)],'gry'),P,'line')
    bw=paste(new(),figure_rows(["oOOQQOo","ioOOOoi",".iooi.."],s),int(w[0])-2,int(round(w[1]))-2); over(c,bw,P,'line'); hand(c,(w[0]-.5,w[1]+1.4),s,r=1.5)
    if coin_ is not None: coin(c,x+13,int(w[1])-4-coin_[0],coin_[1])
    if hand_: hand(c,(x-11,y-4),s,r=1.6)
    if glint_:
        for i in range(5 if glint_>1 else 3): c[y-3+(i>2),x-13-i]=P('stl',2 if i%2==0 else 1); c[y-2+(i>2),x-13-i]=P('stl',0)
    outline(c)
    if glint_>1: glint(c,x-15,y-3,3)
    return c
def cloak(c,x,y,t,fl=1):
    """the cloak that flies off: a sheet of worn cloth, t 0..3"""
    sh=[([(-8,-9),(0,-13),(9,-9)],[(-11,9),(0,5),(10,10)]),([(-12,-8),(-2,-10),(7,-3)],[(-16,4),(-5,8),(5,8)]),([(-12,-3),(-3,-7),(8,-4)],[(-13,5),(-2,2),(9,6)]),([(-11,-2),(-1,-4),(10,-1)],[(-13,2),(0,0),(12,3)])][t]
    def tone(p,v): k=math.sin(p*9+v*3+t); z=2+(k>.55)-(k<-.35)-(v>.85); return P('snd',2) if .2<p<.36 and .35<v<.62 else P('gry',max(0,z))
    over(c,sheet([(x+a*fl,y+b) for a,b in sh[0]],[(x+a*fl,y+b) for a,b in sh[1]],tone,n=80),P,'out')
def P1(**p):
    q=dict(DEF,da=None,sl='f',cl=None,st=None,tailp=None,face='mean',fx=None); bad=set(p)-set(q); assert not bad,bad; q.update(p); c=new(); k=solve(B1,q); hx,hy=k['hip']; cx,cy=k['ch']; nx,ny=k['nk']; hdx,hdy=nx+q['hd'][0],ny+q['hd'][1]
    if q['cl']and q['cl'][3]=='b': cloak(c,GX+q['cl'][0],GY+q['cl'][1],q['cl'][2])
    dg=lambda: q['da'] is not None and dagger(c,k['nw'],q['da'],True,14)
    if q['fl']=='b': arm(c,B1,k,'f','ska',True,'nig',slen=.3,band='snd')
    if q['nl']=='b': dg(); arm(c,B1,k,'n','ska',False,'nig',slen=.3,band='snd')
    leg(c,B1,k,'f','ska',True,'sandal'); leg(c,B1,k,'n','ska',False,'sandal')
    l=cloth([('e',cx,cy+.8,4.8,3.8,1,0),(cx,cy+2,3.8,hx,hy-1,3.1,.5)],'nig'); shade(l,(np.floor(k['V']*1.1+k['U']*.3+20)%3==0)&(k['U']<6))
    over(c,l,P,'line')
    kilt(c,B1,k,'nig',.6,3.4,'cly',extra=(.2,.3)); belt(c,k,.4,3.4,3.5,'cly',2)
    T=q['tailp'] or ([(-4,0),(-7,2)] if q['rot']==0 else [(-3,-1),(-5,2)]); base=(hdx-3,hdy) if q['rot']==0 else (hdx-1,hdy); [tail(c,[base]+[(base[0]+a*(1.75-.35*d),base[1]+b*1.2+1+d*2.6) for a,b in T],1.9,1.5,'cly',bias=-.2*d) for d in (1,0)]; tl=lambda: over(c,cloth([(hdx-2.5,hdy+.5,1.3,hdx+2.5,hdy+1.2,1.3,2)],'red') if 0 else flesh(P,'cly',[(hdx-2.5,hdy+.5,1.3,hdx+2.5,hdy+1.2,1.3,2)],(-.1,.5),base=0),P,'line') if q['rot']==0 else None
    head(c,SKULL+F1[q['face']],hdx+.5,hdy,'ska',q['flip'],q['rot']); tl()
    if q['fl']=='f': arm(c,B1,k,'f','ska',True,'nig',slen=.3,band='snd')
    if q['nl']=='f': dg(); arm(c,B1,k,'n','ska',False,'nig',slen=.3,band='snd')
    if q['cl'] and q['cl'][3]=='f': cloak(c,GX+q['cl'][0],GY+q['cl'][1],q['cl'][2])
    if not q['air']: c[GY:]=255
    outline(c)
    if q['st'] is not None: stars(c,int(hdx-4),int(hdy-8 if q['rot'] else hdy-13),q['st'])
    if q['fx']: q['fx'](c,k)
    return c
ST1=dict(lean=24,hip=(-2,3),n=(-7,0,0),f=(7,0,0),N=(9.5,4),nb=1,da=32,F=(-4,6),fb=1,fl='b')
SIT1=[dict(eye=0),dict(eye=0,breath=1),dict(eye=1,breath=1),dict(eye=1),dict(eye=2,glint_=1,hand_=1),dict(eye=2,glint_=2,hand_=1,peek=1)]
OPEN1=[dict(hip=(0,5),lean=10,n=(-6,0,0),f=(6,0,0),N=(2,-7),nb=1,F=(6,-7),fb=-1,cl=(0,-16,0,'f'),face='mean'),
 dict(hip=(0,-.5),lean=-4,n=(-5,0,0),f=(5,0,0),N=(-5,-8),nb=1,da=110,F=(7,-6),fb=-1,cl=(-14,-30,1,'b'),tailp=[(-3,2),(-4,5)]),
 dict(hip=(-1,1),lean=8,n=(-6,0,0),f=(6,0,0),N=(-7,0),nb=1,da=130,F=(8,0),fb=1,cl=(-24,-28,2,'b')),
 D(ST1,cl=(-30,-3,3,'b'))]
GO1=[ST1,D(ST1,hip=(-2,3.7),N=(9.5,3.4),da=24,tailp=[(-4,1),(-6,4)])]
WIND1=D(ST1,hip=(-4,3),lean=8,N=(-8,2),nb=1,da=10,F=(8,0),n=(-7,0,0),f=(4,0,0),tailp=[(-4,1),(-6,4)])
STAB1=D(ST1,hip=(5,3.2),lean=30,N=(13,1),nb=-1,nl='f',da=0,F=(-6,4),n=(-10,0,1),f=(11,0,0),face='stab',tailp=[(-4,-1),(-8,0)])
HURT1=dict(lean=-22,hip=(-3,1),n=(-5,0,0),f=(6,3,-1),N=(-8,-2),nb=1,da=130,F=(6,-5),fb=-1,fl='f',face='ouch',hd=(-.5,.5),tailp=[(0,-3),(3,-5)])
FLY1=dict(lean=-66,rot=1,hd=(0,0),hip=(-4,3),lift=5,n=(12,10,2),f=(13,13,2),N=(-2,-7),F=(5,-6),face='ouch',air=1,tailp=[(-3,-1),(-6,-2)])
LIE1=D(LIE,hip=(-2,9.6),face='dizzy',N=(-6,-3),F=(-4,2),n=(10,0,2),f=(12,0,2))
# ---- 2 ----------------------------------------------------------------------------------------------------------------------------------
B2=dict(hip=12.6,torso=8.2,sw=5.2,hw=2.0,thigh=6.2,shin=6.4,up=5.2,fore=5.2,leg=(2.7,2.0,1.35),arm=(2.15,1.7,1.35),nk=1.8)
HAIR=["...Hj.jH.j..",
      "..jHhjHhjHj.",
      ".HhjHHjhHHjH",
      "hHjHhHHjHhHh"]
F2=dict(
 mean=["hHhHh4h4hh..",
       "hHh3wk4wk4..",
       ".433wk5wk55.",
       "..344555545.",
       "..34hHHHHh..",
       "...h34445h..",
       "....3hH5...."],
 stab=["hHhH4h4hhh..",
       "hHh3hk4kh4..",
       ".433wk5wk55.",
       "..344555545.",
       "..3hHttthH..",
       "...h3mmm5...",
       "....3hH5...."],
 ouch=["hHhHh444hh..",
       "hHh3k4k4k4..",
       ".4334k5k555.",
       "..344555545.",
       "..34hHHHHh..",
       "...h3mmm5...",
       "....3hH5...."],
 dizzy=["hHhHh444hh..",
       "hHhk4k4k4k..",
       ".4334k555k5.",
       "..34k5k4k4k.",
       "..34hHHHHh..",
       "...h3mm45...",
       "....3hH5...."])
def hat(c,x,y,tilt=0,big=1):
    """straw hat, wide brim"""
    r=["......EEee......","....EEeeeeNN....","....EeeeeNNn....","....iIIJJIIi....",".EEEEeeeeeeeNNn.","EEeeEeeeNeeNeNNn",".nnNNNNNNNNNnnn."]
    a=relight(figure_rows(r,'ska'))
    if tilt: a=np.stack([np.roll(a[:,i],0) for i in range(a.shape[1])],1)
    l=new(); h,w=a.shape
    for i in range(w):
        d=int(round((i-w/2)*tilt*.22))
        for j in range(h):
            if a[j,i]!=255: l[int(y)+j+d,int(x)-w//2+i]=a[j,i]
    over(c,l,P,'line')
BEARD=["..xZwwwwWZ..",".ZwwWwwwwWZ.",".ZwWwwWwwwZ.","..ZwwWwwWZ..","..zZwWwwZ...","...zZwWZ....","....zZz....."]
def beard(c,x,y,dy=0,rot=0,flip=False): a=figure_rows(BEARD,'ska',flip,rot); over(c,paste(new(),a,int(round(x))-6,int(round(y))+dy),P,'line')
def stick(c,a,b,knob=True):
    l=new(); n=int(max(abs(b[0]-a[0]),abs(b[1]-a[1])))
    for i in range(n+1):
        x=a[0]+(b[0]-a[0])*i/n; y=a[1]+(b[1]-a[1])*i/n; X,Y=int(round(x)),int(round(y)); l[Y,X]=P('lea',2); l[Y,X+1]=P('lea',1 if i%7 else 0)
    if knob: x,y=int(round(a[0])),int(round(a[1])); l[y-2:y+1,x-1:x+3]=P('lea',1); l[y-2,x-1:x+2]=P('lea',2)
    over(c,l,P,'out')
def S2(eye=0,slip=0,bowl=0,breath=0,foot_=0,lift=0,coin_=None,glint_=0):
    """he sits with his legs stretched out; slip: the beard slides down and shows a black one; lift: he lifts the brim and looks"""
    c=new(); b=breath; x,y=GX-2,GY
    stick(c,(x-9,y-26),(x-7,y-1))
    if glint_:                                               # a hand's breadth of steel between knob and stick
        for i in range(3): c[y-24+i,x-9]=P('stl',2); c[y-24+i,x-8]=P('stl',1)
    for d,z in ((3,1),(0,0)):                               # legs and bare feet
        fy=y-3-(foot_ if z==0 else 0)
        l=cloth([(x+2,y-4,3.4,x+9+d,y-3.2,2.6,0)],'snd',-.35 if z else 0); over(c,l,P,'line'); over(c,skin([(x+9+d,y-3,1.7,x+12+d,y-2.8,1.5,0)],'skb',-.35 if z else 0),P,'line')
        f=paste(new(),figure_rows([".44","334","334","233"],'skb'),x+12+d,int(fy)-2); over(c,f,P,'line')
    l=cloth([('e',x-1,y-5.5,8,6,0),(x-1,y-8,6.6,x,y-13+b,5.2,.5)],'snd'); l[GY:]=255; shade(l,(abs((X_-x+2)*.8+(Y_-y+8)*.5)<.6)); over(c,l,P,'line')
    s=new(); s[y-7:y-3,x-7:x-3]=P('cly',1); s[y-7:y-4,x-7:x-4]=P('cly',2); s[y-8,x-7:x-2:2]=P('snd',0); s[y-3,x-7:x-2:2]=P('snd',0); over(c,s)
    hy=y-16+b; f=figure_rows(["HH333333H.","HH344k4k4.","HH344k4k45","H344444444",".33hHHHh4.","..344444..","..3hHH4..."],'skb')
    if eye==0: f[1:3,5]=f[1:3,7]=P('skb',2); f[2,5]=f[2,7]=P('skb',0)
    elif eye==1: f[1:3,4]=f[1:3,6]=P('wht',1); f[1:3,5]=f[1:3,7]=OUT
    l=paste(new(),f,x-3,int(hy)-5); over(c,l,P,'line')
    beard(c,x+2.5,hy-1,slip); z=int(hy)-3
    for i in range(4+slip): c[z+i-2,x-3+(i>2)]=P('wht',0)     # the string
    hat(c,x+2-(1 if lift else 0),hy-11-lift,-.9 if lift else 0)
    w=(x+11,y-10-bowl); arm_=cloth([(x+4,y-12+b,2.9,x+8,y-9,2.3,0),(x+8,y-9,2.3,w[0]-2,w[1]+1,1.9,0)],'snd'); over(c,arm_,P,'line')
    bw=paste(new(),figure_rows(["NeeEEeN","nNNeeNn",".nNNn.."],'ska'),int(w[0])-2,int(w[1])-2); over(c,bw,P,'line'); hand(c,(w[0],w[1]+1.5),'skb',r=1.5)
    if lift: hand(c,(x-4,hy-6),'skb',r=1.5); 
    if coin_ is not None: coin(c,x+13,int(w[1])-5-coin_[0],coin_[1])
    outline(c)
    if glint_>1: glint(c,x-8,y-23,3)
    return c
def P2(**p):
    q=dict(DEF,da=None,sh=None,hatp='back',bd=None,st=None,face='mean',cl=None,fx=None,L=15); bad=set(p)-set(q); assert not bad,bad; q.update(p); c=new(); k=solve(B2,q); hx,hy=k['hip']; cx,cy=k['ch']; nx,ny=k['nk']; hdx,hdy=nx+q['hd'][0],ny+q['hd'][1]
    dg=lambda: q['da'] is not None and dagger(c,k['nw'],q['da'],False,q['L'])
    def sheath(): 
        if q['sh'] is not None: a=math.radians(q['sh']); w=k['fw']; stick(c,(w[0]-3*math.cos(a),w[1]+3*math.sin(a)),(w[0]+13*math.cos(a),w[1]-13*math.sin(a)),False)
    if q['hatp']=='back' and q['rot']==0:
        h=cloth([('e',cx-5.5,cy+1,3.0,7.2,0,8),('e',cx-7.4,cy+1,2.4,3.6,1,8)],'snd'); over(c,h,P,'line')
    if q['fl']=='b': sheath(); arm(c,B2,k,'f','skb',True,'cly' if 0 else 'red',slen=.45,band='saf')
    if q['nl']=='b': dg(); arm(c,B2,k,'n','skb',False,'red',slen=.45,band='saf')
    leg(c,B2,k,'f','skb',True); leg(c,B2,k,'n','skb',False)
    l=cloth([('e',cx,cy+.8,5.3,4.1,1,0),(cx,cy+2,4.3,hx,hy-1,3.5,.5)],'red'); m=(k['V']>1.2+abs(k['U']-9)*-.2)&(k['U']>5)&(k['V']<3.6); shade(l,(np.floor(k['V']*1.1+k['U']*.3+20)%3==0)&(k['U']<6)); reramp(l,(k['U']>5.5)&(abs(k['V']-1.6)<(k['U']-5)*.45),'red','skb'); over(c,l,P,'line')
    kilt(c,B2,k,'red',.58,3.7,'snd',extra=(.2,.3)); belt(c,k,.4,3.8,3.9,'snd',2)
    head(c,HAIR+F2[q['face']],hdx+.5,hdy,'skb',q['flip'],q['rot'])
    if q['bd']: beard(c,GX+q['bd'][0],GY+q['bd'][1],0,q['bd'][2])
    if q['fl']=='f': sheath(); arm(c,B2,k,'f','skb',True,'red',slen=.45,band='saf')
    if q['nl']=='f': dg(); arm(c,B2,k,'n','skb',False,'red',slen=.45,band='saf')
    if type(q['hatp']) is tuple: hat(c,GX+q['hatp'][0],GY+q['hatp'][1],q['hatp'][2])
    if not q['air']: c[GY:]=255
    outline(c)
    if q['st'] is not None: stars(c,int(hdx-4),int(hdy-9 if q['rot'] else hdy-14),q['st'])
    if q['fx']: q['fx'](c,k)
    return c
SIT2=[dict(),dict(breath=1,bowl=1),dict(bowl=0,foot_=1),dict(breath=1,bowl=2,foot_=1),dict(eye=1,lift=3,slip=3),dict(eye=1,lift=4,slip=6,glint_=2)]
ST2=dict(lean=8,hip=(-1,1.2),n=(-6,0,0),f=(6,0,0),N=(-3,8),nb=1,da=14,F=(7,5),fb=1,fl='f',sh=72)
OPEN2=[dict(hip=(0,5),lean=14,n=(-6,0,0),f=(6,0,0),N=(3,2),nb=-1,F=(6,-2),fb=1,fl='f',bd=(10,-34,0),hatp=(-4,-34,-1)),
 dict(hip=(0,0),lean=-8,n=(-5,0,0),f=(5,0,0),N=(-7,-5),nb=1,da=120,F=(7,0),fb=1,fl='f',sh=60,bd=(16,-42,3),hatp=(-26,-40,-1.6)),
 D(ST2,N=(-8,-1),da=150,sh=40,bd=(20,-24,2),hatp=(-20,-20,1.4)),
 D(ST2,bd=(22,-9,2))]
GO2=[ST2,D(ST2,hip=(-1,1.8),N=(-3,8.4),da=8)]
WIND2=D(ST2,hip=(-4,2),lean=-4,N=(-8,0),da=8,F=(8,3),sh=80,n=(-7,0,0),f=(4,0,0))
STAB2=D(ST2,hip=(4,2.8),lean=24,N=(12,1.5),nb=-1,da=0,F=(-5,5),fl='b',sh=200,n=(-10,0,1),f=(11,0,0),face='stab')
HURT2=dict(lean=-22,hip=(-3,1),n=(-5,0,0),f=(6,3,-1),N=(-8,-2),nb=1,da=130,F=(7,-5),fb=-1,fl='f',face='ouch',hd=(-.5,.5))
FLY2=dict(lean=-66,rot=1,hip=(-4,3),lift=5,n=(12,10,2),f=(13,13,2),N=(-2,-7),F=(5,-6),face='ouch',air=1)
LIE2=D(LIE,hip=(-2,8.8),face='dizzy',N=(-6,-3),F=(-4,2),n=(10,0,2),f=(12,0,2))

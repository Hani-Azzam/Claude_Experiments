"""The fat pirate, round two: bare belly, striped trousers, both hands free. Close: a mighty clap. Far: a barrel over his head, and off it goes.
a = a knotted scarf, black beard with gold rings, trousers in cream and night blue. b = a night blue scarf with a gold rim, an eye patch, a big moustache, trousers in cream and red.
Hit 1: the scarf or cap flies off, a bump grows on his bald head. Hit 2: the belt snaps, the trousers slip to his feet: spotted drawers. Hit 3: down he goes."""
from body import *
import pfaces as PF
D=lambda *a,**k: {**{q:w for d in a for q,w in d.items()},**k}
B1=dict(hip=13,torso=11.5,sw=8.2,hw=4.0,thigh=6.4,shin=6.6,up=6.9,fore=7.0,leg=(4.0,2.9,1.9),arm=(3.1,2.6,2.0),nk=1.6)
KIND=dict(a=dict(st='nig',dots='red',belt='lea',cov=PF.SCARF),b=dict(st='red',dots='min',belt='red',cov=PF.NIGHT))
def cover(c,kind,x,y,rot=0,w=0.):
    """the head cover alone, as it flies off or lies about; x,y = its middle"""
    a=np.rot90(relight(figure_rows(KIND[kind]['cov'],'ska')),rot); 
    if rot==0:                                              # the knot has come undone: two ends flutter apart
        for e_,b in (((-15,-6),-.3),((-14,7),0)): tail(c,[(x-5,y+2),(x-10,y+2+e_[1]*.35-w),(x+e_[0],y+2+e_[1]*.8+w)],1.8,1.1,SCF[kind],bias=b)
    else: knot(c,x-6,y+2,w,.7,SCF[kind])
    over(c,paste(new(),a,x-a.shape[1]/2,y-a.shape[0]/2),P,'line')
SCF=dict(a='red',b='nig')
def knot(c,x,y,w=0.,fly=.3,ramp='red'):
    for d in (1,0): tail(c,[(x+1,y),(x-2-fly*2,y+1.4-fly+d*1.4+w*.4),(x-3.5-fly*4,y+4.6-fly*3+d*1.6-w)],1.5,1.2,ramp,bias=-.3*d)
    over(c,cloth([('e',x,y,1.7,1.7,0)],ramp),P,'line')
def stripes(l,v,ramp,w=2.5,o=0.):
    """crisp: cream keeps only its two light tones, the coloured stripe its two strong ones"""
    A=P('snd',0); k=l!=255; t=l.astype(int)-A; l[k]=(A+np.clip(t,1,3))[k]; l[k&(t==1)]=A+2; l[k&(t>=2)]=A+3; l[k&(t<=0)]=A+1
    m=(np.floor((v+30+o)/w)%2==0)&k; B=P(ramp,0); l[m]=(B+np.clip(t-1,0,1)+(1 if ramp=='red' else 0))[m]
def trouser(c,k,s,far,ramp):
    """one leg, wide, gathered under the calf; the stripes run down the leg"""
    h,kn,an=k['h'+s],k['k'+s],k['a'+s]; b=-.3 if far else .08; u=.52; e=(kn[0]+(an[0]-kn[0])*u,kn[1]+(an[1]-kn[1])*u)
    l=cloth([(h[0],h[1],4.9,kn[0],kn[1],4.5,0),(kn[0],kn[1],4.5,e[0],e[1],3.5,.2)],'snd',b); m=l!=255; best=np.full(l.shape,1e9); V=np.zeros(l.shape)
    for p,q in ((h,kn),(kn,an)):
        dx,dy=q[0]-p[0],q[1]-p[1]; d=math.hypot(dx,dy) or 1; t=np.clip(((X_-p[0])*dx+(Y_-p[1])*dy)/d/d,0,1); D_=np.hypot(X_-p[0]-dx*t,Y_-p[1]-dy*t); w=D_<best; best[w]=D_[w]; V[w]=(-(X_-p[0])*dy+(Y_-p[1])*dx)[w]/d
    stripes(l,V,ramp,2.4,1.1)
    dx,dy=an[0]-kn[0],an[1]-kn[1]; d=math.hypot(dx,dy) or 1; q=((X_-kn[0])*dx+(Y_-kn[1])*dy)/d; z=m&(q>d*u+1.7); l[z]=P('lea',0 if far else 1)
    over(c,l,P,'line')
def ring(c,x,y,t,big=1.):
    """the shock ring of the clap: t 0..3"""
    R=[9,12,15,18][t]*big; w=[1.5,1.7,1.2,.8][t]; d=np.hypot((X_-x)*1.18,(Y_-y)*.92); m=abs(d-R)<w; a=np.arctan2(Y_-y,X_-x)
    if t>=2: m&=(np.sin(a*5+t)>-.45 if t==2 else np.sin(a*6)>.1)
    m&=(c==255)|(X_>x-2); c[m]=P('wht',1); e=m&(d>R+w*.2); c[e]=P('saf',3 if t<3 else 2)
    if t<2:                                                 # lines burst out of the hands
        for i in range(8):
            u=(i+.5)/8*2*math.pi
            for r in np.arange(R+3,R+3+(4 if t==0 else 5)):
                j,i_=int(round(y+math.sin(u)*r)),int(round(x+math.cos(u)*r))
                if 0<=j<FH and 0<=i_<FW and (c[j,i_]==255 or i_>x): c[j,i_]=P('saf',3 if t else 2)
# ---- the barrel ---------------------------------------------------------------------------------------------------------------------------
def barrel(c,x,y,ang=0.,sep='out'):
    """seen from the side; ang: the way its long axis points (0 = lying, 90 = standing)"""
    a=math.radians(ang); ca,sa=math.cos(a),-math.sin(a); l=new(); U=(X_-x)*ca+(Y_-y)*sa; V=-(X_-x)*sa+(Y_-y)*ca; W=7.3-2.2*(U/9.2)**2; m=(abs(U)<=9.2)&(abs(V)<=W)
    n=V/W; lx,ly=-.6*LIGHT[0],-.62; s=n*(-sa*lx+ca*ly)*1.0+.45*np.sqrt(np.clip(1-n*n,0,1)); k=(s>-.15).astype(int)+(s>.55); l[m]=(P('lea',0)+k)[m]
    st=m&(abs((V/W*7.3+40)%3.3-1.6)<.45); l[st]=P.down[l[st]]
    for u in (-5.6,5.6): b=m&(abs(U-u)<1.05); l[b]=(P('saf',0)+np.clip(k,0,2))[b]
    b=m&(abs(U)>8.2); l[b]=P.down[l[b]]
    over(c,l,P,sep)
def lid(c,x,y,t,sep='out'):
    """it rolls towards you or away: the round end, t = eighths of a turn"""
    d=np.hypot(X_-x,Y_-y); l=new(); m=d<=7.4; s=-(X_-x)*.6*LIGHT[0]-(Y_-y)*.62; l[m]=(P('lea',1)+(s>1.5))[m]; a=t/8*2*math.pi; v=-(X_-x)*math.sin(a)+(Y_-y)*math.cos(a); u=(X_-x)*math.cos(a)+(Y_-y)*math.sin(a)
    g=m&(abs((v+20)%3.6-1.8)<.45); l[g]=P('lea',0); r=m&(d>5.7); l[r]=(P('saf',1)+(s>2)-(s<-4))[r]; h=m&(np.hypot(u-3,v)<1.15); l[h]=P('lea',0); over(c,l,P,sep)
def smash(c,x,y,t):
    """it bursts: staves and a bronze hoop fly, t 0..4; x,y on the ground"""
    f=t+1; S=[(178,.8),(152,1.25),(128,.85),(104,1.35),(80,.8),(56,1.3),(30,.9),(4,1.2)]
    for i,(w,v) in enumerate(S):
        a=math.radians(w); r=(2+f*6.2*v) if t<4 else 2+4*6.2*v; X=x+math.cos(a)*r*1.05; Y=y-7-math.sin(a)*r*.8+f*f*.75; an_=a+f*.35*(1 if i%2 else -1)
        if Y>y-1.6: Y=y-1.6; an_=(0,.25,-.2)[i%3]
        dx,dy=math.cos(an_)*3.2,-math.sin(an_)*3.2; over(c,flesh(P,'lea',[(X-dx,Y-dy,1.35,X+dx,Y+dy,1.35,0)],(-.2,.4),base=0),P,'out')
    for m_,v in ((-1,.55),(1,.75)):                          # the two hoops
        X=x+m_*(1+f*4*v); Y=min(y-4.6,y-9-f*5*v+f*f*1.1); d=np.hypot((X_-X)*(1.1 if (t+m_)%2 else 1.9),Y_-Y); h=abs(d-4.3)<.75; l=new(); l[h]=P('saf',2 if m_>0 else 1); over(c,l,P,'out')
    if t==0: hitstar(c,int(x),int(y-7),8)
    c[int(y):]=np.where(c[int(y):]!=255,255,c[int(y):])
    if t<3: puff(c,x+8+t*4,t,1); puff(c,x-8-t*4,t,-1)
# ---- the man -------------------------------------------------------------------------------------------------------------------------------
def F(kind='a',**p):
    q=dict(DEF,hits=0,cv=None,face='mean',st=None,fx=None,jig=0.,fly=None,bar=None,barf=None,w=0.,bump=None); bad=set(p)-set(q); assert not bad,bad; q.update(p); K=KIND[kind]; c=new(); k=solve(B1,q); hx,hy=k['hip']; cx,cy=k['ch']; nx,ny=k['nk']; hdx,hdy=nx+q['hd'][0],ny+q['hd'][1]; h=q['hits']; lie=abs(q['lean'])>60; ax,ay=k['ax']; bx,by=k['bx']; w=q['jig']
    def ar(s,far,op=False):
        arm(c,B1,k,s,'skb',far,band='saf',fist=not op)
        if op: x,y=k[s+'w']; dx=1 if x>=(k['s'+s][0]) else -1; over(c,skin([('e',x,y,2.9,2.9,1)]+[(x,y,1.5,x+dx*a*4.9,y+b*4.9,1.05,1.2) for a,b in ((.35,-1),(.9,-.6),(1.1,0),(.8,.65))],'skb',-.2 if far else .25),P,'line')
    if q['fl'] in 'bB': ar('f',True,q['fl']=='B')
    if q['nl'] in 'bB': ar('n',False,q['nl']=='B')
    sh='sandal'
    leg(c,B1,k,'f','skb',True,sh)
    if h<2: trouser(c,k,'f',True,K['st'])
    leg(c,B1,k,'n','skb',False,sh)
    if h<2: trouser(c,k,'n',False,K['st'])
    if h>=2:                                                # the trousers lie in a heap round his feet
        pts=sorted((k['an'],k['af'])); a0,a1=pts; M=[]
        if not lie: M=[(a0[0]-2.5,GY-2.6,2.2,a1[0]+3.5,GY-2.6,2.2,1),(a0[0]-1,GY-4.6,2.0,a0[0]+2.5,GY-4.2,2.0,1.4),(a1[0]-1.5,GY-4.6,2.0,a1[0]+2,GY-4.0,2.0,1.4)]
        else: M=[(k['an'][0]-3.5,k['an'][1],3.0,k['an'][0]-.5,k['an'][1],2.8,1),(k['af'][0]-4,k['af'][1],2.8,k['af'][0]-1,k['af'][1],2.6,1.2)]
        d=cloth(M,'snd',.1); stripes(d,X_+.35*Y_,K['st'],2.4)
        if not lie: d[GY:]=255
        over(c,d,P,'line')
    # the great belly
    l=skin([('e',cx-.4*bx,cy+1.2,8.2,5.6,1,0),('e',(cx+hx)/2+2.6*bx-1*ax,(cy+hy)/2+2.6*by+.8+w,9.8,8.2,2.2,0),('e',hx+1*bx,hy-1,7.4,5,0)],'skb'); bxx,byy=(cx+hx)/2+3.4*bx,(cy+hy)/2+3.4*by
    if not lie:
        i,j=int(round(bxx+2)),int(round(byy+3+w)); l[j,i]=P('skb',1); l[j-1,i]=P('skb',2)
        for a in (-2,-1,0,1): l[int(round(cy+3.4)),int(round(cx+2+a))]=P('skb',2)
        for a,b in ((-4,2),(-5,0),(-3,0),(-4,-1)): l[int(round(cy+3+b)),int(round(cx+3+a))]=P('hai',1)
    over(c,l,P,'line')
    if h>=2:                                                # the drawers: white, with big spots
        r=.66 if not lie else .55; l=cloth([('e',hx+.6*bx,hy+1.4,7.9,4.2,1)]+[(hx+(k['h'+s][0]-hx)*.8,hy+2,4.6,k['h'+s][0]+(k['k'+s][0]-k['h'+s][0])*r,k['h'+s][1]+(k['k'+s][1]-k['h'+s][1])*r,4.1,.5) for s in 'fn'],'snd',.45)
        l[l==P('snd',3)]=P('wht',1); dt=P(K['dots'],P.n[K['dots']]-2)
        for i in range(-4,5):
            for j in range(-3,5):
                X,Y=int(round(hx+i*4+(j%2)*2)),int(round(hy+1+j*3))
                if all(l[Y+a,X+b]!=255 for a in (0,1) for b in (0,1)): l[Y:Y+2,X:X+2]=dt
        over(c,l,P,'line')
    else:
        l=cloth([('e',hx+.8*bx,hy+1.8,7.8,4.0,1,q['lean'] if lie else 0)],'snd',.05); stripes(l,k['V'],K['st'],2.4,1.1); over(c,l,P,None)
        u=k['U']-1.4+k['V']*.1; b=new(); R=K['belt']; m=(abs(u)<1.7)&(k['V']>-7.6)&(k['V']<9.4); b[m]=P(R,1); b[m&(k['V']*L_()<-1)]=P(R,2); b[m&(u<-.8)]=P(R,0); g=m&(abs(k['V']-4)<2.2); b[g]=P('saf',2); b[g&(abs(k['V']-4)<1.1)&(abs(u)<.9)]=P('saf',0); over(c,b,P,'line')
    # the head
    F_=PF.FACE[kind][q['face']]
    bare=h>=1 or q['cv'] is not None
    X,Y=hdx+1.2,hdy+2.6
    if q['bar'] and q['barf'] is None: barrel(c,GX+q['bar'][0],GY+q['bar'][1],q['bar'][2])
    if not bare and not lie: knot(c,X-6.6,Y-13.2,q['w'],.25+.1*q['w'],SCF[kind])
    head(c,(PF.BALD if bare else K['cov'])+F_,X,Y,'skb',q['flip'],q['rot'])
    if h>=1 and not lie: 
        by_=int(round(Y-15.6)); s=new(); bp=q['bump'] if q['bump'] is not None else 1; rr=[".ddd.","dcYdd","dcdd3"] if bp else [".dd.","dcd3"]; paste(s,figure_rows(rr,'skb'),X-4,by_-len(rr)+2); over(c,s,P,'line')
    e=new()
    if not lie: i,j=int(X-5.5),int(Y-5); e[j,i]=e[j+1,i-1]=e[j+1,i+1]=e[j+2,i]=P('saf',2); over(c,e)
    if q['bar'] and q['barf']: barrel(c,GX+q['bar'][0],GY+q['bar'][1],q['bar'][2])
    if q['fl'] in 'fo': ar('f',True,q['fl']=='o')
    if q['nl'] in 'fo': ar('n',False,q['nl']=='o')
    if q['cv']: cover(c,kind,GX+q['cv'][0],GY+q['cv'][1],q['cv'][2],q['w'])
    if q['fly']:                                            # the belt that snaps
        x,y=GX+q['fly'][0],GY+q['fly'][1]; tail(c,[(x-8,y+2),(x,y-2),(x+6,y+1),(x+10,y+5)],1.7,1.4,K['belt']); s=new(); s[y-3:y+2,x-2:x+3]=P('saf',2); s[y-1,x]=P('saf',0); over(c,s,P,'line')
    if not q['air']: c[GY:]=255
    outline(c)
    if q['st'] is not None: stars(c,int(hdx-5),int(hdy-12 if q['rot'] else hdy-18),q['st'],8)
    if q['fx']: q['fx'](c,k)
    return c
def L_(): return LIGHT[0]
Fa=lambda **q: F('a',**q)
Fb=lambda **q: F('b',**q)
Fa.__name__,Fb.__name__='Fa','Fb'
Z=dict(n=(-7,0,0),f=(8,0,0))
IDLE=[D(Z,hip=(0,.4),N=(-5,11),nb=1,F=(5,11),fb=1,fl='b'),D(Z,hip=(0,1),jig=.7,N=(-5,10.6),nb=1,F=(5.4,10.6),fb=1,fl='b',w=.6)]
def walk(h=0):
    o=[]; W=[(6,0,-1),(2,0,0),(-3,0,0),(-7,0,1),(-5,3,1),(1,3.5,0)]
    if h>=2: W=[(4,0,0),(2,0,0),(-1,0,0),(-4,0,0),(-3,1.5,0),(1,1.5,0)]
    for i in range(6):
        a=math.cos(i/6*2*math.pi); o.append(D(IDLE[0],hits=h,lean=6+3*a,hip=(0,.2+.9*(i%3==1)),n=(W[i][0]-3,*W[i][1:]),f=(W[(i+3)%6][0]+3,*W[(i+3)%6][1:]),jig=.9*(i%3==1),N=(-4-5*a,10.5-abs(a)),F=(4+5*a,10.5-abs(a)),fb=1,fl='b',w=a,face='mean' if h<2 else 'blush'))
    return o
# close: the clap. The warning: both arms wide open, chest out, for a good third of a second
WARN=[D(Z,hip=(-1,.6),lean=-8,N=(-11,1),nb=1,nl='o',F=(12,1),fb=-1,fl='B',face='roar'),D(Z,hip=(-2,.2),lean=-14,N=(-12,-5),nb=1,nl='o',F=(11,-7),fb=-1,fl='B',face='roar',f=(8,1,-1),w=1),D(Z,hip=(-2,.7),lean=-15,N=(-12.3,-4.4),nb=1,nl='o',F=(11.4,-6.3),fb=-1,fl='B',face='roar',f=(8,1,-1),w=-1,jig=.5)]
def hands(c,k): return (k['nw'][0]+k['fw'][0])/2+2,(k['nw'][1]+k['fw'][1])/2-.5
def clapped(c,x,y):
    """both palms pressed together, the fingers up: this is what he does to you"""
    x,y=int(round(x)),int(round(y))
    for dx,b in ((1.9,-.25),(-1.7,.3)):
        s=1 if dx>0 else -1
        over(c,skin([('e',x+dx,y+1.5,2.3,3.0,1),(x+dx,y+1,2.0,x+dx*.75,y-5.5,1.5,1),(x+dx*1.3,y+1,1.1,x+dx+s*3.2,y-2.2,.9,1.2)],'skb',b),P,'line')
def _fx(t):
    def f(c,k):
        x,y=hands(c,k); ring(c,x,y-1,t); l=new(); clapped(l,x,y); m=l!=255; e=grow(m)&~m; c[e]=0; c[m]=l[m]
    return f
CLAP0=D(Z,hip=(3,1.6),lean=12,tw=.5,N=(13,-4),nb=1,nl='o',F=(13,-4),fb=-1,fl='B',face='roar',n=(-9,0,1),f=(10,0,0),w=1)
CL=D(Z,hip=(4,2.4),lean=20,tw=1.1,NA=(22.5,20.5),nb=-1,nl='f',FA=(23.5,21.5),fb=1,fl='f',hd=(-2.2,-2),face='roar',n=(-10,0,1),f=(11,0,0),w=1)
CLAP=[D(CL,fx=_fx(0),jig=1),D(CL,fx=_fx(1),jig=-1),D(CL,fx=_fx(2)),D(CL,fx=_fx(3),face='mean'),D(CL,face='mean',lean=14,NA=(20,20),FA=(21,19))]
CLAPN=D(CL,jig=1)                                          # without the ring
# far: the barrel
LIFT=[D(Z,hip=(-1,4.2),lean=26,N=(11,10),nb=1,nl='f',F=(6,9),fb=-1,fl='b',NA=(14,12),n=(-8,0,0),f=(9,0,0),bar=(19,-9,90),barf=1),
 D(Z,hip=(-1,1.4),lean=2,N=(11,4),nb=1,nl='f',F=(7,2),fb=-1,fl='b',bar=(15,-29,20),barf=1),
 D(Z,hip=(-1,.2),lean=-3,N=(-3.5,-12.6),nb=1,nl='f',F=(4.5,-12.8),fb=-1,fl='f',hd=(0,2.2),bar=(0.5,-44.5,0),face='roar'),
 D(Z,hip=(-3,.6),lean=-13,N=(-6,-11.8),nb=1,nl='f',F=(1.5,-13.2),fb=-1,fl='f',hd=(0,2.2),bar=(-7.5,-44,6),face='roar',f=(8,4,-1))]
THROW=[D(Z,hip=(4,1.6),lean=20,N=(13.5,-1),nb=-1,nl='o',F=(11,-7),fb=-1,fl='B',face='roar',n=(-10,0,1),f=(11,0,0),w=1),D(Z,hip=(4,2.6),lean=28,N=(12,6),nb=-1,nl='o',F=(11,4),fb=-1,fl='B',face='mean',n=(-10,0,1),f=(11,0,0),w=1)]
HIT1=[D(Z,hip=(-3,.6),lean=-16,N=(-10,-3),nb=1,F=(11,-4),fb=-1,fl='f',n=(-6,0,0),f=(7,3,-1),hits=1,face='oh',cv=(-9,-52,0),jig=-1,bump=0,w=1),D(Z,hip=(-1,.8),lean=-4,N=(-6,10),nb=1,F=(5,-9),fb=-1,fl='f',hits=1,face='oh',cv=(-27,-12,2))]
IDLEb=[D(q,hits=1) for q in IDLE]
HIT2=[D(Z,hip=(-3,.6),lean=-14,N=(-10,-4),nb=1,F=(11,-5),fb=-1,fl='f',n=(-6,0,0),f=(6,0,0),hits=2,face='oh',fly=(18,-44),jig=-1.2),
 D(Z,hip=(0,1.8),lean=10,N=(6,13.4),nb=1,F=(-3,13.2),fb=-1,fl='f',n=(-4,0,0),f=(4,0,0),hits=2,face='blush',jig=.6)]
IDLEc=[D(IDLE[0],hits=2,n=(-5,0,0),f=(5,0,0),face='blush',N=(-4.5,11),F=(-3.5,13),fb=-1,fl='f'),D(IDLE[1],hits=2,n=(-5,0,0),f=(5,0,0),face='blush',N=(-4.5,11),F=(-3.5,13),fb=-1,fl='f')]
FLY=dict(lean=-62,rot=1,hip=(-3,0),lift=7,n=(11,11,2),f=(14,14,2),N=(-3,-10),F=(8,-9),face='oh',air=1,hits=2)
LIE=dict(lean=-90,rot=1,hip=(-1,4.0),n=(13,0,2),f=(16,0,2),kn=-1,kf=-1,N=(-7,-4),F=(-6,-9),face='dizzy',hits=2)
SIT=dict(lean=-10,hip=(-4,6.6),n=(9,0,2),f=(12,0,2),N=(-8,9),nb=1,F=(7,8),fb=-1,fl='f',face='dizzy',hits=2)

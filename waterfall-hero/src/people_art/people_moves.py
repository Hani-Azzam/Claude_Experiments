"""All moves of the foes: beggar thief, real beggar, fire pot man, fat pirate, and what they throw. people(): name -> [pictures]"""
from tween import *; import beggar as BE, scammer as SC, pirate as PI, pfaces as PF
sn=lambda i,n,p=0.: math.sin((i/n+p)*2*math.pi)
# ---- the beggar thief ---------------------------------------------------------------------------------------------------------------
def beggar(O):
    B=BE.B1; fn=BE.P1; w=lambda *k: way(B,*k); ST=BE.ST1
    sit=[dict(eye=0,breath=.5-.5*math.cos(i/8*6.283),bowl=[0,0,0,1,1,1,0,0][i]) for i in range(8)]
    O['beggar_sit']=dict(fr=[both(BE.S1,q) for q in sit],ms=170,loop=1)
    O['beggar_tell']=dict(fr=[both(BE.S1,q) for q in (dict(eye=1),dict(eye=2),dict(eye=2,hand_=1),dict(eye=2,hand_=1,glint_=1),dict(eye=2,hand_=1,glint_=2,peek=1),dict(eye=2,hand_=1,glint_=1),dict(eye=1),dict(eye=0))],ms=120)
    op=[{k:v for k,v in q.items() if k!='cl'} for q in BE.OPEN1]
    op=w(op[0],[0,.5,1],op[1],[.4,.8,1.05],op[2],[.5,1],op[3],[1]); O['beggar_open']=dict(fr=[both(fn,q) for q in op],ms=62)
    idle=[D(ST,hip=(-2+.5*sn(i,8),3.2+.6*sn(i,8,.2)),lean=24+2*sn(i,8),N=(9.5+.5*sn(i,8,.5),4+.7*sn(i,8,.3)),da=32+7*sn(i,8,.1),F=(-4,6+.6*sn(i,8)),tailp=[(-4,.6+.8*sn(i,8,.4)),(-6.6,2.6+1.4*sn(i,8,.25))]) for i in range(8)]
    O['beggar_idle']=dict(fr=[both(fn,q) for q in idle],ms=90,loop=1)
    R=[(8,0,-1),(4,0,0),(0,0,0),(-4,0,0),(-8.5,0,1),(-6,5,1),(1,6,1),(7,3.5,-1)]
    wk=[D(ST,hip=(-1,2.6+[.6,1.3,.3,-.9][i%4]),lean=26,n=(R[i][0]-1,*R[i][1:]),f=(R[(i+4)%8][0]+1,*R[(i+4)%8][1:]),N=(8.5+1.2*sn(i,8),4+.8*sn(i,4)),da=30+6*sn(i,8),F=(-4-3*sn(i,8,.25),5),tailp=[(-4,.2+.9*sn(i,4,.2)),(-7,1+1.6*sn(i,4))]) for i in range(8)]
    O['beggar_walk']=dict(fr=[both(fn,q) for q in wk],ms=50,loop=1)
    WI=D(BE.WIND1,lean=2,N=(-7,-8),nb=1,da=72,nl='f',F=(8,1)); WI2=D(WI,hip=(-5,3.6),N=(-8.5,-8.5),da=98,lean=-5); SB=BE.STAB1
    O['beggar_wind']=dict(fr=[both(fn,q) for q in w(ST,[.45,.9],WI,[.5,1,.7,1],WI2)],ms=70)
    O['beggar_stab']=dict(fr=[both(fn,q) for q in (mix(B,WI,SB,.55),SB,D(SB,N=(13.6,1.4),n=(-9,2,1),hip=(5,2.4)),D(SB,hip=(5,3.6)))],ms=65)
    TI=D(ST,lean=34,hip=(0,3.8),N=(8,8),da=-40,face='stab',F=(2,7),fb=-1)
    O['beggar_rest']=dict(fr=[both(fn,q) for q in w(SB,[.5,1],TI,[.3,0,.5,1],ST)],ms=130)
    H=BE.HURT1; Hf=D(H,lean=30,hip=(3,1.4),hd=(.6,.6),n=(-6,2,1),f=(7,0,0),N=(8,-4),nb=-1,F=(9,-3),fb=-1,tailp=[(-2,-4),(-1,-7)])
    for n,h in (('hurt',H),('hurtf',Hf)): O['beggar_'+n]=dict(fr=[both(fn,q) for q in (mix(B,ST,h,.7),h,D(h,lean=h['lean']*1.15),mix(B,h,ST,.45),mix(B,h,ST,.85))],ms=90)
    O['beggar_turn']=dict(fr=[both(fn,q) for q in (D(ST,lean=6,hip=(0,2.4),n=(-3,0,0),f=(4,0,0),N=(3,4)),D(ST,lean=12,hip=(-1,3),n=(-5,0,0),f=(5,0,0),N=(6,4)))],ms=60)
    JU=dict(lean=12,n=(-7,4,1),f=(7,8,0),N=(-7,-4),nb=1,da=120,F=(8,-5),fb=-1,fl='b',air=1,lift=2,tailp=[(-3,2),(-5,5)]); FA=dict(lean=2,n=(-7,7,1),f=(6,5,1),N=(-8,-7),nb=1,da=80,F=(9,-7),fb=-1,fl='b',air=1,lift=2,face='ouch',tailp=[(-2,-4),(-3,-7)])
    O['beggar_jump']=dict(fr=[both(fn,q) for q in w(wk[3],[.6],JU,[0,1],JU)],ms=70); O['beggar_fall']=dict(fr=[both(fn,q) for q in wave(B,FA,D(FA,N=(-6,-9),F=(7,-9),n=(-5,5,1),f=(7,7,1)),4)],ms=70,loop=1)
    LA=D(ST,hip=(-1,6),lean=36,N=(7,6),n=(-8,0,1),f=(6,0,0)); O['beggar_land']=dict(fr=[both(fn,q) for q in w(LA,[0,.5,1],ST)],ms=60)
    knocked(O,'beggar',fn,B,BE.FLY1,BE.LIE1,dict(nb=1,tailp=[(-3,1),(-5,3)]),'ouch')
    for t in range(9):
        c=new(); cloak(c,GX,GY-20,min(3,t*.5)); O.setdefault('beggar_cloak',dict(fr=[],ms=80))['fr'].append((c,None))
    for i in range(8): c=new(); dagger(c,(GX-math.cos(i*math.pi/4)*5,GY-20+math.sin(i*math.pi/4)*5),i*45,True,14); O.setdefault('beggar_knife',dict(fr=[],ms=45,loop=1,at=(GX,GY-20)))['fr'].append((c,None))
    c=new(); cloakheap(c); O['beggar_heap']=dict(fr=[(c,None)],ms=100)
def knocked(O,name,fn,B,FLY,LIE,extra,ouch,low=0.,**cr):
    """beaten: he flies, lands on his back, sees stars, turns over and crawls off on hands and knees"""
    F2=D(FLY,lean=FLY['lean']-14,n=(FLY['n'][0]+1,FLY['n'][1]-4,2),f=(FLY['f'][0]-1,FLY['f'][1]-3,2))
    O[name+'_fly']=dict(fr=[both(fn,q) for q in way(B,FLY,[0,.5,1],F2)],ms=90)
    L2=D(LIE,N=(LIE['N'][0],LIE['N'][1]-1.2)); O[name+'_down']=dict(fr=[both(fn,D(LIE if i%4<2 else L2,st=i)) for i in range(8)],ms=110,loop=1)
    C=dict(lean=72,rot=0,hd=(1.6,1.8),face='dizzy',**extra); C.update(cr); o=[]; hh=B['hip']; kn=B['thigh']
    for i in range(8):
        a=sn(i,8); u=max(0,sn(i,8,.25)); v=max(0,sn(i,8,.75)); hx=-4; 
        o.append(D(C,hip=(hx,hh-kn-1.6+low+.5*sn(i,4)),n=(hx-7+2.6*a,.4+1.6*u,1),f=(hx-6.4-2.6*a,.4+1.6*v,1),kn=-1,kf=-1,NA=(hx+B['torso']+1.5-2.8*a,.6+2.2*v),FA=(hx+B['torso']+3+2.8*a,.6+2.2*u),nb=1,fb=1,nl='f',fl='b'))
    O[name+'_crawl']=dict(fr=[both(fn,q) for q in o],ms=85,loop=1)
CLO=[([(-8,-9),(0,-13),(9,-9)],[(-11,9),(0,5),(10,10)]),([(-12,-8),(-2,-10),(7,-3)],[(-16,4),(-5,8),(5,8)]),([(-12,-3),(-3,-7),(8,-4)],[(-13,5),(-2,2),(9,6)]),([(-11,-2),(-1,-4),(10,-1)],[(-13,2),(0,0),(12,3)])]
def cloak(c,x,y,t):
    i=min(2,int(t)); u=t-i; A,B_=CLO[i],CLO[i+1]; top,bot=[[(p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u) for p,q in zip(a,b)] for a,b in zip(A,B_)]
    def tone(p,v): k=math.sin(p*9+v*3+t); z=2+(k>.55)-(k<-.35)-(v>.85); return P('snd',2) if .2<p<.36 and .35<v<.62 else P('gry',max(0,z))
    over(c,sheet([(x+a,y+b) for a,b in top],[(x+a,y+b) for a,b in bot],tone,n=70),P,'out')
def cloakheap(c):
    l=cloth([('e',GX-3,GY-2,7.5,4.2,0),('e',GX+5,GY-1.5,7,3.2,1),(GX-9,GY-1,2,GX+11,GY-1,1.6,.4)],'gry'); l[GY:]=255; over(c,l); s=new(); s[GY-4:GY-1,GX-6:GX-2]=P('snd',2); over(c,s); outline(c)
# ---- the real beggar: an old man with a straw hat -------------------------------------------------------------------------------------
def poor(O):
    o=[dict(breath=.5-.5*math.cos(i/8*6.283),foot_=1 if i in(3,4) else 0,bowl=[0,0,1,1,2,2,1,0][i]) for i in range(8)]
    O['poor_sit']=dict(fr=[both(BE.S2,q) for q in o],ms=170,loop=1)
    O['poor_look']=dict(fr=[both(BE.S2,q) for q in (dict(lift=1,eye=1),dict(lift=3,eye=1,bowl=1),dict(lift=4,eye=1,bowl=2),dict(lift=4,eye=1,bowl=1),dict(lift=4,eye=1,bowl=2),dict(lift=2,eye=1))],ms=130)
    O['poor_thank']=dict(fr=[both(BE.S2,dict(lift=4,eye=1,bowl=b,coin_=co)) for b,co in ((1,(14,0)),(1,(9,1)),(1,(4,2)),(0,(1,0)),(2,None),(3,None),(2,None),(3,None))],ms=90)
    O['poor_cower']=dict(fr=[both(cower,dict(t=i)) for i in range(4)],ms=55,loop=1)
def cower(t):
    """the bowl over his hat, head between the shoulders, everything shakes"""
    c=new(); j=[0,1,0,-1][t]; x,y=GX-2+(j>0),GY
    for d,z in ((3,1),(0,0)):
        l=cloth([(x+2,y-4,3.4,x+8+d-4,y-6,2.6,0),(x+4+d,y-6,2.6,x+6+d,y-2.5,2.2,.2)],'snd',-.35 if z else 0); l[GY:]=255; over(c,l,P,'line'); f=paste(new(),figure_rows(["3344.","33344"],'skb'),x+5+d,y-2); over(c,f,P,'line')
    l=cloth([('e',x-1,y-5.5,8,6,0),(x-1,y-8,6.6,x+2,y-11,5.2,.5)],'snd'); l[GY:]=255; over(c,l,P,'line'); s=new(); s[y-7:y-3,x-7:x-3]=P('cly',1); s[y-7:y-4,x-7:x-4]=P('cly',2); over(c,s)
    hy=y-13; f=figure_rows(["HH344wkwk.","HH344wkwk5","H344444444",".33hHHHh4.","..3mmmm4.."],'skb'); over(c,paste(new(),f,x-1,int(hy)-3),P,'line'); BE.beard(c,x+4.5,hy+1,0); BE.hat(c,x+4,hy-9,0)
    for dx in (-5,13): over(c,cloth([(x+2+(dx>0)*3,y-9,2.6,x+dx+(2 if dx<0 else -1),hy-5,2.1,0)],'snd',-.2 if dx>0 else 0),P,'line')
    b=figure_rows(["..nNNn..",".nNNeEn.","nNNeEEEn","NNeeEEEN"],'ska'); over(c,paste(new(),b,x+j,hy-15),P,'line')
    for dx in (-3,11): hand(c,(x+dx+(j if dx>0 else -j)*.5,hy-10),'skb',r=1.6)
    outline(c); return c
# ---- the fire pot man ------------------------------------------------------------------------------------------------------------------
def hands(w):
    """his hands in one third of a turn of the juggle, w 0..1: the near hand takes the pot and hands it over low, the far hand sends it up again. Same numbers in people-view.js (POTS)"""
    e=lambda u: u*u*(3-2*u)
    if w<.5: u=e(w*2); N=(-13+12*u,20-5*math.sin(w*2*math.pi/2)); F=(13-11*u,22-5*u)
    else: u=e(w*2-1); N=(-1-12*u,15+5*u); F=(2+11*u,17+5*u+1.5*math.sin(u*math.pi))
    return N,F
def at_(B,q): a,b=hands_at(B,q); return [round(float(v),1) for v in (a[0],-a[1],b[0],-b[1])]
def potman(O,X):
    B=SC.B1; fn=SC.C; w=lambda *k: way(B,*k); S=SC.S
    def jug(i,n,**k): N,F=hands(i/n%1); return D(S,hip=(0,.5+.5*sn(i,n)),lean=.8*sn(i,n,.3),NA=N,nb=1,nl='f',FA=F,fb=-1,fl='f',sway=.5*sn(i,n),hd=(0,-.3),face='grin',**k)
    O['potman_jug']=dict(fr=[both(fn,jug(i,8)) for i in range(8)],ms=40,loop=1)
    G=[(5,0,-1),(3,0,0),(1,0,0),(-1,0,0),(-3,0,0),(-5,0,0),(-6.5,0,1),(-5,3,1),(-2,4,1),(2,4,0),(5,2.5,-1),(6,.8,-1)]
    for nm,sgn in (('walk',1),('back',-1)):
        o=[]
        for i in range(12):
            j=i*sgn%12; q=jug(i,6); q.update(n=G[j],f=G[(j+6)%12],hip=(0,.6+.6*math.cos(i/6*6.283)),lean=5*sgn,sway=-1.2*sgn+.8*sn(i,6)); o.append(both(fn,q))
        O['potman_'+nm]=dict(fr=o,ms=50,loop=1)
    nop=lambda q: {k:v for k,v in q.items() if k not in('pots','pn','pf','ft')}
    W0,W1=map(nop,SC.WIND); L0,L1=map(nop,SC.LOOSE); H=nop(SC.HURT); j0=jug(0,8); T0=nop(SC.TAKE)
    wind=w(j0,[.35,.7],W0,[0,.5,1,.6,1],W1); O['potman_wind']=dict(fr=[both(fn,q) for q in wind],ms=85)
    O['potman_loose']=dict(fr=[both(fn,q) for q in (mix(B,W1,L0,.5),L0,mix(B,L0,L1,.5),L1)],ms=40)
    TK=D(T0,N=(-5,9),hip=(-.6,1),lean=-6,fl='f',face='smug'); O['potman_take']=dict(fr=[both(fn,q) for q in w(D(L1,F=(6,2),fb=-1,fl='f'),[.4,.85],TK,[0,.35,.7,1],j0)],ms=60)
    nh=lambda q: D(q,hat=None); Hf=D(nh(H),lean=24,hip=(3,1),F=(9,-4),N=(7,-4),nb=-1,n=(-6,2,1),f=(6,0,0))
    R=D(S,cap=0,lean=4,hip=(0,1),N=(-4,8),nb=1,F=(6,4),fb=1,fl='f',face='ouch')
    for n,h in (('hurt',nh(H)),('hurtf',Hf)): O['potman_'+n]=dict(fr=[both(fn,q) for q in (mix(B,R,h,.7),h,D(h,lean=h['lean']*1.15),mix(B,h,R,.5),R)],ms=100)
    X['potman_wind']=[at_(B,q) for q in wind]; X['potman_loose']=[at_(B,q) for q in (mix(B,W1,L0,.5),L0,mix(B,L0,L1,.5),L1)]; X['potman_take']=[at_(B,q) for q in w(D(L1,F=(6,2),fb=-1,fl='f'),[.4,.85],TK,[0,.35,.7,1],j0)]
    # bare headed from then on
    O['potman2_jug']=dict(fr=[both(fn,D(jug(i,8),cap=0,bg=1)) for i in range(8)],ms=40,loop=1)
    for nm,sgn in (('walk',1),('back',-1)):
        o=[]
        for i in range(12): j=i*sgn%12; q=jug(i,6); q.update(n=G[j],f=G[(j+6)%12],hip=(0,.6+.6*math.cos(i/6*6.283)),lean=5*sgn,sway=-1.2*sgn+.8*sn(i,6),cap=0,bg=1); o.append(both(fn,q))
        O['potman2_'+nm]=dict(fr=o,ms=50,loop=1)
    O['potman2_wind']=dict(fr=[both(fn,D(q,cap=0,bg=1)) for q in wind],ms=85); O['potman2_loose']=dict(fr=[both(fn,D(q,cap=0,bg=1)) for q in (mix(B,W1,L0,.5),L0,mix(B,L0,L1,.5),L1)],ms=40)
    O['potman2_take']=dict(fr=[both(fn,D(q,cap=0,bg=1)) for q in w(D(L1,F=(6,2),fb=-1,fl='f'),[.4,.85],TK,[0,.35,.7,1],j0)],ms=60)
    GR=D(S,lean=-5,hip=(0,0),N=(-4,8),nb=1,F=(9,0),fb=-1,fl='o' if 0 else 'f',face='grin'); O['potman_rise']=dict(fr=[both(fn,q) for q in [jug(1,8),jug(3,8),jug(5,8),jug(7,8)]],ms=80)
    FA=dict(lean=2,n=(-6,8,1),f=(6,6,1),N=(-9,-8),nb=1,F=(9,-8),fb=-1,air=1,lift=2,face='ouch',cap=1,flare=1.); O['potman_fall']=dict(fr=[both(fn,q) for q in wave(B,FA,D(FA,N=(-7,-10),F=(7,-10),n=(-4,6,1)),4)],ms=70,loop=1); O['potman2_fall']=dict(fr=[both(fn,D(q,cap=0)) for q in wave(B,FA,D(FA,N=(-7,-10),F=(7,-10),n=(-4,6,1)),4)],ms=70,loop=1)
    knocked(O,'potman',fn,B,D(SC.FLY,hat=None),D(SC.LIE1,hat=None),dict(cap=0,bg=0),'ouch')
    for i in range(4): c=new(); SC.hat(c,GX,GY-10,i); O.setdefault('potman_hat',dict(fr=[],ms=70,loop=1,at=(GX,GY-13)))['fr'].append((c,None))
    for i in range(4):
        c=new(); pot(c,GX,GY-10,1,i); O.setdefault('pot',dict(fr=[],ms=70,loop=1,at=(GX,GY-10)))['fr'].append((c,None))
    for i in range(8):
        c=new(); a=figure_rows(["..oQo..","..OQo..",".QQOOo.","QDQOOOo","QQyySyo","OQOOOo.",".oOOo.."],'ska'); a=spin(a,i); over(c,paste(new(),a,GX-a.shape[1]//2,GY-10-a.shape[0]//2),P,'out'); O.setdefault('pot_spin',dict(fr=[],ms=45,loop=1,at=(GX,GY-10)))['fr'].append((c,None))
    for i in range(14): c=new(); burst(c,GX,GY,i*.62); O.setdefault('pot_fire',dict(fr=[],ms=80))['fr'].append((c,None))
    for i in range(6): c=new(); SC.fire(c,GX,GY,[7,6,7,6,7,6][i],[9,11,8,10,9,11][i],i); O.setdefault('pot_burn',dict(fr=[],ms=80,loop=1))['fr'].append((c,None))
def spin(a,i):
    """eighths of a turn: quarters exact, the ones between by the nearest pixel"""
    if i%2==0: return np.rot90(a,-i//2)
    h,w=a.shape; n=9; o=np.full((n,n),255,np.uint8); an=i*math.pi/4; ca,sa=math.cos(an),math.sin(an)
    for y in range(n):
        for x in range(n):
            u,v=(x-4)*ca+(y-4)*sa,-(x-4)*sa+(y-4)*ca; X,Y=int(round(u+3)),int(round(v+3))
            if 0<=X<w and 0<=Y<h: o[y,x]=a[Y,X]
    return o
def burst(c,x,y,t):
    i=int(t); u=t-i; B_=SC.BUR+[(2,2),(1,1)]
    if i<len(SC.BUR): a,b=B_[i],B_[i+1]; SC.fire(c,x,y,int(round(a[0]+(b[0]-a[0])*u)),a[1]+(b[1]-a[1])*u,t)
    if i==0 and u<.5: hitstar(c,x,y-5,8)
# ---- the fat pirate --------------------------------------------------------------------------------------------------------------------
def nofx(q): return {k:v for k,v in q.items() if k not in('fx','cv','fly')}
def palms(c,k): x,y=PI.hands(c,k); l=new(); PI.clapped(l,x,y); m=l!=255; e=grow(m)&~m; c[e]=0; c[m]=l[m]
def ball(h,t):
    """he rolls over backwards like a ball: t eighths of a turn. Head, legs and arms stick out of the belly"""
    c=new(); a=-t*math.pi/4; x,y=GX,GY-12.5; up=(math.sin(a),-math.cos(a)); fw=(math.cos(a),math.sin(a)); at=lambda f,u: (x+fw[0]*f+up[0]*u,y+fw[1]*f+up[1]*u)
    K=PI.KIND['a']
    for z,far in ((1.5,1),(-1.5,0)):
        p,q,r=at(3+z,-6),at(11+z,-3),at(13+z,3.5); over(c,cloth([(*p,4.6,*q,4.2,0),(*q,4.0,*r,3.0,.3)],'snd',-.3 if far else .08) if h<2 else skin([(*p,4,*q,3.2,0),(*q,3,*r,2.2,.3)],'skb',-.3 if far else 0),P,'line')
        if h<2: l=cloth([(*p,4.6,*q,4.2,0),(*q,4.0,*r,3.0,.3)],'snd',-.3 if far else .08); dx,dy=q[0]-p[0],q[1]-p[1]; d=math.hypot(dx,dy); PI.stripes(l,(-(X_-p[0])*dy+(Y_-p[1])*dx)/d,'nig',2.4,1.1); over(c,l)
        s=at(14+z,6); over(c,flesh(P,'lea',[(r[0],r[1],2.3,s[0],s[1],2.0,0)],(0,.5),base=0),P,'line')
    l=skin([('e',x,y,11.3,11.3,1)],'skb'); over(c,l,P,'line')
    b=at(8,1); l=new(); l[int(round(b[1])),int(round(b[0]))]=P('skb',0); over(c,l)
    m=((X_-x)*up[0]+(Y_-y)*up[1]<-4.5)&((X_-x)**2+(Y_-y)**2<11.6**2); l=new(); l[m]=P('snd',2); 
    if h<2: PI.stripes(l,(X_-x)*fw[0]+(Y_-y)*fw[1],'nig',2.4,1.1)
    else:
        l[m]=P('wht',1); l[m&(np.floor((X_-x)/2)%2==0)&(np.floor((Y_-y)/2)%2==0)]=P('red',2)
    over(c,l,P,'line')
    F_=PF.BALD+PF.FACE['a']['oh']; f=relight(figure_rows(F_,'skb')); k=int(round(t/2))%4; f=np.rot90(f,k); p=at(2,13.5); over(c,paste(new(),f,p[0]-f.shape[1]/2+.5,p[1]-f.shape[0]/2+.5),P,'line')
    for z,far in ((3,1),): p,q=at(3,6),at(11,7.5); over(c,skin([(*p,3,*q,2.3,0),('e',*at(12.5,8),2.8,2.8,1)],'skb'),P,'line')
    ys=np.nonzero(c!=255)[0]; d=GY-1-ys.max()                 # he lies on the ground in every picture
    c=np.roll(c,int(d),0); outline(c); return c
def pirate(O,X):
    B=PI.B1; fn=PI.Fa; w=lambda *k: way(B,*k); Z=PI.Z
    for h in (0,1,2):
        p=f'pirate{h}_'; I=(PI.IDLE,PI.IDLEb,PI.IDLEc)[h]; face='mean' if h<2 else 'blush'; H=lambda q,**k: D(nofx(q),hits=h,**k); put=lambda n,qs,ms,**k: O.__setitem__(p+n,dict(fr=[both(fn,q) for q in qs],ms=ms,**k))
        put('idle',[D(q,jig=.9*sn(i,8),w=sn(i,8,.3)) for i,q in enumerate(wave(B,I[0],I[1],8))],110,loop=1)
        W=[(6,0,-1),(3,0,0),(-.5,0,0),(-4,0,0),(-7.5,0,1),(-5.5,3,1),(0,4,0),(4.5,2.5,-1)] if h<2 else [(4,0,0),(2.5,0,0),(.5,0,0),(-1.5,0,0),(-4,0,0),(-3,1.4,0),(0,1.8,0),(3,1,0)]
        put('walk',[D(I[0],lean=6+3*sn(i,8,.25),hip=(0,.3+.9*(i%4==1)-.3*(i%4==3)),n=(W[i][0]-3,*W[i][1:]),f=(W[(i+4)%8][0]+3,*W[(i+4)%8][1:]),jig=.9*sn(i,4),N=(-4-5*sn(i,8,.25),10.5),F=(4+5*sn(i,8,.25),10.5) if h<2 else I[0]['F'],fb=1 if h<2 else -1,fl='b' if h<2 else 'f',w=sn(i,8),face=face) for i in range(8)],85,loop=1)
        A=[H(q) for q in PI.WARN]; put('warn',w(H(I[0]),[.5,.85],A[0],[.4,1.05],A[1],[1],A[2])+[D(A[1],jig=.6)],80)
        put('open',[D(A[2],jig=.8*sn(i,4),N=(-12,-4.6+.6*sn(i,4)),F=(11.2,-6.5-.6*sn(i,4))) for i in range(4)],60,loop=1)
        put('storm',[D(A[1],lean=10,hip=(0,.4+1.*(i%4==1)-.6*(i%4==3)),n=(W[i][0]*1.15-2,*W[i][1:]),f=(W[(i+4)%8][0]*1.15+2,*W[(i+4)%8][1:]),jig=1.1*sn(i,4),w=sn(i,4),N=(-11+1.5*sn(i,8),-4),F=(11+1.5*sn(i,8),-6)) for i in range(8)],55,loop=1)
        C0=H(PI.CLAP0); C=H(PI.CLAP[0]); put('clap',[mix(B,A[2],C0,.6),C0,D(C,fx=palms,jig=1),D(C,fx=palms,jig=-1),D(C,fx=palms),H(PI.CLAP[4],fx=palms)],34)
        so=D(Z,hits=h,hip=(0,1.2),lean=12,N=(11,3),nb=-1,nl='o',F=(13,1),fb=1,fl='o',face='oh',hd=(.4,.6))
        put('sore',[D(so,N=(11+1.6*sn(i,4),3+2.6*sn(i,4,.1)),F=(13-1.6*sn(i,4),1-2.6*sn(i,4,.1)),hip=(0,1.2+.5*sn(i,4)),jig=.6*sn(i,4,.2)) for i in range(4)],75,loop=1)
        L_=[H(q) for q in PI.LIFT]; bk=D(Z,hits=h,hip=(1,4),lean=-10,N=(-11,11),nb=1,F=(-4,10),fb=1,fl='b',bar=(-16,-9,90),face=face)
        lf=w(H(I[0],F=(5,11),fb=1,fl='b'),[.6],{k:v for k,v in bk.items() if k!='bar'},[1],{k:v for k,v in bk.items() if k!='bar'})+[bk,D(bk,lean=4,hip=(0,3),bar=(-17,-20,65),N=(-13,0),F=(-5,-4)),D(bk,lean=8,hip=(0,1.6),bar=(-12,-33,35),N=(-10,-8),F=(-2,-10),face='roar'),L_[2],D(L_[2],hip=(-1,1.4),bar=(.5,-43,0))]
        put('lift',lf,95); put('hold',[D(mix(B,L_[2],L_[3],.35+.35*sn(i,4)),jig=.7*sn(i,4),bar=(-2.5-2*sn(i,4),-44.4,2+3*sn(i,4))) for i in range(4)],90,loop=1)
        ho=D(L_[2],bar=(-1,-44.4,0)); put('carry',[D(ho,hip=(-1,.3+.9*(i%4==1)-.3*(i%4==3)),n=(W[i][0]-2,*W[i][1:]),f=(W[(i+4)%8][0]+2,*W[(i+4)%8][1:]),jig=.8*sn(i,4),bar=(-1+.8*sn(i,8),-44.4+.3+.9*(i%4==1)-.3*(i%4==3),2*sn(i,8))) for i in range(8)],85,loop=1)
        T0,T1=[H(q) for q in PI.THROW]; put('throw',[D(L_[3],bar=(-9,-43,10)),D(mix(B,{k:v for k,v in L_[3].items() if k!='bar'},T0,.6)),T0,mix(B,T0,T1,.6),T1,mix(B,T1,H(I[0]),.5)],60)
        Hi=D(nofx(PI.HIT1[0]),hits=h); put('hit',[mix(B,H(I[0]),Hi,.7),Hi,D(Hi,lean=-24,hip=(-4,.4))],50)
        FA=D(Hi,air=1,lift=2,lean=0,n=(-8,6,1),f=(9,5,1),N=(-10,-9),F=(11,-9)); put('fall',wave(B,FA,D(FA,N=(-8,-11),F=(9,-11),n=(-6,4,1)),4),70,loop=1)
        LI=D(PI.LIE,hits=h,face='oh'); LIk=lambda i: D(LI,N=(-7-2*sn(i,4),-6-3*sn(i,4)),F=(-5+2*sn(i,4),-9+2*sn(i,4)),n=(13,3+3*sn(i,4),2),f=(15,3-3*sn(i,4),2)); put('back',[LIk(i) for i in range(4)],75,loop=1)
        SI=D(PI.SIT,hits=h,face='dizzy'); put('up',[SI]+w(SI,[.3,.65,.9],H(I[0]))+[H(I[0],jig=.8)],65)
        put('turn',[D(H(I[0]),lean=-2,hip=(0,1),n=(-4,0,0),f=(5,0,0),N=(-2,11),F=(3,11)),D(H(I[0]),n=(-5,0,0),f=(6,0,0))],70)
        if h: O[p+'roll']=dict(fr=[both(ball,dict(h=h,t=t)) for t in range(8)],ms=60,loop=1)
    hop=[(0,0),(1.5,0),(-.5,3),(-1.2,6),(-.5,4),(.6,0)]
    O['pirate2_flee']=dict(fr=[both(fn,D(PI.IDLEc[0],lean=14-hop[i][1],hip=(0,hop[i][0]),lift=hop[i][1],air=0,n=(-4,0,0),f=(4,0,0),jig=hop[i][0]*.6,N=(4.5,12.6),F=(-3.5,13),nb=1,w=0)) for i in range(6)],ms=50,loop=1)
    knocked(O,'pirate',fn,B,PI.FLY,PI.LIE,dict(hits=2),'oh',low=.6)
    for i in range(6): c=new(); ring(c,GX,GY-20,i*.6); O.setdefault('clap_ring',dict(fr=[],ms=42,at=(GX,GY-20)))['fr'].append((c,None))
    for i in range(6): c=new(); PI.cover(c,'a',GX,GY-20,0 if i<2 else i-1,sn(i,6)); O.setdefault('pirate_scarf',dict(fr=[],ms=80,loop=1,at=(GX,GY-20)))['fr'].append((c,None))
    for i in range(6):
        c=new(); a=i/6*2*math.pi; r=lambda u,v: (GX+u*math.cos(a)-v*math.sin(a),GY-20+u*math.sin(a)+v*math.cos(a)); tail(c,[r(-11,2),r(-4,-1.5),r(4,-1),r(10,3)],1.7,1.4,'lea'); s=new(); x,y=map(int,map(round,r(0,-1))); s[y-2:y+3,x-2:x+3]=P('saf',2); s[y,x]=P('saf',0); over(c,s,P,'line'); outline(c); O.setdefault('pirate_belt',dict(fr=[],ms=70,loop=1,at=(GX,GY-20)))['fr'].append((c,None))
    for i in range(16): c=new(); PI.barrel(c,GX,GY-20,i*-22.5); O.setdefault('barrel_fly',dict(fr=[],ms=45,loop=1,at=(GX,GY-20)))['fr'].append((c,None))
    for i in range(16): c=new(); PI.lid(c,GX,GY-20,i/2); O.setdefault('cask',dict(fr=[],ms=45,loop=1,at=(GX,GY-20),turn=16,r=8))['fr'].append((c,None))
    for i in range(10): c=new(); PI.smash(c,GX,GY,i*.45); O.setdefault('barrel_burst',dict(fr=[],ms=55))['fr'].append((c,None))
def ring(c,x,y,t):
    """the ring of the clap"""
    R=8+4.4*t; w=max(.7,1.8-.35*t); d=np.hypot((X_-x)*1.15,(Y_-y)*.92); a=np.arctan2(Y_-y,X_-x); m=abs(d-R)<w
    if t>1.5: m&=np.sin(a*6+t)>-.75+.5*(t-1.5)
    c[m]=P('wht',1); e=m&(d>R+w*.15); c[e]=P('saf',3 if t<2.2 else 2)
    if t<2:
        for i in range(8):
            u=(i+.5)/8*2*math.pi
            for r in np.arange(R+3,R+6+t): c[int(round(y+math.sin(u)*r)),int(round(x+math.cos(u)*r))]=P('saf',3 if t<1 else 2)
def people():
    O={}; X={}; beggar(O); poor(O); potman(O,X); pirate(O,X)
    return O,dict(hands=X,note='<who>_<move>, and _l: the same lit for the other side, drawn looking right, always flip it. pirate0_, pirate1_, pirate2_: after none, one, two hits. potman2_: without his hat')

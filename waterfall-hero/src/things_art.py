"""Draws every thing of the reactive world with all its states and pieces -> assets/things.png, things.json.  python3 things_art.py"""
import sys, json
from things_core import *
FIT=[]
# ============================================================================================ STONE
def slab(n,w,seed,cut,sub):
    hw=w//2; F=Facets(w+8,14,11,seed,8.,groups=[((cut-hw)/2,0),((cut+hw)/2,0)])
    base=poly([(-hw,-4),(-hw+1,-5),(hw-1,-5),(hw,-4),(hw,2),(hw-2,4.2),(hw-5,5),(-hw+6,5),(-hw+3,4.1),(-hw,1.5)]); R=int(math.hypot(hw,5))+3
    r=rng(seed); ch=minus(base,(-hw+1,5,4.4,3.3),(hw-9,5.6,3.3,2.4),(hw+.6,-4.8,3.4,2.6),(cut-7,5.6,2.6,1.8))
    ck=minus(ch,(cut+1,-5.6,2.6,2.2),(-hw+13,5.8,3.2,2.))
    lip=mosscap(base,8,seed,1.9,.75); M=(lip[0],np.minimum(lip[1],3.2)*(smooth(128,9,seed+2)>.36)); lp2=(topline(ck,8),M[1]*(smooth(128,4,seed+5)>.42))
    def post(a,c):                                # a hewn stone: one carved line along its length says "made by hands, can be lifted"
        k=c.m&(np.abs(c.v-2.)<.5)&(np.abs(c.u)<hw-3)&(a<16); a[k]=np.maximum(6,a[k].astype(int)-1)
    for suf,ins,cr,ms in (('',base,0,M),('_chip',ch,.35,M),('_crack',ck,1.,lp2)):
        b=Body(ins,stone(F,hw*1.5,7,ms,cr,.3,seed,hewn=(hw,5)),R,post=post); turn(n+suf,b,16,col=[-hw,-5,hw,5])
    P=pieces(n,ck,F,lambda k,c0:setc(stone(F,hw,7,lp2,0,.3,seed,hewn=(hw,5)),c0),R,16,names=[n+'_a',n+'_b'])
    for s in ('','_chip','_crack'): S[n+s]['pieces']=P
    FIT.append((n+'_crack',P))
    for q,(nm,cx,cy) in enumerate(P):             # halves into chunks
        G=Facets(w+8,14,11,seed,8.); m=sub; G.g=np.full(len(G.P),-1); half=F.g==q; x0,x1=((-hw,cut),(cut,hw))[q]
        for i in np.flatnonzero(half): G.g[i]=min(m-1,max(0,int((G.P[i,0]-x0)/(x1-x0)*m)))
        ins=lambda u,v,q=q,cx=cx,cy=cy:ck(u+cx,v+cy)&(F.g[F.at(u+cx,v+cy)[0]]==q)
        G.P=G.P-np.array([cx,cy]); G.g[G.g<0]=99; G2=G; keep=G2.g<99; G2.P,G2.N,G2.g=G2.P[keep],G2.N[keep],G2.g[keep]
        mm=(np.roll(lp2[0],-cx)-cy,np.roll(lp2[1],-cx))
        pp=pieces(nm,ins,G2,lambda k,c0:setc(stone(G2,9,7,mm,0,.3,seed,hewn=(hw,5)),c0,(cx,cy)),R,8,names=[f'{nm}{i+1}' for i in range(m)]); S[nm]['pieces']=pp; FIT.append((nm,pp))
def setc(w,c0,o=(0,0)): w.sh.c0=c0; w.sh.o=o; return w
def rock(n,rx,ry,seed,groups,cell,sunk,turns,mosskeep=.55,nv=9,tn=16):
    P=blob(rx,ry,seed,nv,.27); ins=poly(P); F=Facets(rx*2+8,ry*2+8,cell,seed,cell*.9); F.prune(ins,rx*2+8,ry*2+8,cell*cell*.3); F.split(groups,rx*2+8,ry*2+8,seed,ins); R=int(max(rx,ry)*1.12)+3
    M=mosscap(ins,ry+2,seed+1,2.6 if rx>8 else 1.4,mosskeep,-rx*.8,rx*.55); dirt=ry-sunk*.72
    for suf,cr in (('',0),)+((('_crack',1.),) if rx>8 else ()):
        turn(n+suf,Body(ins,stone(F,rx*1.1,ry*1.1,M,cr,.42 if rx>8 else .2,seed,dirt=dirt),R),tn,r=round((rx+ry)/2,1),col=[-rx,-ry,rx,ry],rooted=-(ry-sunk),sunk=sunk)
    pp=pieces(n,ins,F,lambda k,c0:setc(stone(F,rx*.62,ry*.62,M,0,.3,seed,dirt=dirt),c0),R,16,turns)
    for suf in ('',)+(('_crack',) if rx>8 else ()): S[n+suf]['pieces']=pp; FIT.append((n+suf,pp))
def stones():
    slab('slab48',48,11,3,3); slab('slab28',28,24,-1,2)
    for i,s in enumerate((5,9,14)): rock('rock12_'+'abc'[i],(6,7,6)[i],(6,5,6)[i],s,(3,2,3)[i],6.4,4,[8]*3,.35,7)
    for i,s in enumerate((21,28,33)): rock('rock20_'+'abc'[i],(10,12,10)[i],(10,9,11)[i],s,(4,3,4)[i],8.8,(7,6,7)[i],[16]*4,.5,8)
    for i,s in enumerate((43,48)): rock('rock34_'+'ab'[i],(17,19)[i],(16,15)[i],s,(6,5)[i],11.5,(11,10)[i],[16]*6,.5,9)
    # a hewn post with a collar
    F=Facets(14,32,7,61,7,groups=[(0,-8),(0,8)]); sh=poly([(-5,-13),(5,-13),(5,-9.5),(3.6,-8.6),(4,8),(5,9.5),(5,13),(-5,13),(-5,9.5),(-4,8),(-3.6,-8.6),(-5,-9.5)]); ck=minus(sh,(4.8,-1,2.2,2.6),(-5,3,1.8,2)); 
    def post(a,c):
        k=c.m&((np.abs(c.v+8.)<.5)|(np.abs(c.v-8.)<.5)); a[k]=7; k=c.m&(np.abs(c.u)<1.1)&(np.abs(c.v)<5)&(a>7)&(a<16)&((c.v.astype(int)%4)!=0); a[k]-=1
    for suf,i,cr in (('',sh,0),('_crack',ck,1.)): turn('post'+suf,Body(i,stone(F,7,22,None,cr,.3,61,hewn=(5,13)),16,post=post),16,col=[-5,-13,5,13])
    P=pieces('post',ck,F,lambda k,c0:setc(stone(F,6,10,None,0,.3,61,hewn=(5,13)),c0),16,16,names=['post_a','post_b']); S['post']['pieces']=S['post_crack']['pieces']=P; FIT.append(('post_crack',P))
# ============================================================================================ FIRE ON THINGS
CM=np.arange(256).astype(np.uint8)                # what every colour becomes when it is burnt
for s_,t_ in (([6,7,8,9,10,11,12],[20,20,21,7,22,8,23]),([16,17,18,19],[20,21,211,212]),([211,212,213,214],[20,20,21,211]),([227],[212]),([28,29,30,31,32,33],[20,21,211,212,213,213]),([24,25,26,27],[213,213,212,212]),([215,216,217],[21,215,216]),([230,231,232],[213,212,211]),([22,23],[20,21])): CM[s_]=t_
def charred(a,c,seed=3):
    k=c.m; a[k]=CM[a[k]]; n=noise(128,128,3,2,seed)[(c.v+64).astype(int)%128,(c.u+64).astype(int)%128]; k2=k&(c.up|c.lf); a[k2]=np.where(n[k2]>.6,27,np.where(n[k2]>.36,214,213)); k2=k&~(c.up|c.lf|c.dn|c.rt)&(n>.66); a[k2]=213      # ash on the edges
def embers(a,c,seed=3):
    charred(a,c,seed); n=noise(128,128,5,3,seed+1)[(c.v+64).astype(int)%128,(c.u+64).astype(int)%128]; d=np.abs(n-.5); x=(c.X+c.Y).astype(int); k=c.m&(d<.075); a[k]=30; k=c.m&(d<.04); a[k]=31; k=c.m&(d<.022); a[k]=196+x[k]%6
    k=c.m&(c.dn|c.rt)&(n>.45); a[k]=30
def chain_(*f):
    def g(a,c):
        for q in f: q and q(a,c)
    return g
# ============================================================================================ WOOD
TEETH=[0,2,-1,1.4,-2,.6,-.6,1.8]
def jag(at,amp=1.): return lambda v:at+amp*np.array(TEETH)[np.floor(v).astype(int)%8]
def tie(a,c,us,v0,v1,w=1.6):
    """rope wound around: pale, so the eye finds where a thing is held"""
    for q in us:
        k=c.m&(np.abs(c.u-q)<w)&(c.v>v0)&(c.v<v1); t=np.floor(c.v*1.+(c.u-q)*.6).astype(int)%2; a[k]=np.where(t[k]==0,227,214); k&=(c.rt|c.dn|(c.lit((c.u-q)/w,0)<-.35)); a[k]=213
def raftshade(seed,w=5.5):
    n=noise(128,64,9,1.3,seed); r=rng(seed); tone=[r.uniform(-.5,.55) for _ in range(40)]
    def sh(c):
        u,v=c.u,c.v; i=np.floor((u+66)/w).astype(int); f=(u+66)/w-i; g=n[(v*2+32).astype(int)%64,(u+64).astype(int)%128]; T=np.array(tone)[i%40]
        pl=2.65+T+c.lit((f-.5)*1.4,0)*.9+(g-.5)*.8-(f<.16)*2.-((np.abs(f-.55)<.12)&(np.abs(v+1)<.6))*1.                       # ends of the cross planks
        be=2.35+(g-.5)*2.6+c.lit(0,np.clip((v-2.)/1.5,-1,1))*1.; x=np.where(v<.5,pl,be); x=np.where((v>.4)&(v<1.5),x-.9,x)+np.where(v<-2.5,1.2+c.lit(0,-1)*1.,0)+c.e*.45
        return quant(c,x,'timber')
    return sh
def raft():
    ins=lambda u,v:((np.abs(u)<22)&(v>-3.5)&(v<.5))|((np.abs(u)<20)&(v>-1)&(v<3.5)); cut=jag(1,.8); tl=lambda a,c:tie(a,c,(-18,18),-3.6,3.6)
    ck=minus(ins,(1,-3.6,1.6,2.),(4,3.7,2.,1.6)); R=25
    def crackline(a,c): k=c.m&(np.abs(c.u-cut(c.v))<.8); a[k]=211; k=c.m&(np.abs(c.u-cut(c.v)-1)<.5); a[k]=np.where(c.D[k]<.6,227,214)
    for suf,i,p in (('',ins,tl),('_crack',ck,chain_(tl,crackline)),('_burn',ins,chain_(tl,embers)),('_char',ins,chain_(tl,charred))): turn('raft44'+suf,Body(i,raftshade(5),R,post=p),16,col=[-22,-4,22,3],eyes=[[-18,-3],[18,-3]])
    for suf,p in (('',tl),('_char',chain_(tl,charred))):
        P=pieces('raft44'+suf,ck,lambda u,v:(u>cut(v)).astype(int),lambda k,c0:raftshade(5),R,16,names=['raft44_a'+suf,'raft44_b'+suf]); halves(P,p); S['raft44'+suf]['pieces']=P
        if not suf: S['raft44_crack']['pieces']=P; FIT.append(('raft44_crack',P))
LAST={}
_turn=turn
def turn(name,b,n=16,**k): LAST[name]=(b,n); return _turn(name,b,n,**k)
import things_core; things_core.turn=turn
def halves(P,post):
    """lays ropes, soot or cut faces over pieces already made"""
    for nm,_,_ in P: b,n=LAST[nm]; b.post=post; S[nm]['frames']=b.strip(n)
def planks():
    for q,(s,w) in enumerate(((3,10),(4,10),(5,9))):
        n=noise(64,16,5,1.2,s+50); ins=minus(box(-w/2,-1.5,w/2,1.5),*([(w/2,-1.6,1.3,1.1)] if q==1 else [(-w/2,1.6,1.2,1.1)] if q==2 else [(99,99,1,1)]))
        def sh(c,n=n,q_=q): return quant(c,3.3+1.1*(c.up|c.lf)+(n[(c.v*2+8).astype(int)%16,(c.u+32).astype(int)%64]-.5)*1.6+c.lit(0,np.clip(c.v,-1,1))*1.5+c.e*.3-((np.abs(np.abs(c.u)-3.2)<.6)&(np.abs(c.v)<.6))*1.5-2.2*(c.u>3.6)-1.2*(c.v>.6)-.5*q_,'timber')
        nm='bplank_'+'abc'[q]; turn(nm,Body(ins,sh,8),16,col=[-5,-2,5,1]); turn(nm+'_char',Body(ins,sh,8,post=charred),16,col=[-5,-2,5,1])
        if q==0: P=pieces(nm,ins,lambda u,v:(u>jag(0,.8)(v)).astype(int),lambda k,c0:sh,8,8,names=['bplank_l','bplank_r']); S[nm]['pieces']=P; FIT.append((nm,P))
def caps(*A):
    """branches and roots: tapering strokes. gives mask, cross direction and which stroke"""
    A=np.array(A,float)
    def f(u,v):
        best=np.full(u.shape,9.); N=np.zeros(u.shape+(2,)); I=np.full(u.shape,-1)
        for i,(x0,y0,w0,x1,y1,w1) in enumerate(A):
            dx,dy=x1-x0,y1-y0; t=np.clip(((u-x0)*dx+(v-y0)*dy)/(dx*dx+dy*dy),0,1); ex,ey=u-x0-t*dx,v-y0-t*dy; w=w0+(w1-w0)*t; d=np.hypot(ex,ey)/w; k=d<np.minimum(best,1); best=np.where(k,d,best); N[...,0]=np.where(k,ex/w,N[...,0]); N[...,1]=np.where(k,ey/w,N[...,1]); I=np.where(k,i,I)
        return best<1,N,I
    return f
def barkshade(f,seed,ramp='timber',base=1.55,gain=1.5,lo=0,hi=3,sx=2.,sy=9.):
    n=noise(128,128,sx,sy,seed)
    def sh(c): m,N,I=f(c.u,c.v); return quant(c,base+c.lit(N[...,0],N[...,1])*gain+(n[(c.v+64).astype(int)%128,(c.u+64).astype(int)%128]-.5)*1.7+c.e*.3,ramp,lo,hi)
    return sh
def polyl(P,w0,w1):
    n=len(P)-1; return [(P[i][0],P[i][1],w0+(w1-w0)*i/n,P[i+1][0],P[i+1][1],w0+(w1-w0)*(i+1)/n) for i in range(n)]
PINE_H=60
def pinefun(seed=7,H=PINE_H,foot=8,W=15.5,nt=7):
    """layered boughs; gives mask and light value; h counts up from the ground"""
    r=rng(seed); T=[]; top=H
    for k in range(nt):
        t=k/(nt-1); b=H-7-(H-7-foot)*(t**.93); w=3+(W-3)*(t**.85)*r.uniform(.93,1.06); T.append((b,min(H,b+10+5*t),w*r.uniform(.92,1.05),w*r.uniform(.92,1.05),r.uniform(0,9)))
    n1_=noise(128,128,2.2,1.5,seed+1); n2=noise(128,128,4.5,3,seed+2)
    def f(u,h):
        own=np.full(u.shape,-1); S_=np.zeros(u.shape); sh_=np.full(u.shape,9.); A=np.abs(u); iu,ih=(u+64).astype(int)%128,(h+20).astype(int)%128; z=n1_[ih,iu]
        for k,(b,t,wl,wr,p) in enumerate(T):
            w=np.where(u<0,wl,wr); d=np.clip(A/w,0,1.5); tooth=((np.floor(u*.5+p*3)%3)-1)*.9+(z-.5)*1.5; edge=b+2.2-3.6*d**1.6+tooth*(d>.1); s=(h-edge)/(t-edge); lim=w*np.clip(1-s,0,1)**.8*(1+(z-.5)*.22)+.8
            k_=(s>=0)&(s<=1)&(A<lim)&(own<0); own[k_]=k; S_[k_]=s[k_]; near=(own<0)&(A<w); sh_=np.where((edge-h>0)&(A<w*.95),np.minimum(sh_,edge-h),sh_)
        return own,S_,sh_,n2[ih,iu],z
    f.T=T; return f
PF=pinefun()
def pineshade(f,trunk,char=False):
    def sh(c):
        h=-c.v2; own,s,shd,n2,z=f(c.u2,h); W=np.array([max(t[2],t[3]) for t in f.T]); w=W[np.clip(own,0,None)]; q=c.u2/w
        v=2.05+c.lit(q,-.25)*1.55+(z-.5)*2.1+(n2-.5)*1.5-np.clip(1.6-shd*.55,0,1.5)*(own>0)+(.35-s)*.9+c.e*.45; a=quant(c,v,'needle')
        tr=own<0; m,N,I=trunk(c.u2,c.v2); t=quant(c,1.6+c.lit(N[...,0],N[...,1])*1.5+(z-.5)*1.4-np.clip(1.6-shd*.4,0,1.5),'timber',0,3); return np.where(tr,t,a)
    return sh
def warp(c,bend=0,ox=0,oy=0):
    h=np.clip(-(c.v+oy),0,80); c.u2=c.u+ox-bend*(h/60.)**1.7*3.3; c.v2=c.v+oy+abs(bend)*(h/60.)**2*.35; return c.u2,c.v2
def standing(name,inside2,shade,W,H,below=3,bends=9,amp=1.,ms=90,post=None,**k):
    """frames of a plant that bends, foot = anchor"""
    F=[]; R=max(W,H)+4
    for b in range(bends):
        c=Ctx(R,0); warp(c,(b-bends//2)*amp); m=inside2(c.u2,c.v2)&(c.v<below); c.edges(m); a=np.where(m,shade(c),255).astype(np.uint8); post and post(a,c); F.append(a)
    return reg(name,F,R,R,ms,False,**(dict(bends=bends) if bends>1 else {}),**k)
def pines():
    trunk=caps((0,4,2.9,0,-8,2.1),(0,-8,2.1,0,-46,.8)); foot=caps((0,4,2.9,0,-8,2.1),(0,-8,2.1,0,-46,.8),(-1,0,1.6,-4.6,3.4,.7),(1,0,1.6,4.8,3.4,.7))
    def ins(tr,cut=99): return lambda u,v:((PF(u,-v)[0]>=0)|tr(u,v)[0])&(v<cut)
    sh=pineshade(PF,foot); base=ins(foot)
    def notch(k): return minus(base,(3.4,-6,2.+k,1.7+.5*k),*([(-3.4,-5.4,2.6,1.6)] if k>1 else []))
    def raw(k):
        def p(a,c): m=c.m&(c.v>-9.4)&(c.v<-3.4)&(np.abs(c.u)<4)&((np.hypot((c.u-3.4)/(2.+k+1.3),(c.v+6)/(1.7+.5*k+1.2))<1)|((k>1)&(np.hypot((c.u+3.4)/3.8,(c.v+5.4)/2.7)<1))); a[m]=np.where(c.D[m]<.5,227,31)
        return p
    for nm,i,p in (('pine',base,None),('pine_cut1',notch(1),raw(1)),('pine_cut2',notch(1.7),raw(2))): standing(nm,i,sh,24,64,4,9,1.,90,p,height=60)
    # felled: centre of mass 24 above the foot, cut at -6
    CY=-27; tr2=caps((0,-6,2.3,0,-46,.8))
    def whole(tr,cut,extra=None):
        def i(u,v): return ((PF(u,-v)[0]>=0)|tr(u,v)[0]|(extra(u,v)[0] if extra else False))&(v<cut)
        return i
    def wr(s): 
        def g(c): c.u2,c.v2=c.u,c.v; return s(c)
        return g
    def cutface(a,c): k=c.m&(c.v>-7.6)&(c.v<-5.)&(np.abs(c.u)<3); a[k]=np.where(c.D[k]<.55,227,31)
    def piv(y): return [[round(-(y-CY)*math.sin(math.radians(t))),round((y-CY)*math.cos(math.radians(t)))] for t in angles(32)]
    turn('pine_fell',Body(whole(tr2,-5),wr(pineshade(PF,tr2)),36,0,CY,post=cutface),32,pivot=piv(-6),col=[-14,-33,14,21],trunk=[0,-5,0,21])
    roots=sum([polyl(p,w,.55) for p,w in (([(0,1),(-5,3),(-10,2.5),(-14,5)],1.9),([(0,2),(-4,6),(-8,8),(-10,12)],1.8),([(0,2),(0,7),(1.5,11),(0,15)],1.9),([(0,2),(5,5),(8,10),(12,12)],1.8),([(0,1),(6,2.5),(11,2),(14,4.5)],1.7),([(-4,6),(-2,10),(-4,14)],1.),([(6,6),(5,11),(7,14)],1.))],[])
    rt=caps((0,4,2.9,0,-8,2.1),(0,-8,2.1,0,-46,.8),*roots); clod=lambda u,v:((u/8.5)**2+((v-4.5)/5.2)**2+(noise(64,64,3,3,9)[(v+32).astype(int)%64,(u+32).astype(int)%64]-.5)*1.1<1)&(v>1.2)
    def earth(a,c):
        k=c.m&clod(c.u,c.v); n=noise(64,64,3,2.4,19)[(c.v+32).astype(int)%64,(c.u+32).astype(int)%64]; x=quant(c,1.9+c.lit(c.u/8,(c.v-4)/5)*1.2+(n-.5)*2.6+c.e*.5,'earth'); r=rt(c.u,c.v)[0]&(n>.47); k&=~r; a[k]=x[k]
        g=c.m&(c.v>0)&(c.v<2.4)&(np.abs(c.u)<7)&(np.abs(c.u)>2.4); a[g]=np.where(c.lit(0,-1)[g] if False else (c.up|c.lf)[g],19,17)
    i2=lambda u,v:whole(rt,99)(u,v)|clod(u,v); turn('pine_pulled',Body(i2,wr(pineshade(PF,rt)),48,0,CY+4,post=earth),32,pivot=[[round(-(0-CY-4)*math.sin(math.radians(t))),round((0-CY-4)*math.cos(math.radians(t)))] for t in angles(32)],col=[-14,-37,14,36],trunk=[0,-5,0,23])
    bt=caps((0,0,2.4,0,-46,.8),*sum([polyl(p,1.,.5) for p in ([(0,-12),(-5,-10),(-9,-11)],[(0,-15),(6,-14),(9,-16)],[(0,-22),(-6,-21),(-8,-23)],[(0,-26),(5,-26)],[(0,-32),(-4,-32)],[(0,-36),(3,-37)])],[]))
    turn('pine_burnt',Body(lambda u,v:bt(u,v)[0]&(v<-5),barkshade(bt,4),30,0,-25,post=charred),16,pivot=[[round(-19*math.sin(math.radians(t))),round(19*math.cos(math.radians(t)))] for t in angles(16)]); turn('pine_burning',Body(lambda u,v:bt(u,v)[0]&(v<-5),barkshade(bt,4),30,0,-25,post=embers),16)
    b2=caps((0,3,2.8,0,-46,.8),*sum([polyl(p,1.,.5) for p in ([(0,-12),(-5,-10),(-9,-11)],[(0,-15),(6,-14),(9,-16)],[(0,-22),(-6,-21),(-8,-23)],[(0,-26),(5,-26)],[(0,-32),(-4,-32)],[(0,-36),(3,-37)])],[])); standing('pine_stand_char',lambda u,v:b2(u,v)[0],lambda c:(setattr(c,'u',c.u),barkshade(b2,4)(c))[1],14,50,4,1,0,100,charred)
    rb=caps(*[(a,b-6,w,x,y-6,z) for a,b,w,x,y,z in roots],(0,-9,2.5,0,-2,2.6)); cl2=lambda u,v:clod(u,v+6)
    def e2(a,c): c.v=c.v+6; earth(a,c); c.v=c.v-6; k=c.m&(c.v<-7.4)&(np.abs(c.u)<3); a[k]=np.where(c.D[k]<.55,227,31)
    turn('rootball',Body(lambda u,v:rb(u,v)[0]|cl2(u,v),barkshade(rb,5),18,post=e2),16,r=9,col=[-10,-8,10,8])
    # stump: the cut shows its rings
    st=caps((0,4,3.,0,-5,2.6),(-1,0,1.8,-5,3.4,.8),(1,0,1.8,5.2,3.4,.8))
    def rings(a,c): e=(c.u/3.3)**2+((c.v+5.5)/1.7)**2; k=e<1; a[k]=np.where(e[k]>.72,30,np.where((e[k]>.28)&(e[k]<.5),31,227)); c.m|=k
    for suf,p in (('',rings),('_char',chain_(rings,charred))): standing('stump'+suf,lambda u,v:st(u,v)[0]&(v>-5.5),lambda c:barkshade(st,4)(c),8,10,4,1,0,100,p,col=[-3,-6,3,0])
def logs():
    w=22; n=noise(128,64,10,1.5,8); mo=mosscap(box(-w,-4,w,4),6,77,1.6,.45)
    ins=lambda u,v:((np.abs(v)<4)&(u>-w+ (np.abs(v)>2.6))&(u<w-1-(np.abs(v)>2.6)))|(((u-w+2)/2.2)**2+(v/3.7)**2<1)|(((u+7)/2.)**2+((v+4.2)/1.8)**2<1)|(((u-9)/1.8)**2+((v-4.)/1.6)**2<1)
    def sh(c):
        q=np.clip(c.v/4,-1,1); v=2.15+c.lit(0,q)*1.8+(n[(c.v*2+32).astype(int)%64,(c.u+64).astype(int)%128]-.5)*2.1+c.e*.35; a=quant(c,v,'timber',0,3); T,G=mo; k=np.clip((c.u+64).astype(int),0,127); d=c.v-T[k]; mm=(d<G[k])&(c.u<w-4); a=np.where(mm,np.where((d<1.2)&(c.up|c.lf),19,np.where(d<2,18,17)),a)
        e=((c.u-w+2.2)/2.4)**2+(c.v/3.8)**2; a=np.where(e<1,np.where(e>.7,30,np.where((e>.2)&(e<.42),31,227)),a); k=(np.hypot(c.u+7,(c.v+4.9)*1.2)<.9); return np.where(k,227,a)
    for suf,p in (('',None),('_burn',embers),('_char',charred)): turn('log'+suf,Body(ins,sh,26,post=p),16,col=[-22,-4,22,4])
    cut=jag(-1,.75)
    def rawend(a,c): k=c.m&(np.abs(c.u-cut(c.v))<1.6); a[k]=np.where(c.D[k]<.6,227,31)
    for suf,p in (('',rawend),('_char',charred)):
        P=pieces('log',ins,lambda u,v:(u>cut(v)).astype(int),lambda k,c0:sh,26,16,names=['log_a'+suf,'log_b'+suf]); halves(P,p); S['log'+suf]['pieces']=P
    FIT.append(('log',S['log']['pieces'])); S['log_burn']['pieces']=S['log_char']['pieces']
    # torn boughs
    for q,(L,s) in enumerate(((18,1),(14,2),(12,3))):
        r=rng(s+70); tr=caps((-L/2,1,1.1,L/2-3,-1,.5)); nn=noise(64,64,2,1.6,s+80)
        def ins_(u,v,L=L,tr=tr,nn=nn): t=(u+L/2)/L; w=3.6*np.clip(np.sin(np.clip(t*1.05,0,1)**.8*math.pi),0,1)**.6; return tr(u,v)[0]|((t>.12)&(t<1)&(np.abs(v)<w*(.55+.9*nn[(v+32).astype(int)%64,(u+32).astype(int)%64])))
        def sh_(c,tr=tr,nn=nn): z=nn[(c.v+32).astype(int)%64,(c.u+32).astype(int)%64]; a=quant(c,2.1+c.lit(0,c.v/3.)*1.3+(z-.5)*2.6+c.e*.4,'needle'); return np.where(tr(c.u,c.v)[0]&(z<.45),213,a)
        turn('branch_'+'abc'[q],Body(ins_,sh_,L//2+4),8)
# ============================================================================================ ROPES, CHAINS, VINES
def half(name,draw,L,n=16,R=10,**k):
    """segments: from the anchor outwards, 0..180 degrees"""
    F=[]; A=[round(t/2,3) for t in angles(2*n)[:n*2]][:n] if False else [t for t in angles(32) if t<180]
    for t in A: c=Ctx(R,t); a=cv(2*R,2*R); draw(a,c); F.append(a)
    return reg(name,F,R,R,half=len(F),len=L,**k)
def ropes():
    def rope(c0,c1,c2,L=6):
        def f(a,c):
            m=(c.u>-.6)&(c.u<L+.6)&(np.abs(c.v)<1.02); t=np.floor((c.u+c.v*.9+60)/1.5).astype(int)%2; s=c.lit(0,np.sign(c.v)); a[m]=np.where(t[m]==0,np.where(s[m]>0,c0,c1),np.where(s[m]>0,c1,c2))
        return f
    half('rope',rope(227,214,213),6); half('rope_char',rope(213,212,20),6)
    def rb(a,c): rope(30,212,20)(a,c); m=(a!=255)&(((c.u*2).astype(int)%5)<2); a[m]=196+(c.X+c.Y)[m].astype(int)%6
    half('rope_burn',rb,6)
    def ends(c0,c1,c2):
        fr=caps((0,0,1.1,3,0,1.1),(3,-.4,.7,7,-2.2,.45),(3,0,.7,8,.3,.45),(3,.4,.7,6.4,2.4,.45)); 
        return Body(lambda u,v:fr(u,v)[0],lambda c:np.where((np.floor((c.u+c.v+60)/1.5).astype(int)%2==0)&(c.u<3.5),c1,np.where(c.e>-.3,c0,c1)),11,clean=False)
    turn('rope_end',ends(227,214,213)); turn('rope_end_char',ends(30,212,20))
    kn=art_(".ab..\nabbc.\nbaabc\ncbbcd\n.ccd.",dict(a=227,b=214,c=213,d=212)); reg('rope_knot',[kn],2,2); reg('rope_knot_char',[CM[kn]],2,2)
    def ch(edge):
        def f(a,c):
            q=np.hypot((c.u-2.5)/3.1,c.v/1.9); m=((q<1.08)&(q>.5)) if not edge else ((np.abs(c.v)<.75)&(c.u>-.5)&(c.u<5.5)); l=c.lit((c.u-2.5)/3,c.v/1.5); a[m]=np.where(l[m]>.25,26,np.where(l[m]>-.25,10,8)) if not edge else np.where(l[m]>0,26,9)
        return f
    half('chain_a',ch(0),5,R=8); half('chain_b',ch(1),5,R=8)
    for q in range(3):
        def vf(a,c,q=q):
            m=(np.abs(c.v)<.62)&(c.u>-.6)&(c.u<6.6); a[m]=np.where(c.D[m]<.5,17,18); 
            for lu,lv,s in (((1.5,1.6,1),(4.6,-1.7,1)),((3.,-1.8,1),),((.8,-1.6,1),(3.4,1.9,1),(5.6,-1.2,0)))[q]:
                d=np.abs(c.u-lu)*.8+np.abs(c.v-lv); k=d<1.45; l=c.lit((c.u-lu),(c.v-lv)); a[k]=np.where(l[k]>.35,19,np.where(l[k]>-.5,18,17))
        half('vine_'+'abc'[q],vf,6)
    def vc(a,c): m=(np.abs(c.v)<.62)&(c.u>-.6)&(c.u<6.6); a[m]=np.where(c.D[m]<.4,212,21)
    half('vine_char',vc,6)
    vt=caps((0,0,.7,5,0,.5)); turn('vine_tip',Body(lambda u,v:vt(u,v)[0]|(np.abs(u-4.2)*.6+np.abs(v)*1.1<1.9)|(np.abs(u-1.4)+np.abs(v-1.3)<1.3),lambda c:quant(c,2.1+c.lit((c.u-4)/2,c.v/1.5)*1.2+c.e*.4,'moss'),9,clean=False))
def art_(t,m):
    R=t.strip('\n').split('\n'); c=cv(max(map(len,R)),len(R))
    for j,r in enumerate(R):
        for i,ch in enumerate(r):
            if ch in m: c[j,i]=m[ch]
    return c
# ============================================================================================ PLANTS: every blade is a drawn line, so it can lean
def blades(name,B,cols,W,H,heads=None,amp=1.,cut=3,bends=9):
    """B: (x,length,lean,tone). Draws the 9 leaning frames, the stubble and the burnt one"""
    R=max(W,H)+14
    def fr(b,cutto=None,burn=False):
        a=cv(2*R,2*R)
        for q,(x,L,lean,tone) in enumerate(B):
            n=L if cutto is None else min(L,cutto+(q*7)%3); k=lean+b*amp; pts=[]
            for t in range(int(n)+1):
                s=t/L; yy=t-abs(k)*.55*s*s*L*.25; xx=x+k*s*s*L*.42; pts.append((xx,yy,s))
            for xx,yy,s in pts:
                X,Yy=int(round(R+xx)),int(round(R-1-yy)); c=cols[min(len(cols)-1,int(s*len(cols)*.999+tone))] 
                if burn: c=[20,21,211,213][min(3,int(s*3.9))]
                if 0<=X<2*R and 0<=Yy<2*R: a[Yy,X]=c
                if heads and heads[1]>1 and s<.55: a[Yy,min(2*R-1,X+1)]=cols[0] if not burn else 20
            if cutto is not None and L>cutto and not burn: xx,yy,_=pts[-1]; a[int(round(R-1-yy)),int(round(R+xx))]=26 if q%2 else 19
            if heads and cutto is None: heads[0](a,int(round(R+pts[-1][0])),int(round(R-1-pts[-1][1])),q,burn,k)
        return a
    m=bends//2; reg(name,[fr(b-m) for b in range(bends)],R,R,70,False,bends=bends,height=max(l for _,l,_,_ in B)); reg(name+'_cut',[fr(0,cut)],R,R); reg(name+'_char',[fr(-.3,max(2,cut+1),True)],R,R)
def plants():
    G=[16,17,18,18,19]; G2=[17,18,19,19]
    for q,(w,lo,hi,n) in enumerate(((10,4,8,8),(14,5,11,11),(18,4,9,13),(12,7,14,9),(22,5,12,17),(8,3,6,6))):
        r=rng(q+300); B=[]
        for i in range(n): x=-w/2+w*(i+r.random()*.8)/n; L=r.uniform(lo,hi)*(1-.35*abs(x)/(w/2)); B.append((x,max(3,L),x/w*1.1+r.uniform(-.35,.35),r.uniform(-.7,.5)))
        r.shuffle(B); blades('grass_'+'abcdef'[q],B,G if q%2 else G2,w,hi,None,.62)
    def cat(a,X,Yy,q,burn,k):
        if q%2: return
        s=1 if k>1.5 else -1 if k<-1.5 else 0
        for t in range(8):
            x=X+(s if t<4 and abs(k)>1 else 0); y=Yy+t-3
            for d,c in ((0,214),(1,213),(2,212)): a[y,x+d-1]=c if not burn else (20 if d else 212)
        a[Yy-4,X+s]=214 if not burn else 20; a[Yy-5,X+s]=213 if not burn else 20
    for q,(n,w,h) in enumerate(((5,12,30),(7,16,26),(3,8,34))):
        r=rng(q+330); blades('reed_'+'abc'[q],[(-w/2+w*i/(n-1),h*r.uniform(.72,1.),r.uniform(-.4,.5),r.uniform(-.5,.3)) for i in range(n)],[16,17,17,18,18],w,h,(cat,1),.5,5)
    def fl(k):
        def f(a,X,Yy,q,burn,_):
            if burn: a[Yy,X]=213; return
            if k==0: P=((0,-1,231),(-1,0,230),(1,0,232),(0,1,232),(0,0,32),(-1,-1,231),(1,-1,231),(0,-2,230))      # rose star
            elif k==1: P=((0,0,216),(-1,0,217),(1,0,216),(0,-1,217),(-1,1,217),(0,1,216),(1,1,215),(-1,2,217),(1,2,216),(0,3,230))      # blue bell
            else: P=((0,0,31),(-1,0,32),(1,0,31),(0,-1,33),(0,1,30),(-1,-1,32),(1,1,30))                 # gold button
            for dx,dy,c in P: a[Yy+dy,X+dx]=c
        return f
    for q,(n,w,h) in enumerate(((3,10,12),(4,11,15),(5,13,9))):
        r=rng(q+360); B=[(-w/2+w*i/(n-1),h*r.uniform(.7,1.),r.uniform(-.5,.5),0) for i in range(n)]; blades('flower_'+'abc'[q],B,[17,18,18],w,h,(fl(q),1),.6)
    for q in range(3):
        F=[]
        for t in range(8):
            a=cv(9,9); fl(q)(a,4,4,0,False,0); F.append(np.rot90(a,-(t//2)) if t%2==0 else np.rot90(a,-(t//2))[::-1] if q!=1 else np.rot90(a,-(t//2)))
        reg('flower_head_'+'abc'[q],F,4,4,turn=8)
    for q,(n,l,s) in enumerate(((6,15,2),(5,11,5))):
        F=[]; R=24
        def fern(b,burn=False,cut=None):
            a=cv(48,48); r=rng(s)
            for k in range(n):
                an=-1+2*k/(n-1)+r.uniform(-.12,.12); L=l*r.uniform(.75,1.1)
                for t in range(int(L if cut is None else min(L,cut))):
                    u=t/L; X_=an*L*.95*u+b*u*u*L*.2; Y_=-L*.95*(u-.72*u*u*abs(an+b*.12)-.1*u); c=(19 if an<-.1 and u>.35 else 18) if an<.25 else 17
                    if burn: c=212 if u>.5 else 20
                    for dx,dy,cc in [(0,0,c)]+([(-(z*(.3 if an<0 else -.3)),z,max(16,c-1) if not burn else 20) for z in range(1,int(3.4*(1-u)+1.3))] if t%2==0 and 1<t<L-1 else []):
                        x,y=int(round(R+X_+dx)),int(round(R-1+Y_+dy))
                        if y<R: a[y,x]=cc
            return a
        nm='fern_'+'ab'[q]; reg(nm,[fern(b-4) for b in range(9)],R,R,80,False,bends=9,height=l); reg(nm+'_cut',[fern(0,False,4)],R,R); reg(nm+'_char',[fern(0,True,8)],R,R)
    for q,L in enumerate((7,5)): f=caps((-L/2,.3,.75,L/2,-.3,.4)); turn('blade_'+'ab'[q],Body(lambda u,v,f=f:f(u,v)[0],lambda c:np.where(c.u>0,19,18) if True else 0,7,clean=False),8)
    rt=caps((-5,0,1.6,3,0,1.6),(3,0,.6,6,0,.5),(-9,0,.6,-5,0,.6)); turn('reed_top',Body(lambda u,v:rt(u,v)[0],lambda c:np.where(c.u<-6,17,quant(c,2.1+c.lit(0,c.v/1.6)*1.3,'timber',0,3)),12,clean=False),8)
def rose(c,v): return np.array([21,215,228,232,231,230],np.uint8)[np.clip(np.floor(v+c.D*.7-.25),0,5).astype(int)]
def shrooms():
    SP=((-9,-6,2.6,1.6),(0,-9.4,3.,1.7),(8,-5,2.2,1.5),(-3.5,-3.6,1.7,1.2),(13,-1.8,1.4,1.),(-14,-1.6,1.4,1.),(4.3,-2.2,1.2,.9))
    def capfun(rx,ry,lip=3.): return lambda u,v:(((u/rx)**2+(v/ry)**2<1)&(v<=0))|(((u/rx)**2+(v/lip)**2<1)&(v>0))
    def capshade(rx,ry,lip=3.):
        def sh(c):
            uu,vv=c.u,c.v; a=rose(c,2.75+c.lit(uu/rx,(vv+ry*.35)/ry)*2.1+c.e*.4)
            for x,y,p,q in SP:
                e=((uu-x*rx/18)/p)**2+((vv-y*ry/12)/q)**2; a=np.where(e<1,np.where(e<.5,24,25),np.where((e<1.5)&(c.lit(uu-x*rx/18,vv-y*ry/12)<0),228,a))
            g=(vv>.2)&((uu/(rx-1.5))**2+(vv/max(.6,lip-.4))**2<1); return np.where(g,np.where((np.floor(uu).astype(int)%3==0),215,218+(np.abs(uu)*.5).astype(int)%8),a)
        return sh
    def whole(rx,ry,h,lean=0,lip=3.,bulge=0):
        R=34; c=Ctx(R,0); k=np.clip(-c.v/h,0,1); u=c.u-lean*k**1.5; w=3.4+1.2*(1-k)**2+bulge*np.sin(k*math.pi); st=(np.abs(u)<w)&(c.v<0)&(c.v>-h-1); a=cv(68,68); c.edges(st); q=np.clip(u/w,-1,1)
        a[st]=np.array([212,215,216,217,26,25],np.uint8)[np.clip(np.floor(2.6+c.lit(q,0)*2.+c.D*.7-(c.v<-h+3)*1.3-.3),0,5).astype(int)][st]
        rg=st&(np.abs(c.v+h*.55)<.6); a[rg]=217; c.v=c.v+h; c.u=c.u-lean*1.0; m=capfun(rx,ry,lip)(c.u,c.v-(c.u*lean*.03)); c.edges(m); a[m]=capshade(rx,ry,lip)(c)[m]; return a
    reg('shroom',[whole(18,12,14),whole(19,10,12,0,3,.6),whole(20,8,9,0,2.6,1.5),whole(21,6.3,6,0,2.,2.6),whole(16,14,17,0,3.5,-.4),whole(18,12,14,-4),whole(18,12,14,4)],34,34,60,False,height=26,note='0 rest, 1-3 squashed, 4 stretched, 5 left, 6 right')
    S['shroom']['top_y']=[-26,-22,-17,-12,-31,-26,-26]
    ins=lambda u,v:capfun(18,12)(u,v-4); 
    def sh(c): c.v=c.v-4; r=capshade(18,12)(c); c.v=c.v+4; return r
    turn('shroom_cap',Body(ins,sh,22),16,r=12,col=[-18,-8,18,7])
    sm=caps((0,-7,3.4,0,6,4.2)); turn('shroom_stem',Body(lambda u,v:sm(u,v)[0]&(np.abs(v)<7),lambda c:np.array([212,215,216,217,26,25],np.uint8)[np.clip(np.floor(2.6+c.lit(c.u/4,0)*2.+c.D*.7-.3+c.e*.5),0,5).astype(int)],10),8)
    a=whole(18,12,14); b=cv(68,68); b[34-5:34]=a[34-5:34]; b[28,31:37]=[26,25,24,25,26,217]; reg('shroom_stub',[b],34,34)
    a=whole(15,8,10,2,2.); c=Ctx(34,0); c.edges(a!=255); charred(a,c); reg('shroom_char',[a],34,34)
# ============================================================================================ CRYSTAL
def prisms(A):
    """A: (x0,y0,x1,y1,w) foot and tip. Six sided rods: a lit face, a dark face, a bright ridge and a cut tip"""
    def f(u,v):
        I=np.full(u.shape,-1); q_=np.zeros(u.shape); t_=np.zeros(u.shape); n=np.zeros(u.shape+(2,))
        for i,(x0,y0,x1,y1,w) in enumerate(A):
            L=math.hypot(x1-x0,y1-y0); ax,ay=(x1-x0)/L,(y1-y0)/L; px,py=-ay,ax; t=(u-x0)*ax+(v-y0)*ay; d=((u-x0)*px+(v-y0)*py); tip=w*1.7; ww=np.where(t<L-tip,w*(.82+.18*np.clip(t/L*2,0,1)),w*np.clip((L-t)/tip,0,1)); k=(t>-.5)&(t<L)&(np.abs(d)<ww)
            I[k]=i; q_[k]=(d/np.maximum(ww,.6))[k]; t_[k]=(t/L)[k]; n[k]=(px,py)
        return I,q_,t_,n
    return f
def prismshade(f,glow=0.,crack=None,phase=0):
    nz=noise(128,128,3,3,31)
    def sh(c):
        I,q,t,n=f(c.u,c.v); s=c.lit(n[...,0],n[...,1]); side=np.where(q<.18*np.where(s<0,1,-1),-1,1)*1.; l=side*s; z=nz[(c.v+64).astype(int)%128,(c.u+64).astype(int)%128]
        bk=(I>=0)&((np.roll(I,1,1)>I)|(np.roll(I,-1,1)>I)|(np.roll(I,1,0)>I)|(np.roll(I,-1,0)>I)); v=1.75+l*1.75+(t-.5)*.7+(z-.5)*.25+glow*1.1+c.e*.35-bk*1.6; r=np.array([215,216,216,217,217,230],np.uint8); a=r[np.clip(np.floor(v+c.D*.8-.2),0,5).astype(int)]
        rid=(np.abs(q-.18*np.where(s<0,1,-1))<.17)&(t<.97); a=np.where(rid&((c.D<.3+.3*glow)|(t>.55))&~bk,218+(t*9+I*3+phase).astype(int)%8,a); a=np.where((I>=0)&(z>.86-.16*glow)&(t>.2),218+((c.X+c.Y)*.5).astype(int)%8,a)
        if glow>=2: a=np.where(c.D<.55,230,np.where(a==215,217,a))
        if crack:
            d=np.abs((c.u*.7+c.v*1.3+nz[(c.v*.6+64).astype(int)%128,(c.u*.6+64).astype(int)%128]*9)%11-5); a=np.where(d<.7,215,np.where((d<1.5)&(c.D<.6),230,a))
        return a
    return sh
def crystals():
    FL=[(-9,2,-17,-12,2.5),(10,2,18,-15,2.6),(-4,2,-10,-23,3.1),(7,2,12,-22,2.9),(1,2,1.5,-32,3.8),(4,2,6,-10,2.2),(-6,2,-6.5,-9,2.2)]; F2=[(-4,2,-10,-11,2.3),(6,2,12,-13,2.4),(1,2,0,-20,3.1),(4,2,5,-8,2.)]
    HG=[(-9,-2,-17,13,2.5),(10,-2,17,15,2.5),(-5,-2,-9,22,2.8),(6,-2,10,24,2.9),(0,-2,1,34,3.7),(-3,-2,-3.5,11,2.1)]
    for nm,A,foot in (('crystal_floor',FL,1),('crystal_floor2',F2,1),('crystal_hang',HG,-1)):
        f=prisms(A); R=37 if nm!='crystal_floor2' else 24; ins=lambda u,v,f=f,foot=foot:(f(u,v)[0]>=0)&((v<0) if foot>0 else (v>0)); ex=dict(rooted=0,col=[int(min(p[2]-p[4] for p in A)),int(min(0,min(p[3] for p in A))),int(max(p[2]+p[4] for p in A)),int(max(0,max(p[3] for p in A)))])
        reg(nm,[Body(ins,prismshade(f,g,phase=i*2),R).draw() for i,g in enumerate((0,.45,.95,2.1))],R,R,90,False,**ex); reg(nm+'_crack',[Body(ins,prismshade(f,.1,True),R).draw()],R,R,**ex)
        P=pieces(nm,ins,lambda u,v,f=f:f(u,v)[0],lambda k,c0,f=f:prismshade(f,.25),R,16); S[nm]['pieces']=S[nm+'_crack']['pieces']=P; FIT.append((nm,P))
        st=[(x0,y0,x0+(x1-x0)*.28,y0+(y1-y0)*(.22+.09*(i%3)),w*.95) for i,(x0,y0,x1,y1,w) in enumerate(A)]; g=prisms(st); rk=Facets(40,16,6,71)
        def si(u,v,g=g,foot=foot): return ((g(u,v)[0]>=0)|((u/(15 if R>30 else 9))**2+(v/3.4)**2<1))&((v<0) if foot>0 else (v>0))
        def ss(c,g=g): return np.where(g(c.u,c.v)[0]>=0,prismshade(g,.3)(c),stone(rk,14,5,None,0,-.2,71)(c))
        reg(nm+'_stub',[Body(si,ss,R).draw()],R,R)
    L=[(0,9,0,-9,4.)]; g=prisms(L); turn('crystal_lamp',Body(lambda u,v:g(u,v)[0]>=0,prismshade(g,.55),12),16,r=6,col=[-4,-9,4,9],mass=100)
    for q,(h,w) in enumerate(((9,2.6),(7,2.),(5,1.8),(4,1.3))): p=prisms([(0,h/2,.4,-h/2,w)]); turn('shard_'+'abcd'[q],Body(lambda u,v,p=p:p(u,v)[0]>=0,prismshade(p,.45,phase=q),8,clean=q<2),16,r=2)
# ============================================================================================ LANTERNS
def lamps():
    def roof(v,top,bot,w0,w1): return w0+(w1-w0)*np.clip((v-top)/(bot-top),0,1)
    def hin(u,v): return ((v>-6.5)&(v<-2.5)&(np.abs(u)<roof(v,-6.5,-2.5,1,6.6)))|((np.abs(u)<4)&(v>=-2.5)&(v<4.5))|((np.abs(u)<5)&(v>=4.5)&(v<6.5))
    def hsh(lit):
        def sh(c):
            u,v=c.u,c.v; r=v<-2.5; q=np.where(r,.9*u/6,u/5); w=3.1+c.lit(q,np.where(r,-.7,np.where(v>4.5,.35,0)))*1.9+c.e*.5; a=np.array([6,7,8,9,10,11,12],np.uint8)[np.clip(np.floor(w+c.D*.5-.2),0,6).astype(int)]
            g=(np.abs(u)<3)&(v>-2)&(v<4); a=np.where(g,(196+(c.X+c.Y).astype(int)%6) if lit else np.where(u+v<-1.2,23,21),a); a=np.where(g&(np.abs(u)<.55),29 if lit else 7,a); a=np.where(g&lit&(np.abs(v-1.6)<1.6)&(np.abs(np.abs(u)-1.5)<.6),33,a); a=np.where((v>-2.6)&(v<-1.6)&(np.abs(u)<4),7,a); return a
        return sh
    hi=lambda u,v:hin(u,v+0)
    for suf,l in (('',True),('_out',False)): turn('lamp_head'+suf,Body(hi,hsh(l),11),16,r=6,col=[-5,-7,5,7])
    def gin(u,v): return ((np.hypot(u,(v+7.))<2.1)&(np.hypot(u,v+7.)>.7))|((v>-5.5)&(v<-2.5)&(np.abs(u)<roof(v,-5.5,-2.5,1.5,5.6)))|((np.abs(u)<4.6-.25*np.abs(v-1)*(v>1))&(v>=-2.5)&(v<5.5))|((np.abs(u)<2.6)&(v>=5.5)&(v<7.5))
    def gsh(lit):
        def sh(c):
            u,v=c.u,c.v; w=3.2+c.lit(u/5,np.where(v<-2.5,-.7,np.where(v>5,.4,0)))*1.9+c.e*.4; a=np.array([20,28,29,30,31,32,33],np.uint8)[np.clip(np.floor(w+c.D*.5-.5),0,6).astype(int)]       # brass: warm metal, carried by hand
            g=(np.abs(u)<3.5)&(v>-1.5)&(v<4.5); a=np.where(g,(196+(c.X+c.Y).astype(int)%6) if lit else np.where(u+v<-.8,23,21),a); a=np.where(g&(np.abs(np.abs(u)-1.3)<.5),29 if lit else 28,a); a=np.where(g&lit&(np.abs(u)<.9)&(v>-.5)&(v<3.5),33,a); return a
        return sh
    hk=[[round(8*math.sin(math.radians(t))),round(-8*math.cos(math.radians(t)))] for t in angles(16)]
    for suf,l in (('',True),('_out',False)): turn('lamp_hang'+suf,Body(gin,gsh(l),12),16,r=6,hook=hk,col=[-5,-8,5,8])
    pid=lambda u,v:np.where(v<-2.5,0,np.where(v>4.5,1,np.where(u<-.3+np.array(TEETH)[np.floor(v).astype(int)%8]*.5,2,3)))
    for nm,i,s in (('lamp_head',hi,hsh(False)),('lamp_hang',gin,gsh(False))):
        P=pieces(nm,i,pid,lambda k,c0,s=s:s,12,8); S[nm]['pieces']=S[nm+'_out']['pieces']=P; FIT.append((nm,P))
    pc=lambda u,v:((np.abs(u)<2)&(v<-2.5)&(v>-18))|((np.abs(u)<3)&(v<=-15)&(v>-18))|((np.abs(u)<5)&(v>=-2.5)&(v<0))
    def psh(c): return quant(c,3.+c.lit(np.clip(c.u/2,-1,1)*(c.v<-2.5),-.6*(c.v<-16)-.6*((c.v>-2.5)&(c.v<-1.4)))*1.9+c.e*.4,'rock')
    reg('lamp_post',[Body(pc,psh,20).draw()],20,20,head=[0,-24],col=[-2,-18,2,0])
    a=Body(pc,psh,20).draw(); a[:12]=255; a[12,18:22]=[255,9,7,255]; reg('lamp_post_broken',[a],20,20)
# ============================================================================================ CLAY
def jars():
    prof=dict(jar_tall=(9,[(-9,3.6),(-7.6,3.6),(-7,2.3),(-5,2.6),(-2,5.4),(1,6),(4,5),(8,3),(9,3.2)],(-1.5,1.5),5),jar_round=(7,[(-6.5,4.6),(-5.4,4.6),(-4.8,3.5),(-3,6),(0,7.4),(3,6.6),(5.6,4),(6.5,4.2)],(-1.2,1.8),5),jar_small=(6,[(-5,2.6),(-4.2,2.6),(-3.6,1.7),(-1.6,3.6),(1,4.4),(3.6,3.2),(5,2.6)],(-.6,1.4),3))
    for nm,(R,P,band,n) in prof.items():
        V=[p[0] for p in P]; W=[p[1] for p in P]; prf=lambda v,V=V,W=W:np.interp(v,V,W); w=int(max(W)); hh=int(max(V)+.5); ears=(lambda u,v:(np.hypot((np.abs(u)-4)/2.2,(v+4.2)/2.6)<1)&(np.hypot((np.abs(u)-4)/1.,(v+4.2)/1.4)>1)) if nm=='jar_tall' else (lambda u,v:np.zeros(u.shape,bool))
        ins=lambda u,v,prf=prf,V=V,ears=ears:((np.abs(u)<prf(v))&(v>V[0])&(v<V[-1]))|ears(u,v); F=Facets(w*2+6,hh*2+6,5.4,len(nm)*3,5); F.split(n,w*2+6,hh*2+6,5,ins)
        def sh(cr,inner=False,prf=prf,V=V,band=band,F=F,w=w):
            def f(c):
                hw=prf(c.v); q=np.clip(c.u/hw,-1,1); dv=(prf(c.v+.8)-prf(c.v-.8))*.45; v=1.62+c.lit(q*1.05,-dv)*1.75+c.e*.3; a=quant(c,v,'clay',0,4)
                b=(c.v>band[0])&(c.v<band[1]); z=(np.floor(c.u+np.sign(c.u)*q*q*2.5+40).astype(int)%4); a=np.where(b&((z+np.floor(c.v+20).astype(int))%4<2),np.where(c.lit(q,0)>.1,25,np.where(c.lit(q,0)>-.45,27,213)),a)
                a=np.where((c.v<V[0]+1.6)&(c.v>V[0]+.9),28,a)
                if cr: i,j,s=F.at(c.u,c.v); a=np.where((F.g[i]!=F.g[j])&(s<.2),20,a)
                return a
            return f
        mR=int(math.hypot(w,hh))+3
        turn(nm,Body(ins,sh(0),mR),16,r=w,col=[-w,-hh,w,hh]); turn(nm+'_crack',Body(ins,sh(1),mR),16,r=w,col=[-w,-hh,w,hh]); P_=pieces(nm,ins,F,lambda k,c0,sh=sh:sh(0),mR,8); S[nm]['pieces']=S[nm+'_crack']['pieces']=P_; FIT.append((nm,P_))
# ============================================================================================ EXTRAS ASKED FOR BY THE PROGRAMMER
def extras():
    q=art_("c..c..c..\n.cc.c.c..\n.cc.c.cc.\n.cccccccc\nccccccccc\n.cccccccc\n..ccccccc\n...ccccc.",dict(c=24)); b=[]
    for d in (0,1):
        a=cv(13,12); a[1+d:9+d,2:11]=q; m=a!=255; s=nd.binary_dilation(np.pad(m,1),np.ones((3,3)))[1:-1,1:-1]&~m; a[s]=20; a[(np.roll(m,1,1)&m&~np.roll(m,-1,1))]=26; b.append(a)
    reg('grab_cue',b,6,11,300)
    n=noise(64,64,2.4,2.4,15)
    def sh(c):
        d=np.hypot(c.u,c.v)+(n[(c.v+32).astype(int)%64,(c.u+32).astype(int)%64]-.5)*.5; k=np.where(d>3.5,quant(c,2.1+c.lit(c.u/4,c.v/4)*1.7+c.e*.4,'timber',0,3),np.where((d>2.9)|((d>1.2)&(d<1.9)),30,227)); return np.where((d<3.5)&(np.abs(c.u*.5+c.v)<.45)&(c.u>0),30,k)
    for q,s in enumerate((4.5,4.2)):
        i=lambda u,v,s=s,q=q:np.hypot(u,v*(1+.08*q))<s+.25*np.sin(3*np.arctan2(v,u)+q)
        turn('log_round_'+'ab'[q],Body(i,sh,7),16,r=4.5,col=[-4,-4,4,4]); turn('log_round_'+'ab'[q]+'_char',Body(i,sh,7,post=charred),16,r=4.5)
    L=Layer(80,20); im=L.im; nz=noise(80,20,12,1.5,3)
    def beam(w,h,vert,seed):
        a=cv(w,h); nn=noise(w,h,*((1.5,14) if vert else (14,1.5)),seed); Y,X=np.mgrid[:h,:w]; q=(X/(w-1)*2-1) if vert else (Y/(h-1)*2-1); v=1.55-q*1.35+(nn-.5)*2.; a[:]=RAMP['bark'][np.clip(np.floor(v+B8[Y%8,X%8]*.6-.2),0,3).astype(int)]; return a
    b=cv(72,12); b[1:8,1:71]=beam(70,7,False,4); b[1:8,0]=212; b[2:7,71]=30; b[3:6,71]=227; b[0,2:70]=np.where(smooth(72,4,9)[2:70]>.45,18,214); b[1,2:70]=np.where(smooth(72,4,9)[2:70]>.55,17,b[1,2:70])
    for x in (18,54):
        for y in range(0,9): b[y,x-2:x+2]=[227,214,213,214] if y%2 else [214,213,214,212]
        b[9:12,x-1:x+1]=[[214,213],[227,213],[214,212]]
    reg('hang_beam',[b],36,0,eyes=[[-18,11],[18,11]])
    p=beam(7,90,True,6); p[0]=[255,214,214,214,213,212,255]; 
    for y in range(90):
        if noise_at(y,3,8)>.5: p[y,0]=18 if y%5 else 19
        if noise_at(y,9,8)>.66: p[y,1]=17
    for y0 in (6,70):
        for y in range(y0,y0+4): p[y,:]=[214,227,214,227,214,213,212] if y%2 else [213,214,227,214,213,214,212]
    reg('hang_beam_post',[p],3,90)
    bp=beam(7,32,True,12); bp[0]=[255,255,214,214,213,255,255]; bp[1,0]=bp[1,6]=255
    for y0 in (3,27):
        for y in range(y0,y0+4): bp[y,:]=[214,227,214,227,214,213,212] if y%2 else [213,214,227,214,213,214,212]
    bp[9:12,0]=18; bp[16:19,0]=19; reg('bpost',[bp],3,30)
# ============================================================================================ WALL, SOFT GROUND, HOLES, SOIL
def grounds():
    r=rng(5); P=[(-18,0)]+[(-18+r.uniform(-.2,1.6),y) for y in range(-6,-70,-7)]+[(-16,-72),(16,-72)]+[(18-r.uniform(-.2,1.6),y) for y in range(-68,-4,7)]+[(18,0)]; P=[(x,y+36) for x,y in P]
    ins=poly(P); F=Facets(48,84,14,91,12); F.prune(ins,48,84,70); F.split(11,48,84,9,ins); R=42
    for suf,cr in (('',.12),('_crack1',.55),('_crack2',1.)):
        i2=ins if suf!='_crack2' else minus(ins,(-17,-8,4,5),(18,9,4,4),(5,-36,6,3.4)); b=Body(i2,stone(F,26,60,mosscap(ins,40,7,2.4,.6),cr,.05,91),R); a=b.draw(); c=Ctx(R,0)
        if suf=='_crack2':                       # light through the gaps: the way goes on behind it
            i,j,s=F.at(c.u,c.v); k=(a!=255)&(F.g[i]!=F.g[j])&(s<.07)&(c.D<.5); a[k]=215
        for q in range(9): x=-16+q*4+(q*5)%3; h=1+(q*7)%3; a[R+36-h:R+36,R+x:R+x+2+(q%2)]=np.array([[10,8,7]]*3)[:h,:2+(q%2)] if q%3 else 211
        reg('wall'+suf,[a],R,R+36,col=[-18,-72,18,0])
    b=pieces('wall',ins,F,lambda k,c0:setc(stone(F,9,9,mosscap(ins,40,7,2.4,.6),0,.1,91),c0),R,8); b=[[n,x,y-36] for n,x,y in b]
    for s in ('','_crack1','_crack2'): S['wall'+s]['pieces']=b
    # soft ground: cobbles in loose earth, the turf has sunk in
    ins=poly([(-24,-11),(24,-11),(23,-3),(20,5),(13,9.5),(2,11),(-11,10),(-20,6),(-23,-2)]); F=Facets(60,34,9,93,7.5); F.prune(ins,60,34,26); F.split(8,60,34,4,ins); tp=n1(128,6,17); n=noise(128,64,3,2.4,18)
    def soft(cr,pc=False):
        def f(c):
            i,j,s=F.at(c.u,c.v); z=n[(c.v+32).astype(int)%64,(c.u+64).astype(int)%128]; st=_h1(i)>.52; a=stone(F,40,40,None,0,-.1,93,.3)(c); e=quant(c,2.1+(z-.5)*3.2-(c.v+11)/22*1.2+c.e*.4,'earth'); a=np.where(st&(s>.2),a,e)
            if cr: a=np.where((F.g[i]!=F.g[j])&(s<.06+.09*cr),20,a)
            d=c.v+11; k=np.clip((c.u+64).astype(int),0,127); g=1.2+tp[k]*2.6; gap=(np.abs((c.u+70)%11-5)<.8+1.2*cr); a=np.where((d<g)&~gap,np.where((d<1)&(c.up|c.lf),18,17),a); return a
        return f
    def _h1(i): return np.array([((q*37+11)%23)/23 for q in range(400)])[i]
    for suf,cr in (('',.0),('_crack1',.5),('_crack2',1.)): reg('soft'+suf,[Body(ins,soft(cr),30).draw()],30,19,col=[-24,0,24,22])
    b=pieces('soft',ins,F,lambda k,c0:soft(0),30,8); b=[[n_,x,y+11] for n_,x,y in b]
    for s in ('','_crack1','_crack2'): S['soft'+s]['pieces']=b
    # slam marks on any ground
    D=[]
    for L in range(4):
        a=cv(44,14); r=rng(70)
        for q in range(3+L*2):
            x=22+(1 if L<1 else r.choice((-1,1))*r.randint(0,2+L*3)); y=3; an=(q+.5)/(3+L*2)*math.pi; ln=(3+L*3.4)*r.uniform(.7,1.1)
            for t in range(int(ln)):
                x+=math.cos(an)*1.15+r.uniform(-.5,.5); y+=math.sin(an)*.75+r.uniform(-.2,.4); X,Yy=int(x),int(y)
                if 0<=X<43 and 0<=Yy<13: a[Yy,X]=6; a[Yy+1,X]=10 if a[Yy+1,X]!=6 else 6
        w=4+L*4
        for x in range(22-w,22+w+1): d=int((1.5+L*.9)*math.sqrt(max(0,1-((x-22)/(w+.5))**2))); a[3:3+d,x]=[20,6,211,7][:d] if d else 255; a[2,x]=255; 
        for x,s_ in ((22-w-1,1),(22+w+1,1)): a[2,x]=18; a[1,x]=19; a[2,x+(1 if x>22 else -1)]=18
        D.append(a)
    reg('dent',D,22,3,1,False)
    # rooted rocks
    def earthy(w,d,seed,lift=0):
        """loose soil around the foot of a rooted rock, in front of it. lift 0..4: the turf tears and rises"""
        W=w//2+9; H=d+14; a=cv(2*W,H); gy=9; n=noise(2*W,H,3,2.2,seed); nb=n1(2*W,4,seed+1); r=rng(seed); D_=dz(H,2*W)
        for x in range(2*W):
            u=x-W+.5; k=abs(u)/(w/2+4)
            if k>1: continue
            b=d*math.sqrt(max(0,1-k**2.4))+1+nb[x]*1.6; gap=lift*.9*max(0,1-abs(abs(u)-w*.40)/3.2) if lift else 0; up=round(lift*.85*max(0,1-abs(abs(u)-w*.52)/5.5)); t0=gy-up+(1 if abs(u)<w*.42 else 0)
            for y in range(t0,min(H,int(gy+b))):
                q=y-t0; v=2.5-(y-gy)/max(4,d)*1.6+(n[y,x]-.5)*3.0-(u/w)*.9; c=RAMP['earth'][int(np.clip(math.floor(v+D_[y,x]*.6-.25),0,4))]
                if n[y,x]>.74 and q>1: c=9 if v<2.6 else 10
                if abs(u)>=w*.40: c=(19 if q==0 else 18 if q==1 and nb[x]>.3 else 17 if q==2 and nb[x]>.55 else c)
                elif q==0: c=213 if nb[x]>.5 else 214
                if gap>1 and abs(abs(u)-w*.40)<gap*.5 and q<2+lift*1.4: c=20
                a[y,x]=c
        for q in range(lift*3):                   # cracks running out into the turf, crumbs on top
            x=int(W+r.choice((-1,1))*r.uniform(w*.3,w*.55)); y=gy-round(lift*.8)-r.randint(0,2)
            if 0<=x<2*W-1: a[max(0,y),x]=r.choice((213,214,212))
        return a,W,gy
    def hole(w,d,seed,open_):
        W=w//2+10; H=d+12; a=cv(2*W,H); gy=8; n=noise(2*W,H,3,2.2,seed); nb=n1(2*W,4,seed+1); D_=dz(H,2*W)
        for x in range(2*W):
            u=x-W+.5; k=abs(u)/(w/2+.5)
            if k<1:
                b=d*math.sqrt(max(0,1-k**2.6))+nb[x]*1.5
                for y in range(gy,min(H,int(gy+b)+1)):
                    e=gy+b-y; side=u>0; v=(.2+max(0,1.9-e*.55)*(1.2 if side else .6)+(n[y,x]-.5)*1.2) if open_ else .3; a[y,x]=RAMP['earth'][int(np.clip(math.floor(v+D_[y,x]*.6),0,4))]
                if open_ and nb[x]>.45: a[gy+1:gy+2+int(nb[x]*4),x]=211          # hanging root threads
            if open_ and .92<=k<1.75:            # thrown up soil on both lips
                h=3.6*(1-abs(k-1.25)/.5)*(.6+nb[x]*.8)
                for y in range(gy-int(round(max(0,h))),gy+2): v=2.6+(gy-y)*.35-(.9 if u>0 else 0)*.8+(n[y,x]-.5)*2.6; a[y,x]=RAMP['earth'][int(np.clip(math.floor(v+D_[y,x]*.6-.2),1,4))] if n[y,x]<.72 else 10
        return a,W,gy
    for nm,w,d,s in (('12',11,5,1),('20',19,7,2),('34',33,11,3),('_pine',17,12,4)):
        L=[earthy(w,d,s*7+110,l) for l in range(5)]; reg('rim'+nm,[q[0] for q in L],L[0][1],L[0][2],1,False); L=[hole(w-3,d,s*7+111,o) for o in (0,1)]; reg('hole'+nm,[q[0] for q in L],L[0][1],L[0][2],1,False)
    for q,(s,t) in enumerate(((3.2,1),(2.6,2),(2.,3))): P=poly(blob(s,s*.85,t+20,6,.3)); turn('clod_'+'abc'[q],Body(P,lambda c,s=s:quant(c,2.3+c.lit(c.u/s,c.v/s)*1.6+c.e*.3,'earth'),6),8)
# ============================================================================================ EFFECTS
def pnoise(w,h,nx,ny,seed):
    """noise that repeats after w and h"""
    g=np.random.default_rng(seed).random((ny,nx)); y,x=np.mgrid[:h,:w]; fy,fx=y/h*ny,x/w*nx; iy,ix=fy.astype(int),fx.astype(int); u,v=fx-ix,fy-iy; u=u*u*(3-2*u); v=v*v*(3-2*v); a=lambda j,i:g[j%ny,i%nx]
    return (a(iy,ix)*(1-u)+a(iy,ix+1)*u)*(1-v)+(a(iy+1,ix)*(1-u)+a(iy+1,ix+1)*u)*v
def flame(w,h,seed,n=8,lean=0.,climb=False,low=False):
    F=[]; W=w+6; H=h+5; N=pnoise(W,64,max(2,W//4),12,seed); N2=pnoise(W,32,max(2,W//3),10,seed+1); D=dz(H,W)
    for f in range(n):
        a=cv(W,H)
        for y in range(H):
            t=(H-1-y)/h; 
            for x in range(W):
                sw=math.sin(t*4.2-f/n*2*math.pi)*(.04+.16*t)*w*.5; u=(x-W/2+.5-sw)/(w/2)
                if low: hh=.55+.45*math.sin(x*1.7+math.sin(f/n*2*math.pi+x)*1.6)*math.sin(f/n*2*math.pi+x*.9); pr=1-max(0,abs(u)-.65)*2.6; v=pr*(1.05*hh+.35)-t*1.15
                elif climb: v=(1.05-abs(u+.35*math.sin(t*9-f/n*2*math.pi))*1.15)-max(0,t-.55)*1.5-max(0,.1-t)
                else: pr=(1-abs(u)**2.1*(1+2.6*t)); v=pr*1.12-t**1.5*.98+.04
                v+=(N[(y+f*64//n)%64,x]-.5)*(.55+.7*t)+(N2[(y*2+f*64//n)%32,x]-.5)*.35
                if v>.16: k=v+(D[y,x]-.5)*.16; a[y,x]=33 if k>.95 else 196+(x+y)%6 if k>.72 else 32 if k>.58 else 31 if k>.38 else 30 if k>.24 else 29
        m=a!=255; p=np.pad(m,1).astype(int); k=p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]; a[m&(k==0)&(D>.35)]=255; F.append(a)
    return F,W//2,H-1
def puffs(w,h,seed,cols,n=7,rise=1.,k=5,dens=1.,spread=.5,grow=1.):
    F=[]; r=rng(seed); P=[(r.uniform(-1,1),r.uniform(.0,.45),r.uniform(.75,1.2),r.uniform(-1,1)) for _ in range(k)]; D=dz(h,w); Y,X=np.mgrid[:h,:w]
    for f in range(n):
        t=(f+.6)/n; a=cv(w,h); V=np.zeros((h,w)); Sh=np.zeros((h,w))
        for x0,d,s,dr in P:
            tt=max(0,t-d*.35); cx=w/2+x0*w*.16*(1+spread*3*tt)+dr*tt*w*.1; cy=h-3-(h*.72*rise*tt**.8)*(.55+.75*s*(.5+d))-d*h*.12; rr=min(w*.17,h*.33)*s*(.55+grow*.8*tt); q=1-np.hypot(X-cx,Y-cy)/rr; u=(X-cx)/rr*LUX[0]+(Y-cy)/rr*LUX[1]; k_=q>V; V=np.where(k_,q,V); Sh=np.where(k_,u*.75+q*.55-.15,Sh)
        den=(1.25-t*1.35)*dens; m=(V>.0)&(D<den*(.35+V*2.2)); ci=np.clip(np.floor((Sh*.9+.55)*len(cols)+D*.9-.5),0,len(cols)-1).astype(int); a[m]=np.array(cols,np.uint8)[ci][m]; F.append(a)
    return F,w//2,h-1
def burst(w,h,seed,cols,n=6,k=24,v=1.,g=1.,up=.6,size=1,line=0,base=True,cx=None,cy=None,fade=.55):
    """flying bits"""
    F=[]; r=rng(seed); cx=w/2 if cx is None else cx; cy=(h-2 if base else h/2) if cy is None else cy; P=[]
    for _ in range(k): an=r.uniform(-math.pi*(.5+up*.5),-math.pi*(.5-up*.5)) if base else r.uniform(0,2*math.pi); s=r.uniform(.35,1.)*v; P.append((math.cos(an)*s*w*.55,math.sin(an)*s*h*1.15,r.randrange(len(cols)),r.random(),r.choice((0,1))*(size>1)+ (size>2)*r.choice((0,1))))
    for f in range(n):
        t=(f+.7)/n; a=cv(w,h)
        for vx,vy,c,l,z in P:
            if t>fade+l*(1.05-fade): continue
            for q in range(line+1):
                tt=max(0,t-q*.045); x=cx+vx*tt; y=cy+vy*tt+g*h*1.1*tt*tt
                for dx in range(z+1):
                    for dy in range(z+1):
                        X,Yy=int(x)+dx,int(y)+dy
                        if 0<=X<w and 0<=Yy<h and (not base or Yy<=cy+1): a[Yy,X]=cols[max(0,min(len(cols)-1,c+(1 if q or (dx+dy and z) else 0)+int(t*1.6)))]
        F.append(a)
    return F,int(cx),int(cy)
def effects():
    for nm,w,h,s,kw in (('fire_s',8,11,1,{}),('fire_m',14,21,2,{}),('fire_l',22,33,3,{}),('fire_climb',9,24,4,dict(climb=True)),('fire_ground',22,10,5,dict(low=True))): F,ax,ay=flame(w,h,s*13,**kw); reg(nm,F,ax,ay,70)
    reg('ember',[art_(t,dict(a=33,b=32,c=31,d=30)) for t in ('.b.\nbab\n.b.','...\n.a.\n.c.','...\n.c.\n...','...\n.d.\n...')],1,1,120)
    SM=[20,21,211,212,213]; ST=[10,27,11,26,25]; DU=[212,213,8,9,214,10]
    for nm,w,h,s,c,kw in (('smoke_s',16,22,1,SM,{}),('smoke_m',28,38,2,SM,dict(k=8)),('steam_s',18,24,3,ST,dict(dens=.85)),('steam_m',34,42,4,ST,dict(k=9,dens=.85))): F,ax,ay=puffs(w,h,s*7,c,**kw); reg(nm,F,ax,ay,90,False)
    for nm,w,h,s,kw in (('dust_s',20,12,5,dict(rise=.45)),('dust_m',40,20,6,dict(rise=.5,k=9,spread=.9)),('dust_wide',76,16,7,dict(rise=.4,k=16,spread=1.1,grow=.25))): F,ax,ay=puffs(w,h,s*7,[7,8,9,9,10,11],6,**kw); reg(nm,F,ax,ay,65,False)
    M=[88,89,90,91,93,95,97]
    for nm,w,h,k,sz in (('splash_s',20,14,14,1),('splash_m',34,26,34,2),('splash_l',52,42,70,2),('splash_xl',76,64,130,3)):
        F,ax,ay=burst(w,h+6,w,M,7,k,1.,1.,.42,sz,1,cy=h-1); W=w/2
        for f,a in enumerate(F):                  # the crown: a thin wall of water that opens and falls back
            t=(f+.6)/7; hw=W*(.18+.5*t); H=h*.8*math.sin(min(1,t*1.2)*math.pi)
            for x in range(w):
                u=(x-W+.5)/hw
                if abs(u)>1.05: continue
                e=abs(u)**2.2; top=H*(.16+.84*e)*(.35+1.1*noise_at(x*5,f*9,5))*min(1,max(0,(1.05-abs(u))*6)); 
                for q in range(int(top)):
                    if B8[q%8,x%8]<(1.15-t*.6)*(.45+.6*e): a[h-1-q,min(w-1,max(0,int(x+(1 if u>0 else -1)*q*(.12+.35*t))))]=88+(q+x//2+f*2)%12
                if B8[f%8,x%8]<1.1-t: a[h-1,x]=88+(x//2+f)%12; a[h,x]=56+(x//2)%16
        reg(nm,F,w//2,h-1,65,False)
    for nm,w in (('ripple_s',28),('ripple_m',54)):
        F=[]
        for i in range(5):
            a=cv(w,10 if w<40 else 14); ch=a.shape[0]//2
            for rr_ in (1.,.62):
                r_=(w*.1+w*.085*i)*rr_
                for k in range(200): t=k/200*2*math.pi; x,y=int(round(w/2+r_*math.cos(t))),int(round(ch+r_*.2*math.sin(t))); a[y,x]=(88 if math.sin(t)>0 else 56)+k//12%12 if 0<=x<w and 0<=y<a.shape[0] and B8[(y+i)%8,x%8]<1.02-i*.2 else a[min(y,a.shape[0]-1),min(x,w-1)]
            F.append(a)
        reg(nm,F,w//2,ch,100,False)
    reg('drop',[art_(t,dict(a=88,b=91,c=94)) for t in ('a\nb\nb','a\nb','ab\nbc','a')],0,0,80)
    F=[]; 
    for i in range(4):
        a=cv(20,5); r=rng(i+40)
        for x in range(20): k=1-abs(x-9.5)/10; a[2,x]=88+(x//2+i*3)%12 if r.random()<k*1.5 else 255; a[3,x]=90+(x+i)%9 if r.random()<k*.8 else 255; a[1,x]=88+x%12 if r.random()<k*.45 else 255
        F.append(a)
    reg('foam',F,10,2,110)
    SP=dict(stone=[12,11,10,25,9],metal=[24,33,32,31,30],wood=[227,31,214,30,213],leaf=[19,18,18,17,16],clay=[227,31,30,30,29],water=[88,89,91,93,96],crystal=[230,218,217,217,216],flesh=[24,231,232,232,216],rope=[227,227,214,214,213])
    for i,(m,c) in enumerate(SP.items()):
        F,ax,ay=burst(36,36,i*3+5,c,5,22,1.05,.25 if m!='metal' else .12,1,1,2 if m in('metal','stone','crystal') else 1,False,fade=.45)
        for f,a in enumerate(F[:2]):              # the blow itself: a short white cross
            L=[6,3][f]
            for q in range(-L,L+1): a[18,18+q]=c[0]; a[18+q//(1 if f==0 else 2),18]=c[0]; 
            for q in range(-L//2,L//2+1): a[18+q,18+q]=c[1]; a[18-q,18+q]=c[1]
        reg('spark_'+m,F,18,18,45,False)
    F=[]
    for i,rr_ in enumerate((9,17,22,24,25)):
        a=cv(52,52)
        for k in range(12):
            an=k*math.pi/6+.13; L=rr_*(1 if k%2 else .62)
            for q in np.arange([0,3,9,15,20][i],L,.5): x,y=int(26+q*math.cos(an)),int(26+q*math.sin(an)); a[y,x]=230 if q<L*.55 and i<3 else 218+int(q)%8 if i<4 else 217
        if i<3: Y,X=np.mgrid[:52,:52]; d=np.hypot(X-25.5,Y-25.5); m=(d<[7,8,5][i])&(dz(52,52)<[1.1,.75,.4][i]); a[m]=230
        F.append(a)
    reg('crystal_flash',F,26,26,45,False)
    F=[]
    for i in range(6):
        rr_=8+i*7; a=cv(96,96); Y,X=np.mgrid[:96,:96]; d=np.hypot(X-47.5,Y-47.5); m=(np.abs(d-rr_)<2.2)&(dz(96,96)<.85-i*.13); a[m]=(218+(d.astype(int)+i)%8)[m]; F.append(a)
    reg('crystal_wave',F,48,48,55,False)
    F=[]
    for w,h in ((44,18),(60,24)): pass
    for nm,w,h,k,c in (('soil_burst',48,36,46,4),('soil_burst_big',76,54,90,6)):
        F,ax,ay=burst(w,h,w+1,[214,213,212,213,211,10,212],8,k,1.,1.05,.5,3,0,fade=.75); G,_,_=puffs(w,h,w+2,[211,212,213,8,9],8,rise=.5,k=8,spread=1.); out=[]
        for a,g in zip(F,G): g=g.copy(); m=a!=255; g[m]=a[m]; out.append(g)
        reg(nm,out,w//2,h-1,60,False)
    def bits(nm,n,cols,sz,seed):
        F=[]
        for i in range(n):
            r=rng(seed*50+i); s=sz[i%len(sz)]; a=cv(6,6); P=[(2,2)]
            while len(P)<s: x,y=P[r.randrange(len(P))]; dx,dy=r.choice(((1,0),(0,1),(-1,0),(0,-1))); q=(min(5,max(0,x+dx)),min(5,max(0,y+dy))); q in P or P.append(q)
            m=sorted(P,key=lambda p:p[0]+p[1])
            for j,(x,y) in enumerate(m): a[y,x]=cols[min(len(cols)-1,int(j/len(m)*len(cols)))]
            F.append(a)
        reg('bit_'+nm,F,2,2,100)
    bits('stone',8,[12,10,8],[1,2,3,4,5,6,3,7],1); bits('clay',6,[31,30,29],[2,3,4,5,6,3],2); bits('glass',5,[24,26,23],[1,2,3,2,1],3); bits('crystal',6,[230,217,216],[1,2,3,4,3,2],4); bits('petal',4,[230,231,232],[2,3,2,3],5); bits('soil',6,[214,213,211],[1,2,3,4,3,5],6)
    reg('bit_wood',[art_(t,dict(a=227,b=214,c=213)) for t in ('abbb','a...\n.bb.\n...c','a\nb\nb\nc','..a\n.b.\nc..','ab\n.b','a..\n.bc','.a\n.b\nb.\nc.','aabbc')],2,1,90); reg('bit_rope',[art_(t,dict(a=227,b=214)) for t in ('ab.\n..b','ba\na.','a\nb\na','.ab\na..')],1,1)
    reg('bit_leaf',[art_(t,dict(a=19,b=18,c=17)) for t in ('..a\n.ab\nbc.','.a.\nabc\n...','a..\nab.\n.bc','.ab\nac.\n...','ab\n.b','.a\nab\nc.')],1,1,110); reg('bit_needle',[art_(t,dict(a=18,b=17,c=19)) for t in ('a.\n.b','.a\nb.','ab','a\nb','c..\n.bb','..c\nab.')],1,1,110)
    for nm,R_,warm in (('glow_warm_s',16,1),('glow_warm_m',28,1),('glow_warm_l',44,1),('glow_cool_s',14,0),('glow_cool_m',26,0),('glow_cool_l',42,0)):
        Y,X=np.mgrid[:2*R_,:2*R_]; d=np.hypot(X-R_+.5,Y-R_+.5)/R_; D=dz(2*R_,2*R_); a=cv(2*R_,2*R_)
        if warm: t=np.where(d<.34,.56,np.where(d<.64,.30,.13))*(d<1); m=D<t; a[m]=(202+(X+Y)%6)[m]; m=(d<.24)&(D<.2); a[m]=29
        else: m=(d<1)&(D<.36*np.clip(1-d,0,1)**.8+.02); a[m]=np.where(d<.42,216,215)[m]
        reg(nm,[a],R_,R_)
# ============================================================================================ WATER
def waters():
    w,h=96,64; n=pnoise(w,h,12,14,3)*4+pnoise(w,h,3,3,4)*19; y,x=np.mgrid[:h,:w]; a=(56+((y*1.25+n).astype(int)%16)).astype(np.uint8); r=rng(8)
    for _ in range(11):
        gx,gy,gl,p=r.randrange(w),r.randrange(h),r.randint(2,5),r.randrange(16)
        for q in range(gl): a[gy,(gx+q)%w]=72+(p+q//2)%16
    reg('pool_tile',[a],0,0)
    t=cv(96,5)
    for i in range(96): v=pnoise(96,1,16,1,9)[0,i]; t[0,i]=88+(i//2)%12 if v>.28 else 255; t[1,i]=88+(i//2+4)%12 if v>.6 else 56+(i//2)%16; t[2,i]=56+(i//2+5)%16; t[3,i]=56+(i//2+9)%16 if v<.7 else 91; t[4,i]=56+(i//3)%16
    reg('pool_top',[t],0,1)
    w,h=48,128; jit=np.cumsum(np.random.default_rng(5).integers(-3,4,w)); jit=jit-np.linspace(0,jit[-1],w).astype(int); nz=pnoise(w,h,16,3,6)*9; mac=pnoise(w,h,6,1,7)*.55+pnoise(w,h,16,2,8)*.45; Y,X=np.mgrid[:h,:w]; D=dz(h,w); ph=(Y*.625+jit[None,:]+nz).astype(int)
    a=np.where(mac+.36>D*.16+.60,40+ph%16,233+ph%16).astype(np.uint8); a[(mac>.70)&(D<.5)]=(88+ph%12)[(mac>.70)&(D<.5)]; reg('fall_tile',[a],0,0)
    for s in ('l','r'):
        e=cv(6,128); wob=np.round((pnoise(1,128,1,9,77 if s=='l' else 78)[:,0]-.5)*3.2+(pnoise(1,128,1,30,79)[:,0]-.5)*1.3).astype(int)
        for y_ in range(128):
            b=3+wob[y_]
            for x_ in range(6):
                if x_>=b: e[y_,x_]=88+(y_//2+x_)%12 if x_<b+1 or B8[y_%8,x_]<.35 else 40+(y_*5//8+x_)%16
                elif x_==b-1 and B8[(y_*3)%8,x_]<.3: e[y_,x_]=90
        reg('fall_edge_'+s,[e if s=='l' else e[:,::-1]],3 if s=='l' else 2,0)
    F=[]
    for i in range(4):
        a=cv(64,26); r=rng(i+90); Y,X=np.mgrid[:26,:64]; q=1-np.hypot((X-31.5)/30,(Y-16)/9.); m=(q>0)&(dz(26,64,i*3,i*5)<q*1.6); a[m]=(88+(np.hypot(X-31.5,(Y-16)*2)*.6+i*3).astype(int)%12)[m]
        for _ in range(22): x_=int(r.gauss(31.5,12)); y_=int(13-abs(r.gauss(0,6))); a[max(0,y_),min(63,max(0,x_))]=88+r.randrange(12)
        F.append(a)
    reg('fall_foot',F,32,17,90)
    for W in (12,20,34,48):
        F=[]
        for i in range(3):
            H=46; ww=W+18; a=cv(ww,H+10); r=rng(W+i); m0=ww/2
            for x in range(ww):
                u=x-m0+.5
                if abs(u)<W/2+2:                  # the crown: a cushion of water on top
                    hgt=3+2.2*(1-(u/(W/2+2))**2)+r.random()*2.5
                    for q in range(int(hgt)): a[9-q,x]=88+(q*2+x//2+i*4)%12 if B8[q%8,(x+i)%8]<.92-q*.12 else 255
                    a[10,x]=88+(x+i)%12 if r.random()<.7 else 255
                o=abs(u)-W/2
                if 0<=o<8:                         # it runs off on both sides in a bent curtain
                    for y in range(8,H+10):
                        t=(y-8)/H; c0=1.5+5*min(1,t*4)**.5; d=abs(o-c0)
                        if d<1.7+1.2*t and B8[(y+i*3)%8,x%8]<1.15-d*.3-t*.35: a[y,x]=(88 if d>1.3 else 40)+(y*5//8+x)%(12 if d>1.3 else 16)
            F.append(a)
        reg(f'fall_over_{W}',F,ww//2,10,90)
    F=[]; HL=[[10,3],[17,6],[19,8],[16,6],[9,3]]
    for i,(rx,ry) in enumerate(HL):
        a=cv(64,40); r=rng(i+60)
        for k in range(160):
            t=k/160*2*math.pi; x_,y_=32+rx*math.cos(t),16+ry*math.sin(t)-.28*rx*math.cos(t)
            if r.random()<.9-i*.1: a[int(y_),int(x_)]=88+k%12
            if r.random()<.35: a[min(39,int(y_+r.uniform(-4,3+i*3))),min(63,max(0,int(x_+r.uniform(-5,7+i*2))))]=88+r.randrange(12)
        F.append(a)
    reg('fall_cut',F,32,16,60,False,hole=HL,slope=-.28)
# ============================================================================================ SMALL LIVES (never harmed)
def lives():
    import re
    FR=dict(k=21,g=18,G=17,h=19,w=26,e=33)
    A=art_("""
......kk...
.....kewk..
..kkkkhggk.
.khhgggggk.
khggGgwwwk.
kgGkGggwk..
kGGgkgkgk..
.kkkkkkkkk.""",FR); B=art_("""
......kk...
.....kewk..
..kkkkhggk.
.khhgggggk.
khggGgwwwwk
kgGkGgwwwk.
kGGgkgkgk..
.kkkkkkkkk.""",FR); J=art_("""
........kk..
.......kewk.
.....kkhggk.
...kkhggwwk.
..khggGwwk..
.kgGGkkkgk..
kgkkk...kgk.
kk.......kk.""",FR); W=art_("""
......kk..
.....kewk.
.kkkkhggk.
khggggGgk.
.kkkkkkkk.""",FR)
    def both(n,fr,ax,ay,ms,loop=True): reg(n,fr,ax,ay,ms,loop); reg(n+'_l',[f[:,::-1] for f in fr],fr[0].shape[1]-1-ax,ay,ms,loop)
    both('frog_sit',[A,A,B,A],5,7,380); both('frog_jump',[J],5,7,100); both('frog_swim',[W,W[:, :]],5,3,200)
    MM=dict(w=33,p=227,d=29,k=212); mo=[art_(t,MM) for t in ("w.....w\npw...wp\n.pwkwp.\n..pkp..\n...k...",".......\nww...ww\nppwkwpp\n..dkd..\n...k...",".......\n...k...\n.wwkww.\nwppkppw\np..k..p",".......\nww...ww\nppwkwpp\n..dkd..\n...k...")]; mo=[np.pad(f,((0,0),(0,7-f.shape[1])),constant_values=255) for f in mo]; both('moth',mo,3,2,80)
    BM=dict(k=20,b=10,B=8,l=11,r=31,R=30,w=25,y=32,e=24,d=7)
    sit=art_("""
....kkk..
...klbbk.
...kbekyy
.kkkbrrk.
kllbbrrk.
kBBbbRrk.
.kdBBRk..
kd.kkk...
....y.y..""",BM); look=sit.copy(); look[1:4]=art_("""
..klbbk..
.yykebbk.
..kbbrrk.""",BM); look[3]=sit[3]; hop=art_("""
....kkk..
...klbbk.
...kbekyy
.kkkbrrk.
kllbbrrk.
kBBbbRrk.
.kdBBRk..
kd.kkk...
...y.y...""",BM)
    both('bird_sit',[sit,sit,sit,look,sit,sit],4,8,420); both('bird_hop',[hop,sit],4,9,90)
    fl=["""
...kk.......
..kllk......
...kllk.kk..
....klbkbbk.
.kkkkbbbekyy
kdBBbbbrrk..
.kkkkRrrk...
.....kkk....""","""
............
............
.......kkk..
..kkkkkbbbk.
.kllllbbekyy
kdBBbbbrrk..
.kkkkRrrk...
.....kkk....""","""
............
............
........kk..
.....kkkbbk.
.kkkkbbbekyy
kdBBllbrrk..
.kkkllkrk...
...kBBkk....
..kBkk......""","""
............
............
.......kkk..
..kkkkkbbbk.
.kBBBBbbekyy
kdBBbbbrrk..
.kkkkRrrk...
.....kkk...."""]
    f=[art_(t,BM) for t in fl]; f=[np.pad(q,((0,9-q.shape[0]),(0,12-q.shape[1])),constant_values=255) for q in f]; both('bird_fly',f,6,5,60)
def draw_all():
    stones(); raft(); planks(); pines(); logs(); ropes(); plants(); shrooms(); crystals(); lamps(); jars(); extras(); grounds(); effects(); waters(); lives()
    import things_kit; things_kit.kit()

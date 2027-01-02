"""The people of level two: one skeleton solver, clothes, heads, props. Built on the tools of hero_art (rig.py is a copy of his).
All colours of all people together: see PAL, they must stay below 64 (numbers 320 to 383 in the game)."""
import sys; sys.dont_write_bytecode=True
from rig import *
P=Pal('#170f1c',
 ska='#552532 #97503c #cd8654 #eeb780 #ffe2b4',          # skin, light olive
 skb='#3d1d24 #72402c #a5653c #cf9257 #eebf86',          # skin, much sun
 red='#5c1426 #a8262f #e04a38 #ff8f5e',
 saf='#7c4515 #cb851e #f5bf3a #fff0a0',                  # saffron cloth, and gold
 plu='#56104f #b81d80 #ff4f9e #ffb6d2',                  # hot pink: the accent of the thief, his purse
 grn='#22361f #49652b #82993a #c0cf66',
 snd='#54443a #8d775c #c2ab86 #eddfb8',                  # undyed wool
 gry='#2d2b3a #525262 #80818a #b4b6b0',                  # the worn cloak
 rob='#0a0e34 #14235f #213d92 #4870c4',                  # the robe of the pot man: dark blue (or dark green, see GREEN)
 min='#0c6a70 #1fd0b0 #b4ffdc',                          # mint: the other accent of the thief
 hai='#21172a #43314a #6f5876',
 lea='#45241e #7d492c #ba7e46',
 stl='#45567c #a0b5ce #f4fbff',
 fir='#c2341e #ff7c1e #ffcb3e #fff7c4',
 wht='#cdc8d6 #ffffff',
 nig='#211a33 #3d3660 #625c94 #9a97c8',              # night blue-violet
 cly='#6c2d1e #b65a30 #ea9452',
 och='#6b4724 #a67a38 #d0a654 #ecd798',                  # his shirt: saffron that has seen much sun
 pur='#45203f #84406a #b36a8c #dcb0b8',                  # the purse: faded rose
 cap='#4b1a2a #8d3340 #b8504a #da8b6c')                  # the cap: see CAPS in thief.py, every version has its own four reds

TS=(-.40,.04,.60); TC=(-.42,.06,.60)                      # steps of tone for skin (5 tones, darkest kept for seams) and cloth (4 tones)
def skin(B,r,bias=0.): return flesh(P,r,B,TS,bias=bias)
def cloth(B,r,bias=0.): return flesh(P,r,B,TC if P.n[r]>3 else (-.22,.66),bias=bias,base=0)
def reramp(l,m,a,b,d=0):
    """recolour mask m of layer l from ramp a to ramp b, tone for tone"""
    A=P(a,0); n=P.n[a]; w=m&(l>=A)&(l<A+n)&(l!=255); t=(l[w].astype(int)-A)+d
    if P.n[b]==5 and n==4: t=t+1
    if P.n[b]==4 and n==5: t=t-1
    l[w]=P(b,0)+np.clip(t,0,P.n[b]-1)
def shade(l,m):
    w=m&(l!=255); l[w]=P.down[l[w]]
CH=dict(k=OUT,w=P('wht',1),W=P('wht',0),m=P('red',1),M=P('red',0),t=P('wht',1),h=P('hai',0),H=P('hai',1),j=P('hai',2),
 a=P('red',0),b=P('red',1),c=P('red',2),d=P('red',3), s=P('saf',0),S=P('saf',1),y=P('saf',2),Y=P('saf',3), p=P('plu',0),q=P('plu',1),r=P('plu',2),R=P('plu',3),
 g=P('grn',0),G=P('grn',1),l=P('grn',2),L=P('grn',3), n=P('snd',0),N=P('snd',1),e=P('snd',2),E=P('snd',3), x=P('gry',0),X=P('gry',1),z=P('gry',2),Z=P('gry',3),
 u=P('rob',0),U=P('rob',1),v=P('rob',2),V=P('rob',3),K=P('min',0), i=P('lea',0),I=P('lea',1),J=P('lea',2), o=P('cly',0),O=P('cly',1),Q=P('cly',2), **{'-':P('nig',0),'=':P('nig',1),'+':P('nig',2),'*':P('nig',3)},f=P('stl',0),F=P('stl',1),T=P('stl',2),
 A=P('fir',0),B=P('fir',1),C=P('fir',2),D=P('fir',3))
CH.update({'(':P('och',0),')':P('och',1),'{':P('och',2),'}':P('och',3),'0':P('pur',0),'9':P('pur',1),'8':P('pur',2),'7':P('pur',3),'<':P('cap',0),'>':P('cap',1),'^':P('cap',2),'~':P('cap',3)}); CH.update({'[':P('min',0),']':P('min',1),'|':P('min',2)}); CH.pop('K')
def chars(sk): return {**CH,**{str(i+1):P(sk,i) for i in range(5)}}
def figure_rows(rows,sk,flip=False,rot=0):
    w=max(map(len,rows)); m=chars(sk); a=np.full((len(rows),w),255,np.uint8)
    for j,r in enumerate(rows):
        for i,ch in enumerate(r):
            if ch not in '. ': a[j,i]=m[ch]
    if flip: a=a[:,::-1]
    return np.rot90(a,rot) if rot else a
def paste(l,a,x,y):
    h,w=a.shape; x,y=int(round(x)),int(round(y))
    for j in range(h):
        for i in range(w):
            if a[j,i]!=255 and 0<=y+j<FH and 0<=x+i<FW: l[y+j,x+i]=a[j,i]
    return l
def relight(a):
    """heads are set by hand with the moon from the left; for the other light the cloth and the hair change sides"""
    if LIGHT[0]>0: return a
    b=a.copy(); h,w=a.shape
    for n in P.r:
        if n in('wht','stl','fir'): continue
        A,z=P(n,0),P.n[n]; 
        for j in range(h):
            for i in range(w):
                v=int(a[j,i])
                if A<v<A+z: b[j,i]=max(A+1,min(A+z-1,v+(1 if i>w*.68 else -1 if i<w*.3 else 0)))
    return b
def head(c,rows,x,y,sk,flip=False,rot=0,sep='line'):
    """x,y: middle of the bottom row (rot 0); rot 1: he lies on his back, face to the sky, the neck is to the right"""
    a=figure_rows(rows,sk,flip,rot); a=relight(a); l=new(); h,w=a.shape
    if rot==0: paste(l,a,int(round(x-w/2)),int(round(y-h+1)))
    elif rot==1: paste(l,a,int(round(x-w+1)),int(round(y-h/2)))
    else: paste(l,a,int(round(x)),int(round(y-h/2)))
    return over(c,l,P,sep)
# ---- skeleton ------------------------------------------------------------------------------------------------------------------------
DEF=dict(hip=(0,0),lean=0.,tw=0.,hd=(0,0),face='grin',N=(-2,9),F=(2,9),nb=-1,fb=1,nl='f',fl='b',n=(-4,0,0),f=(4,0,0),kn=-1,kf=-1,lift=0.,NA=None,FA=None,flip=False,rot=0,flare=0.,hem=0.,air=0,t=0.)
def solve(B,q):
    k=dict(q=q); hx,hy=GX+q['hip'][0],GY-B['hip']+q['hip'][1]-q['lift']; a=math.radians(q['lean']); ax,ay=math.sin(a),-math.cos(a); bx,by=math.cos(a),math.sin(a); k['ax']=(ax,ay); k['bx']=(bx,by)
    cx,cy=hx+ax*B['torso'],hy+ay*B['torso']; tw=q['tw']; W=B['sw']
    k['hip']=(hx,hy); k['ch']=(cx,cy); k['sn']=(cx-bx*(W-tw*4),cy-by*(W-tw*4)+max(0,tw)*.6); k['sf']=(cx+bx*(W-.8-tw*3),cy+by*(W-.8-tw*3)-max(0,tw)*.3)
    k['nk']=(cx+ax*B.get('nk',2)+bx*(.4+tw),cy+ay*B.get('nk',2)+by*.4)
    for s,A,T,b,e,w in (('sn','NA','N','nb','ne','nw'),('sf','FA','F','fb','fe','fw')):
        p=k[s]; t=(GX+q[A][0],GY-1-q[A][1]) if q[A] else (p[0]+q[T][0],p[1]+q[T][1]); k[e],k[w]=ik(p,t,B['up'],B['fore'],q[b])
    for s,d,T,b in (('n',-1,'n','kn'),('f',1,'f','kf')):
        h=(hx+bx*d*B['hw'],hy+by*d*B['hw']+.5); ft=q[T]; toe=ft[2]; t=(GX+ft[0]-(.6 if toe==1 else 0),GY-1-ft[1]-q['lift']-1.5-(1 if toe==1 else 0)); kn,an=ik(h,t,B['thigh'],B['shin'],q[b]); k['h'+s]=h; k['k'+s]=kn; k['a'+s]=an; k['t'+s]=toe
    k['U']=(X_-hx)*ax+(Y_-hy)*ay; k['V']=(X_-hx)*bx+(Y_-hy)*by
    return k
FEET={ # s light, S dark of the shoe or skin; drawn with the ankle at column 1
 0:[".ss..","SssS.","ZZZZZ"],1:["ss..",".ss.","ZsS.",".ZZZ"],-1:["ss.s","Ssss","ZZZ."],2:["..s","ssZ","ssZ","SsZ"],3:["SSSS","Zss.",".ss."]}
def leg(c,B,k,s,sk,far,shoe='sandal',trous=None,sep='line'):
    h,kn,an=k['h'+s],k['k'+s],k['a'+s]; r=B['leg']; b=-.42 if far else 0.; ux,uy=an[0]-kn[0],an[1]-kn[1]; n=math.hypot(ux,uy) or 1; ux/=n; uy/=n; bk=(-uy,ux) if -uy<0 else (uy,-ux)
    M=[(h[0],h[1],r[0],kn[0],kn[1],r[1],0),(kn[0],kn[1],r[1],an[0],an[1],r[2],.3),('e',kn[0]+ux*2+bk[0]*.6,kn[1]+uy*2+bk[1]*.6,r[1]*.95,r[1]*.95,.6)]
    l=skin(M,sk,b); m=l!=255
    if trous:
        t=cloth([(h[0],h[1],r[0]+.9,kn[0],kn[1],r[1]+.9,0),(kn[0],kn[1],r[1]+.9,an[0]-ux*2,an[1]-uy*2,r[2]+1.0,.3)],trous,b); over(l,t,P,'line')
    d=(X_-an[0])*-ux+(Y_-an[1])*-uy; sh=shoe if shoe!='bare' else None
    if sh=='sandal':
        for a in (1.3,3.4): w=m&(abs(d-a)<.55); l[w]=P('lea',0 if far else 1)
    if sh=='boot':
        bt=flesh(P,'lea',[(kn[0]+ux*2.5,kn[1]+uy*2.5,r[2]+1.0,an[0],an[1],r[2]+.7,.5)],(0,.5),bias=b,base=0); over(l,bt,P,'line')
    x,y=int(round(an[0])),int(round(an[1])); f=new(); S=(P(sk,1 if far else 2),P(sk,2 if far else 3)) if sh!='boot' else (P('lea',0 if far else 1),P('lea',1 if far else 2)); pic=FEET[k['t'+s]]
    stamp(f,pic,x-1,y-1 if k['t'+s]!=3 else y-2,dict(S=S[0],s=S[1],Z=P('lea',0) if sh else P(sk,1))); over(l,f); over(c,l,P,sep)
def arm(c,B,k,s,sk,far,sleeve=None,cuff=None,fist=True,sep='line',slen=.6,wide=0.,band=None,mitt=None):
    """sleeve: ramp of the cloth, slen: how far it covers the arm (0..1 upper arm, 1..2 fore arm), wide: how wide it hangs at its end"""
    a,e,w=k['s'+s],k[s+'e'],k[s+'w']; r=B['arm']; b=-.36 if far else .05; ux,uy=e[0]-a[0],e[1]-a[1]; vx,vy=w[0]-e[0],w[1]-e[1]
    l=skin([('e',a[0]+ux*.08,a[1]+uy*.08,r[0]*1.2,r[0]*1.15,1),(a[0]+ux*.2,a[1]+uy*.2,r[0],e[0],e[1],r[1],.3),(e[0]+vx*.1,e[1]+vy*.1,r[1]*1.12,w[0]-vx*.12,w[1]-vy*.12,r[2],.8)],sk,b)
    if band:
        d=math.hypot(vx,vy) or 1; p=((X_-e[0])*vx+(Y_-e[1])*vy)/d; q=abs(-(X_-e[0])*vy+(Y_-e[1])*vx)/d; m=(l!=255)&(p>d*.5)&(p<d*.5+2.1)&(q<3); l[m]=P(band,0 if far else 1); m=m&(p<d*.5+1); l[m]=P(band,1 if far else 2)
    if sleeve:
        u=min(1,slen); M=[('e',a[0],a[1],r[0]*1.3+.3,r[0]*1.25+.3,1),(a[0],a[1],r[0]+.7,a[0]+ux*u,a[1]+uy*u,r[1]+.7+(wide if slen<=1 else 0),.6)]
        if slen>1: z=slen-1; M+=[(e[0],e[1],r[1]+.8,e[0]+vx*z,e[1]+vy*z+wide*.4,r[2]+.8+wide,1)]
        over(l,cloth(M,sleeve,b),P,'line')
    over(c,l,P,sep)
    if fist: hand(c,w,sk,far)
def hand(c,w,sk,far=False,r=1.7): x,y=round(w[0]),round(w[1]); over(c,skin([('e',x,y,r,r,2)],sk,-.3 if far else .2),P,'line')
def palm(c,w,sk,dx=1,far=False):
    """an open hand, fingers spread towards dx"""
    x,y=int(round(w[0])),int(round(w[1])); l=new(); a,b=P(sk,2 if far else 3),P(sk,3 if far else 4)
    for i,j,v in ((0,0,b),(0,1,a),(0,-1,b),(dx,-2,b),(dx,0,b),(2*dx,0,a),(dx,2,a),(2*dx,-2,a),(-dx,0,a),(-dx,1,a)): l[y+j,x+i]=v
    over(c,l,P,'line')
def belt(c,k,u,w0,w1,ramp='lea',th=1,buckle=None):
    l=new(); m=(abs(k['U']-u)<th*.5+.35)&(k['V']>-w0-.3)&(k['V']<w1+.3)&(c!=255); l[m]=P(ramp,1); m2=m&(k['V']*LIGHT[0]<-.5); l[m2]=P(ramp,2)
    if buckle: b=m&(abs(k['V']-w1*.45)<1.1); l[b]=P(buckle,2); b=b&(k['U']<u); l[b]=P(buckle,1)
    over(c,l,P,'line' if th>1 else None)
def kilt(c,B,k,ramp,length=.72,w=4.,hemr=None,pat=None,sep='line',extra=(0,0),n=64):
    """cloth from the belt over both thighs; follows the knees"""
    hx,hy=k['hip']; (bx,by),(ax,ay)=k['bx'],k['ax']; q=k['q']; L=LIGHT[0]; pts=[]
    if abs(q['lean'])>60:                                     # lying: the cloth lies round the thighs
        M=[]
        for s in 'fn': h,kn=k['h'+s],k['k'+s]; M.append((h[0],h[1],w*.8,h[0]+(kn[0]-h[0])*length,h[1]+(kn[1]-h[1])*length,B['leg'][0]+1.1,0))
        l=cloth(M,ramp)
        if hemr:
            m=np.zeros(l.shape,bool)
            for s in 'nf': h,kn=k['h'+s],k['k'+s]; dx,dy=kn[0]-h[0],kn[1]-h[1]; d=math.hypot(dx,dy) or 1; u=((X_-h[0])*dx+(Y_-h[1])*dy)/d; m|=(u>d*length+.9)
            reramp(l,m,ramp,hemr)
        over(c,l,P,sep); return
    for s in 'nf': h,kn=k['h'+s],k['k'+s]; pts.append((h[0]+(kn[0]-h[0])*length,h[1]+(kn[1]-h[1])*length))
    pts.sort(key=lambda p:p[0]); (x0,y0),(x1,y1)=pts; r=B['leg'][0]+.2
    top=[(hx-bx*w+ax*.5,hy-by*w+ay*.5),(hx+bx*w+ax*.5,hy+by*w+ay*.5)]; f=q['flare']; e=q['hem']
    bot=[(x0-r-extra[0]-f*2.4,y0+.8-f*1.6-e),((x0+x1)/2-f,max(y0,y1,(y0+y1)/2+.8)+1.2-f*.6-e),(x1+r+extra[1],y1+.8-e*.3)]
    hm=hemr
    def tone(p,v):
        pl=p if L>0 else 1-p
        if hm and v>.80: return P(hm,2 if pl<.6 else 1)
        g=(p*3.4+.1)%1; t=2+(pl<.42)-(1 if g>.72 else 0)-(1 if pl>.8 else 0)
        if pat and pat(p,v): return P(pat.ramp,max(0,min(t,P.n[pat.ramp]-1)))
        return P(ramp,t)
    over(c,sheet(top,bot,tone,n=n),P,sep)
def tail(c,pts,r0,r1,ramp,sep='line',bias=0.):
    """a soft thing that hangs or flies: tapering along points"""
    M=[]; n=len(pts)-1
    for i in range(n): M.append((*pts[i],r0+(r1-r0)*i/n,*pts[i+1],r0+(r1-r0)*(i+1)/n,i*.05))
    over(c,cloth(M,ramp,bias) if P.n[ramp]==4 else flesh(P,ramp,M,(-.1,.5),bias=bias,base=0),P,sep)
# ---- props ---------------------------------------------------------------------------------------------------------------------------
def rows(c,r,x,y,sep='line',sk='ska',flip=False,rot=0): return over(c,relight(figure_rows(r,sk,flip,rot)) if False else paste(new(),relight(figure_rows(r,sk,flip,rot)),int(round(x)),int(round(y))),P,sep)
def dagger(c,w,ang,curved=False,L=11,grip='lea',sep='out'):
    hx,hy=round(w[0]),round(w[1]); lit=1 if math.sin(math.radians(ang-(45 if LIGHT[0]<0 else 135)+1e-3))>0 else -1
    def f(u,v):
        if curved: v=v+ (max(0,u-2)**2)*.028
        if -2.2<=u<1.4: return P(grip,1) if abs(v)<=.8 else None
        if 1.4<=u<2.6: return P('saf',2) if abs(v)<=2.5 else None
        if 2.6<=u<=L:
            W=1.25 if u<L*.58 else 1.25*(1-(u-L*.58)/(L*.42))+.12
            if abs(v)>W: return None
            return P('stl',2) if v*lit>-.25 else P('stl',1)
    over(c,along(f,hx,hy,ang),P,sep)
POT=[".Jj.."," "]
def pot(c,x,y,lit=1,t=0,small=False,sep='out'):
    """little clay fire pot, x,y = its middle; t: which flicker of the flame"""
    a=["..oQo..","..OQo..",".QQOOo.","QDQOOOo","QQyySyo","OQOOOo.",".oOOo.."] if not small else [".oQo.",".OQo.","QQOOo","QyySo",".OOo."]
    r=paste(new(),figure_rows(a,'ska'),x-len(a[0])//2,y-len(a)//2)
    over(c,r,P,sep)
    if lit: flame(c,int(round(x)),int(round(y))-len(a)//2-1,t)
FL=[["..A..",".AB..",".BCA.","ABDC.",".CDB."],["...A.",".A.B.",".BACB","ACDB.",".BDC."],[".A...","..BA.",".ACB.",".BDCA",".CDB."],["..A..","A.BA.",".BCB.",".CDBA",".BDC."]]
def flame(c,x,y,t=0): x,y=int(round(x)),int(round(y)); paste(c,figure_rows(FL[t%4],'ska'),x-2,y-4)
def coin(c,x,y,t=0):
    a=[["yY","SY"] and [".yY.","yYyS","ySyS",".SS."],[".Y.",".y.",".y.",".S."],["yY.","Yy.","yS.","sS."]][t%3]; over(c,paste(new(),figure_rows(a,'ska'),int(round(x))-1,int(round(y))-2),P,'out')
def glint(c,x,y,n=2):
    for i in range(-n,n+1):
        for a,b in ((i,0),(0,i)): c[y+b,x+a]=P('stl',2) if abs(i)<n else P('stl',1)

def stars(c,x,y,t,r=7):
    """three little stars that turn round a dizzy head"""
    for i in range(3):
        a=(t/8+i/3)*2*math.pi; u,v=x+math.cos(a)*r,y+math.sin(a)*2.2; u,v=int(round(u)),int(round(v)); back=math.sin(a)<-.3
        for p,q,z in ((0,0,3),(1,0,2),(-1,0,2),(0,1,1 if back else 2),(0,-1,2)) if not back else ((0,0,2),):
            c[v+q,u+p]=P('saf',z)
def puff(c,x,t,side=1,y=0):
    """dust where something hits the ground"""
    a=[["..E.",".EEe","eEee"],["..EE..",".E.eE.","Ee..eN"],[".E..e.","e....E","..e..N"]][int(t)%3]; a=figure_rows(a,"ska",side<0); paste(c,a,int(x)-(a.shape[1] if side<0 else 0),GY-len(a)+y)
def hitstar(c,x,y,r=6):
    for i in range(-r,r+1):
        for a,b in ((i,0),(0,i)):
            if 0<=y+b<FH: c[y+b,x+a]=P('wht',1)
        if abs(i)<r*.6: c[y+i,x+i]=c[y+i,x-i]=P('saf',3)
    for i in (-1,0,1):
        for j in (-1,0,1): c[y+j,x+i]=P('wht',1)

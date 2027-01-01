"""One pose in, a list of bones out; and the list of bones drawn. Everything (standing, rising, breaking) is made of the same bones."""
from bones import *
SX=dict(a=1)
B=dict(
 s=dict(ramp='bone',hip=11.2,thigh=5.9,shin=5.7,up=6.0,fo=6.0,sn=-5.2,sf=5.0,gap=1.8,rib=8,head=(2.6,-3.2),jaw=(.5,5.5),pel='pelvis',eye='eyes',foot=0),
 b=dict(ramp='old',hip=11.6,thigh=6.0,shin=5.8,up=6.4,fo=6.4,sn=-4.0,sf=3.8,gap=1.4,rib=9,head=(1.0,-4.6),jaw=(1,5.5),pel='b_pelvis',eye='eyea',foot=0))
LONG=dict(uparm=('up',1.2,1.2),loarm=('fo',1.2,1.2),thigh=('thigh',1.2,1.3),shin=('shin',1.3,1.2))
def blob(name,step=0):
    a=chars(UP[name]); return turn90(a,step//2) if step%2==0 else turn90(chars(DG[name]),step//2)
def shear(a,n):
    """leans a bone: upper rows move n px forward in clean single steps"""
    if not n: return a,0
    h,w=a.shape; k=abs(n); o=np.full((h,w+k),'.'); off=[rnd((h-1-y)/(h-1)*k) for y in range(h)]
    for y in range(h): d=off[y] if n>0 else k-off[y]; o[y,d:d+w]=a[y]
    return o,(0 if n>0 else -k)
def lay(c,hole,l,h,seam): hole=(hole&~(l!=E))|(h&(c==E)); return over(c,l,seam),hole
def draw(items,who,keep=True,finish=True):
    """items: dicts k kind, x y middle, a angle (long bones, weapons) or step st (blocky), far, sh lean, eye 0..2, seam"""
    b=B[who]; c=new(); hole=np.zeros((FH,FW),bool); gl=gh=gs=gid=None
    for q in items:
        k=q['k']; l=new(); h=np.zeros((FH,FW),bool); far=1 if q.get('far') else 0; seam=q.get('seam','out')
        if k in LONG:
            n,k0,k1=LONG[k]; L=q.get('L',b[n]); ca,sa=math.cos(math.radians(q['a']))*L/2,math.sin(math.radians(q['a']))*L/2
            longbone(l,q['x']-ca,q['y']-sa,q['x']+ca,q['y']+sa,b['ramp'],far,k0,k1,2,q.get('loose',False))
        elif k=='spine' and 'pts' in q:
            for i,(x,y) in enumerate(q['pts']):
                x,y=rnd(x),rnd(y)
                if i%2==0:
                    for d in (-1,0,1): put(l,x+d,y,col(b['ramp'],(4,3,2)[d*LIGHT[0]+1]))
                else: put(l,x,y,col(b['ramp'],2))
        elif k in ('sword','bow','arrow'): WEAPON[k](l,q,b)
        else:
            nm=b['pel'] if k=='pelvis' else f'{who}_{k}' if f'{who}_{k}' in UP else k
            if k in('hand','foot') and 'pic' in q: a=chars(q['pic'])
            else:
                a=blob(f'{who}_front'+k[5:] if q.get('front') else nm,q.get('st',0))
                if q.get('flip'): a=a[:,::-1]
                if q.get('open'): m=a.shape[1]//2+1; n=q['open']; a=np.concatenate([a[:,:m],np.full((a.shape[0],n),'.'),a[:,m:]],1)
            a,dx=shear(a,q.get('sh',0)); pic,ho=tone(a,b['ramp'],far,flat=.55 if k[:4]=='ribs' else .25 if k in('hand','foot') else 0,bias=q.get('bias',0)+(.1 if k[:5]=='skull' else 0)); eye=q.get('eye',0)
            pic[pic==250]=col(b['eye'],eye-1) if eye else OUT
            stampc(l,h,pic,ho,rnd(q['x']-(a.shape[1]-abs(q.get('sh',0))-1)/2)+dx,rnd(q['y']-(a.shape[0]-1)/2))
        g=q.get('g')
        if g and g==gid: gl=over(gl,l,q.get('in')); gh=(gh|h)&~(gl!=E)
        else:
            if gid is not None or gl is not None: c,hole=lay(c,hole,gl,gh,gs)
            gl,gh,gs,gid=l,h,seam,g
    if gl is not None: c,hole=lay(c,hole,gl,gh,gs)
    c[GY:]=E
    if finish: outline(c,hole)
    return c
# ---- weapons ---------------------------------------------------------------------------------------------------------------------
def sword(l,q,b):
    """an old plain blade, notched, held at x,y; a: 0 forward, 90 up"""
    hx,hy=rnd(q['x']),rnd(q['y']); a=q['a']; lit=1 if math.sin(math.radians(a-(135 if LIGHT[0]>0 else 45)+1e-3))>0 else -1
    def f(u,v):
        w=v*lit
        if -3.2<=u<1.5: return col('rust',0 if u>-2.4 else 1) if abs(v)<=.7 else None
        if 1.5<=u<2.6: return col('iron',2 if w>0 else 1) if abs(v)<=2.6 else None
        if 2.6<=u<=19.5:
            W=1.25 if u<16 else 1.25*(1-(u-16)/3.5)+.3
            if abs(v)>W: return None
            if 8.6<u<9.8 and w<-.35: return None
            if 12.2<u<13.6 and w<0: return col('rust',1)
            return col('iron',3) if w>.0 else col('iron',2 if u>5 else 1)
    g=along(f,hx,hy,a,24); l[g!=E]=g[g!=E]
def bow(l,q,b):
    """x,y grip; a: direction of the shot; pull: how far the string is drawn (px); string runs on the archer's side"""
    hx,hy=rnd(q['x']),rnd(q['y']); a=math.radians(q['a']); ca,sa=math.cos(a),-math.sin(a); pull=q.get('pull',0); p=pull/9
    T=lambda u,v: (hx+u*ca-v*sa,hy+u*sa+v*ca)
    H=9.6-1.2*p; bk=-3.2-1.9*p; tip=[T(bk,-H),T(bk,H)]
    nock=T(-pull-3.2 if pull else bk,0) if q.get('str',1) else None
    for t in tip:
        for (x,y) in line(*t,*nock): put(l,x,y,col('string'))
    last=None
    for i in range(-40,41):
        v=i/40*H; u=.6+(bk-.6)*abs(i/40)**1.9; x,y=map(rnd,T(u,v))
        if (x,y)==last: continue
        last=(x,y); j=3 if i<-6 else 2
        if abs(i)<7: j=1
        if abs(i)>36: j=3
        put(l,x,y,col('wood',j))
        if 6<abs(i)<30:
            x2,y2=map(rnd,T(u-1,v)); 
            if l[y2,x2]==E: put(l,x2,y2,col('wood',max(0,j-1)))
def arrow(l,q,b=None):
    """middle at x,y; a: 0 forward, 90 up; 13 px"""
    a=math.radians(q['a']); ca,sa=math.cos(a),-math.sin(a); n=q.get('n',6); x,y=q['x'],q['y']; pts=line(x-ca*n,y-sa*n,x+ca*n,y+sa*n); m=len(pts); steep=abs(sa)>abs(ca)
    for i,(px,py) in enumerate(pts):
        put(l,px,py,col('wood',3 if i>3 else 2))
        if i<4 and not q.get('bare'):
            for d in (-1,1):
                if i==(3 if d>0 else 9): continue
                X,Y=(px+d,py) if steep else (px,py+d)
                if 0<=Y<FH and l[Y,X]==E: l[Y,X]=col('fletch',1 if d<0 else 0)
        if i>=m-3: put(l,px,py,col('iron',3))
        if i==m-3:
            for d in (-1,1): X,Y=(px+d,py) if steep else (px,py+d); put(l,X,Y,col('iron',2 if d<0 else 1))
WEAPON=dict(sword=sword,bow=bow,arrow=arrow)
# ---- one pose -----------------------------------------------------------------------------------------------------------------------
FIST=["BBB","BBd","BB."]; OPEN=["BB.","BBB","B.B"]; CLAW=["BB.","BBB","BdB","B.B"]
FEET={0:[".BB..","BBBBB"],1:["BB..",".BBB","..BB"],-1:["..BB",".BB.","BBB."]}
AL=6.6
DEF=dict(hip=(0,0),ch=(0,0),sh=0,hd=(0,0),hs=0,jaw=0,eye=2,N=(-2,11),F=(2,11),nb=-1,fb=1,n=(-4,0,0),f=(4,0,0),kn=-1,kf=-1,nh='claw',fh='claw',nl='f',fl='b',sw=None,bow=None,arr=None,ribarrows=(),pb=0,wz='f',flip=0,front=0,sst=0,tw=0,ne=None)
def pose(who,**p):
    b=B[who]; q=dict(DEF); bad=set(p)-set(q); assert not bad,bad; q.update(p)
    hx,hy=GX+q['hip'][0],GY-b['hip']+q['hip'][1]; rh=b['rib']; cx,cy=hx+q['ch'][0],hy-1.5-b['gap']-rh/2+q['ch'][1]      # middle of the ribcage
    top=cy-rh/2+1.2; s=q['sh']; sn=(cx+b['sn']+s*.8+q['tw'],top+.5); sf=(cx+b['sf']+s*.8-q['tw'],top+.3); skx,sky=cx+b['head'][0]+s+q['hd'][0],top+b['head'][1]-1+q['hd'][1]; it={}
    def arm(S,T,side,far,mode,ne=None):
        el,wr=ik(S,T,b['up'],b['fo'],side)
        if ne: el,wr=(S[0]+ne[0],S[1]+ne[1]),T          # elbow given: the upper arm points into the picture
        r_=math.hypot(wr[0]-el[0],wr[1]-el[1])+1e-6; hnd=(wr[0]+(wr[0]-el[0])/r_,wr[1]+(wr[1]-el[1])/r_)
        mid=lambda a,c: dict(x=(a[0]+c[0])/2,y=(a[1]+c[1])/2,a=math.degrees(math.atan2(c[1]-a[1],c[0]-a[0])),**(dict(L=math.hypot(c[1]-a[1],c[0]-a[0])) if ne else {}))
        ang=math.degrees(math.atan2(wr[1]-el[1],wr[0]-el[0])); rows=dict(fist=FIST,claw=CLAW,open=OPEN)[mode]; st=int(round((ang-90)/90))%4
        pic=[''.join(r) for r in turn90(chars(rows),st)]
        g='arm%d'%far; return [dict(k='uparm',far=far,g=g,**mid(S,el)),dict(k='loarm',far=far,g=g,**mid(el,wr)),dict(k='hand',far=far,g=g,x=hnd[0],y=hnd[1],pic=pic,st=(st*2)%8)],hnd
    def leg(H,foot,side,far):
        fx,fy,t=GX+foot[0],GY-1-foot[1],foot[2]; kn,an=ik(H,(fx-(1 if t>0 else 0),fy-1.6-(1 if t else 0)),b['thigh'],b['shin'],side)
        mid=lambda a,c: dict(x=(a[0]+c[0])/2,y=(a[1]+c[1])/2,a=math.degrees(math.atan2(c[1]-a[1],c[0]-a[0])))
        pic=FEET[t]; w,h=len(pic[0]),len(pic); ay=rnd(an[1]+.6); g='leg%d'%far; return [dict(k='thigh',far=far,g=g,**mid(H,kn)),dict(k='shin',far=far,g=g,**mid(kn,an)),dict(k='foot',far=far,g=g,x=rnd(an[0])-1+(w-1)/2,y=ay+(h-1)/2,pic=pic,st=(0,1,7)[t])]
    N,wn=arm(sn,(sn[0]+q['N'][0],sn[1]+q['N'][1]),q['nb'],0,q['nh'],q['ne']); F,wf=arm(sf,(sf[0]+q['F'][0],sf[1]+q['F'][1]),q['fb'],1,q['fh'])
    far=leg((hx+2.2,hy+.8),q['f'],q['kf'],1); near=leg((hx-1.8,hy+.8),q['n'],q['kn'],0)
    x0,y0,x1,y1=hx-.3,hy-2,cx-.3,cy+rh/2-.4; n=max(2,int(round(y0-y1))); pts=[(x0+(x1-x0)*i/n+q['pb']*math.sin(math.pi*i/n),y0+(y1-y0)*i/n) for i in range(0,n+1)]
    spine=dict(k='spine',g='torso',pts=pts,x=(x0+x1)/2,y=(y0+y1)/2); neck=dict(k='neck')
    ribs=dict(k='ribs',g='torso',x=cx,y=cy,sh=s); pel=dict(k='pelvis',g='torso',x=hx,y=hy); skull=dict(k='skull',g='head',x=skx,y=sky,sh=q['hs'],eye=q['eye'],flip=q['flip'],front=q['front'],st=q['sst']); jaw=dict(k='jaw',g='head',x=skx+b['jaw'][0]*(0 if q['front'] else -1 if q['flip'] else 1)-q['hs']*.3,y=sky+b['jaw'][1]+q['jaw'],flip=q['flip'])
    O=[]
    wp=[]
    if q['sw'] is not None: wp=[dict(k='sword',x=wn[0],y=wn[1],a=q['sw'])]
    if q['bow'] is not None: a,pull=q['bow'][:2]; wp=[dict(k='bow',x=wf[0],y=wf[1],a=a,pull=pull,str=1)]
    if q['fl']=='b' and q['bow'] is None: O+=F
    O+=far+near
    for x,y,a in q['ribarrows']: O.append(dict(k='arrow',x=cx+x,y=cy+y,a=a,n=5))
    O+=[pel,ribs,spine]
    if q['sw'] is not None and q['wz']=='b': O+=wp
    if q['nl']=='b': O+=N[:2]
    O+=[jaw,skull]
    if q['nl']=='b': O+=N[2:]
    if q['bow'] is not None: O+=F[:2]+wp+F[2:]
    elif q['fl']=='f': O+=F
    ar=[]
    if q['arr'] is not None:                                 # ('string',) lies on the bow; ('hand',deg,shift) is held by the near hand
        if q['arr'][0]=='string': an,pu=q['bow'][:2]; r=math.radians(an); u=-pu-3.2+AL if pu else AL-4; ar=[dict(k='arrow',x=rnd(wf[0])+u*math.cos(r),y=rnd(wf[1])-u*math.sin(r),a=an,n=AL)]
        else: r=math.radians(q['arr'][1]); u=q['arr'][2]; ar=[dict(k='arrow',x=wn[0]+u*math.cos(r),y=wn[1]-u*math.sin(r),a=q['arr'][1],n=AL)]
    if q['sw'] is not None and q['wz']=='f': O+=N[:2]+wp+N[2:]
    elif q['nl']=='b': pass
    else: O+=N[:2]+ar+N[2:]
    meta=dict(wn=wn,wf=wf,sn=sn,sf=sf,sk=(skx,sky))
    return O,meta

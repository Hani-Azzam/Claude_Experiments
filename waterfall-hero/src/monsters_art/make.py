"""python3 make.py  ->  ../../assets/monsters.png and monsters.json, and ../../work/monsters/atlas.png to look at.
Names, anchors and the meaning of every table are written down in ../../docs/monster-sprites.md.
Every move is drawn twice: lit for one who faces right, and lit from the other side for the mirrored one (names ending in _l)."""
import sys,os,json
sys.dont_write_bytecode=True
from broken import *
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,'../../assets/'); WK=os.path.join(HERE,'../../work/monsters/'); os.makedirs(WK,exist_ok=True); W=512
KINDS=['skull','jaw','ribs','spine','pelvis','uparm','loarm','hand','thigh','shin','foot','sword','bow','arrow','skull2','ribs2','rib']; STEPS={k:16 if k in LONG or k in WEAPON else 8 for k in KINDS}
MID=dict(sword=8.2,bow=-1.4)                                        # the middle of a weapon, seen from the hand
pics={}; J=dict(first=320,colours=C,ramps=R,kinds=KINDS,steps=STEPS,sprites={},ms={},loop=[],px={},marks={},bones={},lost={},hand={},at={},rest={},half={})
def crop(c): y,x=np.nonzero(c!=E); return c[y.min():y.max()+1,x.min():x.max()+1],x.min(),y.min()
def add_(name,c,at=(GX,GY-1)):
    if (c[:,0]!=E).any() or (c[:,-1]!=E).any() or (c[0]!=E).any(): raise SystemExit(name+' is cut off')
    a,x,y=crop(c); k=(a.shape,a.tobytes()); pics.setdefault(k,a); J['sprites'].setdefault(name,[]).append([k,int(at[0]-x),int(at[1]-y)])
def bones(items):
    o=[]
    for q in items:
        k=q['k']; x,y=q['x'],q['y']
        if k in WEAPON:
            a=math.radians(q['a']); m=MID.get(k,0); x+=m*math.cos(a); y-=m*math.sin(a); s=rnd(-q['a']/22.5)%16
        elif k in LONG: s=rnd(q['a']/22.5)%16
        else: s=q.get('st',0)%8
        o.append([KINDS.index(k),rnd(x-GX),rnd(y-GY+1),s])
    return o
for n,fr in MOVES.items():
    nm='skel_'+n; J['ms'][nm]=[ms for ms,_ in fr]
    for side,l in (('',1),('_l',-1)):
        LIGHT[0]=l
        for _,it in fr: add_(nm+side,draw(it,n[0]))
    LIGHT[0]=1; J['bones'][nm]=[bones(it) for _,it in fr]
    if n in LOST: J['lost'][nm]=[bones(it) for it in LOST[n]]      # what flies off at the first hit
    if n in LOOP: J['loop'].append(nm)
    if n in PX: J['px'][nm]=PX[n]
    if n in MARK: J['marks'][nm]=MARK[n]
    if n in META: J['hand'][nm]=[[rnd(m['wn' if n[0]=='s' else 'wf'][0]-GX),rnd(m['wn' if n[0]=='s' else 'wf'][1]-GY+1),round((p['sw'] if n[0]=='s' else p['bow'][0])%360)] for m,p in META[n]]
for suf in ('','_u','_d'):                                          # where the arrow is when it leaves: as at full draw, but with the string forward
    q=[i for i in MOVES['b_draw'+suf][1][1] if i['k']=='arrow'][-1]; J['at']['skel_b_loose'+suf]=J['at']['skel_b2_loose'+suf]=[rnd(q['x']-GX),rnd(q['y']-GY+1),round(q['a'],1)]
# ---- loose bones, each in all its turning steps --------------------------------------------------------------------------------------------
FLAT=dict(skull=[0,2,4,6],jaw=[0,4],ribs=[0,4],spine=[2,6],pelvis=[0,4],uparm=[0,8],loarm=[0,8],hand=[0,2,4,6],thigh=[0,8],shin=[0,8],foot=[0,4],sword=[0,8],bow=[4,12],arrow=[0,8],skull2=[0,2,4,6],ribs2=[0,4],rib=[0,4])
for w in 'sb':
    for k in KINDS:
        if k=='sword' and w=='b' or k in('bow','arrow') and w=='s': continue
        half=[]
        for side,l in (('',1),('_l',-1)):
            LIGHT[0]=l
            for s in range(STEPS[k]):
                q=dict(k=k,x=GX,y=40); x0,y0=GX,40
                if k in WEAPON: q['a']=-s*22.5; a=math.radians(q['a']); m=MID.get(k,0); q['x']-=m*math.cos(a); q['y']+=m*math.sin(a); q['n']=AL
                elif k in LONG: q['a']=s*22.5; q['loose']=True
                else: q['st']=s
                c=draw([q],w); add_(f'skel_{w}_{k}{side}',c,(GX,40))
                if l>0: y=np.nonzero(c!=E)[0]; half.append(int(y.max()-1-40))
        J['rest'][f'skel_{w}_{k}']=FLAT[k]; J['half'][f'skel_{w}_{k}']=half
LIGHT[0]=1
# ---- arrows ---------------------------------------------------------------------------------------------------------------------------------
for s in range(32): add_('skel_arrow',draw([dict(k='arrow',x=GX,y=40,a=-s*11.25,n=AL)],'b'),(GX,40))
def part(front,s):
    l=new(); arrow(l,dict(x=GX,y=40,a=-s*22.5,n=AL)); a=math.radians(s*22.5); u=(X_-GX)*math.cos(a)+(Y_-40)*math.sin(a); m=3.4 if front else -3.4; l[(u<-.2) if front else (u>.4)]=E
    outline(l); return l,(rnd(GX+m*math.cos(a)),rnd(40+m*math.sin(a)))
Y_,X_=np.mgrid[:FH,:FW].astype(float)
for n,f in (('skel_arrow_a',1),('skel_arrow_b',0)):
    for s in range(16): add_(n,*part(f,s))
def stuck(ang,d):
    """the point has gone in at GX,40; the tail trembles by d pixels"""
    l=new(); a=math.radians(ang); ca,sa=math.cos(a),-math.sin(a); L=10; nx,ny=-sa,ca; pts=[]
    for i in range(L+1): b=d*(i/L)**2; pts.append((rnd(GX-ca*i+nx*b),rnd(40-sa*i+ny*b)))
    st=abs(sa)>abs(ca)
    for i,(x,y) in enumerate(pts):
        put(l,x,y,col('wood',3 if i<7 else 2))
        if i>=L-3:
            for e in (-1,1):
                X,Y=(x+e,y) if st else (x,y+e)
                if l[Y,X]==E: l[Y,X]=col('fletch',1 if e<0 else 0)
    return outline(l)
for n,a in (('skel_arrow_stuck',0),('skel_arrow_stuck_dn',-45)):
    for d in (-1.6,1.4,-.9,0): add_(n,stuck(a,d),(GX,40))
J['ms']['skel_arrow_stuck']=J['ms']['skel_arrow_stuck_dn']=[50,50,60,1000]
# ---- the thin cold swoosh: it follows the way of the real tip ---------------------------------------------------------------------------------
tips=[]
for n,i in (('s_wind',4),('s_swing',0),('s_swing',1),('s_swing',2)):
    m,p=META[n][i]; a=math.radians(p['sw']); tips.append((m['wn'][0]+19*math.cos(a),m['wn'][1]-19*math.sin(a)))
cx,cy=GX+2,GY-19; T=np.unwrap([math.atan2(cy-y,x-cx) for x,y in tips]); RR=[math.hypot(x-cx,y-cy) for x,y in tips]
def swoosh(a0,a1,w,frag):
    """a0 tail, a1 head, as positions 0..3 along the four tips; frag: how broken up it is"""
    l=new()
    for i in range(700):
        u=i/699; t=a0+(a1-a0)*u; th=np.interp(t,range(4),T); r=np.interp(t,range(4),RR); d=w*u**1.1
        for j in range(int(d*4)+1):
            q=j/4; rr=r-q
            if frag and math.sin(t*19+1)<frag-.9+.5*(q>.9): continue
            put(l,rnd(cx+rr*math.cos(th)),rnd(cy-rr*math.sin(th)),col('cold',2 if q<.8 and u>.45 else 1 if q<1.6 and u>.2 else 0))
    l[GY:]=E; return l
for a in ((.05,1.0,1.6,0),(.55,2.0,2.6,0),(1.35,3.0,1.5,.9)): add_('skel_s_swoosh',swoosh(*a))
# ---- dust and chips ------------------------------------------------------------------------------------------------------------------------------
DUST=[["....33....","...3443...","..344443..",".34444443."],["...3...3....",".344.3443...","34443444433.","234433344432"],["..3....33...3.",".343..3443..3.","3443.3333343.3","22.3322.233222"],[".3.....3....3...","3.3..33.3..3.3..","2..3..2..23..2.2"],["3......3......3.","..2.......2....."]]
for r in DUST:
    a,_=tone(chars([x.replace('3','3').replace('4','4') for x in r]),'bone'); c=new(); stampc(c,np.zeros((FH,FW),bool),a,_,GX-len(r[0])//2,GY-len(r)); add_('skel_dust',c)
CHIP=[["44","3."],["45.",".43"],["4","3"],["54","43"]]
for r in CHIP:
    for k in range(4):
        a=turn90(chars(r),k); b,_=tone(a,'bone'); c=new(); stampc(c,np.zeros((FH,FW),bool),b,_,GX,40); add_('skel_chip',c,(GX,40))
# ---- shelves ------------------------------------------------------------------------------------------------------------------------------------------
x=y=h=0; pos={}
for k,a in sorted(pics.items(),key=lambda q:(-q[0][0][0],-q[0][0][1])):
    if x+a.shape[1]>W: x=0; y+=h; h=0
    pos[k]=(x,y); h=max(h,a.shape[0]); x+=a.shape[1]
S=np.full((y+h,W),E,np.uint8)
for k,a in pics.items(): X,Y=pos[k]; S[Y:Y+a.shape[0],X:X+a.shape[1]]=a
for n,f in J['sprites'].items(): J['sprites'][n]=[[*pos[q[0]],q[0][0][1],q[0][0][0],*q[1:]] for q in f]
im=Image.fromarray(S,'P'); im.putpalette(table().tobytes()); im.save(A+'monsters.png',optimize=True); json.dump(J,open(A+'monsters.json','w'),separators=(',',':'),default=int)
v=np.zeros((*S.shape,3),np.uint8); v[:]=(44,70,92); v[S!=E]=table()[S[S!=E]]; Image.fromarray(v).resize((W*3,S.shape[0]*3),0).save(WK+'atlas.png')
print('monsters.png',S.shape[::-1],os.path.getsize(A+'monsters.png')//1024,'KB, json',os.path.getsize(A+'monsters.json')//1024,'KB,',len(pics),'pictures,',sum(map(len,J['sprites'].values())),'frames,',len(C),'colours (320 to',319+len(C),')')

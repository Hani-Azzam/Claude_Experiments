"""python3 make.py  ->  ../../assets/hero.png and hero.json, and the lines of POSES in ../game/hero-sim.js that belong to the drawing.
Every move is drawn twice: lit for a hero who faces right, and lit from the other side for the mirrored one (names ending in _l)."""
import sys,os,json,re
sys.dont_write_bytecode=True
from hero import *; from moves import MOVES,PX,LOOP
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(D,'../../assets/'); SIM=os.path.join(D,'../game/hero-sim.js'); W=512
pics={}; J={'colours':P.c,'ramps':{k:P.r[k] for k in P.r},'sprites':{},'ms':{}}; hands={}
def crop(c):
    y,x=np.nonzero(c!=255); return c[y.min():y.max()+1,x.min():x.max()+1],x.min(),y.min()
def add(name,c,extra=(),at=(GX,GY-1)):
    assert not ((c[:,0]!=255).any() or (c[:,-1]!=255).any() or (c[0]!=255).any()),name+' is cut off'
    a,x,y=crop(c); k=(a.shape,a.tobytes()); pics.setdefault(k,a); J['sprites'].setdefault(name,[]).append([k,int(at[0]-x),int(at[1]-y),*extra])
for side,l in (('',1),('_l',-1)):
    LIGHT[0]=l
    for n,fr in MOVES.items():
        for ms,p in fr:
            c,k=pose(**p); add('hero_'+n+side,c,k['cape'])
            if l>0: s=p.get('sw'); hands.setdefault(n,[]).append([int(k['hand'][0]),int(k['hand'][1]),0 if s is None else round(s/22.5)%16,1 if p.get('sl') in('b','n') else 0]); J['ms'].setdefault(n,[]).append(ms)
LIGHT[0]=1; c=new(); sword(c,GX,GY-30,0); outline(c); add('hero_blade',c,at=(GX+11,GY-30))
# shelves
x=y=h=0; pos={}
for k,a in sorted(pics.items(),key=lambda q:(-q[0][0][0],-q[0][0][1])):
    if x+a.shape[1]>W: x=0; y+=h; h=0
    pos[k]=(x,y); h=max(h,a.shape[0]); x+=a.shape[1]
S=np.full((y+h,W),255,np.uint8)
for k,a in pics.items(): X,Y=pos[k]; S[Y:Y+a.shape[0],X:X+a.shape[1]]=a
for n,f in J['sprites'].items(): J['sprites'][n]=[[*pos[q[0]],q[0][0][1],q[0][0][0],*q[1:]] for q in f]
J['loop']=sorted(LOOP); im=Image.fromarray(S,'P'); im.putpalette(P.table().tobytes()); im.save(A+'hero.png',optimize=True); json.dump(J,open(A+'hero.json','w'),separators=(',',':'))
print('hero.png',S.shape[::-1],os.path.getsize(A+'hero.png')//1024,'KB,',len(pics),'pictures,',len(P.c),'colours')
if 'poses' in sys.argv:                                 # the other lines of the table, and everything else in the file, stay as they are
    t=open(SIM).read(); n0=t.index('const POSES = {'); n1=t.index('\n};',n0); body=t[n0:n1]; hits=dict(swing1=[1,2,3],swing2=[1,2,3],swing3=[2,3,4],air=[1,2,3,4],throw=[2],throw_air=[2])
    for n in MOVES:
        if n.endswith('_e'): continue
        ms=J['ms'][n]; line=f"  {n}: {{ "+(f"px: {PX[n]}" if n in PX else 'ms: '+json.dumps(ms))+(', loop: 1' if n in LOOP else '')+(f", hits: {hits[n]}" if n in hits else '')+', hand: '+json.dumps(hands[n])+' }'
        if re.search(rf'(?m)^  {n}: .*$',body): body=re.sub(rf'(?m)^  {n}: .*?(,?)$',lambda m: line+m.group(1),body)
        else: body+=',\n'+line
    open(SIM,'w').write(t[:n0]+body+t[n1:]); print('POSES written')

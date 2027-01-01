"""python3 breaks.py  ->  ../assets/breaks.png, breaks.json: what stands behind every one-way platform of the river level, so that the ground slam can break it.
The world is painted once more without the platforms (world.py is run with their strokes left out); where the two pictures differ is the platform.
breaks.json: one entry per platform, in the order of level.json oneway: x y w h in the level, sx sy in breaks.png, mat. Colour 254 in breaks.png: leave what is there.
Of tall things only a part breaks: the head of a needle (a torn stump stays), the end of a bough."""
import os, sys, json, random, numpy as np
sys.dont_write_bytecode=True
from PIL import Image
import layout as Y, world as Z, view
A=view.A; KEEP=254; w=Z.w; real={k:getattr(Z,k) for k in ('needle','ledge','plank_deck','bridge_art','bracket','paperlamp')}; lay={k:getattr(w,k) for k in ('limb','leaves','moss','rockmass')}
LAMPS={2420:[(2430,179),(2466,179)],2584:[(2628,181)],2706:[(2711,171)],2966:[(2973,173),(3008,173)],3094:[(3144,173)],2772:[(2768,129)]}
nothing=lambda *a,**k: None
for k in real: setattr(Z,k,nothing)
ONE={(l['x0'],l['y']) for l in Y.ledges}; PADS={(449,173),(410,149),((1096+1131)/2,179),((1170+1204)/2,209),(3006,116),(3040,110)}
LIMBS={(438,173),(398,150),(1098,180),(1202,210),(3040,112)}
def limb(p,*a,**k): return None if tuple(p[-1]) in LIMBS else lay['limb'](p,*a,**k)
def leaves(cx,cy,*a,**k): return None if (cx,cy) in PADS else lay['leaves'](cx,cy,*a,**k)
TOPS={(l['x0'],tuple(l['top'])) for l in Y.ledges}
def moss(x0,tops,*a,**k): return None if (x0,tuple(tops)) in TOPS else lay['moss'](x0,tops,*a,**k)
def rockmass(m,x0,*a,**k): return None if x0==1780 else lay['rockmass'](m,x0,*a,**k)
w.limb,w.leaves,w.moss,w.rockmass=limb,leaves,moss,rockmass
for z in range(1,7): getattr(Z,f'zone{z}')()
bare=w.im.copy(); full=np.array(Image.open(f'{A}/world.png')); frontA=np.array(Image.open(f'{A}/front.png')); assert not (full==KEEP).any()
MAT=dict(cliffledge='stone',veil='water',ledge='leaf',needle='stone',branch='leaf',capstone='stone',cap='crystal',deck='wood',bridge='wood',hollow='wood',nook='wood',bough='leaf',high='stone')
H,W=full.shape; X=np.arange(W)[None,:]; YY=np.arange(H)[:,None]; out=[]; pics=[]; taken=np.zeros((H,W),bool); diff=bare!=full
def area(l):
    """the part of the picture that belongs to this platform"""
    x0,x1,y,k=l['x0'],l['x1'],l['y'],l['kind']; r=random.Random(x0); m=np.zeros((H,W),bool)
    if k=='needle':                                     # its head: torn off along a ragged line
        cut=y+15
        for x in range(x0-9,x1+9): cut=max(y+11,min(y+20,cut+r.choice((-2,-1,0,0,1,2)))); m[y-10:cut,x]=True
        return m
    a,b={436:(425,469),396:(385,431),1096:(1085,1134),1170:(1175,1215)}.get(x0,(x0-3,x1+3))
    if k=='bridge':
        for i,t in enumerate(l['top']+[l['top'][-1]]*2): m[y-26:t+5,x0+i]=True
        return m
    if k=='bough': b=3060
    if k=='cap': a,b=x0-28,x1+28
    m[y-(20 if k=='cap' else 14):y+(40 if k in('high','capstone','cap') else 26),a:b]=True
    for lx,ly in LAMPS.get(x0,()): m[ly-2:ly+22,lx-13:lx+14]=True
    return m
def veil(im):
    """the first fall without the rock in it: the bright line of foam gives way to water from just below"""
    o=im.copy()
    for y in range(189,181,-1):
        for x in range(82,116):
            if 88<=o[y,x]<100:
                v=o[y+1,x]; c=[o[y,q] for q in (x-1,x+1,x-2,x+2) if 40<=o[y,q]<56]; o[y,x]=v if 40<=v<56 else c[0] if c else (6 if im is full else 255)
    return o
order=sorted(range(len(Y.ledges)),key=lambda i:Y.ledges[i]['kind']!='bridge'); got={}
for i in order:
    l=Y.ledges[i]
    if l['kind']=='veil': continue
    m=area(l)&diff&~taken; taken|=m; b=np.where(m,bare,KEEP).astype(np.uint8)
    if l['kind']=='needle':                             # moonlight on the torn edge of the stump
        for x in range(l['x0']-9,l['x1']+9):
            c=np.flatnonzero(m[:,x])
            if len(c):
                for q,up in ((1,2),(2,1)):
                    v=full[c[-1]+q,x]
                    if 6<=v<13 and not m[c[-1]+q,x]: b[c[-1]+q,x]=min(11,v+up)
    got[i]=b
def crop(b):
    y,x=np.nonzero(b!=KEEP); return b[y.min():y.max()+1,x.min():x.max()+1],int(x.min()),int(y.min())
J={'platforms':[],'front':None}
def put(b,d): a,x,y=crop(b); d.update(x=x,y=y,w=a.shape[1],h=a.shape[0]); pics.append((a,d)); return d
for i,l in enumerate(Y.ledges):
    if l['kind']=='veil':
        v=veil(full); J['platforms'].append(put(np.where(v!=full,v,KEEP).astype(np.uint8),dict(mat='water'))); v=veil(frontA); J['front']=put(np.where(v!=frontA,v,KEEP).astype(np.uint8),dict(of=i)); continue
    J['platforms'].append(put(got[i],dict(mat=MAT[l['kind']])))
x=y=h=0; WD=256
for a,d in sorted(pics,key=lambda q:-q[0].shape[0]):
    if x+a.shape[1]>WD: x=0; y+=h; h=0
    d['sx'],d['sy']=x,y; x+=a.shape[1]; h=max(h,a.shape[0])
S=np.full((y+h,WD),KEEP,np.uint8)
for a,d in pics: S[d['sy']:d['sy']+a.shape[0],d['sx']:d['sx']+a.shape[1]]=a
im=Image.fromarray(S,'P'); im.putpalette(Image.open(f'{A}/world.png').getpalette() or [0]*768); im.save(f'{A}/breaks.png',optimize=True); json.dump(J,open(f'{A}/breaks.json','w'),separators=(',',':'))
print('breaks.png',S.shape[::-1],os.path.getsize(f'{A}/breaks.png'),'bytes;','changed elsewhere and left alone:',int((diff&~taken).sum()),'pixels')
if len(sys.argv)>1:                                     # a picture of the whole level with every platform gone
    o=full.copy()
    for b in got.values(): o[b!=KEEP]=b[b!=KEEP]
    v=veil(full); o[v!=full]=v[v!=full]; np.save(sys.argv[1],o)

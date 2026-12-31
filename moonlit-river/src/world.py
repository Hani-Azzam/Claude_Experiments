"""The main world, painted zone by zone from large shapes to small ones. Everything the fox can stand on wears a bright moss lip."""
from paint import *
import layout as Y, orig, view, sys, os, pickle
W,H=Y.W,Y.H; O=orig.load(); OX,OY=24,44
w=Layer(W,H,seed=3); fr=Layer(W,H,seed=4)     # fr: thin things in front of the fox (grass, falling water)
im=w.im
def rng(s): return random.Random(s)
def curve(xs,ys,x0,x1,rough=6,seed=1,s=11):
    X=np.arange(x0,x1); return np.interp(X,xs,ys)+(n1(W,s,seed)[x0:x1]-.5)*2*rough+(n1(W,4,seed+1)[x0:x1]-.5)*rough*.5
def below(x0,x1,top,y1=None,y0=0):
    """window mask of everything under a height line"""
    m=w.Y[:,x0:x1]>=top[None,:]
    if y1 is not None: m&=w.Y[:,x0:x1]<(y1[None,:] if hasattr(y1,'shape') else y1)
    return m
def cliff(x0,x1,top,foot=None,bias=-.9,sx=12,sy=19,seed=21,light=.9,hi=5,moss=True,vines=.2,bright=0,fade=None,deep=.004,**k):
    """background cliff: darker than what you stand on"""
    m=below(x0,x1,top,foot); b=bias
    if fade is not None: b=bias+fade(w.X[:,x0:x1],w.Y[:,x0:x1])
    w.rockmass(m,x0,0,sx,sy,seed,b,hi=hi,light=light,deep=deep,**k)
    if moss: w.moss(x0,[int(t)+1 for t in top],bright,vines,(4,17),.1,seed,3)
    return m
def solids(sel): return [s for s in Y.solids if sel(s)]
def tops(lst,x0,x1):
    t=[None]*(x1-x0)
    for s in lst:
        for i,y in enumerate(s['top']):
            q=s['x0']+i-x0
            if 0<=q<x1-x0: t[q]=y if t[q] is None else min(t[q],y)
    return t
def rocks(lst,x0,x1,foot,seed=33,sx=13,sy=15,flare=5,bias=0.,vines=.2,grass=.22,flowers=.02,ramp=ROCK,deep=.02,light=1.3,moss=True,vlen=(3,13),**k):
    """walkable rock: union of the blocks, sides swelling outward below, down to the water line foot(x)"""
    m=np.zeros((H,x1-x0),bool); t=tops(lst,x0,x1); n=noise(x1-x0,H,5,9,seed+7,x0)
    for i,y in enumerate(t):
        if y is not None: m[y:,i]=True
    core=m.copy(); g=np.zeros_like(m)
    for s in lst:
        for side,xe in ((-1,s['x0']),(1,s['x1']-1)):
            yt=s['top'][0 if side<0 else -1]
            for y in range(yt+3,H):
                f=int(flare*min(1,(y-yt)/34)*(.35+n[y,min(x1-x0-1,max(0,xe-x0))]*1.1))
                for q in range(1,f+1):
                    z=xe-x0+side*q
                    if 0<=z<x1-x0: g[y,z]=True
    m|=g; ft=np.array([foot(x) for x in range(x0,x1)]) if callable(foot) else np.full(x1-x0,foot); m&=w.Y[:,x0:x1]<ft[None,:]
    w.rockmass(m,x0,0,sx,sy,seed,bias,ramp,light=light,deep=deep,**k)
    if moss: w.moss(x0,t,1,vines,vlen,grass,seed,4,flowers=flowers)
    return m,t
def stonein(s,seed,ry=13,foam=True,bias=.1):
    """a round stone standing in the water; its flat crown is the collision top"""
    cx=(s['x0']+s['x1']-1)/2; rx=(s['x1']-s['x0'])/2+2; y=s['y']; X=w.X[:, s['x0']-8:s['x1']+8]; Yy=w.Y[:, s['x0']-8:s['x1']+8]; x0=s['x0']-8; n=noise(X.shape[1],H,5,4,seed,x0)
    m=(np.abs((X-cx)/(rx+n*3))**2.6+np.abs((Yy-(y+ry*.55))/(ry*.62+n*2))**2.2<1)&(Yy>=y)
    for i,t in enumerate(s['top']): m[:t,8+i]=False; m[t:y+int(ry*.7),8+i]=True
    v=2.75-(Yy-y-ry*.5)/ry*2.1-(X-cx)/rx*1.25+n*1.3-.5+bias; w.shade(m,v,x0,0); w.moss(s['x0'],s['top'],1,.1,(2,5),.2,seed,3)
    if foam:
        for i in range(m.shape[1]):
            c=np.flatnonzero(m[:,i])
            if len(c):
                b=c[-1]+1
                for q in range(0,3):
                    if B8[(b+q)%8,(x0+i)%8]<.62-q*.2: w.px(x0+i,b+q,MI+(i//2+q)%12)
def needle(L,foot,seed,bias=-.55):
    """tall thin rock with a flat mossy cap: a high step (one-way), slim enough to run past in front of"""
    x0,x1,y=L['x0'],L['x1'],L['y']; a=x0-10; b=x1+10; n=noise(b-a,H,6,11,seed,a); m=np.zeros((H,b-a),bool); wd=x1-x0; c=(x0+x1)/2
    for yy in range(y,foot):
        t=(yy-y)/(foot-y); hw=wd/2*(1-.42*math.sin(min(1,t*2.2)*math.pi/2)+.62*max(0,t-.45)**1.3); 
        for x in range(a,b):
            if abs(x-c-math.sin(yy*.05+seed)*3*t)<hw+(n[yy,x-a]-.5)*6*min(1,t*6): m[yy,x-a]=True
    for i,t in enumerate(L['top']): m[:t,x0-a+i]=False; m[t:t+4,x0-a+i]=True
    w.rockmass(m,a,0,8,15,seed,bias,deep=.0,light=1.7,mix=False); w.moss(x0,L['top'],1,.4,(4,20),.25,seed,4)
def ledge(L,seed,thick=9,bias=.2,vines=.35):
    """a thin mossy shelf that grows out of whatever is behind it"""
    x0,x1=L['x0'],L['x1']; n=n1(W,4,seed); m=np.zeros((H,x1-x0),bool)
    for i,t in enumerate(L['top']): d=min(i,x1-x0-1-i); m[t:t+int(3+thick*(1-math.exp(-d/5.))*(.5+n[x0+i]*.7)),i]=True
    w.rockmass(m,x0,0,8,8,seed,bias,deep=.0,mix=False,light=1.3); w.moss(x0,L['top'],1,vines,(3,14),.25,seed,3)
def L_(kind,x0=0,x1=W): return [l for l in Y.ledges if l['kind']==kind and x0<=l['x0']<x1]
def B_(x0,x1,kinds=None): return [s for s in Y.solids if s['x0']>=x0 and s['x1']<=x1 and (kinds is None or s['kind'] in kinds)]
def footstones(x0,x1,y,seed,step=(16,44),big=1.):
    r=rng(seed); x=x0
    while x<x1:
        x+=r.randint(*step); rx=r.uniform(5,15)*big; ry_=rx*r.uniform(.42,.6); yy=y(x) if callable(y) else y; cy=yy+r.uniform(-2,7)
        if x<x1: w.boulder(x,cy,rx,ry_,seed+x,2,-.35); w.ring(x,cy+ry_*.55,rx*1.05,ry_*.55)
def mush(x,y,h=5,c=CP,cap=3,lit=True):
    for t in range(h): w.px(x,y-1-t,CR+2 if t>h-3 else CR+1)
    for j in range(cap):
        for i in range(-cap+j,cap-j+1): w.px(x+i,y-h-j,c+(abs(i)+j)%8 if lit else CR+1)
def bigpine(pts,w0,w1,pads,seed,branches=(),behind=()):
    for a in behind: w.leaves(*a)
    for p,a,b in branches: w.limb(p,a,b,seed=seed+3,mossy=.3)
    w.limb(pts,w0,w1,seed=seed)
    for a in pads: w.leaves(*a)
def glints(x0,x1,y0,y1,k,seed,c=RF):
    r=rng(seed)
    for _ in range(k):
        x,y=r.randrange(x0,x1),r.randrange(y0,y1); l=r.randint(2,6); p=r.randrange(16)
        for q in range(l):
            if PO<=im[y,min(W-1,x+q)]<PO+16: w.px(x+q,y,c+(p+q//2)%16)
# =================================================================================================================
def zone1():
    foot=lambda x: 276+int(5*math.sin(x*.031)+3*math.sin(x*.09))
    # brook along the bottom; it is the same water as the pool
    w.pool(0,690,238,H,[(98,239,1),(262,262,1),(430,266,1),(600,262,1)],14)
    im[:240,0:690]=CLEAR; im[:262,168:700][w.D[:262,168:700]>=0]=CLEAR
    for x in range(168,690):           # far bank of the brook, soft and dark
        y=258+int(4*math.sin(x*.05)+n1_(x)*5)
        for q in range(y,H):
            if q>=262: break
            im[q,x]=MID+(1 if w.D[q,x]<.4 else 0)
    # original cliff goes on to the right, rises, then breaks down in terraces
    x0,x1=150,364; top=curve([150,168,196,232,262,274,300,312,334,364],[112,108,98,88,96,118,124,160,172,262],x0,x1,5,3,9)
    r=rng(5)
    for cx,h in ((176,34),(187,26),(199,40),(212,30),(226,44),(240,33),(252,24),(284,26),(297,19),(322,17)): w.pine(cx,int(top[cx-x0])+3,h)
    cliff(x0,x1,top,np.array([264+4*math.sin(x*.07) for x in range(x0,x1)]),bias=-1.0,seed=21,fade=lambda X,Q: -np.clip((Q-170)/80,0,1)*.7+np.clip((X-262)/50,0,1)*.35,vines=.24)
    for a,b,c,q in ((262,40,142,3),(210,14,150,5)):  # moonlit cracks with trickles
        for y in range(118,232):
            if w.D[y,a%8]<.8: w.px(a+int(1.5*math.sin(y*.11)),y,WD+int(y*.8+q)%16)
        w.px(a,y,MI)
    # the original picture itself
    a=O['P_WORLD']; m=a!=255; im[OY:OY+256,OX:OX+144][m]=a[m]
    q=O['P_LANT'].copy(); q[:208]=255; m=(q!=255)&(q!=a); im[OY:OY+256,OX:OX+144][m]=q[m]      # the lantern's gold in the pool
    for y in range(238,H):            # left of the picture: the pool and its bank go on
        for x in range(0,24):
            if im[y,x]==CLEAR or x<24: im[y,x]=PO+(int(math.hypot((x-98)*.62,(y-239)*1.9)*.62+noise_at(x,y,3)*5))%16
    for cx,cy,rx,ry_,s in ((6,241,20,11,71),(20,240,14,9,72)): w.boulder(cx,cy,rx,ry_,s)
    m=O['P_WORLD'][188-8:260-44+0+20,0:40]; q=m!=255; im[OY+180:OY+180+m.shape[0],OX:OX+40][q]=m[q]
    # framing old trunk at the very left
    w.limb([(3,250),(5,200),(1,150),(6,96),(2,40),(8,-6)],15,11,seed=4,bias=-1.0,mossy=.45); w.limb([(4,112),(14,100),(24,99)],5,1.5,seed=6,bias=-.8)
    for a in ((6,30,30,15,11,-.9),(22,58,17,8,12,-.7),(4,84,16,8,13,-1.),(24,97,11,5,14,-.8)): w.leaves(*a)
    ledge(L_('cliffledge')[0],9,7,.1,.2)
    # walkable boulders
    rocks(B_(154,684),154,684,foot,seed=33,flowers=.012)
    w.boulder(163,266,17,9,77,2,-.1); w.boulder(186,274,12,6,78,2,-.3); w.boulder(172,297,15,8,79,2,-.5); footstones(200,690,lambda x: foot(x)+1,51)
    # a small fall between the boulders
    for a,b,y0,y1,s in ((342,349,234,272,3),(441,452,229,274,4)):
        w.fall(lambda y:a-(y-y0)*.04,lambda y:b+(y-y0)*.05,y0,y1,.62,s,1.1,edge=.8,wob=.6); w.foam((a+b)/2,y1+2,18,6,1.4)
    # landmark: the leaning cloud pine, its boughs are the high path
    l1,l2=[l for l in Y.ledges if l['kind']=='ledge' and l['x0']<600]
    bigpine([(505,198),(500,170),(511,138),(503,104),(512,74),(506,54)],17,5,[],8,
        branches=[([(502,176),(484,176),(462,173),(438,173)],7,3),([(507,140),(480,147),(450,150),(424,149),(398,150)],7,2.5),([(506,120),(530,112),(552,113)],6,2),([(508,92),(486,84),(474,85)],5,2)],
        behind=[(520,104,30,12,20,-1.0),(500,66,26,14,21,-1.0)])
    for a in ((540,108,25,10,22),(561,117,14,6,23),(472,82,20,9,24),(507,52,27,13,25),(524,78,18,8,26),(500,128,12,6,27)): w.leaves(*a)
    for l,(cx,rx) in ((l1,(449,17)),(l2,(410,18))):
        w.leaves(cx,l['y']+3,rx,6,31+cx,-.35); w.moss(l['x0'],l['top'],1,.4,(5,18),.2,cx,3)
    # smaller things on the way
    for x,h in ((226,22),(238,16),(333,20),(582,30),(596,20),(604,24)): w.pine(x,topat(x)+2,h)
    for x,s in ((168,1),(288,2),(380,3),(416,4),(532,5),(556,6),(628,7),(670,8)): w.fern(x,topat(x),5,11,MOSS+1,MOSS+2,s)
    for x in (214,218,346,462,466,574): mush(x,topat(x),rng(x).randint(3,5),cap=2)
    glints(170,690,278,316,60,5)
def farbank(x0,x1,yb,seed,h=9,tufts=.12):
    """dark soft bank behind the water, so the river has another side"""
    n=n1(W,17,seed); r=rng(seed)
    for x in range(x0,x1):
        y1=yb(x) if callable(yb) else yb; y=int(y1-2-n[x]*h)
        for q in range(y,y1+1): im[q,x]=MID+(2 if q==y else 1 if w.D[q,x]<.45 else 0)
        if r.random()<tufts:
            k=r.randint(4,11)
            for q in range(k): w.px(x+int(q*q*.02),y-q,MID+(1 if q<k-2 else 2))
    for x in range(x0,x1):
        if r.random()<.05:
            y1=yb(x) if callable(yb) else yb
            if im[y1-3,x]!=CLEAR: w.boulder(x,y1,r.uniform(4,10),r.uniform(3,5),seed+x,0,-1.5)
def willow_pad(cx,cy,rx,ry_,seed,b=0.,hang=(10,34),dens=.5):
    w.leaves(cx,cy,rx,ry_,seed,b); w.strands(cx-rx*.92,cx+rx*.92,lambda x: cy+int(ry_*.3*(1-((x-cx)/rx)**2)),hang[0],hang[1],seed,dens)
def zone2():
    # two levels of river: the upper one spills over a rocky sill at x 905-975
    w.pool(684,950,252,H,[(640,252,1),(740,262,1),(880,262,1)],15); w.pool(930,1560,266,H,[(950,266,1),(1160,280,1),(1360,280,1),(1560,262,1)],16)
    w.boulder(684,297,14,8,123,2,-.5); w.boulder(690,268,14,8,121,2,-.4); w.boulder(702,280,9,5,122,2,-.4)
    farbank(684,936,lambda x:253,41); farbank(930,1500,lambda x:267,42,12)
    # misty far fall on the other shore
    top=curve([1236,1262,1300,1330,1372],[262,226,214,224,266],1236,1372,5,4); cliff(1236,1372,top,268,bias=-1.25,seed=61,vines=.1)
    for x,h in ((1268,30),(1282,22),(1330,34),(1346,26)): w.pine(x,int(top[x-1236])+3,h,MID,MID+2)
    w.fall(lambda y:1303-(y-216)*.05,lambda y:1315+(y-216)*.07,215,266,.62,12,.75,edge=1.); w.foam(1309,267,30,7,1.3)
    # needles: the high way, in the back
    for i,l in enumerate(L_('needle')): needle(l,262+(i>0)*6,80+i)
    for l in L_('needle'): w.foam((l['x0']+l['x1'])/2,270 if l['x0']>930 else 260,16,4,1.1)
    # the sill
    for q in ((914,262,15,7,1),(968,266,12,6,2)): w.boulder(*q,2,-.4)
    w.fall(lambda y:926,lambda y:966,252,270,.62,14,1.05,edge=1.5,wob=.5); w.foam(947,272,34,7,1.5)
    # stones and islands
    for i,s in enumerate(B_(684,1500,('stone',))): stonein(s,90+i,14)
    for q in ((806,279,12,5,1),(828,284,17,6,2),(852,279,13,5,3),(818,272,6,3,4),(842,271,7,3,5)): w.boulder(*q,0,-1.35)          # the shallow bottom under the first lily
    rocks(B_(860,945),862,946,lambda x: 280+3*math.sin(x*.2),35,flowers=.05)
    rocks(B_(1090,1220),1088,1222,lambda x: 288+4*math.sin(x*.11),36,flowers=.05)
    footstones(868,945,281,52,(12,26),.8); footstones(1092,1222,290,53,(14,30)); footstones(980,1090,300,54,(40,70),.8); footstones(1230,1500,302,55,(50,90),.9)
    # landmark: the old willow, full of hanging light green threads
    B1,B2=L_('branch')
    for a in ((1150,92,58,24,1,-1.1,(24,60),.35),(1212,112,42,18,2,-1.2,(30,70),.35),(1092,112,36,16,3,-1.2,(20,54),.35)): willow_pad(*a)
    w.limb([(1163,254),(1158,226),(1168,196),(1156,164),(1164,130),(1156,104)],25,9,seed=12,mossy=.4)
    for p,a,b in (([(1158,196),(1144,184),(1120,180),(1098,180)],8,3),([(1166,216),(1180,211),(1202,210)],7,3),([(1160,146),(1186,128),(1214,122),(1232,126)],8,3),([(1158,140),(1134,122),(1106,118),(1086,124)],8,3),([(1158,120),(1172,100),(1186,90)],6,2)): w.limb(p,a,b,seed=13,mossy=.4)
    for x,d in ((1150,-14),(1176,14),(1142,-24)): w.limb([(1163,244),(1163+d*.6,250),(1163+d*1.6,256)],7,2,seed=14,mossy=.6)
    for a in ((1156,72,44,20,4,-.25,(10,30),.4),(1202,96,34,15,5,-.35,(26,64),.5),(1104,96,32,14,6,-.2,(26,58),.5),(1234,118,20,9,7,-.1,(24,66),.5),(1080,118,17,8,8,0,(20,52),.5),(1176,50,24,11,9,-.05,(4,10),.2)): willow_pad(*a)
    for x in (1161,1162,1163,1164): w.px(x,196,SIL)          # a knot hole
    w.rect(1159,190,1166,198,SIL+1); w.rect(1160,189,1165,199,SIL); w.px(1159,190,BARK+3)
    for l in (B1,B2): w.leaves((l['x0']+l['x1'])/2,l['y']+3,(l['x1']-l['x0'])/2+2,5,l['x0'],-.4); w.moss(l['x0'],l['top'],1,.5,(6,22),.2,7,3)
    # plants, reeds, small things
    for x,s in ((876,1),(934,2),(1102,3),(1126,4),(1192,5),(1206,6)): w.fern(x,topat(x),5,12,MOSS+1,MOSS+2,s)
    for x,h in ((700,18),(745,22),(750,15),(806,17),(862,20),(1086,24),(1092,17),(1226,26),(1232,18),(1420,20),(1354,17),(1490,30),(1497,22)): w.reed(x,276 if x>940 else 262,h,MOSS,MOSS+1)
    for x in (886,890,1110,1138,1184): mush(x,topat(x),rng(x).randint(3,5),cap=2)
    for x,y,q in ((720,286,7),(760,296,9),(846,300,8),(1010,290,9),(1036,304,7),(1254,294,8),(1322,300,10),(1346,288,6),(1450,296,9),(690,302,8)): pad(x,y,q)
    glints(690,1500,272,316,130,6)
def pad(x,y,rx,flower=None):
    """a small decorative lily pad seen from the side and above"""
    ry_=max(2,int(rx*.36))
    for j in range(-ry_,ry_+1):
        for i in range(-rx,rx+1):
            d=(i/rx)**2+(j/ry_)**2
            if d<=1 and not (abs(j)<=1 and i>rx*.35 and i-rx*.35>abs(j)*3): w.px(x+i,y+j,MOSS+(2 if j<0 and d<.8 else 1) if d<.86 or j<0 else MOSS)
    for i in range(-rx,rx+1): w.px(x+i,y+ry_+1,PO+8+i%3) if w.D[(y+ry_+1)%8,(x+i)%8]<.5 else None
    if (x*7)%3==0: w.px(x-1,y-2,PET+1); w.px(x,y-3,PET); w.px(x+1,y-2,PET+2); w.px(x,y-2,PET+1)
def crystal(x,y,l,wd,ang,seed=0,layer=None):
    """a prism: bright left facet, pulsing middle, dark right facet; ang 0 = straight up, positive leans right"""
    q=layer or w; dx,dy=math.sin(ang),-math.cos(ang); nx,ny=-dy,dx; R=int(l+wd)+2
    for yy in range(max(0,int(y-R)),min(H,int(y+R))):
        for xx in range(max(0,int(x-R)),min(W,int(x+R))):
            a=(xx-x)*dx+(yy-y)*dy; b=((xx-x)*nx+(yy-y)*ny)/(wd/2); tip=l-wd*.95
            if a<0 or a>l: continue
            lim=1 if a<tip else 1-(a-tip)/(l-tip)
            if abs(b)>lim: continue
            d=B8[yy%8,xx%8]; u=a/l
            if b<-.25*lim: c=CR+2 if d<.25+u*.8 else CP+int(a*.12+seed)%8
            elif b<.3*lim: c=CP+int(a*.12+2+seed)%8 if d<.35+u*.7 else CR+1
            else: c=CR+1 if d<u*.75 else CR
            q.im[yy,xx]=c
def gem(x,y,l,wd,ang,seed=0,dim=0.,halo=1):
    """one crystal of the great group: lit left facet, middle facet with a slow pulse, dark right facet, a dark gap all round it"""
    dx,dy=math.sin(ang),-math.cos(ang); nx,ny=-dy,dx; R=int(l+wd)+3; tip=l-wd*1.05
    for yy in range(max(0,int(y-R)),min(H,int(y+R))):
        for xx in range(int(x-R),int(x+R)):
            a=(xx-x)*dx+(yy-y)*dy; b=((xx-x)*nx+(yy-y)*ny); g=wd/2*(.86+.14*min(1,a/(l*.35))); lim=g if a<tip else g*max(0,1-(a-tip)/(l-tip)); e=halo+.4
            if a<0 or a>l+e or abs(b)>lim+e: continue
            if a>l or abs(b)>lim: im[yy,xx]=ROCK; continue
            d=B8[yy%8,xx%8]; u=a/l; m1=-.22*g+.5*math.sin(seed); m2=.38*g; k=(a*.10+seed*2)%8; cut=a>tip and b>-.1*g
            if b<=-lim+1: c=CR+2 if u>.25 or d<.6 else CR+1
            elif b<m1: c=CR+2 if d<(u-.42)*1.5-dim else CR+1
            elif b<m1+1: c=CP+int(k) if u>.3 else CR+1
            elif b<m2 and not cut: c=CP+int(k+1)%8 if d<.16+.34*max(0,math.sin(u*3.1+seed))-dim*.5 else CR+1 if d<.42+u*.5-dim else CR
            else: c=CR+1 if d<(u-.35)*.75-dim*.5 else CR if d<.62+u*.4 else ROCK+1
            im[yy,xx]=c
def cluster(x,y,s_,seed,n=7,down=False,spread=.75):
    r=rng(seed); w.glow(x,y+(s_*.35 if down else -s_*.35),((int(s_*1.25),.12),(int(s_*.95),.24),(int(s_*.6),.42)),CR,1)
    L=[(r.uniform(-spread,spread),r.uniform(.45,.8)) for _ in range(n)]+[(r.uniform(-.12,.12),1.)]; L.sort(key=lambda a:-abs(a[0]))
    for k,(a,l) in enumerate(L): crystal(x+a*s_*.32,y+(0 if not down else 0),s_*l,max(4,s_*.17*(.7+l*.5)),a if not down else math.pi-a,k)
def caustic(x0,x1,y0,y1,src,seed=71,reach=70):
    """light thrown from moving water on the wall: loose groups of short level dashes that wander"""
    c=noise(x1-x0,y1-y0,26,17,seed,x0,y0); p=noise(x1-x0,y1-y0,18,12,seed+2,x0,y0)*40; X,Q=w.X[y0:y1,x0:x1],w.Y[y0:y1,x0:x1]; lane=Q+np.round(2.2*np.sin(X*.05+Q*.02)).astype(int); r=np.random.default_rng(seed); cut=r.random((400,int(W/5)+2)); row=lane//4; dash=cut[row%400,((X+row*7)//5)%cut.shape[1]]
    d=np.full(X.shape,1e9)
    for a,b,k in src: d=np.minimum(d,np.hypot((X-a)*k,Q-b))
    s_=np.clip(1-d/reach,0,1); m=(lane%4==0)&(c>.60-.10*s_)&(dash<.30+.55*s_)&((X+row*7)%5<3+(dash<.3))&(s_>.08)&(im[y0:y1,x0:x1]<ROCK+4)&(im[y0:y1,x0:x1]>=ROCK); im[y0:y1,x0:x1][m]=(PO+(p.astype(int)%16))[m]
def beam(x,y0,y1,wd,slope,k=.34,c=(ROCK+2,ROCK+3),only=None):
    for y in range(y0,y1):
        t=(y-y0)/(y1-y0); c0=x+slope*(y-y0); hw=wd/2*(1+t*.7)
        for xx in range(int(c0-hw),int(c0+hw)+1):
            if not 0<=xx<W: continue
            e=1-abs(xx-c0)/hw; q=k*(1-t*.55)*min(1,e*2.2)*(.7+.5*math.sin(xx*.7-y*.7*slope))
            if w.D[y,xx]<q and (only is None or only(im[y,xx])): im[y,xx]=c[1] if w.D[y,xx]<q*.4 else c[0]
def bracket(l,seed):
    """a glowing shelf mushroom, the cap is the step"""
    x0,x1,y=l['x0'],l['x1'],l['y']; c=(x0+x1)/2; hw=(x1-x0)/2
    w.glow(c,y+6,((26,.14),(18,.3)),CR,1)
    for x in range(x0-1,x1+1):
        u=(x-c+.5)/hw; t=l['top'][min(len(l['top'])-1,max(0,x-x0))]+(1 if not x0<=x<x1 else 0); h=int(2+5*math.sqrt(max(0,1-u*u)))
        for q in range(h): w.px(x,t+q,CR+2 if q==0 else CP+(int(abs(u)*5)+q)%8 if q<h-3 or q<2 else CR+1)
        if x%3==0 and abs(u)<.85:
            for q in range(3): w.px(x,t+h+q,CR+(1 if q<2 else 0))
    for q in range(5,16): 
        for z in range(-2,3): w.px(c+z+q*.25,y+q+1,CR+(1 if z<0 else 0))
def zone3():
    x0,x1=1470,2320
    # the massif: outside face on the left, inside wall behind, open end on the right
    left=lambda y:1492+10*math.sin(y*.021+1)+(n1_(y*3)-.5)*12-max(0,y-200)*.12+max(0,60-y)*.25
    right=lambda y:2296-max(0,y-78)*.0-16*math.exp(-((y-120)/34)**2)*1.6+(n1_(y*3+50)-.5)*7+max(0,40-y)*-.3
    lf=np.array([left(y) for y in range(H)]); rt=np.array([right(y) for y in range(H)]); X=w.X[:,x0:x1]; Q=w.Y[:,x0:x1]
    m=(X>=lf[:,None])&(X<=rt[:,None])&(Q<272); inside=(X>1556)|(Q>250)
    w.rockmass(m,x0,0,16,22,45,-2.1+1.5*np.clip((X-2215)/80,0,1)*np.exp(-((Q-120)/60)**2)+.75*np.exp(-((X-1985)/90)**2-((Q-190)/80)**2)+.5*np.exp(-((X-1610)/50)**2),light=.5,deep=0,hi=4,crack=1.2)
    face=m&(X<1552+14*np.sin(Q*.05)+np.where(Q<66,(66-Q)*1.6,0)); w.rockmass(face,x0,0,13,19,46,-.75,light=1.2,deep=.004)
    # moonlight falls through a hole in the roof on the first moon stones
    beam(1706,60,266,20,.2,.95,(ROCK+2,ROCK+4)); beam(1728,66,266,8,.2,.8,(ROCK+2,ROCK+3))
    # hanging roof
    cs=[s for s in Y.solids if s['kind']=='ceiling']; m=np.zeros((H,x1-x0),bool)
    for s in cs:
        for i,b in enumerate(s['bottom']): m[:b,s['x0']-x0+i]=True
    r=rng(31)
    for _ in range(46):       # stalactites (picture only, above the reach of any jump)
        x=r.randrange(1610,2290); b=int(np.flatnonzero(m[:,x-x0]).max()) if m[:,x-x0].any() else 0; l=r.randint(8,30); wd=r.uniform(3,8)
        for t in range(l):
            q=wd/2*(1-t/l)**.8; m[b+t,int(x-q)-x0:int(x+q)+1-x0]=True
    m&=(X<=rt[:,None]+2); w.rockmass(m,x0,0,10,20,47,-1.0,light=.2,deep=.004,hi=4,mix=False)
    e=m&~np.roll(m,-1,0)&(Q<200); W_=im[:,x0:x1]; W_[e]=ROCK+3; W_[np.roll(e,-1,0)&m&(w.D[:,x0:x1]<.7)]=ROCK+3; W_[np.roll(e,-2,0)&m&(w.D[:,x0:x1]<.4)]=ROCK+2; W_[np.roll(e,1,0)&~m&inside]=ROCK; W_[np.roll(e,2,0)&~m&inside]=ROCK
    m2=(X>1470)&(X<1660)&(Q<66+6*np.sin(X*.09))&(X>=lf[:,None]); w.rockmass(m2,x0,0,14,16,48,-.6,light=1.)       # brow over the curtain
    w.moss(1530,[66+int(6*math.sin(x*.09)) for x in range(1530,1610)],0,.5,(6,26),0,9,3)
    # a slanting crack in the roof shows a bit of night
    q=np.abs((w.X-(1694+(w.Y-24)*.3))/(4+4*np.sin((w.Y-24)*.075))); a=(w.Y>24)&(w.Y<66); g=q+(noise(W,H,4,5,57)-.5)*.7
    im[a&(g<1.35)&(im!=CLEAR)]=ROCK; im[a&(g<1.25)&(g>1)&(w.X>1694+(w.Y-24)*.3)&(w.D<.7)]=ROCK+4; k=a&(g<1); im[k]=SK+2; im[k&(w.D<(w.Y-24)/50)]=SK+3; im[k&(w.D<(w.Y-40)/50)]=SK+4
    for x,y,c in ((1696,33,2),(1701,41,7),(1698,49,4)): w.px(x,y,TW+c)
    # rock column that carries the shelf mushrooms
    cx=lambda y:2064+10*math.sin(y*.03); hw=lambda y:17+abs(y-160)**1.5*.021
    m=np.abs(X-np.array([cx(y) for y in range(H)])[:,None])<np.array([hw(y) for y in range(H)])[:,None]+(noise(x1-x0,H,6,9,49,x0)-.5)*8; m&=(Q<270)&(Q>30); w.rockmass(m,x0,0,10,17,50,-1.35,light=1.1,deep=0,hi=4)
    # stream in the cave
    w.pool(1896,2150,256,H,[(2126,258,1),(1930,258,1)],17); w.pool(1500,1660,262,H,[(1562,262,1)],18)
    for x in range(1890,2150):
        y=256+int(3*math.sin(x*.08)); im[250:y,x][im[250:y,x]>=PO]=ROCK
    caustic(1598,2290,70,262,[(2010,262,.3),(2126,235,.6),(1590,210,.6)],reach=105)
    # crystals: the heart of the cavern stands over the stream
    w.glow(1974,226,((66,.10),(46,.2)),CR,1)
    for q in ((2006,271,50,12,.46,3,.12),(1946,271,46,12,-.44,4,.05),(1932,273,28,9,-.66,5,.1),(2020,273,28,9,.70,6,.2),(1990,271,50,14,.19,2,.1),(1958,271,58,14,-.17,1,.0),(1975,272,104,17,.02,0,-.05)): gem(*q)
    cluster(2098,54,46,6,6,True); cluster(1668,90,30,7,5,True); cluster(1700,250,26,8,5); cluster(2214,192,30,9,5); cluster(1990,42,34,10,5,True); cluster(2190,78,38,13,5,True); cluster(1892,232,30,12,6)
    for x in range(1930,2034):      # mirrored in the water
        for y in range(272,312):
            u=1-abs(x-1974+2*math.sin(y*.9))/(46-(y-272)*.55) if y<312 else 0
            if u>0 and y%3!=0 and w.D[y,x]<u*.75*(1-(y-272)/60): im[y,x]=CP+(y+x//5)%8 if w.D[y,x]<.3*u else CR+1
    w.fall(lambda y:2122-(y-60)*.012,lambda y:2131+(y-60)*.016,64,258,.62,15,.7,edge=1.,wob=.7); w.foam(2127,260,22,7,1.5)
    # floors
    rocks(B_(1512,1642),1508,1650,lambda x:284+3*math.sin(x*.2),61,flowers=.03)
    rocks(B_(1642,1704),1642,1706,H,62,bias=-.2,flowers=0,grass=.1)
    rocks(B_(1704,1904,('cavefloor',)),1704,1904,H,63,bias=-.45,flare=0,vines=.04,grass=.08,flowers=0)
    S=[s for s in Y.solids if s['kind']=='slab'][0]; m=np.zeros((H,S['x1']-S['x0']),bool); n=n1(W,5,64)
    for i,t in enumerate(S['top']): m[t:S['bottom']+int((n[S['x0']+i]-.5)*7),i]=True
    for y in range(238,270):          # the low tunnel under the lantern
        for x in range(1804,1884): im[y,x]=ROCK if w.D[y,x]>.2 else SIL
    w.rockmass(m,S['x0'],0,11,12,64,.1,deep=.01,mix=False); w.moss(S['x0'],S['top'],1,.12,(3,9),.2,64,4)
    rocks([s for s in B_(1884,1904,('cave',))],1880,1908,lambda x:282,65,flare=3,bias=-.2)
    rocks(B_(1704,1904,('cavefloor',)),1804,1886,H,63,bias=-.45,flare=0,vines=0,grass=.05,flowers=0)
    l=L_('capstone')[0]; m=np.zeros((H,l['x1']-l['x0']),bool)
    for i,t in enumerate(l['top']): m[t:269,i]=abs(i-12)<13-(0 if t else 0)
    m[l['y']+7:, :5]=False; m[l['y']+7:,-5:]=False; w.rockmass(m,l['x0'],0,8,10,66,.0,deep=0,mix=False); w.moss(l['x0'],l['top'],1,.2,(2,6),.1,66,3)
    rocks(B_(2040,2096,('cave',)),2032,2102,lambda x:276,67,flare=6,bias=-.1); w.foam(2067,277,34,5,1.)
    rocks(B_(2140,2242,('cave',)),2134,2244,H,68,bias=-.25,flare=3); rocks(B_(2242,2386),2240,2392,H,69,flare=4,bias=-.1,flowers=.04)
    for i,l in enumerate(L_('cap')): bracket(l,i)
    for a in ((2172,262,26,20,6),(2262,232,20,21,4),(2330,214,15,23,4),(2300,268,18,24,5)): cluster(*a)
    for x0_,y_,l_ in ((2204,226,22),(2282,196,26),(2340,246,24),(2152,240,14)): w.moss(x0_,[y_+int(2*math.sin(x*.35)) for x in range(l_)],0,.4,(4,16),.2,y_,3)
    for q in ((1650,290,15,9,1),(1634,300,18,8,2),(1908,288,13,9,3),(1920,298,10,6,4),(2134,292,12,8,5),(2122,300,9,5,6)): w.boulder(*q,2,-.6)
    # small glowing things
    for x,h in ((1650,5),(1657,8),(1696,4),(1716,6),(1722,4),(1794,3),(1816,5),(1868,7),(1874,4),(1890,5),(2050,4),(2084,6),(2146,7),(2152,4),(2188,5),(2204,6),(2236,8),(2248,5)): mush(x,topat(x),h,cap=2+h//4)
    for x,y in ((1812,268),(1850,268),(1858,268),(1878,268),(1766,268)): mush(x,y,4,cap=2)
    for x,y,s in ((1690,232,18),(1806,214,14),(2160,204,17),(2196,184,14)): crystal(x,topat(x)+2,s,6,.25,2); crystal(x-5,topat(x)+2,s*.6,4,-.4,3)
    # the wide curtain in front of the entrance: behind the fox a full sheet, in front of it loose threads
    ALL=np.ones((H,W),bool); w.sheet(lambda y:1530-(y-66)*.02,lambda y:1596+(y-66)*.03,68,250,.36,19,ALL,.04); w.foam(1563,252,48,10,1.6)
    c=noise(W,H,3.2,60,20)*.6+noise(W,H,1.6,30,21)*.4>.54; fr.sheet(lambda y:1532-(y-66)*.02,lambda y:1594+(y-66)*.03,70,250,.36,20,c,.3)
    for x in range(1520,1606):
        for y in range(238,252):
            if B8[y%8,x%8]<.42*(1-abs(x-1563)/46)*(1-abs(y-247)/9)*1.6: fr.px(x,y,MI+(abs(x-1563)//2+y)%12)
    footstones(1500,1650,287,56,(14,30),.8)
def plank_deck(l,tx,tw):
    """a round wooden landing built about a trunk, braces below, a lantern string"""
    x0,x1=l['x0'],l['x1']
    for x in range(x0-2,x1+2):
        t=l['top'][min(len(l['top'])-1,max(0,x-x0))]; e=not(x0<=x<x1)
        if e: continue
        for q in range(5): w.px(x,t+q,WOOD+3 if q==0 and x%7==1 else WOOD+2 if q==0 else WOOD+1 if q==1 and x%7 else BARK+2 if q<3 and x%7 else BARK if x%7==0 or q>3 else BARK+1)
        if n1_(x*2)>.52: w.px(x,t,MOSS+(3 if x%3 else 2)); w.px(x,t+1,MOSS+1)
    for s_ in (-1,1):
        e=x0+3 if s_<0 else x1-4; a=tx+s_*tw/2; k=int(abs(e-a))
        for i in range(k+1): y=l['y']+5+i*.9; w.px(e-s_*i,y,BARK+2); w.px(e-s_*i,y+1,BARK+1); w.px(e-s_*i,y+2,BARK)
def bridge_art(l):
    x0,x1=l['x0'],l['x1']; T=l['top']; n=x1-x0
    for i in range(n):
        x=x0+i; y=T[i]
        if i%5!=4:
            w.px(x,y,WOOD+3 if i%5==0 else WOOD+2); w.px(x,y+1,WOOD+1); w.px(x,y+2,BARK)
            if (x//5*11)%7<3: w.px(x,y,MOSS+(3 if i%5==0 else 2)); w.px(x,y+1,MOSS+1)
        else: w.px(x,y+1,BARK)
        ry_=y-15-int(3*(1-4*(i/n)*(1-i/n))); w.px(x,ry_,WOOD+2 if i%3 else WOOD+1); w.px(x,ry_+1,BARK) if i%3==0 else None
        if i%14==7:
            for q in range(ry_+1,y): w.px(x,q,BARK+2 if q%2 else BARK+1)
    for e in (x0,x1-1):
        y=T[0 if e==x0 else -1]
        for q in range(y-20,y+5): w.px(e,q,BARK+3); w.px(e+1,q,BARK+1)
        w.px(e,y-21,MOSS+2); w.px(e+1,y-21,MOSS+1)
def paperlamp(x,y,k):
    for q in range(k): w.px(x,y+q,BARK+2)
    y+=k; w.glow(x,y+3,((11,.16),(7,.34)),LW,6)
    for j,h in enumerate((1,2,2,2,1)):
        for i in range(-h,h+1): w.px(x+i,y+1+j,LG+(i+j)%6)
    w.px(x-1,y,WOOD+1); w.px(x,y,WOOD+1); w.px(x+1,y,WOOD+1); w.px(x,y+6,WOOD+2)
def giant(cx,wd,y0,y1,seed,bias=0.,lean=0.,ramp=BARK):
    """the trunk of a very old pine: plates of bark, lit from the left, moss on the weather side, roots at the foot"""
    a=int(cx-wd*1.6); b=int(cx+wd*1.6); a=max(0,a); X=w.X[y0:y1,a:b]; Q=w.Y[y0:y1,a:b]; c=cx+lean*(y1-Q)/(y1-y0)*20+3*np.sin(Q*.021+seed); n=noise(b-a,H,3,8,seed,a)[y0:y1]
    hw=wd/2*(1+.10*np.sin(Q*.03+seed*2))+np.clip(Q-(y1-46),0,None)**1.75*.018+(n-.5)*3; u=(X-c)/hw; m=np.abs(u)<1
    v=w.facet(a,b,y0,y1,4.2,15,seed+5,.1,1.7)*.6+.28-u*1.25-np.where(u>.55,(u-.55)*2.2,0)+bias+np.where(u<-.78,.9,0)
    w.shade(m,v,a,y0,ramp,0,3); g=m&(noise(b-a,H,6,17,seed+8,a)[y0:y1]*.75+noise(b-a,H,2,3,seed+9,a)[y0:y1]*.25>.52+(u+1)*.22+(w.D[y0:y1,a:b]-.5)*.12); W_=im[y0:y1,a:b]; W_[g]=MOSS+np.clip(np.floor(v[g]*.62+w.D[y0:y1,a:b][g]*.8-.2),0,2).astype(int)
def zone4():
    x0,x1=2300,3170; r=rng(41)
    # haze and thin trunks of the second row
    for cx,wd in ((2398,11),(2424,7),(2502,14),(2536,9),(2566,12),(2660,13),(2694,8),(2862,12),(2892,8),(2938,15),(3036,10),(3064,14),(3096,8)):
        for y in range(0,284):
            c=cx+2*math.sin(y*.02+cx); hw=wd/2*(1+.1*math.sin(y*.05+cx))+max(0,y-250)**1.5*.02
            for x in range(int(c-hw),int(c+hw)+1): im[y,x]=MID+(2 if x<c-hw*.55 and w.D[y,x]<.75 else 1 if x<c+hw*.1 and w.D[y,x]<.6 else 0)
        for y in range(20+cx%30,170,34):
            s_=1 if (y+cx)%2 else -1
            for t in range(r.randint(10,22)): w.px(cx+s_*(wd/2+t),y-t*.35+t*t*.012,MID+1); w.px(cx+s_*(wd/2+t),y+1-t*.35+t*t*.012,MID)
    for x,wd,k in ((2470,26,.26),(2620,40,.30),(2800,22,.24),(2905,38,.30),(3040,30,.28)): beam(x+20,64,276,wd,.32,k,(FAR+1,FAR+2),lambda c:c==CLEAR or MID<=c<MID+3)
    # ground
    n=n1(W,23,42)
    for x in range(2386,3160):       # undergrowth line behind the path
        y=int(270-n[x]*16)
        for q in range(y,290): im[q,x]=MID+(1 if q<y+2 else 0)
    for i in range(70):
        x=r.randrange(2392,3150); w.fern(x,276,5,r.randint(9,17),MID+1,MID+2,i)
    # the old giants
    for a in ((2447,36,0,290,1,-.1,.4),(2609,40,0,290,2,.0,-.3),(2726,25,0,288,3,-.35,.3),(2791,92,0,292,4,.05,0),(2990,38,0,290,5,.0,.3),(3122,34,0,290,6,-.1,-.4)): giant(*a)
    rocks(B_(2386,3160,('forest',)),2386,3160,H,71,sx=17,sy=10,flare=0,bias=-.35,vines=.12,grass=.5,flowers=.05,vlen=(2,8),deep=.03)
    # roots over the ground
    for cx,wd in ((2447,36),(2609,40),(2791,92),(2990,38),(3122,34)):
        for s_ in (-1,1):
            for k in range(2): w.limb([(cx+s_*wd*.38,262+k*6),(cx+s_*wd*(.62+k*.12),274+k*3),(cx+s_*wd*(.95+k*.35),281+k*2)],8-k*2,2,seed=int(cx)+k,mossy=.5)
    # the hollow giant: a dark arch right through it, warm light inside
    H_=L_('hollow')[0]; cy=H_['y']; X=w.X[:,2740:2844]; Q=w.Y[:,2740:2844]; u=(X-2791)/27.; m=(Q<cy)&(Q>cy-34*np.sqrt(np.clip(1-u*u,0,1)))&(np.abs(u)<1); q=noise(104,H,4,6,43,2740); 
    ed=nd.binary_dilation(m,iterations=3)&~m&(Q<cy); im[:,2740:2844][ed]=np.where((X+Q)[ed]%5<3,BARK+3,BARK+2); im[:,2740:2844][m]=np.where(w.D[:,2740:2844][m]<.35,BARK,SIL+1)
    for l in L_('deck'): c={2420:(2447,36),2584:(2609,40),2706:(2726,25),2966:(2990,38),3094:(3122,34)}[l['x0']]; plank_deck(l,*c)
    plank_deck(H_,2791,88)
    k=L_('nook')[0]; m=np.zeros((H,40),bool)     # knot hole high in the trunk
    X=w.X[:,2760:2820]; Q=w.Y[:,2760:2820]; m=((X-2789)/15.)**2+((Q-120)/16.)**2<1; ed=nd.binary_dilation(m,iterations=2)&~m; im[:,2760:2820][ed]=BARK+3; im[:,2760:2820][m]=SIL+1; im[134:,2760:2820][m[134:]]=BARK+1
    ledge(k,45,4,-.2,.3); paperlamp(2768,cy-37,3)
    for l in L_('bridge'): bridge_art(l)
    b=L_('bough')[0]; w.limb([(2992,132),(3002,121),(3016,117),(3040,112)],8,2.5,seed=46); w.leaves(3006,116,20,6,47,-.4); w.leaves(3040,110,14,6,48,-.2); w.moss(b['x0'],b['top'],1,.4,(4,12),.2,48,3)
    rocks(B_(3150,3292),3146,3296,H,72,flare=7,flowers=.05,sx=14,sy=20)
    # canopy: dark mass first, then lit boughs, with gaps of sky
    for x,y,rx,ry_ in ((2440,-4,70,30),(2560,-8,66,26),(2620,-2,70,30),(2770,-4,96,38),(2900,-8,60,24),(2990,-2,80,32),(3120,-2,70,34)): w.leaves(x,y,rx,ry_,x,-2.6,cl=8)
    for i,(x,y,rx,ry_,bb) in enumerate(((2408,14,36,18,-1.1),(2452,6,52,24,-.7),(2506,20,30,13,-1.1),(2560,8,40,16,-.9),(2612,16,58,22,-.7),(2676,8,34,14,-1.1),(2730,26,36,14,-.9),(2792,14,72,30,-.6),(2868,10,34,14,-1.1),(2926,4,36,16,-.9),(2988,18,54,22,-.7),(3056,8,40,14,-1.),(3112,20,48,20,-.7),(3150,34,22,10,-.8))):
        w.leaves(x,y,rx,ry_,140+i,bb); w.strands(x-rx*.8,x+rx*.8,lambda q: y+int(ry_*.25),5,26,i,.22)
    for x,y,rx,s_ in ((2428,74,20,-1),(2470,96,16,1),(2586,84,20,-1),(2636,66,22,1),(2738,84,14,1),(2752,58,18,-1),(2842,92,20,1),(2966,72,20,-1),(3014,62,18,1),(3098,84,18,-1),(3142,70,18,1)):   # side boughs
        c={1:x-rx,-1:x+rx}[s_]; w.limb([(c-s_*4,y+6),(x,y+2),(x+s_*rx*.7,y+3)],5,1.5,seed=x); w.leaves(x+s_*3,y,rx,7,x,-.5); w.strands(x-rx*.7,x+rx*.7,y+2,4,15,x,.35)
    for a in ((2430,179,6),(2466,179,4),(2628,181,5),(2711,171,4),(2973,173,5),(3008,173,8),(3144,173,5)): paperlamp(*a)
    for x in range(2400,3150,37): mush(x+r.randint(-9,9),topat(x),r.randint(2,5),cap=2)
    for i in range(38): x=r.randrange(2392,3146); w.fern(x,topat(x)+1,5,r.randint(8,15),MOSS+(0 if i%3 else 1),MOSS+(1 if i%3 else 2),i)
def shelf(s,seed,bias=.05,waist=.58,lean=0):
    """a rock pillar that rises out of the mist in front of the wall: broad mossy head, narrow waist, wet shadow round it"""
    x0,x1=s['x0'],s['x1']; a=x0-14; b=x1+14; n=noise(b-a,H,6,9,seed,a); m=np.zeros((H,b-a),bool); hw=(x1-x0)/2; y0=s['y']
    for y in range(y0,H):
        t=(y-y0); k=waist+(1-waist)*math.exp(-(t/20)**1.6)+.42*max(0,(t-60)/120)**1.3; c=(x0+x1)/2+lean*min(1,t/60)*8+2*math.sin(y*.05+seed)
        for x in range(a,b):
            if abs(x-c)<hw*k+(n[y,x-a]-.5)*7*min(1,t/9): m[y,x-a]=True
    for i,t in enumerate(s['top']): m[:t,14+i]=False; m[t:t+7,14+i]=True
    c=nd.binary_dilation(m,iterations=3)&~m&(w.Y[:,a:b]>y0+7); im[:,a:b][c&(w.D[:,a:b]<.7)]=ROCK
    w.rockmass(m,a,0,11,15,seed,bias,light=1.6,deep=.006); w.moss(x0,s['top'],1,.4,(4,20),.22,seed,4,flowers=.03)
    r=rng(seed)
    for k in range(2):      # small moss ledges down the shaft
        y=y0+38+k*42+r.randint(-6,6); q=np.flatnonzero(m[min(H-1,y)]) if y<270 else []
        if len(q)>10: j=q[0] if k%2==0 else q[-1]-12; w.moss(a+j,[y+int(1.5*math.sin(z*.6)) for z in range(12)],0,.5,(4,14),.1,seed+k,2)
    for x in range(x0-6,x1+6):    # spray where the wall of water meets the back edge
        t=s['top'][min(x1-x0-1,max(0,x-x0))]
        for q in range(2,6):
            if w.D[(t-q)%8,x%8]<.34-q*.05: w.px(x,t-q,MI+r_(x)%12)
    for y in range(262,H):
        for x in range(a-4,b+4):
            if w.D[y%8,x%8]<((y-262)/40)**1.2: w.px(x,y,MI+fogi(x,y) if w.D[y%8,x%8]<(y-276)/44 else SK+4)
_FOG=None
def fogi(x,y):
    global _FOG
    if _FOG is None: _FOG=noise(W,H,24,9,87)*.7+noise(W,H,9,5,88)*.3
    return int(_FOG[y,x]*17+y*.45+B8[y%8,x%8]*2.2+(x*31+y*17)%5*.35)%12
def r_(x): return (x*7919)%97
def zone5():
    x0,x1=3240,4110; X=w.X[:,x0:x1]; Q=w.Y[:,x0:x1]; D=w.D[:,x0:x1]
    lip=curve([3240,3290,3330,3420,3520,3600,3654,3658,3766,3770,3800,3880,3960,4010,4050,4080,4110],[126,104,94,86,90,84,92,150,150,96,104,110,122,146,186,216,262],x0,x1,3,6,14)
    # wet black rock first, the water in broad sheets over it
    m=below(x0,x1,lip,316); w.rockmass(m,x0,0,14,24,81,-1.35,light=.9,deep=.002,hi=4)
    Lp=lambda x: int(lip[int(x)-x0])
    sheets=[(3300,3366,-2,.52,.44),(3374,3452,0,.48,.62),(3462,3560,-3,.5,.46),(3568,3654,1,.46,.60),(3770,3826,0,.52,.50),(3834,3924,-2,.48,.58),(3932,3986,1,.52,.46)]
    for i,(a,b,o,st,mac) in enumerate(sheets):
        y0=int(np.mean(lip[a-x0:b-x0]))+o; clip=np.zeros((H,W),bool); clip[:,x0:x1]=Q>=lip[None,:]+1
        tooth={0:(3349,206,40),2:(3486,214,46),3:(3622,168,44),5:(3862,196,50)}.get(i)
        if tooth:                  # a rock tooth parts the water, as in the first fall
            tx,ty,th=tooth; tm=np.zeros((H,W),bool)
            for y in range(ty,ty+th):
                t=(y-ty)/th; q=7.5*math.sin(min(1,t*1.5)*math.pi/2)*(1-.55*max(0,t-.6)/.4); c=tx+math.sin(y*.2); tm[y,int(c-q):int(c+q)+1]=True
            clip&=~tm
        n=(noise(b-a+30,H,30,60,90+i,a-15)-.5)
        w.sheet(lambda y:a-(y-y0)*.03+7*n[int(y),4],lambda y:b+(y-y0)*.035+7*n[int(y),-6],y0,312,.30+.04*(i%3),100+i,clip,{1:.06,3:.05}.get(i,-.02))
        if tooth:
            u=tm[:,tx-14:tx+14]; w.rockmass(u,tx-14,0,6,9,5,.35,light=1.2,deep=0,mix=False); e=u&~np.roll(u,1,0); im[:,tx-14:tx+14][e]=MOSS+2; im[:,tx-14:tx+14][u&np.roll(e,1,0)]=MOSS+1; w.splashline(tx-10,tx+11,ty+th+1,3,.7)
        for x in range(a,b):       # the bright bend where the river tips over
            y=Lp(x)
            for q in range(-1,4):
                if w.D[(y+q)%8,x%8]<.8-q*.17: w.px(x,y+q,WF+(x//3+q)%16 if q>0 else MI+(x//4)%12)
        w.splashline(a+4+(i*7)%16,b-4-(i*11)%18,164+(i*29)%60,3,.55)
    # stones, moss and small pines on the lip
    r=rng(83); t=[None if any(a-1<=x<=b for a,b,*_ in sheets) else int(lip[x-x0]) for x in range(x0,x1)]; w.moss(x0,t,1,.4,(6,26),.2,84,4)
    for x,h in ((3252,26),(3264,20),(3276,30),(3291,22),(3370,15),(3457,17),(3563,16),(3763,20),(3829,14),(3928,15),(3992,20),(4004,26),(4018,18),(4036,14)): w.pine(x,Lp(x)+3,h)
    for x in (3344,3409,3436,3506,3541,3600,3632,3792,3858,3898,3958): w.boulder(x,Lp(x)-1,r.uniform(4,8),r.uniform(3,4.5),x,2,-.3)
    # mist boils up from the gorge
    fog=noise(x1-x0,H,24,9,87,x0)*.7+noise(x1-x0,H,9,5,88,x0)*.3
    for y in range(236,H):
        k=((y-236)/70)**1.4; q=noise(x1-x0,1,26,1,85)[0]*.5+noise(x1-x0,1,9,1,86)[0]*.25
        for x in range(3286,4070):
            e=min(1,(x-3286)/20,(4070-x)/40); v=(k*.95+(q[x-x0]-.4)*.8+.12*math.sin(x*.06+y*.13))*e
            if w.D[y,x]<v: im[y,x]=(MI if w.D[y,x]<v-.42 else WD if w.D[y,x]<v-.2 else SK+4)+(0 if w.D[y,x]>=v-.2 else fogi(x,y))
    # shelves
    for i,s in enumerate([s for s in Y.solids if s['kind']=='shelf']): shelf(s,110+i,waist=(.55,.62,.5,.6,.58)[i%5],lean=(.6,-.5,.3,-.6,.5)[i%5])
    for i,l in enumerate(L_('high')): ledge(l,118,34,-.1,.5)
    # the pinnacle: a needle of rock that splits the great falls, the lantern on its head
    P_=[s for s in Y.solids if s['kind']=='pinnacle'][0]; a,b=3630,3800; m=np.zeros((H,b-a),bool); n=noise(b-a,H,8,14,120,a)
    for y in range(P_['y'],H):
        tt=(y-P_['y'])/(H-P_['y'])
        for x in range(a,b):
            lo=P_['x0']-tt*12-(n[y,x-a]-.5)*8*min(1,tt*9); hi=P_['x1']+tt*16+(n[y,x-a]-.5)*9*min(1,tt*9)
            if lo<=x<hi: m[y,x-a]=True
    for i,tp in enumerate(P_['top']): m[:tp,P_['x0']-a+i]=False
    sh=nd.binary_dilation(m,iterations=3)&~m&(w.Y[:,a:b]>120); im[:,a:b][sh&(w.D[:,a:b]<.75)]=ROCK
    w.rockmass(m,a,0,16,24,121,.05,light=1.6,deep=.006); w.moss(P_['x0'],P_['top'],1,.35,(5,26),.25,122,4,flowers=.05)
    for y,xa,xb in ((162,3664,3692),(206,3716,3752),(236,3668,3700)): w.moss(xa,[y+int(2*math.sin(x*.4)) for x in range(xa,xb)],0,.4,(4,16),.1,y,2)
    for y in range(282,H):
        for x in range(3636,3790):
            if w.D[y,x]<((y-282)/34)**1.2: im[y,x]=MI+fogi(x,y) if w.D[y,x]<(y-292)/40 else SK+4
    w.limb([(3680,110),(3676,92),(3684,76),(3680,62)],7,3,seed=123,mossy=.3); w.limb([(3681,84),(3668,78),(3658,79)],4,1.5,seed=124)
    for q in ((3684,58,19,8,125),(3662,76,14,6,126),(3694,74,12,5,127)): w.leaves(*q)
    # wide mossy steps down to the shore
    rocks(B_(4030,4150,('step',)),4026,4150,lambda x:310,131,flare=7,sx=14,sy=18,flowers=.05)
    for x,y in ((3517,96),(3949,112)):   # the heavy threads that press the fox down
        y=Lp(x)+1; c=noise(W,H,2.4,50,132)>.52; fr.sheet(lambda yy:x-9,lambda yy:x+9,y,300,.40,133+x,c,.4,(1,4)); w.sheet(lambda yy:x-11,lambda yy:x+11,y,306,.40,134+x,np.ones((H,W),bool),.3,(1,4))
    for x,s in ((3160,1),(3192,2),(3262,3),(3284,4),(3334,5),(3456,6),(3574,8),(3748,9),(3898,10),(4000,11),(4050,12),(4100,13),(4132,14)): w.fern(x,topat(x),5,10,MOSS+1,MOSS+2,s)
    for x,h in ((3172,34),(3184,24),(3250,26),(4078,24),(4138,20)): w.pine(x,topat(x)+2,h)
def zone6():
    hz=227; x0=4040
    # still water, seen far into the distance: bands grow wider toward the eye
    nx=noise(W-x0,H,46,3,151,x0); nn=noise(W-x0,H,17,1.6,152,x0)
    for y in range(hz,H):
        t=(y-hz)/(H-hz); dep=26*math.log(1+t*9)
        for x in range(x0,W):
            i=x-x0
            if x<4150 and im[y,x]!=CLEAR: continue
            d=w.D[y,x]; v=4.3-t*3.6+(nx[y,i]-.5)*1.1; c=SK+min(5,max(1,int(v+d*.95-.3)))
            if nn[y,i]>.70-.05*t: c=PO+int(dep+nx[y,i]*14)%16
            elif nn[y,i]>.655-.05*t and d<.5: c=PO+int(dep+2+nx[y,i]*14)%16
            im[y,x]=c
    r=rng(153)
    for x in range(x0+40,W):     # far shore line
        im[hz,x]=MID+2 if n1_(x)>.3 else SK+5; 
        if n1_(x*2)>.55: im[hz-1,x]=MID+1
        if n1_(x*2)>.8: im[hz-2,x]=MID+1; im[hz-3,x]=MID
    for _ in range(210): x,y=r.randrange(4060,W),int(hz+5+r.random()**1.5*80); w.px(x,y,TW+r.randrange(12)); w.px(x+1,y,TW+r.randrange(12)) if r.random()<.3 else None
    # little pine islands far out, with their reflection
    for cx,wd,k in ((4308,15,3),(4448,22,4),(4540,9,2),(4748,26,4)):
        for x in range(cx-wd,cx+wd+1):
            h=int(3.2*math.sqrt(max(0,1-((x-cx)/wd)**2))+n1_(x*3))
            for q in range(h): w.px(x,hz+3-q,MID+(1 if q==h-1 else 0)); w.px(x,hz+4+q,MID) if w.D[(hz+4+q)%8,x%8]<.6 else None
        for j in range(k):
            px_=cx-wd//2+int(wd*j/max(1,k-1)); hh=9+(j*5+cx)%8; w.pine(px_,hz+2,hh,MID,MID+2,5,.8,1)
            for q in range(hh): 
                if q%2: w.px(px_,hz+5+q,MID); w.px(px_+1,hz+5+q,MID)
    rocks(B_(4146,4240,('shore',)),4140,4244,lambda x:300+4*math.sin(x*.13),154,flare=7,flowers=.08,sx=14,sy=14)
    for i,s in enumerate(B_(4240,4576,('stone',))): stonein(s,160+i,13)
    I=B_(4576,4801,('islet',)); rocks(I,4572,4800,lambda x:294+4*math.sin(x*.08),170,flare=7,flowers=.12,sx=15,sy=13,vines=.12)
    footstones(4150,4244,301,171,(13,26),.8); footstones(4576,4790,298,172,(16,34),.9); footstones(4250,4576,309,173,(60,110),.9)
    for x,h in ((4238,26),(4244,34),(4250,22),(4256,15),(4316,14),(4377,20),(4383,14),(4444,17),(4508,16),(4562,24),(4568,32),(4574,20),(4170,18)): w.reed(x,topat(x)+2 if topat(x)<H else 276,h,MOSS,MOSS+1)
    for x,s in ((4156,1),(4180,2),(4226,3),(4592,4),(4608,5),(4640,6),(4728,7),(4752,8)): w.fern(x,topat(x),5,11,MOSS+1,MOSS+2,s)
    for x,y,q in ((4262,288,8),(4310,292,10),(4334,284,7),(4350,300,11),(4404,290,9),(4444,298,10),(4476,286,7),(4508,294,9),(4552,288,8),(4420,280,6)): pad(x,y,q)
    # the moon blossom: where the petals come from
    w.limb([(4772,256),(4766,226),(4776,196),(4762,164),(4766,140)],22,8,seed=181,mossy=.3,bias=.3)
    for p,a,b in (([(4770,192),(4748,172),(4722,162),(4700,164)],9,3),([(4766,164),(4740,140),(4716,128)],8,3),([(4768,176),(4788,156),(4800,150)],8,4),([(4766,146),(4780,122),(4790,110)],7,3)): w.limb(p,a,b,seed=182,mossy=.2,bias=.3)
    for d in (-1,1): w.limb([(4772,246),(4772+d*14,252),(4772+d*26,257)],8,2,seed=183,mossy=.5)
    for a in ((4764,104,52,21,184,-.3),(4716,122,30,13,185,-.2),(4694,160,25,10,186,-.1),(4790,142,24,12,187,-.3),(4738,146,22,8,188,-.4),(4756,84,30,13,189,.1)): w.leaves(*a,blossom=PET,cl=4.2)
    for a,b,y,s in ((4670,4718,164,1),(4690,4740,126,2),(4724,4796,112,3)): 
        q=rng(s)
        for x in range(a,b):
            if q.random()<.22:
                for t in range(q.randint(3,16)): w.px(x,y+t,PET+2 if t%3 else PET+1)
    for _ in range(90):          # fallen petals on the ground and on the water
        x=r.randrange(4590,W); y=topat(x)-1 if r.random()<.6 else r.randrange(300,314); w.px(x,y,PET+r.randrange(1,3))
def front():
    """grass and flowers at the very edge, in front of the paws; the first fall, half open, so that it hides what is behind it"""
    n=noise(W,H,2.6,34,205)*.65+noise(W,H,1.7,12,206)*.35; a=im[118:242,78:122]; m=((a>=WF)&(a<WF+16)|(a>=MI)&(a<MI+12)|(a>=WD)&(a<WD+16))&(n[118:242,78:122]>.47); fr.im[118:242,78:122][m]=a[m]
    r=rng(200)
    for s in Y.solids:
        if s['kind'] in ('ceiling','poolfloor','orig','slab','cavefloor') or 1640<s['x0']<2240: continue
        x=s['x0']+4
        while x<s['x1']-4:
            x+=r.randint(5,26)
            if x>=s['x1']-4: break
            t=s['top'][x-s['x0']]
            for k in range(r.randint(2,4)):
                h=r.randint(2,4); fr.px(x+k,t,MOSS+1)
                for q in range(1,h): fr.px(x+k+(q>2),t-q,MOSS+(2 if q<h-1 else 3 if r.random()<.4 else 2))
_N1=n1(W,7,99)
def n1_(x): return _N1[min(W-1,max(0,int(x)))]
_TOP=None
def topat(x):
    global _TOP
    if _TOP is None:
        _TOP=np.full(W,H)
        for s in Y.solids:
            if isinstance(s['bottom'],list): continue
            for i,t in enumerate(s['top']): _TOP[s['x0']+i]=min(_TOP[s['x0']+i],t)
    return int(_TOP[x])
def main(zs):
    for z in zs: globals()[f'zone{z}']()
    front()
    save(im,view.A+'/world.png'); save(fr.im,view.A+'/front.png')
if __name__=='__main__': main([int(c) for c in (sys.argv[1] if len(sys.argv)>1 else '123456')])

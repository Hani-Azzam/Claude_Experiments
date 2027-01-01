"""Complete pictures of stations, made only of sprites and kit pieces, over the river level's own sky, hills and woods -> work/world/mockups.png"""
import json, things_art as T, view
from things_core import *
W='../work/world/'; LV={}
def load():
    from PIL import Image
    for n in ('sky','far','hills','mid','fg'): LV[n]=np.array(Image.open(f'../assets/{n}.png'))
class Scene:
    """world coordinates 0..w, 0..320"""
    def __init__(s,w=420,seed=1): s.im=np.full((320,w),255,np.uint8); s.w=w; s.r=rng(seed); s.k=seed; s.under=[]
    def put(s,n,x,y,i=0,m=None,only=None):
        q=S[n]; f=q['frames'][i%len(q['frames'])]; X,Y=int(round(x))-q['ax'],int(round(y))-q['ay']; h,w=f.shape; x0,y0=max(0,-X),max(0,-Y); x1,y1=min(w,s.w-X),min(h,320-Y)
        if x1<=x0 or y1<=y0: return
        d=s.im[Y+y0:Y+y1,X+x0:X+x1]; g=f[y0:y1,x0:x1]; k=g!=255
        if only is not None: k=k&only(d)
        d[k]=(m[g] if m is not None else g)[k]
    def pick(s,p,l): s.k+=1; return p+l[(s.k*7+s.k//3)%len(l)]
    def ground(s,x0,x1,y,tops='abcdef',l=True,r=True,bottom=320):
        """one block of ground of any width: cut pieces, ends, patches on the joints"""
        t=Scene(s.w,s.k+x0); x=x0-(x0%96 if x0>0 else 0); js=[]
        while x<x1:
            t.put(s.pick('ground_top_',tops),x,y); yy=y+56
            while yy<bottom: t.put(s.pick('ground_fill_','abcdef'),x,yy); yy+=64
            if x>x0: js.append(x)
            x+=96
        for j in js:
            t.put(s.pick('face_hi_','abcd'),j+s.r.randint(-5,5),y+34+s.r.randint(-3,6)); yy=y+74
            while yy<bottom+20: t.put(s.pick('face_lo_','abcde'),j+s.r.randint(-8,8),yy); yy+=s.r.randint(40,58)
        t.im[:,:max(0,x0)]=255; t.im[:,x1:]=255
        if l: t.put(s.pick('ground_end_l_','abc'),x0,y)
        if r: t.put(s.pick('ground_end_r_','abc'),x1,y)
        t.im[bottom:]=255; m=t.im!=255; s.im[m]=t.im[m]
    def piece(s,n,x,y):
        s.put(n,x,y); w=S[n]['w']; yy=y+56
        while yy<320: s.put(s.pick('ground_fill_','abcdef'),x,yy); yy+=64
    def cliff(s,x0,x1,y,l=True,r=True,bottom=320):
        t=Scene(s.w,s.k); x=x0
        while x<x1:
            t.put(s.pick('cliff_top_','abcd'),x,y); yy=y+86
            while yy<bottom: t.put(s.pick('cliff_fill_','abcd'),x,yy); yy+=64
            x+=96
        for j in range(x0+96,x1,96):
            for yy in range(y+50,bottom,52): t.put(s.pick('cliff_patch_','abcd'),j+s.r.randint(-8,8),yy)
        t.im[:,:max(0,x0)]=255; t.im[:,x1:]=255
        if l: t.put('cliff_end_l',x0,y)
        if r: t.put('cliff_end_r',x1-1,y)
        t.im[bottom:]=255; m=t.im!=255; s.im[m]=t.im[m]
    def cave(s,x0,x1,roof,y0=0):
        for x in range(x0,x1,96):
            for y in range(y0,320,64): s.put(s.pick('cave_back_','abcd'),x,y)
        for x in range(x0+96,x1,96):
            for y in range(40,300,50): s.put(s.pick('cave_patch_','abc'),x+s.r.randint(-8,8),y)
        for x in range(x0,x1,96):
            s.put(s.pick('cave_roof_','abcd'),x,roof)
            for y in range(roof-40-64,-64,-64): s.put(s.pick('cliff_fill_','abcd'),x,y)
    def water(s,x0,x1,y):
        t=S['pool_tile']['frames'][0]; p=S['pool_top']['frames'][0]; Y,X=np.mgrid[y:320,x0:x1]; s.im[y:320,x0:x1]=t[Y%64,X%96]
        for x in range(x0,x1):
            h=int(round(1.1*math.sin(x*.13)+.7*math.sin(x*.31))); c=p[:,x%96]; 
            for j in range(5):
                if c[j]!=255: s.im[y+h+j-1,x]=c[j]
            if h>0: s.im[y:y+h-1,x]=255
    def fall(s,x0,x1,y0,y1,gap=None):
        t=S['fall_tile']['frames'][0]
        for y in range(y0,y1):
            for x in range(x0,x1):
                if gap and gap(x,y): continue
                s.im[y,x]=t[y%128,(x-x0)%48]
        for e,x in (('l',x0),('r',x1-1)):
            f=S['fall_edge_'+e]['frames'][0]
            for y in range(y0,y1):
                for i in range(6):
                    v=f[y%128,i]; X=x+i-S['fall_edge_'+e]['ax']
                    if v!=255 and 0<=X<s.w and not(gap and gap(X,y)): s.im[y,X]=v
    def chain(s,pts,names,L):
        """a rope or chain along a curve of points"""
        P=[pts[0]]
        for a,b in zip(pts,pts[1:]): n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])*4)); P+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(1,n+1)]
        c=P[0]; k=0
        for p in P:
            if math.hypot(p[0]-c[0],p[1]-c[1])>=L:
                t=math.degrees(math.atan2(p[1]-c[1],p[0]-c[0])); a=c
                if t<0: t+=180; a=p
                if t>=180: t-=180
                A=[q for q in angles(32) if q<180]; s.put(names[k%len(names)],a[0],a[1],int(np.argmin([abs(q-t) for q in A]))); c=p; k+=1
    def hang(s,x,y0,y1,names=('rope',),L=6): s.chain([(x,y0),(x,y1)],names,L)
    def man(s,x,y,arms=0):
        """a plain stand-in to judge sizes (not the hero's look)"""
        im=s.im; c=[20,24,25,26]
        def b(x0,y0,x1,y1,k): im[y+y0:y+y1,x+x0:x+x1]=k
        b(-4,-14,-1,0,26); b(1,-14,4,0,27); b(-5,-24,5,-13,25); b(-5,-24,-3,-13,24); b(3,-24,5,-13,27); b(-3,-31,3,-24,24); b(1,-31,3,-24,26); b(-4,-1,0,0,20); b(1,-1,5,0,20)
        if arms: b(-8,-38,-5,-20,24); b(5,-38,8,-20,26)
        else: b(-7,-23,-5,-13,24); b(5,-23,7,-13,27)
    def over(s,n,cx,cy,r):                        # lamp light on what stands near: the same rule as render.light
        HOT={6:249,7:249,8:249,9:250,10:251,11:252,12:252,17:18,18:19,211:249,212:250,213:251,214:252}; LIT=lambda v:v+1 if v in(6,7,8,9,10,11,16,17,18,211,212,213) else v
        Y,X=np.mgrid[:320,:s.w]; d=np.hypot(X-cx,Y-cy); k=(1-d/r)*1.25; D=B8[Y%8,X%8]; m=(d<r)&(s.im!=255); hot=m&(k>D+.55); lit=m&(k>D)&~hot
        h=np.arange(256); [h.__setitem__(a,b) for a,b in HOT.items()]; l=np.array([LIT(v) for v in range(256)]); s.im[hot]=h[s.im[hot]]; s.im[lit]=l[s.im[lit]]
def shot(s,x,w,h,camx,zone,bank=True,y=None):
    """the part of the scene a phone shows, over the river level's layers at camera camx"""
    f=np.zeros((h,w),np.uint8); cy=int(.6*(320-h)) if y is None else y
    for k in ('sky','far','hills','mid'):
        R0=.6*(320-h); ox,oy=int(camx*view.FX[k]),int(R0+(cy-R0)*view.FY[k]); L=LV[k]; yy=np.clip(np.arange(h)+oy,0,L.shape[0]-1); xx=np.clip(np.arange(w)+ox,0,L.shape[1]-1); q=L[yy][:,xx]; m=q!=255; f[m]=q[m]
    q=s.im[cy:cy+h,x:x+w]; m=q!=255; f[m]=q[m]
    return f
def colour(f,zone,ms=400):
    import palette as P; a=P.zone_bases()[zone][1].copy(); o=P.turned(a,ms).astype(np.uint8)
    for j,(c) in enumerate(((70,44,40),(118,74,54),(178,120,74),(236,180,110))): o[249+j]=np.clip(o[7+j]*.42+np.array(c)*.68,0,255)
    return o[f]

def deco(s,x0,x1,y,seed,dens=1.,kinds=('grass','fern','pebbles','smallshroom','flower')):
    r=rng(seed); x=x0+r.randint(2,12)
    while x<x1:
        k=r.choice(kinds); n={'grass':'abcdef','fern':'ab','pebbles':'abcd','smallshroom':'abc','flower':'abc'}[k]; s.put(k+'_'+r.choice(n),x,y+(1 if k=='pebbles' else 0),4 if k in('grass','fern','flower') else 0); x+=r.randint(9,30)/dens
def rooted(s,n,x,y,lift=0,stage=0):
    z=n[4:6]; q=S[n]; s.put('hole'+z,x,y,0); s.put(n,x,y+q['rooted']-lift); s.put('rim'+z,x,y,stage)
def slabs():
    s=Scene(430,3)
    for x,n in ((20,'d'),(44,'b'),(300,'f'),(330,'c'),(352,'d'),(408,'f')): s.put('bgpine_'+n,x,238)
    s.cliff(166,276,120,bottom=250); s.put('bgpine_b',178,128); s.put('bgpine_a',200,124); s.put('bgpine_c',246,126)
    s.ground(-10,440,236,'abcdef',False,False); deco(s,4,430,236,5)
    s.put('boulder_d',222,238); s.put('boulder_b',248,239); s.put('boulder_c',414,238)
    s.put('marker_slab',26,237); s.put('post',62,223); s.put('post',98,223); s.put('slab48',80,205)
    s.put('post',146,223); s.put('post',166,223); s.put('slab28_chip',156,205)
    s.put('post_a',206,231,4); s.put('slab48_a',232,229,15); s.put('slab48_b',262,231,1); s.put('slab48_b2',282,232,2); s.put('slab28_a1',292,233,0); s.put('slab28_b1',214,233,1)
    for i,(x,y) in enumerate(((240,222),(250,214),(228,217),(262,218),(270,210),(222,209),(246,206))): s.put('bit_stone',x,y,i)
    s.put('dust_m',246,237,1); s.put('spark_stone',246,212,1)
    s.man(330,236,1); s.put('slab48_crack',330,193); [s.put('bit_stone',318+i*7,206+(i*13)%17,i) for i in range(4)]
    s.put('post',378,223); s.put('slab48',396,214,1)
    deco(s,10,420,236,9,.5,('grass','pebbles')); return s
def rocks_():
    s=Scene(430,8)
    for x,n in ((210,'b'),(236,'d'),(262,'a'),(388,'e'),(420,'f')): s.put('bgpine_'+n,x,214 if x>190 else 240)
    s.cliff(-20,86,112,False,True,bottom=260); s.put('bgpine_c',20,120); s.put('bgpine_a',52,120); s.put('bgpine_d',-2,124)
    for x,n,y in ((0,'ground_top_b',240),(96,'slope_up_a',240),(192,'ground_top_c',208),(288,'ground_top_f',208),(384,'ground_top_a',208)): s.piece(n,x,y)
    for x,y in ((96,278),(192,250),(288,246),(384,248),(192,290),(96,300)): s.put(s.pick('face_lo_','abcde'),x,y+6)
    for x,y in ((288,244),(384,243)): s.put(s.pick('face_hi_','abcd'),x,y)
    g=lambda x:240 if x<96 else 240-(x-96)/3 if x<192 else 208
    deco(s,4,90,240,3); deco(s,196,425,208,4)
    s.put('marker_rock',16,241); rooted(s,'rock34_a',54,240); rooted(s,'rock12_a',86,240); rooted(s,'rock12_c',210,208); rooted(s,'rock20_a',238,208); rooted(s,'rock20_b',392,208)
    s.put('rock20_c',140,g(140)-12,5); s.put('dust_s',126,g(128)+1,1); s.put('rock12_b',166,g(166)-7,3); s.put('hole34',318,208,1); s.put('soil_burst_big',318,209,2); s.man(318,208,1); s.put('rock34_b',318,154,1)
    for i,(x,y) in enumerate(((304,178),(330,182),(312,190),(338,172),(298,186),(326,194))): s.put('clod_'+'abc'[i%3],x,y,i)
    s.put('rock34_a_p0',356,198,2); s.put('rock34_a_p3',370,201,5); s.put('rock20_a_p1',346,203,2); deco(s,200,425,208,14,.5,('grass','pebbles')); return s
def woods():
    s=Scene(430,5)
    for x,n in ((16,'f'),(60,'d'),(104,'e'),(340,'f'),(372,'d'),(400,'e')): s.put('bgpine_'+n,x,232)
    s.water(150,300,292); s.ground(-10,150,230,'abcd',False,True); s.ground(292,440,230,'cdab',True,False); s.put('bank_l',150,294); s.put('bank_r',292,294); s.put('pool_stone_b',216,298)
    deco(s,2,146,230,6); deco(s,298,430,230,7)
    P=[(156,228),(176,236),(196,241),(221,243),(246,241),(266,236),(286,228)]; hand=[(155,203),(178,212),(200,217),(221,218),(243,217),(265,212),(287,203)]
    s.put('bpost',153,230); s.put('bpost',289,230); s.chain(hand,('rope',),6); s.chain(P,('rope',),6)
    X=np.interp(np.arange(160,284,8.6),[p[0] for p in P],np.arange(len(P)))
    for i,x in enumerate(np.arange(162,284,10.3)):
        if i==9: continue
        y=np.interp(x,[p[0] for p in P],[p[1] for p in P]); dy=np.interp(x+3,[p[0] for p in P],[p[1] for p in P])-np.interp(x-3,[p[0] for p in P],[p[1] for p in P]); s.put('bplank_'+'abc'[i%3],x,y-1,1 if dy>1.8 else 15 if dy<-1.8 else 0)
        if i%2==0: hy=np.interp(x,[p[0] for p in hand],[p[1] for p in hand]); s.hang(x,hy,y-2,L=6)
    s.put('bplank_a',243,262,3); s.put('splash_s',230,291,2)
    s.put('marker_pine',18,231); s.put('pine',52,231,4); s.put('pine_cut2',96,231,5); s.put('spark_wood',100,225,1); s.man(118,230); s.put('pine',330,231,3); s.put('stump',360,231); s.put('pine_fell',396,222,8);
    for i in range(8): s.put('bit_needle',80+i*5,190+(i*17)%34,i)
    s.put('marker_bridge',138,231); deco(s,6,140,230,16,.45,('grass','pebbles')); deco(s,300,428,230,17,.45,('grass','pebbles')); return s
def pool():
    s=Scene(430,11)
    s.cliff(226,440,70,True,False,bottom=262); s.put('bgpine_c',250,80); s.put('bgpine_a',280,76); s.put('bgpine_d',392,78); s.put('bgpine_b',416,80)
    for x,n in ((24,'f'),(60,'d'),(92,'b')): s.put('bgpine_'+n,x,234)
    s.water(104,350,248); gap=lambda x,y:y>=196 and abs(x-300)<24+min(5,(y-196)*.8)
    s.fall(282,322,80,252,gap=lambda x,y:y>=195 and abs(x-302)<27); s.put('fall_foot',302,254,1); s.put('fall_over_48',302,196,1); s.put('slab48',302,201)
    s.put('fall_foot',274,253,2); s.put('fall_foot',330,253,0)
    s.ground(-10,106,232,'abcd',False,True); s.ground(350,440,222,'cd',True,False); s.put('bank_l',106,250); s.put('bank_r',350,250); s.put('pool_stone_a',286,262); s.put('pool_stone_b',190,268)
    wet=np.arange(256); wet[:]=json.load(open('../assets/things.json'))['maps']['wet']
    s.put('raft44',160,249,0); s.man(160,245); s.put('log',222,251,0,wet); s.put('ripple_m',222,256,2); s.put('ripple_m',160,255,1); s.put('splash_l',252,250,2); s.put('rock20_c',252,214,6)
    for x in range(140,182):
        if B8[3,x%8]<.7: s.put('foam',x,254,x%4) if x%14==0 else None
    s.put('reed_a',112,246,4); s.put('reed_b',94,233,4); s.put('reed_c',338,250,5); s.put('marker_water',60,233); s.put('frog_sit',80,233); deco(s,4,90,232,8); deco(s,362,430,222,9); s.put('bird_fly',200,150,0); s.put('bird_fly',186,160,2); return s
def cavern():
    s=Scene(430,14); s.cave(0,430,96)
    for x,n,y in ((66,'d',90),(150,'b',88),(244,'a',92),(330,'d',96),(292,'c',92)): s.put('stalactite_'+n,x,y)
    s.put('glow_cool_l',120,206); s.put('glow_cool_l',108,118); s.put('glow_cool_m',266,214); s.put('glow_cool_l',232,120); s.put('glow_cool_l',316,178);
    s.ground(-10,440,236,'bdfa',False,False); deco(s,4,430,236,8,.8,('smallshroom','pebbles','grass','pebbles'))
    s.put('crystal_floor',120,237,1); s.put('crystal_floor2',158,237,0); s.put('crystal_hang',108,92,0); s.put('crystal_hang',232,96,3); s.put('crystal_wave',232,112,2); s.put('crystal_floor_stub',266,237); s.put('crystal_flash',266,214,2)
    for i in range(12): a=i*2.3; s.put('shard_'+'abcd'[i%4],266+math.cos(a)*(14+i*2.3),210-abs(math.sin(a))*(10+i*2),i*3)
    s.put('crystal_floor_p4',286,229,4); s.put('marker_crystal',30,237); s.man(316,236,1); s.put('crystal_lamp',316,190,1)
    s.put('wall_crack2',384,236); [s.put(f'wall_p{i}',354-(i%3)*9,228-(i%2)*9-(i//3)*13,i) for i in (2,5,7)]; s.put('dust_m',356,237,2);
    s.put('lintel96',402,127); deco(s,10,350,236,18,.35,('pebbles','grass')); return s
def fire():
    s=Scene(430,17)
    for x,n in ((20,'d'),(176,'f'),(206,'e'),(388,'f'),(414,'d')): s.put('bgpine_'+n,x,236)
    s.cliff(246,346,126,bottom=250); s.put('bgpine_a',262,134); s.put('bgpine_b',304,132)
    s.ground(-10,440,234,'abcdef',False,False)
    for x in (40,106): s.put('hang_beam_post',x,234)
    s.put('hang_beam',73,142); s.put('glow_warm_m',55,184); s.put('glow_warm_l',214,210); s.put('glow_warm_m',286,206)
    s.hang(55,153,178,('chain_a','chain_b'),5); s.put('lamp_hang',55,187,0)
    for x in (128,196): s.put('hang_beam_post',x,222)
    s.put('hang_beam',162,130); A=(144,141); B=(180,141); s.hang(144,141,190); s.hang(180,141,160); s.put('rope_burn',180,160,8); s.put('rope_burn',180,166,8); s.put('fire_climb',180,172,1); s.hang(180,172,190); s.put('raft44',162,193,0)
    deco(s,4,430,234,8); s.put('grass_e',212,235,6); s.put('grass_c',226,235,5); s.put('grass_d_char',198,235); s.put('fire_m',214,235,2); s.put('fire_ground',232,235,1); s.put('fire_s',202,235,3); s.put('smoke_m',218,214,3)
    s.put('lamp_post',286,235); s.put('lamp_head',286,211); s.put('marker_fire',18,235)
    s.put('jar_tall',310,226); s.put('jar_round',326,228); s.put('jar_small',318,211); s.put('jar_round_crack',342,228); s.put('jar_round_p1',352,231,2); s.put('jar_round_p3',358,232,4); s.put('shroom',392,235,0)
    s.put('moth',66,170,0); s.put('moth',276,190,1); s.put('ember',222,196,0); s.put('ember',208,186,1); s.put('ember',230,178,2); s.man(246,234)
    s.over('',55,187,44); s.over('',214,222,48); s.over('',286,210,34); deco(s,10,430,234,28,.35,('grass','pebbles')); return s
SC=(('slabs',slabs,0,700,232),('rocks',rocks_,0,1000,0),('woods',woods,6,2500,8),('pool',pool,0,420,110),('cavern',cavern,4,1900,30),('fire',fire,0,760,110))
def main():
    from PIL import Image
    T.draw_all(); load(); bank=np.array(Image.open('../assets/bank.png')); land=[]; up=[]
    ref=np.array(Image.open('../../moonlit-river/level-map.png').convert('RGB'))
    for n,f,z,cam,ux in SC:
        s=f(); a=colour(shot(s,0,422,195,cam,z,y=82),z); land.append(a); b=shot(s,ux,195,320,cam+ux,z,y=0); k=bank[:102,cam:cam+195].copy(); q=np.full((102,195),21,np.uint8); q[k!=255]=k[k!=255]; up.append(colour(np.vstack([b,q]),z))
        Image.fromarray(a).resize((1266,585),0).save(W+f'm_{n}.png')
    g=6; w=422*2+g; rows=[np.hstack([land[i],np.zeros((195,g,3),np.uint8),land[i+1]]) for i in (0,2,4)]; r1=ref[84:279,470:892]; r2=ref[84:279,1760:2182]; rows.append(np.hstack([r1,np.zeros((195,g,3),np.uint8),r2]))
    top=np.vstack([np.vstack([r,np.zeros((g,w,3),np.uint8)]) for r in rows]); u=np.hstack([np.hstack([x,np.zeros((422,g,3),np.uint8)]) for x in up]); W2=max(w,u.shape[1]); pad=lambda a:np.pad(a,((0,0),(0,W2-a.shape[1]),(0,0))); o=np.vstack([pad(top),pad(u)]); Image.fromarray(o).resize((o.shape[1]*2,o.shape[0]*2),0).save(W+'mockups.png'); Image.fromarray(u).resize((u.shape[1]*2,844),0).save(W+'m_up.png'); print(o.shape)
if __name__=='__main__': main()

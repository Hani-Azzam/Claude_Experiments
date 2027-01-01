"""python3 mock.py [1..6]: one complete picture per zone, sideways and upright, from the finished sheets only, in the order the game draws them.
-> work/level/mock-zoneN.png (beside the painted river level) and work/level/scenes.json (every piece with its place, for the level designer)"""
import json, sys
from tools import *
from look import load
from PIL import Image
import view, moon as MO
A=os.path.join(HERE,'../../assets/'); OUT=os.path.join(HERE,'../../work/level/'); SP={}; LV={}; FIRST=dict(hero=256,monsters=320); WATERY=set(range(6))|set(range(56,72))|set(range(160,172))
def loadall():
    for f in ('sprites','things','level1'): SP.update(load(A+f))
    for f in ('hero','monsters'):
        J=json.load(open(A+f+'.json')); a=np.array(Image.open(A+f+'.png')).astype(np.int16); a[a!=255]+=FIRST[f]
        for n,s in J['sprites'].items(): SP[n]=dict(frames=[a[q[1]:q[1]+q[3],q[0]:q[0]+q[2]] for q in s],own=[(q[4],q[5]) for q in s],ax=0,ay=0)
    for n in ('sky','far','hills','mid','fg','bank'): LV[n]=np.array(Image.open(A+n+'.png'))
DIM=np.arange(512); DIM[WF:WF+16]=WD+np.arange(16); DIM[WD:WD+16]=PO+np.arange(16); DIM[MI:MI+12]=WD+np.arange(12)      # the water in the shade: behind places where fights are
class Scene:
    def __init__(s,w=430,at=0,zone=0,seed=3): s.w,s.at,s.zone=w,at,zone; s.far=[];s.ter=[];s.deco=[];s.near=[];s.trees=[];s.things=[];s.falls=[];s.pools=[];s.figs=[];s.lights=[];s.lake=None;s.k=seed;s.r=rng(seed)
    def pick(s,p,l): s.k+=1; return p+l[(s.k*7+s.k//3)%len(l)]
    def F(s,n,x,y,x0=0,x1=9999,y1=320): s.far.append((n,x,y,x0,x1,y1))
    def G(s,n,x,y,x0=0,x1=9999,y1=320): s.ter.append((n,x,y,x0,x1,y1))
    def N(s,*a): s.near.append(a)
    def T(s,n,x,y,i=0): s.things.append((n,x,y,i))
    def M(s,n,x,y,i=0): s.figs.append((n,x,y,i))
    def ground(s,x0,x1,y,tops='abcdef',l=True,r=True,bottom=320,fills='abcdef'):
        js=[]; x=x0
        while x<x1:
            e=min(x1,x+96); s.G(s.pick('ground_top_',tops),x,y,x0,x1,bottom); yy=y+56; d=0
            while yy<bottom: s.G(s.pick('ground_fill_' if d<1 else 'ground_deep_',fills if d<1 else 'abcd'),x,yy,x0,x1,bottom); yy+=64; d+=1
            if x>x0: js.append(x)
            x+=96
        for j in js:
            s.G(s.pick('face_hi_','abcd'),j+s.r.randint(-5,5),y+34+s.r.randint(-3,6),x0,x1,bottom); yy=y+74
            while yy<bottom+20: s.G(s.pick('face_lo_','abcde'),j+s.r.randint(-8,8),yy,x0,x1,bottom); yy+=s.r.randint(40,58)
        if l: s.G(s.pick('ground_end_l_','abc'),x0,y,0,9999,bottom)
        if r: s.G(s.pick('ground_end_r_','abc'),x1-1,y,0,9999,bottom)
    def cliff(s,x0,x1,y,bottom=320,trees='',l=True,r=True):
        x=x0
        while x<x1:
            yy=y+86
            while yy<bottom: s.F(s.pick('cliff_fill_','abcd'),x,yy,x0,x1,bottom); yy+=64
            x+=96
        for x in range(x0,x1,96): s.F(s.pick('cliff_top_','abcd'),x,y,x0,x1,bottom)
        for j in range(x0+96,x1,96):
            for yy in range(y+50,bottom,52): s.F(s.pick('cliff_patch_','abcd'),j+s.r.randint(-8,8),yy,x0,x1,bottom)
        if l: s.F('cliff_end_l',x0,y,0,9999,bottom)
        if r: s.F('cliff_end_r',x1-1,y,0,9999,bottom)
        for i,c in enumerate(trees): s.trees.append(('bgpine_'+c,int(x0+12+(x1-x0-24)*(i+.5)/len(trees)+(4 if i%2 else -3)),y+5+i%3))
    def cave(s,x0,x1,roof,bottom=320):
        for x in range(x0,x1,96):
            for y in range(roof-10,bottom,64): s.F(s.pick('cave_back_','abcd'),x,y,x0,x1,bottom)
        for x in range(x0+96,x1,96):
            for y in range(roof+30,bottom-10,50): s.F(s.pick('cave_patch_','abc'),x+s.r.randint(-8,8),y,x0,x1,bottom)
    def roof(s,x0,x1,roof,teeth=''):
        for x in range(x0,x1,96):
            s.G(s.pick('cave_roof_','abcd'),x,roof,x0,x1)
            for y in range(roof-40-64,-64,-64): s.G(s.pick('cliff_fill_','abcd'),x,y,x0,x1)
        for i,c in enumerate(teeth): s.deco.append(('stalactite_'+c,int(x0+(x1-x0)*(i+.5)/len(teeth)+s.r.randint(-12,12)),roof-2))
    def deco_(s,x0,x1,y,seed,dens=1.,kinds=('grass','fern','pebbles','smallshroom','flower')):
        r=rng(seed); x=x0+r.randint(2,12)
        while x<x1:
            k=r.choice(kinds); n={'grass':'abcdef','fern':'ab','pebbles':'abcd','smallshroom':'abc','flower':'abc','reed':'abc'}[k]; s.T(k+'_'+r.choice(n),x,y+(1 if k=='pebbles' else 0),4 if k in('grass','fern','flower','reed') else 0); x+=r.randint(9,30)/dens
    def row(s,x0,x1,gap,kinds,y,seed=5):
        r=rng(seed); x=x0
        while x<x1: s.F('farpine_'+r.choice(kinds),int(x),y+2); x+=gap*(.6+.8*r.random())
    # -- drawing
    def stampto(s,a,n,x,y,i=0,x0=0,x1=9999,y1=320,ok=None):
        dim=n.endswith('~dim'); q=SP[n[:-4] if dim else n]; f=q['frames'][i%len(q['frames'])]; f=DIM[f] if dim else f; ax,ay=(q['own'][i%len(q['frames'])] if 'own' in q else (q['ax'],q['ay'])); 
        if n.endswith('_l') and 'own' in q: f=f[:,::-1]; ax=f.shape[1]-1-ax          # figures facing left are stored facing right
        X,Y=int(round(x))-ax,int(round(y))-ay; h,w=f.shape; x0=max(0,x0,X); x1=min(a.shape[1],x1,X+w); ya=max(0,Y); yb=min(a.shape[0],y1,Y+h)
        if x1<=x0 or yb<=ya: return
        g=f[ya-Y:yb-Y,x0-X:x1-X]; k=g!=255
        if ok is not None: k=k&ok[ya:yb,x0:x1]
        a[ya:yb,x0:x1][k]=g[k]
    def world(s):
        a=np.full((320,s.w),255,np.int16)
        for n,x,y,x0,x1,y1 in s.far: s.stampto(a,n,x,y,0,x0,x1,y1)
        b=a.copy(); t=np.full_like(a,255)
        for n,x,y,x0,x1,y1 in s.ter: s.stampto(t,n,x,y,0,x0,x1,y1)
        mask=t!=255; a[mask]=t[mask]
        for n,x,y in s.deco: s.stampto(a,n,x,y)
        return a,mask
    def shot(s,x,w,h,y=None,figs=True,tall=0,ms=400):
        """what a window of w x h shows with its left side at x"""
        W,mask=s.world(); R0=.6*(320-h); cy=int(R0) if y is None else y; camx=s.at+x; f=np.full((h,w),0,np.int16)
        def lay(k):
            L=LV[k]; ox,oy=int(camx*view.FX[k]),int(R0+(cy-R0)*view.FY[k]); yy=np.arange(h)+oy; xx=np.clip(np.arange(w)+ox,0,L.shape[1]-1); q=L[np.clip(yy,0,L.shape[0]-1)][:,xx].astype(np.int16); m=(q!=255)&((yy>=0)&(yy<L.shape[0]))[:,None] if k!='sky' else q!=255; f[m]=q[m]
        lay('sky'); r,mx,my=view.moonpos(camx+w/2,w,h); u=f.astype(np.uint8); MO.draw(u,int(round(r)),int(round(mx)),int(round(my))); f=u.astype(np.int16)
        for k in ('far','hills','mid'): lay(k)
        pad=np.full((320,s.w),255,np.int16); base=f; g=np.full((320,s.w),255,np.int16); g[cy:cy+h,x:x+w]=f
        m=W!=255; g[m]=W[m]; clean=g.copy()
        if s.lake is not None:
            n='moonpath_%d'%(32 if r<36 else 40 if r<44 else 48); q=SP[n]; p=q['frames'][0]; X=int(round(mx))+x-q['ax']; Y=s.lake
            for i in range(p.shape[1]):
                dry=0
                for j in range(p.shape[0]):
                    if not(0<=X+i<s.w and Y+j<320): continue
                    if int(g[Y+j,X+i]) not in WATERY:
                        dry+=1
                        if dry>26: break
                        continue
                    dry=0
                    if p[j,i]!=255: g[Y+j,X+i]=p[j,i]
        for n,X,Y in s.trees: s.stampto(g,n,X,Y,ok=~mask)
        t=SP['pool_tile']['frames'][0]; p=SP['pool_top']['frames'][0]
        for x0,x1,Y in s.pools:
            for X in range(max(0,x0),min(s.w,x1)):
                hh=int(round(1.1*math.sin(X*.13)+.7*math.sin(X*.31)))
                c=~mask[:,X]
                for yy in range(max(0,Y+hh),320):
                    if c[yy]: g[yy,X]=t[yy%64,(X+s.at)%96]
                for j in range(5):
                    if p[j,(X+s.at)%96]!=255 and c[Y+hh+j-1]: g[Y+hh+j-1,X]=p[j,(X+s.at)%96]
        for q in s.falls:
            x0,x1,y0,y1=q[:4]; art=SP[q[4]] if len(q)>4 and q[4] else None; foot=q[5] if len(q)>5 else 'fall_foot'; dim=len(q)>6 and q[6]
            for yy in range(y0,y1+2):
                for X in range(x0,x1):
                    if not(0<=X<s.w and yy<320) or mask[yy,X]: continue
                    if art is not None:
                        a_=art['frames'][0]; i,j=X-x0+art['ax'],yy-y0+art['ay']; v=a_[j,i] if 0<=i<a_.shape[1] and 0<=j<a_.shape[0] else 255
                    else: v=SP['fall_tile']['frames'][0][yy%128,(X-x0)%48]
                    if v!=255: g[yy,X]=DIM[v] if dim else v
            if art is None:
                for e,X in (('fall_edge_l',x0),('fall_edge_r',x1)): s.stampto(g,e,X,y0,y1=y1)
            if foot: s.stampto(g,foot,(x0+x1)//2,y1,1)
        for n,X,Y,i in s.things: s.stampto(g,n,X,Y,i)
        if figs:
            for n,X,Y,i in s.figs: s.stampto(g,n,X,Y,i)
        for lx,ly,rr,kind,am in s.lights: glow(g,clean,W,lx,ly,rr,kind,am)
        for a in s.near: s.stampto(g,*a)
        f=g[cy:cy+h,x:x+w]
        L=LV['fg']; ox=int(camx*view.FX['fg']); xx=np.arange(w)+ox; q=L[cy:cy+h][:,np.clip(xx,0,L.shape[1]-1)].astype(np.int16); m=(q!=255)
        if s.fg: f[m]=q[m]
        if tall: k=LV['bank'][:tall][:,np.clip(xx,0,L.shape[1]-1)].astype(np.int16); b=np.full((tall,w),21,np.int16); b[k!=255]=k[k!=255]; f=np.vstack([f,b])
        return s.colour(f,ms,camx+w/2)
    fg=True; look=None
    def colour(s,f,ms,cx):
        b=PL.at(s.look if s.look is not None else cx).copy(); o=np.zeros((512,3)); o[:256]=PL.turned(b,ms)
        for j,c in enumerate(((70,44,40),(118,74,54),(178,120,74),(236,180,110))): o[249+j]=np.clip(o[7+j]*.42+np.array(c)*.68,0,255)
        for k in ('hero','monsters'): c=np.array(json.load(open(A+k+'.json'))['colours']); o[FIRST[k]:FIRST[k]+len(c)]=c
        return np.clip(o,0,255).astype(np.uint8)[f]
HOT={6:249,7:249,8:250,9:251,10:252,11:252,12:32,20:21,21:22,22:249,23:249,16:17,17:18,18:19,19:19,211:249,212:250,213:251,214:252}
def glow(g,clean,W,cx,cy,r,kind,a=1.):
    J=json.load(open(A+'things.json'))['maps']['cold']; cold=np.arange(512); cold[:256]=J; lit=np.arange(512); hot=np.arange(512)
    for s_,n in ((6,7),(16,4),(20,4),(28,4),(211,4),(215,3),(208,3)):
        for i in range(n): lit[s_+i]=s_+min(n-1,i+1)
    for k,v in HOT.items(): hot[k]=v
    Y,X=np.mgrid[:g.shape[0],:g.shape[1]]; d=np.hypot(X-cx,Y-cy); D=B8[Y%8,X%8]; k=(1-d/r)*a*(1.3 if kind=='cold' else 1.7); k=np.where((g==clean)&(W==255),k*.42,k); ok=(d<r)&(g!=255)
    if kind=='cold': m=ok&(np.minimum(k,.74)>D); g[m]=cold[g[m]]
    else: m2=ok&(k>D+.5); m=ok&(k>D)&~m2; g[m2]=hot[g[m2]]; g[m]=lit[g[m]]

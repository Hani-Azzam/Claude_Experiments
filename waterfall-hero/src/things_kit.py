"""The scenery kit of the reactive level: pieces that fit beside each other in any order.
Rock planes come from a lattice of cells. The cells at the left and right edge are the same in every piece (they repeat every 64 px downwards), the cells between them are different in each: no seam. Patches of whole stones (face_*) are laid over the joints, so the eye finds no column that comes back."""
from things_core import *
CX,CY_=12,16
def cells(cols,rows,seed,shared=777,shift=0):
    """site and temper of every cell"""
    A=np.zeros((rows,cols,5)); r=np.random.default_rng(seed); A[:]=r.random(A.shape); q=np.random.default_rng(shared).random((rows,2,5))
    for j in range(rows): A[j,0]=q[j,0]; A[j,-1]=q[(j+shift)%rows,1]
    return A
def planes(w,v0,v1,seed,cx=CX,cy=CY_,skip=.16,crack=1.8,shift=0):
    """light values for columns 0..w and depths v0..v1, in the manner of paint._facet"""
    cols=w//cx; rows=4; A=cells(cols,rows,seed,777,shift); Y,X=np.mgrid[v0:v1,0:w]; x=X/cx; y=Y/cy; ix,iy=np.floor(x).astype(int),np.floor(y).astype(int); b=np.full(x.shape,9.); s=b.copy(); px=np.zeros_like(x); py=px.copy(); t=px.copy(); tl=px.copy()
    for q in range(-2,3):
        for p in range(-2,3):
            c=A[np.where(ix+p<0,(iy+q-shift)%rows,np.where(ix+p>=cols,(iy+q+shift)%rows,(iy+q)%rows)),(ix+p)%cols]; inner=((ix+p)%cols>0)&((ix+p)%cols<cols-1); ax=ix+p+.18+.64*c[...,0]; ay=iy+q+.1+.8*c[...,1]; dx,dy=np.abs(x-ax),np.abs(y-ay); d=dx+dy+.35*np.hypot(dx,dy)+np.where(inner&(c[...,4]<skip),9,0)
            n=d<b; s=np.where(n,b,np.minimum(s,d)); px=np.where(n,ax,px); py=np.where(n,ay,py); t=np.where(n,c[...,2],t); tl=np.where(n,c[...,3]*.9-.45,tl); b=np.where(n,d,b)
    return 1.9+t*1.5-(y-py)*1.5-(x-px)*(1.3+tl)-(s-b<.13)*crack,px*cx,py*cy
def win(w,k=14): x=np.arange(w); return np.clip(np.minimum(x,w-1-x)/k,0,1)
def small(w,v0,v1,seed): return planes(w,v0,v1,seed+500,6,8)[0]
def rock(w,v0,v1,seed,bias,mix=.60,shift=0):
    v=planes(w,v0,v1,seed,shift=shift)[0]; h=v1-v0; n=noise(w,200,26,30,seed+3)[np.arange(v0,v1)%200]*win(w,18)[None]; v2=planes(w,v0,v1,seed+40,8 if w%8==0 else 6,8)[0]; v=np.where(n>mix,v2-.15,v); return v+bias
def put(a,m,v,x0=0,y0=0,lo=0,hi=6,ramp='rock'):
    h,w=m.shape; q=RAMP[ramp][np.clip(np.floor(v+dz(h,w,x0,y0)*.55-.25),lo,hi).astype(int)]; a[m]=q[m]
def lip(a,tops,oy,seed,bright=1,vines=.2,vlen=(4,15),grass=.2,thick=4,flowers=.0,edge=True,keep=0):
    """the moss edge of everything one can stand on: bright line, falling strands, blades"""
    h,w=a.shape; r=rng(seed*31+7); n=n1(w,5,seed); W=win(w,9) if edge else np.ones(w); n=n*W+.5*(1-W)
    for x in range(w):
        t=tops[x]
        if t is None: continue
        y=int(t)+oy; g=2+int(n[x]*thick); i=3<x<w-4 or not edge
        for j in range(g):
            if 0<=y+j<h and (a[y+j,x]!=255 or j<1): a[y+j,x]=16+((3 if bright else 2) if j<1 else 2 if j<2 and bright else 1 if j<g-1 else 0)
        if i and r.random()<vines:
            for j in range(r.randint(*vlen)):
                if y+g+j<h and a[y+g+j,x]!=255: a[y+g+j,x]=16+(1 if j%3 else 2)
        if i and r.random()<grass:
            H=r.randint(1,3)
            for j in range(1,H+1):
                if y-j>=0: a[y-j,x]=16+(2 if j<H else 3 if r.random()<.5 else 2)
        if i and flowers and r.random()<flowers and y>2: a[y-2,x]=231; a[y-1,x]=18
def ground(name,w,prof,seed,**k):
    """prof: standing height per column (0 = anchor line, negative = up)"""
    up=8-int(min(prof)); H=up+56; a=cv(w,H); dep=np.arange(-up,56)[:,None]-np.round(prof)[None]; v=rock(w,-up+32*4,56+32*4,seed,0,shift=k.pop('shift',0)); v=v-np.clip(dep/50,0,1)**.8*1.05+np.clip(1-dep/7,0,1)*.9; m=dep>=0; put(a,m,v)
    r=rng(seed); hh=np.round(prof).astype(int)
    for _ in range(k.pop('roots',0)):
        x=r.randint(14,w-15); 
        for j in range(r.randint(14,30)):
            x+=r.choice((-1,0,0,1)); y=up+int(hh[x])+3+j
            if 10<x<w-10 and y<H: a[y,x]=214 if j<10 else 213; a[y,x+1]=212
    lip(a,[int(t) for t in hh],up,seed,**k); return reg(name,[a],0,up,top=[int(t) for t in hh],w=w)
def end(name,side,seed,H=128):
    """side of a cut: whole stones, so it lies over the cut like the next rock"""
    W=30; cut=10; a=cv(W,H+8); n=noise(W,H,5,9,seed+7); m=np.zeros((H+8,W),bool)
    for y in range(H): f=int(1+5*min(1,y/30)*(.35+n[y,2]*1.1)); m[8+y,cut-f:]=True
    for q,x in ((0,3),(1,2),(2,1)): m[8+q,:cut-1+x-1]=False
    F=Facets(2*W+10,2*H+30,11,seed,14); Y,X=np.mgrid[:H+8,:W]; i,j,s=F.at(X+.5,Y-8+.5-64); own=F.P[i,0]<cut+6+4*math.sin(seed)
    px,py=F.P[i,0],F.P[i,1]; rn=np.random.default_rng(seed).random(len(F.P)); d=Y-8; sx=X if side=='l' else -X; ppx=px if side=='l' else -px
    v=1.9+rn[i]*1.4-((d-64-py)/14)*1.5-((sx-ppx)/11)*1.3-(s<.13)*1.7-np.clip(d/50,0,1)**.8*.95+np.clip(1-d/7,0,1)*.9; lf=m&~np.pad(m,1)[1:-1,:-2]; v=v+(lf*1.3+np.roll(lf,1,1)*.5 if side=='l' else -(lf*1.5+np.roll(lf,1,1)*.8)-.45)
    mm=m&own; put(a,mm,v); tops=[None]*W
    for x in range(W):
        c=np.flatnonzero(mm[:22,x])
        if len(c) and c[0]<14: tops[x]=int(c[0])-8
    r=rng(seed); lip(a,tops,8,seed,1,.45,(5,22),.2,4,edge=False)
    if side=='r': a=a[:,::-1]                     # only the outline is mirrored: the light was worked out for this side
    return reg(name,[a],cut if side=='l' else W-cut,8,w=W)
def shelf(name,w,seed,thick=9):
    a=cv(w+4,34); n=n1(w,4,seed); m=np.zeros((34,w+4),bool)
    for i in range(w): d=min(i,w-1-i); m[6:6+int(3+thick*(1-math.exp(-d/5.))*(.5+n[i]*.7)),2+i]=True
    v=paint_facet(0,0,w+4,34,8,8,seed); dep=np.arange(34)[:,None]-6; put(a,m,v+.45+np.clip(1-dep/5,0,1)*.9); lip(a,[None]*2+[0]*w+[None]*2,6,seed,1,.35,(3,16),.3,3,edge=False)
    r=rng(seed)
    for x in range(2,w+2):                        # strands also hang free below the shelf
        if r.random()<.22:
            b=np.flatnonzero(a[:,x]!=255)[-1]
            for j in range(1,r.randint(2,9)):
                if b+j<34: a[b+j,x]=17 if j%3 else 18
    reg(name,[a],w//2+2,6,w=w,col=[-w//2,0,w//2,6])
def paint_facet(x0,y0,w,h,sx,sy,seed,skip=.22,crack=1.8):
    from paint import _facet
    return _facet(x0,y0,w,h,float(sx),float(sy),seed,skip,crack)
def cliffs():
    for q in range(4):
        r=rng(q+900); x=np.arange(96); k=np.interp(x,[0,18,34,50,66,80,95],[10]+[r.randint(2,20) for _ in range(5)]+[10])+(n1(96,4,q+5)-.5)*5*win(96,8); H=96; a=cv(96,H); d=np.arange(H)[:,None]-np.round(k)[None]; v=rock(96,128,128+H,q+60,-.95,.66)-np.clip((np.arange(H)[:,None]-20)/60,0,1)*.45+np.clip(1-d/6,0,1)*.7; put(a,d>=0,v,hi=5); lip(a,[int(round(t)) for t in k],0,q+50,0,.28,(4,18),.12,3); reg('cliff_top_'+'abcd'[q],[a],0,10,w=96)
        a=cv(96,64); v=rock(96,160,224,q+70,-1.4,.66); put(a,np.ones((64,96),bool),v,hi=5); reg('cliff_fill_'+'abcd'[q],[a],0,0,w=96)
    for s in 'lr':
        W=56; H=160; a=cv(W,H); m=np.zeros((H,W),bool); st=[]; n=n1(H,9,31 if s=='l' else 37); n2=n1(H,4,33)
        for y in range(H): x=max(0,int(30-26*min(1,(y/120.))**.8-(n[y]-.5)*9-(n2[y]-.5)*4)); st.append(x); m[y,x:]=True
        v=paint_facet(0,0,W,H,12,17,77 if s=='l' else 79); X=np.arange(W)[None]; v=(v if s=='l' else v)-1.0; lf=m&~np.pad(m,1)[1:-1,:-2]; keep=m&(X+12*noise(W,H,6,9,5)<W-2); mm=keep if s=='l' else keep[:,::-1]; v=v+(lf*1.1 if s=='l' else -1.2*lf[:,::-1]-.3)
        put(a,mm,v,hi=5); tp=[None]*W
        for x in range(W):
            c=np.flatnonzero(mm[:,x]); 
            if len(c): tp[x]=int(c[0])
        lip(a,tp,0,55,0,.3,(4,18),.15,3,edge=False); e=max(st)+1; reg('cliff_end_'+s,[a],e if s=='l' else W-1-e,0,note='stamp on the edge of the cliff, no cutting needed')
def lintels():
    """a free block of rock over a passage: top for standing, ragged underside"""
    for nm,w in (('lintel48',48),('lintel96',96)):
        W=w+10; H=56; a=cv(W,H); n=n1(W,5,w); n2=n1(H,5,w+1); Y,X=np.mgrid[:H,:W]; k=8+34+np.round(n*8-3+2*np.abs(np.arange(W)-W/2)/W).astype(int); lo=5-np.round(4*np.clip((np.arange(H)-9)/16,0,1)*(.4+n2)).astype(int); m=(Y>=8)&(Y<k[None])&(X>=lo[:,None])&(X<W-lo[::1][:,None]); m[8,:6]=m[8,-6:]=False
        v=paint_facet(0,0,W,H,11,13,w+3); e=(m&~np.pad(m,1)[1:-1,:-2])*1.2-(m&~np.pad(m,1)[1:-1,2:])*1.4-(m&~np.pad(m,1)[2:,1:-1])*.9; put(a,m,v+.1-np.clip((Y-20)/22,0,1)*.9+np.clip(1-(Y-8)/6,0,1)*.8+e); t=[int(np.flatnonzero(m[:,x])[0])-8 if m[:,x].any() and np.flatnonzero(m[:,x])[0]<12 else None for x in range(W)]; lip(a,t,8,w,1,.3,(4,18),.25,4,edge=False)
        r=rng(w)
        for x in range(6,W-6):
            if r.random()<.25:
                b=int(np.flatnonzero(a[:,x]!=255)[-1])
                for j in range(1,r.randint(2,8)):
                    if b+j<H: a[b+j,x]=17 if j%3 else 16
        reg(nm,[a],W//2,8,w=w,col=[-w//2,0,w//2,34])
def caves():
    for q in range(4):
        a=cv(96,64); put(a,np.ones((64,96),bool),planes(96,128,192,q+80,16,16,.2,1.4)[0]*.8-1.05,hi=4); reg('cave_back_'+'abcd'[q],[a],0,0,w=96)
        H=72; r=rng(q+940); x=np.arange(96); k=np.interp(x,[0,16,30,44,58,72,84,95],[40]+[r.randint(28,50) for _ in range(6)]+[40])+(n1(96,3,q+15)-.5)*7*win(96,8)
        for _ in range(4): cx=r.randint(14,82); L_=r.randint(8,22); wd=r.uniform(2.5,5.); k=np.maximum(k,np.where(np.abs(x-cx)<wd,40+L_*np.clip(1-np.abs(x-cx)/wd,0,1)**1.4,0))
        k=np.round(np.clip(k,20,70)).astype(int); d=k[None]-np.arange(H)[:,None]; a=cv(96,H); v=rock(96,128,128+H,q+90,-1.05,.5)-np.clip(d/40,0,1)*.9+np.clip(1-d/5,0,1)*.4; m=d>0; put(a,m,v,hi=5)
        for c in range(96):                       # the under edge catches the light from the pool and the crystals
            y=k[c]-1; a[y,c]=9 if n1(96,6,q+21)[c]>.35 else 8
            if r.random()<.10 and 4<c<92: 
                for j in range(1,r.randint(2,7)): 
                    if y+j<H: a[y+j,c]=17 if j%2 else 8
        reg('cave_roof_'+'abcd'[q],[a],0,40,w=96)
        W_=[9,13,7,16][q]; L_=[22,34,15,44][q]; a=cv(W_+2,L_+1); m=np.zeros(a.shape,bool); n=n1(L_+1,3,q+44)
        for y in range(L_): hw=W_/2*(1-(y/L_)**.75)+n[y]*1.2; m[y,int(round(W_/2+1-hw)):int(round(W_/2+1+hw))]=True
        v=paint_facet(0,0,W_+2,L_+1,6,13,q+70)+.1-(np.arange(W_+2)[None]-W_/2)/W_*1.6; put(a,m,v-.5); reg('stalactite_'+'abcd'[q],[a],W_//2+1,0)
ICON=dict(slab="""
..........
#########.
#########.
.#.....#..
.#.....#..
.#.....#..
.#.....#..
.#.....#..
##.....##.""",hang="""
.#.....#..
.#.....#..
..#.....#.
..#.....#.
...#.....#
##########
##########
..........
..........""",rock="""
.....#....
....###...
...#.#.#..
.....#....
...####...
..######..
.########.
#.######.#
##......##""",pine="""
....#.....
...###....
..#####...
...###....
..#####...
.#######..
#########.
....#.....
....#.....""",bridge="""
#........#
#........#
##......##
#.##..##.#
#...##...#
##......##
.###..###.
...####...
..........""",water="""
...#......
..###.....
.##..#..#.
......##..
..#....#..
.###..###.
##..##..##
..........
.##..##..#""",crystal="""
....#.....
...###....
#..###....
##.###..#.
##.###.##.
.#####.##.
.#######..
.######...
..####....""",fire="""
....#.....
....##....
...###.#..
.#.####...
.#######..
##.###.##.
##..#..##.
.##...##..
..#####...""",leaf="""
..#####...
.#######..
#########.
#.#.#.#.#.
...###....
...###....
...###....
..#####...
..........""",jar="""
..#####...
...###....
..#####...
.#######..
#.......#.
#########.
.#######..
..#####...
...###....""",wall="""
####.#####
####.#####
.........#
##.###.##.
##..#.###.
..........
#####.#.##
####.#####
####.#####""",hand="""
...#.#....
.#.#.#.#..
.#.#.#.#..
.#######..
.#######.#
.########.
..######..
..#####...
...###....""")
def markers():
    for q,(n,t) in enumerate(ICON.items()):
        W,H=20,27; r=rng(q+60); ins=poly([(-8,0),(-8.4,-12),(-7.6,-20),(-4.6,-24+r.random()),(0,-25),(4.8,-23.5-r.random()),(7.8,-19),(8.4,-10),(8,0)]); Y,X=np.mgrid[:H,:W]; u,v=X-W/2+.5,Y-H+.5+.0; m=ins(u,v); p=np.pad(m,1); e=(m&~p[:-2,1:-1])*.9+(m&~p[1:-1,:-2])*.7-(m&~p[1:-1,2:])*1.1
        a=cv(W,H); nn=noise(W,H,4,4,q+70); put(a,m,3.1-u/8*.9-(v+12)/12*.8+(nn-.5)*1.5+e); face=m&(np.abs(u)<6.2)&(v<-7)&(v>-21.5)&~((np.abs(u)>5)&(v<-20)); a[face]=7; 
        edge=face&~(np.roll(face,1,0)&np.roll(face,1,1)); a[edge]=6; lo=face&~(np.roll(face,-1,0)&np.roll(face,-1,1)); a[lo]=10
        for j,l in enumerate(t.strip('\n').split('\n')):
            for i,ch in enumerate(l):
                if ch=='#': a[H-20+j,W//2-5+i]=12 if (i+j)%5 or j<3 else 11
        k=np.array([np.flatnonzero(m[:,x])[0] if m[:,x].any() else 99 for x in range(W)]); mo=n1(W,3,q+3)
        for x in range(W):
            if k[x]<99 and mo[x]>.45: a[k[x],x]=19; a[k[x]+1,x]=18 if mo[x]>.6 else a[k[x]+1,x]
        for x in range(W):
            if r.random()<.55: 
                for j in range(r.randint(1,4)): a[H-1-j,x]=17 if j<2 else 18
        reg('marker_'+n,[a],W//2,H-1)
def deco():
    for q,(rx,ry,mo) in enumerate(((8,5,2),(12,7,3),(17,10,3),(23,12,3),(6,4,2),(29,15,3))): L=Layer(rx*3+6,ry*3+6); L.boulder(rx*1.5+3,ry*1.5+3,rx,ry,q+30,min(mo,2),-.95); reg('boulder_'+'abcdef'[q],[L.im],int(rx*1.5+3),int(ry*2.1+3))
    for q,(h,sp,t) in enumerate(((26,1.,5),(34,1.05,6),(46,1.,6),(58,.95,7),(40,1.25,6),(74,.9,8))): L=Layer(64,h+8); L.pine(32,h,h,16,17,t,sp); reg('bgpine_'+'abcdef'[q],[L.im],32,h); L=Layer(64,h+8); L.pine(32,h,h,209,210,t,sp); reg('farpine_'+'abcdef'[q],[L.im],32,h)
    for q,(w,lo,hi,d) in enumerate(((14,4,14,.5),(22,6,24,.5),(9,10,30,.6),(30,3,12,.45),(18,12,40,.4),(12,3,8,.8))): L=Layer(w,hi+4); L.strands(0,w,lambda x:0,lo,hi,q+12,d); reg('strand_'+'abcdef'[q],[L.im],w//2,0)
    for q in range(4):
        L=Layer(26,8); r=rng(q+20)
        for _ in range(3+q): L.boulder(r.randint(4,21),6-r.randint(0,1),r.uniform(1.6,3.6),r.uniform(1.2,2.2),r.randint(1,99),1 if r.random()<.4 else 0,-.1)
        reg('pebbles_'+'abcd'[q],[L.im],13,7)
    for q,A in enumerate((((6,4),(10,7)),((5,6),(9,3),(13,5)),((7,8),))):
        L=Layer(20,14)
        for x,h in A:
            for t in range(h): L.px(x,13-t,217 if t>h-3 else 216)
            for j in range(3):
                for i in range(-3+j,4-j): L.px(x+i,13-h-j,218+(abs(i)+j)%8)
        reg('smallshroom_'+'abc'[q],[L.im],10,13)
    for q in range(2):
        L=Layer(40,46); r=rng(q+4)
        for k in range(5): x=8+k*6; L.limb([(x,0),(x+r.randint(-5,5),14),(x+r.randint(-7,7),26+r.randint(0,16))],3.4-k%2,.8,seed=k+q,mossy=.4)
        reg('rootdeco_'+'ab'[q],[L.im],20,0)
def patches():
    """a few whole stones with the dark seams around them: laid over joints they look like the next rocks"""
    for nm,n,w,h,b,lit,sx,sy in (('face_hi_',4,40,34,-.35,.0,11.5,14),('face_lo_',5,44,54,-1.0,.0,12,15),('cliff_patch_',4,46,60,-1.35,0,12,17),('cave_patch_',3,48,48,-1.35,0,15,15)):
        for q in range(n):
            s=q*7+len(nm); F=Facets(w+40,h+40,sx,s,sy); Y,X=np.mgrid[:h,:w]; i,j,sd=F.at(X-w/2+.5,Y-h/2+.5); r=np.random.default_rng(s).random(len(F.P)); px,py=F.P[i,0],F.P[i,1]; own=(px/(w/2-9))**2+(py/(h/2-9))**2<1
            v=1.9+r[i]*1.5-(Y-h/2+.5-py)/sy*1.5-(X-w/2+.5-px)/sx*1.3-(sd<.13)*1.8+b; 
            if nm=='cave_patch_': v=v*.8
            m=own.copy(); m[0]=m[-1]=m[:,0]=m[:,-1]=False; a=cv(w,h); put(a,m,v,hi=5); reg(nm+'abcde'[q],[a],w//2,h//2)
def pools():
    for s in 'lr':
        L=Layer(84,64); d=1 if s=='l' else -1; c=22 if s=='l' else 61
        for x,y,rx,ry_,mo in ((c-6*d,24,15,11,3),(c+9*d,33,13,9,3),(c-3*d,44,17,11,2),(c+25*d,40,10,6,2),(c+15*d,47,11,7,2),(c+39*d,39,6,3.6,2)): L.boulder(x,y,rx,ry_,int(x+y),mo,-.1 if mo>2 else -.4); (y>38 or x==c+9*d) and L.ring(x,y+ry_*.5,rx*1.05,ry_*.6)
        reg('bank_'+s,[L.im],c,36,note='anchor y = water line, x = edge of the ground; the stones stand in the water')
    for q,(rx,ry) in enumerate(((11,7),(16,9),(7,5))): L=Layer(rx*3+4,ry*3+6); cx=rx*1.5+2; L.boulder(cx,ry*1.3+2,rx,ry,q+71,3,.0); L.ring(cx,ry*1.55+2,rx*1.05,ry*.6); reg('pool_stone_'+'abc'[q],[L.im],int(cx),int(ry*1.75+2))
    for q in range(3):
        a=cv(96,24); k=6+np.round(n1(96,9,q+31)*7*win(96,10)+4*(1-win(96,10))).astype(int); m=np.arange(24)[:,None]>=k[None]; put(a,m,paint_facet(0,0,96,24,9,7,q+50)*.7-.9,hi=3); reg('pool_bed_'+'abc'[q],[a],0,10)
def kit():
    x=np.arange(96); fl=np.zeros(96); wob=lambda s:np.round((n1(96,7,s)-.5)*3.4*win(96,12))
    hump=lambda p:np.interp(x,*p)*win(96,10)
    for q,(pf,kw) in enumerate(((wob(1),dict(vines=.2)),(wob(2),dict(vines=.32,thick=5)),(wob(3),dict(vines=.14,roots=3,flowers=.02)),(wob(4),dict(vines=.25,grass=.35)),(-np.round(3.4*np.sin(np.clip((x-10)/76,0,1)*math.pi)**1.2),dict(vines=.22)),(np.round(1.9*np.sin(x/95*2*math.pi)*win(96,12)),dict(vines=.25,roots=2,flowers=.02)))): ground('ground_top_'+'abcdef'[q],96,pf,q+11,**kw)
    for q in range(6): a=cv(96,64); put(a,np.ones((64,96),bool),rock(96,56+128,120+128,q+31,-1.05)); reg('ground_fill_'+'abcdef'[q],[a],0,0,w=96)
    for q in range(4): a=cv(96,64); put(a,np.ones((64,96),bool),rock(96,56+128,120+128,q+41,-1.05)-np.clip(np.arange(64)[:,None]/50,0,1)*1.7); reg('ground_deep_'+'abcd'[q],[a],0,0,w=96)
    for q in range(3): end('ground_end_l_'+'abc'[q],'l',q+3); end('ground_end_r_'+'abc'[q],'r',q+13)
    for q in range(2): ground('slope_up_'+'ab'[q],96,-np.round(x/95*32),q+21,vines=.2,shift=2); ground('slope_dn_'+'ab'[q],96,np.round(x/95*32),q+24,vines=.2,shift=2)
    X=np.arange(48); ground('steep_up',48,-np.round(X/47*32),27,vines=.2,shift=2); ground('steep_dn',48,np.round(X/47*32),28,vines=.2,shift=2)
    for w in (24,48,72):
        for q in range(2): shelf(f'ledge{w}_'+'ab'[q],w,w+q)
    cliffs(); lintels(); caves(); markers(); patches(); deco(); pools()

"""Palette-cycling scene: ONE indexed image. Pixels never change; only palette entries rotate."""
import numpy as np, math, random, sys, json
from px import *
W,H,N,MS=144,256,48,80
B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64
pal=[]; 
def add(cols): i=len(pal); pal.extend(cols); return i
SKYC=[rgb(h) for h in ('#070b1f','#0a1430','#0f2145','#15325a','#1d4a6e','#2b6a80')]; SK=add(SKYC)
ROCK=add([rgb(h) for h in ('#081322','#0e2036','#163350','#204d69','#327283','#5aa79f','#9fdcc0')])
FAR=add([rgb(h) for h in ('#12294a','#183757','#214b69')])
MOSS=add([rgb(h) for h in ('#0f3b3a','#1b6650','#3a9c5f','#8bd873')])
SIL=add([rgb(h) for h in ('#040812','#07101c','#0a1a2a','#10283a')])
MOON=add([rgb(h) for h in ('#fdf6d8','#e3e0c4','#b9c6b8','#5f8f9a')])
WOOD=add([rgb(h) for h in ('#2a1524','#5b2a34','#9a4638','#d9713f','#ffc46b','#fff2b8')])
FOX=add([rgb(h) for h in ('#1b1230','#ee7430','#b5432f','#fff0d2','#35d0ba','#ffab52')])
cyc=[]
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def ramp(stops,n):   # closed loop of colours
    s=[rgb(h) for h in stops]; return [lerp(s[int(i*len(s)/n)],s[(int(i*len(s)/n)+1)%len(s)],i*len(s)/n%1) for i in range(n)]
def cycle(name,cols,turns): i=add(cols); cyc.append(dict(name=name,start=i,length=len(cols),turns_per_loop=turns)); return i
WF=cycle('waterfall',ramp(('#eafff4','#a6ecdf','#5cc3cc','#2f8fb0','#3aa0b8','#74d6d6','#2b7ea6','#58b9c8'),16),6)
PO=cycle('pool ripples',ramp(('#0f2c4c','#133a5c','#1a4f70','#2f86950'[:7],'#174565','#10304f'),16),2)
RF=cycle('moon glitter',ramp(('#fdf6d8','#8fc3bd','#2f7d90','#174c6c','#174c6c','#4e9aa4'),16),2)
MI=cycle('mist',ramp(('#eafff4','#b5efe4','#7ad3d2','#4aa9b8','#7ad3d2'),12),3)
AU=[cycle('aurora '+k,ramp(c,20),1) for k,c in (('low',('#0f2145','#12385a','#16505f','#12385a','#10284f')),('mid',('#15325a','#1c6a72','#2b9a80','#1f6f7c','#2b3a78')),('high',('#1d4a6e','#38c090','#9df5b0','#3fb5a0','#6a5bc0')))]
TW=cycle('stars',ramp(('#ffffff','#9fb8d8','#2a4470','#16284e','#16284e','#4a6a98'),12),1)
FF=cycle('fireflies',[rgb('#fffbc0')]+[rgb('#07101c')]*21+[rgb('#3a5a34'),rgb('#b8c24a')],1)
LG=cycle('lantern flicker',ramp(('#fff2b8','#ffd88a','#ffc46b','#ffe09a'),6),6)
LW=cycle('lantern glow',ramp(('#5b3a3c','#6b4440','#553638','#75493f'),6),6)
assert len(pal)<=256
rnd=random.Random(7); R=np.random.default_rng(7)
im=np.zeros((H,W),np.uint8); Y,X=np.mgrid[:H,:W]
def noise(w,h,sx,sy,seed,per=None):
    r=np.random.default_rng(seed); g=r.random((int(h/sy)+3,int(w/sx)+3)); y,x=np.mgrid[:h,:w]; fy,fx=y/sy,x/sx; iy,ix=fy.astype(int),fx.astype(int)
    u,v=fx-ix,fy-iy; u=u*u*(3-2*u); v=v*v*(3-2*v)
    return (g[iy,ix]*(1-u)+g[iy,ix+1]*u)*(1-v)+(g[iy+1,ix]*(1-u)+g[iy+1,ix+1]*u)*v
D=B8[Y%8,X%8]
# sky + stars + aurora
v=np.clip(Y/130,0,1)*4.9; im[:]=SK+np.clip((v+D*.9-.2).astype(int),0,5)
for _ in range(70):
    x,y=rnd.randrange(W),int(rnd.random()**1.3*105); im[y,x]=TW+rnd.randrange(12)
for _ in range(5):
    x,y=rnd.randrange(6,W-6),rnd.randrange(6,60); k=TW+rnd.randrange(12)
    im[y,x-1:x+2]=k; im[y-1:y+2,x]=k
for cx in range(W):   # curtains: lower hem follows a wave, brightness fades upward
    for hem,ht,am,ph,gain in ((62,46,9,.4,1.0),(84,34,6,2.2,.8)):
        h0=hem+am*math.sin(cx*.05+ph)+4*math.sin(cx*.13+ph*2); hh=ht*(.75+.25*math.sin(cx*.31+ph)); 
        phase=int((cx*.42+3*math.sin(cx*.09+ph))%20)
        for y in range(int(h0-hh),int(h0)+3):
            if 0<=y:
                q=(1-(h0-y)/hh) if y<=h0 else .35*(1-(y-h0)/3); q=q*gain*(.8+.2*math.sin(cx*.9+math.sin(cx*.35)*3)); t=D[y,cx]
                if q>.22+t*.3: im[y,cx]=AU[0 if q<.42+t*.22 else 1 if q<.7+t*.2 else 2]+phase
# moon
d=np.hypot(X-28,Y-34); im[(d<15)&(d>=12)&(D<.45)]=MOON+3; im[d<12]=MOON; im[(d<12)&(np.hypot(X-24,Y-31)>11.2)]=MOON+1
for x,y,r in ((25,30,2.6),(32,37,3.2),(30,27,1.4),(23,39,1.6)): im[np.hypot(X-x,Y-y)<r]=MOON+1
im[(d<12)&(np.hypot(X-24,Y-31)>13.6)]=MOON+2
# far ridges with pines
def peak(px0,py0,sl,sr,c):
    j=np.cumsum(np.random.default_rng(px0).integers(-1,2,H))*.8
    for y in range(py0,150):
        t=y-py0; a,b=px0-t*sl-j[y]*.5,px0+t*sr+j[y]*.5; mid=px0+math.sin(t*.35)*2+t*.12
        for x in range(max(0,int(a)),min(W,int(b)+1)):
            lit=x<mid; im[y,x]=FAR+(1 if lit else 0)
            if t<9+3*math.sin(x*1.3)+2*math.sin(x*.6): im[y,x]=MOON+3 if lit else FAR+2
peak(118,70,.9,1.1,0); peak(18,76,.9,.9,0); peak(81,44,1.0,1.15,0)
for x in range(W):
    y=int(112-noise(W,1,14,1,77)[0][x]*9); im[y:190,x]=FAR+0; im[y,x]=FAR+1
for i in range(34):
    cx=rnd.randrange(W); h=rnd.randint(6,12); b0=int(112-noise(W,1,14,1,77)[0][cx]*9)+4
    for t in range(h): w=(t%4)*.5+t*.14; im[b0-h+t,max(0,int(cx-w)):int(cx+w)+1]=FAR+0
# cliff: stretched voronoi facets, lit from the upper-left moon
def facets(mask,sx,sy,seed,lo=0,hi=6,top=None):
    r=np.random.default_rng(seed); n=int(W*H/(sx*sy)); px_,py_=r.random(n)*W,r.random(n)*H; tone=r.random(n); tl=r.random(n)*.9-.45
    ds=np.abs(X[...,None]-px_)/sx+np.abs(Y[...,None]-py_)/sy+.35*np.hypot((X[...,None]-px_)/sx,(Y[...,None]-py_)/sy)
    o=np.argsort(ds,-1)[...,:2]; a=o[...,0]; d1=np.take_along_axis(ds,o,-1); edge=d1[...,1]-d1[...,0]
    rx,ry=(X-px_[a])/sx,(Y-py_[a])/sy
    v=1.9+tone[a]*1.5-ry*1.5-rx*(1.3+tl[a]); v=np.where(edge<.13,v-1.8,v); return v
def put(mask,v): im[mask]=(ROCK+np.clip(np.floor(v+D*.55-.25),0,6).astype(int))[mask]
prof=lambda s,a,sc: noise(1,H,1,sc,s)[:,0]*a+noise(1,H,1,5,s+9)[:,0]*3
LIP=100; BASE=196; CX=74
el=prof(31,16,18); er=prof(37,14,16); 
topL=LIP-6-np.maximum(0,(CX-14-X[0]))*.10+noise(W,1,9,1,3)[0]*7; topR=LIP-12-np.maximum(0,X[0]-CX-14)*.42+noise(W,1,9,1,4)[0]*8
top=np.where(X[0]<CX,topL,topR); top[(X[0]>=CX-13)&(X[0]<=CX+13)]=LIP
cl=(Y>=top)&(Y<BASE)&(X>4+el[:,None]*1.1-(Y-LIP)*.10)
put(cl,facets(cl,11,17,21)-np.clip((Y-150)/60,0,1)*.9-np.clip((X-104)/40,0,1)*1.2)
# recess behind the fall
wl=lambda y: CX-11-(y>140)*4-np.clip((y-LIP)*.03,0,3); wr=lambda y: CX+10+(y>140)*5+np.clip((y-LIP)*.03,0,3)
YY=Y.astype(float); L_,R_=wl(YY),wr(YY); rec=(X>L_-4)&(X<R_+4)&(Y>=LIP)&(Y<BASE)&cl; im[rec]=ROCK+0; im[rec&(D<.3)]=ROCK+1
# the falls: every column has its own phase, streaks stretch with depth
jit=np.cumsum(R.integers(-3,4,W)); nz=noise(W,H,3,26,5)*10; fall=np.zeros((H,W),bool)
for x in range(W):
    for y in range(LIP-2,BASE):
        wob=1.5*math.sin(y*.17)+math.sin(y*.41+1)
        if L_[y,x]+wob<=x<=R_[y,x]+wob*.7 and not (y>146 and abs(x-CX-3-math.sin(y*.2))<1.6+max(0,(y-150)*.05) and y<182):
            stretch=.62 if y<142 else .5; ph=y*stretch+jit[x]*.9+nz[y,x]; fall[y,x]=True
            e=min(x-L_[y,x]-wob,R_[y,x]+wob*.7-x)
            im[y,x]=WF+int(ph)%16 if e>1.2 or D[y,x]<.5 else MI+int(ph)%12
# ledge mid-fall, splashes
for x in range(CX-17,CX+18):
    y0=142+int(2*math.sin(x*.7)); 
    for y in range(y0-3,y0+3):
        if D[y,x]<.75-abs(y-y0)*.17: im[y,x]=MI+rnd.randrange(12)
m=np.zeros((H,W),bool)
for y in range(150,186):
    t=(y-150)/36; w=5.2*math.sin(min(1,t*1.5)*math.pi/2)*(1-.55*max(0,t-.6)/.4); c=CX+3+math.sin(y*.2)
    m[y,int(c-w):int(c+w)+1]=True
put(m,facets(m,6,9,5)*.8+.9-(X-CX-2)*.22-(Y-165)*.035); im[m&~np.roll(m,1,0)]=MOSS+2; im[m&np.roll(m&~np.roll(m,1,0),1,0)]=MOSS+1
for x in range(CX-4,CX+11):
    for y in range(182,188):
        if D[y,x]<.6: im[y,x]=MI+rnd.randrange(12)
# mossy ledge tops, hanging vines
for x in range(W):
    if CX-13<=x<=CX+13: continue
    y=int(top[x]); 
    if y>=H or not cl[min(y+2,H-1),x]: continue
    g=2+int(noise(W,1,5,1,8)[0][x]*4)
    for j in range(-1,g): im[y+j,x]=MOSS+(3 if j<0 else 2 if j<1 else 1 if j<g-1 else 0)
    if rnd.random()<.22:
        for j in range(rnd.randint(4,17)): 
            if im[y+g+j,x]<WF: im[y+g+j,x]=MOSS+(1 if j%3 else 2)
# pines on cliff top
def pine(cx,by,h,c0,c1,c2=None):
    for t in range(h):
        w=1+(t%6)*.7+t*.19
        for x in range(int(cx-w),int(cx+w)+1):
            if 0<=x<W and 0<=by-h+t<H: im[by-h+t,x]=c1 if x<cx-w*.3 and t%6>1 else c0
    im[by:by+3,max(0,cx):cx+1]=c0
for cx,h in ((97,22),(108,30),(120,26),(131,36),(141,30),(48,20),(37,15)): pine(cx,int(top[min(cx,W-1)])+2,h,MOSS,MOSS+1)
# pool, ripples radiate from the impact, moon glitter column
pool=(Y>=BASE-2)&(Y<H); dd=np.hypot((X-CX)*.62,(Y-BASE+1)*1.9); nn=noise(W,H,7,3,14)*5
im[pool]=(PO+((dd*.62+nn).astype(int)%16))[pool]
gl=(Y>BASE+4)&(np.abs(X-30-3*np.sin(Y*.8))<3+(Y-BASE)*.13)&(D<.6)&(Y%2==0); im[gl]=(RF+((Y*3+X//3+(nn*2).astype(int))%16))[gl]
for y in range(BASE-9,BASE+9):   # foam
    for x in range(CX-30,CX+31):
        q=1-math.hypot((x-CX)/30,(y-BASE)/8.5)
        if q>0 and D[y,x]<q*1.5: im[y,x]=MI+(int(math.hypot(x-CX,(y-BASE)*2)*.6)+rnd.randrange(3))%12
# banks: stones at both sides
def stone(cx,cy,rx,ry,sd):
    m=((X-cx)/rx)**2+((Y-cy)/ry)**2+.25*noise(W,H,4,4,sd)<1.12; v=2.6-(Y-cy)/ry*1.6-(X-cx)/rx*1.2+noise(W,H,5,4,sd+1)*1.2-.4; put(m,v)
    ed=m&~np.roll(m,1,0); im[ed]=MOSS+2; e2=m&np.roll(ed,1,0); im[e2]=MOSS+1
for a in ((4,196,17,9,1),(24,199,9,5,2),(140,194,20,13,3),(116,199,13,7,4),(52,207,5,2.6,5),(98,212,6,3,6)): stone(*a)
# shrine lantern on the right bank
def rect(x0,y0,x1,y1,c): im[y0:y1,x0:x1]=c
gx,gy=119,170
for r,t in ((15,.18),(10,.42),(6.5,.75)):
    m=(np.hypot(X-gx-.5,Y-gy-2)<r)&(D<t)&((im<WF)|(im>=LG)); im[m]=LW+((X+Y)%6)[m]
rect(gx-1,gy+8,gx+3,gy+20,ROCK+3); rect(gx-1,gy+8,gx,gy+20,ROCK+5); rect(gx+2,gy+8,gx+3,gy+20,ROCK+1)
rect(gx-4,gy+19,gx+6,gy+22,ROCK+3); rect(gx-4,gy+19,gx+6,gy+20,ROCK+5)
rect(gx-4,gy+6,gx+6,gy+8,ROCK+4); rect(gx-3,gy-1,gx+5,gy+6,ROCK+2); rect(gx-2,gy,gx+4,gy+6,LG); im[gy:gy+6,gx-2:gx+4]=LG+(Y+X)[gy:gy+6,gx-2:gx+4]%6
rect(gx+1,gy,gx+2,gy+6,WOOD+1); 
for j,(a,b) in enumerate(((0,2),(-2,4),(-4,6),(-6,8))): rect(gx+a,gy-5+j,gx+b,gy-4+j,ROCK+(5 if j<3 else 3))
im[gy-6,gx]=ROCK+6; im[gy-6,gx+1]=ROCK+5
for y in range(209,238,2):
    w=rnd.randint(2,5)-(y-209)//12; o=rnd.randint(-2,2)
    if w>0: im[y,gx+o-w//2:gx+o-w//2+w+1]=(LW if y>224 else LG)+(y//2)%6
# little fox watching the falls, sitting on the left stone
F="""
...............k.k..
..............kokok.
..............kooook
.............koooowk
.............kooowwk
..............ttttk.
.............kttook.
..kkk.......kooowk..
.kwwwk.....koooowk..
.kwwook...koooowwk..
..koook..koooooowk..
..kdooookkoodooowk..
...kdooookoddooowk..
....kkddkkooddooowk.
......kkkkkkkkkkkk..
""".strip('\n').split('\n')
fm=dict(k=0,o=1,d=2,w=3,t=4)
for j,r in enumerate(F):
    for i,ch in enumerate(r):
        if ch!='.': im[174+j,2+i]=FOX+fm[ch]
# foreground silhouettes with reeds + ferns, solid colour so fireflies can travel over them
fgm=np.zeros((H,W),bool); n=noise(W,1,16,1,55)[0]*12
for x in range(W): 
    e=min(x,W-1-x); fgm[int(H-9-n[x]-max(0,34-e)*.75):,x]=True
tips=[]
for k in range(74):
    side=rnd.random()<.5; e=rnd.random()**1.6*50; x0=e if side else W-1-e; h=int((40-e*.62)*rnd.uniform(.55,1.1))+6; b=rnd.uniform(-.5,1)*(1 if side else -1)
    for t in range(h):
        x=int(x0+b*(t/h)**2*h*.55); y=H-14-t+int(e*.12)
        for q in range(2 if t<h*.55 else 1):
            if 0<=x+q<W and 0<=y<H: fgm[y,x+q]=True
for x0,h in ((9,56),(17,44),(136,58),(127,42)):
    fgm[H-10-h:H-8,x0]=True; fgm[H-10-h+3:H-10-h+12,x0-1:x0+2]=True
im[fgm]=SIL+1; rim=fgm&~np.roll(fgm,1,1); im[rim&(Y<H-16)]=SIL+3
# fireflies: a path of pixels holding consecutive phases = a light that travels
for px0,py0,ax,ay,w1,ph in ((10,238,13,8,1,0),(126,236,12,9,2,9),(72,250,22,4,2,15),(30,247,11,5,1,5),(110,248,13,5,1,19)):
    last=None; k=0
    for s in range(2000):
        a=s/2000*2*math.pi; q=(int(round(px0+ax*math.sin(a))),int(round(py0+ay*math.sin(w1*a+.8))))
        if q==last: continue
        last=q; k+=1; x,y=q
        if 0<=x<W and 0<=y<H and im[y,x] in (SIL+1,SIL+3): im[y,x]=FF+(k+ph)%24
for _ in range(16):
    x,y=rnd.choice((rnd.randrange(2,34),rnd.randrange(108,142))),rnd.randrange(214,252)
    if fgm[y,x] and im[y,x]==SIL+1: im[y,x]=FF+rnd.randrange(24)
# ---- animate: rotate palette ranges only
def palette(f):
    p=[tuple(c) for c in pal]
    for c in cyc:
        s,n=c['start'],c['length']; o=f/N*n*c['turns_per_loop']
        for i in range(n):
            q=(i-o)%n; a=int(q)%n; p[s+i]=lerp(pal[s+a],pal[s+(a+1)%n],q-int(q))
    return np.array([[int(round(v)) for v in c] for c in p]+[[0,0,0]]*(256-len(p)),np.uint8)
def main(prev):
    S=4; big=np.kron(im,np.ones((S,S),np.uint8)); ims=[]
    for f in range(N): q=Image.fromarray(big,'P'); q.putpalette(palette(f).tobytes()); ims.append(q)
    p=os.path.join(OUT,'2_moonlit_falls.gif'); ims[0].save(p,save_all=True,append_images=ims[1:],duration=MS,loop=0,optimize=False)
    b=Image.fromarray(im,'P'); b.putpalette(palette(0).tobytes()); b.save(os.path.join(OUT,'2_falls_indexed.png'))
    json.dump(dict(image='2_falls_indexed.png',loop_ms=N*MS,cycles=cyc),open(os.path.join(OUT,'2_falls_cycles.json'),'w'),indent=1)
    g=Image.open(p); print(g.n_frames,len(pal),os.path.getsize(p)//1024,'KB; png',os.path.getsize(os.path.join(OUT,'2_falls_indexed.png')),'B')
    sh=[]
    for k in (0,3,16): g.seek(k); sh.append(np.array(g.convert('RGB'))[::S,::S])
    sheet(sh,prev,3,4)
main(sys.argv[1])

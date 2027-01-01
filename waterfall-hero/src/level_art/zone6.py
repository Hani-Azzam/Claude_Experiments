"""Zone 6, the lake of the moon: still water to the horizon, islands, old shrine stones, the moon blossom"""
from tools import *
FARTHER=lambda a:remap(a,{MOSS+3:MOSS+1,MOSS+2:MOSS+1,ROCK+5:ROCK+4,ROCK+3:ROCK+2})      # what stands behind the figures
def lake():
    W,H=384,93; L=stage(W,H); D=L.D; nx=pnoise(W,H,46,3,151); nn=pnoise(W,H,17,1.6,152); a=L.im
    for y in range(H):
        t=y/H; dep=26*math.log(1+t*9); d=D[y]; v=4.3-t*3.6+(nx[y]-.5)*1.1; c=SK+np.clip((v+d*.95-.3).astype(int),1,5); p=PO+(dep+nx[y]*14).astype(int)%16; c=np.where(nn[y]>.70-.05*t,p,np.where((nn[y]>.655-.05*t)&(d<.5),PO+(dep+2+nx[y]*14).astype(int)%16,c)); a[y]=c
    r=rng(153); k=pnoise(W,1,7,1,99)[0]; k2=pnoise(W,1,3.5,1,98)[0]
    for x in range(W):
        a[0,x]=MID+2 if k[x]>.3 else SK+5
    for _ in range(34): x,y=r.randrange(2,W-2),int(5+r.random()**1.5*80); a[y,x]=TW+r.randrange(12)
    up=np.full((4,W),CL,np.uint8)
    for x in range(W):
        if k2[x]>.55: up[3,x]=MID+1
        if k2[x]>.8: up[2,x]=MID+1; up[1,x]=MID
    a=np.vstack([up,a])
    for q in range(2): piece('lake_'+'ab'[q],a[:,q*192:q*192+192].copy(),0,4,w=192,note='anchor: left end of the horizon; lay a and b in turn')
def isles():
    for q,(wd,k) in enumerate(((15,3),(22,4),(9,2),(28,5))):
        L=stage(90,70); cx,hz=45,34; n=n1(90,3,q+5)
        for x in range(cx-wd,cx+wd+1):
            h=int(3.2*math.sqrt(max(0,1-((x-cx)/wd)**2))+n[x])
            for j in range(h): L.px(x,hz+3-j,MID+(1 if j==h-1 else 0)); L.px(x,hz+4+j,MID) if L.D[(hz+4+j)%8,x%8]<.6 else None
        for j in range(k):
            p=cx-wd//2+int(wd*j/max(1,k-1)); hh=9+(j*5+q*3)%8+(q==3)*3; L.pine(p,hz+2,hh,MID,MID+2,5,.8,1)
            for i in range(hh):
                if i%2: L.px(p,hz+5+i,MID); L.px(p+1,hz+5+i,MID)
        piece('lakeisle_'+'abcd'[q],L.im.copy(),cx,hz)
    for q in range(2):                                # a dark headland with pines that closes the lake to one side
        L=stage(190,80,q); n=n1(190,17,q+3); n2=n1(190,5,q+4); r=rng(q+2); hz=62; f=(lambda x:max(0,1-x/185)**.7) if q==0 else (lambda x:(x/190)**.7)
        for i in range(20): x=r.randrange(4,186); k=f(x); (k>.25) and L.pine(x,hz-int(k*17*(.6+n[x]*.6))+4,int(r.choice((11,15,19,24))*(.5+.6*k)),MID,MID+2,6,.9,1)
        for x in range(190):
            y=hz-int(max(0,f(x)*17*(.6+n[x]*.6)+n2[x]*2-1))
            for j in range(y,hz+1): L.px(x,j,MID+(2 if j==y else 1 if L.D[j,x]<.4*(1-(hz-j)/20) else 0))
            for j in range(hz+1,hz+1+int((hz-y)*.7)): (L.D[j,x]<.62) and L.px(x,j,MID)
        piece('headland_'+'lr'[q],L.im.copy(),0 if q==0 else 189,hz)
def blossom():
    L=stage(); w=L; 
    w.limb([(4772,254),(4766,226),(4776,196),(4762,164),(4766,140)],22,8,seed=181,mossy=.3,bias=.15)
    for p,a,b in (([(4770,192),(4748,172),(4722,162),(4700,164)],9,3),([(4766,164),(4740,140),(4716,128)],8,3),([(4768,176),(4788,158),(4804,152)],8,3),([(4766,146),(4780,122),(4790,110)],7,3)): w.limb(p,a,b,seed=182,mossy=.2,bias=.15)
    L2=stage(5000,320); L2.im[:,:4800]=L.im; L=L2; w=L
    w.limb([(4768,176),(4788,158),(4812,152),(4826,154)],8,2.5,seed=182,mossy=.2,bias=.15)
    for d in (-1,1): w.limb([(4772,246),(4772+d*14,251),(4772+d*27,255)],8,2,seed=183,mossy=.5)
    for a in ((4764,104,50,21,184,-.3),(4716,122,30,13,185,-.2),(4694,160,25,10,186,-.1),(4818,146,28,12,187,-.3),(4806,112,26,12,190,-.25),(4738,146,22,8,188,-.4),(4756,84,32,14,189,.1)): w.leaves(*a,blossom=PET,cl=4.2)
    for a,b,y,s in ((4670,4718,164,1),(4690,4740,126,2),(4724,4800,112,3),(4796,4842,150,4)):
        q=rng(s)
        for x in range(a,b):
            if q.random()<.22:
                for t in range(q.randint(3,16)): w.px(x,y+t,PET+2 if t%3 else PET+1)
    L.im[258:]=CL; cut('blossom',L,(4650,50,4870,262),4772,254)
    for q in range(3):
        L=stage(60,8); r=rng(q+30)
        for _ in range(13+q*4): x=int(30+r.gauss(0,13)); L.px(x,6-(r.random()<.25),PET+r.randrange(1,3)); r.random()<.3 and L.px(x+1,6,PET+2)
        piece('petals_'+'abc'[q],L.im.copy(),30,7)
MOONS=(lambda u,v:u*u+v*v<20,lambda u,v:(u*u+v*v<20)&~((u-2.6)**2+v*v<15),lambda u,v:(u*u+v*v<20)&(u<=0),lambda u,v:(u*u+v*v<20)&~((u+2.6)**2+v*v<15),lambda u,v:(u*u+v*v<20)&~(u*u+v*v<9))
def menhirs():
    """old stones with the signs of the moon. Dark and blue: they stand behind"""
    for q,(wd,h,tl) in enumerate(((22,64,-.03),(27,80,.02),(18,50,.06),(24,70,-.05),(30,44,.03))):
        W,H=wd+26,h+12; L=stage(W,H,q); X,Y=L.X+.5,L.Y+.5; u=X-W/2-(H-4-Y)*tl; v=H-4-Y; n=noise(W,H,5,7,q+211)-.5; hw=wd/2*(1-.20*(np.clip(v,0,h)/h)**1.5)+n*3.2; tp=h-3*((u/(wd/2))**2)*2-(u*tl*40)*.2+n*3; m=(np.abs(u)<hw)&(v<tp)&(v>0)
        if q==4: m&=v<h-np.abs(u+4)*.9-4*(u>3)
        L.rockmass(m,0,0,15,26,q+215,-.85,light=1.15,deep=.004,hi=4,mix=False,crack=.7); im=L.im; c=(W/2+(h*.62)*tl,H-4-h*.62)
        if q<4 or True:
            s=MOONS[q]((X-c[0])/(.95),(Y-c[1])/(.95)); ring=(np.abs(np.hypot(X-c[0],Y-c[1])-7.6)<.6)&(L.D<.75); im[m&ring]=ROCK+3; im[m&s]=ROCK+4; e=m&s&~np.roll(s,1,0); im[e]=ROCK+5; im[m&np.roll(s,-1,0)&~s&(Y>c[1]-9)]=ROCK
            for k in range(3): 
                yy=int(c[1]+14+k*6); x0=int(c[0]-4+(k%2)*2)
                for x in range(x0,x0+8-k*2): (0<=yy<H and m[yy,x] and x%4!=3) and im.__setitem__((yy,x),ROCK+3)
        t=[int(np.flatnonzero(m[:,x])[0]) if m[:,x].any() and np.flatnonzero(m[:,x])[0]<H-h*.72 else None for x in range(W)]; L.moss(0,t,0,.3,(4,18),.12,q+6,3); r=rng(q)
        for x in range(W):
            if m[H-5,x] and r.random()<.6:
                for j in range(r.randint(2,6)): L.px(x,H-4-j,MOSS+(0 if j<3 else 1))
        L.im[:]=FARTHER(L.im); L.im[H-3:]=CL; piece('menhir_'+'abcde'[q],L.im.copy(),W//2,H-4)
def walls():
    from zone2 import masonry
    for q in range(2):
        W,H=128,78; L=stage(W,H,q+4); X,Y=L.X,L.Y; n=n1(W,9,q+221); tp=np.interp(np.arange(W),((0,22,40,66,90,108,127),(0,18,44,60,92,112,127))[q],((70,52,30,22,26,52,74),(60,24,18,38,30,58,74))[q])+np.round((n1(W,13,q+222)-.5)*3)*4; tp=(np.round(tp/8)*8+n*2).astype(int); m=(Y>=tp[None])&(Y<H-4)
        if q==0: m&=~(((X-64)/11.)**2+((Y-60)/22.)**2<1)&~((np.abs(X-64)<11)&(Y>60))                    # a small empty door
        masonry(L,m,q+231,15,8,bias=-1.0); L.im[:]=np.where(L.im==ROCK+5,ROCK+3,np.where(L.im==ROCK+4,ROCK+3,L.im)); L.moss(0,[int(t) if t<H-8 else None for t in tp],0,.3,(4,20),.15,q+9,3)
        f=(L.im!=CL)&(L.D<np.clip((Y-H+26)/40,0,1)); L.im[f]=ROCK; L.im[:]=FARTHER(L.im); piece('shrine_wall_'+'ab'[q],L.im.copy(),W//2,H-5)
def arch():
    """the broken round arch of the shrine by the falls"""
    from zone2 import masonry
    W,H=150,122; L=stage(W,H,6); X,Y=L.X+.5,L.Y+.5; cx,cy=75,64; d=np.hypot(X-cx,Y-cy); an=np.degrees(np.arctan2(cy-Y,X-cx)); n=noise(W,H,6,6,281)-.5; m=(d<56+n*3)&(d>38+n*2)&(Y<cy+1)&~((an>28+n*16)&(an<66+n*16)); m|=(np.abs(X-cx)>37)&(np.abs(X-cx)<57)&(Y>=cy)&(Y<H-4)
    masonry(L,m,282,14,9,bias=-1.05); seg=m&(Y<cy); t=an%15; v=2.0-(d-47)/9*.0-(X-cx)/60*.6+(noise(W,H,3,3,283)-.5)*1.6+((an//15).astype(int)*7%5)*.16-.5; v=np.where((t<1.3)|(t>14),-.3,v); v=np.where((d>54)|(d<39.5),v-.5,v); L.shade(seg,v-.35,0,0,ROCK,0,4)
    e=m&~np.roll(m,1,1)&(L.D<.7); L.im[e&(L.im<ROCK+3)]=ROCK+3; L.im[L.im==ROCK+5]=ROCK+3
    for x0 in (cx-60,cx+34): L.rect(x0,H-13,x0+26,H-4,ROCK+1); L.rect(x0,H-13,x0+26,H-12,ROCK+3); L.rect(x0,cy-1,x0+26,cy+4,ROCK+1); L.rect(x0,cy-1,x0+26,cy,ROCK+3)
    t=[int(np.flatnonzero(L.im[:,x]!=CL)[0]) if (L.im[:,x]!=CL).any() else None for x in range(W)]; L.moss(0,t,0,.34,(4,24),.16,12,3); f=(L.im!=CL)&(Y>H-30)&(L.D<(Y-H+30)/44); L.im[f]=ROCK; L.im[:]=FARTHER(L.im); piece('shrine_arch',L.im.copy(),cx,H-5)
def dais():
    """three old steps with worn edges, and the flat round stone the gate stands on"""
    from zone2 import masonry
    W,H=196,56; L=stage(W,H,9); c=W//2; top=[None]*W; m=np.zeros((H,W),bool)
    for hw,y in ((86,30),(70,22),(54,14)):
        m[y:,c-hw:c+hw]=True
        for x in range(c-hw,c+hw): top[x]=y
    for x in (c-86,c+85,c-70,c+69,c-54,c+53): m[top[x],x]=False; top[x]+=1
    masonry(L,m,241,19,8,bias=-.05); im=L.im
    for x in range(W):
        if top[x] is not None: im[top[x],x]=ROCK+(5 if L.D[3,x]<.5 else 4); im[top[x]+1,x]=ROCK+3; im[top[x]+7,x]=ROCK if m[top[x]+7,x] else CL
    r=rng(3)
    for k in range(5): x=c-44+k*22; s=MOONS[k](L.X+.5-x,(L.Y+.5-24.5)); im[s&m]=ROCK+4; im[np.roll(s,-1,0)&~s&m]=ROCK          # the five moons on the front
    t2=[(t if t is not None and noise_at(x*2,7,9)>.56 else None) for x,t in enumerate(top)]; L.moss(0,t2,1,.3,(3,12),.3,11,3,flowers=.06); im[46:]=CL
    piece('dais',im.copy(),c,38,w=172,col=[-86,-8,86,0],top=[None if t is None else t-38 for t in top],note='steps of 8: the anchor line is the ground, the gate stands 24 higher')
def draw(): lake(); isles(); blossom(); menhirs(); walls(); arch(); dais()

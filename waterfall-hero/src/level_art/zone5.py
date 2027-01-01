"""Zone 5, the great falls: a wall of falling water with ledges, rock ribs between the sheets, pillars that rise out of the mist"""
from tools import *
from zone2 import needle
def wet():
    for q in range(2):
        a=np.full((128,96),CL,np.uint8); v=K.rock(96,64,192,q+171,-1.55,.62); m=np.ones((128,96),bool); K.put(a,m,v,hi=4); piece('wet_'+'ab'[q],a,0,0,w=96)
def sheets():
    """falling water, 236 high. Rows 0 to 7 are the crest where the river tips over: stones and white water"""
    for q,(wd,st,br,tooth,sd) in enumerate(((96,.34,-.02,(58,112,42),100),(80,.38,.05,None,101),(64,.30,.02,(27,84,36),103))):
        H=236; L=stage(wd+30,H+10,q); o=12; n=noise(60,H+10,30,60,90+q)-.5; ed=lambda k:np.array([7*n[min(H+9,int(y)),k] for y in range(H+10)]); lip=5+np.round(3*n1(wd+30,11,q+61)).astype(int); el,er=ed(6),ed(44)
        clip=L.Y>=lip[None]+1; tm=np.zeros_like(clip)
        if tooth:
            tx,ty,th=tooth; tx+=o
            for y in range(ty,ty+th): t=(y-ty)/th; k=7.5*math.sin(min(1,t*1.5)*math.pi/2)*(1-.55*max(0,t-.6)/.4); c=tx+math.sin(y*.2); tm[y,int(c-k):int(c+k)+1]=True
            clip&=~tm
        L.sheet(lambda y:o+2-(y-6)*.012+el[int(y)]*.6,lambda y:o+wd-3+(y-6)*.012+er[int(y)]*.6,4,H,st,sd,clip,br)
        if tooth:
            L.rockmass(tm,0,0,6,9,5,.2,light=1.2,deep=0,mix=False); e=tm&~np.roll(tm,1,0); L.im[e]=MOSS+2; L.im[tm&np.roll(e,1,0)]=MOSS+1; L.splashline(tx-10,tx+11,ty+th+1,3,.7)
        for x in range(o+2,o+wd-2):
            y=int(lip[x])
            for k in range(-1,4):
                if L.D[(y+k)%8,x]<.8-k*.17: L.px(x,y+k,WF+(x//3+k)%16 if k>0 else MI+(x//4)%12)
        r=rng(q+7)
        for k in range(2+(q==0)): x=o+12+int((wd-22)*(k+.3+.4*r.random())/(2+(q==0))); L.boulder(x,int(lip[x])-1,r.uniform(4,7),r.uniform(2.6,4),x+q,2,-.3)
        for k in range(2): L.splashline(o+6+(k*7)%16,o+wd-6-(k*11)%18,78+k*66+q*13,3,.5)
        cut('gf_sheet_'+'abc'[q],L,(o-4,0,o+wd+4,H),o-4,0,note=f'LV.falls art: x1 = x0 + {wd+8}; y0 = crest - 6')
    L=stage(40,236); c=noise(40,236,2.4,50,132)>.34; L.sheet(lambda y:8,lambda y:30,2,234,.44,134,np.ones((236,40),bool),.34,(1,4)); cut('gf_torrent',L,(5,0,35,234),5,0,note='LV.falls art, 30 wide: the heavy bright threads, lay it over a sheet')
def ribs():
    for q in range(3):
        H=(190,150,210)[q]; wd=(22,16,28)[q]; L=stage(70,H+50,q); X,Y=L.X,L.Y; c=35; n=noise(70,H+50,6,12,q+181); hw=wd/2*(1-.25*np.sin(np.clip((Y-44)/H,0,1)*3))+(n-.5)*9; m=(np.abs(X-c-2*np.sin(Y*.04+q))<hw)&(Y>=44+np.round(n1(70,6,q)[X]*5))
        L.rockmass(m,0,0,9,16,q+185,-.75,light=1.3,deep=0,hi=4); o=dil(m,2)&~m&(Y>52)&(L.D<.75); L.im[o]=ROCK; t=[int(np.flatnonzero(m[:,x])[0]) if m[:,x].any() and np.flatnonzero(m[:,x])[0]<56 else None for x in range(70)]; L.moss(0,t,1,.45,(5,26),.2,q+5,4)
        r=rng(q+3)
        for k in range(3): x=c-6+r.randint(-3,3); y=90+k*40+r.randint(-8,8); L.moss(x,[y+int(1.5*math.sin(z*.6)) for z in range(12)],0,.5,(4,15),0,q*5+k,2)
        fade=(Y>H+20)&(L.D<(Y-H-20)/32); L.im[fade&(L.im!=CL)]=WD+((X*3+Y)%16)[fade&(L.im!=CL)]; piece('gf_rib_'+'abc'[q],L.im.copy(),c,46,note='anchor: upper middle; trees: bgpine_a')
def foggy(L,m,y0,k=40):
    """the foot of a rock goes under in the mist"""
    f=np.clip((L.Y-y0)/k,0,1)**1.2; a=(L.im!=CL)&(L.D<f); b=(L.im!=CL)&(L.D<f-.35); L.im[a]=SK+4; X,Y=L.X,L.Y; q=MI+((noise(L.w,L.h,24,9,87)*17+Y*.45+L.D*2.2).astype(int)%12); L.im[b]=q[b]
def shelves():
    for q,(wd,H,w_,ln) in enumerate(((58,180,.58,.6),(50,180,.62,-.5),(70,180,.55,.3))):
        L=stage(4800,320); x0=3400; y=120; t=[y+(0 if 3<i<wd-4 else 1 if i not in(0,1,wd-1,wd-2) else 2) for i in range(wd)]; s=dict(x0=x0,x1=x0+wd,y=y,top=t); keep=Z.fogi; Z._FOG=None; Z.W,Z.H=4800,320; Z.shelf(s,110+q,waist=w_,lean=ln); a=L.im[y-12:,x0-16:x0+wd+16].copy()
        hh,ww=a.shape; yy,xx=np.mgrid[:hh,:ww]; e=np.minimum(xx,ww-1-xx)/18.; fog=((a>=MI)&(a<MI+12)|(a==SK+4))&(yy>130); a[fog&(B8[yy%8,xx%8]>e+.05)]=CL      # its mist runs out softly to the sides
        piece('gf_shelf_'+'abc'[q],a,16+wd//2,12,w=wd,col=[-wd//2,0,wd//2,40],top=[None]*16+[i-y for i in t]+[None]*16,note='200 high, the last 58 rows are mist')
    L=stage(4800,320); a,b=3630,3800; P0,P1,PY=3660,3764,100; m=np.zeros((320,b-a),bool); n=noise(b-a,320,8,14,120,a); top=[PY+(0 if 5<i<98 else 1 if 2<i<101 else 3) for i in range(104)]
    for y in range(PY,320):
        tt=(y-PY)/220; lo=P0-tt*12-(n[y]-.5)*8*min(1,tt*9); hi=P1+tt*16+(n[y]-.5)*9*min(1,tt*9); X=np.arange(a,b); m[y]=(X>=lo)&(X<hi)
    for i,tp in enumerate(top): m[:tp,P0-a+i]=False
    sh=dil(m,3)&~m&(L.Y[:,a:b]>112); W_=L.im[:,a:b]; W_[sh&(L.D[:,a:b]<.75)]=ROCK; L.rockmass(m,a,0,16,24,121,-.1,light=1.5,deep=.006); L.moss(P0,top,1,.35,(5,26),.25,122,4,flowers=.05)
    for y,xa,xb in ((154,3664,3692),(198,3716,3752),(232,3668,3700)): L.moss(xa,[y+int(2*math.sin(x*.4)) for x in range(xa,xb)],0,.4,(4,16),.1,y,2)
    W2=L.im[:,a:b]; f=(L.Y[:,a:b]-276)/38.; d=L.D[:,a:b]; k=(W2!=CL)&(d<np.clip(f,0,2)**1.2); W2[k]=SK+4; k2=k&(d<f-.3); fog=MI+((noise(170,320,24,9,87)*17+np.mgrid[:320,:170][0]*.45+d*2.2).astype(int)%12); W2[k2]=fog[k2]
    cut('pinnacle',L,(a,86,b,320),3712,PY,w=104,col=[-52,0,52,200],top=[None]*(P0-a)+[t-PY for t in top]+[None]*(b-P1))
def ledges():
    """steps in the wall of water: one can stand on them, the water breaks over the stone"""
    for q,wd in enumerate((52,38,64)):
        L=stage(wd+40,60,q); c=(wd+40)//2; n=n1(wd+40,5,q+41); m=np.zeros((60,wd+40),bool); a=c-wd//2
        for i in range(wd): d=min(i,wd-1-i); m[14:14+int(4+15*(1-math.exp(-d/6.))*(.55+n[a+i]*.7)),a+i]=True
        L.rockmass(m,0,0,9,9,q+71,.1,light=1.3,deep=0,mix=False); o=dil(m,2)&~m&(L.Y>16); L.im[o&(L.D<.8)]=ROCK; t=[14+(0 if 1<i<wd-2 else 1) for i in range(wd)]; L.moss(a,t,1,.3,(3,14),.15,q+7,3)
        r=rng(q+5)
        th=n1(wd+40,3.2,q+9)
        for x in range(a-3,a+wd+3):                    # threads of water run over the edge, spray behind it
            if th[x]>.66:
                l=int(20+22*(th[x]-.66)/.34)+r.randint(-3,5)
                for y in range(14,14+l):
                    if L.D[y%8,x%8]<1.25-(y-14)/l*.9: L.px(x,y,(WF if th[x]>.80 else WD)+(int(y*.42)+x*3)%16)
            for k in range(1,6):
                if L.D[(14-k)%8,x%8]<.34-k*.06: L.px(x,13-k,MI+(x*7+k)%12)
        piece('gf_ledge_'+'abc'[q],L.im.copy(),c,14,w=wd,col=[-wd//2,0,wd//2,5],top=[None]*a+[i-14 for i in t]+[None]*(wd+40-a-wd))
def mist():
    for q in range(2):
        W,H=192,78; L=stage(W,H); D=L.D; X,Y=L.X,L.Y; fog=pnoise(W,H,24,9,87+q)*.7+pnoise(W,H,9,5,88+q)*.3; qn=pnoise(W,1,26,1,85+q)[0]*.5+pnoise(W,1,9,1,86+q)[0]*.25; k=np.clip((Y-4)/70,0,1)**1.4; v=k*.95+(qn[None]-.4)*.8*np.clip(Y/30,0,1)+.10*np.sin(X/192*2*math.pi*2+Y*.13)*k; i=((fog*17+Y*.45+D*2.2+(X*31+Y*17)%5*.35).astype(int))%12; a=L.im
        m=D<v; a[m]=SK+4; m=D<v-.2; a[m]=(WD+i)[m]; m=D<v-.42; a[m]=(MI+i)[m]; piece('gf_mist_'+'ab'[q],a.copy(),0,H,w=192,note='anchor: left, lower edge; repeats after 192')
    L=stage(70,34); D=L.D; q=1-np.hypot((L.X-35)/34,(L.Y-22)/13.); n=noise(70,34,7,5,9); m=(D<q*1.1+(n-.5)*.7)&(q>0); i=((n*17+L.Y*.5).astype(int))%12; L.im[m]=(WD+i)[m]; m2=m&(D<q*.8); L.im[m2]=(MI+i)[m2]; piece('gf_spray',L.im.copy(),35,24)
def small_pine():
    L=stage(110,110); o=-3630; P=lambda *p:[(x+o,y-20) for x,y in p]
    L.limb(P((3680,112),(3676,92),(3684,76),(3680,62)),8,3,seed=123,mossy=.3); L.limb(P((3681,84),(3668,78),(3658,79)),4,1.5,seed=124); L.limb(P((3682,80),(3694,76),(3702,77)),3.5,1.5,seed=125)
    for d in (-1,1): L.limb(P((3680,106),(3680+d*7,110),(3680+d*14,112)),4,1.5,seed=126,mossy=.5)
    for q in ((3684,58,21,9,125),(3660,76,15,6,126),(3703,75,13,5,127),(3676,50,14,7,128)): L.leaves(q[0]+o,q[1]-20,*q[2:])
    L.im[93:]=CL; piece('cloudpine_s',L.im.copy(),50,91)
def distant():
    """the falls far off: dark rock, thin veils of slow deep water, haze at the foot; two halves that repeat"""
    W,H=384,150; L=stage(W,H); D=L.D; X,Y=L.X,L.Y; a=L.im; top=(20+pnoise(W,1,48,1,5)[0]*26+pnoise(W,1,9,1,6)[0]*6).astype(int); m=Y>=top[None]; n=pnoise(W,H,10,17,7)
    a[m]=np.where(D[m]<np.clip(n[m]*1.5-.55,0,.8),MID+1,MID); k=pnoise(W,1,15,1,8)[0]*.6+pnoise(W,1,4,1,9)[0]*.4; w_=(k>.47)[None]&m; ph=(Y*.42+pnoise(W,1,2.2,1,10)[0][None]*26+pnoise(W,H,5,40,11)*6).astype(int)%16; d=D<.30+np.clip((k[None]-.47)*3.4,0,.55); a[w_&d]=(WD+ph)[w_&d]; lip=m&(Y<=top[None]+1); a[lip]=MID+2; a[lip&w_&(D<.7)]=WD+(X//3%16)[lip&w_&(D<.7)]
    f=np.clip((Y-H+66)/62.,0,1)**1.3; a[m&(D<f*1.05)]=SK+3; a[m&(D<f-.45)]=SK+4; r=rng(4)
    for x in range(6,W-6):
        if k[x]<.44 and r.random()<.16: L.pine(x,int(top[x])+2,r.choice((8,11,14,18)),MID,MID+2,5,.8,1)
    for q in range(2): piece('gf_far_'+'ab'[q],a[:,q*192:q*192+192].copy(),0,H,w=192,note='anchor: left, lower edge; a and b in turn')
def draw(): distant(); wet(); sheets(); ribs(); shelves(); ledges(); mist(); small_pine(); needle('pier_d',54,150,88,-.2)

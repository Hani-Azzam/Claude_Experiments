"""Zone 4, the pines: trunks as wide as a house, the roof of needles, a ladder of branches"""
from tools import *
def giants():
    for nm,wd,sd,bias,lean,ramp in (('giant_a',38,1,-.18,.4,BARK),('giant_b',42,2,-.1,-.3,BARK),('giant_c',34,6,-.2,-.5,BARK)):
        L=stage(); cx=2447; Z.giant(cx,wd,0,290,sd,bias,lean)
        for s_ in (-1,1):
            for k in range(2): L.limb([(cx+s_*wd*.38,262+k*6),(cx+s_*wd*(.62+k*.12),274+k*3),(cx+s_*wd*(.95+k*.35),281+k*2)],8-k*2,2,seed=cx+k+sd,mossy=.5)
        L.im[286:]=CL; cut(nm,L,(cx-70,0,cx+70,290),cx,282,w=wd)
    L=stage(); cx=2791; Z.giant(cx,92,0,292,4,.0,0); w=L
    for s_ in (-1,1):
        for k in range(3): L.limb([(cx+s_*92*.38,258+k*7),(cx+s_*92*(.60+k*.10),273+k*3),(cx+s_*92*(.84+k*.22),281+k*2)],10-k*2,2,seed=cx+k,mossy=.5)
    cy=168; X=L.X[:,2740:2844]; Q=L.Y[:,2740:2844]; u=(X-2791)/27.; m=(Q<cy)&(Q>cy-36*np.sqrt(np.clip(1-u*u,0,1)))&(np.abs(u)<1); ed=dil(m,3)&~m&(Q<cy); W_=L.im[:,2740:2844]; D=L.D[:,2740:2844]; W_[ed]=np.where((X+Q)[ed]%5<3,BARK+3,BARK+2); W_[m]=np.where(D[m]<.35,BARK,SIL+1)
    g=m&(D<.55*(1-np.hypot(X-2791,(Q-cy+6)*1.2)/30)); W_[g]=LW+((X+Q)%6)[g]                 # somebody left a light in there
    X=L.X[:,2760:2820]; Q=L.Y[:,2760:2820]; m=((X-2789)/12.)**2+((Q-96)/15.)**2<1; ed=dil(m,2)&~m; W_=L.im[:,2760:2820]; W_[ed]=BARK+3; W_[m]=SIL+1; W_[m&(Q>103)&(L.D[:,2760:2820]<.6)]=BARK
    L.im[287:]=CL; cut('giant_hollow',L,(2690,0,2892,292),cx,283,w=92,note='floor of the hollow: 115 above the foot, 54 wide; put a platform there')
def rungs():
    """branches that grow out of the side of a trunk: the steps of a ladder"""
    for s_,nm in ((-1,'rung_l'),(1,'rung_r')):
        for q,ln in enumerate((28,24)):
            L=stage(80,50,q); c=40; x=lambda t:c+s_*t; L.limb([(x(-4),20),(x(ln*.4),15),(x(ln*.8),13),(x(ln+2),12)],7,2.6,seed=q+5,mossy=.55); L.leaves(x(ln*.86),16,10,5,q+21,-.5); L.leaves(x(ln*.45),20,8,4,q+22,-.9)
            t=[12]*(ln-1); x0=c if s_>0 else c-ln+1; L.moss(x0,t,1,.3,(3,11),.15,q+8,3)
            piece(f'{nm}_{"ab"[q]}',L.im.copy(),c,12,w=ln,col=[0,0,ln,4] if s_>0 else [-ln,0,0,4])
def sideboughs():
    for s_,nm in ((-1,'sidebough_l'),(1,'sidebough_r')):
        for q,(rx,h) in enumerate(((20,0),(15,5))):
            L=stage(110,70); c=55; x=c+s_*(rx+5); L.limb([(c-s_*4,26+h),(x,22),(x+s_*rx*.7,23)],5,1.5,seed=q+3); L.leaves(x+s_*3,20,rx,7,q*7+s_+40,-.5); L.strands(x-rx*.7,x+rx*.7,22,4,15,q+s_+9,.35); piece(f'{nm}_{"ab"[q]}',L.im.copy(),c,26)
def canopy():
    """the roof. Dark mass first, then lit boughs with gaps of sky; every piece runs out to both sides, so they overlap in any order"""
    for q,A in enumerate((((40,6,46,24,-.7),(92,14,42,20,-.8),(140,6,46,18,-.9),(118,24,24,10,-.6)),((36,10,38,18,-.9),(78,4,44,26,-.7),(128,16,48,22,-.65),(168,6,30,14,-1.)),((34,4,36,14,-1.),(76,10,40,15,-.85),(120,4,40,16,-.9),(160,12,30,16,-.8)))):
        L=stage(270,90); o=30; L.leaves(60+o,-6,60,26,q+300,-2.6,cl=8); L.leaves(140+o,-8,62,28,q+310,-2.6,cl=8)
        for i,(x,y,rx,ry_,b) in enumerate(A): x+=o; L.leaves(x,y,rx,ry_,140+i+q*9,b); L.strands(x-rx*.8,x+rx*.8,lambda z:y+int(ry_*.25),5,26,i+q*5,.22)
        L.im[:2][L.im[:2]==CL]=CL; cut('canopy_'+'abc'[q],L,(0,0,270,90),o,0,w=180)
    for q in range(2):
        L=stage(270,70); o=30
        for i,(x,y,rx,ry_) in enumerate(((50,-6,56,26),(112,0,54,24+q*5),(170,-6,54,26))): L.leaves(x+o,y,rx,ry_,q*7+i+320,-2.4,cl=8)
        L.im[:]=remap(L.im,{MOSS:MID+1,MOSS+1:MID+2,SIL+2:MID}); piece('canopy_back_'+'ab'[q],L.im.copy(),o,0,w=190)
def midtrunks():
    for q,wd in enumerate((13,8,16,10)):
        L=stage(70,300,q); cx=35; r=rng(q+41); im=L.im; D=L.D
        for y in range(0,296):
            c=cx+2*math.sin(y*.02+q*2); hw=wd/2*(1+.1*math.sin(y*.05+q))+max(0,y-262)**1.5*.02
            for x in range(int(c-hw),int(c+hw)+1): im[y,x]=MID+(2 if x<c-hw*.55 and D[y,x]<.75 else 1 if x<c+hw*.1 and D[y,x]<.6 else 0)
        for y in range(22+q*9,190,31):
            s_=1 if (y+q)%2 else -1
            for t in range(r.randint(10,22)): L.px(cx+s_*(wd/2+t),y-t*.35+t*t*.012,MID+1); L.px(cx+s_*(wd/2+t),y+1-t*.35+t*t*.012,MID)
        piece('midtrunk_'+'abcd'[q],im.copy(),cx,290)
def under():
    for q in range(2):
        L=stage(120,50,q+3); n=n1(96,23,q+42)*K.win(96,20); r=rng(q+17); im=L.im
        for x in range(96):
            y=int(38-7-n[x]*13)
            for j in range(y,40): im[j,x]=MID+(1 if j<y+2 else 0)
        for i in range(11): x=r.randrange(9,88); L.fern(x,38,5,r.randint(9,16),MID+1,MID+2,i+q*20)
        cut('under_'+'ab'[q],L,(0,0,96,40),0,39,w=96)
    for q,(wd,k,H) in enumerate(((34,.30,224),(24,.26,200))):
        L=stage(150,H); h0=Z.H,Z.W; Z.H,Z.W=H,150; Z.beam(24,0,H,wd,.32,k,(FAR+1,FAR+2)); Z.H,Z.W=h0; f=L.Y>H-60; L.im[f&(L.D>(H-L.Y)/60)]=CL; piece('haze_'+'ab'[q],L.im.copy(),24,0)
def draw(): giants(); rungs(); sideboughs(); canopy(); midtrunks(); under()

"""For every zone: more sorts of ground, bands of rock in the depth, black shapes at the rim of the picture"""
from tools import *
def grounds():
    wob=lambda s,k=3.4:np.round((n1(96,7,s)-.5)*k*K.win(96,12)); x=np.arange(96)
    K.ground('ground_top_g',96,wob(21,5),61,vines=.16); K.ground('ground_top_h',96,wob(22),62,vines=.3,thick=6,grass=.3)
    K.ground('ground_top_i',96,wob(23),63,vines=.16,roots=7,grass=.3); K.ground('ground_top_j',96,-np.round(2.6*np.sin(np.clip((x-20)/50,0,1)*math.pi)**2),64,vines=.12,roots=9,flowers=.03)
    for q,nm in enumerate('gh'):                      # one or two really big stones show in the front
        a=S['ground_top_'+nm]['frames'][0]; H,W=a.shape; up=S['ground_top_'+nm]['ay']
        for cx,cy,rx,ry_,sd in (((48,24,23,15,301),) if q==0 else ((31,22,15,12,302),(66,26,17,13,303))):
            Y,X=np.mgrid[:H,:W]; n=noise(W,H,7,7,sd)-.5; m=((X-cx)/(rx+7.))**2+((Y-up-cy)/(ry_+5.))**2+n*.5<1; v=K.paint_facet(0,0,W,H,19,15,sd,.0,1.8)-(Y-up-20)/40*.7; green=(a>=16)&(a<20); ok=(Y>up+4)&~green&(a!=CL); o=dil(m,1)&~m&ok; a[o]=ROCK; t=np.full_like(a,CL); K.put(t,m,v-.1,hi=5); a[m&ok]=t[m&ok]
    for q,nm in enumerate('kl'):                      # old paving of the shrine: laid slabs, grass in the joints
        pf=np.zeros(96); K.ground('ground_top_'+nm,96,pf,65+q,vines=.0,grass=.05,flowers=0.); s=S['ground_top_'+nm]; a=s['frames'][0]; up=s['ay']; r=rng(q+5); x0=0
        while x0<96:
            b=min(96-x0,r.choice((12,16,20,24))); b=96-x0 if 96-x0-b<9 else b; d=r.choice((8,9,11)); e=r.choice((0,0,1)) if 0<x0<80 else 0; t=r.random()*.8-.3
            for i in range(b):
                for j in range(-3,d+2):
                    y=up+j; 
                    if j<e: a[y,x0+i]=CL; continue
                    v=3.1+t-(j-e)/d*1.5-(i/b-.5)*.9+(noise_at(x0+i,j*2,q+3)-.5)*1.1; v=5.2 if j==e and i<b-1 else v
                    if i==b-1 or j>=d: v=0
                    a[y,x0+i]=ROCK+int(np.clip(math.floor(v+B8[y%8,(x0+i)%8]*.6-.25),0,5))
            if r.random()<.8:
                for k in range(r.randint(1,3)):
                    h=r.randint(1,4)
                    for j in range(h): a[up-j,min(95,x0+b-1+k%2)]=MOSS+(2 if j<h-1 else 3)
                for j in range(r.randint(3,12)): a[up+j,x0+b-1]=MOSS+(1 if j%3 else 2)
            x0+=b
        s['top']=[0]*96
    for q,nm in enumerate('mn'):                      # wet stones by the falls: dark moss, threads of water, drops
        K.ground('ground_top_'+nm,96,wob(31+q),71+q,vines=.1,thick=3,grass=.08); s=S['ground_top_'+nm]; a=s['frames'][0]; up=s['ay']; r=rng(q+15)
        for _ in range(5):
            x=r.randint(8,88); 
            for j in range(r.randint(16,44)):
                x+=r.choice((0,0,0,1,-1)); y=up+2+j
                if 4<x<92 and y<a.shape[0] and j%7!=6: a[y,x]=(WD if j%5 else MI)+(int(j*.8)+x)%(16 if j%5 else 12)
        for x in range(4,92):
            if n1(96,6,q+33)[x]>.56 and r.random()<.55: a[up+(r.random()<.3),x]=MI+(x//2)%12
def rims():
    """black shapes at the edge of the picture, in front of everything. They stay above the heads or below the feet"""
    for q,(W,H) in enumerate(((64,58),(46,40))):
        L=stage(W+10,H+4,q); m=np.zeros((H+4,W+10),bool); r=rng(q+3)
        for cx,wd,l in (((18,17,46),(33,12,27),(47,15,56),(58,8,18)) if q==0 else ((14,13,38),(27,9,20),(39,11,30))):
            for t in range(l): k=wd/2*(1-t/l)**.8+(noise_at(cx*3,t*2,7)-.5)*2.6*(1-t/l); m[t,int(cx-k):int(cx+k)+1]=True
        m[:4,4:W]=True; L.im[m]=SIL+1; e=m&~np.roll(m,1,1); L.im[e]=SIL+3; piece('near_tooth_'+'ab'[q],L.im.copy(),W//2,0)
    for q in range(3):
        L=stage(190,70); 
        for a in ((70,0,54,16,-3.2),(112,12,32,10,-3.2),(44,10,26,8,-3.3)) if q==0 else ((96,2,60,17,-3.2),(54,13,34,10,-3.2)) if q==1 else ((80,-2,64,13,-3.2),): L.leaves(*a[:4],q*9+a[0],a[4])
        L.strands(40,140,8,5,24,q+4,.16,SIL); L.im[:]=np.where((L.im!=CL)&((L.im<SIL)|(L.im>SIL+3)),SIL+1,L.im); piece('near_bough_'+'abc'[q],L.im.copy(),90,0)
    for q in range(3):
        L=stage(90,50); r=rng(q+8)
        for k in range(5+q*2): L.fern(45+r.randint(-26,26),46,5,r.randint(12,24),SIL+1,SIL+2,k+q*10)
        L.im[44:48,8:82]=np.where(L.D[44:48,8:82]<.8,SIL+1,L.im[44:48,8:82]); piece('near_frond_'+'abc'[q],L.im.copy(),45,46,note='anchor: lower middle; keep its top below the feet of the figures')
def strata():
    """rock for the depth of high ground walls: a slanting band of large and of small stones, a seam of roots, a dark hole. They break up the even pattern of the fills"""
    for q,(w,h,sx,sy,b) in enumerate(((120,46,22,15,-.55),(104,40,6,6,-.9),(132,54,18,26,-.7),(90,60,26,20,-.6))):
        L=stage(w,h,q); X,Y=L.X,L.Y; u=(X-w/2)/(w/2); v=(Y-h/2-(X-w/2)*(.10,-.12,.0,.06)[q])/(h/2*.72); m=u*u+v*v+.55*(noise(w,h,13,10,q+251)-.5)<.78; f=L.facet(0,w,0,h,sx,sy,q+255,.1,1.8); L.shade(m,f+b-v*.3,0,0,ROCK,0,5); o=dil(m,1)&~m; L.im[o]=ROCK; piece('strata_'+'abcd'[q],L.im.copy(),w//2,h//2)
    for q in range(2):
        L=stage(70,44,q); X,Y=L.X,L.Y; m=((X-35)/26.)**2+((Y-22)/13.)**2+.5*(noise(70,44,7,6,q+261)-.5)<1; L.im[m]=ROCK; L.im[m&(L.D<.30)]=SIL+1; e=m&~np.roll(m,-1,0); L.im[e]=ROCK+3; L.im[np.roll(e,-1,0)&m&(L.D<.6)]=ROCK+2; t=[int(np.flatnonzero(m[:,x])[0]) if m[:,x].any() else None for x in range(70)]; L.moss(0,t,0,.45,(4,16),0,q+4,2); piece('hollow_'+'ab'[q],L.im.copy(),35,22)
def feet():
    """stones at the foot of a bank, standing in the water: they hide where the ground ends and the river flows on in front of it"""
    for q in range(4):
        L=stage(130,44,q); r=rng(q+50); x=6; A=[]
        while x<100: rx=r.uniform(6,15); A.append((x+rx*.7,20+r.uniform(-4,6),rx,rx*r.uniform(.42,.6))); x+=rx*1.15+r.randint(-2,6)
        for i,(x,y,rx,ry_) in enumerate(sorted(A,key=lambda a:a[1])): L.boulder(x+10,y,rx,ry_,q*20+i,2,-.35); L.ring(x+10,y+ry_*.55,rx*1.05,ry_*.55)
        piece('foot_'+'abcd'[q],L.im.copy(),10,20,w=96,note='anchor: left, the lower edge of the ground; one every 96')
def draw(): feet(); grounds(); rims(); strata()

"""Zone 2, the river: the old willow, piers of stone, the far bank"""
from tools import *
def willow():
    L=stage(); w=L; B=Z.willow_pad
    for a in ((1150,92,58,24,1,-1.1,(24,60),.35),(1212,112,42,18,2,-1.2,(30,70),.35),(1092,112,36,16,3,-1.2,(20,54),.35)): B(*a)
    w.limb([(1163,254),(1158,226),(1168,196),(1156,164),(1164,130),(1156,104)],25,9,seed=12,mossy=.4)
    for p,a,b in (([(1158,196),(1144,184),(1126,181)],8,3),([(1166,216),(1180,211),(1192,210)],7,3),([(1160,146),(1186,128),(1214,122),(1232,126)],8,3),([(1158,140),(1134,122),(1106,118),(1086,124)],8,3),([(1158,120),(1172,100),(1186,90)],6,2)): w.limb(p,a,b,seed=13,mossy=.4)
    for x,d in ((1150,-14),(1176,14),(1142,-24),(1180,26)): w.limb([(1163,244),(1163+d*.6,250),(1163+d*1.6,256)],7,2,seed=14,mossy=.6)
    for a in ((1156,72,44,20,4,-.25,(10,30),.4),(1202,96,34,15,5,-.35,(26,64),.5),(1104,96,32,14,6,-.2,(26,58),.5),(1234,118,20,9,7,-.1,(24,66),.5),(1080,118,17,8,8,0,(20,52),.5),(1176,50,24,11,9,-.05,(4,10),.2)): B(*a)
    w.rect(1159,190,1166,198,SIL+1); w.rect(1160,189,1165,199,SIL); w.px(1159,190,BARK+3)
    cut('willow',L,(1040,20,1270,258),1163,252,boughs=[[-49,-76],[24,-46]],note='boughs: where the middle of a bough_* goes, seen from the foot')
def needle(name,wd,H,seed,bias=-.35):
    """a slim stone that stands in the water, broad mossy head; drawn long, cut it at the water"""
    W=wd+34; L=stage(W,H+12,seed); n=noise(W,H+12,6,11,seed); m=np.zeros((H+12,W),bool); c=W/2; y0=10
    for y in range(y0,H+12):
        t=(y-y0)/H; hw=wd/2*(1-.40*math.sin(min(1,t*2.4)*math.pi/2)+.50*max(0,t-.5)**1.3)
        for x in range(W):
            if abs(x+.5-c-math.sin(y*.05+seed)*3*t)<hw+(n[y,x]-.5)*6*min(1,t*7): m[y,x]=True
    a=int(c-wd/2); m[y0:y0+5,a:a+wd]=True; m[:y0]=False; L.rockmass(m,0,0,8,14,seed,bias,deep=.0,light=1.7,mix=False); tp=[y0+(2 if i in(0,wd-1) else 1 if i in(1,wd-2) else 0) for i in range(wd)]
    for i,t in enumerate(tp): L.im[:t,a+i]=CL
    L.moss(a,tp,1,.45,(4,20),.25,seed,4); piece(name,L.im.copy(),W//2,y0,w=wd,col=[-wd//2,0,wd//2,4],top=[None]*a+[t-y0 for t in tp]+[None]*(W-a-wd))
def masonry(L,m,seed,cw=13,ch=9,bias=0.,worn=.10,tilt=0.):
    """laid blocks: rows of cut stones of different length, bevelled, some darker, a few with moss in the joint"""
    h,w=m.shape; r=rng(seed); v=np.zeros((h,w)); j0=np.zeros((h,w),bool); y=0; nz=noise(w,h,3.2,3.2,seed)
    while y<h:
        q=ch+r.choice((-1,0,0,1)); x=-r.randint(0,cw)
        while x<w:
            b=cw+r.randint(-4,6); tone=r.random()*1.3-.55; X0,X1,Y0,Y1=max(0,x),min(w,x+b),y,min(h,y+q)
            if X1>X0:
                yy,xx=np.mgrid[Y0:Y1,X0:X1]; u=(xx-x)/b; t=(yy-y)/q; z=2.35+tone-(u-.5)*.9-(t-.5)*1.1; z=np.where((yy-y<1)|(xx-x<1),z+.8,z); z=np.where((yy-y>=q-1)|(xx-x>=b-1),-.3,z); v[Y0:Y1,X0:X1]=z; j0[Y0:Y1,X0:X1]=(yy-y>=q-1)
            x+=b
        y+=q
    v+=(nz-.5)*1.7+bias; L.shade(m,v,0,0,ROCK,0,5); g=m&j0&(noise(w,h,9,6,seed+3)>.60); L.im[g]=MOSS+1; g2=np.roll(g,1,0)&m&(noise(w,h,3,3,seed+4)>.5); L.im[g2]=MOSS
def pier_old(name,H,seed):
    W=76; L=stage(W,H+14,seed); y0=12; m=np.zeros((H+14,W),bool); c=W//2; n=n1(H+14,4,seed)
    for y in range(y0,H+14):
        t=y-y0; hw=26 if t<12 else 20+max(0,t-58)*.06 if t<H-22 else 24
        e=int(n[y]*1.8); m[y,c-int(hw)+(e if t>11 else 0):c+int(hw)-(e if t>11 else 0)]=True
    masonry(L,m,seed,bias=-.15); 
    yy=np.arange(H+14); L.im[y0+12:y0+14][m[y0+12:y0+14]]=ROCK; L.im[y0+11][m[y0+11]]=ROCK+1                # shade under the cap stone
    for x in range(c-26,c+26): 
        if L.im[y0+4,x]!=CL and x%17==0: L.im[y0:y0+10,x]=ROCK
    d=m&~np.roll(m,1,1); 
    for y in range(y0+14,H+14):
        k=np.flatnonzero(d[y]); 
        if len(k): L.im[y,k[0]]=ROCK+4 if L.D[y,k[0]]<.6 else ROCK+3
    # a broken place where stones have fallen out
    r=rng(seed); 
    for k in range(3):
        x,y=c+r.choice((-1,1))*r.randint(8,15),y0+30+k*26+r.randint(-5,5)
        if y<H: q=((L.X-x)/6.)**2+((L.Y-y)/4.)**2<1+.5*(noise(W,H+14,3,3,seed+k)-.5); L.im[q&m]=ROCK; e=q&m&~np.roll(q,-1,0); L.im[e]=ROCK+3
    t=[y0+(1 if i in(0,51) else 0) for i in range(52)]; L.moss(c-26,t,1,.42,(4,22),.25,seed,4,flowers=.02); L.strands(c-24,c+24,y0+11,2,20,seed,.22,MOSS)
    piece(name,L.im.copy(),c,y0,w=52,col=[-26,0,26,H],top=[None]*(c-26)+[i-y0 for i in t]+[None]*(W-c-26))
def arches():
    """the old bridge, farther up the river: only dark shapes with a pale edge"""
    for q,(W,sp) in enumerate(((150,((6,1),(64,1),(122,.55))),(96,((10,.7),(66,1))))):
        L=stage(W,90,q+2); m=np.zeros((90,W),bool); n=n1(W,5,q+41); r=rng(q)
        m[26:38,0:W]=True; 
        for x in range(W): m[:26+int(n[x]*3),x]=False
        for x,k in sp: m[30:88,x:x+18]=True
        X,Y=L.X,L.Y
        for (a,_),(b,_) in zip(sp,sp[1:]): c=(a+18+b)/2; rr=(b-a-18)/2; m|=(Y>36)&(Y<66)&(X>=a+17)&(X<=b); m&=~(((X+.5-c)/rr)**2+((Y-66)/27.)**2<1)|(Y>66)&((X<a+18)|(X>=b)); m&=~((Y>=66)&(X>=a+18)&(X<b))
        if q==0: m&=~((X>118-(Y-26)*.1)&(Y<44+n1(W,3,9)[X]*9)); m[:,140+2:]=False
        else: m&=~((X<12)&(Y<42+n1(W,3,8)[X]*8))
        a=L.im; lay=(Y//5+((X+(Y//5)*6)//11))%3; a[m]=MID+1; a[m&(lay==0)&(L.D<.5)]=MID+2; a[m&(lay==1)&(L.D<.35)]=MID; u=m&~np.roll(m,1,0); lf=m&~np.roll(m,1,1)&(Y>28); a[lf]=FAR+2; a[u]=ROCK+3; rt=m&~np.roll(m,-1,1); a[rt]=MID; a[m&(Y%5==0)&(L.D<.5)&~u]=MID
        for x in range(W):
            if u[:,x].any() and r.random()<.3:
                y=int(np.flatnonzero(u[:,x])[0]); 
                for j in range(r.randint(3,13)):
                    if a[y+j,x]!=CL or j<9: a[y+j,x]=MOSS
        fade=m&(L.D<np.clip((Y-62)/40,0,.75)); a[fade]=FAR
        piece('arch_far_'+'ab'[q],a.copy(),W//2,87)
def banks():
    for q in range(3):
        L=stage(96,40,q+5); n=np.round(6+ (n1(96,15,q+61)*10+n1(96,4,q+71)*3)*K.win(96,16)).astype(int); r=rng(q+3); a=L.im
        for x in range(96):
            y=34-n[x]
            for j in range(y,35): a[j,x]=MID+(2 if j==y else 1 if L.D[j,x]<.5-(j-y)*.03 else 0)
            if r.random()<.16:
                k=r.randint(4,13)
                for j in range(k): L.px(x+int(j*j*.02),y-j,MID+(1 if j<k-2 else 2))
        if q!=1:
            for _ in range(2): x=r.randint(20,76); L.boulder(x,34,r.uniform(5,10),r.uniform(3,5),q*9+x,0,-1.5)
        a[35:]=CL; a[33:35][(a[33:35]!=CL)&(L.D[33:35]<.35)]=MID+2; piece('farbank_'+'abc'[q],a.copy(),0,34,w=96)
def isle():
    L=stage(); top=Z.curve([1236,1262,1300,1330,1372],[262,226,214,224,266],1236,1372,5,4); Z.cliff(1236,1372,top,268,bias=-1.25,seed=61,vines=.1)
    for x,h in ((1268,30),(1282,22),(1330,34),(1346,26),(1256,16)): L.pine(x,int(top[x-1236])+3,h,MID,MID+2)
    L.fall(lambda y:1303-(y-216)*.05,lambda y:1315+(y-216)*.07,215,266,.62,12,.75,edge=1.); L.foam(1309,267,30,7,1.3); im=L.im
    a=im[160:276,1230:1378]; a[:]=remap(a,{ROCK+4:ROCK+3,ROCK+3:ROCK+2,MOSS+3:MOSS+1,MOSS+2:MOSS+1,**{WF+i:WD+i for i in range(16)}}); piece('far_isle',a.copy(),1309-1230,267-160)
def stones():
    for q,(wd,ry,sd) in enumerate(((50,15,90),(36,13,93),(28,12,95))):
        L=stage(4800,320); x0=700+q*80; t=[242+(0 if 2<i<wd-3 else 1 if i not in(0,wd-1) else 2) for i in range(wd)]; s=dict(x0=x0,x1=x0+wd,y=242,top=t); Z.stonein(s,sd,ry,True,.1); cut('rstone_'+'abc'[q],L,(x0-9,234,x0+wd+9,264),x0+wd//2,242,w=wd,col=[-wd//2,0,wd//2,12],top=[None]*9+[i-242 for i in t]+[None]*9,note='the water line lies 8 below the anchor')
def pads():
    for q,A in enumerate((((700,10),(722,7)),((703,8),),((702,7),(716,10),(734,6)))):
        L=stage(4800,320)
        for i,(x,rx) in enumerate(A): Z.pad(x,290+(i%2)*3,rx)
        cut('pads_'+'abc'[q],L,(686,280,750,300),710,290)
def basalt():
    """six-sided columns in the water, a quiet dark group behind the stones"""
    for q,A in enumerate((((8,58,11),(19,84,12),(31,102,13),(44,76,12),(56,50,11),(66,26,9)),((7,30,10),(17,62,12),(29,88,12),(41,58,11),(52,70,11),(63,38,10)))):
        L=stage(86,118,q); n=noise(86,118,3,10,q+291); r=rng(q)
        for x0,h,w in sorted(A,key=lambda a:-a[1]):
            y0=110-h
            for y in range(y0,114):
                for i in range(w):
                    u=i/w; v=(2.7 if u<.30 else 1.75 if u<.68 else .75)+(n[y,min(85,x0+i)]-.5)*1.1-(y-y0)/110*.9; v=-.2 if i==w-1 or (y-y0+x0*3)%(19+x0%5)==0 else v; L.px(x0+i+4,y,ROCK+int(np.clip(math.floor(v+B8[y%8,(x0+i)%8]*.6-.3),0,3)))
            for i in range(1,w-1): L.px(x0+i+4,y0-1,ROCK+3); L.px(x0+i+4,y0,ROCK+2)
            L.moss(x0+4,[y0-1]*(w-1),0,.3,(3,16),.1,q*7+x0,2)
        for x in range(4,82):
            c=np.flatnonzero(L.im[:,x]!=CL)
            if len(c):
                for k in range(2):
                    if L.D[(112+k)%8,x%8]<.6: L.px(x,112+k,MI+(x//2)%12)
        L.im[114:]=CL; piece('basalt_'+'ab'[q],L.im.copy(),43,110,note='anchor: water line')
def draw(): basalt(); willow(); needle('pier_a',40,84,81); needle('pier_b',40,114,84); needle('pier_c',40,150,83); pier_old('pier_old_a',124,5); pier_old('pier_old_b',94,12); arches(); banks(); isle(); stones(); pads()

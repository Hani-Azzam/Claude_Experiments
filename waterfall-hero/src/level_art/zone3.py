"""Zone 3, the cavern: outer face and curtain, halls behind the hall, columns, light through the roof, the great crystals"""
from tools import *
def face():
    """the mountain from outside, with the brow that the curtain falls from; the entrance itself stays open"""
    L=stage(); w=L; X=L.X; Q=L.Y; left=lambda y:1492+10*math.sin(y*.021+1)+(Z.n1_(y*3)-.5)*12-max(0,y-200)*.12+max(0,60-y)*.25
    lf=np.array([left(y) for y in range(320)]); m=(X>=lf[:,None])&(X<1545+(n1(320,46,8)[Q]-.5)*34+(n1(320,13,9)[Q]-.5)*13+(n1(320,5,10)[Q]-.5)*4+np.where(Q<66,(66-Q)*1.6,0))&(X<1660); L.rockmass(m[:,1470:1660],1470,0,13,19,46,-.75,light=1.2,deep=.004)
    m2=(X>1470)&(X<1640+6*np.sin(Q*.2))&(Q<66+6*np.sin(X*.09)-np.clip((X-1606)/6,0,8))&(X>=lf[:,None]); L.rockmass(m2[:,1470:1660],1470,0,14,16,48,-.6,light=1.); L.moss(1530,[66+int(6*math.sin(x*.09)) for x in range(1530,1610)],0,.5,(6,26),0,9,3)
    cut('cave_face',L,(1470,0,1660,320),1492,0,note='anchor: outer edge, y 0. The curtain: LV.falls x0 = anchor+38, x1 = +106, y0 = 68')
def mouth():
    """a wall of rock with the way into the mountain: an arch one walks through, dark inside"""
    L=stage(190,250,5); X,Y=L.X,L.Y; n=noise(190,250,7,11,271)-.5; c=92; f=236; h=86
    op=(np.abs(X-c+n*7)<36*np.sqrt(np.clip(1-np.clip((f-34-Y)/(h-34),0,1)**2.2,0,1))+2)&(Y>f-h)&(Y<f+4); m=(X>9+np.abs(Y-120)**1.2*.03+n*11)&(X<182+n*9-np.clip((150-Y),0,99)*.05)&(Y<f+4)
    L.rockmass(m&~op,0,0,14,20,273,-.75,light=1.1,deep=.004,hi=5); d=np.hypot((X-c)/30.,(Y-f)/80.); L.im[op]=np.where(L.D[op]<.18,ROCK+1,ROCK); rim=dil(op,3)&~op&m; L.im[rim]=ROCK; e=dil(op,5)&~dil(op,3)&m&(L.D<.75); L.im[e]=ROCK+3; e=dil(op,4)&~dil(op,3)&m&(X>c); L.im[e]=ROCK+4
    t=[int(np.flatnonzero(op[:,x])[0])-4 if op[:,x].any() else None for x in range(190)]; L.moss(0,t,1,.5,(6,24),.05,13,4); L.strands(c-33,c+33,lambda x:(t[int(x)] or 150)+5,4,24,14,.25)
    for x,y in ((26,70),(150,110),(20,170),(158,188)): L.moss(x-10,[y+int(2*math.sin(z*.5)) for z in range(20)],0,.4,(4,18),.1,x,3)
    piece('cave_mouth',L.im.copy(),c,f,note='opening 66 wide, 86 high; dark pixels inside are only the far side: put it in far')
def curtain():
    L=stage(120,200); ALL=np.ones((200,120),bool); L.sheet(lambda y:8-y*.02,lambda y:74+y*.03,2,190,.36,19,ALL,.04)
    for x in range(8,76):
        for q in range(-1,4):
            if L.D[(2+q)%8,x]<.8-q*.17: L.px(x,2+q,WF+(x//3+q)%16 if q>0 else MI+(x//4)%12)
    cut('curtain',L,(4,0,82,190),4,0,note='LV.falls art, 78 wide')
    L=stage(40,220); L.fall(lambda y:12-y*.012,lambda y:21+y*.016,0,216,.62,15,.7,edge=1.,wob=.7); cut('cavefall',L,(8,0,28,216),8,0,note='LV.falls art, 20 wide')
def hall(name,W,H,seed,openings,pillars,falls=(),gems=(),floor=18):
    """a window of rock into the next hall. The farther, the bluer and paler; nothing in it is bright"""
    L=stage(W,H+6,seed); X,Y=L.X,L.Y; D=L.D; n=noise(W,H+6,9,9,seed)*.7+noise(W,H+6,3.5,4,seed+1)*.3; f=np.full((H+6,W),9.)
    for cx,top,hw in openings:                        # arches
        t=(Y-top)/(H-top); k=hw*np.sqrt(np.clip(1-np.clip(1-t*2.1,0,1)**2,0,1))*(1+.10*np.sin(Y*.06+seed)); f=np.minimum(f,np.where(Y<top,9,np.abs(X-cx)/np.maximum(k,.5)))
    f=f+(n-.5)*.42; m=(f<1)&(Y<H); l,c_=nd.label(m); m=l==1+int(np.argmax(nd.sum(m,l,range(1,c_+1)))); m=nd.binary_fill_holes(m); im=L.im
    back=MID+1-(D<.55)*1; v=np.clip((Y-H*.30)/(H*.62),0,1); d=np.where(D<v*1.25-.28,FAR,np.where(D<.35+v,MID+1,MID)); im[m]=d[m]                       # haze, paler towards the floor
    far=np.zeros_like(m); r=rng(seed)                 # the far roof with its teeth
    top=min(a[1] for a in openings); nn=n1(W,7,seed+5); base=top+8+nn*12
    for _ in range(W//11): x=r.randint(4,W-5); l=r.randint(6,26); wd=r.uniform(2,5); base=np.maximum(base,np.where(np.abs(np.arange(W)-x)<wd,top+8+l*np.clip(1-np.abs(np.arange(W)-x)/wd,0,1)**1.3,0))
    far|=Y<base[None]; im[m&far]=np.where(D[m&far]<.25,MID,ROCK+1)
    for cx,wt,wf in pillars:                          # columns of the far hall, two distances
        dd=wf<9; hw=wf/2*(.62+.9*np.abs((Y-H*.5)/H)**1.7*2)+(noise(W,H+6,4,7,seed+cx)-.5)*3; p=m&(np.abs(X-cx-2*np.sin(Y*.04+cx))<hw); im[p]=np.where(D[p]<(.5 if dd else .22),MID+1,MID) if dd else np.where(D[p]<.25,MID,ROCK); e=p&~np.roll(p,1,1); im[e&(D<.8)]=FAR if dd else MID+2
    for cx,y0,w_ in falls:
        for y in range(y0,H-5):
            for x in range(cx,cx+w_):
                if m[y,x]: im[y,x]=WD+int(y*.55+x*3.1)%16
        for x in range(cx-9,cx+w_+9):
            for y in range(H-9,H-2):
                if 0<=x<W and m[y,x] and D[y,x]<.8-abs(x-cx)*.07-abs(y-H+5)*.12: im[y,x]=WD+(x+y)%16
    fl=H-floor+np.round(n1(W,13,seed+9)*8+n1(W,4,seed+8)*2).astype(int); g=m&(Y>=fl[None]); im[g]=np.where(D[g]<.3,MID,ROCK); im[m&(Y==fl[None])]=MID+2
    for cx,l in gems:                                 # crystals far off: two colours only, a faint shine round them
        y0=int(fl[cx])+3; q=m&(np.hypot(X-cx,(Y-y0+l*.5))<l*1.7)&(D<.42*(1-np.hypot(X-cx,Y-y0+l*.5)/(l*1.7))); im[q]=CR
        for k,(a,s) in enumerate(((-.55,.62),(.5,.7),(-.22,.85),(.15,1.))):
            for t in range(int(l*s)):
                hw=max(0,min(l*.11,(l*s-t)*.4)); x0=cx+math.sin(a)*t+(k-1.5)*l*.07
                for x in range(int(round(x0-hw)),int(round(x0+hw))+1):
                    if 0<=x<W and m[y0-t,x]: im[y0-t,x]=CR+1 if x<x0-hw*.2 else CR
    # the rim: near rock again, its lower left sides catch the glow
    rim=dil(m,5)&~m&(Y<H+4); im[rim]=ROCK+1; im[rim&(D<.45)]=ROCK; ed=dil(m,1)&~m&(Y<H); im[ed]=np.where(D[ed]<.55,ROCK+3,ROCK+2); im[dil(m,2)&~m&~ed&(D<.5)&(Y<H)]=ROCK+2; o=dil(m,8)&~dil(m,5)&(D<.45)&(Y<H+2); im[o]=ROCK; im[H:]=CL
    piece(name,im.copy(),W//2,H-4)
def halls():
    hall('hall_a',240,152,11,((74,26,50),(154,10,56)),((40,0,13),(84,0,7),(112,0,18),(172,0,8),(196,0,12)),((140,24,3),),((66,20),(158,30),(180,14)))
    hall('hall_b',160,122,23,((78,10,58),),((30,0,8),(58,0,15),(118,0,10)),(),((88,26),(40,12)))
    hall('hall_c',108,176,37,((54,8,40),),((26,0,9),(84,0,12)),((52,20,4),),((70,16),))
def columns():
    for q,(wd,H,sd) in enumerate(((30,214,50),(40,214,57),(23,214,63))):
        W=wd*2+40; L=stage(W,H+10,sd); X,Y=L.X,L.Y; c=W/2+6*np.sin(Y*.03+q*2); hw=wd/2+np.abs(Y-H*.56)**1.5*.0155*(wd/34)+(noise(W,H+10,6,9,sd)-.5)*8; m=(np.abs(X-c)<hw)&(Y<H+4)
        L.rockmass(m,0,0,10,17,sd,-1.15,light=1.15,deep=0,hi=4); rg=m&(np.abs(((Y+5*np.sin(X*.35+sd))%(34+q*5))-3)<1)&(L.D<.55); L.im[rg]=ROCK
        o=dil(m,3)&~m&(L.D<.6); L.im[o]=ROCK; r=rng(sd)
        for k in range(3): x=int(W/2+r.uniform(-.3,.3)*wd); y=40+k*52+r.randint(-9,9); L.moss(x-7,[y+int(1.5*math.sin(z*.5)) for z in range(14)],0,.45,(4,18),0,sd+k,2)
        piece('column_'+'abc'[q],L.im.copy(),W//2,H)
def light():
    """light through the roof"""
    L=stage(80,90); X,Y=L.X,L.Y; q=np.abs((X-(30+Y*.3))/(6+5*np.sin(Y*.06+.3))); a=Y<66; g=q+(noise(80,90,4,5,57)-.5)*.7; im=L.im; D=L.D; n=Y<4
    im[a&(g<1.7)&(D<.8)]=ROCK; im[a&(g<1.35)]=ROCK; im[a&(g<1.3)&(g>1)&(X>30+Y*.3)&(D<.75)]=ROCK+4; k=a&(g<1); im[k]=SK+2; im[k&(D<Y/50)]=SK+3; im[k&(D<(Y-20)/50)]=SK+4
    for x,y,c in ((32,10,2),(37,20,7),(34,29,4),(44,40,9)): im[y,x]=TW+c if k[y,x] else im[y,x]
    piece('skyhole',im.copy(),42,0,note='beam: put the top of beam_a at +6, 40')
    for q,(W,H,wd,sl,k) in enumerate(((110,214,20,.2,.9),(70,170,9,.16,.75))):
        L=stage(W,H); c=18+q*4; Z.H,Z.W,h0=H,W,(Z.H,Z.W); Z.beam(c,0,H,wd,sl,k,(ROCK+2,ROCK+4)); 
        if q==0: Z.beam(c+22,8,H,8,sl,.7,(ROCK+2,ROCK+3))
        Z.H,Z.W=h0
        fade=L.Y>H-26; L.im[fade&(L.D>(H-L.Y)/26)]=CL
        for x in range(int(c+sl*H-wd*1.2),int(c+sl*H+wd*1.2+(20 if q==0 else 0))):                # the pool of light where it meets the ground
            for y in range(H-5,H):
                if 0<=x<W and L.D[y,x]<.5-abs(y-H+3)*.13: L.im[y,x]=ROCK+4
        piece('beam_'+'ab'[q],L.im.copy(),c,0,note='foot of the light: +%d, +%d'%(sl*H,H))
def heart():
    """the great crystals, far off: only their outline, dull facets and a soft shine"""
    L=stage(180,130); Z.w=L; h0=Z.H,Z.W; Z.H,Z.W=130,180; L.im[:]=ROCK; c=90; f=122
    for q in ((c+32,f,54,14,.46,3,.25),(c-32,f,48,13,-.44,4,.2),(c-46,f+2,30,10,-.66,5,.2),(c+48,f+2,30,10,.70,6,.3),(c+15,f,58,15,.19,2,.2),(c-17,f,66,15,-.17,1,.15),(c,f+1,108,18,.02,0,.1)): Z.gem(*q)
    a=L.im; m=a!=ROCK; m=nd.binary_closing(np.pad(m,3))[3:-3,3:-3]; b=np.full_like(a,CL); t=np.arange(256); t[CR+2]=CR+1; t[CR+1]=CR
    for i in range(8): t[CP+i]=CR+1
    s=t[a]; s=np.where((s==CR+1)&(L.D>.62),CR,s); s=np.where((s==CR)&(L.Y>f-34)&(L.D<(L.Y-f+34)/46),ROCK+1,s); b[m]=s[m]; d=np.hypot(L.X-c,(L.Y-72)*1.1); g=~m&(d<78)&(L.D<.40*(1-d/78)+.02); b[g]=CR; b[f+4:]=CL
    Z.H,Z.W=h0; piece('heart_far',b.copy(),c,f)
def great():
    """a crystal group to burst: as the small ones of things_art, twice as large"""
    import things_art as T
    L=stage(90,86); h0=Z.H,Z.W; Z.H,Z.W=86,90; L.im[:]=CL; c,f=45,70
    G=((c+15,f,34,10,.42,3,.0),(c-15,f,31,9,-.40,4,.0),(c-23,f+2,20,7,-.62,5,.0),(c+24,f+2,19,7,.66,6,.05),(c+7,f,42,11,.16,2,.0),(c-8,f,48,11,-.14,1,-.05),(c,f+1,62,13,.02,0,-.1))
    own=np.full(L.im.shape,-1)
    for k,q in enumerate(G): b=L.im.copy(); Z.gem(*q); ch=b!=L.im; own[ch]=k
    a=L.im.copy(); a[a==ROCK]=ROCK; a[f+1:]=CL; 
    for x in range(90):                                # the little bank of broken stone it grows from
        u=abs(x-c)/31
        if u<1:
            h=int(3+4*(1-u*u)+2*noise_at(x*3,4,5))
            for y in range(f+1-h,f+1): a[y,x]=ROCK+(3 if y==f+1-h else 2 if B8[y%8,x%8]<.5 else 1); own[y,x]=9
    Z.H,Z.W=h0; out=a!=CL; ring=a.copy(); fl=a.copy()
    for s_ in (0,): 
        ring[a==CR+1]=CR+2; ring[a==CR]=CR+1; fl[(a==CR+1)|(a==CR+2)]=CP; fl[a==CR]=CR+2
    mid=a.copy(); mid[(a==CR+1)&(L.D<.5)]=CR+2; cr=a.copy(); r=rng(8)
    for _ in range(7):
        x,y=c+r.randint(-17,17),f-r.randint(10,40)
        for t in range(r.randint(8,16)):
            if 0<=y<86 and 0<=x<90 and a[y,x]!=CL and own[y,x]<9: cr[y,x]=CP; cr[min(85,y+1),x]=ROCK if a[min(85,y+1),x]!=CL else CL
            x+=r.choice((-1,0,1)); y+=r.choice((1,1,0,-1))
    reg('crystal_great',[a,mid,ring,fl],c,f,200,True,col=[-26,-48,26,0],note='0 asleep, 1, 2 ringing, 3 flash; the same rules as crystal_floor'); piece('crystal_great_crack',cr,c,f)
    st=a.copy(); cutl=np.round(f-9-5*n1(90,4,31)).astype(int); st[L.Y<cutl[None]]=CL; st[(own==2)|(own==3)]=CL; piece('crystal_great_stub',st,c,f)
    ps=[]
    for k in range(7):
        m=(own==k)&(L.Y<cutl[None])&out
        if m.sum()<24: continue
        y,x=np.nonzero(m); cx,cy=int(round(x.mean())),int(round(y.mean())); R=int(np.hypot(x-cx,y-cy).max())+3; mm=np.pad(m,R); aa=np.pad(a,R); aa[aa==ROCK]=CR
        def ins(u,v,mm=mm,cx=cx,cy=cy,R=R): i=np.floor(u).astype(int)+cx+R; j=np.floor(v).astype(int)+cy+R; ok=(i>=0)&(j>=0)&(i<mm.shape[1])&(j<mm.shape[0]); return ok&mm[np.clip(j,0,mm.shape[0]-1),np.clip(i,0,mm.shape[1]-1)]
        ang=G[k][4]; ax=(math.sin(ang),-math.cos(ang))
        def sh(c_,aa=aa,cx=cx,cy=cy,R=R,ax=ax):
            i=np.clip(np.floor(c_.u).astype(int)+cx+R,0,aa.shape[1]-1); j=np.clip(np.floor(c_.v).astype(int)+cy+R,0,aa.shape[0]-1); base=aa[j,i]; s=c_.lit(c_.u*-ax[1],c_.v*0+c_.u*ax[0]); lit=c_.e>.35; low=c_.e<-.6; o=np.where(lit,CR+2,np.where(low,CR,base)); return np.where(c_.th%360>0,o,base)
        nm='crystal_great_p%d'%len(ps); turn(nm,Body(ins,sh,R,clean=False),16,r=round(math.sqrt(m.sum()/math.pi),1),mass=int(m.sum()),col=[int(x.min()-cx),int(y.min()-cy),int(x.max()-cx)+1,int(y.max()-cy)+1]); ps.append([nm,cx-c,cy-f])
    S['crystal_great']['pieces']=ps; S['crystal_great_crack']['pieces']=ps
def patches():
    """crystals grown into the rock: laid on the ground below the path, flat and dull"""
    for q,(l,n) in enumerate(((17,4),(13,3),(21,5))):
        L=stage(60,50); h0=Z.H,Z.W; Z.H,Z.W=50,60; r=rng(q+3); A=sorted([(r.uniform(-.8,.8),r.uniform(.5,1)) for _ in range(n)],key=lambda a:-abs(a[0]))
        for k,(a,s) in enumerate(A): Z.crystal(30+a*l*.35,38,l*s,max(4,l*.24),a,k)
        Z.H,Z.W=h0; d=np.hypot(L.X-30,L.Y-30); g=(L.im==CL)&(d<l*1.25)&(L.D<.34*(1-d/(l*1.25))); L.im[g]=CR; L.im[:]=remap(L.im,{CR+2:CR+1,**{CP+i:CR+1 for i in range(8)}}); piece('geode_'+'abc'[q],L.im.copy(),30,36)
def ripples():
    """light thrown from moving water on the wall: loose short dashes that wander"""
    for q in range(2):
        L=stage(150,96,q); h0=Z.H,Z.W; L.im[:]=ROCK+1; Z.caustic(0,150,0,96,[(75,70,.75)],seed=71+q*9,reach=78); b=L.im.copy(); b[b==ROCK+1]=CL; d=np.hypot((L.X-75)/75,(L.Y-52)/46); b[(d>.62)&(L.D<(d-.62)/.38)]=CL; piece('ripples_'+'ab'[q],b,75,84)
def draw(): ripples(); mouth(); face(); curtain(); halls(); columns(); light(); heart(); great(); patches()

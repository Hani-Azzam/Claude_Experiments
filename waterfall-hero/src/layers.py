"""The far world: sky with aurora, snow peaks, pine hills, near valley sides. Each layer scrolls at its own speed; the first screen uses the original pixels."""
from paint import *
import view, orig
O=orig.load(); OX,OY=24,44
def paste(l,a,x=OX,y=OY): m=a!=255; l.im[y:y+a.shape[0],x:x+a.shape[1]][m]=a[m]
def stars(l,n,x0,x1,seed,ymax=150,big=0):
    r=random.Random(seed)
    for _ in range(n): x,y=r.randrange(x0,x1),int(r.random()**1.3*ymax); l.im[y,x]=TW+r.randrange(12)
    for _ in range(big):
        x,y=r.randrange(x0+2,x1-2),r.randrange(4,int(ymax*.6)); k=TW+r.randrange(12); l.im[y,x-1:x+2]=k; l.im[y-1:y+2,x]=k
def curtain(l,x0,x1,hem,ht,am,ph,gain,fade=40,wl=.05,fold=.31,phx=.42):
    """one aurora curtain; ht may be a function of x; ends fade out"""
    for cx in range(max(0,x0),min(l.w,x1)):
        x=cx-OX; f=min(1,(cx-x0)/fade,(x1-cx)/fade); h=ht(cx) if callable(ht) else ht; hm=hem(cx) if callable(hem) else hem
        h0=hm+am*math.sin(x*wl+ph)+4*math.sin(x*.13+ph*2); hh=h*(.75+.25*math.sin(x*fold+ph)); phase=int((x*phx+3*math.sin(x*.09+ph))%20)
        for y in range(max(0,int(h0-hh)),min(l.h,int(h0)+3)):
            q=(1-(h0-y)/hh) if y<=h0 else .35*(1-(y-h0)/3); q=q*gain*f*(.8+.2*math.sin(x*.9+math.sin(x*.35)*3)); t=B8[y%8,cx%8]
            if q>.22+t*.3: l.im[y,cx]=(AU[0] if q<.42+t*.22 else AU[1] if q<.7+t*.2 else AU[2])+phase
STR=False      # True: unrolled to world length for the overview picture
def U(k,u):
    """design position u of layer k -> position when the layer is unrolled to 1:1 with the world"""
    return u if not STR or u<=200 else int((u-200)/view.FX[k]+200)
def wd(k): return 4800 if STR else view.LW[k]
def sky():
    l=Layer(wd('sky')); q=l.w/view.LW['sky']; u=lambda v:U('sky',v); v=np.clip((l.Y-OY)/130,0,1)*4.9; l.im[:]=SK+np.clip((v+l.D*.9-.2).astype(int),0,5)
    stars(l,int(190*q),0,l.w,11,45,int(4*q)); stars(l,int(46*q),168,u(420),12,150,int(4*q)); stars(l,int(150*q),u(420),l.w,13,150,int(9*q)); stars(l,8,0,24,14,140)
    curtain(l,-60,24,62+44,46,9,.4,1.,1); curtain(l,-60,24,84+44,34,6,2.2,.8,1); curtain(l,168,u(260) if STR else 330,62+44,46,9,.4,1.,60); curtain(l,168,u(290) if STR else 372,84+44,34,6,2.2,.8,60)
    # the full aurora over the great falls: three tall folded curtains, one behind the other
    curtain(l,u(330),l.w,lambda x:92+16*math.sin(x*.013+1),lambda x:66+20*math.sin(x*.021),7,1.3,.72,90,.037,.23,.3)
    curtain(l,u(430) if STR else 390,l.w,lambda x:74+14*math.sin(x*.017),lambda x:72+16*math.sin(x*.03+2),9,.4,1.02,70,.045)
    curtain(l,u(440),u(900) if not STR else l.w,lambda x:118+9*math.sin(x*.02+2),44,6,2.2,.85,70)
    paste(l,O['P_SKY']); return l
GN=noise(1300,320,5,13,61)
def peak(l,px0,py0,sl,sr,seed,snow=9,bot=320,ysnow=1.):
    j=np.cumsum(np.random.default_rng(seed).integers(-1,2,400))*.8
    for y in range(py0,bot):
        t=y-py0; k=max(0,py0-OY)+t; a,b=px0-t*sl-j[k]*.5,px0+t*sr+j[k]*.5; mid=px0+math.sin(t*.35)*2+t*.12
        for x in range(max(0,int(a)),min(l.w,int(b)+1)):
            lit=x<mid; c=FAR+(1 if lit else 0); d=(t+3*math.sin(x*1.3)+2*math.sin(x*.6)); 
            if t<snow+3*math.sin(x*1.3)+2*math.sin(x*.6): c=MOON+3 if lit else FAR+2
            elif lit and snow>9 and GN[y,(x+t//2)%1300]>.60+t/(snow*9) : c=FAR+2       # snow gullies
            elif not lit and l.D[y,x]<max(0,(t-60)/260): c=FAR+1
            l.im[y,x]=c
def far():
    l=Layer(wd('far'))
    if STR:
        r=random.Random(3)
        for x in range(330,4800,150):
            c=(x-200)*view.FX['far']+200; y=int(np.interp(c,[200,430,640,730,850,950,1300],[132,122,100,92,108,160,190]))+r.randrange(-6,30); peak(l,x+r.randrange(-50,50),y,r.uniform(.9,1.2)*(1 if c<900 else 1.9),r.uniform(.9,1.2)*(1 if c<900 else 1.9),x,12 if c<900 else 5)
    for a in ((250,128,1.1,1.0,3,8),(205,112,.8,.95,5,10),(330,96,.95,1.1,8,16),(430,120,1.,.9,9,9),(540,104,.9,1.2,14,13),(640,84,1.0,.85,15,20),(730,70,.85,1.05,16,26),(850,96,1.1,.95,18,15),(950,150,1.3,1.5,19,7),(1050,176,1.8,1.7,20,5),(1170,188,2.4,2.2,21,3),(1270,180,2.2,2.,22,4)): peak(l,U('far',a[0]) if a[0]>206 else a[0],*a[1:])
    peak(l,-8,150,1.2,1.2,2,0); peak(l,142,114,.9,1.1,118); peak(l,42,120,.9,.9,18); peak(l,105,88,1.,1.15,81); paste(l,O['P_PEAKS']); l.im[194:,:240]=np.where(l.im[194:,:240]==255,FAR,l.im[194:,:240]); return l
def hills():
    l=Layer(wd('hills')); n=n1(l.w,14,77); n2=n1(l.w,60,78); kx=[0,168,300,420,560,700,900,1050,1180,1300,1420,1560,1700,1960]; ky=[152,152,146,160,150,168,150,140,150,128,150,196,212,214]
    kx=[U('hills',v) for v in kx]; top=np.interp(np.arange(l.w),kx,ky)-n*9+ (n2-.5)*14*np.clip((np.arange(l.w)-168)/80,0,1)
    for x in range(l.w): y=int(top[x]); l.im[y:,x]=FAR; l.im[y,x]=FAR+1
    r=random.Random(5)
    for i in range(int(l.w/4.4)):
        cx=r.randrange(l.w); h=r.randint(6,13)+(4 if cx>200 and r.random()<.2 else 0); b0=int(top[cx])+4
        for t in range(h): w=(t%4)*.5+t*.14; l.im[b0-h+t,max(0,int(cx-w)):int(cx+w)+1]=FAR
    for x in range(200,l.w):      # haze rises out of the valley
        for y in range(int(top[x])+14,320):
            if l.D[y,x]<min(.62,(y-top[x]-14)/110)*min(1,(x-200)/110): l.im[y,x]=FAR+1
    paste(l,O['P_HILLS']); return l
def mid():
    l=Layer(wd('mid')); X=np.arange(l.w); r=random.Random(9)
    # height of the near valley side; 330 = open
    kx=[0,230,300,380,470,560,640,760,860,960,1060,1180,1290,1400,1500,1600,1700,1800,1880,1960,2060,2200,2400,2520,2640,2760,2860,3060]; ky=[330,330,250,205,220,188,206,226,200,182,206,176,190,170,165,170,160,166,176,200,232,250,262,240,236,232,236,234]
    kx=[U('mid',v) for v in kx]; m1,m2,m3=U('mid',1330),U('mid',1980),U('mid',2300); top=np.interp(X,kx,ky)-n1(l.w,11,31)*8-n1(l.w,43,32)*12
    for x in range(l.w):
        y=int(top[x])
        if y>=320: continue
        l.im[y:,x]=MID; l.px(x,y,MID+2); l.px(x,y+1,MID+1)
        for q in range(y+2,320):
            if l.D[q,x]<min(.7,(q-y)/120): l.im[q,x]=MID+1
    def p(cx,h,by): l.pine(cx,by,h,MID,MID+2 if h>22 else MID+1,tier=7 if h>30 else 6,spread=.9)
    for i in range(int(330*l.w/3060)):
        cx=r.randrange(290,l.w); 
        if top[cx]>300: continue
        dens=1 if m1<cx<m2 else .55 if cx<m3 else .3
        if r.random()>dens: continue
        h=int(r.choice((14,18,24,30,38,46))*(1.35 if m1<cx<m2 else 1 if cx<m3 else .55)); p(cx,h,int(top[cx])+5)
    # thin far falls with a breath of mist
    for cx,w,y0,y1 in ():
        cx=U('mid',cx)
        y0=int(top[cx])+3; jt=[r.randrange(16) for _ in range(20)]
        for y in range(y0,y1):
            for x in range(cx-w//2-1,cx+w//2+2):
                e=abs(x-cx)-w/2+math.sin(y*.3)*.6
                if e<0 or (e<1 and l.D[y,x]<.4): l.im[y,x]=WD+int((y-y0)*.8+jt[x-cx+9]*.7)%16
        l.foam(cx,y1,16,7,1.0)
    return l
def fg():
    """dark plants close to the eye: a low hem along the bottom with a few tall stems; empty where the world itself is the frame"""
    l=Layer(view.LW['fg']); n=n1(l.w,16,55); n2=n1(l.w,90,56); r=random.Random(12); k=FXg=view.FX['fg']
    # strength of the hem by place (world x -> layer x is x*1.2 + about 40)
    wx=[0,640,1450,1540,2240,2330,3100,3200,3980,4080,4560,4800]; hs=[9,9,8,3.6,3.6,10,10,2,2,8,7,9]
    def hem(x): return np.interp((x-30)/k,wx,hs)
    m=np.zeros((l.h,l.w),bool)
    for x in range(l.w):
        h=hem(x)
        if h>3: m[int(320-h*.7-n[x]*h*.9-n2[x]*h*.6):,x]=True
    for i in range(int(l.w/3.0)):
        x0=r.randrange(170,l.w); h=hem(x0)
        if h<4 or n2[x0]<.36: continue
        L=int(r.uniform(9,24)*h/9*(.5+n2[x0]))+4; b=r.uniform(-1,1)
        for t in range(L):
            x=int(x0+b*(t/L)**2*L*.55); y=320-7-int(n[x0]*6)-t
            for q in range(2 if t<L*.5 else 1):
                if 0<=x+q<l.w: m[y,x+q]=True
    for x0 in range(230,l.w-40,190):     # a few cat-tails
        x0+=r.randrange(-60,60); 
        if hem(x0)<7: continue
        for j in range(r.randint(1,3)):
            h=r.randint(30,46); x=x0+j*8; m[312-h:320,x]=True; m[312-h+3:312-h+12,x-1:x+2]=True
    for x in range(168,262):      # the right bank of the first picture runs out softly
        t=(x-168)/94; m[int(272+38*t**.8+n[x]*7):,x]=True
    for _ in range(26):
        x0=168+int(r.random()**1.5*80); L=int((30-(x0-168)*.22)*r.uniform(.5,1)); b=r.uniform(-1,.3); yb=int(276+38*((x0-168)/94)**.8)+6
        for t in range(L):
            x=int(x0+b*(t/L)**2*L*.5); m[yb-t,x:x+(2 if t<L*.5 else 1)]=True
    l.im[m]=SIL+1; rim=m&~np.roll(m,1,1); l.im[rim&(l.Y<310)]=SIL+3
    a=O['P_FG']; b=np.full((l.h,l.w),255,np.uint8); b[OY+20:OY+276,OX:OX+144]=a      # the original foreground, 20 rows lower: the picture is taller here
    l.im[b!=255]=b[b!=255]
    for x in range(0,OX):
        y=int(262+n[x]*8+x*.15); l.im[y:,x]=np.where(l.im[y:,x]==255,SIL+1,l.im[y:,x])
    # fireflies: sleeping lights in the hem and single ones that travel along closed paths over the dark plants
    for _ in range(int(l.w/9)):
        x,y=r.randrange(l.w),r.randrange(296,319)
        if l.im[y,x]==SIL+1 and hem(x)>5: l.im[y,x]=FF+r.randrange(24)
    # cavern: teeth of rock hanging into the picture
    for wx_,ln,wd in ((1610,40,18),(1632,22,9),(1760,30,14),(1905,38,16),(1925,20,8),(2075,34,15),(2215,44,18),(2240,26,10)):
        x0=int(wx_*k+40)
        for t in range(ln):
            q=wd/2*(1-t/ln)**.8
            for x in range(int(x0-q),int(x0+q)+1): l.im[t,x]=SIL+(3 if x<x0-q+1.2 else 1)
    for wx_,side in ((2420,1),(2680,-1),(2960,1),(3080,-1)):     # out of focus boughs at the top edge of the forest
        x0=int(wx_*k+40); l.leaves(x0,2,52,15,int(wx_),-3.2); l.leaves(x0+side*34,14,30,9,int(wx_)+1,-3.2)
    return l
BANK0=296      # screen row of the first row of the bank
def bank():
    """the near bank: only seen on tall upright screens, below the picture, under the thumbs. Earth, roots, stones and ferns,
    in the darkest tones, scrolling with the foreground plants and sinking into the dark further down"""
    h=184; l=Layer(view.LW['fg'],h); W=l.w; r=random.Random(77); wx=lambda x:(x-110)/view.FX['fg']; zone=lambda x: sum(wx(x)>=z for z in (1500,2290,3165,4110))      # 0 river 1 cavern 2 forest 3 falls 4 lake
    n=n1(W,34,301); n2=n1(W,9,302); top=(24-n*11-n2*4).astype(int); m=l.Y>=top[None,:]
    fadey=lambda X,Q:np.clip((Q-30)/110,0,1)
    l.rockmass(m,0,0,17,12,303,-.95,hi=3,light=.9,deep=.006,crack=1.4)
    # soil between the stones, in slanting beds
    e=noise(W,h,40,9,304)*.7+noise(W,h,9,4,305)*.3; bed=m&(e>.52)&(l.Y>top[None,:]+7); l.im[bed]=np.where(l.D[bed]<.42-(l.Y[bed]/h)*.3,SIL+3,SIL+2)
    for _ in range(620):      # stones in the earth
        x=r.randrange(4,W-4); y=int(top[x]+r.uniform(12,120)); q=r.uniform(3,11)*(1-y/420); l.boulder(x,y,q*1.35,q*.8,int(x),0,-1.55-y/260)
    for _ in range(130):      # roots
        x=r.randrange(20,W-20); z=zone(x)
        if z in (1,3) and r.random()<.75: continue
        y=int(top[x])+2; d=r.choice((-1,1)); L=r.uniform(28,76); w0=r.uniform(3,7)*(1.3 if z==2 else 1); l.limb([(x,y),(x+d*L*.22,y+L*.34),(x+d*L*.30,y+L*.62),(x+d*L*.62,y+L*1.0)],w0,1,seed=int(x),bias=-1.25,mossy=.12)
        l.limb([(x+d*L*.24,y+L*.42),(x+d*L*.02,y+L*.66),(x-d*L*.12,y+L*.9)],w0*.45,1,seed=int(x)+1,bias=-1.4,mossy=0)
    # it all sinks into the dark
    k=fadey(l.X,l.Y); q=l.im; dark=m&(l.D<k*1.15); q[dark]=SIL+1; dark=m&(l.D<np.clip((l.Y-78)/90,0,1)); q[dark]=SIL
    # living edge
    l.moss(0,[int(t) for t in top],0,.24,(4,20),.22,306,4)
    for a_,b_ in ((MOSS+1,MOSS),(MOSS+2,MOSS),(MOSS+3,MOSS+1)): q[q==a_]=b_      # darker than anything the fox can stand on
    for i in range(int(W/8.5)):
        x=r.randrange(W); z=zone(x); y=int(top[x])+2; u=n2[x]
        if z==1: continue
        if u>.45 or r.random()<.25: l.fern(x,y,5,r.randint(9,17 if z!=3 else 12),SIL+1 if i%2 else SIL+2,MOSS if i%2 else SIL+3,i)
        elif z in (0,4) and r.random()<.6:
            for j in range(r.randint(1,3)): l.reed(x+j*5,y,r.randint(14,22),SIL+1,SIL+3)
    for i in range(int(W/5)):
        x=r.randrange(W); L=r.randint(5,15); b=r.uniform(-1,1); y=int(top[x])+1
        if zone(x)==1 and L>7: continue
        for t in range(L): l.px(x+b*(t/L)**2*L*.6,y-t,MOSS if t<L*.6 else SIL+3)
    for i in range(int(W/26)):
        x=r.randrange(W); z=zone(x); y=int(top[x])
        if z==1:      # small crystals and glowing caps
            for j in range(r.randint(1,3)):
                a=r.randint(6,15); x1=x+j*5-4; s_=r.uniform(-.35,.35)
                for t in range(a):
                    w_=2 if t<a*.6 else 1
                    for g in range(-w_,w_+1): l.px(x1+s_*t+g,y+2-t,CR+1 if g==-w_ else CP+(t//3)%8 if g==0 and t%4==1 else CR)
        elif z==2 and i%2:
            H_=r.randint(4,8)
            for t in range(H_): l.px(x,y-t,CR+1)
            for g in range(-2,3): l.px(x+g,y-H_,CP+abs(g)); l.px(x+(g if abs(g)<2 else 0),y-H_-1,CP+abs(g))
        elif z==4:
            for g in range(4): l.px(x+r.randint(-14,14),y-1+r.randint(0,3),PET+r.randint(1,2))
    for x in range(W):       # breath of the gorge
        if zone(x)==3:
            for y in range(top[x]-7,top[x]+16):
                a=.17*min(1,(wx(x)-3165)/70,(4110-wx(x))/70)*(1-abs(y-top[x]-3)/12)*(.5+n[x])
                if l.D[y,x]<a: l.px(x,y,(MI if l.D[y,x]<a*.35 else WD)+int(x*.31+y*.5+n2[x]*9)%12)
    for _ in range(int(W/7)):      # sleeping fireflies
        x=r.randrange(1,W-1); y=int(top[x]+abs(r.gauss(0,34))-6)
        if 0<y<h-6 and zone(x)!=1: l.im[y,x]=FF+r.randrange(24)
    return l
if __name__=='__main__':
    for f in (sky,far,hills,mid,fg,bank): save(f().im,f'{view.A}/{f.__name__}.png')

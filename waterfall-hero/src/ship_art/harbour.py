from bazaar import *
import bazaar as Z
WL=275      # where the water touches quay and ship
HOR=184
def hfar():
    L=Lay(); isle(L,250,420,HOR+1,26,15); isle(L,372,540,HOR+1,15,18)
    nn=noise(W+2,H,14,9,61); n2=noise(W+2,H,4,4,62); cx=66
    def top(x):
        u=(x-cx)/104.
        return 92+1.2*math.sin(x*.4) if abs(u)<.5 else 92+(abs(u)-.5)**1.2*120+6*(nn[3,x]-.5)
    for x in range(0,236):
        y0=min(top(x),HOR-(6 if x<214 else max(0,6-(x-214)/3)))
        for y in range(int(y0),213 if x<212 else HOR+max(1,int(8-(x-212)*.4))):
            d=y-y0; v=nn[y,x]*.7+n2[y,x]*.3; sl=(x-cx)/104.
            if d<2: c=FAR+(5 if sl<.5 else 3)
            elif abs(sl)<.56 and d<12+9*nn[40,x]:
                l=4 if sl<.28 else 2; c=FAR+l-(1 if (int(d)%5==4) or ((x+int(d)//5*4)%9==0) else 0)
            else:
                l=(.62-sl*.4)+(v-.5)*.9-d*.004; c=FTR+(3 if l>.9 else 2 if l>.55 else 1 if l>.2 else 0)
                if v>.70 and d<60: c=FAR+(3 if sl<.3 else 1)
            L.px(x,y,c)
    temple(L,26,90); cypress(L,16,97,16); cypress(L,128,104,17); house(L,112,98,11,10,72,2,FAR,4)
    return L
def hcity():
    L=Lay(); r=np.random.RandomState(23)
    for q,(y,c,(a,b),h) in enumerate([(118,FAR,(-4,142),12),(132,FAR,(-4,166),14),(146,FAR,(-4,184),15),(160,CIT,(-6,196),17),(176,CIT,(-6,204),19)]):
        x=a+r.randint(0,6)
        while x<b:
            w=r.randint(12,19); yy=y+r.randint(-3,4); k=r.rand()
            if k<.15: cypress(L,x+5,yy+5,16+r.randint(0,9)); x+=8; continue
            if k<.25: bush(L,x+8,yy+4,18,12,q*50+x); x+=13; continue
            house(L,x,yy+10,w,h+r.randint(0,9)+8,r.randint(1,9999),[0,1,1,2,2][r.randint(0,5)],c,4 if c==FAR else 6); x+=w+r.randint(3,7)
    # the ship sheds: one gable beside the other, the old war harbour
    for i in range(9):
        x=i*24-8; y=206
        L.rect(x,y-18,24,18,CIT+1); L.rect(x+3,y-15,16,15,CIT+0); L.vl(x,y-18,18,CIT+5); L.vl(x+1,y-18,18,CIT+4); L.vl(x+21,y-18,18,CIT+2)
        for q in range(25):
            e=round(8*(1-abs(q-12)/12)); L.vl(x+q,y-18-e,e+1,CIT+4); L.px(x+q,y-19-e,RUF+(3 if q<=12 else 2)); L.px(x+q,y-18-e,RUF+(2 if q<=12 else 1)); L.px(x+q,y-18,CIT+(5 if q<20 else 3))
        L.rect(x+11,y-23,2,2,CIT+1)
        L.px(x+10,y-5,K.RUF+1); L.hl(x+7,y-4,8,RUF+0); L.hl(x+8,y-3,6,RUF+0); L.rect(x+3,y-2,17,2,DSE+0)
    L.rect(0,206,210,3,CIT+4); L.hl(0,206,212,CIT+5); L.hl(0,208,211,CIT+2); L.rect(0,209,209,3,CIT+1)
    for y in range(212,H):         # the still basin: the sheds stand in it upside down
        d=y-212
        for x in range(0,W):
            sw=round(1.5*math.sin(y*.9+x*.05)); k=(x+sw+8)%24; v=h2(x//(6+d//5),y,41); hill=x<212-d*.5
            c=DSE+(0 if hill else 1)
            if hill and d<15 and (k<3 or k>20) and y%3: c=CIT+2
            elif hill and d<4: c=CIT+1
            if v>.90: c=DSE+(1 if hill else 2)
            elif v<.10 and not hill: c=DSE
            if L.im[y,x]<0 or d>=0: L.px(x,y,c)
    return L
import kit as K
def sea_near(L,t,y0,x0=0,x1=W):
    """strokes of turquoise, long near the eye, short far away; the sun lies on their backs"""
    for y in range(y0,H):
        d=y-y0; b=5 if d<3 else 4 if d<16 else 3 if d<38 else 2 if d<62 else 1 if d<90 else 0
        for x in range(x0,x1):
            s=7+d*.25; row=d//3; a=x+row*13+2.2*math.sin(2*math.pi*t/T+row*1.7); k=int(a//s); u=(a/s)%1; v=h2(k,row,77); c=b
            m=math.sin(2*math.pi*(t/T)+v*6.28); q=d%3
            if v<.30 and q==1 and .1<u<.9: c=b-1
            if v>.66 and q==0 and abs(u-.5)<.22+.2*m: c=min(7,b+1)
            if v>.84 and q==1 and abs(u-.5)<.12+.22*m: c=min(7,b+2)
            if v>.93 and q==0 and m>.55 and abs(u-.5)<.2 and d<56: c=7
            L.px(x,y,SEA+max(0,c))
def foam(L,t,x0,x1,y,seed):
    for x in range(x0,x1):
        v=.5+.5*math.sin(x*.5+2*math.pi*t/T+2*math.sin(x*.13+seed)); 
        if v>.25: L.px(x,y,SEA+7)
        if v>.7: L.px(x,y+1,SEA+6)
        if v<.35: L.px(x,y+2,SEA+6)
def crate(L,x,y,w,h,s=0,mark=None):
    L.rect(x,y-h,w,h,WOO+5)
    for j in range(y-h,y,5): L.hl(x,j,w,WOO+6); L.hl(x,j+4,w,WOO+4)
    for c in(x,x+w-3): L.rect(c,y-h,3,h,WOO+6); L.vl(c,y-h,h,WOO+7 if c==x else WOO+5); L.vl(c+2,y-h,h,WOO+4); L.px(c+1,y-h+2,BRO+6); L.px(c+1,y-3,BRO+6)
    L.hl(x,y-h,w,WOO+7); L.hl(x,y-1,w,WOO+3)
    if s:
        n=w-6
        for i in range(h-2): L.px(x+3+i*n//(h-2),y-2-i,WOO+7); L.px(x+4+i*n//(h-2),y-2-i,WOO+6); L.px(x+5+i*n//(h-2),y-2-i,WOO+3)
def rope(L,x0,y0,x1,y1,sag,c=None,dark=True):
    c=CLO if c is None else c; n=int(abs(x1-x0)+abs(y1-y0)+2*sag)+2
    for i in range(n):
        u=i/(n-1); x=x0+(x1-x0)*u; y=y0+(y1-y0)*u+4*sag*u*(1-u); L.px(x,y,WOO+(7 if (i//2)%2 else 5))
def coil(L,x,y):
    for j,(w,c) in enumerate([(15,6),(15,4),(14,7),(14,5),(12,7),(12,4)]): 
        L.hl(x-w//2,y-1-j,w,WOO+c); 
        for i in range(x-w//2+(j%2),x-w//2+w,3): L.px(i,y-1-j,WOO+max(3,c-2))
    L.hl(x-3,y-6,6,WOO+2)
def bollard(L,x,y):
    L.rect(x-3,y-11,7,11,MAR+6); L.vl(x-3,y-11,11,MAR+7); L.vl(x+3,y-11,11,MAR+4); L.rect(x-4,y-13,9,3,MAR+6); L.hl(x-4,y-13,9,MAR+7); L.hl(x-4,y-11,9,MAR+4); L.rect(x-3,y-7,7,2,BLU+5)
def crane(L,t,x,y):
    """two legs, a pulley, a windlass: amphoras swing over the water"""
    hx,hy=x+56,y-124
    for a,w in((0,3),(20,3)):
        L.line(x+a+1,y,hx-3+a*.25,hy+3,WOO+3,3); L.line(x+a,y,hx-4+a*.25,hy+3,WOO+6,2); L.line(x+a,y,hx-4+a*.25,hy+3,WOO+7)
    for u in(.36,.74):
        ya=y-(y-hy)*u; xa=x+(hx-4-x)*u; xb=x+20+(hx+1-x-20)*u; L.line(xa-2,ya,xb+2,ya,WOO+4,3); L.line(xa-2,ya-1,xb+2,ya-1,WOO+7)
    for q in range(5): L.line(hx-7,hy+5+q,hx+3,hy+4+q,CLO+(6 if q%2 else 4))
    # windlass
    L.rect(x+2,y-22,26,5,WOO+5); L.hl(x+2,y-22,26,WOO+7); L.hl(x+2,y-18,26,WOO+3); 
    for i in range(8,22,2): L.vl(x+i,y-22,5,WOO+6 if i%4 else WOO+4)
    for a in(-6,6): L.line(x+30-a*.5,y-20-a,x+30+a*.5,y-20+a,WOO+7); L.line(x+30-a,y-20+a*.5,x+30+a,y-20-a*.5,WOO+5)
    rope(L,hx-34,hy+70,hx,hy+4,0); L.line(x-34,y,hx-2,hy+2,CLO+4)
    L.ell(hx,hy+4,4.4,4.4,BRO+5); L.ell(hx-.6,hy+3.4,2.8,2.8,BRO+6); L.px(hx,hy+4,BRO+2); L.px(hx-3,hy+2,BRO+7)
    s=1.6*w_(t,1); ly=hy+52
    for j in range(8,45): L.px(round(hx+s*(j/52)),hy+j,CLO+(6 if j%3 else 3))
    o=Lay(40,50); 
    for i,ax in enumerate((9,20,31)): amphora(o,ax,34+(i==1)*3,1,[TER,GLD,TER][i])
    for a in(0,1,38,39): o.line(19.5,0,a,35,CLO+(6 if a<20 else 4))
    o.rect(18,0,4,3,BRO+6)
    o.rect(0,35,40,3,WOO+6); o.hl(0,35,40,WOO+7); o.hl(0,37,40,WOO+3); o.vl(1,14,22,WOO+4); o.vl(38,14,22,WOO+4)
    L.over(o,round(hx+s)-19,ly-8)
def warehouse(L,t):
    w=78; top=158
    wall(L,0,top+32,w,G,LIM,71); 
    tiles(L,-4,top,w+8,14,None,13); L.rect(0,top+14,w+3,4,MAR+6); L.hl(0,top+14,w+3,MAR+7); L.hl(0,top+17,w+3,MAR+3); frieze(L,0,top+18,w,11,8,2); L.rect(0,top+29,w,4,MAR+6); L.hl(0,top+32,w,MAR+4); L.vl(w-1,top+33,G-top-33,LIM+4)
    # wide door, sacks and jars inside
    L.rect(20,G-46,40,46,WOO+1); L.rect(16,G-50,48,5,MAR+6); L.hl(16,G-50,48,MAR+7); L.hl(16,G-46,48,MAR+4); L.rect(16,G-45,4,45,MAR+5); L.rect(60,G-45,4,45,MAR+4)
    L.rect(0,G-14,16,14,RED+5); L.rect(64,G-14,w-64,14,RED+5); L.hl(0,G-14,16,GLD+6); L.hl(64,G-14,w-64,GLD+6)
    for i,x in enumerate((26,38,50)): amphora(L,x,G,2)
    for i,x in enumerate((32,45)): amphora(L,x,G-18,1)
    L.app(L.box(20,G-45,40,45),SHADE)
    hanglamp(L,40,G-45,t)
    edge=205+(XX)*.10; L.app((XX<w)&(YY>edge)&(YY<G)&~L.box(20,G-45,40,45),SHADE)
def quay(L):
    x1=214
    ashlar(L,0,G+15,x1,WL-G+30,LIM,4,13,30,31); L.rect(0,G,x1,5,MAR+6); L.hl(0,G,x1,MAR+7); L.hl(0,G+1,x1,MAR+7); L.hl(0,G+4,x1,MAR+4); L.hl(0,G+3,x1,MAR+5)
    for i in range(9,x1,23): L.vl(i,G+1,4,MAR+4); L.vl(i+1,G+1,3,MAR+7)
    meander(L,0,G+5,x1,RED+5,GLD+6); wear(L,0,G+5,x1,9,37,.10); L.hl(0,G+14,x1,MAR+3)
    L.vl(x1-1,G+1,40,MAR+4); L.vl(x1-2,G+5,40,LIM+3)
    nn=noise(W,60,5,4,41)
    for x in range(x1):
        for y in range(WL-5,WL+20):
            if nn[y-WL+6,x]*9+ (y-WL)>3.5: L.px(x,y,OLI+(2 if nn[(y*3)%60,x]>.5 else 3))
    for x in(60,140,196):
        for a in range(0,13):
            an=a/12*6.28; L.px(x+4*math.cos(an),G+20+4*math.sin(an),BRO+(6 if an>3 else 3))
        L.rect(x-1,G+14,3,3,BRO+5)
    sh=(YY>=G)&(XX<x1)&((XX-(YY-G)*1.0<96)|(YY>G+14)); L.app(sh,SHADE); L.im[G,:96]=MAR+5; L.im[G+1,:96]=MAR+3
SH0=232
def deck(x):
    """height of the deck under his feet"""
    if x<258: return 214
    if x<270: return 218
    if x<420: return 222
    return 217
def prof(x):
    """the sheer of the ship: rises at both ends"""
    if x<262: return 222-((262-x)/30.)**2*26
    if x>412: return 222-((x-412)/44.)**2*30
    return 222
def octo(L,cx,cy,c,c2,t):
    """painted on the sail as on an old vase: round head, two great eyes, eight arms that end in curls"""
    def arm(pts,sg):
        n=90; P_=[(cx+sg*a,cy+b) for a,b in pts]; m=len(P_)-1
        for i in range(n):
            u=i/(n-1)*m; k=min(m-1,int(u)); f=u-k; p0,p1,p2,p3=P_[max(0,k-1)],P_[k],P_[k+1],P_[min(m,k+2)]
            g=lambda q:.5*(2*p1[q]+(p2[q]-p0[q])*f+(2*p0[q]-5*p1[q]+4*p2[q]-p3[q])*f*f+(3*p1[q]-p0[q]-3*p2[q]+p3[q])*f**3)
            x,y=g(0),g(1); w=4 if i<n*.25 else 3 if i<n*.6 else 2
            for a in range(w):
                for b in range(w): L.px(x-w/2+a,y-w/2+b,c if (a<w-1 and sg<0) or b<1 or w<3 else c2)
            if w>2 and i%7==3: dots.append((x,y+w/2-1))
    dots=[]
    for sg in(-1,1):
        arm([(4,3),(14,2),(24,-4),(32,-14),(31,-23),(24,-24),(22,-18),(26,-16)],sg)
        arm([(5,5),(17,8),(30,5),(41,-1),(45,5),(41,11),(36,8)],sg)
        arm([(4,7),(13,15),(25,17),(36,22),(36,30),(29,31),(28,25)],sg)
        arm([(2,8),(5,18),(11,27),(10,36),(4,38),(3,33)],sg)
    for j in range(-22,9):
        w=round(9.5*math.sqrt(max(0,1-((j+11)/11.)**2))) if j<-6 else round(8.5-(j+6)*.30)
        for i in range(-w,w+1): L.px(cx+i,cy+j,c if i<w*.45 else c2)
    for x,y in dots: L.px(x,y,CLO+6)
    for s in(-5,5): L.ell(cx+s,cy-2,3.1,3.1,CLO+7); L.ell(cx+s,cy-2,1.3,1.3,MAR+0)
    for a in(-4,0,4): L.px(cx+a,cy-14,CLO+6)
def sail(L,t,x0,x1,y0,y1):
    br=w_(t,1)*1.0
    for y in range(y0,y1+14):
        u=(y-y0)/(y1-y0); bulge=math.sin(min(1,u)*math.pi)*5; a=x0-bulge*.4+ (6*(u) if u>0 else 0); b=x1+bulge-2*u
        for x in range(int(a),int(b)):
            v=(x-a)/(b-a); low=y1+ 9*math.sin(v*math.pi)+br*math.sin(v*6)
            if y>low: continue
            f=math.sin(v*math.pi*6+math.sin(u*3)*.8+br*.5); l=6 if f>-.45 else 5
            if f>.82: l=7
            if v>.86: l=min(l,5)
            if v>.95: l=4
            if u<.05: l=5
            c=CLO
            if v<.13 or v>.87 : c=RED
            elif .17<v<.20 or .80<v<.83: c=RED
            if y>low-2: c=GLD; l=min(l,6)
            L.px(x,y,c+l)
        # bolt ropes
    octo(L,(x0+x1)//2+1,y0+50,BLU+4,BLU+3,t)
    for i in(1,5):
        xx=round(x0+(x1-x0)*i/6)
        for y in range(y0,y1+6,1): 
            if y%4<2 and CLO<=L.at(xx,y)<CLO+8: L.px(xx,y,CLO+4)
def ship(L,t,bob):
    dy=bob; S=Lay(); y_=lambda y:y
    x0,x1=228,466
    # hull
    for x in range(x0,x1):
        top=round(prof(x)); u=(x-x0)/(x1-x0); cut=WL+12
        if x<250: cut=min(cut,round(236+((x-x0)/22.)**.6*50))       # the round stern
        if x>444: cut=min(cut,round(WL+12-((x-444)/22.)**2*46))
        for y in range(top,cut):
            d=y-top
            if d<2: c=WOO+(7 if d==0 else 5)
            elif d<11: c=None
            elif d<13: c=GLD+(6 if d==11 else 4)
            elif d<18: c=RED+(6 if d==13 else 5 if d<17 else 4)
            elif d<20: c=WOO+(7 if d==18 else 4)
            else:
                k=(d-20)%6; v=h2((x+((d-20)//6)*17)//34,(d-20)//6,3); l=3 if v>.35 else 2; c=WOO+l
                if k==0: c=WOO+4
                elif k==5: c=WOO+1
                if (x+((d-20)//6)*17)%34==0: c=WOO+1
            if c is not None: S.px(x,y,c)
    K1=["..XXXX....",".XX..XX...","XX.X..X...","X..XX.....","X...X....X","XX......XX","XXXXXXXXXX"]
    for x in range(x0,x1):
        top=round(prof(x))
        for j in range(9):
            f=1<=j<=7 and K1[j-1][x%10]=='X'; S.px(x,top+2+j,CLO+(6 if j<5 else 5) if f else BLU+(5 if j else 4))
    # oar holes, every second with its oar drawn in
    for i,x in enumerate(range(282,410,16)): S.rect(x,prof(x)+22,4,3,WOO+0); S.hl(x-1,prof(x)+21,6,BRO+6); S.px(x+5,prof(x)+22,BRO+3)
    # the stem curls back, the ram under it
    def curl(pts,w0,w1,c):
        n=70
        for i in range(n):
            u=i/(n-1)*(len(pts)-1); k=min(len(pts)-2,int(u)); f=u-k; g=f*f*(3-2*f); x=pts[k][0]+(pts[k+1][0]-pts[k][0])*f; y=pts[k][1]+(pts[k+1][1]-pts[k][1])*f; w=w0+(w1-w0)*i/(n-1)
            for a in range(round(w)):
                S.px(x-w/2+a,y,c+(7 if a==0 else 6 if a<w*.45 else 5 if a<w*.8 else 3)); S.px(x-w/2+a,y+1,c+(7 if a==0 else 6 if a<w*.45 else 5 if a<w*.8 else 3))
    curl([(461,214),(467,200),(471,186),(471,174),(467,165),(459,162),(454,167),(456,172)],7,3,GLD)
    curl([(461,216),(466,202),(469,190)],3,2,RED)
    for q,(a,b) in enumerate(((-9,-2),(-4,0),(1,2),(6,4))):       # the fan of the stern
        curl([(233+q*1.5,206),(229+q*2,192),(228+q*3,180-q*1),(232+q*5,168+q*2),(240+q*6,162+q*4),(246+q*5,165+q*5)],3,2,GLD if q%2==0 else RED)
    S.ell(232,200,3.2,3.2,GLD+6); S.ell(231.4,199.4,1.6,1.6,GLD+7)
    # the eye
    ex,ey=437,239
    for i in range(-10,11):
        h=5.6*(1-(i/10.5)**2)
        for j in range(-6,7):
            if abs(j)<=h: S.px(ex+i,ey+j,CLO+(7 if j<2 else 6))
            if h-1<abs(j)<=h+1: S.px(ex+i,ey+j,WOO+0)
    S.hl(ex+9,ey,5,WOO+0); S.hl(ex-14,ey,5,WOO+0); S.ell(ex+1,ey,4.2,4.2,BLU+5); S.ell(ex+1,ey,2.3,2.3,WOO+0); S.rect(ex-1,ey-2,2,2,CLO+7)
    for i in range(-11,12): S.px(ex+i,ey-8+round((i/11)**2*3),RED+6); S.px(ex+i,ey-9+round((i/11)**2*3),RED+5)
    # steering oar
    S.line(266,206,277,266,WOO+6,3); S.line(265,206,276,266,WOO+7); S.poly([(273,250),(282,248),(287,283),(277,284)],WOO+5); S.line(273,250,277,284,WOO+7); S.line(278,254,282,282,RED+5,2); S.rect(264,224,10,3,GLD+6)
    # violet shade gathers under the belly
    S.app((YY>244+(XX-SH0)*.045)&(XX>x0)&~((XX>424)&(XX<452)&(YY<250)),SHADE)
    for i in range(34):             # bronze ram: three blades
        h=10-i*.16; y=258+i*.10
        for j in range(round(h)): S.px(446+i,y-h/2+j,GLD+(7 if j==0 else 6 if j<3 else 5 if j<h*.55 else 3 if j<h-1 else 1))
        if i>20: S.px(446+i,y-1,GLD+1); S.px(446+i,y+2,GLD+1)
    for a in(450,451,462): S.vl(a,254,9,GLD+4); S.px(a,254,GLD+7)
    # deck things
    L.over(S,0,dy)
def rig(L,t,bob):
    S=Lay(); mx=345
    for y in range(34,223):
        for i in range(5): S.px(mx-2+i,y,WOO+[7,6,5,4,3][i])
        if y%19<3: S.hl(mx-2,y,5,WOO+(4 if y%19 else 7))
    rope(S,mx,42,236,206,0); rope(S,mx,42,464,196,0); rope(S,mx,44,296,222,0); rope(S,mx,44,402,222,0)
    sail(S,t,276,420,64,160)
    for x in range(266,431): 
        y=62+round(abs(x-348)/82.*3); 
        for j in range(4): S.px(x,y+j,WOO+[7,6,5,3][j])
        if x%14==0: S.vl(x,y,5,CLO+5); S.vl(x+1,y,5,CLO+3)
    # crow's nest, pennant
    S.rect(mx-7,46,15,8,WOO+5); S.hl(mx-8,46,17,WOO+7); S.hl(mx-7,53,15,WOO+3); S.rect(mx-7,49,15,2,RED+5)
    for i in range(24):
        o=round(1.6*math.sin(i*.35-2*math.pi*t/T*3)*min(1,i/8)); h=max(1,7-i//4)
        for j in range(h): S.px(mx+3+i,34+o+j+i//9,RED+(6 if j<h*.4 else 5)); 
    S.ell(mx,33,2.6,2.6,GLD+6); S.px(mx-1,32,GLD+7)
    L.over(S,0,bob)
def plank(L,t,bob):
    x0,y0,x1,y1=190,G,262,214+bob; n=x1-x0
    for i in range(n+1):
        y=y0+(y1-y0)*i/n; 
        for j,c in enumerate((WOO+7,WOO+6,RED+5,RED+5,GLD+6,WOO+3)): L.px(x0+i,round(y)+j,c if not(j in(2,3) and i%8<2) else GLD+6)
        if i%8==4: L.px(x0+i,round(y)-1,WOO+7); L.px(x0+i+1,round(y)-1,WOO+5)
def plank_y(x,bob=0): return round(G+(214+bob-G)*(x-190)/72.)-0
def hworld(t,ppl=True):
    L=Lay(); bob=round(w_(t,1,.6)*1.0)
    sea_near(L,t,WL-22,206,W)
    # his image in the water
    rig(L,t,bob)
    ship(L,t,bob)
    for x in range(222,478):       # the hull's dark picture in the water, broken by the waves
        for y in range(WL+1,WL+46):
            d=y-WL; e=math.sin(y*1.1+2*math.sin(x*.05+2*math.pi*t/T)+x*.02); a=max(0,(238+d*.35-x))*.9+max(0,(x-462+d*.35))*.9
            v=L.at(x,y); w=SEA<=v<SEA+8
            if not w: L.px(x,y,SEA+(1 if e>-.2 else 3))
            elif d+a<40+e*6 and e>-.35+d*.012+a*.05: L.px(x,y,SEA+max(0,v-SEA-2))
    foam(L,t,234,462,WL+bob*0,2)
    for x in range(216,234): 
        if h2(x//2,1,4)>.4: L.px(x,WL,SEA+6)
    # cargo on deck
    amphora(L,412,222+bob,1); amphora(L,402,222+bob,1); crate(L,300,222+bob,14,11); 
    quay(L); sea2=Lay(); sea_near(sea2,t,WL-22,0,216); m=(sea2.im>=0)&(XX<214)&(YY>=WL+4); L.im[m]=sea2.im[m]; foam(L,t,0,214,WL+3,5)
    m2=(YY>WL+5)&(YY<WL+24+2*np.sin(XX*.3))&(XX<214-(YY-WL)*.4)&(L.im>=SEA)&(L.im<SEA+8); L.im[m2]=np.maximum(SEA,L.im[m2]-1)
    warehouse(L,t)
    crane(L,t,112,G)
    rope(L,196,G-8,238,WL-26+bob,7); bollard(L,182,G); 
    crate(L,84,G,20,18,1); crate(L,104,G,15,13); crate(L,87,G-18,15,13); amphora(L,80,G,1) if 0 else None
    L.app((XX<108-(G-YY)*.5)&(XX>=78)&(YY>G-32)&(YY<G),SHADE)
    coil(L,166,G)
    plank(L,t,bob)
    return L,bob
def hpeople(L,t,bob,hero=True,fr=0):
    th=PP.thief((t*11.43)%8 if fr else 2); th.put(L,292,222+bob)
    PP.knife().put(L,332,222+bob); PP.pirate(t*2*math.pi/T).put(L,377,222+bob,True)
    if hero:
        hx=203; hy=plank_y(hx,bob); c=HR.Cape(); i=int(t/.07+2)%8
        for k in range(160): c.t=t+k/120.-160/120. if 0 else c.t; c.step(hx-(159-k)*110/120.,hy,1,(lambda r:[r[0]-(159-k)*110/120.,r[1]])(HR.root('run',i,hx,hy)),110)
        HR.put(L,'run',i,hx,hy,c)
def hgulls(L,t,dy):
    for i in range(6):
        a=2*math.pi*(t/T+i*.17); gull(L,226+54*math.cos(a)+i*5,96+20*math.sin(a)+i*5*math.cos(i*2)-dy,t*2+i*.3,CLO+6 if i%2 else CLO+5)
HVY=.86
def hcompose(t,camx=0,camy=0,vw=W,vh=320,ppl=True,st={}):
    if 'far' not in st: st['far']=hfar(); st['city']=hcity()
    O=Lay(W,H); s=sky(t,hor=HOR,seed=3,glint=(214,W))
    vy=int(camy*HVY); O.over(s,0,-vy); O.over(st['far'],-int(camx*.2),-vy); O.over(st['city'],-int(camx*.35),-vy); hgulls(O,t,int(camy*.5))
    w,bob=hworld(t,ppl); 
    if ppl: hpeople(w,t,bob,True,1)
    motes(w,t,24,84,210,200,250,8)
    F=Lay(vw,vh); O.over(w,-camx,-camy); F.im=O.im[:vh,:vw]; return F
if __name__=='__main__':
    im=img(hcompose(.2)); im.save('h.png'); im.resize((1440,960),0).save('h3.png')

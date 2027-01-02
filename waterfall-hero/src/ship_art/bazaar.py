from backs import *
import people as PP, sys
G=252; TER_Y=220
T=4.0                                     # seconds in the loop
w_=lambda t,n=1,p=0: math.sin(2*math.pi*n*t/T+p)
def far():
    L=Lay()
    isle(L,352,520,171,22,5); isle(L,-20,60,171,26,9); ship_far(L,352,186)
    # the temple hill: bare rock on the sunny side, olive below
    nn=noise(W+2,H,14,9,31); n2=noise(W+2,H,4,4,32); cx=146
    def top(x):
        u=(x-cx)/104.; 
        if abs(u)<.56: return 84+1.2*math.sin(x*.4)
        return 84+ (abs(u)-.56)**1.25*190+6*(nn[3,x]-.5)
    for x in range(0,W):
        y0=top(x)
        for y in range(int(y0),H):
            d=y-y0; v=nn[y,x]*.7+n2[y,x]*.3; slope=(x-cx)/104.
            if d<2: c=FAR+(5 if slope<.5 else 2)
            elif abs(slope)<.62 and d<16+10*nn[40,x]:       # wall of the height: big blocks
                l=4 if slope<.28 else 2; c=FAR+l
                if (int(d)%5==4) or ((x+int(d)//5*4)%9==0): c-=1
                if v>.72: c=FAR+l+1 if l==4 else c
            else:
                l=(.62-slope*.5)+(v-.5)*.9-d*.004; c=FTR+(3 if l>.9 else 2 if l>.55 else 1 if l>.2 else 0)
                if v>.70 and d<50: c=FAR+(3 if slope<.2 else 1)
            L.px(x,y,c)
    temple(L,104,82)
    house(L,78,90,14,13,71,1,FAR,4); house(L,212,92,11,10,72,2,FAR,4); cypress(L,96,88,15); cypress(L,206,90,18); cypress(L,228,104,14); cypress(L,70,98,13)
    return L
def ship_far(L,x,y):
    L.hl(x-7,y,15,CIT+0); L.hl(x-5,y+1,11,CIT+0); L.px(x-8,y-1,CIT+0); L.px(x+8,y-1,CIT+0); L.vl(x,y-13,13,CIT+1)
    for j in range(9): L.hl(x-5,y-12+j,11,CLD+(3 if j<2 else 2 if j<7 else 1))
def city():
    L=Lay(); r=np.random.RandomState(8)
    # rows from the hill down to the street
    rows=[(112,FAR,(60,232),11),(124,FAR,(28,262),13),(138,FAR,(0,284),15),(152,CIT,(-8,296),17),(170,CIT,(-8,300),20),(196,CIT,(-10,306),26),(226,CIT,(-10,312),32),(262,CIT,(-10,330),34)]
    for q,(y,c,(a,b),h) in enumerate(rows):
        x=a+r.randint(0,6)
        while x<b:
            w=r.randint(12,20)+(4 if c==CIT else 0); yy=y+r.randint(-3,4); k=r.rand()
            if k<.15: cypress(L,x+5,yy+3,16+r.randint(0,9)+(6 if c==CIT else 0)); x+=8; continue
            if k<.27: bush(L,x+8,yy+4,18,12,q*50+x); x+=13; continue
            house(L,x,yy+(14 if c==CIT else 8),w,h+r.randint(0,9)+(14 if c==CIT else 8),r.randint(1,9999),[0,0,1,1,2][r.randint(0,5)],c,4 if c==FAR else 6); x+=w+r.randint(3,7)
            if r.rand()<.3: bush(L,x,yy+5,13,8,q*70+x)
    return L
# ------------------------------------------------------------ the near world
def ground(L,x0,x1,y,seed=0,band='key'):
    """the painted kerb, and the city under it"""
    w=x1-x0
    yy=y+14; k=0; H2=H-yy
    ashlar(L,x0,yy,w,16,LIM,4,16,34,seed+1); ashlar(L,x0,yy+16,w,18,LIM,3,18,40,seed+2); ashlar(L,x0,yy+34,w,H2,LIM,2,20,46,seed+3)
    L.rect(x0,y,w,5,MAR+6); L.hl(x0,y,w,MAR+7); L.hl(x0,y+1,w,MAR+7); L.hl(x0,y+4,w,MAR+4); L.hl(x0,y+3,w,MAR+5)
    for i in range(x0-int(h2(seed,1)*20),x1,23): 
        if i>=x0: L.vl(i,y+1,4,MAR+4); L.vl(i+1,y+1,3,MAR+7)
    (meander if band=='key' else waves)(L,x0,y+5,w); wear(L,x0,y+5,w,9,seed+4,.10,MAR+5)
    L.hl(x0,y+14,w,MAR+3); L.hl(x0,y+15,w,LIM+6)
def under(L,x0,x1,y,seed):
    """below the street: an older street. fallen drums, jars, a drain with the sky in it, roots"""
    r=np.random.RandomState(seed)
    for dx,w in((92,46),(286,46),(430,46)):        # drain arches
        cx=dx+w//2; cy=y+42
        for yy in range(y+18,y+64):
            for xx in range(dx,dx+w):
                u=(xx-cx+.5)/(w/2); v=(yy-cy)/(w/2); d=math.hypot(u,v) if yy<cy else abs(u)
                if d<.78: L.px(xx,yy,MAR+0 if yy<y+56 else SEA+(1 if h2(xx//5,yy,3)<.75 else 3))
                elif d<=1: 
                    a=int((math.atan2(v,u)*6)) if yy<cy else int(yy/7); L.px(xx,yy,LIM+(5 if a%2 else 4) if d<.95 else LIM+2)
        L.hl(dx+5,y+56,w-10,SEA+5)
    for cx in(115,309,453):                      # deeper in the drain: the far end, lit from the sea
        for yy in range(y+34,y+56):
            for xx in range(cx-9,cx+9):
                u=(xx-cx+.5)/9; v=(yy-y-44)/9
                if (math.hypot(u,v) if v<0 else abs(u))<1: L.px(xx,yy,SEA+(2 if v<.2 else 3)) 
                if (math.hypot(u,v) if v<0 else abs(u))<.55: L.px(xx,yy,SEA+(4 if v<.2 else 5))
    for x in range(x0,x1,1):
        if r.rand()<.05:
            n=r.randint(4,15)
            for j in range(n): L.px(x+round(math.sin(j*.5+x)*.8),y+15+j,OLI+(4 if j<n*.5 else 3))
            for j in range(0,n,2): L.px(x+1+round(math.sin(j*.5+x)*.8),y+15+j,OLI+(6 if j<4 else 4))
def amphora(L,x,y,s=1,mat=None,seed=0,band=True):
    """y: foot. s 0 small, 1 normal, 2 tall"""
    mat=TER if mat is None else mat; prof={0:[2,2,2,3,4,4,4,4,3,3,2,2],1:[2,2,2,2,3,5,6,6,6,6,6,5,5,4,4,3,3,2,2],2:[3,3,2,2,2,3,5,7,7,8,8,8,8,8,7,7,6,6,5,5,4,4,3,3,2,2]}[s]; h=len(prof)
    for j,r in enumerate(prof):
        for i in range(-r,r):
            u=(i+r)/(2*r-1); l=5 if u<.12 else 7 if u<.3 else 6 if u<.5 else 5 if u<.72 else 4 if u<.88 else 3
            L.px(x+i,y-h+j,mat+l)
    L.hl(x-prof[0]-1,y-h,prof[0]*2+2,mat+6); L.hl(x-prof[0]-1,y-h,2,mat+7)
    if s:
        n={1:5,2:7}[s]; rr=prof[n+1]
        for j in range(1,n): L.px(x-4-(j>1),y-h+j,mat+6); L.px(x+3+(j>1),y-h+j,mat+4)
        L.px(x-3,y-h+1,mat+6);L.px(x+2,y-h+1,mat+4)
        if band:
            for j,c in((n+2,RED+5),(n+3,GLD+6),(n+4,GLD+6),(n+5,RED+5)):
                rr=prof[j]
                for i in range(-rr,rr): 
                    u=(i+rr)/(2*rr-1); q=c if u<.6 else c-1 if u<.85 else c-2
                    if c==GLD+6 and (x+i+(j&1))%3==0: q=RED+4
                    L.px(x+i,y-h+j,q)
def awning(L,x0,x1,yb,yf,t,a,b,ph=0,sw=8,val=7,slant=5):
    """cloth from the wall (yb) to the front pole (yf); stripes; the edge flutters"""
    n=(x1-x0)
    for y in range(yb,yf):
        u=(y-yb)/max(1,yf-yb); e=round(slant*(1-u)); X0,X1=x0+e,x1-e
        sag=0
        for x in range(X0,X1):
            s=int((x-X0)/(X1-X0)*(n/sw)); f=(x-X0)/(X1-X0)*(n/sw)-s; c=a if s%2==0 else b; l=6
            k=.5+.5*math.sin(f*6.28+ .8*math.sin(u*3+ph)); fold=w_(t,2,x*.11-u*2+ph)
            l=7 if fold>.72 and u<.8 else 6 if fold>-.75 else 5
            if u<.12: l=min(7,l+1) 
            L.px(x,y,c+l)
    for x in range(x0,x1):
        s=int((x-x0)/sw); f=(x-x0)%sw; c=a if s%2==0 else b; d=round(.9*w_(t,2,-x*.13+ph)); hh=val+d-(2 if f in(0,sw-1) else 1 if f in(1,sw-2) else 0)
        fold=w_(t,2,-x*.13+ph+1)
        for j in range(hh): L.px(x,yf+j,c+(5 if fold>0 else 4)-(1 if j>hh-2 else 0))
        L.px(x,yf,c+7)
        if hh>1: L.px(x,yf+hh-1,GLD+(6 if fold>-.3 else 5))
def pole(L,x,y0,y1,w=3,mat=None):
    mat=WOO if mat is None else mat
    for i in range(w): L.vl(x+i,y0,y1-y0,mat+(6 if i==0 else 5 if i<w-1 else 3))
    for y in range(y0+7,y1,11): L.px(x+1,y,mat+4)
def olive(L,x,y,t,blobs,seed=0,trunk=True,sc=1):
    if trunk:
        pts=[(x+4,y+1),(x+3,y-14),(x+7,y-26),(x+3,y-38),(x-4,y-52),(x-2,y-66),(x+2,y-92)]
        for i in range(len(pts)-1):
            (ax,ay),(bx,by)=pts[i],pts[i+1]
            for j in range(int(ay-by)+1):
                u=j/(ay-by); cx=ax+(bx-ax)*u; w=max(3,9-(y-(ay-j))*.085+(4*math.exp(-(y-(ay-j))/3.)) ); 
                for k in range(int(-w/2),int(w/2)+1):
                    q=(k+w/2)/w; tw=math.sin(q*9+(ay-j)*.28+math.sin((ay-j)*.11)*2); l=6 if q<.2 else 5 if q<.45 else 4 if q<.72 else 3
                    if tw>.55: l-=1
                    elif tw<-.8: l=min(7,l+1)
                    if h2(cx+k,(ay-j)//2,seed)>.9: l-=1
                    L.px(round(cx+k),round(ay-j),LIM+[0,0,0,1,2,3,5,6][l] if k>-w/2+1.2 else LIM+5)
        for a,b in(((x+4,y-40),(x+22,y-74)),((x+6,y-30),(x+38,y-76)),((x-3,y-60),(x-16,y-82))): L.line(*a,*b,LIM+2,3); L.line(a[0]-1,a[1],b[0]-1,b[1],LIM+4,1)
    lx,ly=-.55,-.83
    for bi,(bx,by,rx,ry) in enumerate(blobs):
        sx=round(.9*w_(t,1,bi*1.3)); nn=noise(int(rx*2+8),int(ry*2+8),4,3,seed+bi)
        for j in range(nn.shape[0]-1):
            for i in range(nn.shape[1]-1):
                dx,dy=(i-rx-3)/rx,(j-ry-3)/ry; d=dx*dx+dy*dy
                if d+(nn[j,i]-.5)*.9<1:
                    l=.52+.52*(dx*lx+dy*ly)+(nn[j,i]-.5)*.5; X,Y=round(bx+i-rx-3)+sx,round(by+j-ry-3)
                    L.px(X,Y,OLI+(1 if l<.22 else 2 if l<.36 else 3 if l<.48 else 4 if l<.62 else 5))
        rr=np.random.RandomState(seed*3+bi)
        for q in range(int(rx*ry*.42)):
            a=rr.rand()*6.28; d=rr.rand()**.6*1.06; X=bx+rx*d*math.cos(a)+sx; Y=by+ry*d*math.sin(a); l=.5+.5*(math.cos(a)*lx+math.sin(a)*ly)*d+rr.rand()*.25-.1; c=OLI+(7 if l>.98 else 6 if l>.78 else 5 if l>.58 else 4 if l>.42 else 2)
            k=rr.randint(0,3); fl=w_(t,2,rr.rand()*6.28)>.6
            if k==0: L.px(X,Y,c); L.px(X+1,Y-(1 if fl else 0),c); L.px(X+2,Y-1,c)
            elif k==1: L.px(X,Y,c); L.px(X+1,Y+(1 if fl else 0),c); 
            else: L.px(X,Y,c); L.px(X-1,Y+1,c); L.px(X-2,Y+(2 if fl else 1),c)
def window(L,x,y,w,h,shut=True,mat=None):
    L.rect(x-1,y-2,w+2,2,MAR+6); L.hl(x-1,y-2,w+2,MAR+7); L.rect(x,y,w,h,MAR+0); L.vl(x+w-1,y,h,MAR+1); L.rect(x-1,y+h,w+2,2,MAR+6); L.hl(x-1,y+h+1,w+2,MAR+4)
    if shut:
        for sx in(x-6,x+w+1):
            L.rect(sx,y,5,h,BLU+5); L.vl(sx,y,h,BLU+6); L.vl(sx+4,y,h,BLU+4)
            for j in range(y+2,y+h,3): L.hl(sx+1,j,3,BLU+4)
def door(L,x,y,w,h):
    L.rect(x-3,y-h-4,w+6,4,MAR+6); L.hl(x-3,y-h-4,w+6,MAR+7); L.hl(x-3,y-h-1,w+6,MAR+4); L.rect(x-2,y-h,2,h,MAR+6); L.rect(x+w,y-h,2,h,MAR+4)
    L.rect(x,y-h,w,h,WOO+5); 
    for i in range(0,w,4): L.vl(x+i,y-h,h,WOO+3)
    for yy in(y-h+4,y-h//2,y-5): 
        L.hl(x,yy,w,WOO+4)
        for i in range(2,w,4): L.px(x+i,yy,GLD+6)
    L.hl(x,y-h,w,WOO+2); L.hl(x,y-h+1,w,WOO+3)
def wall(L,x,y0,w,y1,mat,seed,dado=18):
    L.rect(x,y0,w,y1-y0,mat+6); nn=noise(w,y1-y0,16,10,seed); n2=noise(w,y1-y0,4,3,seed+1)
    v=nn*.7+n2*.3
    for j in range(y1-y0):
        for i in range(w):
            c=mat+6
            if v[j,i]>.70: c=mat+7
            elif v[j,i]<.28: c=mat+5
            L.px(x+i,y0+j,c)
    # where the plaster has gone: stones
    for j in range(y1-y0):
        for i in range(w):
            if nn[j,i]<.17 and n2[j,i]<.75:
                b=((j%5)==4) or ((i+(j//5)*5)%10==0); L.px(x+i,y0+j,LIM+(4 if b else 5))
def bronze(L,x,y):
    """a bronze warrior, feet at x,y: crest, round shield, spear. 46 high"""
    F=PP.Fig(); B=[BRO+1,BRO+2,BRO+4,BRO+5,BRO+6,BRO+7]; C=[BRO+0,BRO+1,BRO+2,BRO+3,BRO+5]
    F.L.line(F.ox+13,F.oy,F.ox+13,F.oy-50,BRO+6); F.L.line(F.ox+14,F.oy,F.ox+14,F.oy-49,BRO+3); F.poly([(13,-57),(15,-50),(11,-50)],B)
    F.limb(3,-20,5,-10,3.4,2.6,C); F.limb(5,-10,6,-2,2.5,1.8,C); F.limb(6,-1,9,-1,1.5,1.2,C)
    F.limb(-3,-20,-4,-10,3.6,2.8,B); F.limb(-4,-10,-5,-2,2.7,1.8,B); F.limb(-5,-1,-1,-1,1.6,1.2,B)
    F.poly([(-7,-25),(6,-25),(7,-17),(-8,-17)],B); F.limb(-1,-27,0,-35,5.6,6.4,B); F.limb(6,-36,11,-30,2.6,2.2,B); F.limb(11,-30,13,-35,2,2,B)
    F.ball(1,-43,4.4,5,B); F.poly([(-1,-42),(6,-42),(5,-37),(0,-37)],B); F.px(4,-43,BRO+0); F.px(5,-43,BRO+0); F.px(5,-42,BRO+0)
    F.poly([(-7,-36),(-7,-44),(-4,-50),(1,-52),(6,-51),(7,-49),(2,-49),(-2,-46),(-4,-42),(-5,-36)],[RED+4,RED+5,RED+6,RED+5])
    F.ball(-7,-27,8.5,9,B); F.ball(-7,-27,6.4,6.8,[BLU+3,BLU+4,BLU+5,BLU+6]); 
    for dx,dy in((0,-4),(0,-3),(0,-2),(0,-1),(0,0),(-1,1),(-2,2),(-3,3),(1,1),(2,2),(3,3),(-1,-3),(1,-3)): F.px(-7+dx,-27+dy,GLD+6)
    F.put(L,x,y)
def stall(L,t):
    """x 62-146"""
    # back of the stall: dark, goods hanging
    L.rect(66,200,78,G-200,WOO+1)
    for i in range(66,144,9): L.vl(i,200,G-200,WOO+0)
    for i,(x,l,c) in enumerate([(70,13,GLD),(76,10,RED),(81,14,OLI),(132,12,RED),(138,15,GLD)]):
        s=round(.7*w_(t,1,i)); L.vl(x,203,4,WOO+4)
        for j in range(l): 
            for k in range(-2,3):
                if abs(k)<=1+(j%3!=0): L.px(x+k+(s if j>l//2 else 0),207+j,c+(6 if k<0 else 5 if k<1 else 4)-(1 if j%3==2 else 0))
    pole(L,64,196,G,3); pole(L,143,196,G,3)
def counter(L,t):
    y=231
    L.rect(68,y,74,G-y,WOO+4); L.rect(67,y,76,3,WOO+6); L.hl(67,y,76,WOO+7); L.hl(67,y+2,76,WOO+4)
    # a painted cloth hangs over the front
    for x in range(74,137):
        d=round(1.0*math.sin(x*.42)+.6*w_(t,1,x*.1)); f=math.sin(x*.42+.5)
        for yy in range(y+2,y+15+d//1):
            j=yy-y-2; c=BLU+(6 if f>.45 else 5 if f>-.5 else 4)
            if j in(8,9): c=GLD+(6 if f>-.2 else 5); 
            if j==9 and (x%4)<2: c=RED+5
            if yy==y+14+d: c=GLD+(5 if x%2 else 7)
            L.px(x,yy,c)
    # fruit in baskets
    def heap(x,w,c,c2,seed):
        for j,n in enumerate([w,w-1,w-3,w-5]):
            for i in range(max(0,n)):
                X=x+i*3+j*1.5*(1)-0; 
                if n>0: 
                    q=c if h2(i,j,seed)<.72 else c2; L.rect(X,y-4-j*2,3,3,q+5); L.px(X,y-4-j*2,q+7); L.px(X+2,y-2-j*2,q+4)
        L.rect(x-1,y-2,w*3+2,2,WOO+6); 
        for i in range(x-1,x+w*3+1,2): L.px(i,y-1,WOO+4)
    heap(70,5,RED,TER,3); heap(88,5,GLD,OLI,5)
    # the bowl of coins
    L.art(125,y-5,["...o..o....",".oOoOoOoo..","oOoOOoOoOo.","bbbbbbbbbbb",".bBBBbbbb..","...bbbb...."],{'o':GLD+6,'O':GLD+7,'b':BRO+5,'B':BRO+7})
def coin(L,x,y,ph):
    k=int(ph*8)%4
    if k==0: L.rect(x-1,y-1,3,3,GLD+6); L.px(x-1,y-1,GLD+7); L.px(x+1,y+1,GLD+4); L.px(x,y,GLD+7)
    elif k==2: L.vl(x,y-1,3,GLD+7)
    else: L.rect(x,y-1,2,3,GLD+6); L.px(x,y-1,GLD+7)
def seat(L):
    """marble bench on lion feet"""
    y=G-14; a,b=3,37; w=b-a
    L.rect(a+2,y+5,w-4,9,MAR+0); L.rect(a,y,w,5,MAR+3); L.hl(a,y,w,MAR+6); L.hl(a,y+1,w,MAR+4); L.hl(a+1,y+4,w-2,MAR+1)
    L.rect(a+2,y+5,w-4,3,RED+2)
    for i in range(a+3,b-4,4): L.px(i,y+6,GLD+4); L.px(i+1,y+6,GLD+3)
    for x in(a+3,b-10): L.rect(x,y+8,7,6,MAR+2); L.vl(x,y+8,6,MAR+4); L.vl(x+6,y+8,6,MAR+1); L.hl(x-1,y+13,9,MAR+3)
def stoa(L,t):
    x0,x1=206,330; top=150
    # inside: a wall painted long ago
    L.rect(x0+4,186,x1-x0-8,G-186,RED+5)
    for x in range(x0+4,x1-4): 
        L.px(x,187,BLU+5); L.vl(x,188,4,BLU+5); L.px(x,192,GLD+6)
        L.vl(x,G-15,15,BLU+4); L.px(x,G-16,GLD+5)
    for x in range(x0+14,x1,28): L.vl(x+5,193,G-209,GLD+5); L.vl(x+6,193,G-209,RED+4)
    # painted figures on the back wall: horse, ship
    horse=["......XX.......","....XXXXX......","...XX.XXX......","......XXXXXXXX.","......XXXXXXXXX","......XXXXXXX.X",".....XX.X..XX..","....X...X..X.X.","...X....X.X...X"]
    L.art(226,206,horse,{'X':GLD+6}); L.art(282,206,horse,{'X':GLD+6}); L.app(L.box(x0+4,186,x1-x0-8,G-186),SHADE)
    L.app(L.box(x0+4,186,x1-x0-8,8),DIM)
    for i in range(5): column(L,x0+8+i*27,186,G,13)
    # beam, band, roof
    L.rect(x0,180,x1-x0,7,MAR+6); L.hl(x0,180,x1-x0,MAR+7); L.hl(x0,186,x1-x0,MAR+4); L.hl(x0,184,x1-x0,MAR+5)
    for x in range(x0+2,x1-3,16):
        for k in range(0,6,2): L.px(x+k,181,BLU+5)
    L.hl(x0,179,x1-x0,RED+5)
    frieze(L,x0,168,x1-x0,11,4,0)
    L.rect(x0-3,164,x1-x0+6,4,MAR+6); L.hl(x0-3,164,x1-x0+6,MAR+7); L.hl(x0-3,167,x1-x0+6,MAR+3)
    for x in range(x0-2,x1+2,4): L.rect(x,166,2,1,BLU+5)
    tiles(L,x0-4,top,x1-x0+8,14,None,3); L.vl(x1+3,top,14,TER+3)
def hanglamp(L,x,y,t,ph=0):
    """a small bronze lamp on a chain; its light lies on the painted wall behind it"""
    m=((XX-x)**2+((YY-y-9)*1.1)**2<(13+.8*w_(t,3,ph))**2); L.app(m&(L.im>=0)&(L.im<N8)&((L.im&7)<4)&(((XX-x)**2+(YY-y-9)**2<64)|(BAY<.5)),UP1)
    s=round(.8*w_(t,1,ph))
    for j in range(8): L.px(x+(s if j>4 else 0),y+j,BRO+(5 if j%2 else 3))
    L.hl(x-3+s,y+10,7,BRO+6); L.hl(x-2+s,y+11,5,BRO+4); L.px(x-3+s,y+10,BRO+7)
    f=w_(t,4,ph)>0; L.vl(x+s,y+7,3,GLD+7); L.px(x+s+(1 if f else -1),y+8,GLD+6); L.px(x+s+(0 if f else 1),y+6,TER+6); L.px(x+s+(1 if f else -1),y+9,TER+6)
def steps(L):
    n=4; ashlar(L,330,G-8,60,8,MAR,5,8,19,4,.3)
    for i in range(n):
        x=330+i*11; y=G-8*(i+1); w=394-x; ashlar(L,x,y,w,8,MAR,5,8,21,i+30,.3); L.hl(x,y,min(w,16) if i<3 else w,MAR+7); L.hl(x,y+1,min(w,14) if i<3 else w,MAR+6); L.vl(x,y+1,7,MAR+6)
        L.hl(x+1,y+3,11,RED+5); L.hl(x+1,y+4,11,RED+4)
        for k in range(x+2,x+11,3): L.px(k,y+3,GLD+6)
def terrace(L):
    x0=374
    ashlar(L,x0,TER_Y+15,W-x0,G-TER_Y-15,MAR,5,9,24,77); L.rect(x0,TER_Y,W-x0,5,MAR+6); L.hl(x0,TER_Y,W-x0,MAR+7); L.hl(x0,TER_Y+1,W-x0,MAR+7); L.hl(x0,TER_Y+4,W-x0,MAR+4)
    for i in range(x0+14,W,23): L.vl(i,TER_Y+1,4,MAR+4)
    meander(L,x0,TER_Y+5,W-x0,BLU+5,CLO+6); wear(L,x0,TER_Y+5,W-x0,9,91,.10); L.hl(x0,TER_Y+14,W-x0,MAR+3); L.vl(x0,TER_Y+1,14,MAR+7)
def righthouse(L,t):
    x0=392; y0=124
    wall(L,x0,y0+14,W-x0,TER_Y,ROS,55)
    L.rect(x0-4,y0,W,5,MAR+6); L.hl(x0-4,y0,W,MAR+7); L.hl(x0-4,y0+4,W,MAR+4); frieze(L,x0-2,y0+5,W,9,9,3); L.hl(x0-2,y0+14,W,MAR+6); L.hl(x0-2,y0+15,W,ROS+4); L.hl(x0-2,y0+16,W,ROS+4)
    window(L,412,y0+24,10,15); window(L,450,y0+24,10,15)
    for x in(407,445):   # pots on the sill
        pass
    L.vl(x0,y0+16,TER_Y-y0-16,ROS+7)
    # drying cloth on the roof, a jar, a vine roof
    for i,x in enumerate((400,436)): pole(L,x,y0-26,y0,2)
    L.line(401,y0-25,419,y0-22,WOO+5); L.line(419,y0-22,437,y0-25,WOO+5)
    for (x,w,c,h) in((404,13,GLD,15),(420,12,CLO,18)):
        for i in range(w):
            s=w_(t,2,i*.35+x); 
            for j in range(h+round(s*.8)):
                L.px(x+i+round(w_(t,2,i*.2+j*.15+x)*.6*j/h),y0-23+j+(1 if x<415 else 0),c+(7 if s>.5 else 6 if s>-.4 else 5)-(1 if j>h-3 else 0))
    amphora(L,452,y0,2); amphora(L,466,y0,1,None,0); 
def sidestall(L,t):
    y=TER_Y
    L.rect(404,186,66,y-186,WOO+1); pole(L,401,178,y,3); pole(L,470,178,y,3)
    for i,x in enumerate(range(408,468,8)):
        if i%2==0: 
            for j in range(3+i%3*2): L.ell(x+2,194+j*3,1.6,1.6,GLD+(6 if i<5 else 5))
        else:
            for j in range(12): L.hl(x,190+j,5,[RED,BLU,GLD][i%3]+(6 if j%4 else 4))
    L.rect(406,y-17,62,17,WOO+5); L.hl(405,y-17,64,WOO+7); L.hl(405,y-16,64,WOO+6); L.hl(405,y-15,64,WOO+3)
    for x in range(409,466,8): L.vl(x,y-14,14,WOO+4)
    for i,x in enumerate((412,422,432,442,452,461)): amphora(L,x,y-17,0,[TER,BLU,GLD][i%3])
def brazier(L,x,y,t):
    """a bronze lamp on three feet: here he comes back to life"""
    for a,b in((-5,-6),(5,6),(0,0)): L.line(x+a*.6,y-20,x+b,y,BRO+(6 if a<0 else 5 if a==0 else 4)); 
    L.hl(x-4,y-9,9,BRO+5); L.rect(x-6,y-24,13,3,BRO+5); L.hl(x-7,y-25,15,BRO+7); L.rect(x-4,y-21,9,2,BRO+4)
    flame(L,x,y-25,t)
def flame(L,x,y,t,s=1):
    for j in range(11):
        u=j/11; w=(3.6*(1-u)**.8)*(.8+.2*w_(t,3,j)); o=1.5*u*w_(t,2,j*.5)
        for i in range(-4,5):
            d=abs(i-o)
            if d<=w: L.px(x+i,y-1-j,GLD+7 if d<w*.35 and u<.55 else GLD+6 if d<w*.7 else TER+6 if u<.8 else RED+5)
def plants(L,t):
    pass
def shadows(L):
    """one sun, low on the left: the street lies in violet shade, the upper floors shine"""
    m=np.zeros((H,W),bool); return m
def world(t,people=True,hero=True):
    L=Lay()
    # the house behind the bazaar
    R=138
    wall(L,0,R+18,206,G,LIM,11); L.rect(0,R,209,5,MAR+6); L.hl(0,R,209,MAR+7); L.hl(0,R+4,209,MAR+4); frieze(L,0,R+5,207,10,2,0); L.rect(0,R+15,207,3,MAR+6); L.hl(0,R+17,207,LIM+4); L.hl(0,R+18,206,LIM+4); L.hl(0,R+19,206,LIM+5)
    for i in range(12,206,23): L.vl(i,R,5,MAR+4)
    L.vl(208,R,5,MAR+3); L.vl(206,R+5,13,MAR+3); L.vl(205,R+18,G-R-18,LIM+4)
    window(L,166,R+27,11,16); window(L,84,R+25,10,14)
    L.rect(0,G-16,206,16,RED+5); L.hl(0,G-16,206,GLD+6); L.hl(0,G-17,206,MAR+6)
    nn=noise(206,16,7,4,13)
    for j in range(16):
        for i in range(206):
            if nn[j,i]>.76: L.px(i,G-16+j,LIM+5)
            elif nn[j,i]>.68: L.px(i,G-16+j,RED+4)
    door(L,181,G,17,42)
    # one sun, low on the left: the street lies in violet shade, the upper floors shine. leaves break the edge of the shade under the tree
    le=noise(W,H,6,5,44); edge=190+(XX-60)*.02-np.clip(58-XX,0,40)*.55+(le-.5)*14*(XX<70)
    sh=(YY>=edge)&(YY<G)&(XX<206); dap=(XX<70)&(le>.74)&(YY>edge)&(YY<edge+26); dap|=((XX-(YY-190)*.42)>152)&((XX-(YY-190)*.42)<167)&(YY>=188)
    L.app(sh&~dap,SHADE); L.app((YY<R+20)&(YY>=R+18)&(XX<206),DIM)
    righthouse(L,t); terrace(L)
    L.app((YY>=178)&(XX>=392)&(YY<TER_Y),SHADE)
    stoa(L,t)
    # shade rises over the columns: long shadow of the stall, lowest at the left
    edge=206+ (XX-206)*.16
    L.app((XX>=206)&(XX<330)&(YY>edge)&(YY<G)&(YY>=193),SHADE)
    L.app((XX>=206)&(XX<330)&(YY>=186)&(YY<193),DIM2)
    for i in range(4): hanglamp(L,227+i*27,187,t,i*1.9)
    steps(L); 
    # statue
    L.rect(379,TER_Y-15,20,15,MAR+6); L.rect(377,TER_Y-17,24,3,MAR+6); L.hl(377,TER_Y-17,24,MAR+7); L.hl(377,TER_Y-15,24,MAR+4); L.rect(379,TER_Y-10,20,4,BLU+5); L.vl(398,TER_Y-14,14,MAR+3); L.vl(397,TER_Y-14,14,MAR+4)
    for x in range(381,397,4): L.rect(x,TER_Y-9,2,2,GLD+6)
    L.rect(377,TER_Y-2,24,2,MAR+6); L.hl(377,TER_Y-2,24,MAR+7)
    sidestall(L,t); L.app(L.box(403,186,68,TER_Y-186),SHADE); awning(L,394,478,166,181,t,BLU,CLO,1.,7,7,5)
    bronze(L,388,TER_Y-17)
    ground(L,0,W,G,21); under(L,0,W,G,5)
    # the street in shade but for the gaps the sun finds
    street=(YY>=G)&(YY<H); lit=((XX>148)&(XX<204))|((XX>326)&(XX<380)); lit2=lit&(YY<G+16)
    L.app(street&~lit2,SHADE); L.im[(YY==G)&(L.im>=0)&~lit]=MAR+5; L.im[(YY==G+1)&~lit]=MAR+3
    L.app((YY>=TER_Y)&(YY<G)&(XX-(YY-TER_Y)*.7>=396),SHADE); L.im[(YY==TER_Y)&(XX>=396)]=MAR+6; L.im[(YY==TER_Y+1)&(XX>=396)]=MAR+4; L.app((XX-(YY-TER_Y)*.9>=338)&(XX-(YY-TER_Y)*.9<345)&(YY>=TER_Y+7)&(YY<G),SHADE)
    
    brazier(L,328,G,t)
    # stall
    stall(L,t); L.app(L.box(64,200,82,G-200),SHADE)
    if people: PP.keeper(t*2*math.pi/T*3).put(L,112,G-8)
    counter(L,t); awning(L,58,152,183,199,t,RED,CLO,0,8,8,5)
    amphora(L,159,G,2); amphora(L,171,G,1)

    
    brazier(L,350+0,G-33+0,t) if 0 else None
    olive(L,10,G,t,[(0,166,20,12),(44,170,16,8),(20,140,22,12),(54,152,16,10),(0,146,18,13),(28,158,22,12),(36,136,15,8),(64,164,9,5)],5); seat(L)
    
    return L

# ------------------------------------------------------------ what lives
def gull(L,x,y,ph,c):
    k=int(ph*4)%4; w=[[(-4,-2),(-3,-2),(-2,-1),(-1,0),(0,0),(1,0),(2,-1),(3,-2),(4,-2)],[(-4,0),(-3,-1),(-2,-1),(-1,0),(0,0),(1,0),(2,-1),(3,-1),(4,0)],[(-4,1),(-3,0),(-2,0),(-1,0),(0,0),(1,0),(2,0),(3,0),(4,1)],[(-4,0),(-3,-1),(-2,-1),(-1,0),(0,0),(1,0),(2,-1),(3,-1),(4,0)]][k]
    for a,b in w: L.px(round(x)+a,round(y)+b,c)
def birds(L,t,y0=0):
    for i in range(5):
        a=2*math.pi*(t/T+i*.2); x=196+62*math.cos(a)+i*3; y=54+13*math.sin(a)+i*4*math.cos(i); gull(L,x,y-y0,t*2.0+i*.27,K.CIT+0 if i%2 else K.CIT+1)
def beam(L,pts,k=.34):
    m=L.mask(pts)&(BAY<k); L.app(m&((L.im&7)<4),UP); L.app(m&((L.im&7)>=4)&(L.im<N8),UP)
def motes(L,t,n,x0,x1,y0,y1,seed,keep=None):
    for i in range(n):
        u=(t/T+h2(i,1,seed))%1; x=x0+(x1-x0)*h2(i,2,seed)+26*(u-.5)+3*math.sin(u*6.28*2+i); y=y0+(y1-y0)*h2(i,3,seed)-14*(u-.5)+2*math.sin(u*6.28+i*2); a=math.sin(math.pi*u)
        if a>.35 and (keep is None or keep(x,y)): L.px(x,y,GLD+7 if a>.75 and i%3 else CLO+5)
def leaves(L,t):
    for i in range(6):
        u=(t/T*1+i/6.)%1; x=30+i*9+74*u+6*math.sin(u*12+i); y=168+i%3*6+ (G-172)*u
        if y<G-1: c=OLI+(6 if i%2 else 5); L.px(x,y,c); L.px(x+1,y+(1 if math.sin(u*40+i)>0 else 0),c)
def feet(x):
    if x<330: return G
    if x<374: return G-8*min(4,1+int((x-330)//11))
    return TER_Y
def thief_at(t): return 176+112*t
_cape={}
def hero_at(t):
    """he sits in the shade, sees it, is up, and after him"""
    if t<.42: return 'pull',0,44
    if t<.55: return 'pull',1,44
    if t<.68: return 'pull',2,44
    if t<.82: return 'set_down',0,45
    return 'run',int((t-.82)/.07)%8,45+112*(t-.82)
def people(L,t,hero=True):
    x=thief_at(t)
    for i in range(9):            # the coins he loses
        t0=-.55+i*.20; d=t-t0
        if 0<=d<1.5 and t0<2.2:
            X=thief_at(t0)+8+ (34+13*(i%3))*min(d,.75+.1*(i%3)); g=feet(X) ; Y=g-22-52*d+190*d*d
            if Y>g-2: 
                d2=d-.5; Y=g-2-max(0,10*math.sin(min(1,max(0,d2/.35))*math.pi)) if d2<.35 else g-2
            if d<1.2 or int(d*16)%2: coin(L,X,Y,d*2.2 if Y<g-3 else 0)
    for i,(a,b) in enumerate(((150,0),(156,3))): L.rect(a,G-1,3,1,GLD+6); L.px(a,G-1,GLD+7)
    PP.beggar(t*2*math.pi/T).put(L,288,G); PP.pedlar(t).put(L,452,TER_Y)
    if x<W+30:
        th=PP.thief(t/T*4*7%8 if False else (t*11.43)%8); gx=feet(x); th.put(L,round(x),gx)
        u=(t*11.43/4)%1
        for q in range(4):
            a=(u+q*.25)%1; 
            if a<.8: L.px(x-9-q*5-a*4,gx-1-a*(3+q),LIM+(5 if a<.4 else 3))
    if hero:
        n,i,hx=hero_at(t); hx=round(hx); c=HR.Cape(); m=int((t+1.2)*120)
        for k in range(m):
            q=max(0,t-(m-1-k)/120.); a,b,x=hero_at(q); c.step(x,feet(x),1,HR.root(a,b,x,feet(x)),112 if a=='run' else 0)
        HR.put(L,n,i,hx,feet(hx),c)
VY=.74       # up and down the distance goes along with the camera, so that the line of the sea stays behind the people
def compose(t,camx=0,camy=0,vw=W,vh=320,ppl=True,static={}):
    """the picture of the game: each layer moves less than the one before it"""
    if 'far' not in static: static['far']=far(); static['city']=city()
    O=Lay(W,H); s=sky(t,glint=(300,W)); vy=int(camy*VY); O.over(s,0,-vy); O.over(static['far'],-int(camx*.2),-vy); birds(O,t,int(camy*.25)); O.over(static['city'],-int(camx*.35),-vy)
    w=world(t,ppl); leaves(w,t)
    if ppl: people(w,t)
    motes(w,t,26,140,215,170,250,3); motes(w,t,22,320,400,150,246,4)
    F=Lay(vw,vh); O.over(w,-camx,-camy); F.im=O.im[:vh,:vw]; return F
def img(F): return Image.fromarray(P[F.im])

"""Everything in the city that answers: one sheet, assets/city.png + city.json. Names begin with c_. Anchor: the foot on the ground, or the middle for what rolls (16 directions, turn).
c_plat_<i>: platform i of levels/level-two.js, anchor = its left end on the line where he stands."""
import json,os
from parts import *
import parts as PT
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'places.json')))
S={}
def crop(im):
    ys,xs=np.nonzero(im>=0); return im[ys.min():ys.max()+1,xs.min():xs.max()+1],xs.min(),ys.min()
def add(n,frames,x,y,**k):
    """frames: whole canvases; x, y: the anchor in them"""
    fr=[]
    for f in frames: a,dx,dy=crop(f.im if hasattr(f,'im') else f); fr.append((a,int(x-dx),int(y-dy)))
    S[n]=dict(frames=fr,**k)
def line(x):
    g=D['ground']
    for i in range(1,len(g)):
        if x<=g[i][0]: a,b=g[i-1],g[i]; return int(math.floor(a[1]+(b[1]-a[1])*(x-a[0])/max(1,b[0]-a[0])+.5))
def twice(a):
    """makes it twice as large without steps in the slanting edges"""
    p=np.pad(a,1,mode='edge'); u,d,l,r=p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]; o=np.repeat(np.repeat(a,2,0),2,1)
    o[0::2,0::2]=np.where((l==u)&(l!=d)&(u!=r),u,a); o[0::2,1::2]=np.where((u==r)&(u!=l)&(r!=d),r,a); o[1::2,0::2]=np.where((d==l)&(d!=r)&(l!=u),l,a); o[1::2,1::2]=np.where((r==d)&(r!=u)&(d!=l),r,a); return o
def turning(n,L,cx,cy,w=0,h=0,r=0,N=16,**k):
    """a loose thing in N directions round cx, cy"""
    R=int(math.ceil(math.hypot(max(w,2*r),max(h,2*r))/2))+2; a=L.im[int(cy)-R:int(cy)+R,int(cx)-R:int(cx)+R]; b=twice(twice(a)); fr=[]; y,x=np.mgrid[0:2*R,0:2*R]; u,v=x+.5-R,y+.5-R
    for i in range(N):
        t=2*math.pi*i/N; c,s=math.cos(t),math.sin(t); X=((u*c+v*s+R)*4).astype(int); Y=((-u*s+v*c+R)*4).astype(int); ok=(X>=0)&(Y>=0)&(X<8*R)&(Y<8*R); o=np.full(a.shape,-1); o[ok]=b[Y[ok],X[ok]]; q,dx,dy=crop(o); fr.append((q,int(R-dx),int(R-dy)))
    S[n]=dict(frames=fr,turn=N,loop=1,col=[-w//2 if w else -int(r),-h//2 if h else -int(r),w//2 if w else int(r),h//2 if h else int(r)],**(dict(r=r) if r else {}),**k)
def rod(L,x0,y0,x1,y1,w=3,m=None): m=WOO if m is None else m; L.line(x0,y0,x1,y1,m+4,w); L.line(x0-(w>2),y0,x1-(w>2),y1,m+6)
def top_(L,x0,x1,y,c=None):
    """the same sign everywhere for what carries him: a pale edge, a painted band"""
    c=KEY if c is None else c; L.rect(x0,y,x1-x0,3,MAR+6); L.hl(x0,y,x1-x0,MAR+7); L.hl(x0,y+2,x1-x0,MAR+5); L.rect(x0,y+3,x1-x0,4,c+5); L.hl(x0,y+6,x1-x0,c+4)
    for x in range(x0+2,x1-2,5): L.rect(x,y+4,2,1,GLD+6)
def box_(L,x,y,w,h,seed=0,mark=None):
    """a crate of boards"""
    L.rect(x,y,w,h,WOO+5)
    for j in range(y,y+h,6): L.hl(x,j,w,WOO+6); L.hl(x,j+5,w,WOO+3)
    for i in range(w):
        for j in range(h):
            if h2(i//3,j,seed)>.88: L.px(x+i,y+j,WOO+4)
    for a in(x,x+w-4): L.rect(a,y,4,h,WOO+5); L.vl(a,y,h,WOO+7); L.vl(a+3,y,h,WOO+3); L.px(a+1,y+2,BRO+6); L.px(a+1,y+h-3,BRO+6)
    L.line(x+4,y+h-3,x+w-5,y+2,WOO+6,3) if w<26 else None; L.hl(x,y,w,WOO+7); L.hl(x,y+h-1,w,WOO+2)
    if mark is not None:
        cx,cy=x+w//2,y+h//2; L.ell(cx,cy,7,7,CLO+5); L.ell(cx,cy,5.4,5.4,mark+4); L.art(cx-2,cy-2,["..X..",".XXX.","XXXXX",".XXX.","..X.."],{'X':CLO+6})
def plats():
    bands=['key','blue','green','key','blue']; nr=0
    for i,(x0,x1,y,k) in enumerate(D['platforms']):
        if x0>6488 or k=='awning': continue
        L=Lay(); w=x1-x0; X0=100 if w<700 else 20; X1=X0+w; Y=90; g=Y+line((x0+x1)//2)-y
        if k=='roof': slab(L,X0,X1,Y,bands[nr%5],i); nr+=1; [L.vl(a,Y+14,3,WOO+4) for a in range(X0+6,X1,13)]; L.hl(X0,Y+14,w,MAR+3)
        elif k=='loft': slab(L,X0,X1,Y,'green' if i%2 else 'key',i); [L.rect(a,Y+15,4,3,WOO+4) for a in range(X0+6,X1-4,17)]
        elif k=='architrave': L.rect(X0,Y,w,7,MAR+6); L.hl(X0,Y,w,MAR+7); L.hl(X0,Y+1,w,MAR+7); L.hl(X0,Y+5,w,MAR+5); L.hl(X0,Y+6,w,MAR+4); [L.vl(a,Y+1,5,MAR+4) for a in range(X0+30,X1,43)]; meander(L,X0,Y+7,w); wear(L,X0,Y+7,w,9,i+40,.08); L.rect(X0,Y+16,w,6,MAR+6); L.hl(X0,Y+16,w,MAR+7); L.hl(X0,Y+21,w,MAR+4); [[L.px(a+q,Y+18,BLU+5) for q in(0,2,4)] for a in range(X0+3,X1-5,16)]; L.vl(X0,Y,22,MAR+7); L.vl(X1-1,Y,22,MAR+4)
        elif k=='scaffold':
            for a in(X0+2,X1-6): L.rect(a,Y+4,4,g-Y-4,WOO+5); L.vl(a,Y+4,g-Y-4,WOO+6); L.vl(a+3,Y+4,g-Y-4,WOO+3)
            rod(L,X0+5,g-3,X1-6,Y+12,2); L.hl(X0,Y+24,w,WOO+5); L.hl(X0,Y+25,w,WOO+3); [L.ell(a,b,3,2.5,CLO+4) for a in(X0+4,X1-4) for b in(Y+24,)]; top_(L,X0,X1,Y)
        elif k=='crates':
            h=g-Y; low=any(k2=='crates' and abs(a-x0)<6 and b2>y for a,b,b2,k2 in D['platforms'])
            if low: h=min(h,[b2 for a,b,b2,k2 in D['platforms'] if k2=='crates' and abs(a-x0)<6 and b2>y][0]-y)
            n=max(1,round(w/32.)); q=w//n
            for j in range(n):
                hh=h//2 if h>34 else h; 
                for r in range(h//hh): box_(L,X0+j*q,Y+h-(r+1)*hh-(h%hh if r==h//hh-1 else 0),q if j<n-1 else w-q*(n-1),hh+(h%hh if r==h//hh-1 else 0),i*9+j+r,[VER,BLU,SAF][(i+j+r)%3] if (j+r+i)%2==0 else None)
            top_(L,X0,X1,Y)
        elif k=='shelf':
            for a in(X0+1,X0+w//2-2,X1-5): L.rect(a,Y+4,4,g-Y-4,WOO+5); L.vl(a,Y+4,g-Y-4,WOO+7); L.vl(a+3,Y+4,g-Y-4,WOO+3)
            for r,(yy,kind) in enumerate(((Y+25,0),(g-3,1))):
                L.rect(X0,yy,w,2,WOO+6); L.hl(X0,yy+2,w,WOO+3)
                for q,a in enumerate(range(X0+12,X1-8,11 if kind==0 else 15)): amphora(L,a,yy,kind,[TER,BLU,GLD,CLO,TER][(q*2+r+i)%5] if kind==0 else [TER,GLD][q%2])
            top_(L,X0,X1,Y,BLU)
        add('c_plat_%d'%i,[L],X0,Y)
def loose():
    """what rolls, flies and can be carried"""
    L=Lay(); box_(L,91,92,18,16,3); turning('c_crate',L,100,100,18,16,pieces=[['c_plank',-5,-5],['c_plank',5,-5],['c_plank',-4,4],['c_plank',5,5],['c_plank2',0,0]])
    for n,c in(('c_plank',5),('c_plank2',6)): L=Lay(); L.rect(95,98,10,4,WOO+c); L.hl(95,98,10,WOO+c+1); L.hl(95,101,10,WOO+3); L.px(97,99,WOO+2); turning(n,L,100,100,10,4)
    def ball(n,r,c,f=None,**k):
        L=Lay()
        for y in range(-r,r+1):
            for x in range(-r,r+1):
                if x*x+y*y<=r*r+.6: l=-(x*.55+y)/r; L.px(100+x,100+y,c+(7 if l>.85 else 6 if l>.3 else 5 if l>-.5 else 4)) ; 
        if f: f(L)
        turning(n,L,100.5,100.5,r=r,**k)
    def stripes(L):
        for y in range(-6,7):
            for x in range(-6,7):
                v=L.at(100+x,100+y)
                if v>=0 and math.sin(x*1.5+math.sin(y*.5)*.7)>.45: L.px(100+x,100+y,v-2)
    ball('c_melon',6,GRN,stripes,pieces=[['c_slice',-3,0],['c_slice',3,0],['c_slice',0,4]])
    L=Lay()
    for y in range(-3,4):
        for x in range(-4,5):
            d=x*x/16.+(y+3)**2/36.
            if d<1: L.px(100+x,100+y,VER+(5 if d<.45 else 6) if d<.72 else GRN+5)
    for x,y in((-1,-2),(1,-1),(0,0)): L.px(100+x,100+y,WOO+1)
    turning('c_slice',L,100,99,8,6,N=8)
    ball('c_orange',3,SAF); ball('c_apple',3,VER); ball('c_fig',2,ULT)
    def rings(L):
        L.ell(100,100,4.6,4.6,WOO+5); L.ell(99.5,99.5,3.2,3.2,WOO+6); L.px(100,100,WOO+2); [L.px(100+round(6*math.cos(a)),100+round(6*math.sin(a)),BRO+6) for a in np.arange(0,6.28,.4)]; L.line(97,97,103,103,WOO+4); L.line(97,103,103,97,WOO+4)
    ball('c_cask',7,WOO,rings,pieces=[['c_plank',-4,-3],['c_plank',4,-3],['c_plank2',-3,4],['c_plank2',4,3],['c_hoop',0,0]])
    L=Lay(); [L.px(100+round(5*math.cos(a)),100+round(4*math.sin(a)),BRO+(6 if a>3.1 else 4)) for a in np.arange(0,6.28,.1)]; turning('c_hoop',L,100,100,r=4,N=8)
    for n,m in(('c_oiljar',SAF),('c_jar',TER),('c_jarb',BLU)): L=Lay(); amphora(L,100,113,2,m if m!=SAF else GLD); (L.rect(97,98,6,8,VER+5),L.art(98,99,["..X.",".XX.","XXXX","XXXX",".XX."],{'X':SAF+6})) if m==SAF else None; turning(n,L,100,100,14,26,pieces=[['c_shard%d'%(j%3),[-4,4,-3,4,0][j],[-8,-5,2,5,10][j]] for j in range(5)])
    for j,(c) in enumerate((TER,GLD,BLU)):
        L=Lay(); q=[["..XX..",".XXXX.","XXXXXX","XXXX..",".XX..."],[".XXX.","XXXXX","XXXXX","..XX."],["XXX...","XXXXX.",".XXXXX","..XXX."]][j]; L.art(97,98,q,{'X':c+5}); m=L.im>=0; up=m&~np.roll(m,1,0); L.im[up]=c+7; dn=m&~np.roll(m,-1,0); L.im[dn]=c+4; turning('c_shard%d'%j,L,100,100,r=2.6,N=8)
    L=Lay(); pithos(L,100,116,32,TER); turning('c_pithos',L,100,100,24,32,pieces=[['c_potp%d'%(j%2),[-7,7,-6,6,0,0][j],[-10,-9,0,2,10,-3][j]] for j in range(6)])
    for j in(0,1):
        L=Lay(); L.art(94,95,[["...XXXXX..","..XXXXXXX.",".XXXXXXXXX","XXXXXXXXXX","XXXXXXXXX.",".XXXXXX...","..XXX....."],["XXXX......","XXXXXX....",".XXXXXXX..",".XXXXXXXX.","..XXXXXXXX","...XXXXXX.","....XXX..."]][j],{'X':TER+5}); m=L.im>=0; L.im[m&~np.roll(m,1,0)]=TER+7; L.im[m&~np.roll(m,-1,0)]=TER+3; L.app(L.box(94,98,10,1),lut(lambda l:max(0,l-1))); turning('c_potp%d'%j,L,99,99,r=5,N=8)
    L=Lay(); column(L,100,80,120,13,cap=False); L.im[:95]=-1; L.im[105:]=-1; L.hl(93,95,14,MAR+7); L.hl(93,104,14,MAR+3); turning('c_drum',L,100,100,13,10,pieces=[['c_rub0',-3,-2],['c_rub1',4,-2],['c_rub0',0,3]])
    L=Lay(); column(L,100,95,130,13); L.im[106:]=-1; turning('c_cap',L,100,100,15,11,pieces=[['c_rub1',-3,0],['c_rub0',4,0]])
    for j,w in((0,7),(1,6)): L=Lay(); L.ell(100,100,w/2.,2.6,MAR+5); m=L.im>=0; L.im[m&~np.roll(m,1,0)]=MAR+7; L.im[m&~np.roll(m,-1,0)]=MAR+3; turning('c_rub%d'%j,L,100,100,r=3,N=8)
    L=Lay(); L.rect(96,98,8,4,TER+5); L.hl(96,98,8,TER+6); L.hl(96,101,8,TER+3); turning('c_brick',L,100,100,8,4)
    L=Lay()
    for j in range(9):
        r=[4,5,6,6,6,6,5,5,4][j]; [L.px(100+i,96+j,GLD+(6 if (i+j)%2 else 4)-(1 if i>2 else 0)) for i in range(-r,r)]
    L.hl(94,96,12,GLD+7); turning('c_basket',L,100,100,12,9,pieces=[['c_plank2',0,0]])
    L=Lay(); plant(L,94,116); turning('c_plant',L,100,104,12,24,pieces=[['c_shard2',-3,8],['c_shard0',4,8],['c_leaf',0,-5],['c_leaf',-5,-8]])
    L=Lay(); bush_=noise(14,10,3,3,5); [L.px(94+i,95+j,OLI+(6 if bush_[j,i]>.6 else 4)) for i in range(12) for j in range(9) if (i-6)**2/36.+(j-4.5)**2/20.<1]; L.rect(97,97,2,2,VER+6); L.rect(102,99,2,2,VER+6); turning('c_leaf',L,100,100,r=4,N=8)
    L=Lay(); herm(L,100,126); L.im[104:]=-1; L.rect(95,104,10,4,MAR+6); L.hl(95,104,10,MAR+7); turning('c_bust',L,100,98,12,20,pieces=[['c_rub0',-3,-4],['c_rub1',3,0],['c_rub0',0,6]])
    L=Lay()
    for j in range(7): r=[3,4,4,4,4,4,3][j]; [L.px(100+i,97+j,CLO+(6 if i<0 else 5)-(1 if j==6 else 0)) for i in range(-r,r+1)]
    L.hl(97,97,7,VER+5); turning('c_cheese',L,100,100,r=3.5,N=8)
def fixed():
    """what stands fast until it falls: the game turns it round its foot"""
    L=Lay(); column(L,100,100,166,13); add('c_column',[L],100,166)
    for i,(k) in enumerate(('fruit','bread','pots')):
        L=Lay(); g=150; L.rect(81,g-22,38,22,WOO+4); [L.vl(a,g-20,20,WOO+3) for a in range(84,118,6)]; L.rect(79,g-24,42,3,WOO+6); L.hl(79,g-24,42,WOO+7); pole(L,80,g-48,g-22,2); pole(L,118,g-48,g-22,2)
        for x in range(82,118):
            d=round(math.sin(x*.5)); c=[BLU,ROS,OLI][i]; [L.px(x,g-21+j,(GLD+6 if j in(7,8) else c+(6 if math.sin(x*.5)>.3 else 5))) for j in range(11+d)]
        for x in range(76,124): s=(x-76)//6; c=[VER,SAF,ULT][i] if s%2==0 else CLO; [L.px(x,g-52+j,c+(7 if j==0 else 6 if j<6 else 5 if j<9 else 4)) for j in range(6 if x in(76,123) else 9+(x%6 not in(0,5)))]
        if k=='fruit':
            for a,c,c2 in((84,VER,SAF),(97,SAF,GRN),(109,GRN,GRN)): [L.rect(a+q*3+(j%2),g-27-j*2,3,3,(c if h2(q,j,a)<.7 else c2)+5) for j in range(3) for q in range(3-(j>1))]; [L.px(a+q*3+(j%2),g-27-j*2,(c if h2(q,j,a)<.7 else c2)+7) for j in range(3) for q in range(3-(j>1))]; L.rect(a-1,g-25,11,2,WOO+6)
        elif k=='bread': [(L.ell(a,g-27-b,4,2.4,TER+5),L.ell(a-.5,g-27.6-b,2.8,1.4,TER+6),L.px(a,g-28-b,TER+7)) for a,b in((86,0),(94,0),(102,0),(111,0),(90,3),(98,3),(107,3),(95,6))]
        else: [amphora(L,a,g-24,0,c) for a,c in((85,TER),(93,BLU),(101,GLD),(109,TER),(115,CLO))]
        add('c_stall_%d'%i,[L],100,g)
        L=Lay(); m=L.poly([(84,g),(88,g-20),(94,g-22),(118,g-8),(116,g)],WOO+4); L.line(88,g-20,94,g-22,WOO+7,2); L.line(94,g-22,118,g-8,WOO+6,2); [L.line(90+a,g-18+a*.5,87+a,g-1,WOO+3) for a in range(0,24,6)]; L.line(80,g-3,100,g-24,WOO+6,2); rod(L,104,g-2,122,g-14,2)
        c=[VER,SAF,ULT][i]; [L.px(x,g-1-j,(c if (x//5)%2 else CLO)+(6 if j>3 else 5 if j>1 else 4)) for x in range(78,100) for j in range(int(7+2*math.sin(x*.6)-abs(x-88)*.25))]; add('c_heap_%d'%i,[L],100,g)
    # a rack of pots that tips against the next
    L=Lay(); g=150
    for a in(86,111): L.rect(a,g-52,3,52,WOO+5); L.vl(a,g-52,52,WOO+7); L.vl(a+2,g-52,52,WOO+3)
    for r,(y,k) in enumerate(((g-38,0),(g-21,0),(g-2,1))): L.rect(86,y,28,2,WOO+6); L.hl(86,y+2,28,WOO+3); [amphora(L,a,y,k,[TER,BLU,GLD,CLO][(j+r)%4] if k==0 else [TER,GLD][j%2]) for j,a in enumerate((93,101,108) if k==0 else (95,106))]
    L.rect(84,g-53,32,2,WOO+6); L.hl(84,g-53,32,WOO+7); add('c_rack',[L],100,g)
    # gate: heavy beams, bronze, one red sign
    L=Lay(); L.rect(94,80,12,70,WOO+5); L.vl(94,80,70,WOO+7); L.vl(105,80,70,WOO+2); L.vl(99,80,70,WOO+3); [(L.rect(93,y,14,3,BRO+5),L.hl(93,y,14,BRO+7),L.px(96,y+1,GLD+7),L.px(103,y+1,GLD+7)) for y in range(84,150,16)]; L.ell(100,112,6,7,VER+5); L.ell(99.5,111.5,4.4,5.4,VER+6); L.art(98,109,["X...X",".XXX.",".X.X.","..X.."],{'X':CLO+7}); [L.line(a,150,a+1,154,BRO+6,2) for a in(95,100,104)]; L.hl(93,78,14,MAR+7); L.hl(93,79,14,MAR+5); add('c_gate',[L],100,150)
    L=Lay(); [L.rect(94+a,150-b,w,h,WOO+c) for a,b,w,h,c in((0,9,5,9,5),(6,5,6,5,4),(1,11,3,3,6))]; L.ell(104,147,4,3,BRO+5); add('c_gatestump',[L],100,150)
    # net with sacks, and how it lies there
    L=Lay()
    for a,b in((90,0),(103,0),(96,9),(88,10),(106,9)): L.ell(a,124-b,8,7,LIM+5); L.ell(a-1.5,122-b,5,4,LIM+6); L.px(a,124-b,LIM+4)
    L.rect(96,100,9,8,VER+5); L.hl(96,100,9,VER+7)
    m=L.im>=0; 
    for y in range(96,134):
        for x in range(78,120):
            if m[y,x] and ((x+y)%7==0 or (x-y)%7==0): L.px(x,y,WOO+(3 if (x-y)%14 else 2))
    L.line(84,112,99,92,WOO+5); L.line(114,113,101,92,WOO+5); L.ell(100,92,2,2,BRO+6); add('c_net',[L],100,90)
    L=Lay()
    for a in(82,94,107,119): L.ell(a,144,8,6,LIM+5); L.ell(a-1.5,142.5,5,3.4,LIM+6)
    m=L.im>=0; [L.px(x,y,WOO+3) for y in range(136,151) for x in range(70,130) if m[y,x] and ((x+y)%7==0 or (x-y)%7==0)]; L.im[150:]=-1; add('c_netdown',[L],100,150)
    # pigeon house
    L=Lay(); pigeons(L,87,150,0); 
    add('c_dove',[L],100,150)
    L=Lay(); pigeons(L,87,150,0); L.im[:132]=-1; [L.px(x,y,-1) for x in range(80,120) for y in range(132,150) if y<134+5*h2(x//3,1,2)+abs(x-96)*.3]; add('c_dovestump',[L],100,150)
    # the big water jar
    L=Lay()
    for j in range(28):
        v=j/28.; r=5 if v<.1 else 4 if v<.2 else 4+7*math.sin(min(1,(v-.2)/.3)*1.57) if v<.5 else 11*(1-((v-.5)/.5)**2*.5); [L.px(100+i,122+j,ULT+(6 if i<-r*.4 else 5 if i<r*.3 else 4) if j not in(12,13,18,19) else SAF+(6 if (i+j)%3 else 5)) for i in range(-int(r),int(r)+1)]
    L.hl(94,122,13,CLO+6); L.rect(88,128,3,7,ULT+5); L.rect(110,128,3,7,ULT+4); L.rect(90,149,20,1,WOO+3); block(L,100,160,24,10); add('c_hydria',[L],100,160)
    # roll of carpet, standing
    L=Lay(); [[L.px(94+i,126+j,(VER if (j//4)%2 else SAF)+(6 if i<4 else 5 if i<8 else 4)) for i in range(12)] for j in range(24)]; L.ell(100,126,6,2.4,VER+6); L.ell(100,126,3.6,1.3,CLO+5); L.px(100,126,VER+2); add('c_carpet',[L],100,150)
    # kiln: four pictures of the fire; and broken
    fr=[]
    for f in range(4): L=Lay(); setg(150); kiln(L,100,f*.27); d=np.hypot(XX-100,(YY-137)*.9); k=(L.im>=TER)&(L.im<TER+8)&(d<31)&(BAY<(31-d)/12.); L.im[k]=EMB+np.minimum(7,(L.im[k]&7)+(d[k]<19)); pipe(L,97,99); fr.append(L)
    add('c_kiln',fr,100,150,ms=90,loop=1)
    L=Lay(); setg(150); kiln(L,100,0); r=np.random.RandomState(4); [L.im.__setitem__((slice(0,int(130+5*math.sin(x*.5)+3*r.rand()-abs(x-100)*.0)),x),-1) for x in range(60,140)]; [L.rect(70+r.randint(0,58),146+r.randint(0,2),6,3,TER+4+r.randint(0,2)) for _ in range(9)]; L.app(L.box(86,126,28,24)&(L.im>=FIR)&(L.im<FIR+4),np.where(np.arange(1024)>=FIR,EMB+1,np.arange(1024))); add('c_kilnstump',[L],100,150)
    # lamp: bronze on three feet
    for n in('c_lamp',): L=Lay(); brazier(L,100,150,0); L.im[:124]=-1; add(n,[L],100,150)
    add('c_flame',[flame_(t) for t in np.arange(0,2,.25)],100,150,ms=75,loop=1)
    # the counter of the coin stall: the keeper stands behind it. Chase team puts it over him
    L=Lay(); g=150; L.rect(70,g-20,60,20,WOO+4); L.rect(68,g-21,64,3,WOO+6); L.hl(68,g-21,64,WOO+7); L.hl(68,g-19,64,WOO+4)
    for x in range(74,127):
        d=round(1.2*math.sin(x*.42)); f=math.sin(x*.42+.5); [L.px(x,g-18+j,(GLD+6 if j in(8,9) else BLU+(6 if f>.45 else 5 if f>-.5 else 4)) if j<12+d else GLD+5) for j in range(13+d)]
    for a,n in((76,4),(104,3),(116,5)): [L.hl(a-j%2,g-22-j,5,SAF+(7 if j%2 else 5)) for j in range(n)]
    L.art(86,g-27,["...o..o....",".oOoOoOoo..","oOoOOoOoOo.","bbbbbbbbbbb",".bBBBbbbb..","...bbbb...."],{'o':SAF+6,'O':SAF+7,'b':BRO+5,'B':BRO+7}); add('c_counter',[L],100,g)
    # handcart of the porter, dog, wooden peg with a rope
    L=Lay(); L.rect(96,140,5,10,WOO+5); L.vl(96,140,10,WOO+7); L.hl(95,139,7,WOO+6); [L.hl(94,143+j,9,LIM+(6 if j%2 else 4)) for j in range(4)]; add('c_peg',[L],98,150)
    L=Lay(); L.rect(88,147,22,3,LIM+5); L.hl(88,147,22,LIM+7); add('c_wet',[L],100,150)
def flame_(t): L=Lay(); flame(L,100,150,t); return L
def beasts():
    def art(n,rows,key,**k): add(n,[(lambda L:(L.art(50,50,r,key),L)[1])(Lay()) for r in rows],50+len(rows[0][0])//2,50+len(rows[0]),**k)
    R={'X':WOO+4,'x':WOO+5,'o':CLO+6,'t':ROS+4}
    art('c_rat',[["......XX..","t.XXXXXXo.",".tXXXXXXXX","...X..X..."],["......XX..","..XXXXXXo.","ttXXXXXXXX","..X....X.."],["......XX..",".tXXXXXXo.","t.XXXXXXXX","....XX...."]],R,ms=70,loop=1)
    art('c_mouse',[["....x..","t.xxxxo",".txxxxx","..x..x."],["....x..","..xxxxo","ttxxxxx",".x....x"]],R,ms=90,loop=1)
    C={'X':GLD+3,'x':GLD+4,'d':TER+2,'o':CLO+5}
    art('c_cat',[["................","...xxxxxx.......",".xxXdXdXxxx.x.x.","xXXXXXXXXXXxxxx.","xXXXXXXXXXXxdxd.",".XXXXXXXXXXXxxx.","tt.............."],["................","....xxxxx.......",".xxXdXdXxxx.x.x.","xXXXXXXXXXXxxxx.","xXXXXXXXXXXxdxd.",".XXXXXXXXXXXxxx.","................"]],dict(C,t=GLD+3),ms=900,loop=1)
    art('c_bat',[["..XXX..","..XXX..","..XXX..","...X..."],["X.....X","XX.X.XX",".XXXXX.","...X..."],[".......","...X...","XXXXXXX","X..X..X"]],{'X':GRD+2},ms=70,loop=1)
    P={'X':CLO+5,'x':BLU+5,'w':CLO+7,'b':SAF+5,'o':WOO+1}
    art('c_pigeon',[["..xx...",".bxo...","..XXXX.","..wXXXx","...XX..","...b.b."],[".......","..xx...","..XXXX.",".bxoXXx","...XX..","...b.b."],["..w...w","..wX.Xw","xxXXXX.",".bxXXXx",".......","......."],[".......","xx.....","boXXXXx","..wXXw.","..w..w.","......."]],P,ms=90,loop=0)
    H={'X':CLO+6,'x':CLO+4,'r':VER+5,'b':SAF+6,'o':WOO+0,'T':TER+5,'t':TER+4}
    for n,(a,b) in (('c_hen',('X','x')),('c_hen2',('T','t'))):
        k=dict(H,X=H[a],x=H[b]); art(n,[["..r.......",".rXo......","bXXX....x.","..XXXXXXxx","..XXXXXXx.","...XXXXx..","....b.b..."],["..........","..........","........x.",".rXXXXXXxx","rXoXXXXXx.","bXXXXXXx..","....b.b..."],["..r..XX...",".rXo.XXX..","bXXXXXXXx.","..XXXXXXxx","...XXXXx..","...b...b..",".........."],["..r.......",".rXo....x.","bXXXXXXXxx","..XxxxXXx.","...xxxxx..","....bb....",".........."]],k,ms=90)
    G={'X':TER+5,'x':TER+4,'w':CLO+6,'o':WOO+0}
    art('c_dog',[["....................","......XXXXXX........","..xxXXXXXXXXXX......",".xXXXXXXXXXXXXXXXx..","xXXXXXXXXXXXXXXoXXX.",".xxXXXXXXXXXXwwwwXXo"],["....................","......xXXXXX........","..xxXXXXXXXXXX......",".xXXXXXXXXXXXXXXXx..","xXXXXXXXXXXXXXXoXXX.",".xxXXXXXXXXXXwwwwXXo"],["..............x.x...","..............XXXX..","x.............XoXXXo","Xx.XXXXXXXXXXXXXXX..",".XXXXXXXXXXXXXwww...","..XXXXXXXXXXXXX.....","..XX.xx...XX.xx.....","..XX.xx...XX.xx....."]],G,ms=700)
    art('c_bucket',[["..b..b..",".b....b.","xXXXXXXx",".XXXXXX.",".XXXXXX.",".bbbbbb.",".XXXXXX.","..XXXX.."]],{'X':WOO+5,'x':WOO+6,'b':BRO+4})
def pack():
    """-> picture and table"""
    WID=1024; q=sorted(((n,i,f[0]) for n,s in S.items() for i,f in enumerate(s['frames'])),key=lambda t:(-t[2].shape[0],t[0],t[1])); x=y=h=0; at={}; out=np.full((2400,WID),-1); seen={}
    for n,i,a in q:
        key=(a.shape,a.tobytes())
        if key in seen: at[n,i]=seen[key]; continue
        if x+a.shape[1]+1>WID: x=0; y+=h+1; h=0
        out[y:y+a.shape[0],x:x+a.shape[1]]=a; seen[key]=at[n,i]=(x,y); x+=a.shape[1]+1; h=max(h,a.shape[0])
    J={}
    for n,s in S.items(): J[n]=dict({k:v for k,v in s.items() if k!='frames'},ax=s['frames'][0][1],ay=s['frames'][0][2],frames=[[int(at[n,i][0]),int(at[n,i][1]),int(f[0].shape[1]),int(f[0].shape[0]),f[1],f[2]] for i,f in enumerate(s['frames'])])
    return out[:y+h+1],J
def build(): plats(); loose(); fixed(); beasts(); return pack()

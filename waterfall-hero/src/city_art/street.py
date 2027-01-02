"""The street of level two, x 0 to 6488, piece by piece from left to right. World coordinates: X(x) turns them into the piece that is being painted.
What the hero can break, tip over or stand on is NOT painted here (things.py and city-view.js): here is what stands behind it. Places of platforms: src/game/levels/level-two.js."""
import json,os,sys
from under import *
import under as U, parts as PT
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'places.json')))          # written by make.py from levels/level-two.js
END=6488; O=0
def X(x): return int(x-O)
def line(x):
    g=D['ground']
    for i in range(1,len(g)):
        if x<=g[i][0]: a,b=g[i-1],g[i]; return int(math.floor(a[1]+(b[1]-a[1])*(x-a[0])/max(1,b[0]-a[0])+.5))
    return g[-1][1]
def gap(x): return any(a<=x<b for a,b,_ in D['water'])
LITUP=[(252,290),(560,604),(880,960),(1152,1172),(1404,1470),(1700,1760),(1966,2010),(2120,2200),(2640,2700),(2780,2960),(3132,3168),(3300,3340),(3541,3578),(3802,3838),(4010,4240),(4632,4660),(4905,4960),(5204,5262),(5452,5500),(5870,5920),(6010,6086),(6128,6150)]
def ground_(L,x0,x1,seed):
    """kerb and painted band along the line he walks on, and the old stones below"""
    top=[line(x+O) for x in range(W)]; lo=min(top[max(0,x0):min(W,x1)])
    B=Lay(); y=lo; k=0
    while y<H: h=[16,18,20,17][k%4]; ashlar(B,x0-2,y,x1-x0+4,h,GRD,2 if k%3 else 3,h,38+k%3*6,seed+k); y+=h; k+=1
    B.im[B.im==GRD+4]=GRD+3; B.im[B.im==GRD+5]=GRD+3
    lit=lambda x:any(a<=x<b for a,b in LITUP)
    K=["XXXXXX..","X....X..","X.XX.X..","X.X..X..","X.XXXX..","X.......","XXXXXXXX"]; wn=noise(W,9,5,3,seed+4)+.5*(noise(W,9,2,2,seed+5)-.5)
    for x in range(max(0,x0),min(W,x1)):
        wx=x+O
        if gap(wx): L.im[262:,x]=B.im[262:,x]; continue
        y=top[x]; d=0 if lit(wx) else 1; slope=abs(top[min(W-1,x+6)]-top[max(0,x-6)])>3; L.im[y:,x]=B.im[y:,x]
        for j,c in enumerate((7,7,6,5,4) if not d else (6,4,3,3,2)): L.px(x,y+j,MAR+c)
        if (wx%23==0 and not slope) or (slope and wx%12==0): L.vl(x,y+1,4,MAR+(4 if not d else 2)); 
        for j in range(7):
            f=K[j][wx%8]=='X'; c=(GLD+6-(1 if j>3 else 0) if f else KEY+5) if wn[j,x]<.8 else MAR+5; L.px(x,y+6+j,SHADE[c] if d else c)
        for j in(5,13): L.px(x,y+j,KEY+4-2*d)
        L.px(x,y+14,MAR+(3 if not d else 1)); L.px(x,y+15,GRD+(5 if not d else 4))
        if not d:                                 # the sun also warms the first stones below
            for j in range(16,26): 
                if BAY[(y+j)%H,x]<(26-j)/9.: L.px(x,y+j,UP[UP[L.im[y+j,x]]])
    r=np.random.RandomState(seed)
    for x in range(max(0,x0),min(W,x1)):
        if r.rand()<.045 and not gap(x+O):
            n=r.randint(4,15); y=top[x]+15
            for j in range(n): L.px(x+round(math.sin(j*.5+x)*.8),y+j,OLI+(3 if j<n*.5 else 2))
            for j in range(0,n,2): L.px(x+1+round(math.sin(j*.5+x)*.8),y+j,OLI+(4 if j<4 else 3))
def rooms(L,q):
    for i,(k,x,w,y,h) in enumerate(q):
        a,b=X(x),X(x+w); n=len(U.ALIVE); ROOMS[k](L,a,b,y,y+h,int(x))
        if (x//2+y)%3==0 and a>8 and b<W-8 and k not in('drain','well','mosaic','hypo','cistern'):         # every third room is seen from the other side
            L.im[y-6:y+h+4,a-6:b+6]=L.im[y-6:y+h+4,a-6:b+6][:,::-1].copy()
            for r in U.ALIVE[n:]:
                if r[0] in('rat','glint','mouse'): r[1],r[3]=a+b-1-r[3],a+b-1-r[1]
                else: r[1]=a+b-1-r[1]
def rafters(L,x0,x1,y,h=15):
    """what is seen when a roof or loft is broken: beams, reed and the dark below"""
    L.rect(x0,y,x1-x0,h,WOO+1); L.hl(x0,y+h-2,x1-x0,WOO+3)
    for x in range(x0+4,x1-4,13): L.rect(x,y+3,4,h-3,WOO+4); L.vl(x,y+3,h-3,WOO+5)
    for x in range(x0,x1):
        if h2(x,1,y)>.6: L.vl(x,y+h-3-int(h2(x,2,y)*5),3,GLD+3)
def roofhouse(L,x0,x1,top,mat,seed,**k):
    house_(L,x0+2,x1-2,top+8,mat,seed,roof='flat',**k); rafters(L,x0,x1,top)
def gutter(L,x,y0,y1):
    L.vl(x,y0,y1-y0,BRO+4); L.vl(x+1,y0,y1-y0,BRO+5); L.vl(x+2,y0,y1-y0,BRO+3)
    for y in range(y0+8,y1,22): L.hl(x-1,y,5,BRO+6)
def far_wall(L,x0,x1,y,seed,mat=LIM):
    """a low garden wall: behind it one sees over the town"""
    wall(L,x0,y+4,x1-x0,PT.G,mat,seed); L.rect(x0-1,y,x1-x0+2,5,MAR+6); L.hl(x0-1,y,x1-x0+2,MAR+7); L.hl(x0-1,y+4,x1-x0+2,MAR+4); shade(L,x0,x1,y+16,PT.G,0,seed)

# ------------------------------------------------------------ 1 the bazaar
def s0(L):
    setg(244); G=244
    far_wall(L,X(-2),X(62),204,3); tree(L,X(20),G,104,5); vine(L,X(36),X(62),205,7,16)
    # the house of the coin stall
    house_(L,X(62),X(252),126,LIM,11,wins=(X(74),X(196),X(226)),wy=32,dado=RED,box=(X(196),)); L.rect(X(104),186,72,G-186,WOO+1); [L.vl(i,186,G-186,WOO+0) for i in range(X(104),X(176),9)]; goods(L,X(108),X(128),187,(SAF,OLI,VER),2); goods(L,X(154),X(174),187,(OLI,SAF,VER),3); L.app(L.box(X(104),186,72,58),DIM); pole(L,X(102),182,G,3); pole(L,X(175),182,G,3); awn_shadow(L,X(98),X(180),172); door(L,X(212),G,17,42); shade(L,X(205),X(236),198,G,0,4); hanglamp(L,X(192),184,0,1)
    # a gap, then the cloth merchant with an upper floor
    amphora(L,X(262),G,2); amphora(L,X(273),G,1,GLD); amphora(L,X(283),G,0,BLU); shade(L,X(254),X(292),222,G)
    house_(L,X(292),X(470),92,ROS,21,roof='tiles',wins=(X(312),X(352),X(392),X(438)),wy=30,wh=17,box=(X(352),X(438))); L.hl(X(292),158,178,MAR+6); L.hl(X(292),159,178,MAR+4); shop(L,X(304),X(374),206,3,hang=(VER,CLO,BLU,SAF)); awn_shadow(L,X(300),X(372),196); arch(L,X(388),X(416),196,G,door=True); [L.vl(i,206,G-206,WOO+2) for i in range(X(390),X(416),5)]; window(L,X(440),196,12,18,True); sign(L,X(382),170,'boot'); gutter(L,X(464),108,G)
    # a low painted market hall: over its roof the hill of the temple shows
    stoa_(L,X(478),X(600),160,5,2); pennant(L,X(486),158,26,0)
    # fish and spices
    house_(L,X(604),X(800),112,LIM,31,roof='frieze',wins=(X(622),X(664),X(716),X(762)),wy=28,shut=True,box=(X(622),)); shop(L,X(614),X(686),206,4,rows=((224,'bowl'),(242,'jar')),hang=(GLD,CLO)); shop(L,X(708),X(782),200,5,rows=((222,'jar'),(242,'bowl')),hang=(SAF,VER,OLI)); awn_shadow(L,X(610),X(690),196); awn_shadow(L,X(704),X(784),190); sign(L,X(698),164,'fish')
    ground_(L,0,W,21); rooms(L,[('jars',34,66,264,46),('kitchen',128,82,274,36),('well',238,22,262,120),('wine',286,112,262,52),('drain',20,196,344,30),('mosaic',300,120,344,18),('cat',430,62,266,44),('cistern',516,128,262,68),('roots',662,72,260,56),('hypo',650,150,352,34),('head',440,64,360,44),('bats',742,56,264,44)])
def s1(L):
    setg(244); G=244
    # an open square: a wall, trees, the town behind
    far_wall(L,X(800),X(962),214,33,ROS); tree(L,X(826),G,126,9); tree(L,X(938),G,78,3,'cyp'); tree(L,X(950),G,62,4,'cyp'); block(L,X(906),G,26,20); marble(L,X(906),G-22,0); vine(L,X(842),X(890),215,5,18)
    # a high house with three floors
    house_(L,X(962),X(1152),62,TER,41,roof='frieze',wins=(X(980),X(1024),X(1070),X(1120)),wy=26,wh=16,box=(X(1024),)); [window(L,X(a),142,10,15) for a in(980,1024,1070,1120)]; L.rect(X(962),128,190,3,MAR+6); L.hl(X(962),130,190,MAR+4); flowerbox(L,X(1065),159,20,8); shop(L,X(974),X(1046),206,7,rows=((224,'jar'),(242,'tall')),hang=(OLI,SAF)); shop(L,X(1068),X(1136),200,6,rows=((220,'bowl'),(242,'jar'))); awn_shadow(L,X(968),X(1050),196); awn_shadow(L,X(1064),X(1140),190); sign(L,X(1057),170,'grape')
    # the corner of the beggars: a shrine in a niche, an old wall
    wall(L,X(1172),150,116,G,LIM,43); L.rect(X(1170),146,120,5,MAR+6); L.hl(X(1170),146,120,MAR+7); L.hl(X(1170),150,120,MAR+4); arch(L,X(1206),X(1234),176,G-18,dark=BLU+2); L.rect(X(1200),G-18,40,18,MAR+5); L.hl(X(1198),G-19,44,MAR+7); marble(L,X(1220),G-18,1); herm(L,X(1184),G); herm(L,X(1262),G); vine(L,X(1236),X(1290),148,12,26); shade(L,X(1172),X(1290),192,G,0,9); hanglamp(L,X(1220),182,0,2); tree(L,X(1160),G,92,8,'cyp')
    # the carpet merchant
    house_(L,X(1290),X(1400),116,ROS,51,roof='tiles',wins=(X(1308),X(1350)),wy=28); shop(L,X(1300),X(1390),200,8,hang=(VER,BLU,SAF,CLO)); pennant(L,X(1384),116,24,0)
    for i,(a,c,d) in enumerate(((1306,VER,SAF),(1330,BLU,CLO),(1356,SAF,VER))):       # carpets on the wall inside
        for j in range(32):
            for q in range(20): k=(q//2+j//2)%5==0 or (abs(q-9.5)+abs(j%16-8)*1.2<5); L.px(X(a)+q,206+j,(d if k else c)+(2 if q in(0,19) else 3))
    herm(L,X(1408),G-6); tree(L,X(1420),G-10,70,6,'cyp')
    ground_(L,0,W,23); rooms(L,[('press',694,92,264,50),('tomb',806,90,262,54),('store',920,80,262,46),('hoard',1018,70,270,40),('bats',1108,110,262,66),('mouse',1250,76,272,36),('wine',1342,58,262,52),('drain',690,300,346,30),('roots',1010,80,338,64),('mosaic',1120,130,352,18),('head',1262,66,352,46),('hypo',1340,60,350,34)])

# ------------------------------------------------------------ 2 the colonnade
def s2(L):
    setg(226); G=226
    far_wall(L,X(1400),X(1600),184,61); tree(L,X(1484),G,112,12); herm(L,X(1464),G); block(L,X(1555),G,34,16,ULT); rider(L,X(1555),G-18); vine(L,X(1400),X(1440),186,3,20)
    # the long colonnade: behind it a low wall with old pictures, above it the sky
    L.rect(X(1604),176,352,G-176,RED+5); L.rect(X(1600),171,360,5,MAR+6); L.hl(X(1600),171,360,MAR+7); L.hl(X(1600),175,360,MAR+4); frieze(L,X(1604),176,352,9,7); L.rect(X(1604),G-14,352,14,BLU+4); L.hl(X(1604),G-15,352,GLD+5)
    figs=[["......XX.......","....XXXXX......","...XX.XXX......","......XXXXXXXX.","......XXXXXXXXX","......XXXXXXX.X",".....XX.X..XX..","....X...X..X.X.","...X....X.X...X"],["..XXXX..","...XX...","..XXXX..",".XXXXXX.","XX.XX.XX","XXXXXXXX",".XXXXXX.","..XXXX..","...XX...","..XXXX.."],["...XX....X","...XX...X.",".XXXXXXX..","X.XXXX....","..XXXX....","..XXXX....",".XX..XX...",".X....X...","XX....XX.."],["X......X","XX....XX",".X....X.",".XXXXXX.",".X.XX.X.",".X.XX.X.",".XXXXXX.","..XXXX.."],["..X....X..","..XX..XX..","...XXXX...","...XXXX..X",".XXXXXXXX.","X.XXXXXX..","..X....X..","..X....X.."]]
    for i,x in enumerate(range(1626,1940,43)): q=figs[i%5]; L.art(X(x)+2-len(q[0])//2,190,q,{'X':GLD+6})
    wear(L,X(1604),176,352,36,71,.05,ROS+5); shade(L,X(1600),X(1962),182,G,0,6)
    tree(L,X(1972),G,88,21,'cyp'); tree(L,X(1984),G,70,22,'cyp')
    ground_(L,0,W,31); rooms(L,[('hoard',1424,64,252,40),('cistern',1500,150,246,72),('cat',1670,64,250,44),('press',1752,96,248,48),('tomb',1866,96,246,56),('bats',1400,78,344,38),('drain',1490,250,344,32),('wine',1764,110,330,54),('roots',1888,90,330,70)])
def rider(L,x,y):
    """a bronze horse that rears on its block"""
    F=PP.Fig(); B=[BRO+1,BRO+2,BRO+4,BRO+5,BRO+6,BRO+7]; C=[BRO+0,BRO+1,BRO+2,BRO+3]
    F.limb(-9,-16,-13,-7,3,2,C); F.limb(-13,-7,-11,0,1.8,1.4,C); F.limb(6,-22,14,-20,2.2,1.6,C); F.limb(14,-20,13,-14,1.5,1.2,C); F.limb(-10,-18,6,-26,6.5,6,B); F.limb(-7,-15,-7,-6,3.4,2.2,B); F.limb(-7,-6,-4,0,2,1.5,B); F.limb(7,-27,13,-27,2.4,1.8,B); F.limb(13,-27,15,-21,1.6,1.3,B); F.limb(7,-29,13,-39,4.6,3,B); F.limb(13,-40,19,-36,3,2,B); F.limb(-15,-20,-20,-8,2,1.4,C); F.poly([(5,-32),(10,-42),(13,-43),(9,-34)],[GLD+4,GLD+5,GLD+6]); F.put(L,x,y)
def s3(L):
    setg(226); G=226
    # the square: fountain house, warrior, a small temple
    fountain(L,X(2004),X(2104),140); L.app((YY>=184)&(YY<G)&(XX>=X(2004))&(XX<X(2104))&((XX-X(2004))<30),DIM)
    far_wall(L,X(2104),X(2196),196,63); block(L,X(2150),G,30,22); warrior(L,X(2150),G-24); tree(L,X(2124),G,82,31,'cyp'); tree(L,X(2180),G,74,32,'cyp')
    temple_(L,X(2196),X(2300),118)
    far_wall(L,X(2300),X(2366),190,65,ROS); vine(L,X(2302),X(2360),191,8,20); herm(L,X(2322),G)
    # the painted hall: shallow, the columns are things of the game
    L.rect(X(2366),166,200,G-166,LIM+6); L.rect(X(2362),160,208,6,MAR+6); L.hl(X(2362),160,208,MAR+7); L.hl(X(2362),165,208,MAR+4); nn=noise(200,60,9,6,77)
    for j in range(60):
        for i in range(200): 
            if nn[j,i]>.72: L.px(X(2366)+i,166+j,LIM+7)
            elif nn[j,i]<.2: L.px(X(2366)+i,166+j,ROS+6)
    for a,b in((2376,2420),(2428,2472),(2480,2524)): L.rect(X(a),172,b-a,38,BLU+4); L.rect(X(a)+2,174,b-a-4,34,CLO+5)
    L.ell(X(2398),191,13,11,SAF+5); L.ell(X(2398),191,10,8,SAF+6); [L.line(X(2398)+15*math.cos(a),191+13*math.sin(a),X(2398)+18*math.cos(a),191+16*math.sin(a),SAF+5) for a in np.arange(0,6.3,.52)]
    L.art(X(2442),180,["......XX.......","....XXXXX......","...XX.XXX......","......XXXXXXXX.","......XXXXXXXXX","......XXXXXXX.X",".....XX.X..XX..","....X...X..X.X.","...X....X.X...X"],{'X':RED+5}); L.hl(X(2432),199,36,GRN+5); tree(L,X(2436),202,16,3,'cyp'); L.art(X(2496),181,["XXXX.....","X..XXX...","X....XXX.","X..XXXXXX",".XXXXX..X","...XX...X","..XX....X",".XXXXXXX."],{'X':BLU+4}); [L.art(X(2488)+i*12,196,[".X.","XXX",".X."],{'X':RED+5}) for i in range(3)]
    L.rect(X(2366),G-13,200,13,RED+5); L.hl(X(2366),G-14,200,GLD+6); door(L,X(2538),G,17,42); shade(L,X(2362),X(2572),178,G,0,7)
    gatehouse(L,X(2572),X(2660),110,X(2610)); arch(L,X(2634),X(2652),170,G); arch(L,X(2576),X(2588),178,G,rim=3); shade(L,X(2570),X(2662),176,G,0,8); pennant(L,X(2580),98,26,0); pennant(L,X(2640),98,26,0)
    ground_(L,0,W,33); rooms(L,[('well',2044,26,246,130),('drain',1980,64,346,30),('kitchen',2086,78,248,46),('mosaic',2184,126,250,20),('hypo',2190,118,290,32),('cistern',2330,130,246,70),('store',2476,70,250,42),('wine',2560,96,246,52),('head',2094,70,340,48),('tomb',2340,100,340,56),('mouse',2460,80,346,36),('roots',2560,90,322,80)])
def warrior(L,x,y):
    F=PP.Fig(); B=[BRO+1,BRO+2,BRO+4,BRO+5,BRO+6,BRO+7]; C=[BRO+0,BRO+1,BRO+2,BRO+3,BRO+5]
    F.L.line(F.ox+13,F.oy,F.ox+13,F.oy-50,BRO+6); F.L.line(F.ox+14,F.oy,F.ox+14,F.oy-49,BRO+3); F.poly([(13,-57),(15,-50),(11,-50)],B); F.limb(3,-20,5,-10,3.4,2.6,C); F.limb(5,-10,6,-2,2.5,1.8,C); F.limb(6,-1,9,-1,1.5,1.2,C); F.limb(-3,-20,-4,-10,3.6,2.8,B); F.limb(-4,-10,-5,-2,2.7,1.8,B); F.limb(-5,-1,-1,-1,1.6,1.2,B)
    F.poly([(-7,-25),(6,-25),(7,-17),(-8,-17)],B); F.limb(-1,-27,0,-35,5.6,6.4,B); F.limb(6,-36,11,-30,2.6,2.2,B); F.limb(11,-30,13,-35,2,2,B); F.ball(1,-43,4.4,5,B); F.poly([(-1,-42),(6,-42),(5,-37),(0,-37)],B); F.px(4,-43,BRO+0); F.px(5,-43,BRO+0); F.px(5,-42,BRO+0); F.poly([(-7,-36),(-7,-44),(-4,-50),(1,-52),(6,-51),(7,-49),(2,-49),(-2,-46),(-4,-42),(-5,-36)],[RED+q for q in(4,5,6,5)]); F.ball(-7,-27,8.5,9,B); F.ball(-7,-27,6.4,6.8,[BLU+q for q in(3,4,5,6)])
    for dx,dy in((0,-4),(0,-3),(0,-2),(0,-1),(0,0),(-1,1),(-2,2),(-3,3),(1,1),(2,2),(3,3),(-1,-3),(1,-3)): F.px(-7+dx,-27+dy,GLD+6)
    F.put(L,x,y)
def temple_(L,x0,x1,top):
    """a small temple at the square: four columns, a gable with a painted sun"""
    G=PT.G; w=x1-x0; L.rect(x0+6,top+40,w-12,G-top-48,ROS+6); L.app(L.box(x0+6,top+40,w-12,G-top-48),SHADE); door(L,x0+w//2-9,G-8,18,44); L.app(L.box(x0+w//2-12,G-58,26,50),DIM)
    for i in range(4): column(L,int(x0+12+(w-24)*i/3.),top+38,G-8,13)
    for j in range(2): L.rect(x0-j*3,G-8+j*4,w+j*6,4,MAR+6); L.hl(x0-j*3,G-8+j*4,w+j*6,MAR+7); L.hl(x0-j*3,G-5+j*4,w+j*6,MAR+4)
    L.rect(x0,top+32,w,7,MAR+6); L.hl(x0,top+32,w,MAR+7); L.hl(x0,top+38,w,MAR+4); frieze(L,x0,top+22,w,10,9); L.rect(x0-3,top+19,w+6,4,MAR+6); L.hl(x0-3,top+19,w+6,MAR+7)
    for i in range(-3,w+3): h=int(24*(1-abs(i-w/2.)/(w/2.+3))); L.vl(x0+i,top+19-h,h,BLU+5); L.px(x0+i,top+18-h,MAR+7); L.px(x0+i,top+19-h,MAR+6); L.px(x0+i,top+20-h,MAR+4)
    cx=x0+w//2; L.ell(cx,top+9,6,6,SAF+5); L.ell(cx-.5,top+8.5,4,4,SAF+6)
    for a in(x0-2,cx,x1+1): y=top+18 if a!=cx else top-6; L.vl(a,y-5,5,GLD+6); L.hl(a-1,y-3,3,GLD+5)
    shade(L,x0-3,x1+4,G-50,G,0,5)

# ------------------------------------------------------------ 3 stairs and roofs
def s4(L):
    setg(226); G=226
    gatehouse(L,X(2572),X(2660),110,X(2610)) if O<2660 else None
    # above the great stairs: terraces of the old town
    for x0,x1,t,m,sd,rf,ws in((2664,2724,96,LIM,71,'tiles',(2676,2702)),(2716,2790,58,ROS,72,'frieze',(2730,2764)),(2800,2856,34,TER,74,'tiles',(2812,2834))):
        setg(line(x0)+12); house_(L,X(x0),X(x1),t,m,sd,roof=rf,wins=[X(a) for a in ws],wy=26,edge=52+line(x0)-line(x1))
    tree(L,X(2794),170,98,41,'cyp'); setg(130)
    far_wall(L,X(2856),X(2934),100,73); tree(L,X(2906),130,84,14); herm(L,X(2866),130); setg(262); G=262
    # the alley. The roofs are things of the game
    vine(L,X(2934),X(2966),132,15,60); amphora(L,X(2948),G,2); amphora(L,X(2958),G,1,GLD)
    roofhouse(L,X(2966),X(3130),130,ROS,81,wins=(X(2984),X(3026),X(3096)),wy=36,wh=16,dado=BLU,edge=62,box=(X(3026),)); shop(L,X(2978),X(3050),214,12,rows=((232,'jar'),(256,'tall')),hang=(SAF,CLO)); door(L,X(3070),G,18,44); arch(L,X(3100),X(3122),214,G); hanglamp(L,X(3060),196,0,3); sign(L,X(3040),194,'jar')
    far_wall(L,X(3130),X(3170),222,83)
    roofhouse(L,X(3170),X(3300),130,LIM,85,wins=(X(3190),X(3262)),wy=34,dado=RED,edge=60); arch(L,X(3184),X(3216),204,G,dark=RED+1); pool_(L,X(3200),244,26); arch(L,X(3232),X(3264),204,G,dark=RED+1); pool_(L,X(3248),244,26); [amphora(L,X(a),G,0,TER) for a in(3192,3206,3242,3256)]; vine(L,X(3172),X(3298),146,19,30); sign(L,X(3282),196,'grape'); gutter(L,X(3292),150,G)
    far_wall(L,X(3300),X(3342),214,87,ROS)
    ground_(L,0,W,41); rooms(L,[('well',2684,22,240,90),('wine',2716,70,218,50),('arch0',0,0,0,0)][:2]+[('tomb',2800,92,182,54),('cistern',2790,120,250,66),('jars',2838,74,262-66-40,36),('cat',2946,62,284,40),('drain',2920,210,344,32),('kitchen',3030,80,286,36),('mosaic',3140,110,286,20),('hoard',3270,66,284,42),('hypo',3150,130,330,34)])
def pool_(L,x,y,r):
    d=np.hypot(XX-x,(YY-y)*.9); k=(L.im>=RED)&(L.im<RED+2); L.im[k&(BAY<(r-d)/r*1.6)]=EMB+2; L.im[k&(BAY<(r*.5-d)/r*2)]=EMB+3
def s5(L):
    setg(262); G=262
    far_wall(L,X(3300),X(3342),214,87,ROS)
    # the villa
    roofhouse(L,X(3342),X(3540),118,MAR,91,wins=(X(3360),X(3504)),wy=34,wh=18,edge=64,box=(X(3360),X(3504))); stoa_(L,X(3390),X(3492),160,5,3,roof=False); marble(L,X(3370),G,0); marble(L,X(3514),G,1); shade(L,X(3344),X(3390),196,G); shade(L,X(3492),X(3540),196,G)
    far_wall(L,X(3540),X(3580),218,93); tree(L,X(3560),G,120,51,'cyp')
    # the bakery
    roofhouse(L,X(3580),X(3800),126,LIM,95,wins=(X(3598),X(3640),X(3738),X(3776)),wy=36,dado=RED,edge=62); shop(L,X(3592),X(3668),212,14,rows=((230,'bowl'),(256,'bowl')),hang=(GLD,TER)); oven(L,X(3706),G); door(L,X(3770),G,18,44); sign(L,X(3680),190,'bread')
    far_wall(L,X(3800),X(3840),214,97,ROS)
    # the weaver
    roofhouse(L,X(3840),X(4010),136,ROS,99,wins=(X(3858),X(3900),X(3980)),wy=34,edge=60); bay_(L,X(3852),X(3944),206,5); loom(L,X(3862),G); loom(L,X(3904),G); L.app(L.box(X(3852),208,92,G-208),DIM); post(L,X(3848),200); post(L,X(3940),200); hanglamp(L,X(3896),210,0,5)
    ground_(L,0,W,43); rooms(L,[('roots',3340,90,284,70),('tomb',3452,96,286,56),('well',3566,22,280,110),('press',3604,92,286,48),('bats',3712,130,284,66),('store',3866,72,288,42),('mouse',3950,80,286,36),('drain',3330,220,366,30),('mosaic',3610,90,364,18),('head',3880,70,356,48)])
def oven(L,x,y):
    """the baker's round oven, always warm"""
    for j in range(40):
        r=26*math.sqrt(max(0,1-(max(0,j-8)/32.)**2)); 
        for i in range(-int(r),int(r)+1): u=i/26.; L.px(x+i,y-j,LIM+max(2,min(6,int(6-u*2.2-(j%7==0)-(1 if h2(x+i,j,3)>.85 else 0)))))
    arch(L,x-9,x+9,y-22,y-4,mat=TER,dark=EMB+2,rim=3); [L.px(x+i,y-5-abs(i)%3,FIR+1) for i in range(-7,8)]; [L.hl(x-7,y-6-k,14,EMB+5-k) for k in range(3)]
    shade(L,x-27,x+28,y-26,y-22)
def s6(L):
    setg(200); G=200
    far_wall(L,X(4010),X(4160),160,101); tree(L,X(4092),G,118,61); block(L,X(4140),G,22,14); warrior(L,X(4140),G-16); vine(L,X(4030),X(4080),162,6,18); tree(L,X(4024),G+10,92,62,'cyp')
    setg(244); G=244
    # the oil merchant on the slope
    house_(L,X(4160),X(4308),104,LIM,111,roof='frieze',wins=(X(4178),X(4222),X(4276)),wy=32,dado=None,edge=58,box=(X(4222),)); bay_(L,X(4236),X(4300),190,6); [pithos(L,X(a),G,h) for a,h in((4252,34),(4280,30))]; L.app(L.box(X(4236),192,64,G-192),DIM); post(L,X(4232),186,BLU); post(L,X(4296),186,BLU); hanglamp(L,X(4266),194,0,2); sign(L,X(4214),176,'jar')
    # the potter: kiln outside (a thing), shelf, loft over an open workshop
    far_wall(L,X(4308),X(4440),206,113,TER); tree(L,X(4372),G,128,63)
    house_(L,X(4440),X(4626),158,LIM,115,roof='flat',edge=60); rafters(L,X(4446),X(4620),150); bay_(L,X(4456),X(4610),182,7); rack(L,X(4462),0,60,((204,'bowl'),(222,'jar'),(242,'tall')),3); wheel(L,X(4556),G); rack(L,X(4582),0,26,((206,'jar'),(226,'bowl')),5); L.app(L.box(X(4456),184,154,G-184),DIM); [post(L,X(a),176) for a in(4452,4530,4606)]; house_(L,X(4470),X(4580),84,ROS,117,roof='tiles',wins=(X(4488),X(4546)),wy=28,edge=-99) if False else None
    upper(L,X(4478),X(4590),92,150,ROS,117,(X(4494),X(4556)))
    ground_(L,0,W,51); rooms(L,[('jars',4020,76,222,46),('hoard',4112,66,226,40),('wine',4196,104,266,50),('hypo',4322,130,266,34),('store',4470,80,272,36),('cat',4570,60,266,42),('cistern',4030,140,300,66),('drain',4190,240,346,32),('tomb',4470,96,336,56),('roots',4580,70,330,76)])
def upper(L,x0,x1,top,base,mat,seed,wins):
    """a small house set back on a roof"""
    g=PT.G; setg(base); wall(L,x0,top+12,x1-x0,base,mat,seed); tiles(L,x0-6,top,x1-x0+12,14,None,seed); L.hl(x0,top+14,x1-x0,mat+4); L.vl(x0,top+14,base-top-14,mat+7); L.vl(x1-1,top+14,base-top-14,mat+4); [window(L,x,top+24,11,16) for x in wins]; L.rect(x0,base-10,x1-x0,10,RED+4); L.hl(x0,base-11,x1-x0,GLD+6); setg(g)
def wheel(L,x,y):
    L.rect(x-9,y-16,18,3,MAR+5); L.hl(x-9,y-16,18,MAR+7); L.rect(x-2,y-13,4,9,WOO+5); L.ell(x,y-3,12,3.4,MAR+4); L.ell(x,y-4,11,3,MAR+5); amphora(L,x,y-16,0,ROS,0)

# ------------------------------------------------------------ 4 the workshops
def s7(L):
    setg(244); G=244
    # the smith
    house_(L,X(4642),X(4778),118,MAR,121,roof='tiles',wins=(X(4660),X(4704),X(4748)),wy=28,edge=58); bay_(L,X(4654),X(4766),188,8); forge(L,X(4690),G); L.app(L.box(X(4712),190,54,G-190),DIM); rack(L,X(4726),0,36,((212,'bowl'),(238,'jar')),8); post(L,X(4650),182); post(L,X(4762),182); pipe(L,X(4684),118)
    # the sculptor's yard
    far_wall(L,X(4778),X(4962),206,123); tree(L,X(4806),G,106,71); block(L,X(4850),G,30,14,TER); marble(L,X(4850),G-16,0); L.rect(X(4884),G-46,24,46,MAR+5); [L.px(X(4884)+i,G-46+j,MAR+(6 if h2(i//3,j//4,5)>.5 else 4)) for i in range(24) for j in range(46)]; L.ell(X(4896),G-52,7,8,MAR+6); L.app(L.box(X(4880),G-30,34,30),SHADE); block(L,X(4934),G,22,10); herm(L,X(4934),G-12)
    # the store of pots with its loft
    house_(L,X(5040),X(5206),158,ROS,125,roof='flat',edge=60); rafters(L,X(5046),X(5200),150); bay_(L,X(5056),X(5194),182,9); L.app(L.box(X(5056),184,138,G-184),DIM); [post(L,X(a),176,BLU) for a in(5052,5188)]; far_wall(L,X(4962),X(5040),200,127,LIM); vine(L,X(4964),X(5036),202,10,18); upper(L,X(5072),X(5176),88,150,LIM,129,(X(5090),X(5146))); pennant(L,X(5166),90,24,0)
    far_wall(L,X(5206),X(5264),210,131,ROS); tree(L,X(5230),G,98,72,'cyp'); tree(L,X(5246),G,84,73,'cyp')
    # the cooper
    house_(L,X(5264),X(5366),108,LIM,133,roof='frieze',wins=(X(5284),X(5334)),wy=32,edge=58,box=(X(5334),)); arch(L,X(5278),X(5322),196,G); casks(L,X(5300),G); L.app(L.box(X(5278),196,44,G-196),DIM); door(L,X(5338),G,18,42)
    gatehouse(L,X(5352),X(5452),120,X(5390)); arch(L,X(5414),X(5440),186,G); shade(L,X(5350),X(5454),192,G,0,9); pennant(L,X(5360),108,26,0); pennant(L,X(5430),108,26,0)
    ground_(L,0,W,53); rooms(L,[('press',4664,94,266,48),('head',4776,68,268,46),('jars',4862,76,266,46),('well',4954,22,262,120),('cistern',4996,130,264,66),('kitchen',5146,78,272,36),('hoard',5244,64,270,40),('wine',5326,104,264,52),('drain',4670,270,346,32),('hypo',5000,110,352,34),('roots',5130,90,334,80),('tomb',5240,100,340,56),('mosaic',5356,90,350,18)])
def forge(L,x,y):
    L.rect(x-20,y-18,34,18,TER+4); [L.hl(x-20,y-18+j,34,TER+3) for j in range(4,18,5)]; L.hl(x-20,y-18,34,TER+6); L.poly([(x-20,y-52),(x+14,y-52),(x+18,y-38),(x-24,y-38)],TER+4); L.hl(x-24,y-38,43,TER+6); L.rect(x-10,y-58,14,8,TER+3); [L.px(x+i,y-19-int(h2(i,1,x)*4),[EMB+6,EMB+5,FIR+1,EMB+4][(i+40)%4]) for i in range(-14,10)]
    L.rect(x+22,y-9,8,9,WOO+4); L.rect(x+18,y-15,17,4,BRO+4); L.hl(x+18,y-15,17,BRO+6); L.rect(x+23,y-11,7,3,BRO+3); d=np.hypot(XX-x,(YY-y+16)); m=(L.im>=WOO)&(L.im<WOO+2)&(BAY<(40-d)/40.); L.im[m]=EMB+0; U.ALIVE.append(['ember',x+O,y-20])
def casks(L,x,y):
    for a,b in((-12,0),(2,0),(14,0),(-5,1),(9,1)):
        cx,cy=x+a,y-7-b*12; L.ell(cx,cy,6.5,6.5,WOO+4); L.ell(cx-.5,cy-.5,5,5,WOO+5); L.ell(cx-1,cy-1,2.5,2.5,WOO+6); L.px(cx,cy,WOO+2)

# ------------------------------------------------------------ 5 the harbour lanes: high houses, no view to the water
def s8(L):
    setg(250); G=250
    house_(L,X(5500),X(5612),44,TER,141,roof='tiles',wins=(X(5516),X(5552),X(5590)),wy=28,wh=16,edge=78,slant=.1,box=(X(5552),)); [window(L,X(a),118,10,15) for a in(5516,5552,5590)]; L.rect(X(5500),104,112,3,MAR+6); L.hl(X(5500),106,112,MAR+4); door(L,X(5514),G,18,44); arch(L,X(5552),X(5584),200,G); [amphora(L,X(a),G,1,c) for a,c in((5560,TER),(5575,GLD))]; L.app(L.box(X(5552),200,32,50),DIM); gutter(L,X(5606),58,G)
    far_wall(L,X(5452),X(5502),188,139); tree(L,X(5478),G-4,130,81,'cyp')
    # the warehouse with the crane
    house_(L,X(5612),X(5812),88,LIM,143,roof='frieze',wins=(X(5634),X(5780)),wy=32,edge=72,slant=.06); L.rect(X(5676),120,44,34,WOO+1); L.rect(X(5672),116,52,4,WOO+6); L.hl(X(5672),116,52,WOO+7); [L.vl(X(5676)+i,120,34,WOO+0) for i in range(0,44,9)]; sacks(L,X(5682),154); L.rect(X(5670),154,56,3,WOO+5); arch(L,X(5632),X(5664),196,G); casks(L,X(5648),G); L.app(L.box(X(5632),196,32,54),DIM); arch(L,X(5762),X(5796),200,G); sacks(L,X(5766),G); L.app(L.box(X(5762),200,34,50),DIM); crane(L,X(5736),G,92,34)
    # the dyers: basins in the street, frames with wet cloth, vats against the wall
    basin(L,5820,5862,VER); basin(L,6090,6130,ULT)
    far_wall(L,X(5812),X(5874),176,145,ROS); tree(L,X(5842),G,116,82,'cyp')
    house_(L,X(5874),X(6084),116,ROS,147,roof='blue' if False else 'tiles',wins=(X(5890),X(5928),X(5990),X(6050)),wy=30,edge=70); bay_(L,X(5884),X(5926),196,11); skeins_(L,X(5888),X(5924),200); L.app(L.box(X(5884),198,42,52),DIM); post(L,X(5880),190,BLU); post(L,X(5922),190,BLU); [vat(L,X(a),c) for a,c in((6030,ULT),(6054,SAF))]; L.app(L.box(X(6014),224,54,26)&(L.im<VER),SHADE); L.rect(X(5944),196,60,54,WOO+1); L.app(L.box(X(5944),196,60,54),DIM); post(L,X(5940),190); post(L,X(6000),190); skeins_(L,X(5948),X(5998),200)
    far_wall(L,X(6084),X(6152),186,149); vine(L,X(6086),X(6150),188,11,22)
    ground_(L,0,W,61); basin(L,5820,5862,VER,1); basin(L,6090,6130,ULT,1)
    rooms(L,[('cat',5470,62,272,42),('store',5552,78,270,46),('bats',5652,80,276,36),('tomb',5740,72,272,54),('pipes',0,0,0,0)][:4]+[('drain',5880,200,272,32),('wine',6150,1,0,0)][:1]+[('hoard',5912,66,324,42),('cistern',5480,150,336,66),('roots',5650,90,332,80),('mosaic',5750,100,352,18),('hypo',5990,100,324,34)])
def skeins_(L,x0,x1,y):
    L.hl(x0,y,x1-x0,WOO+5)
    for i,x in enumerate(range(x0+2,x1-5,8)):
        c=[VER,SAF,ULT,CLO][i%4]; h=[13,17,11,15][(i*3)%4]
        for j in range(h):
            for k in range(5): L.px(x+k,y+j,c+(5 if k<2 else 4 if k<4 else 3)-(1 if (j+k)%4==0 else 0))
def sacks(L,x,y):
    for a,b in((0,0),(13,0),(26,0),(6,1),(19,1)):
        for j in range(11):
            r=6-(j<2)*(2-j); [L.px(x+4+a+i,y-11-b*10+j,LIM+(6 if i<-2 else 5 if i<3 else 4)) for i in range(-r,r)]
        L.hl(x+2+a,y-12-b*10,4,LIM+4)
def basin(L,a,b,c,under=0):
    """a dyers' basin in the ground: walls of worked stone, stained with its colour; the dye itself moves in the game"""
    x0,x1=X(a),X(b)
    if not under: return
    for x in range(x0,x1):
        run=int(3+7*h2(x//3,1,a)+2*h2(x,2,a))
        for y in range(250,318):
            q=MAR+(3 if y<252 else 2 if (y-250)%6 and (x+(y-250)//6*7)%14 else 1); L.px(x,y,q if y<262-run else c+(1 if (x//3+y)%5 else 2))
    for s,xx in((0,x0-7),(1,x1)):
        L.rect(xx,250,7,66,MAR+4); L.vl(xx+(0 if s else 6),250,66,MAR+3); L.rect(xx,249,7,4,MAR+7); L.hl(xx,253,7,MAR+4); [L.hl(xx,y,7,MAR+3) for y in range(262,316,11)]; L.rect(xx,254,7,5,c+5)
    L.rect(x0-7,314,x1-x0+14,5,MAR+4); L.hl(x0-7,314,x1-x0+14,MAR+5); L.hl(x0-7,318,x1-x0+14,MAR+2)
def s9(L):
    setg(250); G=250
    # the long blind wall of the temple garden: here the beggars sit
    far_wall(L,X(6084),X(6152),186,149)
    wall(L,X(6152),112,182,G,LIM,151); L.rect(X(6150),106,186,6,MAR+6); L.hl(X(6150),106,186,MAR+7); L.hl(X(6150),111,186,MAR+4); frieze(L,X(6152),112,182,10,15); [column(L,X(a),124,G,12) for a in(6162,6206,6250,6294,6328)]; [arch(L,X(a),X(a+22),166,G-20,dark=BLU+2) for a in(6173,6217,6261)]; marble(L,X(6184),G-20,0); marble(L,X(6228),G-20,1); marble(L,X(6272),G-20,0); L.rect(X(6168),G-20,124,5,MAR+6); L.hl(X(6168),G-20,124,MAR+7); L.rect(X(6170),G-15,120,15,MAR+4); door(L,X(6303),G,17,44); shade(L,X(6150),X(6336),178,G,.04,15); tree(L,X(6180),112,70,91,'cyp') if False else None
    # the last house. It is closed up to the sky, so nobody sees round the corner
    house_(L,X(6336),X(6488),-8,ROS,153,roof='frieze',wins=(X(6352),X(6398),X(6446)),wy=28,wh=17,edge=104,slant=.14,box=(X(6398),)); [window(L,X(a),80,11,16) for a in(6352,6398,6446)]; [window(L,X(a),136,11,16) for a in(6352,6446)]; L.rect(X(6336),66,152,3,MAR+6); L.hl(X(6336),68,152,MAR+4); L.rect(X(6336),122,152,3,MAR+6); L.hl(X(6336),124,152,MAR+4); flowerbox(L,X(6346),97,22,7); bay_(L,X(6350),X(6412),196,13); sacks(L,X(6356),G); casks(L,X(6398),G); L.app(L.box(X(6350),198,62,52),DIM); post(L,X(6346),190); post(L,X(6408),190); door(L,X(6434),G,20,46); hanglamp(L,X(6424),196,0,4); sign(L,X(6470),180,'fish'); shade(L,X(6420),X(6488),150,G,-.3,3,t=DIM)
    L.vl(X(6487),0,250,MAR+3); L.vl(X(6486),0,250,MAR+5)
    ground_(L,0,X(6488)+1,71); rooms(L,[('press',6146,92,272,48),('cistern',6262,130,270,66),('cat',6412,64,274,42),('drain',6140,240,350,32),('kitchen',6400,80,348,36)])
def pennant(L,x,y,n,t,top=12): U.ALIVE.append(['flag',x,y,n])
PIECES=[(0,801,0,s0),(801,1400,690,s1),(1400,2000,1390,s2),(2000,2662,1990,s3),(2662,3320,2640,s4),(3320,4010,3300,s5),(4010,4634,3990,s6),(4634,5452,4654-20,s7),(5452,6152,5440,s8),(6152,6488,5900,s9)]
def piece(i):
    """-> x0, x1 and the picture of one piece"""
    global O
    a,b,o,f=PIECES[i]; O=o; U.ALIVE.clear(); L=Lay(); f(L); live=[[k,x+o if k!='ember' else x,y]+[v+o if k in('water','stream','rat','glint','mouse') else v for v in r] for k,x,y,*r in U.ALIVE]
    return a,b,L.im[:,a-o:b-o].copy(),[q for q in live if a<=q[1]<b]

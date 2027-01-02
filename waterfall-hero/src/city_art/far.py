"""What lies behind the street: sky, mountains with the old hill town (moves .2), and the houses of the town (moves .35). No sea, no masts, no open horizon over water.
CITY_W=... because these pictures are wider than a piece of street. Run by make.py."""
from parts import *
import backs as BK, sys
def sky_():
    L=sky(0); return L
def tower(L,x,y,w,h,c,seed):
    L.rect(x,y-h,w,h,c+4); L.rect(x+w,y-h+1,max(3,w//3),h-1,c+2); L.vl(x,y-h,h,c+5)
    for i in range(0,w,4): L.rect(x+i,y-h-3,2,3,c+4)
    for yy in range(y-h+6,y-6,12): L.rect(x+w//2-1,yy,2,4,c+1)
def aqueduct(L,x0,x1,y,h):
    """two rows of arches that carry water to the town"""
    for x in range(x0,x1):
        k=(x-x0)%13; top=y-h
        for yy in range(top,y+8):
            d=yy-top; lo=d>h*.42; kk=(x-x0)%13 if lo else (x-x0)*2%13; q=(d-h*.42) if lo else d; r=4.6 if lo else 4.6; c=kk-6.5
            open_=abs(c)<r and q>5+(r-math.sqrt(max(0,r*r-c*c))) ; 
            if d in(0,) : L.px(x,yy,FAR+5); continue
            if open_ : continue
            L.px(x,yy,FAR+(4 if c<0 else 3 if c<4 else 2))
def tholos(L,x,y):
    """a round temple"""
    for i in range(-15,16):
        l=5 if i<-9 else 4 if i<2 else 3 if i<9 else 2; L.vl(x+i,y-3,3,FAR+l); L.vl(x+i,y-24,4,FAR+l); h=int(9*math.sqrt(max(0,1-(i/16.)**2))); L.vl(x+i,y-24-h,h,RUF+(3 if i<-6 else 2 if i<5 else 1))
    L.rect(x-9,y-20,18,17,FAR+1)
    for i in(-14,-9,-3,3,9,13): L.vl(x+i,y-20,17,FAR+(5 if i<0 else 4 if i<8 else 2)); L.vl(x+i+1,y-20,17,FAR+(4 if i<0 else 3 if i<8 else 1))
    L.vl(x,y-37,4,GLD+6)
def colossus(L,x,y):
    """a golden figure over the town, so far away that it is only a glint"""
    L.rect(x-5,y-8,11,8,FAR+4); L.vl(x+6,y-8,8,FAR+2); [L.hl(x-2,y-9-j,4 if j<14 else 3,GLD+(6 if j%3 else 5)) for j in range(18)]; L.rect(x-1,y-30,3,4,GLD+6); L.line(x+2,y-24,x+6,y-33,GLD+6); L.px(x-1,y-30,GLD+7)
def smoke_(L,x,y,n,seed):
    for i in range(n):
        u=i/n; r=1.6+4*u; cx=x-26*u**1.3+2*math.sin(u*9+seed); cy=y-34*u; m=(np.hypot(XX-cx,(YY-cy))<r)&(BAY<1.1-u*1.1); L.im[m]=CLD+np.where((YY[m]-cy)<0,2,1)
def far_():
    L=Lay(); r=np.random.RandomState(5); pk=[(-6,46,60),(54,30,50)]; x=250
    while x<W+60: pk.append((x,int(36+34*r.rand()),int(56+30*r.rand()))); x+=r.randint(46,78)
    ridge(L,168,HIL,pk,12); pk=[(10,40,70)]; x=244
    while x<W+60: pk.append((x,int(14+30*r.rand()),int(44+30*r.rand()))); x+=r.randint(50,76)
    ridge(L,186,HIL+3,pk,15)
    # 1 the high town with the great temple: over the bazaar
    hill(L); temple(L,104,82); house(L,78,90,14,13,71,1,FAR,4); house(L,212,92,11,10,72,2,FAR,4); [cypress(L,*a) for a in((96,88,15),(206,90,18),(228,104,14),(70,98,13))]; garden(L,280,470,168,5,5); theatre(L,362,186,26,17)
    # 2 the water bridge over the plain: colonnade and roofs
    garden(L,470,720,178,5,8); aqueduct(L,476,706,176,30); [cypress(L,x,182+x%5,14+x%7) for x in(500,531,588,640,652,699)]; tower(L,706,178,12,46,FAR,1)
    # 3 a second hill, steeper, with a round temple: stairs and roofs
    L2=Lay(); hill(L2,860,112,34,210); L.over(L2); tholos(L,862,111); [house(L,x,y,12,11,x,x%3,FAR,4) for x,y in((812,128),(828,120),(892,121),(908,131),(796,141))]; [cypress(L,*a) for a in((846,113,16),(882,115,18),(921,140,15),(784,150,14))]; garden(L,950,1110,172,5,11)
    # 4 smoke of the potters, a wall with towers: workshops
    for x in range(1040,1290): h=int(14+3*math.sin(x*.021)); L.vl(x,172-h,h+10,FAR+(4 if x%3 else 3)); L.rect(x,172-h-2,1,2,FAR+5) if x%5<3 else None
    for x,h in((1036,34),(1108,30),(1184,38),(1262,30)): tower(L,x,176,13,h,FAR,x)
    for x,y,n in((1072,164,12),(1142,160,15),(1231,166,11)): smoke_(L,x,y,n,x)
    # 5 the last hill: a golden figure: harbour lanes
    L2=Lay(); hill(L2,1470,122,26,170); L.over(L2); colossus(L,1470,121); [house(L,x,y,12,12,x,x%3,FAR,4) for x,y in((1424,140),(1440,131),(1494,133),(1510,143),(1526,152))]; [cypress(L,*a) for a in((1456,124,17),(1486,126,15),(1408,150,16),(1541,160,14))]; garden(L,1290,1900,178,5,13); theatre(L,1690,188,28,15); aqueduct(L,1760,1900,172,26)
    return L
def near_():
    """the town itself. Its roofs rise and fall like the hills it is built on; here and there a square or a garden lets one see farther"""
    L=Lay(); r=np.random.RandomState(8)
    up=lambda x:16*math.sin(x*.0061+1.1)+10*math.sin(x*.017)+6*math.sin(x*.041)
    for q,(y,c,(a,b),h) in enumerate([(112,FAR,(60,232),11),(124,FAR,(28,262),13),(138,FAR,(0,W),15),(152,CIT,(-8,W),17),(170,CIT,(-8,W),20),(196,CIT,(-10,W),24),(214,CIT,(-10,W),20),(236,CIT,(-10,W),24),(262,CIT,(-10,W),30),(286,CIT,(-10,W),30),(312,CIT,(-10,W),30)]):
        x=a+r.randint(0,6)
        while x<b:
            first=0 if x<330 else [2,3,5,4,2,6,3,5,2,4][int(h2(int(x+40*math.sin(x*.013))//83,1,5)*10)]; w=r.randint(12,20)+(4 if c==CIT else 0); yy=int(y+up(x)*(1 if q<7 else .3))+r.randint(-3,4); k=r.rand()
            if q<first: x+=14; continue
            if k<.15: cypress(L,x+5,yy+3,16+r.randint(0,9)+(6 if c==CIT else 0)); x+=8; continue
            if k<.27: bush(L,x+8,yy+4,18,12,q*50+x); x+=13; continue
            if k>.965 and c==CIT: tower(L,x,yy+10,10,h+30,CIT,x); x+=16; continue
            house(L,x,yy+(14 if c==CIT else 8),w,h+r.randint(0,9)+(14 if c==CIT and y<210 else 8),r.randint(1,9999),[0,0,1,1,2][r.randint(0,5)],c,4 if c==FAR else 6); x+=w+r.randint(3,7)
            if r.rand()<.3: bush(L,x,yy+5,13,8,q*70+x)
    return L
if __name__=='__main__':
    import make
    k=sys.argv[1]; L={'sky':sky_,'far':far_,'near':near_}[k](); make.save(L.im[:320],{'sky':'city-sky','far':'city-far','near':'city-town'}[k]); 
    if len(sys.argv)>2: make.Image.fromarray(make.rgb(L.im[:320])).save(sys.argv[2])

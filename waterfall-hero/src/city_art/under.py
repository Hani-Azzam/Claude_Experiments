"""Below the street lies an older city. On a tall phone one sees a lot of it, so it is no wall: cellars, a drain with water, a cistern, buried things, and those who live there.
Every room tells the game in ALIVE what moves in it: [what, x, y, more]. Calm and dark, with few warm spots."""
from parts import *
ALIVE=[]
def dark(L,x0,x1,y0,y1,seed,round_=True,lev=0,col=None):
    """a room cut out of the ground: vaulted top, soft edge of worked stone"""
    col=MAR if col is None else col; w=x1-x0; r=min(w/2.,(y1-y0)*.62); cx=(x0+x1-1)/2.
    for y in range(y0-4,y1+3):
        for x in range(x0-5,x1+5):
            dx=abs(x-cx)/(w/2.); top=y0+(r*.55*(1-math.sqrt(max(0,1-min(1,dx)**2)))*1.6 if round_ else 0); ins=x0<=x<x1 and top<=y<y1
            if ins: L.px(x,y,col+lev)
            elif x0-5<=x<x1+5 and top-5<=y<y1+3 and dx<1.16:
                k=int((x if y<top+2 and dx<.9 else y)/6)+ (y>=y1)*3; L.px(x,y,GRD+(4 if k%2 else 3) if (y<y1) else GRD+4)
    L.hl(x0-5,y1,w+10,GRD+5); L.hl(x0-4,y1+1,w+8,GRD+3)
def glow(L,x,y,r,base=None,a=1.):
    """warm light on what is dark round a small lamp"""
    d=np.hypot(XX-x,(YY-y)*.9)+(noise(W,H,3,3,x)-.5)*4; m=(L.im>=0)&(L.im<N8)&((L.im&7)<2)&(BAY<a*(r-d)/r*1.5); L.im[m]=TER+1; m2=m&(BAY<(r*.55-d)/(r*.5)); L.im[m2]=TER+2
def lamp(L,x,y,r=22):
    glow(L,x,y-3,r); L.hl(x-3,y,7,GLD+4); L.hl(x-2,y+1,5,GLD+3); L.px(x+3,y-1,GLD+5); ALIVE.append(['lamp',x+3,y-2])
def jars(L,x0,x1,y0,y1,s):
    dark(L,x0,x1,y0,y1,s); lamp(L,(x0+x1)//2+8,y0+24,20); x=x0+8; q=0
    while x<x1-6:
        A=Lay(); amphora(A,x,y1,[2,0,1,0,2][(q+s)%5],[TER,GLD,TER,BLU][(q+s)%4],0,'old'); A.app(A.im>=0,SHADE); L.over(A); x+=10 if q%2 else 12; q+=1
def cat(L,x0,x1,y0,y1,s):
    dark(L,x0,x1,y0,y1,s); lamp(L,x1-10,y0+22,20)
    for i,(a,b) in enumerate(((x0+9,0),(x0+24,0),(x0+39,0),(x0+16,1),(x0+31,1))):
        for j in range(12):
            r=8-(j<2)*(2-j)*2-(j>10); 
            for q in range(-int(r),int(r)): L.px(a+q,y1-12-b*11+j,LIM+(3 if q<-3 else 2 if q<3 else 1)+(1 if j==2 else 0))
        L.px(a,y1-13-b*11,LIM+3); L.px(a+1,y1-13-b*11,LIM+2)
    ALIVE.append(['cat',x0+24,y1-23])
def cistern(L,x0,x1,y0,y1,s):
    dark(L,x0,x1,y0,y1,s,lev=0); m=(y0+y1)//2+6
    for y in range(y0,m):              # light falls through a grating
        for x in range(x0,x1):
            if L.at(x,y)==MAR and abs(x-(x0+(x1-x0)*.3)-(y-y0)*.45)<7+(y-y0)*.1 and BAY[y%H,x]<.42: L.px(x,y,MAR+1)
    for y in range(m,y1):
        for x in range(x0,x1): L.px(x,y,BLU+(1 if (y-m)>9 or h2(x//5,y,s)>.3 else 2))
    L.hl(x0,m,x1-x0,BLU+3)
    n=max(2,(x1-x0)//30)
    for i in range(n):
        x=int(x0+(x1-x0)*(i+.5)/n)
        for y in range(y0+4,m+1): 
            for q in range(-3,4): L.px(x+q,y,MAR+(3 if q<-1 else 2 if q<2 else 1))
        L.hl(x-5,y0+10,11,MAR+3); L.hl(x-4,y0+11,9,MAR+2)
        for y in range(m+1,y1-2,2): L.hl(x-3+(y//2)%2,y,6,BLU+2)
    ALIVE.append(['water',x0+1,m,x1-1]); ALIVE.append(['drip',int(x0+(x1-x0)*.63),y0+5,m])
def drain(L,x0,x1,y0,y1,s):
    """the big drain: water runs in it along the whole quarter, rats run beside it"""
    for y in range(y0,y1):
        for x in range(x0,x1): L.px(x,y,(GRD+(1 if (y-y0)%6==5 or (x+(y-y0)//6*8)%16==0 else 0)) if y<y1-7 else BLU+1)
    for x in range(x0-3,x1+3):
        for j in range(4): L.px(x,y0-4+j,GRD+((4 if x//9%2 else 3)-(j==3))); L.px(x,y1+j,GRD+(4 if j==0 else 2))
    for x in range(x0+18,x1,46):
        for y in range(y0,y1-6): 
            for q in range(5): L.px(x+q,y,GRD+(3 if q==0 else 2 if q<4 else 1))
    L.rect(x0,y1-10,x1-x0,3,GRD+2); L.hl(x0,y1-10,x1-x0,GRD+4); L.hl(x0,y1-7,x1-x0,BLU+2)
    ALIVE.append(['stream',x0+1,y1-6,x1-1]); ALIVE.append(['rat',x0+4,y1-10,x1-4])
def mosaic(L,x0,x1,y0,y1,s):
    """a floor of small coloured stones from long ago, broken at both ends"""
    nn=noise(W,H,6,5,s); cx=(x0+x1)//2
    for y in range(y0,y1):
        for x in range(x0,x1):
            e=min(x-x0,x1-x,(y-y0)*3+4)/12.
            if nn[y,x%W]>e+.15: continue
            if (x+y*2)%3==0: L.px(x,y,GRD+1); continue
            j=y-y0; h=y1-y0; c=MAR+3
            if j in(2,3,h-4,h-3): c=RED+2 if (x//4)%2 else MAR+3
            elif j==5 or j==h-6: c=BLU+3
            elif (((x-cx)%26)-13)**2/90.+((j-h/2)**2)/((h*.3)**2)<1: c=[GLD+3,RED+3,BLU+3][((x-cx)//26)%3] if ((((x-cx)%26)-13)**2/90.+((j-h/2)**2)/((h*.3)**2))>.45 else MAR+3
            L.px(x,y,c)
def head(L,x0,x1,y0,y1,s):
    """the marble head of a giant statue, lying on its cheek in the earth"""
    cx,cy=(x0+x1)//2,(y0+y1)//2; r=min((x1-x0)/2.,(y1-y0)*.62); nn=noise(W,H,5,4,s)
    for y in range(y0-4,y1+6):
        for x in range(x0-6,x1+6):
            d=math.hypot((x-cx)/((x1-x0)/2.+5),(y-cy)/((y1-y0)/2.+5))+ (nn[y,x]-.5)*.2
            if d<1: L.px(x,y,WOO+(0 if d<.85 else 1))
    R=21
    for y in range(-R,R+1):
        for x in range(-R-8,R+9):
            u=x/26.; v=y/19.; d=u*u+v*v
            if d<1:
                l=.55-u*.25-v*.55+(.2 if nn[cy+y,cx+x]>.7 else 0); c=MAR+(4 if l>.95 else 3 if l>.55 else 2 if l>.2 else 1)
                if x>7:                        # hair in waves
                    c=MAR+(3 if math.sin(x*.9+math.sin(y*.35)*2)>.1 else 1)
                L.px(cx+x,cy+y,c)
    for a,b,w,c in((-12,-9,3,0),(-12,7,3,0),(-20,-1,8,4),(-20,0,8,3),(-20,1,7,1),(-22,-5,1,1),(-22,5,1,1),(-15,-12,2,1),(-15,10,2,1)): L.rect(cx+a,cy+b,w,2 if w==3 else 1,MAR+c)
    L.vl(cx-23,cy-4,8,MAR+1); L.line(cx-4,cy-17,cx+1,cy-6,MAR+1); L.line(cx+1,cy-6,cx-2,cy+2,MAR+1)
def hoard(L,x0,x1,y0,y1,s):
    """somebody hid his coins here and never came back"""
    nn=noise(W,H,5,4,s); cx=(x0+x1)/2
    for y in range(y0,y1):
        for x in range(x0,x1):
            d=math.hypot((x-cx)/((x1-x0)/2.),(y-(y0+y1)/2.)/((y1-y0)/2.))+(nn[y,x]-.5)*.5
            if d<1: L.px(x,y,WOO+0)
    for x in range(x0+6,x1-6):
        h=int(9*(1-((x-cx)/((x1-x0)/2.-6))**2)+nn[5,x]*3)
        for j in range(h): L.px(x,y1-5-j,GLD+(3 if h2(x,j,s)>.5 else 2) if j<h-1 else SAF+(4 if h2(x,1,s)>.5 else 2))
    amphora(L,int(cx)+9,y1-10,0,GLD,0,'old'); ALIVE.append(['glint',x0+8,y1-12,x1-8])
def roots(L,x0,x1,y0,y1,s):
    """the roots of an old tree, and a mole who lives there"""
    nn=noise(W,H,7,5,s)
    for y in range(y0,y1):
        for x in range(x0,x1):
            d=abs(x-(x0+x1)/2.)/((x1-x0)/2.)+((y-y0)/(y1-y0+.1))**2*.5+(nn[y,x]-.5)*.5
            if d<1: L.px(x,y,LIM+0 if nn[y,x]<.62 else TER+0)
    r=np.random.RandomState(s)
    for q in range(9):
        x=(x0+x1)/2.+r.randint(-14,15); a=(x-(x0+x1)/2.)*.05+r.rand()*.4-.2; 
        for j in range(y0-3,int(y0+(y1-y0)*(.5+.5*r.rand()))):
            a+=(r.rand()-.5)*.25; x+=a*.8; w=3 if j<y0+12 else 2 if j<y0+26 else 1; L.hl(x,j,w,TER+2); L.px(x,j,TER+3)
def hypo(L,x0,x1,y0,y1,s):
    """the heating of the bath: small pillars of brick, and the fire behind them"""
    for y in range(y0,y1):
        for x in range(x0,x1): L.px(x,y,WOO+0)
    L.rect(x0-4,y0-4,x1-x0+8,4,GRD+4); L.hl(x0-4,y0-1,x1-x0+8,GRD+2); L.rect(x0-4,y1,x1-x0+8,3,GRD+3)
    glow(L,x0+18,y1-6,46,a=1.3)
    for x in range(x0+8,x1-4,15):
        for y in range(y0,y1): L.hl(x,y,6,TER+(1 if (y-y0)%4==3 else 3 if x<x0+50 else 2)); L.px(x,y,TER+(4 if x<x0+50 else 3))
    ALIVE.append(['fire',x0+19,y1-1])
def mouse(L,x0,x1,y0,y1,s):
    """a mouse at home: a lamp, a table, a bed of wool, a wheel of cheese"""
    dark(L,x0,x1,y0,y1,s); glow(L,x0+20,y1-14,24,a=1.4); L.rect(x0+12,y1-9,16,2,WOO+6); L.vl(x0+14,y1-7,7,WOO+4); L.vl(x0+25,y1-7,7,WOO+4); L.rect(x0+15,y1-11,3,2,CLO+3); ALIVE.append(['lamp',x0+22,y1-11])
    L.rect(x1-24,y1-6,18,5,VER+2); L.rect(x1-25,y1-9,6,6,CLO+4); L.hl(x1-24,y1-6,18,VER+4); L.rect(x1-26,y1-1,22,1,WOO+5)
    for j in range(6): L.hl(x0+34-(j<1),y1-6+j,9+(j>1),SAF+(5 if j<2 else 4))
    L.px(x0+37,y1-3,SAF+1); L.px(x0+41,y1-4,SAF+1); L.rect(x0+6,y0+14,9,7,LIM+3); L.rect(x0+7,y0+15,7,5,BLU+3); ALIVE.append(['mouse',x0+31,y1-1,x1-27])
def tomb(L,x0,x1,y0,y1,s):
    """niches with urns on both sides of a painted door"""
    L.rect(x0,y0,x1-x0,y1-y0,GRD+2); L.hl(x0,y0,x1-x0,GRD+5); L.hl(x0,y1,x1-x0,GRD+4); cx=(x0+x1)//2; L.rect(cx-11,y0+8,22,y1-y0-8,RED+1); L.rect(cx-9,y0+10,18,y1-y0-10,RED+2); L.vl(cx,y0+10,y1-y0-10,RED+1)
    for yy in(y0+16,y1-12): 
        for xx in(cx-6,cx-3,cx+3,cx+6): L.px(xx,yy,GLD+4)
    L.hl(cx-13,y0+6,26,MAR+4); L.hl(cx-13,y0+7,26,MAR+2)
    for a in(x0+6,x1-22):
        for b in(y0+6,y0+27):
            if b+16<=y1: 
                L.rect(a,b,16,15,MAR+0); L.hl(a,b+15,16,GRD+4); A=Lay(); amphora(A,a+8,b+15,0,[TER,BLU,GLD][(a+b)%3],0,'old'); A.app(A.im>=0,SHADE); L.over(A)
    glow(L,cx+14,y1-8,14)
def wine(L,x0,x1,y0,y1,s):
    dark(L,x0,x1,y0,y1,s); lamp(L,x0+11,y0+24,22); A=Lay(); g=[]
    for i,x in enumerate(range(x0+20,x1-10,29)): 
        pithos(A,x,y1,min(36,y1-y0-16)-(i%2)*4,[TER,ROS][i%2]); 
    A.app(A.im>=0,SHADE); L.over(A)
    for y in range(y0+6,y1,5): L.hl(x1-11,y,8,WOO+5)
    L.vl(x1-12,y0+2,y1-y0-2,WOO+6); L.vl(x1-3,y0+2,y1-y0-2,WOO+4)
def press(L,x0,x1,y0,y1,s):
    """an olive press: a long beam, a stone, a basin"""
    dark(L,x0,x1,y0,y1,s); lamp(L,x1-16,y0+22,22); b=y1; L.rect(x0+14,b-7,26,7,MAR+2); L.hl(x0+13,b-8,28,MAR+4); [L.rect(x0+17,b-12-j*4,20,3,BRO+(3 if j%2 else 2)) for j in range(4)]; L.line(x0+4,b-34,x1-14,b-24,WOO+5,4); L.line(x0+4,b-36,x1-14,b-26,WOO+6); L.rect(x0+4,b-40,4,40,WOO+4)
    L.vl(x1-22,b-24,8,CLO+3); L.rect(x1-28,b-17,13,12,MAR+3); L.hl(x1-28,b-17,13,MAR+4); L.vl(x1-16,b-17,12,MAR+1); L.rect(x0+42,b-5,9,5,TER+3); L.hl(x0+42,b-5,9,OLI+5)
def well(L,x0,x1,y0,y1,s):
    """a shaft down to the ground water. The bucket hangs in the game"""
    for y in range(y0,y1):
        for x in range(x0-4,x1+4): L.px(x,y,(WOO+0 if x0+1<x<x1-3 else WOO+1) if x0<=x<x1 else GRD+((4 if (y//6)%2 else 3)-(x>=x1)))
    L.rect(x0,y1-10,x1-x0,10,BLU+2); L.hl(x0,y1-10,x1-x0,BLU+4); L.hl(x0-4,y1,x1-x0+8,GRD+4); ALIVE.append(['bucket',(x0+x1)//2,y0,y1-10]); ALIVE.append(['water',x0+1,y1-10,x1-1])
def kitchen(L,x0,x1,y0,y1,s):
    """a pot over a fire, a shelf, onions on a string"""
    dark(L,x0,x1,y0,y1,s); glow(L,x0+24,y1-6,34,a=1.5); L.line(x0+13,y1,x0+23,y1-22,WOO+5); L.line(x0+35,y1,x0+25,y1-22,WOO+5); L.vl(x0+24,y1-22,6,BRO+3)
    for j in range(9): r=[6,7,8,8,8,8,7,6,4][j]; L.hl(x0+24-r,y1-17+j,2*r,BRO+2); L.hl(x0+24-r,y1-17+j,3,BRO+4)
    ALIVE.append(['fire',x0+24,y1-1]); L.rect(x1-30,y0+20,20,2,WOO+5); [L.rect(x1-28+i*6,y0+16,4,4,[TER,BLU,GLD][i]+3) for i in range(3)]; L.rect(x1-31,y1-9,22,9,WOO+4); L.hl(x1-32,y1-10,24,WOO+6); L.rect(x1-27,y1-13,7,3,TER+4)
    for i in range(4): L.ell(x0+44,y0+14+i*4,2,2,LIM+(3 if i%2 else 2))
def store(L,x0,x1,y0,y1,s):
    """broken statues that nobody wants any more"""
    dark(L,x0,x1,y0,y1,s); lamp(L,x0+14,y0+20,20); A=Lay(); marble(A,x0+24,y1,s%2); A.im[:y1-36]=-1; herm(A,x1-14,y1); A.app(A.im>=0,SHADE); L.over(A); R=[(x0+38,y1-5,7),(x0+47,y1-4,5)]
    for cx,cy,r in R: L.ell(cx,cy,r,r*.8,MAR+2); L.ell(cx-1,cy-1,r-2,r*.8-2,MAR+3)
def bats(L,x0,x1,y0,y1,s):
    """a dry hole in the rock, where bats hang"""
    nn=noise(W,H,7,5,s); cx=(x0+x1)/2.
    for y in range(y0,y1):
        for x in range(x0,x1):
            d=math.hypot((x-cx)/((x1-x0)/2.),(y-(y0+y1)/2.-3)/((y1-y0)/2.))+(nn[y,x]-.5)*.45
            if d<1: L.px(x,y,WOO+0 if d<.9 else WOO+1)
    for i in range(int((x1-x0)/15)): x=int(x0+12+i*13+h2(i,1,s)*6); y=int(y0+9+h2(i,2,s)*5+abs(x-cx)*.12); ALIVE.append(['bat',x,y])
    for i in range(5): x=int(x0+16+h2(i,3,s)*(x1-x0-32)); h=3+int(h2(i,4,s)*7); [L.hl(x-(j*3//h-1)//2-1,y1-4-h+j,1+j*3//h,GRD+(3 if j<h-1 else 2)) for j in range(h)]
ROOMS=dict(jars=jars,cat=cat,cistern=cistern,drain=drain,mosaic=mosaic,head=head,hoard=hoard,roots=roots,hypo=hypo,mouse=mouse,tomb=tomb,wine=wine,press=press,well=well,kitchen=kitchen,store=store,bats=bats)

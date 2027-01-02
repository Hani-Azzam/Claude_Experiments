"""The thieves' galley: 920 px from the ram to the plumes of the stern. Ship coordinates: x 10 (tip of the ram) to 930, G is the deck.
Places to stand: fore deck 26, cargo 26 and 50, house roof 66, mast basket 78, poop 30 (px over the deck)."""
from harbour import *
import people as PP
G=362; WL=G+52; SW=960; T=4.0
SY,SX_=np.mgrid[0:H,0:SW]
def w_(t,n=1,p=0): return math.sin(2*math.pi*n*t/T+p)
def h2v(x,y,s=0):
    M=0xffffffff; n=(np.asarray(x).astype(np.int64)*374761393+np.asarray(y).astype(np.int64)*668265263+int(s)*1274126177)&M; n=((n^(n>>13))*1274126177)&M; return ((n^(n>>16))&0xffff)/65536.
def sst(x,a,b): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def spline(pts,n):
    P_=np.array(pts,float); m=len(P_)-1; out=[]
    for i in range(n):
        u=i/(n-1)*m; k=min(m-1,int(u)); f=u-k; p0,p1,p2,p3=P_[max(0,k-1)],P_[k],P_[k+1],P_[min(m,k+2)]
        out.append(.5*(2*p1+(p2-p0)*f+(2*p0-5*p1+4*p2-p3)*f*f+(3*p1-p0-3*p2+p3)*f**3))
    return np.array(out)
def stroke(L,pts,w0,w1,lev,n=90,out=None,pw=1.):
    """a round limb along a curve. lev: colours from the lit side to the dark side"""
    q=spline(pts,n); r=(w0+(w1-w0)*np.linspace(0,1,n)**pw)/2; R=max(w0,w1)
    x0,x1=int(q[:,0].min()-R-2),int(q[:,0].max()+R+3); y0,y1=int(q[:,1].min()-R-2),int(q[:,1].max()+R+3)
    x0,y0=max(0,x0),max(0,y0); x1,y1=min(L.w,x1),min(L.h,y1); yy,xx=np.mgrid[y0:y1,x0:x1]; ex=xx[...,None]-q[:,0]; ey=yy[...,None]-q[:,1]; d=np.hypot(ex,ey)-r; k=d.argmin(-1); dm=np.take_along_axis(d,k[...,None],-1)[...,0]; m=dm<=.3
    dx=np.take_along_axis(ex,k[...,None],-1)[...,0]; dy=np.take_along_axis(ey,k[...,None],-1)[...,0]; l=(-dx*.62-dy*.78)/np.maximum(r[k],.6); v=np.clip(((1-l)/2*len(lev)),0,len(lev)-.01).astype(int); c=np.array(lev)[v]
    sub=L.im[y0:y1,x0:x1]
    if out is not None: o=(dm<=1.3)&~m; sub[o]=out
    sub[m]=c[m]; return q
def disc(L,cx,cy,r,lev,ry=None):
    ry=r if ry is None else ry; x0,x1,y0,y1=int(cx-r-1),int(cx+r+2),int(cy-ry-1),int(cy+ry+2); yy,xx=np.mgrid[y0:y1,x0:x1]; ex,ey=(xx-cx)/r,(yy-cy)/ry; d=ex*ex+ey*ey; l=-(ex*.62+ey*.78); v=np.clip((1-l)/2*len(lev),0,len(lev)-.01).astype(int)
    for a,b in zip(*np.nonzero(d<=1)): L.px(x0+b,y0+a,lev[v[a,b]])
# ------------------------------------------------------------ the lines of the hull
_x=np.arange(SW).astype(float)
TP=np.where(_x<124,-26-((np.clip(124-_x,0,99))/40)**2*36,-26+26*sst(_x,226,264))
TP=np.where(_x>800,-30*sst(_x,812,850)-np.clip((_x-850)/46,0,2)**2*46,TP); TP=G+TP
LXE=np.interp(np.arange(H),[G-90,G-62,G-40,G-10,G+15,G+30,G+50,G+66],[82,84,89,97,95,87,72,76])
RXE=np.interp(np.arange(H),[G-90,G-75,G-30,G,G+20,G+36,G+52,G+66],[899,897,893,884,868,848,820,786])
WAVE=["..XXXX....",".XX..XX...","XX.X..X...","X..XX.....","X...X....X","XX......XX","XXXXXXXXXX"]; WV=np.array([[c=='X' for c in r] for r in WAVE])
def floor(x):
    """where his feet are on the walking line, x in ship coordinates"""
    if x<240: return G-26
    if x<254: return G-17
    if x<268: return G-9
    if x<806: return G
    if x<818: return G-10
    if x<830: return G-20
    return G-30
def hull(S):
    x,y=SX_,SY; tp=TP[x]; d=y-np.round(tp); ins=(x>=LXE[y])&(x<=RXE[y])&(d>=0)&(y<WL+14)
    nn=noise(SW,H,46,3,5); n2=noise(SW,H,7,2,6)
    bow=np.clip((190-x)/110.,0,1); st=np.clip((x-760)/130.,0,1)
    lum=5.0+1.1*bow-1.3*st-np.clip((d-24)/34.,0,1.3)*1.5+(nn-.5)*1.5+(n2-.5)*.7
    row=((d-25)//6).astype(int); k=(d-25)%6; seam=((x+row*29+(h2v(row,3)*40).astype(int))%58)==0
    lum=lum+np.where(k==0,1.1,0)-np.where(k==5,1.6,0)-np.where(seam,1.5,0)+(h2v((x+row*29)//58,row,4)-.5)*1.1
    lv=np.clip(np.round(lum),1,7).astype(int); c=HUL+lv
    edge=(x-LXE[y]<3); c=np.where(edge,HUL+7,c); c=np.where(RXE[y]-x<3,HUL+1,c)
    # painted strakes
    wv=WV[np.clip(d-4,0,6).astype(int),x%10]&(d>=4)&(d<=10); dark=(st>.45)|False
    c=np.where((d>=3)&(d<12),np.where(wv,CLO+np.where(d>8,5,6)-dark,ULT+np.where(d==3,4,5)-dark),c)
    c=np.where(d<3,DEK+np.select([d==0,d==1],[7,6],4),c); c=np.where((d==12)|(d==13),GLD+np.where(d==12,6,4),c)
    rb=(d>=14)&(d<22); c=np.where(rb,VER+np.select([d==14,d==21],[5,3],4)-(dark&(d>14)),c); ros=(x%18)
    c=np.where(rb&(d>=16)&(d<=19)&(ros>=7)&(ros<=10)&~(((ros==7)|(ros==10))&((d==16)|(d==19))),GLD+np.where(d<18,7,5),c)
    c=np.where((d==22)|(d==23),GLD+np.where(d==22,6,4),c); c=np.where(d==24,HUL+1,c)
    S.im[ins]=c[ins]
    w=ins&(np.abs(d-43)<=1)&(d<46); S.im[w]=(HUL+np.select([d==42,d==43],[7,6],3))[w]; w=ins&(d==45); S.im[w]=HUL+1
    # the red cheek of the bow with its golden edge
    bx=168+14*np.cos((d-24)/46.*3.1)+ (d-24)*.10; ch=ins&(d>=25)&(x<bx); S.im[ch]=(RED+np.clip(np.round(5.6-(d-30)/26.+np.clip((130-x)/60.,-.5,1)*.9+(nn-.5)*1.1-(k==5)*1.0+(k==0)*.6),2,7).astype(int))[ch]
    e=ins&(d>=25)&(x>=bx)&(x<bx+4); S.im[e]=(GLD+np.where(x<bx+1,7,np.where(x<bx+3,6,4)))[e]
    e=ins&(d>=25)&(x>=bx+4)&(x<bx+6); S.im[e]=HUL+1
def eye(S,cx,cy):
    a=27.
    for i in range(-30,31):
        u=i/a; hu=12.5*max(0,1-abs(u)**2.1)*(1 if i<0 else 1); hd=10*max(0,1-abs(u)**2.0)
        for j in range(-16,15):
            f=j/(hu if j<0 else hd) if (hu if j<0 else hd)>.3 else 9
            if abs(f)<=1: S.px(cx+i,cy+j,CLO+(7 if j<3 and i<12 else 6 if j<6 else 5)- (2 if j<-hu+3.2 else 0))
            elif (j<0 and -hu-3.2<j) or (j>=0 and j<hd+2.2): 
                if abs(i)<=a+1: S.px(cx+i,cy+j,HUL+0)
    for i in range(0,16): S.rect(cx+a-1+i,cy-1+round(i*i*.03),1,3 if i<8 else 2,HUL+0); S.rect(cx-a-i*.7,cy-1+round(i*.5),1,3 if i<6 else 2,HUL+0)
    disc(S,cx+1,cy-1,9.6,[BLU+3,BLU+4,BLU+5,BLU+5,BLU+6]); disc(S,cx+1,cy-1,7.3,[BLU+5,BLU+5,BLU+6,BLU+6,BLU+7]); disc(S,cx+1,cy-1,4.6,[HUL+0]); S.rect(cx-5,cy-6,4,4,CLO+7); S.rect(cx+5,cy+2,2,2,BLU+7)
    for i in range(-30,34):                     # the angry brow
        y=cy-19+round(.0075*(i+8)**2*.9)-round(i*.10); S.rect(cx+i,y,1,2 if i<-24 or i>27 else 4,GLD+6); S.px(cx+i,y,GLD+7); S.px(cx+i,y+(1 if i<-24 or i>27 else 3),GLD+4); S.px(cx+i,y+(2 if i<-24 or i>27 else 4),RED+2)
def ram(S):
    y0=G+47
    for y in range(y0-14,WL+14):                # the sleeve, nailed over the planks
        e=LXE[y]+34-((y-y0)/9.)**2*3 if y<y0+8 else LXE[y]+31
        for x in range(int(LXE[y])-1,int(e)):
            u=(y-y0+14)/28.; l=7 if u<.1 else 6 if u<.35 else 5 if u<.6 else 3; 
            if e-x<3: l=min(7,l+1) if e-x>1 else 2
            S.px(x,y,GLD+l)
    for q in range(5): S.rect(106-abs(q-2)*1.5,y0-10+q*5,2,2,GLD+(7 if q<3 else 5)); S.px(107-abs(q-2)*1.5,y0-9+q*5,GLD+3)
    for i in range(0,78):
        x=10+i; h=8+i*.15+(3 if i>52 else 0); y=y0-i*.05
        for j in range(int(h)):
            u=j/h; l=7 if u<.14 else 6 if u<.34 else 4 if u<.42 else 7 if u<.5 else 5 if u<.66 else 3 if u<.73 else 5 if u<.82 else 3 if u<.93 else 1
            if i<2 and l>3: l=7
            S.px(x,y-h/2+j,GLD+l)
    for q,a in((34,0),(36,0),(62,1),(64,1),(66,1)): S.vl(q+10,y0-8-(q>50)*2,15+(q>50)*5,GLD+(7 if q%4 else 3))
    o=HUL+0; cx,cy=77,G+8                        # the small one: a ram's head with its horn
    stroke(S,[(cx+20,cy+1),(cx+8,cy-1),(cx,cy+2),(cx-5,cy+7)],13,7,[GLD+7,GLD+6,GLD+5,GLD+4,GLD+2],50,o)
    stroke(S,[(cx+3,cy-5),(cx+10,cy-6),(cx+14,cy+1),(cx+10,cy+7),(cx+4,cy+5),(cx+5,cy+1)],4,2.4,[CLO+7,CLO+6,CLO+4],50,GLD+1); S.rect(cx-2,cy+1,2,2,o)
def stem(S):
    """the bow post: curls back over the fore deck like a wave"""
    o=HUL+0
    stroke(S,[(94,G-30),(88,G-54),(81,G-80),(78,G-102),(84,G-121),(101,G-129),(117,G-121),(119,G-107),(108,G-101),(101,G-108),(106,G-113)],17,5,[GLD+7,GLD+6,GLD+6,GLD+5,GLD+4,GLD+2],160,o,.8)
    stroke(S,[(94,G-34),(89,G-56),(83,G-80),(81,G-101),(86,G-117),(99,G-124)],5,2,[RED+6,RED+5,RED+4],100)
    for k in range(7): a,b=[(91,46),(88,57),(85,69),(83,81),(82,93),(84,105),(91,116)][k]; S.rect(a-1,G-b,3,2,GLD+7)
    S.rect(82,G-38,22,5,BLU+5); S.hl(82,G-39,22,GLD+7); S.hl(82,G-33,22,GLD+4); S.hl(82,G-38,22,BLU+6)
    for i in range(83,103,4): S.rect(i,G-37,2,2,CLO+6)
def plumes(S):
    """the fan of the stern: five feathers bend over the helmsman"""
    o=HUL+0
    for k,(c,a) in enumerate(((GLD,0),(RED,1),(GLD,2),(BLU,3),(GLD,4))):
        k2=4-k; stroke(S,[(893+a*1.2,G-62),(907-k*1.5+4,G-84-k*2),(909-k*5+6,G-118-k*3),(895-k*9+8,G-150+k*2),(868-k*7+4,G-160+k*13),(852-k*1,G-146+k*17),(857+k*1,G-136+k*17)],9-k*.3,3.4,[c+7,c+6,c+5,c+4,c+2],120,o)
    S.rect(884,G-66,24,5,BLU+5); S.hl(884,G-67,24,GLD+7); S.hl(884,G-61,24,GLD+4)
    disc(S,896,G-76,8.5,[GLD+7,GLD+6,GLD+5,GLD+4,GLD+3]); disc(S,896,G-76,5,[RED+6,RED+5,RED+4]); S.rect(895,G-79,2,6,GLD+7); S.rect(893,G-77,6,2,GLD+7)
EMB=['octo','star','crab','wave','moon','sun','fish','eye']
def shield(S,cx,cy,k,r=9):
    c=[(CLO,BLU),(RED,GLD),(BLU,CLO),(GLD,RED),(CLO,RED),(BLU,GLD),(RED,CLO),(GLD,BLU)][k%8]; a,b=c
    disc(S,cx+1,cy+2,r+.2,[HUL+1]); disc(S,cx,cy,r+.2,[GLD+7,GLD+6,GLD+5,GLD+4,GLD+3]); disc(S,cx,cy,r-1.8,[a+7,a+6,a+6,a+5,a+5,a+4]); f=b+(5 if b!=CLO else 7)
    if b==GLD: f=GLD+7
    A=[["..XXX..",".XXXXX.",".XoXoX.","..XXX..",".X.X.X.","X..X..X","X.X.X.X"],["...X...","...X...",".XXXXX.","..XXX..","..XXX..",".X...X."],["X.....X","X.X.X.X",".XXXXX.","XXXXXXX",".XXXXX.","X.X.X.X"],["..XXX..",".X...X.","X..XX.X","X.X...X","X..X..X",".X...X.","..XXX.."],["..XXX..",".XXX...","XXX....","XXX....","XXX....",".XXX...","..XXX.."],["X..X..X",".X.X.X.","..XXX..","XXXXXXX","..XXX..",".X.X.X.","X..X..X"],["......X","..XXX.X",".XoXXXX","XXXXXX.",".XXXXXX","..XXX.X"],[".......","..XXX..",".X.X.X.","X..X..X",".X.X.X.","..XXX.."]][k%8]
    S.art(cx-3,cy-3,A,{'X':f,'o':a+6})
def oar_at(i,t): x0=294+i*36; return x0,G+33,x0-34+2.2*w_(t,1,i*.45),WL+17
def oars(S,t,front):
    """they lie in the water and move a little with the swell"""
    for i in range(15):
        x0,y0,x1,y1=oar_at(i,t)
        if not front: disc(S,x0,y0,5.5,[GLD+7,GLD+6,GLD+5,GLD+4,GLD+3]); disc(S,x0,y0,3.9,[HUL+0]); continue
        S.line(x0+1,y0+2,x1+2,y1+2,HUL+1,2); S.line(x0,y0,x1,y1,WOO+6,3); S.line(x0-1,y0-1,x1-1,y1-1,WOO+7); S.line(x0+1,y0+1,x1+1,y1+1,WOO+4)
        for u in(.26,.34): a=x0+(x1-x0)*u; b=y0+(y1-y0)*u; S.line(a-1,b-1,a+1,b+1,VER+5,2)
def blades(L,t,ox,oy):
    """what the water lets through of them"""
    for i in range(15):
        x0,y0,x1,y1=oar_at(i,t); x=x1+ox; y=y1+oy
        for j in range(13):                     # the shaft goes on under the surface, bent by the waves
            u=j/13.; y2=WL-1+oy+(y-8-WL+1-oy)*u; x2=x+6+(34.*(y-8-y2)/50.); L.px(x2,y2,WOO+5); L.px(x2+1,y2,WOO+(4 if j%3 else 6)); L.px(x2+2,y2,SEA+3)
        for j in range(15):
            w=3 if j<2 else 5 if j<4 else 7; xx=x+6-j*.95+1.1*math.sin((y+j)*1.3+2*math.pi*t/T+i)
            for a in range(w): L.px(xx-w/2+a,y-8+j,(WOO+(6 if a<2 else 5) if j<5 else SEA+(5 if a<w*.5 else 4)) if j%4!=3 or j<5 else SEA+3)
def planks(S,x0,x1,y0,y1,l=5,seed=0):
    for y in range(y0,y1):
        j=y-y0
        for x in range(x0,x1):
            b=(x+int(h2(j//2,seed)*50))//40; v=h2(b,j//2,seed+1); c=l+(1 if v>.72 else -1 if v<.22 else 0)
            if j%2==1: c-=1
            if (x+int(h2(j//2,seed)*50))%40==0: c-=2
            S.px(x,y,DEK+max(0,min(7,c)))
def bulwark(S,x0,x1,yb,h=17):
    """the far side, seen from inside: dark enough that everybody stands out in front of it"""
    for x in range(x0,x1):
        for j in range(h):
            y=yb-h+j; c=HUL+(3 if h2((x+ (j//5)*23)//46,j//5,8)<.6 else 2)
            if j<2: c=DEK+(7 if j==0 else 5)
            elif j==2: c=HUL+1
            elif (j-3)%5==4: c-=1
            S.px(x,y,c)
    for x in range(x0+8,x1-3,36):
        S.rect(x,yb-h-3,5,h+3,HUL+4); S.vl(x,yb-h-3,h+3,HUL+6); S.vl(x+4,yb-h-3,h+3,HUL+2); S.rect(x-1,yb-h-5,7,3,GLD+5); S.hl(x-1,yb-h-5,7,GLD+7)
def barrel(S,x,y,w=17,h=21,c=None,b=None):
    """x: middle, y: foot"""
    b=BLU if b is None else b
    for j in range(h):
        u=(j+.5)/h; r=w/2*(.84+.16*math.sin(math.pi*u)); a=round(x-r); z=round(x+r)
        for i in range(a,z):
            k=(i-a)/max(1,z-a-1); l=5 if k<.1 else 7 if k<.24 else 6 if k<.5 else 5 if k<.72 else 4 if k<.9 else 2
            if (i-a)%4==3 and l>3: l-=1
            m=WOO
            if j in(3,4,h-5,h-4): m=b; l=min(7,l+(0 if j in(3,h-5) else -1))
            if j==0: l=min(7,l+1)
            if j==h-1: l=max(1,l-2)
            S.px(i,y-h+j,m+l)
    S.hl(x-w*.36,y-h+1,round(w*.7),WOO+3)
def crate2(S,x,y,w,h,k=0):
    """x left, y foot; planks, corner irons, and the mark of the town it was stolen from"""
    S.rect(x,y-h,w,h,WOO+5)
    for j in range(h):
        v=h2(x,j//6,7)
        for i in range(w):
            l=5+(1 if v>.6 else 0)-(1 if j%6==5 else 0)+(1 if j%6==0 else 0)
            if i>w*.8: l-=1
            S.px(x+i,y-h+j,WOO+l)
    for a in(0,w-4): S.rect(x+a,y-h,4,h,WOO+6); S.vl(x+a,y-h,h,WOO+7); S.vl(x+a+3,y-h,h,WOO+3)
    S.rect(x,y-h,w,3,WOO+6); S.hl(x,y-h,w,WOO+7); S.hl(x,y-h+3,w,WOO+3); S.rect(x,y-3,w,3,WOO+5); S.hl(x,y-1,w,WOO+2); S.hl(x,y-4,w,WOO+3)
    for a in(1,w-3):
        for b in(1,h-3): S.rect(x+a,y-h+b,2,2,GLD+6)
    cx=x+w//2; cy=y-h//2; c=[BLU+4,RED+4,BRO+3][k%3]
    if k%3==0: S.art(cx-4,cy-3,["...XX...","..X..X..","XXXXXXXX","..XXXX..",".X.XX.X.","X..XX..X","...XX..."],{'X':c})
    elif k%3==1: S.art(cx-4,cy-3,["XXXXXXXX","X......X","X.XXXX.X","X.X..X.X","X.XX.X.X","X....X.X","XXXXXX.X"],{'X':c})
    else: S.art(cx-3,cy-3,["X.X.X.X","XXXXXXX",".X.X.X.",".X.X.X.",".X.X.X.","XXXXXXX"],{'X':c})
BUST="""
.......KKKKKK.......
.....KKhhhhhgKK.....
....KhhGGGGhhggK....
...KhhhhhhhhhhggK...
...KhGGGGGGGGGGgK...
..KhhhWWWWWWMhhggK..
..KhhWWWWWWMMMhggK..
..KhWddWWWddMMhggK..
..KhWWeWWWeWMMhgHK..
..KhWWWWWMWWMShgHK..
..KhhWWWWMWMMShgHK..
..KghWWWWMMMSShHHK..
..KggWWWrrrMSSgHHK..
...KghWWWWMMSSgHK...
...KgggWWMMSSgHK....
....KKKWWMSSKKK.....
......KWWMSSK.......
.....KWWMMSSSKK.....
..KKKWWWWMMMMSSKKK..
.KWWWWbWWWMMMMbMSSK.
KWWWWWbbWWWWMbbMMSSK
KWWWWWWbbbbbbbMMMSSK
KWWWWWWWWWWWMMMMSSSK
KMWWWWWMWWWMMMSMSSSK
.KMMWWMMMWWMMSSSSSK.
..KKMMMMMMMMSSSSKK..
....KKKKKKKKKKKK....
.....KWWWMMMSSK.....
....KWWWWMMMMSSK....
....KKKKKKKKKKKK....""".split()
def bust(S,x,y,s=1):
    """a stolen goddess in white marble, painted hair and eyes"""
    S.art(x-10,y-len(BUST),BUST,{'K':HUL+0,'h':GLD+6,'g':GLD+5,'G':GLD+7,'H':GLD+4,'W':MAR+7,'M':MAR+6,'S':MAR+3,'d':GLD+2,'e':BLU+3,'r':RED+5,'b':BLU+5})
def chest(S,x,y):
    S.rect(x,y-11,24,11,WOO+5); S.hl(x,y-11,24,WOO+7); S.hl(x,y-6,24,WOO+3); S.hl(x,y-1,24,WOO+2)
    for a in(0,21): S.rect(x+a,y-11,3,11,GLD+5); S.vl(x+a,y-11,11,GLD+7)
    for i in range(1,23):                       # lid thrown back, and the coins
        S.rect(x+i,y-22,1,6,WOO+(3 if i%5 else 2)); S.px(x+i,y-22,GLD+6)
        h=round(4*math.sin(i/23*3.14)+h2(i,x)*1.6); S.rect(x+i,y-11-h,1,h,SAF+6)
        if h2(i,x,2)>.5: S.px(x+i,y-11-h,GLD+7)
        if h2(i,x,3)>.6: S.px(x+i,y-11-h//2,GLD+4)
    S.rect(x+10,y-9,4,5,GLD+6); S.px(x+11,y-7,WOO+0); S.px(x+6,y-15,RED+6); S.px(x+15,y-15,BLU+6)
def house(S):
    x0,x1=668,800; R=G-66; F=G-6
    # wall: warm plaster boards, a red skirting, the face of the octopus on the door
    for y in range(R+13,F):
        for x in range(x0,x1):
            j=y-R-13; u=(x-x0)/(x1-x0); l=6 if u<.25 else 5 if u<.72 else 4
            if (x-x0)%9==8: l-=1
            if (x-x0)%9==0: l+=1
            if h2(x//9,0,77)>.75: l=max(3,l-1)
            S.px(x,y,GLD+l if False else TER+min(7,l))
    S.rect(x0,F-10,x1-x0,10,BLU+4); S.hl(x0,F-10,x1-x0,GLD+6); S.hl(x0,F-9,x1-x0,GLD+4)
    for x in range(x0,x1): 
        if (x%8)<4: S.px(x,F-5,CLO+5); S.px(x,F-4,CLO+4)
    for x in(x0,x0+40,x1-46,x1-7):                 # four half columns
        for i in range(7): S.vl(x+i,R+13,F-R-13,MAR+[6,7,6,5,6,4,3][i])
        S.rect(x-1,R+13,9,3,GLD+6); S.hl(x-1,R+13,9,GLD+7); S.hl(x-1,R+16,9,RED+5); S.rect(x-1,F-3,9,3,MAR+5); S.hl(x-1,F-3,9,MAR+7)
    # roof edge: boards to walk on, a painted frieze, golden drops
    S.rect(x0-10,R,x1-x0+20,4,DEK+6); S.hl(x0-10,R,x1-x0+20,DEK+7); S.hl(x0-10,R+3,x1-x0+20,DEK+4)
    for x in range(x0-4,x1+8,13): S.px(x,R+1,DEK+5); S.px(x,R+2,DEK+4)
    frieze(S,x0-7,R+4,x1-x0+14,8,3,3); S.hl(x0-7,R+12,x1-x0+14,GLD+5); 
    for x in range(x0-6,x1+6,6): S.rect(x,R+12,2,2,GLD+6)
    S.app(S.box(x0,R+14,x1-x0,3),DIM)
    # door for a fat man
    d0,dw=713,43; top=R+17
    S.rect(d0-3,top-2,dw+6,F-top+2,GLD+5); S.hl(d0-3,top-2,dw+6,GLD+7); S.vl(d0-3,top-2,F-top+2,GLD+7); S.vl(d0+dw+2,top-2,F-top+2,GLD+3)
    for x in range(d0,d0+dw):
        for y in range(top,F):
            l=5; i=x-d0
            if i%7==6: l=3
            elif i%7==0: l=6
            if y-top<2: l=2
            S.px(x,y,BLU+max(0,l-2))
    S.vl(d0+dw//2,top,F-top,BLU+0); S.vl(d0+dw//2+1,top,F-top,BLU+5)
    for y in(top+4,F-7):
        S.rect(d0,y,dw,3,BRO+4); S.hl(d0,y,dw,BRO+6)
        for x in range(d0+2,d0+dw,5): S.px(x,y+1,BRO+7)
    cx=d0+dw//2; cy=top+17                        # the sign of the band
    for sg in(-1,1):
        stroke(S,[(cx+sg*2,cy+2),(cx+sg*8,cy+1),(cx+sg*13,cy-3),(cx+sg*16,cy-8),(cx+sg*13,cy-11)],2.6,1.5,[GLD+5],40); stroke(S,[(cx+sg*2,cy+3),(cx+sg*8,cy+5),(cx+sg*14,cy+4),(cx+sg*17,cy+7),(cx+sg*14,cy+9)],2.6,1.5,[GLD+5],40); stroke(S,[(cx+sg*1,cy+4),(cx+sg*4,cy+8),(cx+sg*9,cy+10),(cx+sg*9,cy+14),(cx+sg*5,cy+14)],2.6,1.5,[GLD+5],40)
    disc(S,cx,cy-4,6.3,[GLD+6,GLD+5,GLD+5],7); S.rect(cx-4,cy-2,2,3,BLU+0); S.rect(cx+2,cy-2,2,3,BLU+0); S.px(cx-5,cy-4,BLU+0); S.px(cx-4,cy-3,BLU+0); S.px(cx+4,cy-4,BLU+0); S.px(cx+3,cy-3,BLU+0)
    for s in(-4,6): S.rect(cx+s-1,top+26,3,4,GLD+6); S.px(cx+s,top+28,GLD+2)
    for x in(686,771):                           # windows, lamp light behind the bars
        S.rect(x-2,R+20,18,17,MAR+6); S.hl(x-2,R+20,18,MAR+7); S.vl(x+15,R+20,17,MAR+4); S.rect(x,R+22,14,13,GLD+5); disc(S,x+7,R+29,5,[GLD+7]); S.rect(x,R+22,14,2,GLD+3)
        for i in(3,7,11): S.vl(x+i-1,R+22,13,WOO+1)
        S.hl(x,R+28,14,WOO+1); S.rect(x-3,R+37,20,3,MAR+6); S.hl(x-3,R+37,20,MAR+7); S.hl(x-3,R+39,20,MAR+3)
    # roof rail at the back, loot on the roof
    for x in range(x0-4,x1+6,15): S.vl(x,R-10,10,DEK+5); S.vl(x+1,R-10,10,DEK+3)
    S.rect(x0-5,R-12,x1-x0+11,2,DEK+6); S.hl(x0-5,R-12,x1-x0+11,DEK+7)
    # ladder on the left corner
    for q in(0,9): S.line(652+q,G-3,660+q,R-4,WOO+7); S.line(653+q,G-3,661+q,R-4,WOO+4)
    for j in range(5,70,6): S.hl(652+round(j*8/63),G-3-j,10,WOO+6); S.hl(652+round(j*8/63),G-2-j,10,WOO+3)
def steps(S):
    for a,b,y in((226,240,26),(240,254,17),(254,268,9)):
        S.rect(a,G-y,b-a,y+1,HUL+4); S.rect(a,G-y,b-a,3,DEK+6); S.hl(a,G-y,b-a,DEK+7); S.hl(a,G-y+2,b-a,DEK+4); S.vl(b-1,G-y+3,8,HUL+2)
    for a,b,y in((806,818,10),(818,830,20),(830,846,30)):
        S.rect(a,G-y,b-a,y+1,HUL+3); S.rect(a,G-y,b-a,3,DEK+6); S.hl(a,G-y,b-a,DEK+7); S.hl(a,G-y+2,b-a,DEK+4); S.vl(a,G-y+3,8,HUL+5)
def hatch(S):
    x=322; 
    # the lid is thrown back, warm light comes up, a ladder looks out
    for j in range(26):
        S.hl(x+5+j*.25,G-15-j,48,HUL+(3 if (j%6) else 2))
        for i in range(0,48,8): S.px(x+5+j*.25+i,G-15-j,HUL+1)
    S.hl(x+11,G-41,48,DEK+6); S.hl(x+11,G-40,48,DEK+4)
    S.rect(x,G-14,58,12,HUL+1); S.rect(x+3,G-12,52,8,GLD+5); S.rect(x+8,G-10,42,6,GLD+6); S.rect(x+14,G-8,30,4,GLD+7); S.hl(x+3,G-12,52,GLD+3); S.hl(x-1,G-15,60,DEK+6); S.vl(x,G-14,10,DEK+5); S.vl(x+57,G-14,10,DEK+4)
    for q in(16,26): S.vl(x+q,G-31,27,WOO+7); S.vl(x+q+1,G-31,27,WOO+4)
    for j in(28,22,16,10): S.hl(x+16,G-j,11,WOO+6); S.hl(x+16,G-j+1,11,WOO+3)
    S.rect(x-2,G-5,62,6,DEK+5); S.hl(x-2,G-5,62,DEK+7); S.hl(x-2,G,62,DEK+3)
    for i in range(0,62,10): S.px(x+i,G-3,GLD+7)
def bench(S,x):
    S.rect(x,G-17,24,3,DEK+5); S.hl(x,G-17,24,DEK+6); S.hl(x,G-15,24,HUL+2); S.rect(x+3,G-14,3,8,HUL+4); S.rect(x+18,G-14,3,8,HUL+4); S.line(x+9,G-18,x+27,G-25,WOO+5,2); S.line(x+9,G-19,x+27,G-26,WOO+6)
def mast(S):
    cx=440
    for y in range(14,G-6):
        w=8+7*(y-14)/(G-20); a=round(cx-w/2); b=round(cx+w/2)
        for i in range(a,b):
            k=(i-a)/max(1,b-a-1); l=6 if k<.12 else 7 if k<.3 else 6 if k<.5 else 5 if k<.72 else 4 if k<.9 else 2
            if h2(i,y//23,3)>.8: l=max(2,l-1)
            S.px(i,y,WOO+l)
    for y0 in range(26,G-20,31):
        for j in range(6):
            y=y0+j; w=10+7*(y-14)/(G-20); a=round(cx-w/2); b=round(cx+w/2)
            for i in range(a,b): k=(i-a)/max(1,b-a-1); S.px(i,y,CLO+(3 if j%2 else 6 if k<.4 else 5 if k<.75 else 4))
    # the foot: a ring of pins with ropes to cut
    S.rect(cx-17,G-20,34,5,DEK+5); S.hl(cx-17,G-20,34,DEK+7); S.hl(cx-17,G-16,34,DEK+3); S.rect(cx-14,G-15,3,10,HUL+4); S.rect(cx+12,G-15,3,10,HUL+3)
    for i in(-13,-6,5,12): S.rect(cx+i-1,G-25,3,10,WOO+6); S.px(cx+i-1,G-25,WOO+7); stroke(S,[(cx+i-3,G-19),(cx+i-4,G-12),(cx+i,G-8),(cx+i+4,G-12),(cx+i+3,G-19)],1.8,1.8,[CLO+6,CLO+4],30)
    S.rect(cx-11,G-9,22,4,HUL+5); S.hl(cx-11,G-9,22,HUL+7)
def basket(S):
    cx=440; y=G-78
    for a,b in((-24,-6),(24,6)): S.line(cx+a*.85,y+10,cx+b,y+30,WOO+4,3); S.line(cx+a*.85-1,y+10,cx+b-1,y+30,WOO+7)
    for x in range(cx-26,cx+27):
        u=(x-cx)/26.; l=7 if u<-.7 else 6 if u<.1 else 5 if u<.6 else 4
        S.vl(x,y,3,DEK+l); S.px(x,y,DEK+7); S.px(x,y+2,DEK+4)
        if abs(x-cx)<24: S.vl(x,y+3,8,RED+min(6,l-1)); S.px(x,y+3,GLD+6); S.px(x,y+10,GLD+5); 
        if abs(x-cx)<23 and (x-cx)%8 in(0,1,2): S.rect(x,y+5,1,3,GLD+6)
def rope2(S,x0,y0,x1,y1,sag=0,th=1,c=None):
    n=int(max(abs(x1-x0),abs(y1-y0))+2*sag)+2; c=(WOO+7,WOO+5) if c is None else c
    for i in range(n):
        u=i/(n-1); x=x0+(x1-x0)*u; y=y0+(y1-y0)*u+4*sag*u*(1-u); q=c[(i//2)%2]; S.px(x,y,q)
        if th>1: S.px(x+1,y,c[1-(i//2)%2])
        if th>2: S.px(x+2,y,WOO+3)
def shrouds(S,sg):
    cx=440; X=[78,90,102]
    for a in X: rope2(S,cx+sg*3,60,cx+sg*a,G-22,0,1,(WOO+6,WOO+4))
    for j in range(8,76,7):
        y=G-22-j; u=(y-60)/(G-22-60); S.hl(min(cx+sg*(3+(X[0]-3)*u),cx+sg*(3+(X[2]-3)*u)),y,round((X[2]-X[0])*u)+1,CLO+4)
    for a in X: S.rect(cx+sg*a-1,G-26,3,5,GLD+5); S.px(cx+sg*a-1,G-26,GLD+7)
def foremast(S):
    a=(190,G-28); b=(158,G-186)
    for j in range(a[1]-b[1]):
        u=j/(a[1]-b[1]); x=a[0]+(b[0]-a[0])*u; w=8-3*u
        for i in range(round(w)): S.px(round(x-w/2)+i,a[1]-j,WOO+(7 if i<1 else 6 if i<w*.5 else 5 if i<w*.8 else 3))
        if j%24<4: S.hl(round(x-w/2)-1,a[1]-j,round(w)+2,CLO+(6 if j%2 else 4))
    # the small sail is rolled up: a fat bundle in red and cream under its yard
    for i in range(96):
        x=124+i; yy=G-121-i*.16; r=6.2*math.sin(math.pi*(i+5)/106.)**.45; s=(i//9)%2
        if i%18==8: r-=1.5
        for j in range(-int(r),int(r)+1): l=7 if j<-r*.5 else 6 if j<r*.2 else 5 if j<r*.7 else 4; S.px(x,yy+5+j+(1 if i%7<3 and j>0 else 0),(CLO if s else RED)+l)
        if i%18 in(8,9): S.vl(x,yy-2,14,WOO+(7 if i%18==8 else 4))
        for j in range(3): S.px(x,yy-3+j,WOO+[7,6,4][j])
    rope2(S,158,G-184,126,G-122); rope2(S,158,G-184,218,G-136); rope2(S,160,G-180,98,G-66); rope2(S,160,G-180,236,G-24); disc(S,158,G-189,3.4,[GLD+7,GLD+6,GLD+4])
def anchor(S,x,y):
    """hangs at the bow: wood with a bar of lead"""
    S.rect(x,y,4,30,WOO+6); S.vl(x,y,30,WOO+7); S.vl(x+3,y,30,WOO+3); S.rect(x-10,y+4,24,5,MAR+3); S.hl(x-10,y+4,24,MAR+5); S.hl(x-10,y+8,24,MAR+1); stroke(S,[(x-10,y+20),(x-6,y+28),(x+2,y+32),(x+10,y+28),(x+14,y+20)],4,4,[GLD+7,GLD+6,GLD+4],40,HUL+0)
def static():
    """everything that does not move on its own"""
    B=Lay(SW,H); S=B
    # behind the walkers
    bulwark(S,268,806,G-7); bulwark(S,104,240,G-33,15); bulwark(S,830,890,G-37,15)
    planks(S,262,812,G-8,G+1,5,3); planks(S,100,240,G-34,G-25,5,4); planks(S,830,892,G-38,G-29,5,5)
    shrouds(S,-1); shrouds(S,1); mast(S)
    for x in(282,562,596,628): bench(S,x)
    hatch(S); steps(S); foremast(S)
    for x,y in((304,G-26),(386,G-25)): coil_hang(S,x,y)
    return B
def coil_hang(S,x,y):
    stroke(S,[(x,y),(x-5,y+7),(x,y+13),(x+5,y+7),(x,y)],3,3,[CLO+6,CLO+5,CLO+3],50); S.rect(x-1,y-2,3,3,GLD+6)
GATES=(384,604)                 # left edges of the two gates: 36 wide, 66 high, he can not jump over them
def heapgate(S,x,k):
    """a gate of cargo: the thief pulls it shut behind him. Three crates, lashed, two crossed oars = no way through"""
    y=G-1
    crate2(S,x,y,36,26,k); crate2(S,x+2,y-26,32,21,(k+1)%3); crate2(S,x+5,y-47,26,18,(k+2)%3)
    S.app(S.box(x+2,y-26,32,2),DIM); S.app(S.box(x+5,y-47,26,2),DIM)
    for sg in(0,1):
        a,b=(x-5,x+37) if sg else (x+40,x-2)
        dx=(b-a)/56.
        for i in range(57):
            X=round(a+dx*i); Y=y-2-i; 
            for j,l in enumerate((7,6,4)): S.px(X+j,Y,WOO+l)
            S.px(X-1,Y,WOO+1); S.px(X+3,Y,WOO+1)
            if i>40:
                for j in range(-3,6): S.px(X+j,Y,(RED+(6 if j<0 else 5 if j<4 else 4)) if -3<j<5 else RED+1)
                if i in(43,44,52,53):
                    for j in range(-2,5): S.px(X+j,Y,GLD+6)
    cx,cy=x+18,y-30
    for i in range(-4,5):
        for j in range(-4,5):
            if abs(i)+abs(j)<7: S.px(cx+i,cy+j,CLO+(6 if (i+j)%3 else 3) if abs(i)+abs(j)<6 else WOO+1)
    S.rect(cx-2,cy-2,5,5,RED+5); S.hl(cx-2,cy-2,5,RED+7); S.rect(cx-1,cy+3,2,5,RED+5); S.rect(cx+2,cy+3,2,4,RED+4)
def goods():
    S=Lay(SW,H)
    S.app(S.box(0,0,1,1),DIM)
    crate2(S,484,G-1,28,26,0); crate2(S,512,G-1,30,26,1); crate2(S,494,G-27,32,24,2)
    amphora(S,552,G-1,2); amphora(S,568,G-1,2,GLD); amphora(S,584,G-1,2); S.rect(544,G-5,50,3,WOO+6); S.hl(544,G-5,50,WOO+7); S.hl(544,G-3,50,WOO+3); 
    barrel(S,280,G-1); barrel(S,298,G-1,17,21,None,RED)
    for i,x in enumerate(GATES): heapgate(S,x,i)
    chest(S,464,G-1) if 0 else None
    bust(S,532,G-27)
    house(S); chest(S,770,G-66); amphora(S,752,G-66,1,GLD); amphora(S,742,G-66,1)
    coil(S,212,G-26); amphora(S,128,G-27,1); amphora(S,140,G-27,1,GLD); barrel(S,216,G-26) if 0 else None
    stem(S); plumes(S); 
    # the helmsman's bench and a lamp on a pole
    S.rect(862,G-44,20,4,RED+5); S.hl(862,G-44,20,GLD+6); S.rect(864,G-40,3,10,WOO+5); S.rect(877,G-40,3,10,WOO+4)
    return S
def side():
    S=Lay(SW,H); hull(S); ram(S); eye(S,131,G+19); anchor(S,214,G-16); oars(S,0,False)
    # violet shade gathers under the belly
    xx=SX_; y=SY; S.app((y>G+40-np.clip((xx-240)/560.,0,1)*12)&(xx>190)&(xx<900),SHADE)
    for i in range(15): shield(S,274+i*36,G+10,i)
    return S
def steer(S,t):
    a=.8*w_(t,1); 
    for x0,k in((842,0),(858,1)):
        S.line(x0,G-62,x0+26+a,WL+6,WOO+4,4); S.line(x0-1,G-62,x0+25+a,WL+6,WOO+6,3); S.line(x0-2,G-62,x0+24+a,WL+6,WOO+7)
        S.poly([(x0+15+a,G+6),(x0+27+a,G+2),(x0+38+a,WL+20),(x0+20+a,WL+20)],WOO+5); S.line(x0+15+a,G+6,x0+20+a,WL+20,WOO+7); S.line(x0+23+a,G+10,x0+31+a,WL+20,RED+5,4); S.line(x0+27+a,G+2,x0+38+a,WL+20,WOO+3)
        S.rect(x0+2,G-28,14,4,GLD+6); S.hl(x0+2,G-28,14,GLD+7); S.hl(x0+2,G-25,14,GLD+4)
# ------------------------------------------------------------ the sail
TW,TH=352,240
def octopus():
    """as on an old vase, 200 px wide"""
    O=Lay(TW,TH); cx,cy=TW//2,84; A=[BLU+6,BLU+5,BLU+4,BLU+4,BLU+3]; dots=[]
    back=[BLU+5,BLU+4,BLU+3,BLU+3,BLU+2]
    for sg in(-1,1):
        f=lambda pts:[(cx+sg*a,cy+b) for a,b in pts]
        for pts,w,lev in(([(10,12),(34,6),(56,-14),(70,-40),(62,-64),(42,-66),(38,-52),(48,-46)],13,back),([(12,18),(40,22),(70,10),(92,-10),(104,4),(96,24),(82,20),(84,10)],13,A),([(10,24),(30,46),(60,50),(88,58),(92,80),(74,90),(64,78),(72,70)],13,A),([(5,26),(10,54),(22,78),(42,92),(46,112),(30,120),(18,110),(26,101)],13,A)):
            q=stroke(O,f(pts),w,3,lev,150,BLU+2,.75); n=len(q)
            for i in range(14,n-10,9):
                d=q[min(n-1,i+2)]-q[i-2]; L_=math.hypot(*d) or 1; s=1-i/n; dots.append((q[i][0]+d[1]/L_*sg*(1+s*3),q[i][1]-d[0]/L_*sg*(1+s*3)))
    for x,y in dots:
        if O.at(int(x),int(y))>=BLU+3: O.rect(x,y,2,2,CLO+6)
    # the head: a great bag, lit from the left
    for j in range(-64,26):
        w=29*math.sqrt(max(0,1-((j+30)/34.)**2)) if j<-22 else 29-(j+22)*.20-3*math.sin((j+22)/48*3.14)
        for i in range(-round(w),round(w)+1):
            u=i/max(1,w); v=(j+64)/90.; l=5 if u+v*.5<.15 else 4 if u+v*.3<.72 else 3
            if ((u+.42)/.24)**2+((j+36)/13.)**2<1: l=6
            O.px(cx+i,cy+j,BLU+(2 if abs(i)>=round(w) else l))
    for a,b in((-9,-50),(3,-54),(13,-46),(-16,-40),(1,-43),(9,-37)): O.rect(cx+a,cy+b,3,3,BLU+6); O.px(cx+a,cy+b,CLO+6)
    for s in(-1,1):
        disc(O,cx+s*14,cy-8,10.4,[BLU+2]); disc(O,cx+s*14,cy-8,8.8,[CLO+7,CLO+7,CLO+6]); disc(O,cx+s*12,cy-7,4.6,[GLD+6,GLD+5]); O.rect(cx+s*12-1,cy-11,3,9,BLU+0); O.px(cx+s*12-2,cy-10,CLO+7)
        for i in range(-12,13): O.rect(cx+s*14+i,cy-20+round((-i*s+12)*-.0+ (12-i*s)*.34),1,4,BLU+2)     # angry lids
    return O.im
def sailtex():
    """the cloth laid flat: stripes, the painted beast, the hem with its running waves"""
    t=np.zeros((TH,TW),int); x=np.arange(TW); u=np.minimum(x,TW-1-x)
    c=np.full(TW,CLO); 
    for a,b,k in((0,22,VER),(34,56,VER),(66,70,SAF),(70,74,VER)): c[(u>=a)&(u<b)]=k
    t[:]=c+6; t[:,(u==22)|(u==34)|(u==56)]-=1
    o=octopus(); m=o>=0; t[m]=o[m]
    y0=TH-17
    t[y0:,:]=VER+5; t[y0,:]=GLD+6; t[y0+1,:]=GLD+5
    for j in range(7): t[y0+4+j,np.nonzero(WV[j][x%10])[0]]=CLO+6
    t[TH-4:TH-1,:]=GLD+6; t[TH-2,:]=GLD+5; t[TH-1,:]=GLD+4; t[TH-1,x%4<2]=GLD+6
    return t
_st={}
def sail(S,t,cx=440,y0=66):
    if 'tex' not in _st: _st['tex']=sailtex()
    tex=_st['tex']; X=np.arange(cx-196,cx+196); Y=np.arange(y0,G-60); xx,yy=np.meshgrid(X,Y); ph=2*math.pi*t/T
    vv=(yy-y0)/(G-96.-y0); bul=8*np.sin(np.clip(vv,0,1)*math.pi)+2*np.sin(vv*5-ph); half=172+bul*.9-5*vv
    u=(xx-cx+ -2.2*np.sin(vv*3.4-ph)*vv)/half; low=G-94+26*np.abs(u)**2.2+2.2*np.sin(u*5+ph)+1.2*np.sin(u*11-ph*2)
    v=(yy-y0)/(low-y0); ok=(np.abs(u)<=1)&(v>=0)&(v<=1)
    tx=np.clip(((u+1)/2*TW),0,TW-1).astype(int); ty_=np.where(yy>low-18,TH-1-(low-yy),v*(TH-18)); ty=np.clip(ty_,0,TH-1).astype(int); c=tex[ty,tx]
    f=np.sin(u*13+1.3*np.sin(vv*2.6-ph)+.5)+.45*np.sin(u*27-vv*3+ph); q=np.where(f>.95,1,np.where(f<-.95,-2,np.where(f<-.45,-1,0)))-np.where(u>.55,1,0)-np.where(u>.93,1,0)+np.where((u<-.5)&(f>.2),1,0)
    q=np.where(v<.035,-1,q); pal=(c-BLU>=0)&(c-BLU<8); q=np.where(pal,np.where((q>0)&(u<-.2),1,np.where(f<-1.1,-1,0)),q)
    b=c&~7; l=np.clip((c&7)+q,np.where(pal,1,4),7); c=b+l
    # seams and the ropes that haul it up, with their rings
    for k in(-.75,-.5,.5,.75): s=np.abs(u-k)*half<.6; c=np.where(s&(yy%4<2)&~pal,CLO+3,c)
    c=np.where((np.abs(u)>.988),CLO+4,c)
    sub=S.im[y0:G-60,cx-196:cx+196]; sub[ok]=c[ok]
def corners(t): return (440-163+1.5*w_(t,1),G-69+2*w_(t,1,2)),(440+163+1.5*w_(t,1),G-69+2*w_(t,1,1))
def yard(S):
    for x in range(244,637):
        y=57+round(abs(x-440)/196.*-4); r=4 if abs(x-440)<90 else 3 if abs(x-440)<160 else 2
        for j in range(-r,r+1): l=7 if j<-r*.3 else 6 if j<r*.3 else 4 if j<r else 2; S.px(x,y+j,WOO+l)
        if x%22<3: S.vl(x,y-r-1,2*r+6,CLO+(6 if x%22<1 else 4))
    for s in(-1,1): disc(S,440+s*197,53,3.6,[GLD+7,GLD+6,GLD+4]); rope2(S,440,20,440+s*120,54); rope2(S,440,20,440+s*188,52)
    S.rect(431,50,18,14,WOO+4); S.hl(431,50,18,WOO+7)
    for i in range(0,18,3): S.vl(431+i,50,14,CLO+5)
def flag(S,x,y,n,h,c,t,c2=None,sp=3,fork=True,f=.17):
    for i in range(n):
        a=min(1,i/10); o=3.2*a*math.sin(i*f-2*math.pi*t/T*sp); g=math.cos(i*f-2*math.pi*t/T*sp); hh=h*(1-.45*i/n)
        for j in range(round(hh)):
            if fork and i>n*.72 and abs(j-hh/2)<(i-n*.72)*.45: continue
            l=6 if g>.35 else 5 if g>-.5 else 4; k=c2 if c2 is not None and abs(j-hh/2)<hh*.17 else c; S.px(x+i,y+o+j+i*.10,k+l+(1 if j==0 else 0))
def pennants(S,x0,y0,x1,y1,sag,t,n,seed=0,sz=8):
    rope2(S,x0,y0,x1,y1,sag,1,(WOO+6,WOO+4))
    for i in range(n):
        u=(i+.5)/n; x=x0+(x1-x0)*u; y=y0+(y1-y0)*u+4*sag*u*(1-u); c=[VER,CLO,ULT,SAF][(i+seed)%4]; w=sz; o=w_(t,2,i*.9)*1.6
        for j in range(sz+2):
            ww=w*(1-j/(sz+2))/2
            for a in range(round(-ww),round(ww)+1): S.px(x+a+o*j/sz,y+1+j,c+(6 if a<ww*.2 else 5)-(1 if j==0 else 0)+(1 if a<-ww*.5 else 0))
def net(S,t):
    """the stolen treasure hangs on the end of the yard: cut the rope and it comes down"""
    s=2.4*w_(t,1,.4); x=632; top=54; y=G-132
    rope2(S,x,top,x+s*.8,y,0,2,(CLO+6,CLO+3))
    o=Lay(64,64); crate2(o,9,54,21,17,1); amphora(o,48,53,1,GLD); amphora(o,37,55,1); chest(o,13,37); amphora(o,42,37,1); amphora(o,32,24,0,GLD)
    o.im[:14]=-1
    for i in range(64):
        for j in range(64):
            u=(i-31.5)/29.; yb=58-15*abs(u)**2.6; yt=4+abs(i-31.5)*1.05
            if abs(u)<=1 and yt<=j<=yb+1:
                if (i+j)%11==0 or (i-j)%11==0 or abs(j-yt)<1 or j>yb-.5: o.px(i,j,CLO+(7 if i<32 else 5) if (i+j)%2 else CLO+4)
            elif o.im[j,i]>=0: o.im[j,i]=-1
    o.rect(29,2,6,5,RED+5); o.hl(29,2,6,RED+6)
    S.over(o,round(x+s)-31,y)
def lamp(S,x,y,t,big=False):
    f=.5+.5*w_(t,3,x); S.rect(x-3,y,7,2,GLD+6); S.rect(x-4,y+2,9,8,GLD+5); S.rect(x-3,y+3,7,6,GLD+7); S.rect(x-1,y+4,3,4,CLO+7); S.vl(x-4,y+2,8,GLD+4); S.vl(x+4,y+2,8,GLD+3); S.vl(x,y+2,8,GLD+(5 if f>.5 else 6)); S.hl(x-4,y+10,9,GLD+3); S.px(x,y-1,GLD+4)
def dyn_back(S,t):
    """over the mast, behind everybody: cloth and ropes"""
    yard(S); sail(S,t); 
    (a,b),(c,d)=corners(t)
    rope2(S,a,b,262,G-24,0,2,(CLO+6,CLO+3)); rope2(S,c,d,644,G-22,0,2,(CLO+6,CLO+3))
    for x,y in((a,b),(c,d)): S.rect(x-3,y-2,6,5,GLD+6); S.hl(x-3,y-2,6,GLD+7)
    for x,y in((262,G-34),(643,G-32)):                                # the marked knots
        S.rect(x-2,y,7,4,VER+5); S.hl(x-2,y,7,VER+6); S.line(x+4,y+4,x+7+w_(t,2),y+9,VER+5,2)
    rope2(S,440,18,92,G-62); rope2(S,440,18,896,G-86)
def dyn_top(S,t):
    disc(S,440,12,4.4,[GLD+7,GLD+6,GLD+5,GLD+3]); flag(S,445,9,78,17,RED,t)
    S.vl(160,G-206,18,WOO+6); flag(S,161,G-205,34,10,BLU,t,CLO,4)
    net(S,t)
    S.rect(790,G-126,3,62,WOO+6); S.vl(790,G-126,62,WOO+7); disc(S,791,G-128,2.6,[GLD+7,GLD+5])
    pennants(S,620,58,791,G-124,10,t,9,1); pennants(S,791,G-124,852,G-132,7,t,5,2,6); pennants(S,112,G-122,163,G-118,5,t,5,0,6); pennants(S,162,G-172,250,56,8,t,9,3)
    lamp(S,856,G-120+round(w_(t,1)),t); rope2(S,856,G-130,856,G-121)
    lamp(S,708,G-41,t) if 0 else None

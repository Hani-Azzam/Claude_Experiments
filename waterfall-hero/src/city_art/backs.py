"""What lies behind: sky, the hill with its temple, the houses. Air takes the strong paint away, so nobody takes it for a place to stand."""
from kit import *
import kit as K
SUNPOS=(352,150)                       # only B3: where the sun stands in the picture of the bazaar
def sky(t=0,hor=None,seed=1,sun=None):
    L=Lay(); n=8; hor=hor or {'B1':172,'B2':190,'B3':178}[LIGHT]; sun=sun or SUNPOS
    g=np.clip(YY/float(hor),0,1)**1.05*n+noise(W,H,90,14,seed)*.9-.45
    if LIGHT=='B3': g+=2.6*np.exp(-(np.hypot((XX-sun[0])/1.7,YY-sun[1])/62.)**1.4)*(YY<hor+40)+.2
    else: g+=XX*-.0022+.5
    if DUSTY: sx,sy={(352,150):(300,46),(195,108):(122,40)}.get(tuple(sun),(sun[0],44)); dd=np.hypot(XX-sx,YY-sy); g+=3.4*np.exp(-(dd/64.)**1.2)
    k=np.floor(g); f=g-k; k=(k+((f-.5)*2.2+.5>BAY)).astype(int); L.im=SKY+np.clip(k,0,8)
    if DUSTY:             # no clouds: a white sun behind a veil, and long thin banks of dust
        strokes(L,seed,[(-40,40,190,6,1),(214,26,250,7,2),(40,84,150,4,2),(300,92,200,6,1),(150,128,210,5,2),(390,134,120,4,3)])
        L.im[(dd<25)&(BAY<(25-dd)/11.)]=SUN; L.im[dd<14]=SUN+1
    elif LIGHT=='B2': cumulus(L,seed)
    elif LIGHT=='B3':
        d=np.hypot(XX-sun[0],YY-sun[1]); L.im[(d<41)&(BAY<(41-d)/15.)]=SUN; L.im[d<27]=SUN+1; L.im[(d<29)&(d>=27)]=SUN
        strokes(L,seed,[(-30,26,170,9,1),(196,16,210,11,1),(292,62,190,8,2),(4,84,120,6,2),(170,98,120,5,2),(322,119,70,3,3),(372,141,90,4,3),(240,134,80,3,3)],under=True)
    else: strokes(L,seed,[(-30,30,150,10,1),(208,24,200,14,1),(300,66,150,8,2),(20,92,120,5,2),(400,104,120,6,2),(190,112,90,4,3)])
    return L
def strokes(L,seed,ls,under=False):
    """long flat strokes of a wide brush; at sunset their bellies burn"""
    for i,(x,y,w,h,v) in enumerate(ls):
        nn=noise(w+1,40,17,5,seed*7+i)
        for a in range(w):
            u=a/w; env=math.sin(math.pi*min(1,u*1.05))**.55; hh=h*env*(.5+.9*nn[8,a])
            lo=int(y+ h*.35*(nn[20,a]-.3)*env); hi=int(lo-hh)
            for yy in range(hi,lo+1):
                if (nn[(yy-hi+12)%40,a]>.80 and yy>lo-2) or hh<1: continue
                q=(yy-hi)/max(1,hh); c=3 if q<.25 else 2 if q<.6 else 1 if q<.85 else 0
                if under: c=3 if q>.86 else 2 if q>.6 else 1 if q>.3 else 0
                if yy==lo and a%3==0 and nn[3,a]>.5: continue
                L.px(x+a,yy,CLD+c)
def cumulus(L,seed):
    """white heaps with a flat foot, lit from above, blue below"""
    r=np.random.RandomState(seed+4)
    for (x,y,w,h) in((206,66,118,36),(-22,58,74,24),(372,92,96,28),(330,28,80,18),(296,128,64,14)):
        q=[]; 
        for i in range(1,int(w/7)-1):
            u=(i+.5)/int(w/7); e=math.sin(math.pi*u)**.8; rr=max(2.5,h*.34*(.35+.75*e)*(.75+.5*r.rand())); top=(h-rr)*e*(.45+.55*r.rand())
            q.append((x+u*w,y-top,rr))
            if e>.5: q.append((x+u*w+r.randint(-4,5),y-top*.45,rr*1.05))
        m=np.zeros((H,W),bool); lv=np.zeros((H,W),int)-1; z=np.full((H,W),-9.)
        for a,b,c in q:
            dx,dy=(XX-a)/c,(YY-b)/c; d=dx*dx+dy*dy; k=d<1; nz=np.sqrt(np.clip(1-d,0,1)); dep=nz*c-(b-y)*-.25; n=.42*-dx+.78*-dy+.3*nz
            n=n-.42*np.clip((YY-(y-h*.5))/(h*.6),0,1); kk=k&(dep>z); z[kk]=dep[kk]; lv[kk]=(np.where(n>.12,3,np.where(n>-.22,2,np.where(n>-.62,1,0))))[kk]
        m=(lv>=0)&(YY<=y); L.im[m]=CLD+lv[m]
def ridge(L,y0,c,peaks,seed,base=H):
    """a range of mountains: each peak has a face in the light and one in the shade, the edge between them runs down in steps"""
    nn=noise(W,60,9,5,seed); n2=noise(W,H,7,9,seed+1); top=np.full(W,999.); own=np.zeros(W,int)
    for i,(px,h,w) in enumerate(peaks):
        x=np.arange(W); y=y0-h*np.clip(1-np.abs(x-px)/w,0,1)**1.15+ (nn[3]-.5)*5+(nn[20]-.5)*2; k=y<top; top[k]=y[k]; own[k]=i
    for x in range(W):
        px,h,w=peaks[own[x]]
        for yy in range(max(0,int(top[x])),base):
            d=yy-(y0-h); wob=(n2[min(H-1,yy),int(px)%W]-.5)*d*.9+ (n2[yy,x]-.5)*9; side=(x-px)-wob
            if LIGHT=='B3': l=2 if yy-top[x]<1.6 else 1 if (side<0)==(px>SUNPOS[0]) else 0
            elif LIGHT=='B2': l=2 if side<-2 or yy-top[x]<1 else 1 if side<5 else 0
            else: l=2 if side<0 else 1 if side<4 else 0
            if l<2 and LIGHT!='B3' and abs((side-9-(d*.55)))<2.2 and d>6: l=min(2,l+1)
            if yy>y0-10 and BAY[yy%H,x]<(yy-y0+10)/26.: l=min(2,l+1) if LIGHT!='B3' else max(1,l)
            L.px(x,yy,c+l)
def theatre(L,x,y,rx=34,ry=17):
    """the round seats of a theatre, cut like a bowl into a green hill; the round floor and the stage at the foot"""
    nn=noise(W,H,5,4,77)
    for j in range(-ry-13,12):                      # the hill that holds it
        w=(rx+20)*math.sqrt(max(0,1-((j+2)/(ry+12.))**2)) if j<-2 else rx+20
        for i in range(int(-w),int(w)+1):
            v=nn[y+j,(x+i)%W]; L.px(x+i,y+j,FTR+(3 if v>.62 and (i<rx*.3) else 2 if v>.3 else 1) if LIGHT!='B3' else FTR+(3 if j<-2 and abs(abs(i)-w)<1.5 else 1 if v>.5 else 0))
    for i,h in((-rx-12,13),(-rx-5,16),(rx+6,15),(rx+13,12),(-14,11),(8,13)): cypress(L,x+i,y-int((ry+10)*math.sqrt(max(0,1-(i/(rx+20.))**2)))+4,h)
    for j in range(-ry,7):
        for i in range(-rx,rx+1):
            jj=min(0,j); d=math.hypot(i/rx,jj/ry) if j<0 else abs(i)/rx+j*.035
            if d>1 or d<.36: continue
            q=int((1-d)*12); a=math.atan2(-jj/ry,i/rx); st=min(abs(a/math.pi-k) for k in(.2,.4,.6,.8))<.012+.006/d
            lit=i>0                                 # a bowl: the far side from the sun is the bright one
            l=(5 if lit else 4) if q%2==0 else (3 if lit else 1)
            if LIGHT=='B3': l=(4 if i<0 else 3) if q%2==0 else 1
            if st: l=0 if q%2 else 2
            if d>.93: l=5
            L.px(x+i,y+j,FAR+l)
    for j in range(-6,8):
        for i in range(-12,13):
            e=(i/12.)**2+((j-1)/6.)**2
            if e<1: L.px(x+i,y+j,FAR+(4 if e<.72 and LIGHT!='B3' else 5 if e>=.72 else 3))
    L.rect(x-15,y+8,31,7,FAR+4+LO); L.hl(x-16,y+7,33,FAR+5); L.hl(x-16,y+15,33,FAR+2)
    for i in range(-13,14,4): L.vl(x+i,y+9,6,FAR+1); L.px(x+i+1,y+9,HPA+1)
LO=-1 if LIGHT=='B3' else 0             # at sunset the fronts of the houses are in the shade, only their edges burn
def temple(L,x,y,n=6,m=10,sp=7,sq=5,hc=27,back=-4):
    """corner view: the gable looks left into the sun, the long side lies in shade. x,y: left foot"""
    fw=sp*(n-1)+5; sw=sq*(m-1)+5
    for q in range(3):        # three steps
        L.rect(x-4+q,y-2*q+3,fw+5-q,2,FAR+5 if q%2==0 else FAR+4); L.hl(x-4+q,y-2*q+4,fw+5-q,FAR+3)
        for i in range(sw+5-q): L.vl(x+fw+1+i,y-2*q+3-round(i*back/sw),2,FAR+(2 if q%2==0 else 1))
    by=y-2; ty=by-hc
    L.rect(x+1,ty,fw-2,hc,FAR+1); L.rect(x+12,ty+6,fw-24,hc-6,FAR+0); L.rect(x+14,ty+10,fw-28,hc-10,K.CIT+0)
    L.rect(x+fw//2-2,ty+13,4,hc-13,GLD+5); L.rect(x+fw//2-1,ty+10,2,4,GLD+6); L.vl(x+fw//2+1,ty+13,hc-13,GLD+4)     # the golden goddess inside
    for i in range(sw): L.vl(x+fw+i,ty-round(i*back/sw),hc,FAR+0)
    for i in range(m-1,0,-1):
        cx=x+fw-5+i*sq; dy=-round(i*sq*back/sw); L.vl(cx+2,ty+dy,hc,FAR+4); L.vl(cx+3,ty+dy,hc,FAR+2); L.vl(cx+4,ty+dy,hc,FAR+1)
    for i in range(n):
        cx=x+i*sp; L.vl(cx,ty,hc,FAR+4); L.vl(cx+1,ty,hc,FAR+5); L.vl(cx+2,ty,hc,FAR+5); L.vl(cx+3,ty,hc,FAR+4); L.vl(cx+4,ty,hc,FAR+2); L.hl(cx-1,ty,7,FAR+5); L.hl(cx,ty+1,5,HPA+1)
    # beam and painted band
    for i in range(-1,fw+1): L.vl(x+i,ty-3,3,FAR+5); L.px(x+i,ty-1,FAR+4); L.vl(x+i,ty-7,4,HPA+(0 if (i%4)<2 else 1)); L.px(x+i,ty-8,FAR+5)
    for i in range(0,sw+1):
        d=-round(i*back/sw); L.vl(x+fw+i,ty-3+d,3,FAR+2); L.vl(x+fw+i,ty-7+d,4,K.CIT+(1 if i%3 else 2)); L.px(x+fw+i,ty-8+d,FAR+3)
    # roof of the long side, then the gable
    ax=x+fw/2; gh=11
    for i in range(0,int(sw+fw/2)+1):
        xr=round(ax+i); k=i*back/sw; top=ty-9-gh-k*.9
        e=i-(sw+1); eave=ty-9-((i-fw/2)*back/sw); bot=top+gh*i/(fw/2) if i<fw/2 else eave
        if e>0: top+=e*(eave-top)/(fw/2)         # the far gable, seen from the side
        for yy in range(round(top),round(bot)): L.px(xr,yy,RUF+3 if yy==round(top) else RUF+(1 if (i%3)==0 else 2))
    for i in range(-2,fw+2):
        h=gh*(1-abs(i-fw/2+.5)/(fw/2+1.5)); 
        for j in range(int(h)+1): L.px(x+i,ty-9-j,HPA+0)
        for j in (int(h),int(h)-1): 
            if j>=0: L.px(x+i,ty-9-j,FAR+5 if j==int(h) else FAR+4)
        L.px(x+i,ty-9,FAR+5)
    for i,hh in((-9,2),(-6,3),(-3,5),(0,6),(3,5),(6,3),(9,2)):
        L.vl(round(ax)+i,ty-10-hh+1,hh,GLD+6 if i<2 else GLD+5)
    L.art(round(ax)-3,ty-9-gh-5,['.X.X.','X.X.X','.XXX.','..X..','..X..'],{'X':GLD+6})
    L.vl(x-2,ty-12,3,GLD+5); L.vl(x+fw+1,ty-12,3,GLD+5)
def house(L,x,y,w,h,seed,roof=0,c=None,side=5):
    """far house: y is its foot. lit front, shaded side to the right"""
    c=CIT if c is None else c; f=c+(4 if h2(seed,1)<(.62 if c==CIT else .5) else 5)+LO; dk=f-1
    L.rect(x,y-h,w,h,f); L.rect(x+w,y-h+1,side,h-1,c+2); L.vl(x,y-h,h,min(f+1,c+5)); L.hl(x,y-h,w,min(f+1,c+5))
    r=np.random.RandomState(seed)
    for yy in range(y-h+6,y-5,9):
        for xx in range(x+3+r.randint(0,3),x+w-3,7):
            if r.rand()<.55: L.rect(xx,yy,2,3,c+1); L.px(xx,yy,c+0); L.hl(xx-0,yy+3,2,dk)
        if r.rand()<.4: L.px(x+w+side//2,yy,c+0); L.px(x+w+side//2,yy+1,c+0)
    if roof==1:
        for j in range(4): L.rect(x-1,y-h-4+j,w+1,1,RUF+(3 if j%2==0 else 2)); L.rect(x+w,y-h-4+j,side+1,1,RUF+(1 if j%2==0 else 0))
        for i in range(x,x+w,2): L.px(i,y-h-2,RUF+2)
    elif roof==2:      # gable to the left, the slope behind it in shade
        g=max(3,w//4); m=w/2
        for q in range(w+1):
            e=round(g*(1-abs(q-m)/m)); L.vl(x+q,y-h-e,e+1,f)
        for q in range(int(m),w+side+1):
            a=y-h-g if q<=m+side else y-h-round(g*(1-(q-m-side)/m)); z=y-h-round(g*(1-(q-m)/m)) if q<=w else y-h
            L.vl(x+q,a,max(1,z-a+1),RUF+(1 if q%3 else 0)); L.px(x+q,a,RUF+2)
        for q in range(w+1): L.px(x+q,y-h-round(g*(1-abs(q-m)/m))-1,RUF+(3 if q<=m else 2))
        L.rect(x+w//2-1,y-h-1,2,2,c+1)
    else:
        L.hl(x,y-h+1,w,HPA+(0 if h2(seed,4)<.6 else 1)) if h2(seed,2)<.45 else None
        if h2(seed,3)<.35: L.rect(x+2,y-h-3,4,3,f); L.px(x+6,y-h-2,c+2)
def cypress(L,x,y,h,c=None):
    for j in range(h):
        u=j/h; w=max(1,round((1.1+h*.085)*math.sin(math.pi*min(1,(u*.86+.06)))**.7*1.5)) 
        for i in range(-w,w+1):
            k=2 if i<-w*.3 else 1 if i<w*.5 else 0
            if h2(x+i,j,3)>.8: k=max(0,k-1)
            if i==-w and h2(x,j,4)>.45: k=3
            L.px(x+i,y-h+j,FTR+k)
def bush(L,x,y,w,h,seed,c=None):
    nn=noise(w+2,h+2,4,3,seed)
    for j in range(h):
        for i in range(w):
            d=((i-w/2)/(w/2))**2+((j-h*.6)/(h*.6))**2
            if d+nn[j,i]*.5-.25<1: L.px(x-w//2+i,y-h+j,FTR+(3 if nn[j,i]>.66 and j<h*.5 else 2 if nn[j,i]-j/h*.5>.08 else 1 if j<h*.8 else 0))

def dust(L,y0,seed,amp=16):
    """warm dust that lies in the plain: below a wavy line the far things pale, the edge thins out in dots"""
    if not DUSTY: return L
    t=np.arange(1024)
    for a,b in DU.items(): t[a]=b
    nn=noise(W,H,60,40,seed); d=(YY-(y0+amp*(nn-.5)*2))/26.; L.app(d>BAY,t); return L

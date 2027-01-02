"""What lies behind: sky, the hill with its temple, the houses. Air takes the strong paint away, so nobody takes it for a place to stand."""
from kit import *
import kit as K
def sky(t=0,hor=170,sea=True,seed=1,sunx=0,glint=(0,W)):
    L=Lay(); n=8; top=YY/float(hor)
    g=np.clip(top,0,1)**1.05*n+ (XX*-.0022+.5)+noise(W,H,90,14,seed)*.9-.45; k=np.floor(g); f=g-k; k=(k+((f-.5)*2.2+.5>BAY)).astype(int); L.im=SKY+np.clip(k,0,8)
    # clouds: long flat strokes of a wide brush, lit from the left and below
    for i,(x,y,w,h,v) in enumerate([(-30,30,150,9,1),(214,22,190,12,1),(300,66,150,7,2),(20,92,120,5,2),(400,104,120,6,2),(150,112,90,4,3)]):
        x=(x+t*0)%999
        nn=noise(w+1,40,17,5,seed*7+i)
        for a in range(w):
            u=a/w; env=math.sin(math.pi*min(1,u*1.05))**.55; hh=h*env*(.5+.9*nn[8,a])
            lo=int(y+ h*.35*(nn[20,a]-.3)*env); hi=int(lo-hh)
            for yy in range(hi,lo+1):
                if (nn[(yy-hi+12)%40,a]>.80 and yy>lo-2) or hh<1: continue
                q=(yy-hi)/max(1,hh); c=3 if q<.25 else 2 if q<.6 else 1 if q<.85 else 0
                if yy==lo and a%3==0 and nn[3,a]>.5: continue
                L.px(x+a,yy,CLD+c)
    if sea:
        L.rect(0,hor,W,H-hor,DSE+1); L.hl(0,hor,W,DSE+3); L.hl(0,hor+1,W,DSE+2)
        for y in range(hor+2,min(H,hor+60)):
            for x in range(0,W):
                v=h2(x//(5+ (y-hor)//3),y,5)
                if v<.12+.004*(y-hor): L.px(x,y,DSE)
                elif v>.90 and y<hor+26: L.px(x,y,DSE+2)
                if glint[0]<=x<glint[1] and h2(x//3,y,9)>.945 and math.sin(t*2*math.pi/4*(1+int(h2(x//3,y,11)*2))+h2(x//3,y,12)*6.28)>.2: L.px(x,y,DSE+3)
    return L
def isle(L,x0,x1,y,h,seed,c=None):
    c=HIL if c is None else c; nn=noise(x1-x0+2,8,26,4,seed); n2=noise(x1-x0+2,8,7,4,seed+1)
    for x in range(x0,x1):
        u=(x-x0)/(x1-x0); e=(math.sin(math.pi*u))**.6; hh=int(h*e*(.45+.6*nn[2,x-x0]+.18*n2[2,x-x0]))
        d=nn[2,min(x-x0+2,x1-x0)]-nn[2,x-x0]+.6*(n2[2,min(x-x0+1,x1-x0)]-n2[2,x-x0])
        for j in range(hh): L.px(x,y-j,c+(2 if d>.02 and j>1 else 1 if d>-.03 else 0))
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
    c=CIT if c is None else c; f=c+(4 if h2(seed,1)<.62 else 5) if c==CIT else c+(4 if h2(seed,1)<.5 else 5); dk=f-1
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

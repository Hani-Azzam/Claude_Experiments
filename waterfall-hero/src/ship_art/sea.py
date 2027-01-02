"""Air, far shore, water. The sea is the surprise of the end: nobody sees it before."""
from ship import *
HOR=G-36; FW_=1300
Yf,Xf=np.mgrid[0:H,0:FW_]
def cloud(L,cx,base,parts,seed=0):
    """one body of many balls: the light flows over the seams"""
    yy,xx=Yf[:,:L.w],Xf[:,:L.w]; W_=np.zeros((L.h,L.w)); lum=np.zeros((L.h,L.w)); ins=np.zeros((L.h,L.w),bool); nn=noise(L.w,L.h,9,5,seed+3); n2=noise(L.w,L.h,4,3,seed+4)
    for dx,dy,r in parts:
        ex,ey=(xx-cx-dx)/r,(yy-base+dy)/(r*.82); d=ex*ex+ey*ey+(n2-.5)*.10; z=np.sqrt(np.clip(1-d,0,1))*r+dy*.12; w=np.where(d<1.05,np.exp(z/4.5),0); W_+=w; lum+=w*(-.60*ex-.72*ey); ins|=d<1
    m=ins&(yy<base+1); l=lum/np.maximum(W_,1e-9)+(nn-.5)*.55-np.clip((yy-base+30)/50.,0,1)*.7; k=np.where(l>.36,3,np.where(l>-.02,2,np.where(l>-.44,1,0))); L.im[m]=CLD+k[m]
    for i in range(3): L.hl(cx-60+i*37,base+3+i*2,44-i*9,CLD+(1 if i else 0))
def sky():
    L=Lay(FW_,H); g=np.clip((Yf)/float(HOR),0,1); g=np.where(g<.3,g*.5,.15+(g-.3)/.7*.85)**1.0*9.2-.4+(noise(FW_,H,160,16,7)-.5)*.9
    k=np.floor(g); f=g-k; b=bay(H,FW_); k=(k+((f-.5)*3.2+.5>b)).astype(int); L.im=SKY+np.clip(k,0,8)
    cloud(L,330,HOR-4,[(-96,8,26),(-62,20,36),(-20,40,48),(24,26,44),(66,14,34),(104,6,24),(-6,84,38),(-34,70,30),(26,72,28),(4,112,22)],1)
    cloud(L,620,HOR-3,[(-70,6,20),(-38,14,28),(0,22,34),(40,12,26),(70,5,18),(14,48,22)],2)
    cloud(L,980,HOR-4,[(-110,8,26),(-66,22,40),(-16,38,50),(36,30,46),(84,14,32),(-20,86,36),(14,96,30),(-44,72,28),(118,6,20)],5)
    for x,y,w,h in((60,150,150,5),(210,64,230,8),(480,118,170,6),(660,52,260,9),(760,176,130,4),(1010,90,220,7)):
        nn=noise(w+1,20,26,5,x)
        for a in range(w):
            u=a/w; e=math.sin(math.pi*u)**.5*h*(.5+.9*nn[4,a]); 
            for j in range(int(e)): L.px(x+a,y-j,CLD+(3 if j>e*.6 else 2 if j>e*.25 else 1))
    return L
def farsea(L):
    d=Yf-HOR; m=d>=0; v=h2v(Xf//(9+d//3),Yf,5); w2=h2v(Xf//(5+d//4),Yf,9); c=np.where(d<2,DSE+2,np.where(d<8,DSE+1,np.where(v<.5,DSE,DSE+1))); c=np.where((d>=3)&(w2>.90),DSE+2,c); c=np.where((d>=14),np.where(v<.55,SEA+4,np.where(w2>.88,SEA+5,DSE)),c); L.im[m]=c[m]; L.im[d==0]=DSE+3
def shore():
    """the bay: the city steps down to the water, a white lighthouse at its end"""
    L=Lay(FW_,H); by=HOR
    for x0,x1,h,c,s in((470,700,20,HIL,11),(880,1180,30,HIL,12),(1080,1300,18,HIL+3,14),(640,760,11,HIL+3,18)):
        nn=noise(x1-x0+4,8,30,4,s); n2=noise(x1-x0+4,8,8,4,s+1)
        for x in range(x0,x1):
            i=x-x0; u=i/(x1-x0); e=math.sin(math.pi*u)**.6; hh=int(h*e*(.5+.6*nn[2,i]+.2*n2[2,i])); dd=nn[2,i+2]-nn[2,i]+.6*(n2[2,i+1]-n2[2,i])
            for j in range(hh): L.px(x,by-j,c+(2 if dd>.02 and j>1 else 1 if dd>-.03 else 0))
    nn=noise(420,H,14,9,61); n2=noise(420,H,4,4,62)
    def top(x): return by-96+ (0 if x<96 else ((x-96)/120.)**1.25*72)+6*(nn[3,x]-.5)
    for x in range(0,262):
        y0=min(top(x),by-max(0,8-(x-236)*.4) if x>236 else by-8)
        for y in range(int(y0),by+2):
            v=nn[y,x]*.7+n2[y,x]*.3; l=.85-(x/300.)+(v-.5)*.9-(y-y0)*.004; c=FTR+(3 if l>.9 else 2 if l>.55 else 1 if l>.2 else 0)
            if v>.66: c=FAR+(4 if l>.6 else 2)
            if y-y0<2: c=FAR+5
            L.px(x,y,c)
    temple(L,30,by-98); cypress(L,20,by-90,16); cypress(L,136,by-78,17); cypress(L,8,by-92,13)
    r=np.random.RandomState(23)
    for y,a,b,h in((-62,-4,128,12),(-46,-4,160,14),(-30,-4,196,14),(-15,-4,226,14),(0,-4,246,15)):
        x=a+r.randint(0,6)
        while x<b:
            w=r.randint(11,18); k=r.rand()
            if k<.16: cypress(L,x+4,by+y+3,15+r.randint(0,8)); x+=8; continue
            Zh(L,x,by+y+(3 if y<0 else 0),w,h+r.randint(0,7)+4,r.randint(1,9999),[0,1,1,2,2][r.randint(0,5)],FAR if y<-35 else CIT,4); x+=w+r.randint(4,8)
    L.rect(0,by-2,262,4,CIT+4); L.hl(0,by-2,262,CIT+5); L.hl(0,by+1,262,CIT+1)
    # mole and lighthouse
    L.rect(250,by-5,86,7,FAR+3); L.hl(250,by-5,86,FAR+5); L.hl(250,by+1,86,FAR+1)
    for i in range(252,334,7): L.px(i,by-2,FAR+2)
    x=318
    for j in range(64):
        w=15 if j<24 else 11 if j<44 else 7
        for i in range(w): L.px(x-w//2+i,by-5-j,FAR+(5 if i<w*.35 else 4 if i<w*.6 else 2 if i<w*.85 else 1))
        if j in(23,43): L.hl(x-w//2-1,by-5-j,w+2,HPA+1); L.hl(x-w//2-1,by-6-j,w+2,FAR+5)
    L.rect(x-3,by-76,7,7,GLD+6); L.rect(x-1,by-75,3,5,GLD+7); L.hl(x-4,by-77,9,HPA+1); L.hl(x-2,by-79,5,HPA+1); L.hl(x-4,by-69,9,FAR+5)
    for x,s in((400,1),(442,0),(770,1),(850,0),(1205,1)):
        c=HPA+(x%2); hh=15 if s else 10; L.hl(x-hh*.7,by+1,round(hh*1.4),CIT+0); L.hl(x-hh*.5,by+2,hh,CIT+0); L.vl(x,by-hh,hh+1,CIT+1)
        for j in range(hh-3): L.hl(x-hh*.45,by-hh+1+j,round(hh*.9),CLD+(3 if j<2 else 2)); L.hl(x-hh*.45,by-hh+1+hh//2-2,round(hh*.9),HPA+1)
    return L
import backs as BK_
Zh=BK_.house
def sparkle(O,t,off,vw,vh,y0):
    """golden light runs over the far water"""
    if HOR-y0>=vh: return
    yy,xx=np.mgrid[0:min(vh,G+40-y0)-max(0,HOR-y0),0:vw]; a=max(0,HOR-y0); X=xx+off; Y=yy+a+y0-HOR; v=h2v(X//3,Y,19); ph=h2v(X//3,Y,21)*6.28; m=(v>.955-.02*(Y<8))&(np.sin(2*math.pi*t/T*(1+(h2v(X//3,Y,22)*2).astype(int))+ph)>.25)&(Y>0)
    sub=O.im[a:a+yy.shape[0],:vw]; m&=(sub>=DSE)&(sub<DSE+4)|(sub>=SEA)&(sub<SEA+8); sub[m]=DSE+3
def near(t,x0,w,y0,h):
    """strokes of turquoise, long near the eye, short far away"""
    yy,xx=np.mgrid[y0:y0+h,x0:x0+w]; d=yy-(WL-18); ph=2*math.pi*t/T
    b=np.select([d<5,d<15,d<30,d<48,d<74],[5,4,3,2,1],0); s=9+d*.30; row=d//3; a=xx+row*13+2.4*np.sin(ph+row*1.7); k=np.floor(a/s); u=a/s-k; v=h2v(k,row,77); q=d%3; m=np.sin(ph+v*6.28); uu=np.abs(u-.5); c=b.copy()
    c=np.where((v<.30)&(q==1)&(uu<.4),b-1,c); c=np.where((v>.62)&(q==0)&(uu<.24+.2*m),b+1,c); c=np.where((v>.82)&(q==1)&(uu<.14+.22*m),b+2,c); c=np.where((v>.92)&(q==0)&(m>.4)&(uu<.22)&(d<70),b+4,c)
    return SEA+np.clip(c,0,7)

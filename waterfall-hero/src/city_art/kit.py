"""The city of level two: colours and brushes (from work/level2/round4/city, look V1 "A few bright things"). Every material is one ramp of eight: 0-3 in violet shade, 4-7 in the sun. A shadow is a step down the ramp, never a grey."""
import os,themes,math, numpy as np
from PIL import Image, ImageDraw
W,H=int(os.environ.get("CITY_W",840)),424                            # one piece of street is painted at a time; y 320 to 424 is only seen on tall screens
LOOK=os.environ.get('LOOK','V1'); LIGHT=themes.LIGHT[LOOK]
R8={k:v.split() for k,v in themes.R8[LOOK].items()}; HAZ={k:v.split() for k,v in themes.HAZ[LOOK].items()}
IDX={};PAL=[]
for k,v in R8.items(): IDX[k]=len(PAL); PAL+=[tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in v]
N8=len(PAL)
for k,v in HAZ.items(): IDX[k]=len(PAL); PAL+=[tuple(int(c[i:i+2],16) for i in(0,2,4)) for c in v]
DUSTY=LOOK=='B5'; DU={}
if DUSTY:
    for k in('HIL','FAR','CIT','RUF','FTR','HPA'):
        for i in range(len(HAZ[k])): DU[IDX[k]+i]=len(PAL); PAL.append(tuple(round(a+(b-a)*.5) for a,b in zip(PAL[IDX[k]+i],(244,230,200))))
NWORLD=len(PAL); assert NWORLD<=200
globals().update(IDX)
ROLE=themes.ROLE.get(LOOK,{}); BRIGHT=LOOK in('V1','V2')
def ro(name,base): return IDX[ROLE[name]] if name in ROLE else base      # the ramp of a thing in this version
P=np.array(PAL,np.uint8)
def lut(f):
    t=np.arange(1024)
    for i in range(N8): t[i]=(i&~7)+f(i&7)
    return t
SHADE=lut((lambda l:[0,0,1,2,2,3,4,5][l]) if LOOK=='B5' else (lambda l:[0,0,0,1,1,2,3,3][l]))     # dust in the air: soft shade
DIM=lut(lambda l:max(0,l-1) if l!=4 else 3); UP=lut(lambda l:min(7,l+1) if l!=3 else 4); DIM2=DIM[DIM]
UP1=lut(lambda l:min(3,l+1) if l<4 else l)
DUSK=lut(lambda l:[0,0,1,2,2,3,3,4][l]); LIT=lut(lambda l:[1,3,4,5,5,6,7,7][l])
B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64.+1/128
def bay(h,w): return np.tile(B8,(h//8+1,w//8+1))[:h,:w]
YY,XX=np.mgrid[0:H,0:W]; BAY=bay(H,W)
def h2(x,y=0,s=0):
    n=(int(x)*374761393+int(y)*668265263+int(s)*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65536.
def noise(w,h,sx,sy,seed):
    r=np.random.RandomState(abs(int(seed))); g=r.rand(h//sy+3,w//sx+3); y,x=np.mgrid[0:h,0:w]; fy,fx=y/sy,x/sx; iy,ix=fy.astype(int),fx.astype(int); ty,tx=fy-iy,fx-ix; ty=ty*ty*(3-2*ty); tx=tx*tx*(3-2*tx)
    return (g[iy,ix]*(1-tx)+g[iy,ix+1]*tx)*(1-ty)+(g[iy+1,ix]*(1-tx)+g[iy+1,ix+1]*tx)*ty
class Lay:
    def __init__(s,w=W,h=H): s.w,s.h=w,h; s.im=np.full((h,w),-1,int)
    def px(s,x,y,c):
        x,y=int(x),int(y)
        if 0<=x<s.w and 0<=y<s.h: s.im[y,x]=c
    def at(s,x,y): return s.im[y,x] if 0<=x<s.w and 0<=y<s.h else -1
    def rect(s,x,y,w,h,c):
        x,y,w,h=int(x),int(y),int(w),int(h); s.im[max(0,y):max(0,y+h),max(0,x):max(0,x+w)]=c
    def hl(s,x,y,w,c): s.rect(x,y,w,1,c)
    def vl(s,x,y,h,c): s.rect(x,y,1,h,c)
    def mask(s,pts):
        m=Image.new('1',(s.w,s.h)); ImageDraw.Draw(m).polygon([tuple(p) for p in pts],fill=1,outline=1); return np.array(m)
    def poly(s,pts,c): m=s.mask(pts); s.im[m]=c; return m
    def line(s,x0,y0,x1,y1,c,t=1):
        n=int(max(abs(x1-x0),abs(y1-y0)))+1
        for i in range(n):
            u=i/max(1,n-1); x=round(x0+(x1-x0)*u); y=round(y0+(y1-y0)*u)
            if t==1: s.px(x,y,c)
            else: s.rect(x-(t-1)//2,y-(t-1)//2,t,t,c)
    def ell(s,cx,cy,rx,ry,c):
        y,x=np.mgrid[0:s.h,0:s.w]; m=((x-cx)/rx)**2+((y-cy)/ry)**2<=1; s.im[m]=c; return m
    def app(s,m,t): m=m&(s.im>=0); s.im[m]=t[s.im[m]]
    def box(s,x,y,w,h):
        m=np.zeros((s.h,s.w),bool); m[max(0,int(y)):max(0,int(y+h)),max(0,int(x)):max(0,int(x+w))]=True; return m
    def over(s,o,dx=0,dy=0):
        for_=o.im; y0,x0=max(0,dy),max(0,dx); y1,x1=min(s.h,dy+o.h),min(s.w,dx+o.w)
        if y1<=y0 or x1<=x0: return
        a=for_[y0-dy:y1-dy,x0-dx:x1-dx]; b=s.im[y0:y1,x0:x1]; m=a>=0; b[m]=a[m]
    def art(s,x,y,rows,key):
        for j,r in enumerate(rows):
            for i,ch in enumerate(r):
                if ch in key: s.px(x+i,y+j,key[ch])

# ------------------------------------------------------------ painted bands: where there is paint, a man can stand
KEY8=["########","#.......","#.####.#","#.#..#.#","#.##.#.#","#....#.#","######.#"]
KEY8=["XXXXXXX.","X.....X.","X.XXX.X.","X.X.X.X.","X.X...X.","X.XXXXX.","X......."] 
def meander(L,x,y,w,bg=None,fg=None,seed=0):
    bg=KEY+5 if bg is None or LOOK=='B6' else bg; fg=GLD+6 if fg is None else fg      # B6: every edge one can run on has the one red
    K=["XXXXXXXX","X.......","X.XXXXX.","X.X...X.","X.X.X.X.","X.XXX.X.","X.....X."]; K=["XXXXXX..","X....X..","X.XX.X..","X.X..X..","X.XXXX..","X.......","XXXXXXXX"]
    for i in range(w):
        for j in range(7):
            f=K[j][(x+i)%8]=='X'; L.px(x+i,y+1+j,fg-(1 if j>3 and f else 0) if f else bg)
    L.hl(x,y,w,bg-1); L.hl(x,y+8,w,bg-1)
def waves(L,x,y,w,bg=None,fg=None):
    bg=BLU+5 if bg is None else bg; fg=CLO+6 if fg is None else fg
    K=["..XXXX....",".XX..XX...","XX.X..X...","X..XX.....","X...X....X","XX......XX","XXXXXXXXXX"]
    for i in range(w):
        for j in range(7):
            f=K[j][(x+i)%10]=='X'; L.px(x+i,y+1+j,(fg-(j>4)) if f else bg)
    L.hl(x,y,w,bg-1)
def frieze(L,x,y,w,h=10,seed=0,ox=0):
    """Doric: blue triglyphs between red fields with a small golden sign"""
    i=0; F,B,Y=ro('fr_field',RED),ro('fr_tri',BLU),ro('fr_sign',GLD); D=1 if 'fr_field' in ROLE else 0; L.rect(x,y,w,h,F+5-D)
    a=x+ox
    while a<x+w:
        for k,c in enumerate([B+6,B+4,B+6,B+4,B+5,B+3]): 
            if x<=a+k<x+w: L.vl(a+k,y,h,c)
        for k in range(6):
            if x<=a+k<x+w: L.px(a+k,y,B+6)
        q=int(h2(a,seed,3)*3); cx=a+11
        if cx+(4 if 'fr_field' in ROLE else 2)<x+w:
            if q==0: 
                for dx,dy in((0,-2),(0,2),(-2,0),(2,0),(0,0)): L.px(cx+dx,y+h//2+dy,Y+6)
                for dx,dy in((-1,-1),(1,-1),(-1,1),(1,1)): L.px(cx+dx,y+h//2+dy,Y+5)
            elif q==1: L.art(cx-3,y+h//2-2,["..XX...",".XX....","XXXXXX.",".X..X..","X....X."],{'X':CLO+6})
            else: L.art(cx-2,y+h//2-3,["X.X.X",".XXX.","X.X.X",".XXX.","..X..",".X.X."],{'X':Y+6})
        a+=16
    L.hl(x,y+h-1,w,F+4-D)
    if 'fr_field' in ROLE: wear(L,x,y,w,h-1,seed+70,.045,MAR+5)      # strong paint, but old: a little of it is gone
def wear(L,x,y,w,h,seed,k=.12,to=MAR+5):
    n=noise(w,h,5,3,seed)+.5*(noise(w,h,2,2,seed+1)-.5)
    for j in range(h):
        for i in range(w):
            if n[j,i]>1-k*2.0:
                if 0<=x+i<L.w and 0<=y+j<L.h: L.px(x+i,y+j,to)
def ashlar(L,x,y,w,h,mat,lev,ch=12,bw=26,seed=0,chips=.5):
    L.rect(x,y,w,h,mat+lev); r=0; yy=y
    lo=DIM[mat+lev]; hi=UP[mat+lev]
    while yy<y+h:
        xx=x-int(h2(r,seed)*bw); hh=min(ch,y+h-yy)
        while xx<x+w:
            b=int(bw*(.7+.6*h2(xx,r,seed))); v=h2(xx,r,seed+5); a0=max(x,xx); a1=min(x+w,xx+b)
            if a1>a0:
                if v<.22: L.rect(a0,yy,a1-a0,hh,lo)
                elif v>.9: L.rect(a0,yy,a1-a0,hh,hi)
                base=lo if v<.22 else hi if v>.9 else mat+lev
                if xx>=x: L.vl(xx,yy,hh,DIM[base]); 
                if xx+1>=x and xx+1<x+w: L.vl(xx+1,yy+1,hh-2,UP[base])
                L.hl(a0,yy,a1-a0,UP[base] if r else base)
                L.hl(a0,yy+hh-1,a1-a0,DIM[base])
                for q in range(int(b*hh/90*chips*4)):
                    u=a0+int(h2(xx,r,q*3+seed+9)*(a1-a0)); t=yy+1+int(h2(xx,r,q*3+seed+10)*max(1,hh-3)); l=1+int(h2(xx,r,q*3+seed+11)*4)
                    L.hl(u,t,min(l,x+w-u),DIM[base] if h2(u,t,1)<.65 else UP[base])
            xx+=b
        yy+=ch; r+=1
def column(L,x,y0,y1,w=12,mat=None,cap=True,red=False):
    """fluted, a little swelling; x is the middle"""
    mat=MAR if mat is None else mat
    c0=y0+(7 if cap else 0)
    for y in range(c0,y1-3):
        u=(y-c0)/(y1-c0); ww=w*(.80+.2*min(1,u*1.3)); a=round(x-ww/2); b=round(x+ww/2)
        for i in range(a,b):
            k=(i-a)/(ww-1); fl=int(k*6.0*1.0); fr=k*6-fl
            l=6 if k<.18 else 7 if k<.34 else 6 if k<.55 else 5 if k<.75 else 4 if k<.9 else 3
            if fr<.34 and k>.05: l=DIM[l]&7
            L.px(i,y,mat+l)
    if cap:
        L.rect(x-w//2-2,y0,w+4,3,mat+6); L.hl(x-w//2-2,y0,w+4,mat+7); L.hl(x-w//2-2,y0+2,w+4,mat+4); L.vl(x+w//2+1,y0,3,mat+3)
        L.rect(x-w//2-1,y0+3,w+2,2,ro('cap_r',RED)+5); L.hl(x-w//2-1,y0+3,w+2,ro('cap_r',RED)+6)
        for i in range(x-w//2-1,x+w//2+1,2): L.px(i,y0+4,ro('cap_g',GLD)+6)
        L.hl(x-w//2,y0+5,w,mat+5); L.hl(x-w//2+1,y0+6,w-2,ro('cap_b',BLU)+5)
    L.rect(x-w//2-1,y1-3,w+2,3,mat+5); L.hl(x-w//2-1,y1-3,w+2,mat+7); L.vl(x+w//2,y1-3,3,mat+3)
def tiles(L,x,y,w,h,mat=None,seed=0,ante=True,step=6):
    """a roof seen from the front: cover tiles run down, rows overlap, a painted leaf at the foot of each"""
    mat=TER if mat is None else mat
    for j in range(h):
        for i in range(w):
            c=(x+i)%step; row=(j)//5; l=[7,6,5,5,4,3][c] if step==6 else [6,5,4,3][c]
            if j%5==4: l=max(3,l-2)
            elif j%5==0 and c<3: l=min(7,l+1)
            v=h2((x+i)//step,row,seed)
            if v<.18: l=max(3,l-1)
            elif v>.93 and c<5: l=min(7,l+1)
            L.px(x+i,y+j,mat+l)
    L.rect(x,y-2,w,3,mat+6); L.hl(x,y-2,w,mat+7); L.hl(x,y,w,mat+4)
    for i in range(0,w,9): L.vl(x+i,y-2,3,mat+4)
    if ante:
        for i in range(x+1-(x%step)+step,x+w-3,step*2): L.art(i,y+h-5,["..X..",".XoX.","XoXoX",".XoX.","..X.."],{'X':CLO+6,'o':ro('leaf',RED)+5})

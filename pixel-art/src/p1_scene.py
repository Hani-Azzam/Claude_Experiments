import numpy as np, math, random, sys
from px import *
from p1_fox import *
W,H,N,GY=128,84,64,68
B4=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
C=lambda h:np.array(rgb(h),np.uint8)
def sky():
    cs=[C(h) for h in ('#2b1d4f','#46296a','#6f3a80','#a84f86','#e0716f','#ffa866','#ffd08a')]
    im=np.zeros((H,W,3),np.uint8)
    for y in range(H):
        for x in range(W):
            v=(min(y,61)/61)**1.15*(len(cs)-1.001); i=int(v); im[y,x]=cs[i+(v-i>.25+.5*B4[y%4,x%4])]
    Y,X=np.mgrid[:H,:W]; d=np.hypot(X-92,Y-40)
    im[d<17]=C('#ffc27a'); im[d<14.5]=C('#ffe9b0')
    for y,x0,x1,k in ((37,70,88,'#ffa866'),(38,66,96,'#e0716f'),(46,86,116,'#ffd08a'),(47,90,112,'#ffa866'),(20,14,34,'#6f3a80'),(21,8,40,'#6f3a80'),(22,16,30,'#a84f86'),(12,96,118,'#46296a'),(13,90,112,'#6f3a80')): im[y,x0:x1]=C(k)
    r=random.Random(4)
    for _ in range(16): im[r.randrange(22),r.randrange(W)]=C('#d9a8d8')
    return im
def hills(tw,base,amp,seed,ks):
    r=random.Random(seed); ph=[r.random()*6.3 for _ in range(4)]; l=np.zeros((H,tw,4),np.uint8)
    for x in range(tw):
        u=x/tw*2*math.pi; y=int(base-amp*(.55*math.sin(u+ph[0])+.3*math.sin(2*u+ph[1])+.15*math.sin(5*u+ph[2])))
        l[y:,x]=(*C(ks[1]),255); l[y:y+1,x]=(*C(ks[0]),255)
    return l
def pines(tw,n,seed,ks,hmin,hmax,base):
    r=random.Random(seed); l=np.zeros((H,tw,4),np.uint8)
    for i in range(n):
        cx=int((i+.5+r.uniform(-.25,.25))*tw/n); h=r.randint(hmin,hmax); top=base-h
        for y in range(top,H):
            t=y-top; w=min(1+(t%7)*.62+t*.20,h*.34) if y<base else 1
            for x in range(int(-w),int(w)+1): l[y,(cx+x)%tw]=(*C(ks[0] if x<-w*.35 and y<base and (t%7)>1 else ks[1]),255)
    l[base-2:,:]=(*C(ks[1]),255); return l
def ground(tw):
    r=random.Random(9); l=np.zeros((H,tw,4),np.uint8); l[GY:]=(*C('#4a2942'),255); l[GY+4:]=(*C('#38203a'),255)
    for x in range(tw):
        d=2+int(1.5+1.5*math.sin(x*2*math.pi/16)+r.random()*1.3); l[GY:GY+d,x]=(*C('#2f8f6b'),255); l[GY+d,x]=(*C('#1c5a5a'),255); l[GY,x]=(*C('#8fdc6a'),255)
        if r.random()<.3: l[GY-1-r.randint(0,1):GY,x]=(*C('#5dbb63'),255)
    for _ in range(18):
        x,y=r.randrange(tw-4),r.randrange(GY+8,H-1); l[y,x:x+r.randint(2,4)]=(*C('#6b3c52'),255)
    for x in (22,75,104): l[GY-3:GY,x]=(*C('#2f8f6b'),255); l[GY-5:GY-3,x-1:x+2]=(*C('#ff7aa2'),255); l[GY-4,x]=(*C('#ffe9b0'),255)
    return l
def fg(tw):
    r=random.Random(2); l=np.zeros((H,tw,4),np.uint8)
    for cx in (12,60,97):
        for k in range(9):
            x=cx+r.randint(-7,7); h=r.randint(4,10)
            for j in range(h): l[H-1-j,(x+int(j*j*.03*(1 if x>cx else -1)))%tw]=(*C('#1b1230'),255)
    return l
SKY=sky(); LAY=[(hills(64,54,6,3,('#c0608a','#8f4a86')),1),(pines(128,9,5,('#6a3a7c','#4f2d6b'),20,34,62),2),(pines(128,5,8,('#3f2a66','#2b1d4f'),12,24,66),3),(ground(128),4)]; FG=fg(128)
def scroll(im,l,o):
    q=np.roll(l,-(o%l.shape[1]),1); q=np.tile(q,(1,-(-W//l.shape[1]),1))[:,:W]; m=q[...,3]>0; im[m]=q[m][:,:3]
def paste(im,s,x,y):
    for j in range(s.shape[0]):
        for i in range(s.shape[1]):
            if s[j,i,3] and 0<=y+j<H and 0<=x+i<W: im[y+j,x+i]=s[j,i,:3]
def spr(g):
    c=np.zeros((11,17,4),np.uint8); blit(c,g.strip('\n').split('\n'),0,0); return c
SLS=[spr(g) for g in SL]; FX=14; J0,JL=31,18
def hop(f):
    t=f-J0; return int(round(25*4*(t/JL)*(1-t/JL))) if 0<=t<=JL else 0
COIN=[5,3,1,3]; coins=[(k,FX+30,GY-22-hop(k)) for k in (35,38,41,44)]   # (frame fox reaches it, x, y)
frames=[]
for f in range(N):
    im=SKY.copy()
    for l,v in LAY: scroll(im,l,f*v)
    sx=FX+18+(J0+JL//2-f)*4
    if -20<sx<W+4:
        q=SLS[(f//4)%2]; paste(im,q,sx,GY-10 if (f//4)%2==0 else GY-10)
    for k,cx,cy in coins:
        x=cx+(k-f)*4; y=cy+int(round(math.sin(f*.39+k)))
        if f<k:
            w=COIN[(f//2)%4]
            for dy in range(-3,4):
                ww=w/2*math.sqrt(max(0,1-(dy/3.6)**2))
                for dx in range(-3,4):
                    if abs(dx)<=ww and 0<=x+dx<W: im[y+dy,x+dx]=C('#fff0a8') if dx<0 or w==1 else C('#ffc23d')
                    elif abs(dx)<=ww+1 and 0<=x+dx<W: im[y+dy,x+dx]=C('#8a4a2b')
        elif f<k+6:
            t=f-k; R=2+t
            for a in range(8):
                px,py=int(round(cx-4+R*math.cos(a*math.pi/4))),int(round(cy+R*math.sin(a*math.pi/4)))
                if (a%2==0 or t<3) and 0<=px<W: im[py,px]=C('#fff0a8' if t<3 else '#ffc23d')
    t=f-J0; h=hop(f)
    s=RUN[f%8] if not 0<=t<=JL+1 else J[0 if t<1 else 1 if t<5 else 2 if t<8 else 3 if t<11 else 4 if t<JL else 5]
    # shadow, then dust from footfalls / takeoff / landing
    w=11-h//4
    for x in range(FX+25-w,FX+25+w):
        im[GY,x]=C('#1c5a5a'); 
        if abs(x-FX-25)<w-3: im[GY+1,x]=C('#1c5a5a')
    for t0 in [k for k in range(-8,N,4) if not J0<=k<J0+JL]+[J0]*1+[J0+JL]*1:
        a=f-t0; big=t0 in (J0,J0+JL)
        if 0<=a<(7 if big else 5):
            for q in range(5 if big else 2):
                x=FX+20-a*4+(q*5-8 if big else q*3); y=GY-1-int(a*.7)-(q%2); r=(2 if big else 1)-(a>3)
                if r>=0: 
                    for dy in range(-r,r+1):
                        for dx in range(-r,r+1):
                            if abs(dx)+abs(dy)<=r and 0<=x+dx<W: im[y+dy,x+dx]=C('#ffe2b8') if dy<0 else C('#d99a8a')
    paste(im,s,FX,GY-44-h)
    scroll(im,FG,f*6); frames.append(im)
gif(frames,'1_fox_run.gif',6,60)
sheet([frames[i] for i in (0,3,20,31,35,40,45,50,56)],sys.argv[1],3,3)

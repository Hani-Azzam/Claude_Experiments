import numpy as np, math
from px import *
P={k:rgb(v) for k,v in dict(k='#1b1230',o='#ee7430',d='#b5432f',l='#ffab52',w='#fff0d2',s='#dfb08e',t='#35d0ba',T='#1b7f95',b='#5a2a3a',B='#3b1c33',
 g='#7ddf64',G='#3f9e5b',h='#d6ff9c',p='#ff7aa2',W='#ffffff').items()}
HEAD="""
...kk......kk.....
..kook....kook....
..kobok...kobok...
..kobbok..kobbok..
..koobbookoobook..
.kolllllooooooook.
.kllloooooooooook.
kolloooooooooooook
koooooooookkoooookk
kooooooooowkooowwkkk
kooowwoooowkooowwwkk
.koowwwwooooowwwwwk
.kdoowwwwwwwwwwwsk.
..kddoswwwwwwwssk..
...kkddsssssskk...
.....kkkkkkkk.....
""".strip('\n').split('\n')
BLINK={8:"koooooooooooooookok",9:"kooooooooookkooowwwk",10:"kooowwooooooooowwwkk"}
SL=["""
......kkkk......
....kkhhggkk....
...khhhggggGk...
..khhggggggggk..
..khggkggkgggGk.
.kgggWkgWkgggGk.
.kggggggggggGGk.
.kgppggkkgppGGk.
.kGGgggggggGGGk.
..kkkkkkkkkkkk..
""","""
................
......kkkkk.....
...kkkhhgggkkk..
..khhhgggggggGk.
.khhggkggkgggGGk
.kggggWkgWkgggGk
kgggggggggggggGGk
kgppgggkkggppgGGk
kGGGggggggggGGGGk
.kkkkkkkkkkkkkkk.
"""]
def blit(c,g,x,y):
    for j,r in enumerate(g):
        for i,ch in enumerate(r):
            if ch!='.' and 0<=y+j<c.shape[0] and 0<=x+i<c.shape[1]: c[y+j,x+i]=(*P[ch],255)
def disc(c,x,y,r,k):
    Y,X=np.mgrid[:c.shape[0],:c.shape[1]]; c[(X-x)**2+(Y-y)**2<=r*r]=(*P[k],255)
def limb(c,pts,r,k):
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=int(max(abs(x1-x0),abs(y1-y0))*2)+1
        for i in range(n+1): disc(c,round(x0+(x1-x0)*i/n)+.5*(r%1>0),round(y0+(y1-y0)*i/n)+.5*(r%1>0),r,k)
def outline(c):
    a=c[...,3]>0; n=np.zeros_like(a); n[1:]|=a[:-1]; n[:-1]|=a[1:]; n[:,1:]|=a[:,:-1]; n[:,:-1]|=a[:,1:]
    c[n&~a]=(*P['k'],255); return c
def over(c,l): m=l[...,3]>0; c[m]=l[m]
S=52
new=lambda:np.zeros((S,S,4),np.uint8)
# hand-keyed run: knee, foot relative to hip, one full stride in 8 poses
LEG=[((4,3),(8,8)),((4,4),(5,10)),((2,5),(0,10)),((0,5),(-5,10)),((-2,5),(-9,7)),((-1,5),(-7,3)),((4,4),(-1,6)),((6,2),(6,5))]
ARM=[((-3,3),(-7,2)),((-3,3),(-6,4)),((-1,4),(-1,6)),((2,4),(4,4)),((3,3),(7,1)),((3,3),(6,2)),((1,4),(3,5)),((-1,4),(-3,5))]
BOB=[0,1,0,-2,0,1,0,-2]
def leg(c,hip,pose,far):
    (kx,ky),(fx,fy)=pose; l=new(); x,y=hip
    limb(l,[(x,y),(x+kx,y+ky)],1.6,'d' if far else 'o'); limb(l,[(x+kx,y+ky),(x+fx,y+fy)],1.1,'B' if far else 'b')
    limb(l,[(x+fx,y+fy),(x+fx+2,y+fy)],1.1,'B' if far else 'b'); over(c,outline(l))
def arm(c,sh,pose,far):
    (kx,ky),(fx,fy)=pose; l=new(); x,y=sh
    limb(l,[(x,y),(x+kx,y+ky),(x+fx,y+fy)],1.1,'d' if far else 'o'); disc(l,x+fx,y+fy,1.5,'B' if far else 'b'); over(c,outline(l))
def fox(legs,arms,bob,phase,tail_lift=0,tilt=0,blink=False,far=None):
    c=new(); hx,hy=25,33+bob
    # tail: chain of discs with a travelling wave
    l=new()
    for i in range(14):
        u=i/13; x=hx-4-u*15; y=hy-1-u*4-tail_lift*u+math.sin(phase-u*3.2)*3.2*u; r=1.4+3.4*math.sin(min(1,u*1.25)*math.pi*.62)-(2.6*max(0,u-.72)/.28)
        disc(l,x,y,r,'w' if u>.68 else 'o')
    t=l.copy(); a=t[...,3]>0; up=np.zeros_like(a); up[:-1]=a[1:]; low=a&~up; low2=np.zeros_like(a); low2[:-1]=low[1:]
    for m in (low,low2&a):
        w=(t[...,0]==P['w'][0])&(t[...,1]==P['w'][1]); l[m&w]=(*P['s'],255); l[m&~w]=(*P['d'],255)
    over(c,outline(l))
    sh=(hx+1+tilt,hy-7)
    arm(c,sh,arms[1],True); leg(c,(hx+1,hy),legs[1],True)
    l=new(); limb(l,[(hx,hy-1),(hx+tilt,hy-7)],3.6,'o'); limb(l,[(hx+2,hy),(hx+2+tilt,hy-6)],1.6,'w'); limb(l,[(hx-3,hy-1),(hx-3,hy-3)],.6,'d'); over(c,outline(l))
    leg(c,(hx-1,hy),legs[0],False)
    # scarf ribbon trails behind the neck
    l=new(); nx,ny=hx-2+tilt,hy-9
    for i in range(13):
        x=nx-i; y=ny+math.sin(phase*1-i*.55)*(.25*i)**.8*1.3-i*.12-tail_lift*i/16
        for q in range(4 if i<10 else 3): 
            yy=int(round(y))+q; l[yy,int(x)]=(*P['T' if q>=2 and i<10 or q==2 or i in(4,5) else 't'],255)
    over(c,outline(l))
    g=list(HEAD)
    if blink:
        for k,v in BLINK.items(): g[k]=v
    blit(c,g,hx-7+tilt,hy-24)
    l=new(); limb(l,[(hx-3+tilt,hy-8),(hx+5+tilt,hy-8)],1.1,'t')
    limb(l,[(hx-3+tilt,hy-7),(hx+4+tilt,hy-7)],.4,'T'); over(c,outline(l))
    arm(c,(sh[0]-1,sh[1]+1),arms[0],False)
    return c
RUN=[fox((LEG[i],LEG[(i+4)%8]),(ARM[i],ARM[(i+4)%8]),BOB[i],-i*math.pi/4*1,1,1,blink=False) for i in range(8)]
TUCK=((5,2),(3,6)); TRAIL=((-1,4),(-6,6)); UPA=((4,0),(8,-2)); BKA=((-3,1),(-6,-1))
J=[fox((((4,3),(1,7)),((3,3),(-2,7))),(((-3,2),(-7,2)),((-3,2),(-6,3))),3,0,-3,2),          # crouch
   fox((((-1,5),(-4,10)),((5,2),(5,6))),(UPA,BKA),0,1,-6,1),            # launch
   fox((TUCK,TRAIL),(UPA,BKA),0,2,-3,1), fox((((6,2),(6,5)),((3,3),(-1,6))),(((4,0),(7,-1)),((-4,0),(-7,-1))),0,3,1,1), # apex
   fox((((4,3),(6,8)),((2,4),(1,9))),(((4,0),(8,-2)),((-4,-1),(-8,-3))),0,4,7,1),   # fall
   fox((((4,3),(3,7)),((3,3),(-3,7))),(((3,2),(6,3)),((-3,2),(-6,3))),3,5,4,1,blink=True)]    # land
if __name__=='__main__':
    sheet(RUN+J+[new(),new()],os.path.join(OUT,'1_fox_spritesheet.png'),8)
    prev=[]
    for f in RUN+J:
        b=np.full((S,S,3),(120,90,130),np.uint8); m=f[...,3]>0; b[m]=f[m][:,:3]; prev.append(b)
    import sys; sheet(prev+[prev[0]*0]*2,sys.argv[1],4,5)

"""The little fox: the one of the original picture, given legs. Orange, cream, teal scarf; 40 x 28 frames, paws on row 25 (first row below them is 26), body centre at column 21."""
import numpy as np, math
from palette import *
FW,FH,GX,GY=40,28,21,25
C=dict(k=FOX,o=FOX+1,d=FOX+2,w=FOX+3,t=FOX+4,l=FOX+5,T=FX,s=FX+1,b=FX+2,p=FX+3)
HEAD="""
.k...k...
kok.kok..
kobkkobk.
kolllook.
koookoowk
kwooowwwk
.kwwwwkk.
..kkkk...
"""
BLINK=HEAD.replace("koookoowk","koooooowk").replace("kwooowwwk","kwokkwwwk")
HAPPY=HEAD.replace("koookoowk","kookookwk".replace("kwk","owk")).replace("kwooowwwk","kwopowwwk")
UP="""
.kk..kk..
kobkkoolk
kookooowk
kollokowk
kooooowwk
.kwwowwk.
..kwwwk..
...kkk...
"""
FRONT="""
.k.....k.
kok...kok
kobkkkbok
kolllllok
kokoookok
kwwokowwk
.kwwwwwk.
..kkkkk..
"""
EARSBACK="""
.........
kkk.kkk..
kbookook.
.klllook.
koookoowk
kwooowwwk
.kwwwwkk.
..kkkk...
"""
SHUT=EARSBACK.replace("koookoowk","koooooowk").replace("kwooowwwk","kwokkwwwk")
new=lambda: np.full((FH,FW),255,np.uint8)
def put(c,art,x,y,flip=False):
    for j,r in enumerate(art.strip('\n').split('\n')):
        if flip: r=r[::-1]
        for i,ch in enumerate(r):
            if ch!='.' and 0<=y+j<FH and 0<=x+i<FW: c[y+j,x+i]=C[ch]
def disc(c,x,y,r,k):
    Y,X=np.mgrid[:FH,:FW]; c[(X-x)**2+(Y-y)**2<=r*r+.2]=C[k]
def limb(c,p,r0,r1,k):
    n=0
    for (a,b),(e,f) in zip(p,p[1:]):
        m=int(max(abs(e-a),abs(f-b))*2)+1
        for i in range(m+1): disc(c,a+(e-a)*i/m,b+(f-b)*i/m,r0+(r1-r0)*(n+i/m)/(len(p)-1),k)
        n+=1
def outline(c):
    a=c!=255; n=np.zeros_like(a); n[1:]|=a[:-1]; n[:-1]|=a[1:]; n[:,1:]|=a[:,:-1]; n[:,:-1]|=a[:,1:]; c[n&~a]=C['k']; return c
def over(c,l): m=l!=255; c[m]=l[m]
def tail(c,x,y,pts,fat=2.35):
    """pts: offsets from the root; thick in the middle, white tip"""
    P=np.array([(0,0)]+pts,float); u=np.linspace(0,len(P)-1,26); Q=np.stack([np.interp(u,np.arange(len(P)),P[:,k]) for k in (0,1)],1); l=new()
    for i,(a,b) in enumerate(Q): t=i/25; disc(l,x+a,y+b,.7+fat*math.sin(min(1,t*1.2)*math.pi*.6)-(fat*.75*max(0,t-.72)/.28),'w' if t>.74 else 'o')
    m=l!=255; up=np.zeros_like(m); up[:-1]=m[1:]; low=m&~up; l[low&(l==C['w'])]=C['s']; l[low&(l==C['o'])]=C['d']; over(c,outline(l))
def leg(c,x,y,fx,fy,far,knee):
    l=new(); mx,my=(x+fx)/2+knee,(y+fy)/2; k='d' if far else 'o'; limb(l,[(x,y),(mx,my)],1.0 if not far else .7,.7,k); limb(l,[(mx,my),(fx,fy)],.6,.5,k); limb(l,[(fx,fy),(fx+1,fy)],.4,.4,'b')
    if not far: l[int(round(fy))-1,int(round(fx))]=C['b']
    over(c,outline(l))
def scarf(c,x,y,rib,behind=True):
    l=new()
    for i,(dx,dy) in enumerate(rib):
        for q in range(2): 
            X,Y_=int(round(x-1-i+dx)),int(round(y+dy))+q
            if 0<=X<FW and 0<=Y_<FH: l[Y_,X]=C['t' if q==0 and i!=3 else 'T']
    over(c,outline(l))
def collar(c,x,y): 
    for i in range(-2,3): c[y,x+i]=C['t']; c[y+1,x+i]=C['t' if i<1 else 'T'] if abs(i)<2 or i==-2 else c[y+1,x+i]
def fox(feet,hip=(0,0),sh=(0,0),head=(0,0),art=HEAD,tl=None,wave=0.,rib=0.,belly=True):
    """feet: 4 x (dx,lift) hind near, hind far, front near, front far"""
    c=new(); hx,hy=GX-5+hip[0],GY-7+hip[1]; sx,sy=GX+3+sh[0],GY-7+sh[1]
    leg(c,hx+1,hy+1,hx+1+feet[1][0],GY-1-feet[1][1],True,-1.2); leg(c,sx+1,sy+1,sx+1+feet[3][0],GY-1-feet[3][1],True,.6)
    tail(c,hx-2,hy-1,tl or [(-3,-1+wave*.5),(-6,-2+wave),(-9,-3-wave*.6),(-11,-4-wave)])
    l=new(); limb(l,[(hx,hy),((hx+sx)/2,(hy+sy)/2+.3),(sx,sy)],2.7,2.7,'o'); m=l!=255; up=np.zeros_like(m); up[1:]=m[:-1]; dn=np.zeros_like(m); dn[:-1]=m[1:]; l[m&~up]=C['l']; l[m&~dn]=C['d' ]
    disc(l,sx+2,sy+.8,1.5,'w'); over(c,outline(l))
    leg(c,hx-1,hy+1,hx-1+feet[0][0],GY-1-feet[0][1],False,-1.4); leg(c,sx,sy+1.4,sx+feet[2][0],GY-1-feet[2][1],False,.6)
    nx,ny=sx+2+head[0],sy-3+head[1]; scarf(c,nx-2,ny,[(0,rib*math.sin(i*.8+wave)-i*.12*(1 if rib<2 else 2.2)) for i in range(7 if rib else 4)] if rib else [(1.0*(i>0)*0,i*.9) for i in range(3)])
    collar(c,int(round(nx)),int(round(ny))); put(c,art,int(round(nx))-3,int(round(ny))-8); return c
def gait(p,A,Lf): return (A*math.cos(2*math.pi*p),Lf*max(0,-math.sin(2*math.pi*p)))
ST=[(0,0),(0,0),(0,0),(1,0)]
def run(i):
    p=i/8; b=[0,0,-1,-2,-1,0,0,-1][i]; st=[0,1,1,1,0,-1,-1,0][i]
    f=[gait(p+.02,5.2,3.6),gait(p+.14,5.2,3.6),gait(p+.46,5.4,3.6),gait(p+.58,5.4,3.6)]
    return fox(f,(-st*.6,b+(1 if i in(4,5) else 0)),(st*.8,b+(1 if i in (0,1) else 0)),(0,[0,0,0,-1,0,0,0,0][i]),HEAD,None,1.4*math.sin(2*math.pi*p+1),1.1)
def sit(k=0,art=HEAD,hd=(0,0)):
    c=new(); w_=[0,1,2,1][k%4]
    tail(c,GX-6,GY-3,[(-3,1.2-w_*.2),(-6,.6-w_*.7),(-8.5,-1.6-w_),(-9.5,-3.4-w_*.8)],2.0)
    leg(c,GX+3,GY-7,GX+4,GY-1,True,0)
    l=new(); limb(l,[(GX-3,GY-4),(GX,GY-7),(GX+2,GY-8.5)],3.0,2.2,'o'); disc(l,GX-3,GY-3.6,3.0,'o'); m=l!=255; lf=np.zeros_like(m); lf[:,1:]=m[:,:-1]; l[m&~lf]=C['l']; 
    for y in range(GY-8,GY-3): l[y,GX+3 if y<GY-5 else GX+2]=C['w']
    l[GY-4,GX-1]=C['d']; l[GY-5,GX-1]=C['d']; l[GY-6,GX-2]=C['d']; over(c,outline(l)); leg(c,GX+1,GY-6,GX+2,GY-1,False,.2)
    for x in range(GX-5,GX): c[GY-1,x]=C['d']; c[GY,x]=C['k']
    c[GY-1,GX-1]=c[GY-1,GX]=C['b']; nx,ny=GX+2+hd[0],GY-11+hd[1]; scarf(c,nx-2,ny,[(1,0),(1.,1),(1.4,2),(1.8,3.2)]); collar(c,nx,ny); put(c,art,nx-3,ny-8); return c
def shake(i):
    s_=[1,-1,1,-1,1,-1][i]; c=fox([(-1,0),(0,0),(1,0),(2,0)],(0,1),(0,1),(0,1),SHUT,[(-3,-1+s_*2),(-6,-2-s_*2),(-9,-2+s_*2),(-10,-3)],s_,1.2); r=np.random.default_rng(i); o=c.copy()
    for y in range(4,22): o[y]=np.roll(c[y],s_ if (y//2)%2 else -s_)
    for _ in range(11):
        a=r.uniform(math.pi*.95,math.pi*2.05); d=r.uniform(11,15); x,y=int(GX+1+math.cos(a)*d*1.05),int(14+math.sin(a)*d*.8)
        if 0<=x<FW and 1<=y<FH-1 and o[y,x]==255: o[y,x]=MI+int(r.integers(12)); 
    return o
A={}
A['idle']=dict(ms=150,loop=True,frames=[fox(ST,(0,0),(0,[0,0,1,1,1,0,0,0][i]),(0,[0,0,0,1,1,1,0,0][i]),BLINK if i==6 else HEAD,[(-3,-1),(-5.5,-3-f*.4),(-7+f*.5,-6-f*.5),(-7.5+f*1.3,-9-f*.3)]) for i,f in enumerate((0,.5,1,.5,0,2.2,3,1.2))])
A['sit']=dict(ms=170,loop=True,frames=[sit(k,a) for k,a in ((0,HEAD),(1,HEAD),(2,HEAD),(3,HEAD),(0,BLINK),(0,HEAD))])
A['run']=dict(ms=62,loop=True,frames=[run(i) for i in range(8)])
A['jump']=dict(ms=60,loop=False,frames=[fox([(-3,0),(-2,0),(2,2),(3,3)],(0,1),(1,-2),(0,-1),EARSBACK,[(-3,1),(-6,3),(-8,5),(-9,6)],0,2.2),fox([(-5,1),(-4,0),(4,5),(5,6)],(0,0),(1,-3),(0,-1),EARSBACK,[(-3,2),(-5,4),(-7,6),(-8,7)],1,2.4)])
A['apex']=dict(ms=80,loop=False,frames=[fox([(-3,3),(-2,4),(4,4),(5,5)],(0,-1),(1,-2),(0,0),HEAD,[(-3,0),(-6,0),(-9,1),(-11,1)],.5,1.6)])
A['fall']=dict(ms=90,loop=True,frames=[fox([(-4,4),(-3,5),(4,1),(5,2)],(0,-3),(1,-1),(0,0),HEAD,[(-2,-3),(-4,-6),(-6,-9-q),(-6-q,-11)],1+q*2,3.) for q in (0,1)])
A['land']=dict(ms=60,loop=False,frames=[fox([(-2,0),(-1,0),(3,0),(4,0)],(0,2),(1,3),(0,1),BLINK,[(-3,-2),(-6,-3),(-8,-5),(-9,-7)],0,1.2),fox([(-1,0),(0,0),(1,0),(2,0)],(0,1),(0,1),(0,0),HEAD,[(-3,-1),(-6,-1),(-8,-3),(-9,-5)],0,.8)])
def turned():
    c=new(); tail(c,GX-2,GY-7,[(-3,-2),(-5,-5),(-5,-8),(-4,-10)],2.3); leg(c,GX-2,GY-6,GX-2,GY-1,True,0); leg(c,GX+3,GY-6,GX+2,GY-1,True,0); l=new(); limb(l,[(GX,GY-6),(GX,GY-9)],3.3,2.6,'o'); disc(l,GX,GY-7,1.7,'w'); over(c,outline(l)); leg(c,GX-2,GY-5,GX-2,GY-1,False,0); leg(c,GX+2,GY-5,GX+1,GY-1,False,0); collar(c,GX,GY-11); put(c,FRONT,GX-4,GY-19); return c
A['turn']=dict(ms=60,loop=False,frames=[turned()])
A['lookup']=dict(ms=220,loop=True,frames=[sit(k,UP,(0,0)) for k in (0,1,2,1)])
def cheer(i):
    h=[0,3,6,7,5,2,0,0][i]
    if i in (0,7): return fox([(-1,0),(0,0),(1,0),(2,0)],(0,2),(0,2),(0,0),HAPPY,[(-3,-2),(-5,-4),(-6,-7),(-6,-9)],0,1.)
    c=fox([(-1,1),(0,2),(3,6),(4,7)],(1,0),(-1,-4),(1,-1),HAPPY,[(-3,-1),(-5,-3),(-7,-6+i%2*2),(-7,-9)],i,2.2); return np.vstack([c[min(3,h//2):],np.full((min(3,h//2),FW),255,np.uint8)])
A['celebrate']=dict(ms=85,loop=True,frames=[cheer(i) for i in range(8)])
A['shake']=dict(ms=60,loop=True,frames=[shake(i) for i in range(6)])
def sheet_rgb(sc=5,bg=(20,36,62)):
    P=turned_pal(); rows=[]
    for k,a in A.items():
        fr=[np.where((f==255)[...,None],np.array(bg,np.uint8),P[f]) for f in a['frames']]; fr+=[np.full((FH,FW,3),bg,np.uint8)]*(8-len(fr)); rows.append(np.hstack(fr))
    return np.kron(np.vstack(rows),np.ones((sc,sc,1),np.uint8)).astype(np.uint8)
def turned_pal():
    import palette as PL; return PL.turned(PL.base(),0)
if __name__=='__main__':
    from PIL import Image; a=sheet_rgb(4); Image.fromarray(a).save('../work/fox.png'); b=sheet_rgb(1); Image.fromarray(np.kron(np.hstack([b[:FH*3,:FW*4]]),np.ones((8,8,1),np.uint8))).save('../work/fox8.png')

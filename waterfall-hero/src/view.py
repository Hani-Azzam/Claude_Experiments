"""Reference compositor: exactly what the game has to do each frame (layer order, parallax, moon, palette)."""
import numpy as np, json, os, sys
from PIL import Image
import palette as PL
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets'); WK=os.path.join(A,'..','work')
FX=dict(sky=.12,far=.2,hills=.35,mid=.6,fg=1.2); FY=dict(sky=.3,far=.4,hills=.55,mid=.75,fg=1.)
LW=dict(sky=946,far=1300,hills=1960,mid=3060,fg=5760)
# moon: (camera centre x, radius, screen x as part of the width, centre y upright phone, centre y sideways phone)
MOONK=[(0,12,None,78,19),(560,12,.24,70,24),(1400,15,.3,62,30),(2320,18,.34,56,30),(3200,24,.4,52,34),(3900,32,.46,64,40),(4300,42,.52,118,50),(4640,48,.56,128,53),(4800,48,.56,128,53)]
def moonpos(cx,vw,vh):
    if vw>vh*1.1: k=4
    else: k=3
    ks=[list(m) for m in MOONK]; ks[0][2]=52/vw
    for a,b in zip(ks,ks[1:]):
        if cx<=b[0]: t=(cx-a[0])/(b[0]-a[0]); t=min(1,max(0,t)); return [a[1]+(b[1]-a[1])*t,(a[2]+(b[2]-a[2])*t)*vw,a[k]+(b[k]-a[k])*t]
    b=ks[-1]; return [b[1],b[2]*vw,b[k]]
def ry(vh): return .6*(320-vh)
def loadall():
    L={}
    for k in ('sky','far','hills','mid','world','front','fg'):
        p=f'{A}/{k}.png'
        if os.path.exists(p): L[k]=np.array(Image.open(p))
    return L
def blit(f,a,sx,sy):
    vh,vw=f.shape; h,w=a.shape; sx,sy=int(sx),int(sy); X=np.arange(vw)+sx; Y=np.arange(vh)+sy; ok=(X>=0)&(X<w); oy=(Y>=0)&(Y<h); q=np.full((vh,vw),255,np.uint8); q[np.ix_(oy,ok)]=a[np.ix_(Y[oy],X[ok])]; m=q!=255; f[m]=q[m]
def compose(L,camx,camy,vw,vh,sprites=None,moon=True):
    f=np.zeros((vh,vw),np.uint8); R=ry(vh); camx=int(camx); camy=int(camy)
    off=lambda k:(int(camx*FX[k]),int(R+(camy-R)*FY[k]))
    blit(f,L['sky'],*off('sky'))
    if moon:
        import moon as MO; r,mx,my=moonpos(camx+vw/2,vw,vh); MO.draw(f,int(round(r)),int(round(mx)),int(round(my)))
    for k in ('far','hills','mid'):
        if k in L: blit(f,L[k],*off(k))
    blit(f,L['world'],camx,camy)
    if sprites: sprites(f,camx,camy)
    if 'front' in L: blit(f,L['front'],camx,camy)
    if 'fg' in L: blit(f,L['fg'],*off('fg'))
    return f
def rgbview(f,cx,ms=0): return PL.turned(PL.at(cx),ms)[f]

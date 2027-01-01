"""The hero inside the finished level: the same compositor as the game's reference, with the hero between world and foreground."""
import sys,os
sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../moonlit-river/src')))
sys.dont_write_bytecode=True
import numpy as np, view, sprites as SP
LV=view.loadall(); HERO=250                          # a free number of the level's palette marks the hero's pixels
def scene(camx,camy,vw,vh,draws,t=0.,fox=None,above=()):
    """draws: list of (picture, palette table, world x of its left edge, world y of its top)"""
    top=np.zeros((vh,vw,3),np.uint8); pl=SP.placer(t,fox)
    def go(f,cx,cy):
        pl(f,cx,cy)
        for a,T,x,y in draws:
            x,y=int(x-cx),int(y-cy); h,w=a.shape; y0,y1,x0,x1=max(0,-y),min(h,vh-y),max(0,-x),min(w,vw-x)
            if y0>=y1 or x0>=x1: continue
            q=a[y0:y1,x0:x1]; m=q!=255; f[y+y0:y+y1,x+x0:x+x1][m]=HERO; top[y+y0:y+y1,x+x0:x+x1][m]=T[q[m]]
    f=view.compose(LV,camx,camy,vw,vh,go); o=view.rgbview(f,camx+vw/2,t*1000); m=f==HERO; o[m]=top[m]
    for a,T,x,y in above:                            # the flying blade is in front of everything, falling water too
        x,y=int(x-camx),int(y-camy); h,w=a.shape; y0,y1,x0,x1=max(0,-y),min(h,vh-y),max(0,-x),min(w,vw-x)
        if y0<y1 and x0<x1: q=a[y0:y1,x0:x1]; m=q!=255; o[y+y0:y+y1,x+x0:x+x1][m]=T[q[m]]
    return o
ground=SP.Y_top

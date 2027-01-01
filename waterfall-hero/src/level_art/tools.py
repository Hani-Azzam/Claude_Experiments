"""Common tools for the scenery of level one. Everything is painted with the brushes of the river level (paint.py, world.py) and registered like a piece of the kit."""
import os, sys
sys.dont_write_bytecode=True; os.environ.setdefault('NUMBA_CACHE_DIR','/tmp/level_art_numba')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..'))
from things_core import *
import things_kit as K, world as Z, orig, palette as PL
CL=255
def stage(w=4800,h=320,seed=3):
    """an empty canvas, which the brushes of world.py paint on as well"""
    L=Layer(w,h,seed=seed); Z.w=L; Z.im=L.im; return L
def piece(name,im,ax,ay,**k): return reg(name,[im],int(ax),int(ay),**k)
def cut(name,L,box,ax,ay,**k):
    """cuts a piece out of a canvas; ax, ay in canvas coordinates"""
    x0,y0,x1,y1=box; return piece(name,L.im[y0:y1,x0:x1].copy(),ax-x0,ay-y0,**k)
def tops_of(im,ay,x0=0,x1=None,deep=12):
    """first painted row of every column, seen from the anchor line; None where nothing is near that line"""
    t=[]
    for x in range(im.shape[1]):
        c=np.flatnonzero(im[:,x]!=CL); v=int(c[0])-ay if len(c) else None
        t.append(v if v is not None and abs(v)<=deep and x0<=x<(x1 or im.shape[1]) else None)
    return t
def dil(m,n=1): return nd.binary_dilation(m,iterations=n)
def dark(im,step=1,keep=()):
    """every colour one or more steps down its own ramp: for things that stand farther away"""
    t=np.arange(256)
    for s,n in ((6,7),(16,4),(20,4),(28,4),(208,3),(211,4),(215,3)):
        if s in keep: continue
        for i in range(n): t[s+i]=s+max(0,i-step)
    return t[im].astype(np.uint8)
def remap(im,d):
    t=np.arange(256)
    for a,b in d.items(): t[a]=b
    return t[im].astype(np.uint8)
def pnoise(w,h,sx,sy,seed):
    """noise that repeats after w columns"""
    n=max(1,round(w/sx)); r=np.random.default_rng(seed); g=r.random((int(h/sy)+3,n)); y,x=np.mgrid[:h,:w]; fy,fx=y/sy,x*n/w; iy,ix=fy.astype(int),fx.astype(int); u,v=fx-ix,fy-iy; u=u*u*(3-2*u); v=v*v*(3-2*v); a=ix%n; b=(ix+1)%n
    return (g[iy,a]*(1-u)+g[iy,b]*u)*(1-v)+(g[iy+1,a]*(1-u)+g[iy+1,b]*u)*v
def rockpiece(L,m,sx,sy,seed,bias=0.,moss=True,tops=None,x0=0,thick=4,vines=.3,vlen=(4,16),grass=.2,bright=1,flowers=0.,**k):
    """rock from a mask on the whole canvas, with a moss lip along its upper side"""
    L.rockmass(m,0,0,sx,sy,seed,bias,**k)
    if moss:
        t=tops or [int(np.flatnonzero(m[:,x])[0]) if m[:,x].any() else None for x in range(m.shape[1])]; L.moss(x0,t,bright,vines,vlen,grass,seed,thick,flowers=flowers)

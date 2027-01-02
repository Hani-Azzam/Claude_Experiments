"""A figure of round limbs (only for the statues): lit from the upper left"""
from kit import *
class Fig:
    def __init__(s): s.L=Lay(96,72); s.ox,s.oy=48,60
    def part(s,m,nl,ramp,dark=None):
        o=s.L.im; n=len(ramp); e=m.copy(); g=np.zeros_like(m)
        g=(np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1))&~m&(o>=0); o[g]=ramp[0]           # a dark line where it lies over another part
        k=np.clip(((nl+1)/2*n),0,n-.01).astype(int); k=np.clip(k,0,n-1); o[m]=np.array(ramp)[k[m]]
    def limb(s,x0,y0,x1,y1,r0,r1,ramp):
        y,x=np.mgrid[0:72,0:96]; x=x-s.ox; y=y-s.oy; dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy or 1; t=np.clip(((x-x0)*dx+(y-y0)*dy)/L,0,1); ex,ey=x-x0-dx*t,y-y0-dy*t; r=r0+(r1-r0)*t; d=np.hypot(ex,ey)
        s.part(d<=r,(-ex*.72-ey*.69)/np.maximum(r,1)+.12,ramp)
    def ball(s,x0,y0,rx,ry,ramp,cut=None):
        y,x=np.mgrid[0:72,0:96]; x=x-s.ox; y=y-s.oy; ex,ey=(x-x0)/rx,(y-y0)/ry; m=ex*ex+ey*ey<=1
        if cut: m&=cut(x,y)
        s.part(m,(-ex*.72-ey*.69)+.12,ramp)
    def poly(s,pts,ramp,f=None):
        m=s.L.mask([(x+s.ox,y+s.oy) for x,y in pts]); y,x=np.mgrid[0:72,0:96]; x=x-s.ox; y=y-s.oy; xs=[p[0] for p in pts]; a,b=min(xs),max(xs); nl=(.75-1.5*(x-a)/max(1,b-a)); nl=nl+.35*np.sin(x*1.3+y*.15)
        s.part(m,nl,ramp)
    def px(s,x,y,c): s.L.px(x+s.ox,y+s.oy,c)
    def hl(s,x,y,w,c): s.L.hl(x+s.ox,y+s.oy,w,c)
    def head(s,x,y,hair,face=1,beard=None,bald=False,mouth='o'):
        """x,y middle of an 11 px head"""
        s.ball(x,y,5.3,5.6,SK)
        if not bald: s.ball(x-.5,y-2.2,6,4.2,hair,lambda X,Y:(Y<y-1.2)|(X<x-3))
        else: s.ball(x-3.4,y-.2,2.0,3.0,hair)
        if beard: 
            s.ball(x+1.3,y+4.0,4.6,3.2,beard); 
        ex=x+1
        for q in (0,3): s.px(ex+q,y-1,INK); s.px(ex+q,y,INK)
        s.px(ex+5 if False else x+5,y+1,S3)
        if mouth=='o': s.px(x+2,y+3,INK); s.px(x+3,y+3,INK); s.px(x+2,y+4,R0); s.px(x+3,y+4,R0)
        elif mouth=='grin':
            for q in range(4): s.px(x+1+q,y+3,W2)
            s.px(x,y+2,S0); s.px(x+5,y+2,S0)
        elif mouth=='-': s.px(x+2,y+3,S0); s.px(x+3,y+3,S0)
    def put(s,L,x,y,flip=False):
        a=s.L.im; o=a>=0; e=(np.roll(o,1,0)|np.roll(o,-1,0)|np.roll(o,1,1)|np.roll(o,-1,1))&~o; a=a.copy(); a[e]=WOO+0
        if flip: a=a[:,::-1]
        ox=95-s.ox if flip else s.ox
        ys,xs=np.nonzero(a>=0)
        for j,i in zip(ys,xs): L.px(x-ox+i,y-s.oy+j,a[j,i])

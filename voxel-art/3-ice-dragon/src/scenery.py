"""Cloud sea + snowy peaks: one voxel grid, periodic along Z (flight axis), lighting baked per cube face."""
import numpy as np, os
import tracer as T
CELL=9.; NX,NY,NZ=480,86,228            # cells; period = NZ*CELL dragon units
SORG=np.array([-520.,-430.,0.])         # world position of cell (0,0,0)
#        air  cloud0     cloud1    cloud2    rock dark  rock mid  rock light snow     snow blue
SHEX=['000000','f4ecf2','fdf6f4','e6def0','2b3354','414c74','5d6a92','f7fbff','c9dcf2']
_s=np.array([[int(h[i:i+2],16) for i in(0,2,4)] for h in SHEX],float)/255
SALB=np.where(_s<=.04045,_s/12.92,((_s+.055)/1.055)**2.4).astype(np.float32)
WRAP=np.array([0,.45,.45,.45,0,0,0,.12,.12],np.float32)
MIX=np.array([0,.72,.72,.72,.15,.15,.15,.40,.40],np.float32)
def smooth_normals(V):
    from scipy import ndimage as ndi
    d=ndi.gaussian_filter((V>0).astype(np.float32),2.2,mode=('nearest','nearest','wrap')); g=-np.stack([np.roll(d,-1,a)-np.roll(d,1,a) for a in range(3)],-1); g/=np.linalg.norm(g,axis=-1,keepdims=True)+1e-6; return g.astype(np.float32)
def pnoise(rng,shape,fx,fz):
    """gradient noise, periodic in z. fx: cells per lattice step in x, fz: integer lattice count along z"""
    nx,nz=shape; gx=int(nx/fx)+3; a=rng.random((gx,fz))*2*np.pi; X=np.arange(nx)/fx; Z=np.arange(nz)*fz/nz
    i=X.astype(int); k=Z.astype(int); u=(X-i)[:,None]; w=(Z-k)[None]; s=lambda t:t*t*t*(t*(6*t-15)+10)
    def c(di,dk):
        g=a[(i+di)[:,None],((k+dk)%fz)[None]]; return np.cos(g)*(u-di)+np.sin(g)*(w-dk)
    su,sw=s(u),s(w); return (c(0,0)*(1-su)*(1-sw)+c(1,0)*su*(1-sw)+c(0,1)*(1-su)*sw+c(1,1)*su*sw)*1.5
def build():
    rng=np.random.default_rng(11); sh=(NX,NZ); V=np.zeros((NX,NY,NZ),np.uint8)
    f=lambda k:pnoise(rng,sh,NZ/k,k)
    # --- clouds: soft swells carrying rounded cumulus heads
    x,z=np.arange(NX),np.arange(NZ); H=6+2.5*f(3)+2*f(7)+.8*f(20); big=np.clip(f(4)+.55*f(9)+.05,0,1); Hc=np.floor(np.clip(H,3,30)).astype(int); j=np.arange(NY)[None,:,None]
    cl=j<Hc[:,None,:]; cl=cl.copy()
    def puff(a,h,b,q,sq=.8):
        if a+q<1 or a-q>NX-1: return
        i0,i1=max(0,int(a-q)-1),min(NX,int(a+q)+2); j0,j1=max(0,int(h-q)-1),min(NY,int(h+q)+2); dz=(z-b+NZ/2)%NZ-NZ/2; kk=np.nonzero(abs(dz)<q+1)[0]
        d=(x[i0:i1,None,None]+.5-a)**2+((np.arange(j0,j1)[None,:,None]+.5-h)/sq)**2+(dz[kk][None,None]+.5)**2; ij=np.ix_(np.arange(i0,i1),np.arange(j0,j1),kk); cl[ij]|=d<q*q
    for a,b in zip(rng.random(300)*NX,rng.random(300)*NZ):          # cumulus = a base puff carrying smaller ones
        d=big[min(int(a),NX-1),int(b)%NZ]
        if d<.10: 
            if rng.random()<.5: puff(a,H[min(int(a),NX-1),int(b)%NZ],b,2.5+rng.random()*3,.6)
            continue
        q=5+d*19*(.55+.45*rng.random()); h=H[min(int(a),NX-1),int(b)%NZ]+q*.25; puff(a,h,b,q,.72)
        for _ in range(int(5+q)):
            t=rng.random()*6.283; e=rng.random()**.6; puff(a+np.cos(t)*q*e*.95,h+q*(.68*np.sqrt(1-min(e*e,.95)))-.5,b+np.sin(t)*q*e*.95,q*(.24+.24*rng.random()),.9)
    mott=(f(16)+.5*f(40))[:,None,:]+.12*np.sin(j*.7); V[cl]=1; V[cl&(mott>.30)]=2; V[cl&(mott<-.32)]=3
    # --- mountains: (x, z, radius, height) in cells
    M=[(158,40,40,58),(136,64,24,36),(182,16,26,40),(290,150,56,72),(326,122,40,56),(262,184,34,48),(420,62,60,80),(385,24,40,58),(440,205,50,66)]
    X=x[:,None].astype(float); Mh=np.zeros(sh); rg=1-abs(f(9)*1.6); rg2=1-abs(f(20)*1.6); rg3=f(44)
    for a,b,q,h in M:
        dz=(z-b+NZ/2)%NZ-NZ/2; dx=X-a+3*f(10); d=np.hypot(dx,dz[None]*1.05+3*f(12)); an=np.arctan2(dz[None],dx)
        ridge=1+.30*np.cos(an*3+a)*np.clip(d/q*1.6,0,1)+.17*np.cos(an*7+b+2*f(8)); t=np.clip(1-d/(q*ridge),0,1); Mh=np.maximum(Mh,h*(t**1.12)*(1+.0*rg)+(t>0)*t*(1-t)*4*(13*(rg-.6)+6*(rg2-.6)+1.0*rg3))
    Mh=np.clip(Mh,0,NY-2); Hm=np.floor(Mh).astype(int); m=(j<Hm[:,None,:])&~(cl&(j<14))
    from scipy import ndimage as ndi
    Ms=ndi.gaussian_filter(Mh,1.6,mode=('nearest','wrap')); gx=(np.roll(Ms,1,0)-np.roll(Ms,-1,0))/2; gz=(np.roll(Ms,1,1)-np.roll(Ms,-1,1))/2; st=np.hypot(gx,gz)+.45*(gx*.5-gz)      # snow lies on the windward side
    depth=Hm[:,None,:]-1-j; sno=(np.clip(5.0-st*2.6,0,4)+np.clip((Ms-38)/8,0,3.)+f(18)*1.0)[:,None,:]
    col=np.broadcast_to((f(30)+.5*rg3)[:,None,:],V.shape)+.25*np.sin(j*.9)
    R=np.where(col>.25,6,np.where(col<-.2,4,5)); R=np.where(depth<sno,np.where(col<-.45,8,7),R); V[m]=R[m]
    top=np.zeros(sh,np.int32); 
    for q in range(NY): top[V[:,q].astype(bool)]=q+1
    print('scenery cells',int((V>0).sum()),V.shape,'period',NZ*CELL); return V,top

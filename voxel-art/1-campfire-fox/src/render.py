import os,sys,math,time,argparse
os.environ.setdefault('NUMBA_NUM_THREADS','2')
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
import tracer as T, scene as S, action as A
CAM=dict(az=A.CAMAZ,el=29,center=(39.5,40.5,26.),width=111.5)
WARM=np.array([1.,.53,.21]); POW=np.array([.35,.6,1.,1.35,1.7])
MOONC=np.array([.31,.50,1.02])*2.0
SKY=np.array([[.050,.054,.105],[.075,.105,.24]])*1.35
MOON=T.moonvec((.80,.10,.62),MOONC,.035)
DIP={6:.16,7:.06,17:.14,33:.12,34:.15,53:.15,71:.13,72:.06,88:.15,96:.12}      # the odd quick gutter of the flame
def lights(emit,t):
    if not emit: return np.zeros((0,6)),np.zeros(0)
    e=np.array([(x,y,z) for x,y,z,l,g in emit],float); w=np.array([POW[l]*({'c':1.,'m':2.2,'e':.5}[g]) for *_,l,g in emit])
    cmask=np.array([g=='c' for *_,g in emit]); tot=w[cmask].sum()
    # keep flicker organic but gentle: compress frame-to-frame total power
    tgt=1480*(tot/330.)**.5*(1+.07*math.sin(2*math.pi*t/100*13)+.055*math.sin(2*math.pi*t/100*21+1)-DIP.get(t%100,0)); w[cmask]*=tgt/tot
    w[~cmask]*=1.55
    # hot air above the flames: a soft, invisible part of the fire that fills under-lit faces
    i=np.arange(64)+.5; ph=i*2.39996; zz=1-2*i/64; rr=np.sqrt(1-zz*zz)*5; top=np.array(S.FIRE+(S.G+22,))
    e=np.concatenate([e,top+np.stack([rr*np.cos(ph),rr*np.sin(ph),zz*7],1)-.5]); w=np.concatenate([w*np.where(cmask,.62,1.),np.full(64,tgt*.38/64)])
    P=w.sum(); cdf=np.cumsum(w)/P; cdf[-1]=1.
    return np.concatenate([e,np.repeat((WARM*P)[None],len(e),0)],1),cdf
def shade(V,emit,t,size=720,ss=2,spp=8,bounces=2,cam=CAM,seed=7,raw=False):
    W=size*ss; c=T.camera(cam['az'],cam['el'],cam['center'],cam['width']); cz=c.copy()
    mat,code,pos,nrm,edge,dep=T.gbuffer(V,S.EMIS,cz,W,W,.115,.075)
    L,cdf=lights(emit,t)
    D,I=T.light(V,S.EMIS,S.ALB,mat,code,pos,nrm,L,cdf,MOON,SKY,spp,bounces,seed)
    if not raw:
        D=T.clean(D,code,pos)
        for st in (1,2,4,3,1): I=T.atrous(I,I,code,pos,st,7.,0.)
    f=((code-1)//10%3); fs=np.where((code-1)%30//10==2,1.,np.where((code-1)%30//10==1,.90,.80))
    fill=((nrm[...,1]<-.5)&(pos[...,2]<S.G+.01))[...,None]*np.array([.24,.22,.36])   # soft studio fill on the cut soil wall only
    col=S.ALB[mat]*(D+I+fill)*edge[...,None]
    em=S.EMRGB[mat]*(np.where(edge<1,.86,1.)*fs)[...,None]
    hdr=np.where(S.EMIS[mat][...,None],em,col).astype(np.float32)
    return hdr,mat,dep
def tone(x):
    # filmic shoulder on luminance-ish max channel keeps the hues saturated
    a,b,c,d,e=2.51,.03,2.43,.59,.14
    y=np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1); return np.where(y<=.0031308,12.92*y,1.055*np.maximum(y,1e-9)**(1/2.4)-.055)
def post(hdr,mat,size,ss,exposure=.82):
    W=size*ss; h=hdr*exposure; bg=mat==0
    yy,xx=np.mgrid[:W,:W]/W; r=np.hypot(xx-.5,(yy-.52)*1.05)
    b=np.exp(-(r/.42)**2)[...,None]*np.array([.0125,.0125,.030])+np.array([.0042,.0040,.0095]); h=np.where(bg[...,None],b,h)
    s=h.reshape(size,ss,size,ss,3).mean((1,3))
    k=size/720; br=np.maximum(s-.75,0); br=br/(1+br*.10)
    g=sum(w*np.stack([gaussian_filter(br[...,c],sg*k) for c in range(3)],-1) for sg,w in ((4,.10),(14,.10),(46,.20)))
    g=g*np.array([1.,.72,.45]); g=np.repeat(np.repeat(g,ss,0),ss,1)
    y=np.clip(tone(h+g).reshape(size,ss,size,ss,3).mean((1,3)),0,1)*255
    # fixed grain on the empty backdrop hides 8-bit contour rings; same pattern in every frame, so it cannot crawl
    rg=np.random.default_rng(5); n=(rg.random((size,size,1))-rg.random((size,size,1)))*1.5; far=bg.reshape(size,ss,size,ss).mean((1,3))[...,None]
    return np.clip(y+n*far+.5,0,255).astype(np.uint8)
def render(t,size=720,ss=2,spp=8,cam=CAM,bounces=2):
    V,emit,p=A.frame(t); hdr,mat,dep=shade(V,emit,t,size,ss,spp,bounces,cam); return post(hdr,mat,size,ss)
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('frames'); a.add_argument('out'); a.add_argument('--size',type=int,default=720); a.add_argument('--ss',type=int,default=2); a.add_argument('--spp',type=int,default=8)
    a.add_argument('--zoom',default=''); a.add_argument('--sheet',type=int,default=0); a=a.parse_args()
    fr=list(range(*map(int,a.frames.split(':')))) if ':' in a.frames else [int(x) for x in a.frames.split(',')]
    cam=dict(CAM)
    if a.zoom: w,x,y,z=map(float,a.zoom.split(',')); cam.update(width=w,center=(x,y,z))
    ims=[]
    for t in fr:
        t0=time.time(); im=render(t,a.size,a.ss,a.spp,cam); print(t,round(time.time()-t0,2),flush=True)
        if a.sheet: ims.append(im)
        else: os.makedirs(a.out,exist_ok=True); Image.fromarray(im).save(f'{a.out}/{t:03d}.png')
    if a.sheet:
        n=a.sheet; r=-(-len(ims)//n); sh=np.zeros((r*a.size,n*a.size,3),np.uint8)
        for i,im in enumerate(ims): sh[i//n*a.size:(i//n+1)*a.size,i%n*a.size:(i%n+1)*a.size]=im
        Image.fromarray(sh).save(a.out)

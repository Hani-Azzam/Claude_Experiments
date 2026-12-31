import os,sys,time
os.environ.setdefault('NUMBA_NUM_THREADS','2')
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
import rig,tracer as T,scenery as S,look_dev as K
from palette import *
class Stage:
    def __init__(s):
        s.V,s.top=S.build(); fn=os.path.join(rig.WORK,'bake.npy')
        import zlib; key=str(zlib.crc32(s.V.tobytes()+K.SUNS.tobytes()+K.SUNSCOL.tobytes()+K.E.tobytes()+S.WRAP.tobytes()+S.MIX.tobytes()))
        if os.path.exists(fn) and open(fn+'.key').read()==key: s.L=np.load(fn)
        else:
            t=time.time(); s.L=T.bake(s.V,S.SALB,K.SUNS,K.SUNSCOL,K.E,T.hemi(40),S.WRAP,S.smooth_normals(s.V),S.MIX); np.save(fn,s.L); open(fn+'.key','w').write(key); print('bake',time.time()-t)
        s.H=T.hemi(40); s.D=rig.Dragon()
    def frame(s,G,cam,shift0,shift1,lights=None,W=720,ss=3,raw=False,expo=1.):
        I,ID=T.compact(G); lights=np.zeros((1,6)) if lights is None or len(lights)==0 else np.asarray(lights,float); nl=0 if not lights.any() else len(lights)
        L=T.faces(G,ID,I,LIN,GLOW,TRANS,K.SUN,K.SUNCOL,K.ED,s.H,lights,nl,cam[0]+rig.ORG,K.RIM); L=T.settle(G,ID,I,TRANS,L)
        box=np.array([I.min(0),I.max(0)+1],float)
        o,hm=T.primary(G,ID,L,LIN,GLOW,rig.ORG,s.V,s.top,s.L,S.SALB,S.CELL,S.SORG,shift0,shift1,cam,W,W,ss,K.K,K.FOG,box,.085,K.SHEENCOL)
        if raw: return o,hm
        return post(o,expo)
def post(o,expo=1.):
    W=o.shape[1]; b=np.clip(o-1.25,0,3.); g=sum(w*np.stack([ndi.gaussian_filter(b[...,q],sg*W/720) for q in range(3)],-1) for sg,w in((3,.22),(10,.20),(34,.22)))
    c=K.srgb(K.tone(o+g,expo)); y,x=np.mgrid[:W,:W]/W-.5; v=1-.30*np.clip((x*x+y*y)*2-.12,0,1)[...,None]
    return (np.clip(c*v,0,1)*255+.5).astype(np.uint8)

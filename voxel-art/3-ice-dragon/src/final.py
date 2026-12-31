"""render frames a..b (step 1) to work/frames; resumable"""
import sys,os,time
import render,motion as Mo,breath,rig
from PIL import Image
out=os.path.join(rig.WORK,'frames'); os.makedirs(out,exist_ok=True)
def frame(R,t,ss=3,W=720):
    G,C=R.D.voxels(Mo.pose(t)); li=breath.add(G,C,t); return R.frame(G,Mo.camera(t),Mo.shift(t),Mo.shift(t+.5/Mo.FPS),li,W=W,ss=ss)
if __name__=='__main__':
    R=render.Stage(); t0=time.time()
    for f in range(Mo.N):
        fn=f'{out}/{f:04d}.png'
        if os.path.exists(fn): continue
        Image.fromarray(frame(R,f/Mo.FPS)).save(fn); print(f,round(time.time()-t0,1),flush=True)

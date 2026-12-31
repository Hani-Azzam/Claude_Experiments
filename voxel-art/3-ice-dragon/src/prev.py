"""quick studio preview of a pose from several sides (no scenery)"""
import numpy as np,sys,time
from PIL import Image
import rig,tracer as T
from palette import *
SKYE=np.array([[.30,.42,.75],[.55,.60,.75],[.35,.35,.45],[.3,.25,.2],[.25,.3,.35],[-.5,.3,-.8],[.0,.2,1.]],np.float32)
K=np.zeros((11,3)); K[:6]=[.45,.5,.58]; K[6]=[0,-1,0]; K[9]=[1,0,0];K[10]=[0,0,1]
EMPT=np.zeros((2,2,2),np.uint8)
def shot(G,az,el,dist=330,fov=30,S=420,ss=2,tgt=(0,0,-4),sun=(.45,.75,.5),H=T.hemi(24)):
    a,e=np.radians(az),np.radians(el); t=np.array(tgt,float); pos=t+dist*np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)])
    s=np.array(sun,float); s/=np.linalg.norm(s); I,ID=T.compact(G); cam=T.look(pos,t,fov)
    L=T.faces(G,ID,I,LIN,GLOW,TRANS,s,np.array([2.4,2.2,1.9]),SKYE,H,np.zeros((1,6)),0,pos+rig.ORG,np.array([[0.,-1.,0.]])*1.); L[...,3]=0
    box=np.array([I.min(0),I.max(0)+1],float)
    o,_=T.primary(G,ID,L,LIN,GLOW,rig.ORG,EMPT,np.zeros((2,2),np.int32),np.zeros((2,2,2,6,3),np.float32),LIN,8.,np.array([0,-1e6,0.]),0.,0.,cam,S,S,ss,K,np.array([1e6,1e6,0,1,1.]),box,.09,np.zeros(3))
    return tone(o)
def tone(o): o=np.clip(o,0,None); o=o*(1+o/6)/(1+o*.55); return (np.where(o<.0031,o*12.92,1.055*np.clip(o,1e-9,None)**(1/2.4)-.055).clip(0,1)*255).astype(np.uint8)
def sheet(ims,cols,fn): 
    n=len(ims); h,w=ims[0].shape[:2]; r=-(-n//cols); o=np.zeros((r*h,cols*w,3),np.uint8)
    for i,m in enumerate(ims): o[i//cols*h:i//cols*h+h,i%cols*w:i%cols*w+w]=m
    Image.fromarray(o).save(fn)
if __name__=='__main__':
    D=rig.Dragon(); t=time.time(); p=rig.neutral(); G,C=D.voxels(p); print('voxelise',time.time()-t,'count',(G>0).sum(),'extent',np.ptp(np.argwhere(G),0)+1)
    t=time.time(); G,C=D.voxels(p); print('again',time.time()-t); t=time.time()
    sheet([shot(G,*v) for v in ((0,5),(-45,12),(-90,5),(0,89),(180,10),(-40,-30))],3,sys.argv[1]); print(time.time()-t)

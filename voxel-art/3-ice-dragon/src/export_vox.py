"""MagicaVoxel files: dragon.vox (one spread-wing pose) and dragon-flap.vox (12 frames, one full beat, nSHP frame animation)"""
import struct,numpy as np,sys,os
import rig,motion as Mo
from palette import *
def chunk(i,c,ch=b''): return i+struct.pack('<ii',len(c),len(ch))+c+ch
def S(s): b=s.encode(); return struct.pack('<i',len(b))+b
def D(d): return struct.pack('<i',len(d))+b''.join(S(k)+S(v) for k,v in d.items())
def write(fn,models):
    """models: list of grids [x,y,z] y-up; all share one box so the animation does not jump. MagicaVoxel is z-up: (x,y,z)->(x,-z,y), facing the viewer"""
    I=[np.argwhere(g) for g in models]; lo=np.min([i.min(0) for i in I],0); hi=np.max([i.max(0) for i in I],0)+1; n=hi-lo; assert (n<=256).all(),n
    body=b''
    for g,i in zip(models,I):
        q=i-lo; c=g[tuple(i.T)]; X=np.stack([q[:,0],n[2]-1-q[:,2],q[:,1],c],1).astype(np.uint8)
        body+=chunk(b'SIZE',struct.pack('<iii',int(n[0]),int(n[2]),int(n[1])))+chunk(b'XYZI',struct.pack('<i',len(X))+X.tobytes())
    body+=chunk(b'nTRN',struct.pack('<i',0)+D({})+struct.pack('<iiii',1,-1,-1,1)+D({}))
    body+=chunk(b'nGRP',struct.pack('<i',1)+D({})+struct.pack('<ii',1,2))
    body+=chunk(b'nTRN',struct.pack('<i',2)+D({'_name':'ice dragon'})+struct.pack('<iiii',3,-1,0,1)+D({'_t':f'0 0 {int(n[1])//2}'}))
    body+=chunk(b'nSHP',struct.pack('<i',3)+D({'_loop':'1'})+struct.pack('<i',len(models))+b''.join(struct.pack('<i',m)+D({'_f':str(m)}) for m in range(len(models))))
    pal=np.zeros((256,4),np.uint8); pal[:,3]=255; pal[:len(HEX)-1,:3]=(SRGB[1:]*255+.5).astype(np.uint8); body+=chunk(b'RGBA',pal.tobytes())
    for i in range(1,len(HEX)):
        if GLOW[i]>0: body+=chunk(b'MATL',struct.pack('<i',i)+D({'_type':'_emit','_emit':f'{min(1,GLOW[i]):.2f}','_flux':'1'}))
    open(fn,'wb').write(b'VOX '+struct.pack('<i',200)+chunk(b'MAIN',b'',body)); print(os.path.basename(fn),len(models),'frames, box',n.tolist(),'voxels',[len(i) for i in I][:3])
def read(fn):
    b=open(fn,'rb').read(); assert b[:4]==b'VOX '; p=20; out=[];sz=[]
    while p<len(b):
        i=b[p:p+4]; n,m=struct.unpack('<ii',b[p+4:p+12]); c=b[p+12:p+12+n]; p+=12+n+m
        if i==b'SIZE': sz.append(struct.unpack('<iii',c))
        if i==b'XYZI': q=np.frombuffer(c[4:],np.uint8).reshape(-1,4); assert len(q)==struct.unpack('<i',c[:4])[0] and (q[:,:3].max(0)<sz[-1]).all() and q[:,3].min()>0; out.append(q)
    assert p==len(b); return sz,out
if __name__=='__main__':
    R=rig.Dragon(); p=rig.neutral(rig.wpose((6,20,3),(26,17,3),(-13,17,3),(-55,14,3),(-97,10,3))); p['headR']=(0,9,0); p['billow']=(2,2); p['spine']={f'tail{i+1}':(3*(-1)**(i//3),-2+i*1.1,0) for i in range(6)}; p['legR']=p['legL']=(20,88,24,66,0)
    G,_=R.voxels(p); write(rig.M.ROOT+'/dragon.vox',[G]); np.save(rig.WORK+'/hero.npy',G)
    a,_,c,_=Mo.B[1]; fr=[]
    for k in range(12):
        q=Mo.pose(a+(c-a)*k/12); q['blink']=False; fr.append(R.voxels(q)[0])
    write(rig.M.ROOT+'/dragon-flap.vox',fr); np.save(rig.WORK+'/flap.npy',np.array(fr))
    for f in('dragon.vox','dragon-flap.vox'): s,o=read(f'{rig.M.ROOT}/{f}'); print(f,'re-read ok',len(o),'models',s[0],os.path.getsize(f'{rig.M.ROOT}/{f}')//1024,'KB')

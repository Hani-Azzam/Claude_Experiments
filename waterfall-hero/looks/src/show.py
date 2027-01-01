"""The three samples in motion, in the real level: python3 show.py a b c -> ../a.gif ..."""
import sys,io; from PIL import Image; from anim import *; import level as V
CAMX,CAMY,VW,VH=80,78,192,192; X0,X1=150,222; DT=60; N=128; LOOP=7680; SC=3
def timeline(k):
    """list of N steps: (animation, frame, x, facing, blade or None)"""
    A=ANIM[k]; T=[]; x=X0; f=1
    def hold(n,i,m,fl=None): T.extend([(n,i,x,V.ground(int(round(x))),f,None)]*m)
    for i in range(4): hold('idle',i,4)
    def dash(to):
        """he runs; over the step in the rock he simply leaps"""
        nonlocal x; d=7.2*f; n=0; E=(184,214) if f>0 else (214,182)
        while (to-x)*f>.1:
            if (x-E[0])*f<0 or (x-E[1])*f>=0: x=min(x+d,to) if f>0 else max(x+d,to); T.append(('run',n%8,x,V.ground(int(round(x))),f,None)); n+=1; continue
            a0=x; m=5; g0,g1=V.ground(int(a0)),V.ground(E[1])
            for j in range(1,m+1): t=j/m; x=a0+(E[1]-a0)*t; T.append(('jump' if t<.55 else 'fall',0,x,round(g0+(g1-g0)*t-44*t*(1-t)*(1.2 if f<0 else .9)),f,None))
            x=E[1]; T.append(('land',0,x,V.ground(E[1]),f,None))
    dash(X1); hold('idle',0,2)
    S=dict(a=[1,3,1,1,2,2,1],b=[1,3,1,1,1,4,1],c=[1,3,1,1,2,3,1])[k]
    for i,m in enumerate(S): hold('swing',i,m)
    hold('idle',0,2)
    for i,m in enumerate(S): hold('swing',i,m)
    hold('idle',0,3); hold('idle',1,2)
    hold('throw',0,1); hold('throw',1,3)
    # the flight: straight, out on the right, in on the left, same height, into the hand behind him
    q=frame(k,'throw',2)[4]; c=frame(k,'catch',0)[4]; hy=V.ground(X1)-GY; y0=hy+q[1]; y1=hy+c[1]; bx=X1-GX+q[0]+14; stop=X1-GX+c[0]-10; fl=[]; y=round((y0+y1)/2); turn=0
    while bx<CAMX+VW+22: fl.append((bx,y)); bx+=12
    bx-=VW+44
    while bx<stop: fl.append((bx,y)); bx+=12
    for j,b in enumerate(fl):
        left=len(fl)-j; p=('throw',2) if j<1 else ('throw',3) if j<4 else ('catch',0) if left<=3 else ('wait',(j//4)%2); T.append((*p,x,V.ground(int(x)),f,(b[0],b[1],j%8)))
    for i,m in enumerate((1,1,5,2)): hold('catch',i+0,m) if i else None
    hold('idle',0,4); hold('idle',1,3); hold('idle',2,4); f=-1; hold('idle',3,1); dash(X0); f=1
    print(k,'steps',len(T))
    j=0
    while len(T)<N: hold('idle',3-(j//4)%4,1); j+=1
    if len(T)>N: print(k,'timeline too long',len(T))
    return T[:N]
CACHE={}
def pic(k,n,i,fl):
    if (k,n,i,fl) not in CACHE: a=frame(k,n,i)[2]; CACHE[k,n,i,fl]=a if fl>0 else np.pad(a[:,::-1],((0,0),(1,0)),constant_values=255)[:,:FW]
    return CACHE[k,n,i,fl]
def draws(k,step):
    n,i,x,g,f,b=step; T=HERO[k].P.table(); x=int(round(x)); g=int(g); o=[(pic(k,n,i,f),T,x-GX,g-GY)]
    return o,[(SPIN[k][b[2]][2],T,round(b[0])-32,round(b[1])-32)] if b else []
SPIN={k:spin(k) for k in 'abc'}
def movie(k):
    return [V.scene(CAMX,CAMY,VW,VH,draws(k,s)[0],t=j*DT/1000,above=draws(k,s)[1]) for j,s in enumerate(timeline(k))]
def gif(fr,path,sc=SC,dt=DT):
    """each frame has its own colours; only pixels that changed are stored"""
    ims=[]; prev=None
    for a in fr:
        code=(a[...,0].astype(int)<<16)|(a[...,1].astype(int)<<8)|a[...,2]; ch=np.ones(code.shape,bool) if prev is None else code!=prev; u=np.unique(code[ch]); assert len(u)<256,len(u); ix=np.full(code.shape,len(u),np.uint8); ix[ch]=np.searchsorted(u,code[ch]); ix=np.kron(ix,np.ones((sc,sc),np.uint8))
        im=Image.fromarray(ix,'P'); pal=np.zeros((256,3),np.uint8); pal[:len(u)]=np.stack([u>>16,u>>8&255,u&255],1); im.putpalette(pal.tobytes()); im.info['transparency']=len(u); ims.append(im); prev=code
    ims[0].save(path,save_all=True,append_images=ims[1:],duration=dt,loop=0,disposal=1,optimize=False)
if __name__=='__main__':
    import os
    for k in sys.argv[1:]:
        fr=movie(k); p='../%s.gif'%k; gif(fr,p); print(p,len(fr),os.path.getsize(p)/1e6,'MB'); np.save('../../work/mv_%s.npy'%k,np.array(fr))

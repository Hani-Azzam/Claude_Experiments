import sys, view, sprites as SP, numpy as np
from PIL import Image
L=view.loadall()
def shot(x,y,vw,vh,fox,ms=0,**k): return view.rgbview(view.compose(L,x,y,vw,vh,SP.placer(ms/1000.,fox,**k)),x+vw/2,ms)
def camy(fy): return int(np.clip(fy-128,0,130))
def grid(items,path,sc=2,cols=2):
    ims=[np.kron(i,np.ones((sc,sc,1),np.uint8)) for i in items]; h=max(i.shape[0] for i in ims)+8; w=max(i.shape[1] for i in ims)+8; r=-(-len(ims)//cols); o=np.zeros((h*r,w*cols,3),np.uint8)
    for k,i in enumerate(ims): o[k//cols*h:k//cols*h+i.shape[0],k%cols*w:k%cols*w+i.shape[1]]=i
    Image.fromarray(o).save(path)
def land(fx,anim='run',fr=2,fy=None,**k): fy=fy or SP.Y_top(fx); cx=int(np.clip(fx-150,0,4800-400)); return shot(cx,78 if cx<1 else camy(fy),400,190,(anim,fx,fy,fr,False),**k)
def port(fx,anim='run',fr=2,fy=None,**k): fy=fy or SP.Y_top(fx); cx=int(np.clip(fx-66,0,4800-184)); return shot(cx,0,184,320,(anim,fx,fy,fr,False),**k)
if __name__=='__main__':
    m=sys.argv[1]; it=[(int(a.split(',')[0]),a.split(',')[1] if ',' in a else 'run',int(a.split(',')[2]) if a.count(',')>1 else None) for a in sys.argv[3:]]
    if m=='L': grid([land(a,b,2 if b=='run' else 0,c) for a,b,c in it],sys.argv[2],2,2)
    else: grid([port(a,b,2 if b=='run' else 0,c) for a,b,c in it],sys.argv[2],3,3)

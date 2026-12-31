import numpy as np, os
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def gif(frames,name,scale=6,ms=70):
    """frames: list of HxWx3 uint8. One shared exact palette, nearest-neighbour scale."""
    a=np.stack(frames); flat=a.reshape(-1,3)
    cols,inv=np.unique(flat,axis=0,return_inverse=True); assert len(cols)<=256,len(cols)
    inv=inv.reshape(a.shape[:3]).astype(np.uint8); ims=[]
    for f in inv:
        im=Image.fromarray(np.kron(f,np.ones((scale,scale),np.uint8)),'P'); im.putpalette(cols.tobytes()); ims.append(im)
    p=os.path.join(OUT,name); ims[0].save(p,save_all=True,append_images=ims[1:],duration=ms,loop=0,optimize=False,disposal=1)
    print(name,len(ims),'frames',a.shape[2],'x',a.shape[1],len(cols),'colours',os.path.getsize(p)//1024,'KB')
def sheet(frames,path,cols,scale=1,bg=None):
    h,w=frames[0].shape[:2]; r=-(-len(frames)//cols); c=frames[0].shape[2]
    s=np.zeros((h*r,w*cols,c),np.uint8)
    for i,f in enumerate(frames): s[i//cols*h:i//cols*h+h,i%cols*w:i%cols*w+w]=f
    Image.fromarray(s).resize((w*cols*scale,h*r*scale),0).save(path)

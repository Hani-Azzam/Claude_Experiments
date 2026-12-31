import os
from PIL import Image
import numpy as np
for f,s,o in (('1_fox_run',6,'fox'),('2_moonlit_falls',4,'falls'),('3_loot_chest',5,'chest'),('4_ice_dragon',4,'dragon')):
    g=Image.open(f'../{f}.gif'); n=g.n_frames; fr=[]; ms=[]
    for i in range(n): g.seek(i); ms.append(g.info['duration']); fr.append(np.array(g.convert('RGB'))[::s,::s])
    ims=[]
    for a in fr:
        c,inv=np.unique(a.reshape(-1,3),axis=0,return_inverse=True); im=Image.fromarray(inv.reshape(a.shape[:2]).astype(np.uint8),'P'); im.putpalette(c.astype(np.uint8).tobytes()); ims.append(im)
    ims[0].save(f'{o}.gif',save_all=True,append_images=ims[1:],duration=ms,loop=0,optimize=False)
    h=Image.open(f'{o}.gif'); assert h.n_frames==n,(h.n_frames,n); bad=0
    for i in range(n): h.seek(i); bad+=(np.array(h.convert('RGB'))!=fr[i]).any()
    print(o,h.size,n,'frames',sum(ms),'ms; frames differing from original:',bad,os.path.getsize(f'{o}.gif')//1024,'KB')

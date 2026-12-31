"""Takes the original picture apart (by running its own source in slices) so that the first screen is made of its very pixels."""
import re, os, sys, numpy as np
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','pixel-art','src')
def load():
    t=open(os.path.join(SRC,'p2_falls.py')).read(); sys.path.insert(0,SRC); g={'__name__':'orig','__file__':os.path.join(SRC,'p2_falls.py')}
    t=t[:t.index('# ---- animate')]
    def cut(marker,name,clear=True):
        nonlocal t; i=t.index(marker); t=t[:i]+f'{name}=im.copy()\n'+('im[:]=255\n' if clear else '')+t[i:]
    cut('# moon\n','P_SKY'); cut('# far ridges with pines','P_MOON'); cut('for x in range(W):\n    y=int(112-','P_PEAKS'); cut('# cliff: stretched','P_HILLS')
    cut('# shrine lantern','P_WORLD',False); cut('# little fox watching','P_LANT',False); cut('# foreground silhouettes with','P_FOX',False)
    t=t.replace('im[fgm]=SIL+1;','im[:]=255; im[fgm]=SIL+1;')
    exec(compile(t,'orig','exec'),g); g['P_FG']=g['im']; return g
if __name__=='__main__':
    g=load(); from PIL import Image
    import palette as PL; p=PL.turned(PL.base(),0); ims=[]
    for k in ('P_SKY','P_MOON','P_PEAKS','P_HILLS','P_WORLD','P_LANT','P_FOX','P_FG'): a=p[g[k]]; a[g[k]==255]=(120,40,120); ims.append(a)
    Image.fromarray(np.hstack(ims)).resize((144*8*2,512),0).save('../work/orig_parts.png')

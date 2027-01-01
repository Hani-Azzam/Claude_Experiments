"""The frames as indexed PNG: ../frames/<hero>/<move>_<n>.png (finished picture), and the same without (_body) and only the swoosh (_swoosh), plus frames.json."""
import os,json,shutil; from PIL import Image; from anim import *
import level as V
R='../frames'; shutil.rmtree(R,ignore_errors=True)
def save(a,P,p): i=Image.fromarray(a,'P'); i.putpalette(P.table().tobytes()); i.save(p,transparency=255,optimize=True)
for k in 'abc':
    os.makedirs(f'{R}/{k}'); P=HERO[k].P; J=dict(size=[FW,FH],anchor=[GX,GY],transparent=255,palette=['#%02x%02x%02x'%c for c in P.c],ramps=P.r,moves={},blade=dict(size=[64,64],centre=[32,32],ms=60,frames=8)); big=[]
    for n in ANIM[k]:
        J['moves'][n]=[]
        for i in range(len(ANIM[k][n])):
            b,w,f,ms,h=frame(k,n,i); save(f,P,f'{R}/{k}/{n}_{i}.png'); J['moves'][n].append(dict(ms=ms,hand=[round(float(v),1) for v in h],swoosh=bool((w!=255).any())))
            for m,s in (('L',b[:,0]),('R',b[:,-1]),('T',b[0]),):
                if (s!=255).any(): print('cut off at the edge:',k,n,i,m)
            if (w!=255).any(): save(b,P,f'{R}/{k}/{n}_{i}_body.png'); save(w,P,f'{R}/{k}/{n}_{i}_swoosh.png')
    for i,(s,w,f) in enumerate(spin(k)): save(f,P,f'{R}/{k}/blade_{i}.png'); save(s,P,f'{R}/{k}/blade_{i}_body.png'); save(w,P,f'{R}/{k}/blade_{i}_swoosh.png')
    json.dump(J,open(f'{R}/{k}/frames.json','w'),indent=1); c=pose(HERO[k],**dict(ANIM[k]['idle'][0][0],sword=None))[0]; y=np.nonzero(c!=255)[0]; print(k,'colours',len(P.c),'standing height without outline',y.max()-y.min()-1)
# contrast of skin and of the whole figure against what is right behind him (relative luminance ratio, as used for lettering)
def lum(a): a=a.astype(float)/255; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); return a@np.array([.2126,.7152,.0722])
for nm,x,y in (('dark cave',1840,None),('bright falls',3410,146),('forest',2770,166),('lake',4668,None)):
    for k in 'abc':
        a=frame(k,'idle',0)[2]; y0=(V.ground(x) if y is None else y)-GY; bg=V.scene(x-48,y0,96,64,[]); m=a!=255; ring=m.copy()
        for _ in range(3): ring=grow(ring)
        ring&=~m; ring[GY:]=False; P=HERO[k].P; s=(a>=P('skin',2))&(a<=P('skin',5)); L=np.median(lum(P.table()[a[s]])); B=np.median(lum(bg[ring])); r=(max(L,B)+.05)/(min(L,B)+.05); q=(B+.05)/(lum(np.array(P.c[0]))+.05); print(f'{nm:13s}{k} skin:background {r:4.1f}  background:outline {q:4.1f}')

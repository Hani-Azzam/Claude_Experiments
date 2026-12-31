import numpy as np, math, random, sys
from px import *
W,H=192,144; GY=131
S=np.load(os.path.join(OUT,'raw','sprite.npz'))['spr'].copy(); N=len(S)
# keep mouth reds near the mouth only (magenta key spill on the tail/wings otherwise)
r,g,b=(S[...,i].astype(int) for i in range(3)); red=(r>g+18)&(r>b-12)&(S[...,3]>0)&(r-b>-30)&(g<150); X=np.arange(W)[None,None]; far=red&((X>118)|(np.arange(H)[None,:,None]>84)); S[far]=[*rgb('#1b2447'),255]
B8=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16
Y,Xg=np.mgrid[:H,:W]; D=B8[Y%4,Xg%4]
RP=np.array([rgb(h) for h in ('#0d0a22','#15112f','#1f1a42','#2c2758','#3e3a72','#565694','#7a80b8','#a9b4dc')],np.uint8)
def cave():
    rnd=random.Random(12); v=1.2+1.9*np.exp(-(((Xg-58)/62)**2+((Y-70)/46)**2))
    for k,(n,l0,l1,wd,dv) in enumerate(((15,18,52,7,-.55),(11,10,34,9,-1.1))):    # stalactites in two depths
        for i in range(n):
            cx=(i+.5+rnd.uniform(-.35,.35))*W/n; ln=rnd.randint(l0,l1)*(1.25 if abs(cx-58)>50 else .7); w=rnd.uniform(.6,1.1)*wd
            for y in range(int(ln)):
                hw=w*(1-y/ln)**.8
                for x in range(int(cx-hw),int(cx+hw)+1):
                    if 0<=x<W: v[y,x]=(2.7 if k==0 else 1.9)+dv+(.9 if x<cx-hw*.35 else -.3 if x>cx+hw*.4 else .15)
    def crystal(cx,by,h,w,lean,base):
        for t in range(h):
            y=by-t; hw=w if t<h*.68 else w*(h-t)/(h*.32); c=cx+lean*t
            for x in range(int(round(c-hw)),int(round(c+hw))+1):
                if 0<=x<W and 0<=y<H: q=(x-c)/max(hw,.6); v[y,x]=base+(1.5 if q<-.25 else .5 if q<.3 else -.6)+(.8 if t>h*.68 and q<.2 else 0)
    for a in ((14,GY,34,4,-.18,2.9),(22,GY,46,5,.06,3.0),(30,GY,26,4,.3,2.7),(166,GY,40,5,.12,2.4),(176,GY,54,6,-.05,2.6),(186,GY,34,5,.2,2.5),(52,GY-2,14,2.5,-.2,2.6),(57,GY-2,20,3,.12,2.8)): crystal(*a)
    fl=Y>=GY-3+np.round(1.4*np.sin(Xg*.11)+np.sin(Xg*.37)*.8); dep=(Y-GY+3)
    v=np.where(fl,3.9-dep*.17+.5*np.sin(Xg*.21+Y*1.3)*np.sin(Y*.9+Xg*.05),v); top=fl&~np.roll(fl,1,0); v[top]=5.6
    for _ in range(16):
        x,y,l=rnd.randrange(W-14),rnd.randrange(GY+1,H-1),rnd.randint(4,12); v[y,x:x+l]+=1.3
    return v,fl
V,FL=cave(); rnd=random.Random(5)
SN=[(rnd.randrange(W),rnd.randrange(H),rnd.choice((1,1,2)),rnd.choice((0,1)),rnd.random()*6) for _ in range(34)]   # snow: whole wraps per loop
fr=[]
for f in range(N):
    s=S[f]; a=s[...,3]>0; beam=a&(Xg<76)&(s[...,2]>200)&(s[...,1]>150); pw=min(1,beam[:, :60].sum()/700)
    v=V.copy()
    if pw>.02:   # frost lights the cave
        ys=70; v+=pw*(1.5+.25*(f%2))*np.exp(-(((Y-ys)/36)**2))*np.clip(1.25-Xg/95,0,1); v+=pw*np.where(FL,.9*np.clip(1.2-Xg/100,0,1),0)
    im=RP[np.clip(np.floor(v+D*.8-.4),0,7).astype(int)].copy()
    for x in range(88,182):   # contact shadow
        e=1-abs(x-135)/47
        for y in range(GY-1,GY+4):
            if e>abs(y-GY-1)*.22 and D[y,x]<.35+e: im[y,x]=RP[1]
    ox=(1 if f%2 else -1) if pw>.5 and f<26 else 0
    q=np.roll(s,ox,1); 
    if ox>0: q[:,:ox]=s[:,:1]
    if ox<0: q[:,ox:]=s[:,-1:]
    m=q[...,3]>0; im[m]=q[m][:,:3]
    for x,y,vy,vx,ph in SN:
        yy=int(y+vy*H*f/N)%H; xx=int(x-vx*W*f/N-(0)+2*math.sin(ph+2*math.pi*f/N))%W
        im[yy,xx]=RP[7] if vy==2 else RP[6]
    fr.append(im)
gif(fr,'4_ice_dragon.gif',4,80)
sheet([x for x in S],os.path.join(OUT,'4_dragon_spritesheet.png'),8)
print('sheet',Image.open(os.path.join(OUT,'4_dragon_spritesheet.png')).size)
sheet([fr[i] for i in (0,12,20,30,41,45)],sys.argv[1],3,3)

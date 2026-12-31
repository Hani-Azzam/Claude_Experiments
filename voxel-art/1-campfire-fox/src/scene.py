"""Palette and the static diorama (everything except fox, flames, marshmallow and smoke)."""
import numpy as np, math
NX=NY=80; NZ=72; G=12          # G = first air layer above the moss
FIRE=(33,18); LOG_Y=44; FOX=(39,43)
_P=dict( # fox (from the pixel-art hero)
 orange='#ee7430',oshade='#d0592c',olight='#ffa04a',cream='#fff0d2',creamsh='#e8c5a0',brown='#5a2a3a',dbrown='#3b1c33',ink='#1b1230',white='#ffffff',
 teal='#35d0ba',dteal='#1b8f9b',pink='#e8697a',mouth='#7a2338',
 # ground
 moss1='#4a8c52',moss2='#3b7a54',moss3='#62a45a',moss4='#2f7050',soil1='#5a3a3c',soil2='#472c38',soil3='#6d4a42',pebble='#8d8296',pebble2='#6f6780',
 plinth='#2b2735',plinth2='#3b3546',path='#7a5a48',path2='#6a4c42',
 # wood, trees
 bark='#655a62',bark2='#4e4650',ring='#c99a66',ring2='#a87850',trunk='#4d3034',pine1='#2f8a63',pine2='#24735c',pine3='#1c5a52',pine4='#46a06a',
 # tent, pack, props
 tent1='#7d6bb0',tent2='#68589c',tenttrim='#b9a6e6',tentin='#2c2448',pole='#a87850',pack='#b5443c',pack2='#8c3038',strap='#e0b060',roll='#5f9ed0',roll2='#4a80b8',
 cap='#d8434a',capdot='#ffeede',stem='#f0dcc0',paper='#d9a066',paper2='#c08a55',flower='#ffd45e',petal='#c9a0f0',
 # marshmallow
 mm0='#fff6ea',mm1='#f8d79a',mm2='#dd9a4c',mm3='#9a5528',mm4='#3a2530',stick='#b9824a',stick2='#6b4228',charlog='#2e2028',ash='#8a8090',
 smoke1='#e6e0ee',smoke2='#c4bcd2',puff='#eef6ff',
 # emissive
 f_white='#fff0b8',f_yel='#ffb52a',f_org='#ff8418',f_red='#f2521b',f_dred='#c22d18',coal='#ff5a1c',ember='#ffb43a',f_pale='#fff3a8',f_blue='#4f8dff',
 # burnt crust
 char='#17131c',char2='#2d2531',goo='#cfa678',tcream='#ffe6b4')
_E=dict(f_white=5.5,f_yel=3.3,f_org=2.6,f_red=1.9,f_dred=1.2,coal=1.7,ember=3.6,f_pale=3.7,f_blue=2.2)
NAMES=['']+list(_P); ID={n:i for i,n in enumerate(NAMES)}
SRGB=np.array([[0,0,0]]+[[int(h[i:i+2],16) for i in (1,3,5)] for h in _P.values()],np.uint8)
_l=SRGB/255.; ALB=np.where(_l<=.04045,_l/12.92,((_l+.055)/1.055)**2.4)
EMV=np.zeros(len(NAMES)); 
for k,v in _E.items(): EMV[ID[k]]=v
EMIS=EMV>0
EMRGB=ALB*EMV[:,None]
ALB=np.where(EMIS[:,None],0,ALB)*.92

def hsh(*a):
    h=1469598103
    for v in a: h=((h^(int(v)+1013))*16777619)&0xffffffff
    h^=h>>15; h=(h*0x2c1b3c6d)&0xffffffff; h^=h>>12; h=(h*0x297a2d39)&0xffffffff; h^=h>>15
    return h/4294967296.
class Vol:
    """voxel canvas with a few hand-modelling brushes"""
    def __init__(s,v=None): s.v=np.zeros((NX,NY,NZ),np.uint8) if v is None else v
    def set(s,x,y,z,c,over=True):
        x,y,z=int(round(x)),int(round(y)),int(round(z))
        if 0<=x<NX and 0<=y<NY and 0<=z<NZ and (over or s.v[x,y,z]==0): s.v[x,y,z]=ID[c]
    def box(s,x0,x1,y0,y1,z0,z1,c): s.v[x0:x1+1,y0:y1+1,z0:z1+1]=ID[c]
    def region(s,c,r):
        lo=[max(0,int(math.floor(c[i]-r[i]-1))) for i in range(3)]; hi=[min((NX,NY,NZ)[i],int(math.ceil(c[i]+r[i]+2))) for i in range(3)]
        if any(h<=l for l,h in zip(lo,hi)): return None
        sl=tuple(slice(l,h) for l,h in zip(lo,hi)); return sl,np.mgrid[sl].astype(float)
    def ell(s,c,r,col,p=2.,cond=None):
        q=s.region(c,r)
        if q is None: return
        sl,(X,Y,Z)=q; m=(np.abs((X-c[0])/r[0])**p+np.abs((Y-c[1])/r[1])**p+np.abs((Z-c[2])/r[2])**p)<=1
        if cond is not None: m&=cond(X,Y,Z)
        s.v[sl][m]=ID[col] if isinstance(col,str) else col(X,Y,Z)[m]
    def cap(s,a,b,ra,rb,col):
        a=np.array(a,float);b=np.array(b,float); n=int(np.abs(b-a).max()*2)+1
        for i in range(n+1):
            u=i/n; r=ra+(rb-ra)*u; s.ell(a+(b-a)*u,(r,r,r),col)
    def line(s,a,b,col,over=True):
        a=np.array(a,float);b=np.array(b,float); n=int(round(np.abs(b-a).max())); 
        for i in range(n+1): s.set(*(a+(b-a)*i/max(n,1)),col,over)

def ground_h(x,y):
    h=.55*math.sin(x*.16+1)+.5*math.sin(y*.19+2.2)+.45*math.sin((x+y)*.11)
    d=math.hypot(x-FIRE[0],y-FIRE[1]); 
    if d<17 or (abs(y-LOG_Y)<9 and 18<x<68): h=0
    if h>.75: return 1
    return 0
def pine(V,x,y,h,r,seed,z0=G):
    V.cap((x,y,z0-1),(x,y,z0+h*.3),1.7,1.7,'trunk')
    nt=max(3,int(round(h/9))); zb=z0+int(h*.17); top=z0+h
    for t in range(nt):
        a=zb+(top-zb)*t/nt; R=r*(1-t/(nt+.35)); hh=(top-zb)/nt*1.75
        for k in range(int(hh)+1):
            z=int(a)+k; u=k/hh
            if t==nt-1 and u>.86: continue
            rr=R*(1-u)**.8 if t<nt-1 else max(R*(1-u*.98),.9)
            for i in range(-int(r)-2,int(r)+3):
                for j in range(-int(r)-2,int(r)+3):
                    # squarish octagon with a chunky, scalloped lower rim
                    d=max(max(abs(i),abs(j)),(abs(i)+abs(j))*.72)
                    rim=0
                    if k<=1: rim=(1 if (i+j+seed)%4<2 else -1)*(1 if k==0 else .4)
                    if d<=rr+rim*.8-.1:
                        o=d>rr-1.6
                        n=hsh(x+i,y+j,z//2,seed)
                        c='pine2' if n<.72 else 'pine1'
                        if k<=1: c='pine3' if (k==0 or n<.4) else 'pine2'
                        if o and k in(2,3) and n>.62: c='pine4'
                        V.set(x+i,y+j,z,c)
def mushroom(V,x,y,z,h,r):
    V.box(x,x+1,y,y+1,z,z+h-1,'stem')
    for k,rr in enumerate([r,r,r-1,r-2.2][:3 if r<3 else 4]):
        for i in range(-r-1,r+3):
            for j in range(-r-1,r+3):
                a,b=abs(i-.5),abs(j-.5)
                if max(a,b,(a+b)*.75)<=rr: V.set(x+i,y+j,z+h+k,'capdot' if hsh(i//2+7,j//2+9,k,x)>.80 else 'cap')
def build():
    V=Vol(); v=V.v
    # plinth + cut-away soil
    V.box(1,78,1,78,0,2,'plinth'); V.box(1,78,1,78,2,2,'plinth2'); 
    for x in range(2,78):
        for y in range(2,78):
            edge=min(x-2,77-x,y-2,77-y)
            g=ground_h(x,y)
            for z in range(3,G+g):
                n=hsh(x//3,y//3,z//2,5); w=math.sin(x*.3+y*.27)*.8
                c='soil2' if z<6+w else 'soil1'
                if n>.90: c='soil3'
                if n<.05 and z<10: c='pebble' if hsh(x//3,y//3,1)>.5 else 'pebble2'
                if z>=G+g-2-(1 if hsh((x+y)//2,3)>.5 else 0): c='moss4'
                if z>=G+g-1:
                    m=math.sin(x*.21+y*.13)+math.sin(y*.24-x*.09+2)+(hsh(x//2,y//2,2)-.5)*1.6
                    c='moss2' if m<.1 else 'moss1' if m<1.15 else 'moss3'
                v[x,y,z]=ID[c]
            # worn earth around the fire
            d=math.hypot(x-FIRE[0],(y-FIRE[1])*1.0)+ (hsh(x//2,y//2,8)-.5)*3
            if d<12.5: v[x,y,G-1]=ID['path' if hsh(x//2,y//2,4)>.35 else 'path2']
    # fire ring: chunky stones
    fx,fy=FIRE
    for i in range(10):
        a=i/10*2*math.pi+.2; x,y=fx+math.cos(a)*8.3,fy+math.sin(a)*8.3
        r=1.75+.55*hsh(i,2); V.ell((round(x),round(y),G+.3),(r+.45,r+.45,r+.2),'pebble' if i%3 else 'pebble2',p=3)
    V.ell((fx,fy,G-1),(6,6,1.1),'charlog'); 
    for i,(a,l) in enumerate([(.35,6.3),(1.45,5.8),(2.5,6.2),(3.6,6),(4.7,6.2),(5.6,5.8)]):  # teepee of logs
        V.cap((fx+math.cos(a)*l,fy+math.sin(a)*l,G+.4),(fx+math.cos(a)*1.2,fy+math.sin(a)*1.2,G+4.2),1.15,1.0,'charlog' if i%2 else 'bark2')
    for i in range(26):
        a=hsh(i,11)*6.28;r=hsh(i,12)*4.6; V.set(fx+math.cos(a)*r,fy+math.sin(a)*r,G,'coal')
    # sitting log (axis = x)
    for x in range(17,69):
        for j in range(-6,7):
            for k in range(-6,7):
                d=math.hypot(j,k*1.05)
                if d<=4.6:
                    c='bark' if hsh(x//5,j,k)>.33 else 'bark2'
                    if d<=3.4: c='ring' if int(d+.5)%2 else 'ring2'
                    if d>3.4 and k>=3 and hsh(x//3,j//2,3)>.74: c='moss1'
                    V.set(x,LOG_Y+j,G+3+k,c)
    V.cap((23,40,G+5),(21,36,G+8),1.3,1.1,'bark2')   # broken branch
    # trees
    pine(V,22,70,50,10,3); pine(V,46,71,47,10,2); pine(V,68,64,34,9,5); pine(V,8,25,27,7,1)   # placed so both ears stand against open sky
    # tent: ridge runs along y, door faces the fire
    tx,ty0,ty1,hw,hh=13,41,60,10,14
    for y in range(ty0,ty1+1):
        for x in range(tx-hw,tx+hw+1):
            u=abs(x-tx); top=hh-u*1.5
            z=int(math.floor(top))
            if z<0: continue
            for q in range(z+1):
                shell=q>=z-1 or y in(ty0+1,ty1)
                inner=q<z-1
                if y==ty0 and not(q>=z-1): continue
                if y==ty0+1 and u<=(hh-2-q)*.42: 
                    continue
                if shell:
                    c='tent2' if ((y-ty0)//4)%2 else 'tent1'
                    if y==ty0: c='tenttrim'
                    elif y<=ty0+1 and inner: c='tent2' if u>(hh-2-q)*.42+1.5 else 'tenttrim'
                    V.set(x,y,G+q,c)
                elif y==ty0+2 or y==ty1-1: V.set(x,y,G+q,'tentin') if y==ty1-1 else None
    for y in range(ty0+3,ty1-1): V.box(tx-6,tx+6,y,y,G,G,'tentin')
    V.box(tx-3,tx+3,ty0+3,ty0+8,G+1,G+2,'roll')      # bedroll peeking out
    V.box(tx-3,tx+3,ty0+3,ty0+3,G+1,G+1,'roll2')
    V.box(tx,tx,ty0-1,ty0-1,G+hh-1,G+hh+1,'pole'); V.box(tx,tx,ty1+1,ty1+1,G+hh-1,G+hh+1,'pole')
    # backpack leaning on the log, moonlit side
    bx,by=70,31
    V.ell((bx,by,G+5.5),(5.4,3.9,6.8),'pack',p=4); V.ell((bx,by-3.6,G+3.4),(3.6,1.6,2.9),'pack2',p=4)
    V.box(bx-5,bx+5,by-4,by+3,G+9,G+9,'pack2'); V.box(bx-3,bx-3,by-4,by-4,G+5,G+10,'strap'); V.box(bx+3,bx+3,by-4,by-4,G+5,G+10,'strap')
    for x in range(bx-6,bx+7): V.ell((x,by,G+13.6),(.6,2.5,2.5),'roll' if x%6 not in(2,) else 'strap')
    for s in(-6,6): V.ell((bx+s,by,G+13.6),(.6,1.4,1.4),'roll2')
    # paper bag of marshmallows by the fox's side
    x0,y0=52,34
    V.box(x0,x0+6,y0,y0+4,G,G+6,'paper'); V.box(x0+1,x0+5,y0+1,y0+3,G+5,G+6,'mm0'); 
    for i in range(7): 
        if i%2==0: V.set(x0+i,y0,G+7,'paper'); V.set(x0+i,y0+4,G+7,'paper')
    for j in range(5):
        if j%2==0: V.set(x0,y0+j,G+7,'paper'); V.set(x0+6,y0+j,G+7,'paper')
    V.box(x0+1,x0+2,y0+1,y0+2,G+7,G+7,'mm0'); V.box(x0+4,x0+5,y0+2,y0+3,G+7,G+7,'mm0')
    V.box(x0,x0+6,y0,y0+4,G+2,G+2,'paper2'); [V.set(x0+a,y0,G+b,'cap') for b,r in((6,(1,2,4,5)),(5,(1,2,3,4,5)),(4,(2,3,4)),(3,(3,))) for a in r]
    # props
    gz=lambda x,y:G+ground_h(x,y)
    mushroom(V,69,16,gz(69,16),4,4); mushroom(V,62,12,gz(62,12),2,2); mushroom(V,74,20,gz(74,20),2,2)
    mushroom(V,17,31,gz(17,31),3,3); mushroom(V,21,35,gz(21,35),1,1)
    mushroom(V,72,49,gz(72,49),3,3)
    V.ell((54,9,gz(54,9)),(3.6,2.9,2.6),'pebble2',p=3); V.ell((50,7,gz(50,7)),(1.8,1.6,1.4),'pebble',p=3)
    V.ell((7,8,gz(7,8)),(3.4,3,3),'pebble',p=3); V.ell((4,12,gz(4,12)),(1.7,1.7,1.4),'pebble2',p=3)
    # tufts and flowers
    for i in range(150):
        x,y=int(3+hsh(i,21)*74),int(3+hsh(i,22)*74); z=gz(x,y)
        if v[x,y,z] or math.hypot(x-fx,y-fy)<13 or (33<x<60 and 30<y<44): continue
        t=hsh(i,23)
        if t<.8:
            for q in range(1+int(hsh(i,24)*2.6)): V.set(x,y,z+q,'moss3' if q else 'moss1')
            if t<.35 and x<77 and not v[x+1,y,z]: V.set(x+1,y,z,'moss1')
        else:
            V.set(x,y,z,'moss1'); V.set(x,y,z+1,'flower' if t<.9 else 'petal')
    # nothing may float: drop stray specks that are not attached to the diorama
    from scipy.ndimage import label
    lb,n=label(v>0,np.ones((3,3,3))); sz=np.bincount(lb.ravel()); v[(sz[lb]<20)&(v>0)]=0
    return V

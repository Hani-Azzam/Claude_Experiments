"""looks.png: the three heroes side by side for a choice on a phone. Needs nothing but Pillow."""
import sys; from PIL import Image,ImageDraw,ImageFont; from anim import *; import level as V, glob
W=1080; BG=(13,20,38); INK=(236,232,214); DIM=(150,164,190)
def font(s,b=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),'/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'%('Bold' if b else 'Regular')):
        if glob.glob(p): return ImageFont.truetype(p,s)
    return ImageFont.load_default(s)
INFO=dict(a=('The lion-skin strongman','Wild and proud','Lion pelt as a cape, mane as a collar,\nred sash, broad bronze sword.\nTwo-handed strike, catches with a roar.',['skin 2 3 4','hair 1 2','mane 2 3','pelt 1 2 3','red 1 2','brz 1 2 3']),
 b=('The champion of the games','Cocky and elegant','Short curls, laurel wreath, white tunic\nwith a blue hem, long bright sword.\nRising cut, catches it with a wink.',['skin 2 3 4','hair 1 2 3','leaf 1 2','wht 1 2 3','blu 1 2','stl 1 2 3','gold 1']),
 c=('The old legend','Calm and unstoppable','Past sixty: white beard, scars, barrel\nbelly, crimson cloak, giant cleaver.\nOne hand is enough. Yawns while it flies.',['skin 2 3 4','wht 1 2 3','crm 1 2 3','brz 1 2 3','lea 1 2','iron 1 2 3']))
def rgba(a,P,s):
    t=np.dstack([P.table()[a],np.where(a==255,0,255).astype(np.uint8)]); return Image.fromarray(np.kron(t,np.ones((s,s,1),np.uint8)))
def box(a): y,x=np.nonzero(a!=255); return a[y.min():y.max()+1,x.min():x.max()+1]
def put(im,a,P,s,cx,base): i=rgba(a,P,s); im.paste(i,(int(cx-i.width//2),int(base-i.height)),i)
def panel(k):
    P=HERO[k].P; H=1562; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); n,mood,txt,pals=INFO[k]
    d.rectangle((0,0,W,92),fill=P.c[P({'a':'red','b':'blu','c':'crm'}[k],1)]); d.text((28,6),k.upper(),font=font(66),fill=(255,255,255)); d.text((112,22),n,font=font(42),fill=(255,255,255))
    # large, on the colours of the level's rock
    a=box(frame(k,'idle',0)[2]); d.rectangle((0,92,606,598),fill=(20,42,68)); d.rectangle((0,576,606,598),fill=(27,102,80)); put(im,a,P,11 if a.shape[1]<55 else 10,303,587)
    x=636; y=116; d.text((x,y),mood,font=font(31),fill=(255,214,128)); y+=54
    for l in txt.split('\n'): d.text((x,y),l,font=font(20.5,False),fill=INK); y+=31
    y+=18
    for i,p in enumerate(pals):
        r=p.split(); cx=x+(i%2)*214; cy=y+i//2*70
        for j,q in enumerate(r[1:]): d.rectangle((cx+j*62,cy,cx+j*62+59,cy+54),fill=P.c[P(r[0],int(q))])
    # key poses, 4x
    y=598; d.rectangle((0,y,W,y+524),fill=(17,29,52)); s=4
    def cell(pic,cx,base,label): put(im,pic,P,s,cx,base); d.text((cx,base+8),label,font=font(23),fill=DIM,anchor='ma')
    b=y+224; cell(box(frame(k,'run',1)[2]),165,b,'run'); cell(box(frame(k,'swing',1)[2]),480,b,'wind up'); cell(box(frame(k,'swing',3)[2]),850,b,'strike')
    b=y+480; cell(box(frame(k,'throw',1)[2]),165,b,'throw'); cell(box(spin(k)[1][2]),425,b,'blade flies'); cell(box(frame(k,'wait',0)[2]),630,b,'waits'); cell(box(frame(k,'catch',1)[2]),870,b,'catches it')
    # in the level, 5 screen dots for one pixel
    y=1122; f=V.scene(62,154,216,88,[pos(k,'run',5,150,V.ground(150)),pos(k,'swing',3,218)],t=.4); im.paste(Image.fromarray(np.kron(f,np.ones((5,5,1),np.uint8))),(0,y)); d.text((W-20,y+12),'in the level',font=font(24),fill=INK,anchor='ra',stroke_width=3,stroke_fill=(5,10,20))
    return im
def pos(k,n,i,x,y=None,f=1):
    a=frame(k,n,i)[2]; y=V.ground(x) if y is None else y; a=a if f>0 else a[:,::-1]; return (a,HERO[k].P.table(),x-GX,y-GY)
def places():
    """contrast check: cave, bright falls, forest, with the old fox as a measure"""
    s=4; o=[]
    for cx,cy,pts,t in ((1776,128,[(1800,212),(1826,None),(1866,None)],'dark cave'),(3382,62,[(3402,146),(3428,146),(3475,None)],'bright falls'),(2706,84,[(2726,166),(2770,166),(2812,166)],'forest'),(4600,166,[(4625,None),(4668,None),(4712,None)],'lake')):
        o.append(np.kron(V.scene(cx,cy,132,100,[pos(k,'idle',0,*p) for k,p in zip('abc',pts)],t=.3),np.ones((s,s,1),np.uint8)))
    return Image.fromarray(np.vstack([np.hstack(o[:2]),np.hstack(o[2:])]))
def lineup():
    """all three on one rock, at the size of the game"""
    im=Image.new('RGB',(W,640),BG); d=ImageDraw.Draw(im); d.text((W/2,14),'Who is the hero?',font=font(50),fill=INK,anchor='ma')
    X=(4630,4687,4750); f=V.scene(4590,172,180,90,[pos(k,'idle',0,x) for k,x in zip('abc',X)],t=.3); im.paste(Image.fromarray(np.kron(f,np.ones((6,6,1),np.uint8))),(0,88))
    for k,x in zip('ABC',X): d.text(((x-4590)*6+12,100),k,font=font(64),fill=(255,255,255),anchor='ma',stroke_width=5,stroke_fill=(5,10,20))
    return im
if __name__=='__main__':
    P=[panel(k) for k in 'abc']; L=lineup(); im=Image.new('RGB',(W,L.height+sum(p.height+16 for p in P)),BG); im.paste(L,(0,0)); y=L.height
    for k,p in zip('abc',P): im.paste(p,(0,y)); y+=p.height+16; p.save('../look-%s.png'%k,optimize=True)
    im.save('../looks.png',optimize=True); places().save('../places.png',optimize=True); print(im.size); L.save('../../work/lineup.png')

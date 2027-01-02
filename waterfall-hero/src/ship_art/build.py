"""python3 build.py  ->  assets/ship.png + ship.json (all that moves or breaks) and the layers assets/ship-*.png. All painted by the scripts of work/level2/round2/ship, in the colours of themes.py, LOOK V1.
Level place = ship x + 6710 and art row - 118 (the deck G = 362 lies at 244). The street end lies 6 px lower (250). Numbers in the pictures: place in the one table of kit.py, 255 = clear."""
import json, os, sys
from scene import *
import ship as SH
AS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/'); DY=118; LH=320
def save(name,im):
    a=np.where(im<0,255,im).astype(np.uint8); o=Image.fromarray(a,'P'); o.putpalette(P.tobytes()); o.save(AS+name+'.png',optimize=True); print(name,a.shape,os.path.getsize(AS+name+'.png')//1024,'KB')
def crop(im,y0,h): return im[y0:y0+h]
# ------------------------------------------------------------ whole layers
def sail_low():
    """the sail hangs lower in the game than in the drawing, or nobody would ever see the head of the beast: 352 x 166, the beast at two thirds"""
    k=.68; o=SH.octopus; big=Lay(TW,TH); src=o(); cx,cy=TW//2,84; H2=166; t=np.zeros((H2,TW),int); x=np.arange(TW); u=np.minimum(x,TW-1-x); c=np.full(TW,CLO)
    for a,b,r in((0,22,VER),(34,56,VER),(66,70,SAF),(70,74,VER)): c[(u>=a)&(u<b)]=r
    t[:]=c+6; t[:,(u==22)|(u==34)|(u==56)]-=1
    oy=62
    for y in range(H2):
        for xx in range(TW):
            sx,sy=cx+(xx-cx)/k,cy+(y-oy)/k; n={}
            for a in(-.35,.35):
                for b in(-.35,.35):
                    i,j=int(round(sx+a)),int(round(sy+b)); v=src[j,i] if 0<=i<TW and 0<=j<TH else -1; n[v]=n.get(v,0)+1
            v=max(n,key=lambda q:(n[q],q)); 
            if v>=0: t[y,xx]=v
    for s in(-1,1):                                # eyes by hand, they must be sharp
        ex,ey=cx+s*10,oy-6; O=Lay(TW,H2); O.im=t; disc(O,ex,ey,7.2,[BLU+2]); disc(O,ex,ey,5.8,[CLO+7,CLO+7,CLO+6]); disc(O,ex-s,ey,3,[GLD+6,GLD+5]); O.rect(ex-s,ey-3,2,6,BLU+0)
        for i in range(-8,9): O.rect(ex+i,ey-10+round((8-i*s)*.3),1,3,BLU+2)
    y0=H2-17; t[y0:,:]=VER+5; t[y0,:]=GLD+6; t[y0+1,:]=GLD+5
    for j in range(7): t[y0+4+j,np.nonzero(WV[j][x%10])[0]]=CLO+6
    t[H2-4:H2-1,:]=GLD+6; t[H2-2,:]=GLD+5; t[H2-1,:]=GLD+4; return t
def back():
    """behind the sail: far rail, deck, mast, yard, ropes, rolled sail of the bow"""
    S=SH.static(); Y=Lay(SW,H); SH.yard(Y); S2=Lay(SW,H); S2.im[DY+14-57:H]=Y.im[:H-(DY+14-57)]; S2.im[:DY]=-1; S.over(S2)
    for x0,x1,y in((244,92,G-62),(636,896,G-86)): SH.rope2(S,x0,DY+12,x1,y)
    S.rect(790,G-126,3,62,WOO+6); S.vl(790,G-126,62,WOO+7); disc(S,791,G-128,2.6,[GLD+7,GLD+5]); return S
def front():
    """over the sail: cargo that never moves, deck house, both curled posts, hull"""
    S=Lay(SW,H); amphora(S,552,G-1,2); amphora(S,568,G-1,2,GLD); S.rect(544,G-5,34,3,WOO+6); S.hl(544,G-5,34,WOO+7); S.hl(544,G-3,34,WOO+3); barrel(S,296,G-1); barrel(S,313,G-1,17,21,None,RED)
    SH.house(S); SH.chest(S,770,G-66); amphora(S,752,G-66,1,GLD); coil(S,212,G-26); amphora(S,128,G-27,1); amphora(S,140,G-27,1,GLD); stem(S); plumes(S)
    R=G-66; S.rect(658,R,152,4,HUL+1)           # the boards of the roof are a thing of their own
    S.rect(862,G-44,20,4,VER+5); S.hl(862,G-44,20,GLD+6); S.rect(864,G-40,3,10,WOO+5); S.rect(877,G-40,3,10,WOO+4)
    Q=SH.side(); S.over(Q); return S
def quay():
    """the end of the street: gate, quay and the stones under it, x 6488 to 6712. Everything lies 6 px lower than in the old drawing"""
    Q=Lay(W,H); quay2(Q); a=Lay(W,H); ashlar(a,0,G+15,366,H-G-15,LIM,4,13,30,31); m=(Q.im<0)&(a.im>=0); Q.im[m]=a.im[m]; A=Lay(W,H); facade(A,0); gate(A); A.im[G:]=Q.im[G:]; shade_street(A); bollard(A,332,G); bollard(A,354,G)
    for x,y in((289,G-18),(308,G)):
        pass
    props(A,0); return A.im[:,150:374]
# ------------------------------------------------------------ small things
SPR={}; CELLS=[]
def add(name,im,ax,ay,ms=100,loop=0):
    """im: one picture or a list, clear = -1; ax, ay: the anchor in it"""
    L=im if isinstance(im,list) else [im]; fr=[]
    for a in L:
        ys,xs=np.nonzero(a>=0); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; fr.append([a[y0:y1,x0:x1],int(ax-x0),int(ay-y0)])
    SPR[name]=dict(ax=0,ay=0,ms=ms,loop=loop,frames=fr)
def cut(f,x0,x1,y0,y1):
    S=Lay(SW,H); f(S); return S.im[y0:y1,x0:x1].copy()
def small():
    a=cut(lambda S:(crate2(S,484,G-1,28,26,0),crate2(S,512,G-1,30,26,1),SH.bust(S,534,G-27)),470,560,G-70,G); add('ship_cargo',a,484-470,69)
    a=cut(lambda S:crate2(S,494,G-27,32,24,2),470,560,G-70,G); add('ship_cargo2',a,494-470,69)
    def bars(S):
        for x in(588,605): barrel(S,x+1,G-1,17,21,None,VER if x==588 else None)
    a=cut(bars,560,640,G-70,G); add('ship_barrels',a,20,69)
    a=cut(lambda S:barrel(S,597,G-22),560,640,G-70,G); add('ship_barrels2',a,20,69)
    a=cut(SH.basket,400,480,G-90,G-40); add('ship_basket',a,440-400,90-78)
    def boards(S):
        R=G-66; S.rect(658,R,152,4,DEK+6); S.hl(658,R,152,DEK+7); S.hl(658,R+3,152,DEK+4)
        for x in range(664,808,13): S.px(x,R+1,DEK+5); S.px(x,R+2,DEK+4)
    a=cut(boards,650,820,G-70,G-60); add('ship_roof',a,8,4)
    h=cut(lambda S:SH.heapgate(S,384,0),370,440,G-80,G); h2_=cut(lambda S:SH.heapgate(S,384,1),370,440,G-80,G); add('ship_heap',[h,h2_],402-370,79)
    dark=lambda q:np.where(q>=0,np.where(q<N8,DIM2[np.maximum(q,0)],q),-1); add('ship_heap_back',[dark(h),dark(h2_)],402-370,79)
    n=Lay(SW,H); SH.net(n,0); s=round(2.4*SH.w_(0,1,.4)); add('ship_net',n.im[G-132:G-60,560:700].copy(),632+s-560,0)
    F=Lay(SW,H); SH.house(F); d=F.im[G-51:G-5,709:760].copy(); add('ship_door',d,735-709,45)
    o=d.copy(); hh,ww=o.shape
    for y in range(hh):                          # burst: dark hole with lamp light, splinters all round
        for x in range(ww):
            e=min(x-3,ww-4-x,y-2); z=3+2.6*h2(x//3,y//3,5)
            if e>=0: o[y,x]=(HUL+(0 if y<hh*.7 else 1)) if e>z or h2(x//3,y//4,6)>.72 else o[y,x]
    for y in range(20,40):
        for x in range(18,34):
            if h2(x,y,9)<.5-abs(x-26)*.05: o[y,x]=SAF+1
    add('ship_door_open',o,735-709,45)
    b=Lay(40,40); barrel(b,20,38); add('ship_barrel',b.im,20,38)
    # lamp on deck: a post with a golden lantern, dark and lit
    for nm,lit in(('ship_lamp',0),('ship_lamp_lit',1)):
        fr=[]
        for k in range(3 if lit else 1):
            L=Lay(30,50); L.rect(14,22,3,26,WOO+4); L.vl(14,22,26,WOO+6); L.rect(11,46,9,3,WOO+5); L.hl(11,46,9,WOO+7); L.rect(11,10,9,12,HUL+1); L.rect(12,11,7,10,(SAF+6) if lit else BLU+2); L.rect(10,8,11,3,GLD+5); L.hl(10,8,11,GLD+7); L.rect(10,21,11,2,GLD+4); L.hl(13,6,5,GLD+5); L.px(15,5,GLD+6)
            if lit: L.rect(13,12+k%2,5,8-k%2,SAF+7); L.rect(14,14-(k==2),3,6+(k==2),CLO+7)
            L.vl(15,11,10,GLD+4) if not lit else None; fr.append(L.im)
        add(nm,fr,15,49,140,1)
    # flags, eight steps of a wave; gulls
    T8=[i/8*SH.T for i in range(8)]
    def fl(n,h,c,c2=None,sp=3):
        o=[]
        for t in T8: L=Lay(n+10,h+16); SH.flag(L,2,7,n,h,c,t/3,c2,sp); o.append(L.im)
        return o
    add('ship_flag',fl(38,12,ULT,CLO),2,7,110,1); add('ship_flag_red',fl(52,14,VER),2,7,110,1)
    for i,c in enumerate((VER,CLO,ULT,SAF)):
        o=[]
        for q in(-1.4,-.5,.6,1.4,.6,-.5):
            L=Lay(18,18)
            for j in range(10):
                ww=8*(1-j/10.)/2
                for a in range(round(-ww),round(ww)+1): L.px(8+a+q*j/8,2+j,c+(6 if a<ww*.2 else 5)-(1 if j==0 else 0)+(1 if a<-ww*.5 else 0))
            o.append(L.im)
        add('ship_pen%d'%i,o,8,2,130,1)
    o=[]
    for k in range(8): L=Lay(24,16); gull(L,12,8,k/8*6.28,CLO+7); o.append(L.im)
    add('ship_gull',o,12,8,90,1)
    # what the thief pulls over and throws in the street
    def pile(k):
        L=Lay(60,50)
        if k=='stall': crate2(L,8,48,15,12,0); crate2(L,20,48,14,11,1); crate2(L,12,37,16,12,2); disc(L,31,35,4,[SAF+7,SAF+6,SAF+5,SAF+4]); disc(L,12,33,3.4,[VER+7,VER+6,VER+5,VER+4]); return L.im,21
        for i,x in enumerate((6,19,32)): amphora(L,x+6,48,1,(None,GLD,None)[i])
        L.rect(2,28,42,3,WOO+6); L.hl(2,28,42,WOO+7); L.hl(2,30,42,WOO+3); return L.im,22
    for k in('stall','shelf'): a,ax=pile(k); add('pile_'+k,a,ax,48)
    L=Lay(30,40); amphora(L,15,34,1,TER); j=L.im; ys,xs=np.nonzero(j>=0); cy,cx=(ys.min()+ys.max())//2,(xs.min()+xs.max())//2; q=j[cy-12:cy+13,cx-12:cx+13]; add('fly_jar',[q,q[::-1].T.copy(),q[::-1,::-1].copy(),q.T[::-1].copy()],12,12,70,1)
    o=[]
    for k in range(6):
        L=Lay(60,40); p=k/6*6.28
        for i in range(46):
            y=14+3.4*math.sin(i*.15+p)+abs(i-23)*.12; hh=10+2*math.sin(i*.27+p*2); g=math.cos(i*.15+p)
            for a in range(int(hh)): L.px(7+i,y+a,(VER if (i//7)%2==0 else CLO)+(6 if g>.3 else 5 if g>-.5 else 4)-(a>hh-2))
        o.append(L.im)
    add('fly_awning',o,30,20,90,1)
def sheet():
    fr=[(n,f) for n,s in SPR.items() for f in s['frames']]; fr.sort(key=lambda q:-q[1][0].shape[0]); WW=512; x=y=h=0
    for n,f in fr:
        a=f[0]
        if x+a.shape[1]>WW: x=0; y+=h+1; h=0
        f.append((x,y)); h=max(h,a.shape[0]); x+=a.shape[1]+1
    S=np.full((y+h,WW),-1)
    for n,f in fr: a=f[0]; X,Y=f[3]; S[Y:Y+a.shape[0],X:X+a.shape[1]]=a
    save('ship',S); J=dict(colours=[[int(v) for v in c] for c in P[:NWORLD]],names={k:[v,8 if v<N8 else len(HAZ[k])] for k,v in IDX.items()},sail=[0,0],
      sprites={n:dict(ax=0,ay=0,ms=s['ms'],loop=s['loop'],frames=[[f[3][0],f[3][1],f[0].shape[1],f[0].shape[0],f[1],f[2]] for f in s['frames']]) for n,s in SPR.items()})
    json.dump(J,open(AS+'ship.json','w'),separators=(',',':')); print(len(SPR),'things',len(fr),'pictures',NWORLD,'colours')
if __name__=='__main__':
    only=sys.argv[1:]
    if not only or 'small' in only: small(); sheet()
    if not only or 'layers' in only:
        save('ship-back',crop(back().im,DY,LH)); save('ship-front',crop(front().im,DY,LH)); save('ship-quay',crop(quay(),DY-6,LH)); save('ship-sail',sail_low())
        sk=sky(); farsea(sk); save('ship-sky',crop(sk.im,DY-20,LH+40)); s=shore(); a=s.im[DY+10:DY+230]; save('ship-shore',a)

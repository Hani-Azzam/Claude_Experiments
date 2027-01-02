from sea import *
SX=372                      # where the ship lies in the world: her x 0
QX=366                      # the end of the quay
ST={}
def bobf(t): return round(1.2*w_(t,1,.6))
def setup():
    if ST: return
    ST['sky']=sky(); farsea(ST['sky']); ST['shore']=shore(); ST['back']=static(); ST['goods']=goods(); ST['side']=side()
def shiplay(t):
    """the whole ship as one layer in her own coordinates, without people between"""
    setup(); S=Lay(SW,H); S.im[:]=ST['back'].im; dyn_back(S,t); steer(S,t); basket(S); dyn_top(S,t); S.over(ST['goods']); return S
def shipfront(t):
    S=Lay(SW,H); S.over(ST['side']); steer2(S,t); oars(S,t,True); return S
def steer2(S,t):
    m=ST['side'].im<0; A=Lay(SW,H); steer(A,t); k=(A.im>=0)&(SY>G-29); S.im[k]=A.im[k]
def shipall(t):
    S=shiplay(t); S.over(shipfront(t)); return S
def water(L,t,bob):
    """L: world layer. water over everything below the line, with her picture in it"""
    y0=WL-3; n=near(t,0,W,WL-18,H-WL+18); nn=np.full((H,W),-1); nn[WL-18:]=n
    hull=L.im.copy(); ph=2*math.pi*t/T; yy,xx=YY,XX; d=yy-WL; base=WL+1.3*np.sin(xx*.09+ph)+.8*np.sin(xx*.23-ph*2)
    sh=(xx>SX+66)&(xx<SX+834); ram_=(xx>SX+6)&(xx<=SX+66)
    wet=yy>=base
    L.im[wet]=nn[wet]
    # dark picture under the hull, broken at its rim; drops of her red and gold swim in it
    e=np.sin(yy*1.1+2*np.sin(xx*.05+ph)+xx*.02); edge=np.maximum(0,SX+78+d*.5-xx)*.9+np.maximum(0,xx-SX-824+d*.5)*.9; m=wet&(edge+d<44+e*8)&(d<60)&(xx>SX)&(xx<SX+SW); L.im[m]=SEA+np.maximum(0,(L.im[m]-SEA)-np.where(d[m]<26,2,1))
    v=h2v((xx+2*np.sin(ph+yy*.7))//5,yy,31); k=m&(d>2)&(d<34)&(v>.93)&(yy%2==0); L.im[k]=np.where(v[k]>.975,GLD+5,np.where(v[k]>.955,RED+5,HUL+4))
    # white line where wood meets water
    f=np.sin(xx*.35+ph+2*np.sin(xx*.11)); ln=np.abs(yy-base)<1; hit=ln&(sh|ram_)&(f>-.45); L.im[hit]=SEA+7; ln2=(np.abs(yy-base-2)<.6)&sh&(f<-.1); L.im[ln2]=SEA+6
    blades(L,t,SX,bob)
    for x0 in(SX+868,SX+884):
        for a in range(-9,16): 
            if math.sin(a*.9+ph)>-.5: L.px(x0+a+8,WL+4+bob+(a%3==0),SEA+7)
    for i in range(15):
        x=SX+oar_at(i,t)[2]+5; r=5+2*w_(t,1,i*.5)
        for a in np.arange(0,6.28,.2): 
            if math.sin(a*3+i+ph)>-.3: L.px(x+r*1.5*math.cos(a),WL+10+bob+r*.45*math.sin(a),SEA+6)
def caustics(L,t,bob):
    """light from the waves plays on her planks"""
    ph=2*math.pi*t/T; d=WL-YY; X=XX-SX; f=np.sin(X*.13+ph+d*.5)+np.sin(X*.071-ph+d*.33); m=(d>1)&(d<16)&(X>80)&(X<850)&(f>1.25)&(L.im>=HUL)&(L.im<HUL+8); L.im[m]=np.minimum(HUL+6,L.im[m]+2)
# ------------------------------------------------------------ the end of the street
def facade(S,t=0):
    """the last houses. Everything lies in violet shade, so that the gate shines"""
    x1=150; S.rect(0,0,x1,G-1,LIM+6)
    wall(S,0,120,x1,G,ROS,71)
    # upper floors run out of the picture
    for y in(G-150,G-62): 
        S.rect(0,y,x1+3,4,MAR+6); S.hl(0,y,x1+3,MAR+7); S.hl(0,y+3,x1+3,MAR+3)
    frieze(S,0,G-146,x1,11,8,2); tiles(S,-4,G-168,x1+10,17,None,13)
    S.rect(0,0,x1,G-169,LIM+6); wall(S,0,60,x1-8,G-169,LIM,33); 
    for x in(22,78): window(S,x,G-214,15,26); window(S,x,G-112,15,26)
    window(S,122,G-112,13,26)
    for x in(16,72):                             # boxes with flowers
        S.rect(x,G-84,27,5,TER+5); S.hl(x,G-84,27,TER+7)
        for i in range(27):
            for j in range(3+int(h2(i,x)*6)): S.px(x+i,G-84-j,(RED+6 if h2(i,j,5)>.72 else OLI+(5 if h2(i,j,3)>.5 else 4)))
    # the last shop: nets, jars, open door
    S.rect(18,G-50,44,50,WOO+1); S.rect(13,G-54,54,5,MAR+6); S.hl(13,G-54,54,MAR+7); S.hl(13,G-50,54,MAR+3); S.rect(13,G-49,5,49,MAR+5); S.rect(62,G-49,5,49,MAR+4)
    for x in(26,40,54): amphora(S,x,G,2)
    for x in(33,47): amphora(S,x,G-19,1)
    S.app(S.box(18,G-49,44,49),SHADE)
    S.rect(0,G-15,13,15,RED+5); S.hl(0,G-15,13,GLD+6); S.rect(67,G-15,x1-67,15,RED+5); S.hl(67,G-15,x1-67,GLD+6)
    door(S,92,G,24,40)
    hanglamp(S,40,G-49,t)
def gate(S):
    """the harbour gate: two giant columns and the beam over them; behind it only light"""
    a,b=186,262; top=G-150
    S.rect(146,top-4,136,9,MAR+6); S.hl(146,top-4,136,MAR+7); S.hl(146,top+4,136,MAR+3); frieze(S,146,top-20,136,16,4,6); S.hl(146,top-21,136,MAR+7); S.rect(142,top-29,146,8,MAR+6); S.hl(142,top-29,146,MAR+7); S.hl(142,top-22,146,MAR+3)
    for i in range(144,288,8): S.rect(i,top-26,3,3,RED+5)
    tiles(S,142,top-44,146,15,None,3)
    for c in(a,b): column(S,c,top+5,G,19)
    # two golden dolphins as roof signs
    for c in(280,216,152):                       # palm leaves stand on the roof
        for i in range(-10,11):
            for j in range(0,21):
                an=math.atan2(i,j-2+.01); d=math.hypot(i*1.15,j-2); R_=17.5+1.3*math.cos(an*9)
                if d<=R_ and j>=0: q=int((an+1.75)/3.5*9); k=GLD+(7 if i<-3 else 6 if i<4 else 5) if q%2==0 else RED+(6 if i<0 else 5); S.px(c+i,top-44-j,HUL+1 if d>R_-1 else BLU+5 if d<6 else k)
        S.rect(c-8,top-46,17,4,GLD+5); S.hl(c-8,top-46,17,GLD+7)
    for c,s in((224,0),): hanglamp(S,c,top+5,0)
    # ivy from the beam
    for x in range(150,284,1):
        if h2(x,1,9)>.55:
            n=int(6+h2(x,2,9)*26*(.5+.5*math.sin(x*.21)));
            for j in range(n): 
                if h2(x,j,4)>.25: S.px(x+round(math.sin(j*.5+x)*.9),top+4+j,GRN+(5 if h2(x,j,5)>.6 else 4 if j<n*.6 else 3))
def quay2(S):
    x1=QX
    ashlar(S,0,G+15,x1,WL-G+40,LIM,4,13,30,31); S.rect(0,G,x1,5,MAR+6); S.hl(0,G,x1,MAR+7); S.hl(0,G+1,x1,MAR+7); S.hl(0,G+4,x1,MAR+4); S.hl(0,G+3,x1,MAR+5)
    for i in range(9,x1,23): S.vl(i,G+1,4,MAR+4); S.vl(i+1,G+1,3,MAR+7)
    meander(S,0,G+5,x1,RED+5,GLD+6); wear(S,0,G+5,x1,9,37,.08); S.hl(0,G+14,x1,MAR+3); S.vl(x1-1,G+1,60,MAR+4); S.vl(x1-2,G+5,50,LIM+3)
    nn=noise(x1+4,60,5,4,41)
    for x in range(x1):
        for y in range(WL-7,WL+6):
            if nn[y-WL+8,x]*10+(y-WL)>3: S.px(x,y,GRN+(2 if nn[(y*3)%60,x]>.5 else 3))
    for x in(64,160,230,318):
        for a in range(0,13): an=a/12*6.28; S.px(x+4*math.cos(an),G+22+4*math.sin(an),GLD+(6 if an>3 else 3))
        S.rect(x-1,G+16,3,3,GLD+5)
def before():
    """the street until then: houses shoulder to shoulder, no sky, no sea"""
    if 'before' in ST: return ST['before']
    w=264; S=Lay(w,H); wall(S,0,60,w,G,LIM,91); wall(S,96,60,w-96,G,TER,92)
    for y,h in((G-150,0),(G-62,0)): S.rect(0,y,w,4,MAR+6); S.hl(0,y,w,MAR+7); S.hl(0,y+3,w,MAR+3)
    frieze(S,96,G-146,w-96,11,5,0); S.rect(92,60,6,G-60,MAR+5); S.vl(92,60,G-60,MAR+7); S.vl(97,60,G-60,MAR+3)
    for x in(20,58,116,164,212): window(S,x,G-112,15,27); window(S,x,G-214,15,26)
    door(S,30,G,26,42)
    for c in(128,172,216,256): column(S,c,G-58,G,11)
    S.rect(112,G-62,w-112,5,MAR+6); S.hl(112,G-62,w-112,MAR+7)
    awning(S,116,250,G-58,G-46,.3,BLU,CLO,0,9,7,4)
    for x in(136,150,190,204): amphora(S,x,G,2)
    S.rect(0,G,w,H-G,LIM+4); ashlar(S,0,G+15,w,H-G-15,LIM,4,13,30,33); S.rect(0,G,w,5,MAR+6); S.hl(0,G,w,MAR+7); S.hl(0,G+4,w,MAR+4); meander(S,0,G+5,w,RED+5,GLD+6); S.hl(0,G+14,w,MAR+3)
    S.app(S.im>=0,SHADE); S.app((YY[:,:w]<G)|(YY[:,:w]>G+14),DIM); S.im[:60]=LIM+0; ST['before']=S; return S
def shade_street(S):
    """everything up to the columns lies in the shade of the houses; the edge falls slantwise"""
    sl=(XX<150)|((YY<G-128)&(XX<300)); S.app(sl&(YY<G),SHADE)
    S.app((YY>=G)&(XX<232-(YY-G)*.9),SHADE); S.im[G,:232]=MAR+4; S.im[G+1,:231]=MAR+3
    S.app((XX<104-(YY-G)*.2)&(YY<G),DIM); S.app((XX<46)&(YY<G),DIM)
    c=(XX>=150)&(XX<232)&(YY>=G-128)&(YY<G); S.app(c&((YY-(G-128))<(232-XX)*1.9+0),SHADE)
def props(S,t):
    bollard(S,332,G); bollard(S,354,G); crate2(S,286,G,22,18,0); barrel(S,278,G,15,18) if 0 else None
    # baskets of fish
    for x,c in((308,BLU),(300,BLU)):
        if x==300: x=289; y=G-18
        else: y=G; 
        S.rect(x,y-6,15,6,WOO+5); S.hl(x,y-6,15,WOO+7)
        for i in range(0,15,2): S.px(x+i,y-3,WOO+3); S.px(x+i+1,y-5,WOO+3)
        for i in range(5): S.hl(x+1+i*3,y-8+(i%2),3,BLU+6); S.px(x+2+i*3,y-7+(i%2),CLO+6)
def plankway(S,t,bob):
    x0,y0,x1,y1=340,G,SX+128,G-27+bob; n=x1-x0
    for i in range(n+1):
        y=y0+(y1-y0)*i/n
        for j,c in enumerate((DEK+7,DEK+6,DEK+4,RED+5,RED+4,GLD+6,WOO+2)): S.px(x0+i,round(y)+j,c if not(j in(3,4) and i%10<3) else GLD+6)
        if i%10==5: S.px(x0+i,round(y)-1,DEK+7); S.px(x0+i+1,round(y)-1,DEK+4)
    for u in(0.16,.5,.86): x=x0+n*u; y=y0+(y1-y0)*u; S.rect(x,y-15,2,16,WOO+6); S.px(x,y-15,GLD+7)
    for a,b in((.16,.5),(.5,.86)): rope2(S,x0+n*a+1,y0+(y1-y0)*a-13,x0+n*b+1,y0+(y1-y0)*b-13,3,1,(CLO+6,CLO+3))
def plank_y(x,bob=0): return round(G+(-27+bob)*(x-340)/(SX+128-340.))
# ------------------------------------------------------------ one picture
def who(L,name,x,y): Q=PP.Cast(name); Q.put(L,round(x),round(y))
def hero(L,pose,i,x,y,t,vx=0,f=1,cape=True):
    """pose: run, idle, swing1 ... ; 110 px/s when he runs"""
    c=HR.Cape()
    for k in range(200): c.step(x-vx*(199-k)/120.,y,f,(lambda r:[r[0],r[1]])(HR.root(pose,i,x-vx*(199-k)/120.,y,f)),vx)
    HR.put(L,pose,i,x,y,c if cape else None)
def gulls(O,t,camx,y0):
    for i in range(9):
        a=2*math.pi*(t/T+i*.13); x=120+i*130-camx*.5+46*math.cos(a); y=G-150-(i*37)%90+12*math.sin(a)-y0
        if y>2: gull(O,x,y,t*2+i*.3,CLO+7 if i%2 else CLO+6)
def compose(t,camx,y0,vw,vh,ppl=None,street=True,farx=None):
    """ppl(layer,t,bob,stage): stage 0 behind the near side, 1 before everything"""
    setup(); bob=bobf(t); off=max(0,int(camx*.3)) if farx is None else farx
    O=Lay(vw,vh); O.im[:]=ST['sky'].im[y0:y0+vh,off//2+0:off//2+vw] if 0 else ST['sky'].im[y0:y0+vh,off:off+vw]; O.over(ST['shore'],-off,-y0); sparkle(O,t,off,vw,vh,y0); gulls(O,t,camx,y0)
    L=Lay(W,H); L.im[WL-18:]=near(t,0,W,WL-18,H-WL+18)
    S=shiplay(t); L.over(S,SX,bob)
    if ppl: ppl(L,t,bob,0)
    F=shipfront(t); L.over(F,SX,bob); caustics(L,t,bob); 
    rope(L,332,G-9,SX+92,G-24+bob,12); rope(L,354,G-9,SX+96,G-18+bob,8)
    if street:
        Q=Lay(W,H); quay2(Q); L.over(Q)
    water(L,t,bob)
    if street:
        # under the street there is only stone: the water begins behind the last house
        a=Lay(W,H); ashlar(a,0,G+15,190,H-G-15,LIM,4,13,30,31); e=190-np.clip(YY-WL-8,0,20)*.3+3*np.sin(YY*.5); m=(a.im>=0)&(XX<e); a.im[~m]=-1; a.app(m,SHADE); k=m&(YY>=WL-8); L.im[k]=a.im[k]; L.im[m&(XX>e-3)&(YY>WL-6)]=LIM+2
        if 'street' not in ST:
            A=Lay(W,H); facade(A,0); gate(A); A.im[G:]=Q.im[G:]; shade_street(A); ST['street']=A
        m=(ST['street'].im>=0)&(YY<WL-2); L.im[m]=ST['street'].im[m]; props(L,t); plankway(L,t,bob)
    if ppl: ppl(L,t,bob,1)
    motes(L,t,26,150,330,G-110,G-8,3)
    O.over(L,-camx,-y0)
    if camx<0: O.over(before(),-264-camx,-y0)
    return O
def up(im,k): return im.resize((im.width*k,im.height*k),0)
if __name__=='__main__':
    import sys
    A=compose(.2,SX-20,0,960,H-60); im=img(A); im.save('/tmp/claude-0/s/692945460171/scratchpad/whole.png'); up(im,2).save('/tmp/claude-0/s/692945460171/scratchpad/whole2.png')

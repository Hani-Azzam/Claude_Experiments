"""All small pictures: lantern, petal, moon stone, lily, log, splashes, creatures, the moon gate, plus the fox. Packed into one indexed atlas."""
import numpy as np, math, random, json
from paint import *
import fox as FX_, layout as Y, view
S={}       # name -> dict(frames=[array], ax, ay, ms, loop)
def reg(n,frames,ax,ay,ms=100,loop=True,**k): S[n]=dict(frames=frames,ax=ax,ay=ay,ms=ms,loop=loop,**k)
def cv(w,h): return np.full((h,w),255,np.uint8)
def art(a,m,w=None):
    R=a.strip('\n').split('\n'); w=w or max(map(len,R)); c=cv(w,len(R))
    for j,r in enumerate(R):
        for i,ch in enumerate(r):
            if ch in m: c[j,i]=m[ch]
    return c
def flip(a): return a[:,::-1]
def dith(x,y): return B8[y%8,x%8]
# ---- lantern (same stones as the original one; origin = world position of its foot)
def lantern(state):
    c=cv(40,44); X0,Y0=143-20,236-40; gx,gy=20,14
    def rect(x0,y0,x1,y1,k): c[y0:y1,x0:x1]=k
    if state>0:
        for r,t in ((15,.18),(10,.42),(6.5,.75)):
            r*=state
            for y in range(44):
                for x in range(40):
                    if math.hypot(x-gx-.5,y-gy-2)<r and dith(x+X0,y+Y0)<t: c[y,x]=LW+(x+y+X0+Y0)%6
    rect(gx-1,gy+8,gx+3,gy+20,ROCK+3); rect(gx-1,gy+8,gx,gy+20,ROCK+5); rect(gx+2,gy+8,gx+3,gy+20,ROCK+1); rect(gx-4,gy+19,gx+6,gy+22,ROCK+3); rect(gx-4,gy+19,gx+6,gy+20,ROCK+5)
    rect(gx-4,gy+6,gx+6,gy+8,ROCK+4); rect(gx-3,gy-1,gx+5,gy+6,ROCK+2)
    for y in range(gy,gy+6):
        for x in range(gx-2,gx+4): c[y,x]=LG+(x+y+X0+Y0)%6 if state>=1 else (LG+(x+y)%6 if abs(x-gx-.5)<3*state and gy+6-y<7*state else SIL+(1 if x<gx+1 else 0)) if state>0 else SIL+(2 if x==gx-2 else 1)
    rect(gx+1,gy,gx+2,gy+6,WOOD+1 if state>=1 else ROCK+1)
    for j,(a,b) in enumerate(((0,2),(-2,4),(-4,6),(-6,8))): rect(gx+a,gy-5+j,gx+b,gy-4+j,ROCK+(5 if j<3 else 3))
    c[gy-6,gx]=ROCK+6; c[gy-6,gx+1]=ROCK+5
    for x in (gx-3,gx-2,gx+3,gx+6): 
        if state<1: c[gy-2,x]=MOSS+2
    return c
reg('lantern_off',[lantern(0)],20,36); reg('lantern_ignite',[lantern(s) for s in (.25,.5,.8,1.15,1.05)],20,36,80,False); reg('lantern_on',[lantern(1)],20,36)
# ---- moon petal
PM=dict(a=PET,b=PET+1,c=PET+2,g=RF,h=CP,k=CR)
p1="""
.....
..ab.
.aabb
.aabc
aabbc
aabc.
.bcc.
..c..
"""
p2="""
.....
..a..
..ab.
.aabc
.aabc
.abc.
.bcc.
..c..
"""
p3="""
.....
..a..
..b..
..ab.
..ab.
..bc.
..c..
..c..
"""
def petal(i):
    a=[p1,p2,p3,p2,p1,p2,p3,p2][i]; q=art(a,PM,5); q=flip(q) if i in(3,4,5) else q; c=cv(15,15)
    for y in range(15):
        for x in range(15):
            d=math.hypot(x-7,y-7)
            if d<7 and dith(x,y)<.30*(1-d/7)+.03: c[y,x]=CP+(int(d)+i)%8
    m=q!=255; o=np.pad(m,1); e=nd.binary_dilation(o)&~o
    s=c[2:12,4:11]; s[e]=CR; s[1:-1,1:-1][m]=q[m]
    if i%4==1: c[3,3]=PET; 
    if i%4==3: c[10,11]=PET
    return c
reg('petal',[petal(i) for i in range(8)],7,7,110)
# ---- moon stones
def mstone(k,w=26):
    """k: 0 sleeping (only a dotted outline), .3 .6 rising, 1 awake; -1 -2 warning flicker"""
    h=14; c=cv(w+4,h); n=noise(w+4,h,5,4,9)
    for y in range(h):
        for x in range(w+4):
            u=(x-w/2-1.5)/(w/2); dep=10*max(0,1-abs(u)**2.6*.8)+(n[y,x]-.5)*3
            if abs(u)>1 or y<2+(1 if abs(u)>.88 else 0) or y-2>dep: continue
            edge=y<=2 or y-2>dep-1.1 or abs(u)>.92; d=dith(x,y)
            if k==0: 
                if edge and (x+y)%2==0: c[y,x]=CR if y>3 else CR+1
                elif d<.12: c[y,x]=CR
            else:
                q=2.75-(y-2)*.30-u*.8+(n[y,x]-.5)*1.6-(.35 if w>26 and u<-.3 else 0)
                if y<=2 or (y==3 and abs(u)>.88): v=MOON if k in(1,-1) else MOON+2
                elif y==3: v=CP+(x//3)%8 if k in (1,-1) else CR+1
                else: v=[CR,CR+1,CR+2,MOON+1][int(np.clip(math.floor(q+d*.8-.2-(1 if k==-2 else 0)),0,3))]
                if 0<k<1 and d>k: v=255
                if k==-2 and d>.72: v=255
                c[y,x]=v
    if k in (1,-1):
        for x in range(4,w,5): c[1,x+(x//5)%2]=CP+x%8 if x%2 else MOON+1
    return c
def halo(w=26):
    a=w//2+11; c=cv(2*a,34)
    for y in range(34):
        for x in range(2*a):
            d=math.hypot((x-a)/a,(y-15)/17)
            if d<1 and dith(x,y)<.26*(1-d): c[y,x]=CR+1 if d<.55 else CR
    return c
for w_ in sorted({s_['x1']-s_['x0'] for s_ in Y.stones}):      # one set for every width used in the level
    q,ax=('' if w_==26 else f'_{w_}'),w_//2+2
    reg('moonstone'+q,[mstone(1,w_)],ax,2); reg(f'moonstone{q}_off',[mstone(0,w_)],ax,2); reg(f'moonstone{q}_appear',[mstone(k,w_) for k in (.25,.5,.8,1)],ax,2,60,False); reg(f'moonstone{q}_warn',[mstone(k,w_) for k in (-1,-2)],ax,2,90); reg(f'moonstone{q}_halo',[halo(w_)],w_//2+11,13)
# ---- lily pads, log
LILY=Y.lilies[0]['x1']-Y.lilies[0]['x0']
def lilyf(sink,bob=0):
    w=LILY; hw=w/2; mid=int(hw)+4; c=cv(w+8,16)
    for y in range(-4,5):
        for x in range(-int(hw)-1,int(hw)+2):
            d=(x/(hw+.4))**2+(y/4.05)**2-(.10 if abs(x)>hw*.62 and y==-2 else 0); Y_=y+5+sink+bob; X_=x+mid
            if d<=1 and not (y>=0 and abs(x-8-y*1.6)<=.3+y*.45) and 0<=Y_<16:
                k=MOSS+(3 if d>.78 and y<0 else 2 if y<2 else 1)
                a=math.atan2((y-.3)*2.6,x-6)*5/math.pi+.35
                if abs(a-round(a))<.16 and .05<d<.86: k=MOSS+1
                elif d<.5 and y<0 and x<2 and dith(X_,Y_)<.3: k=MOSS+3
                if sink>=3 and dith(X_,Y_)>.55-sink*.05: continue
                if sink>=2 and y>0: k=PO+(x//2)%16
                c[Y_,X_]=k
    for x in range(-int(hw),int(hw)+1):
        Y_=int(5+bob+4.2*math.sqrt(max(0,1-(x/(hw+.6))**2)))+1
        if (x*5)%3 and Y_<16: c[Y_,x+mid]=PO+(8+x//2)%16 if sink<2 else MI+(x//2)%12
    if sink<4:
        for ox,oy,parts in ((-11,0,((-3,-1,2),(-2,-2,1),(-1,-3,0),(0,-4,0),(1,-3,0),(2,-2,1),(3,-1,2),(-2,-1,1),(-1,-2,0),(0,-3,1),(1,-2,0),(2,-1,1),(-1,-1,1),(0,-1,2),(1,-1,1),(0,-2,2))),(-3,1,((-1,-1,2),(0,-2,0),(1,-1,1),(0,-1,1)))):
            for dx,dy,k in parts:
                if 0<=6+oy+dy+sink+bob<16: c[6+oy+dy+sink+bob,mid+ox+dx]=PET+k
    return c
LX=LILY//2+4
reg('lily',[lilyf(0,0),lilyf(0,0),lilyf(0,1),lilyf(0,1)],LX,2,300); reg('lily_sink',[lilyf(1),lilyf(2),lilyf(3),lilyf(5)],LX,2,110,False)
def logf(b):
    w=Y.logs[0]['w']; c=cv(w+6,18); n=noise(w,10,7,1.3,5)
    for x in range(w):
        for y in range(9):
            r=4.4; u=(y-4)/4.6
            if abs(u)>1 or (x<2 and abs(u)>.6) or (x>w-3 and abs(u)>.7): continue
            v=2.3-u*1.9+(n[y,x]-.5)*2.2; c[2+y+b,3+x]=BARK+int(np.clip(math.floor(v+dith(x,y)*.7-.2),0,3))
        t=2+b+(1 if x<2 or x>w-3 else 0); c[t,3+x]=MOSS+(3 if x%4 else 2); c[t+1,3+x]=MOSS+(2 if n[1,x]>.4 else 1)
    for y in range(2,8):
        for x in range(-2,3):
            if (x/2.4)**2+((y-4.5)/3.6)**2<1: c[2+y+b,w-1+x+2]=WOOD+2 if (abs(x)+abs(y-4))%2 else FX+1
    for x in range(w+6):
        y=10+(1 if (x//3)%2 else 0)
        if 1<x<w+4: c[y:y+2,x]=[PO+(x//2+8)%16,MI+(x//2)%12][(x//2)%2]; c[y+2:,x]=255
    c[2+b-1,14]=MOSS+2; c[2+b-1,15]=MOSS+3; c[2+b-2,15]=MOSS+2; c[2+b-1,27]=PET+1; c[2+b-1,36]=MOSS+3; c[2+b-1,37]=MOSS+2; return c
reg('log',[logf(0),logf(0),logf(1),logf(1)],3,2,320,note='ax is the left edge of the log')
# ---- water, sparkles, dust, wind
def splash(i,big=True):
    w,h=(36,30) if big else (18,12); c=cv(w,h); r=random.Random(3 if big else 4); t=(i+.6)/6; k=22 if big else 9; V=h*1.55
    for _ in range(k):
        a=r.uniform(-1,1); v=r.uniform(.55,1.); x=w/2+a*w*.42*t*1.6; y=h-3-(V*v*t*(1-abs(a)*.4)-V*.95*t*t); s_=2 if t<.5 and big else 1
        for q in range(s_+1):
            X_,Y_=int(x),int(y+q)
            if 0<=X_<w and 0<=Y_<h-1: c[Y_,X_]=MI+r.randrange(12)
    hw=int(w*.5*min(1,.35+t))
    for x in range(-hw,hw):
        if dith(x+40,i)<1-t*.8: c[h-2,w//2+x]=MI+(abs(x)//2+i)%12
        if t>.25 and abs(x)>hw*.5 and dith(x+40,i+1)<1-t: c[h-1,w//2+x]=PO+(abs(x)//2)%16
    return c
reg('splash',[splash(i) for i in range(6)],18,28,70,False); reg('splash_small',[splash(i,False) for i in range(5)],9,10,60,False)
def ring_(i):
    c=cv(32,9); a=4+i*3.6
    for k in range(120):
        t=k/120*2*math.pi; x,y=int(round(16+a*math.cos(t))),int(round(4+a*.24*math.sin(t)))
        if 0<=x<32 and 0<=y<9 and dith(x,y+i)<1-i*.2: c[y,x]=MI+k//10
    return c
reg('ripple',[ring_(i) for i in range(4)],16,4,110,False)
def spark(i,n=17,col=(PET,PET+1,CR+2)):
    c=cv(n,n); m=n//2; r=[1,3,5,7,8][i]
    for a in range(8):
        t=a*math.pi/4+i*.12; L=r*(1 if a%2==0 else .7)
        for q in range(max(0,int(L)-[1,2,2,1,0][i]),int(L)+1):
            x,y=int(round(m+q*math.cos(t))),int(round(m+q*math.sin(t))); c[y,x]=col[min(2,(i+a%2)//2)]
    if i<2: c[m-1:m+2,m]=PET; c[m,m-1:m+2]=PET
    return c
reg('sparkle',[spark(i) for i in range(5)],8,8,60,False); reg('sparkle_gold',[spark(i,17,(LG,LG+2,WOOD+3)) for i in range(5)],8,8,70,False)
def dust(i):
    c=cv(26,9); r=random.Random(5)
    for s_ in (-1,1):
        for k in range(5):
            x=13+s_*(4+k*1.2+i*2.2); y=7-r.random()*2.5-i*.7; q=1.6-i*.35
            for yy in range(9):
                for xx in range(26):
                    if math.hypot(xx-x,yy-y)<q and dith(xx,yy)<.95-i*.22: c[yy,xx]=ROCK+(5 if i<2 else 4)
    return c
reg('dust',[dust(i) for i in range(4)],13,8,60,False)
LF=("..g\n.gG\nG..","...\ngGG\n...","g..\nGg.\n..G",".G.\n.g.\n.G.")
reg('leaf',[art(a,dict(g=MOSS+3,G=MOSS+2)) for a in LF],1,1,110); reg('blossom_leaf',[art(a,dict(g=PET,G=PET+2)) for a in LF],1,1,120)
def gust(i):
    c=cv(9,30)
    for y in range(30):
        t=(y+i*7.5)%30; x=4+3.2*math.sin(t*.21); e=min(y,29-y)/9
        if dith(y*3,i)<min(.95,e) and y>1: c[y,int(round(x))]=ROCK+(6 if y%5<2 else 5)
    return c
reg('updraft',[gust(i) for i in range(4)],4,29,70,note='scatter 3-5 of these in an updraft, moving up 100 px/s, with leaves')
# ---- creatures
OM=dict(k=SIL+1,b=BARK+2,B=BARK+3,w=FOX+3,y=LG,d=BARK+1,o=WOOD+3)
OWL=("""
.k.....k.
kBk.k.kBk
kBBBBBBBk
kwywBwywk
kwkwowkwk
kBwwowwBk
kBbwwwbBk
kBbbwbbBk
kbdbwbdbk
kbdbbbdbk
.kbdbdbk.
..kokok..
...kkk...
""",)
owl=art(OWL[0],OM); shut=owl.copy(); shut[3,1:8]=[OM[c] for c in 'BBBBBBB']; shut[4,1:8]=[OM[c] for c in 'wkkokkw']; look=owl.copy(); look[4,2]=OM['w']; look[4,1]=OM['k']; look[4,6]=OM['w']; look[4,5]=OM['k']
reg('owl',[owl,owl,owl,shut,owl,look,look,owl],4,11,420)
FM=dict(k=FOX,g=MOSS+2,G=MOSS+1,h=MOSS+3,w=FOX+3,e=LG)
fr1="""
......kk...
.....kewk..
..kkkkhggk.
.khhgggggk.
khggGgwwwk.
kgGkGggwk..
kGGgkgkgk..
.kkkkkkkkk.
"""
fr2=fr1.replace("kgGkGggwk..","kgGkGgwwwk.").replace("khggGgwwwk.","khggGgwwwwk")
fr3="""
........kk..
.......kewk.
.....kkhggk.
...kkhggwwk.
..khggGwwk..
.kgGGkkkgk..
kgkkk...kgk.
kk.......kk.
"""
reg('frog',[art(fr1,FM,12),art(fr1,FM,12),art(fr2,FM,12),art(fr1,FM,12)],5,7,380); reg('frog_jump',[art(fr3,FM,12)],5,7,100)
MM=dict(w=PET,p=PET+1,c=CR+2,k=SIL+2)
MM=dict(w=WOOD+5,p=FX+1,d=WOOD+1,k=BARK+1)
reg('moth',[art("w.....w\npw...wp\n.pwkwp.\n..pkp..\n...k...",MM,7),art(".......\nww...ww\nppwkwpp\n..dkd..\n...k...",MM,7),art(".......\n...k...\n.wwkww.\nwppkppw\np..k..p",MM,7),art(".......\nww...ww\nppwkwpp\n..dkd..\n...k...",MM,7)],3,2,90)
FI=dict(k=FOX,s=CR+2,b=ROCK+5,w=PET,o=FOX+1)
fa="""
...kkkk...
.kksssskk.
kbkbbsswkk
kbbbbbwwko
.kkbbbbkk.
...kkkk...
"""
def fishf(i):
    a=art(fa,FI,10); 
    if i==0: return np.rot90(a,1)[:, :]
    if i==2: return np.rot90(a,-1)
    return a
reg('fish',[fishf(0),fishf(1),fishf(2)],5,5,160,False,note='leaps out of the water: frame 0 rising, 1 at the top, 2 falling')
reg('firefly',[art(".a.\naba\n.a.",dict(a=FF+23,b=FF)),art("...\n.b.\n...",dict(b=FF)),art("...\n.c.\n...",dict(c=FF+23)),art("...\n.c.\n...",dict(c=FF+22)),art("...\n.b.\n...",dict(b=FF))],1,1,200)
# ---- the moon gate: a ring of stone at the lake; eight lights wake, then moonlight fills the ring
def gate(k):
    w,h=84,82; c=cv(w,h); cx,cy=41.5,40; R,r=33,22; n=noise(w,h,5,5,41)
    for y in range(h):
        for x in range(w):
            d=math.hypot(x-cx,y-cy); a=math.atan2(y-cy,x-cx); t=dith(x,y)
            if d<r and y<71:
                f=max(0,min(1,(k-.35)/.65))
                if f>0:
                    q=f*1.25-(1-d/r)*0-(d/r)*(1-f)*1.0
                    if t<q: c[y,x]=(MOON if d<r*(.25+.45*f) and t<.4+f*.6 else RF+int(d*.55)%16 if t<.75 else MI+int(d*.5)%12) if f<1 else (MOON if d<r*.5 or (d<r*.72 and t<.55) else MOON+1 if d<r*.8 else RF+int(d*.5)%16 if t<.5 else MI+int(d*.5)%12)
            if r<=d<=R and y<74:
                seg=(a/(2*math.pi)*18)%1; v=2.7-(x-cx)/R*1.25-(y-cy)/R*1.35+(n[y,x]-.5)*1.6
                if seg<.07 or d>R-.9: v-=1.8
                if d<r+1.4: v+=(1.4 if (x-cx)+(y-cy)>0 else -.8)
                if abs(d-(r+R)/2)<.6: v-=.9
                c[y,x]=ROCK+int(np.clip(math.floor(v+t*.55-.25),0,6))
    for x in range(int(cx-R),int(cx+R)+1):       # moss on the crown
        y=cy-math.sqrt(max(0,R*R-(x-cx)**2)); 
        if abs(x-cx)<23:
            g=2+int(n[5,x]*3)
            for q in range(g): c[int(round(y))+q,x]=MOSS+(3 if q==0 else 2 if q==1 else 1)
            if (x*7)%11<3:
                for q in range(2+(x*5)%7): c[int(round(y))+g+q,x]=MOSS+(1 if q%3 else 2)
    for i,(x0,x1,y0) in enumerate(((14,70,71),(8,76,74),(2,82,77))):     # steps
        for y in range(y0,y0+(3 if i<2 else 5)):
            for x in range(x0,x1): c[y,x]=ROCK+int(np.clip((4.6 if y==y0 else 2.6)-(x-x0)/(x1-x0)*1.6+(n[y,x]-.5)*1.4-(1.5 if (x+i*5)%13==0 and y>y0 else 0),0,6))
        for x in range(x0,x1):
            if n[3+i,x]>.62: c[y0,x]=MOSS+2
    for i in range(8):       # eight small lamps
        a=-math.pi/2+(i-3.5)*math.pi*2/9.2; x,y=int(round(cx+27.5*math.cos(a))),int(round(cy+27.5*math.sin(a))); on=k*3>=(i+1)/8 if k<.35 else True
        for dx,dy in ((0,0),(1,0),(0,1),(1,1),(-1,0),(2,0),(-1,1),(2,1),(0,-1),(1,-1),(0,2),(1,2)): c[y+dy,x+dx]=(LG+(dx+dy+i)%6 if on else SIL+2) if 0<=dx<=1 and 0<=dy<=1 else (LG+3 if on and k>.3 else WOOD+3 if on else ROCK+1)
    return c
KG=[0]+[.042*i for i in range(1,9)]+[.45,.6,.75,.9,1]
reg('gate_closed',[gate(0)],41,79); reg('gate_opening',[gate(k) for k in KG],41,79,110,False); reg('gate_open',[gate(1)],41,79)
def rays(i):
    c=cv(140,140)
    for y in range(140):
        for x in range(140):
            d=math.hypot(x-70,y-70); a=math.atan2(y-70,x-70)
            if 34<d<69 and y<107:
                q=.5+.5*math.sin(a*12+i*math.pi/2*1.0); 
                if dith(x,y)<q*.5*(1-(d-34)/35): c[y,x]=MOON+1 if d<48 else CR+2
    return c
reg('gate_rays',[rays(i) for i in range(4)],70,109,140,note='draw behind the gate while it opens and after')
# ---- the moon on the lake: draw only over water pixels (indices 0-5, 56-71, 160-171) of the world below y 227
def reflect(r):
    h=93; w=int(r*2.9)|1; c=cv(w,h); n=noise(w,h,9,1.4,61)
    for y in range(h):
        t=y/h; hw=r*(.95-.35*math.sin(min(1,t*1.6)*math.pi)*.6+.45*t); 
        for x in range(w):
            u=abs(x-w//2)/hw
            if u>1: continue
            q=(1-u**1.7)*(1.05-.45*t); q*=1.25 if y%2==0 or t<.12 else .35+.4*(n[y,x]>.5)
            if dith(x,y)*.55+n[y,x]*.45<q*.72: c[y,x]=(MOON if n[y,x]<.33 else MOON+1) if u<.55-.2*t and dith(x,y)<.75 and y%2==0 else RF+int(y*.9+n[y,x]*7)%16
    return c
for r_ in (32,40,48): reg(f'moonpath_{r_}',[reflect(r_)],int(r_*2.9)//2,0)
# ---- fox
for k,a in FX_.A.items(): reg('fox_'+k,a['frames'],FX_.GX,FX_.GY,a['ms'],a['loop'])
# =====================================================================================================================
def stamp(f,a,x,y,only=None):
    h,w=a.shape; H_,W_=f.shape; x0,y0=max(0,-x),max(0,-y); x1,y1=min(w,W_-x),min(h,H_-y)
    if x1<=x0 or y1<=y0: return
    s=a[y0:y1,x0:x1]; d=f[y+y0:y+y1,x+x0:x+x1]; m=s!=255
    if only is not None: m&=only(d)
    d[m]=s[m]
def put(f,n,x,y,i=0,fl=False,only=None):
    s=S[n]; a=s['frames'][i%len(s['frames'])]; ax=s['ax']
    if fl: a=a[:,::-1]; ax=a.shape[1]-1-ax
    stamp(f,a,int(x)-ax,int(y)-s['ay'],only)
def water(d): return (d<6)|((d>=PO)&(d<PO+16))|((d>=TW)&(d<TW+12))
def placer(t=0.,fox=None,lit=True,gate_=True,moonpath=True):
    def go(f,cx,cy):
        vh,vw=f.shape; T=int(t*1000)
        if moonpath and cx+vw>4060:
            r,mx,my=view.moonpos(cx+vw/2,vw,vh)
            if r>=30:
                a=S[f'moonpath_{32 if r<36 else 40 if r<44 else 48}']; b=np.full((vh,vw),False); y0=227-cy; b[max(0,y0):]=True; x0=max(0,4060-cx); q=a['frames'][0]; tmp=np.full((vh,vw),255,np.uint8); stamp(tmp,q,int(round(mx))-a['ax'],y0); m=(tmp!=255)&water(f)&b; m[:,:x0]=False; f[m]=tmp[m]
        if gate_: 
            put(f,'gate_rays',Y.goal['x']-cx,Y.goal['y']+2-cy,T//140) if gate_=='open' else None
            put(f,'gate_open' if gate_=='open' else 'gate_closed',Y.goal['x']-cx,Y.goal['y']+2-cy)
        for l in Y.lanterns: put(f,'lantern_on' if lit or l['lit'] else 'lantern_off',l['x']-cx,Y_top(l['x'])-cy)
        for s in Y.stones:
            on=s['phase'] is None or ((t/s['period']+s['phase'])%1)*s['period']<s['on']; w_=s['x1']-s['x0']; n='moonstone'+('' if w_==26 else f'_{w_}')
            xm=(s['x0']+s['x1'])//2-cx
            if on: put(f,n+'_halo',xm,s['y']-cy,only=lambda d:(d<WF)|(d>=MID)); put(f,n,xm,s['y']-cy)
            else: put(f,n+'_off',xm,s['y']-cy)
        for s in Y.lilies: put(f,'lily',(s['x0']+s['x1'])//2-cx,s['y']-cy,T//300)
        for s in Y.logs: put(f,'log',s['xa']+(s['xb']-s['xa'])*(.5-.5*math.cos(2*math.pi*(t/s['period']+s['phase'])))-cx,s['y']-cy,T//320)
        for i,p in enumerate(Y.petals): put(f,'petal',p['x']-cx,p['y']-cy+round(1.4*math.sin(t*2.6+i)),T//110+i)
        for i,a in enumerate(Y.ambient):
            if a['kind']=='moth': put(f,'moth',a['x']-cx+a['r']*math.cos(t*1.7+i),a['y']-cy+a['r']*.5*math.sin(t*3.1+i),T//90)
            elif a['kind']=='fish': continue
            else: put(f,a['kind'],a['x']-cx,(Y_top(a['x']) if a['kind']=='frog' else a['y'])-cy+(1 if a['kind']=='frog' else 0),T//420)
        for i,a in enumerate(Y.fireflies):
            k=(t*.35+i*.37)%1; put(f,'firefly',a['x']-cx+a['r']*math.cos(t*.5+i*2.1),a['y']-cy+a['r']*.6*math.sin(t*.8+i*1.3),0 if k<.5 else 2 if k<.62 or k>.9 else 3)
        for w_ in Y.wind:
            if w_['kind']=='updraft':
                for k in range(5):
                    yy=w_['y1']-((t*100+k*61)%(w_['y1']-w_['y0'])); xx=w_['x0']+6+(k*17)%(w_['x1']-w_['x0']-10); put(f,'updraft',xx-cx,yy-cy,T//70+k)
                    put(f,'leaf',xx-cx+6*math.sin(yy*.07),yy-cy-9,T//110+k) if k%2 else None
        if fox: put(f,'fox_'+fox[0],fox[1]-cx,fox[2]-cy,fox[3],fox[4])
    return go
_T=None
def Y_top(x):
    global _T
    if _T is None:
        _T=np.full(Y.W,Y.H)
        for s in Y.solids:
            if isinstance(s['bottom'],list): continue
            for i,t in enumerate(s['top']): _T[s['x0']+i]=min(_T[s['x0']+i],t)
    return int(_T[x])
def pack(width=512):
    items=[(n,i,a) for n,s in S.items() for i,a in enumerate(s['frames'])]; items.sort(key=lambda q:-q[2].shape[0]); x=y=rowh=0; pos={}
    for n,i,a in items:
        h,w=a.shape
        if x+w>width: x=0; y+=rowh+1; rowh=0
        pos[n,i]=(x,y,w,h); x+=w+1; rowh=max(rowh,h)
    A_=np.full((y+rowh,width),255,np.uint8)
    for n,i,a in items: x,y_,w,h=pos[n,i]; A_[y_:y_+h,x:x+w]=a
    return A_,{n:dict(ax=s['ax'],ay=s['ay'],ms=s['ms'],loop=s['loop'],**({'note':s['note']} if 'note' in s else {}),frames=[list(pos[n,i]) for i in range(len(s['frames']))]) for n,s in S.items()}
if __name__=='__main__':
    a,j=pack(); save(a,view.A+'/sprites.png'); json.dump(j,open(view.A+'/sprites.json','w'),indent=0); P=turned(base(),0)[a]; P[a==255]=(24,40,66); from PIL import Image; q=Image.fromarray(P); q.resize((q.width*2,q.height*2),0).save('../work/atlas.png'); print(a.shape)

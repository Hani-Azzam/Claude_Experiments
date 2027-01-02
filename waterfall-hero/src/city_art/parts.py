"""Pieces of the near world, as in the chosen pictures: walls, doors, columns, stalls, shelves, trees. Every function paints into a Lay at x, y; G is the line of the street there."""
from backs import *
G=252
T=4.0
w_=lambda t,n=1,p=0: math.sin(2*math.pi*n*t/T+p)
def amphora(L,x,y,s=1,mat=None,seed=0,band=True):
    """y: foot. s 0 small, 1 normal, 2 tall"""
    mat=TER if mat is None else mat; prof={0:[2,2,2,3,4,4,4,4,3,3,2,2],1:[2,2,2,2,3,5,6,6,6,6,6,5,5,4,4,3,3,2,2],2:[3,3,2,2,2,3,5,7,7,8,8,8,8,8,7,7,6,6,5,5,4,4,3,3,2,2]}[s]; h=len(prof)
    for j,r in enumerate(prof):
        for i in range(-r,r):
            u=(i+r)/(2*r-1); l=5 if u<.12 else 7 if u<.3 else 6 if u<.5 else 5 if u<.72 else 4 if u<.88 else 3
            L.px(x+i,y-h+j,mat+l)
    L.hl(x-prof[0]-1,y-h,prof[0]*2+2,mat+6); L.hl(x-prof[0]-1,y-h,2,mat+7)
    if s:
        n={1:5,2:7}[s]; rr=prof[n+1]; JR,JY=(RED,GLD) if band=='old' else (ro('jar_r',RED),ro('jar_y',GLD))
        for j in range(1,n): L.px(x-4-(j>1),y-h+j,mat+6); L.px(x+3+(j>1),y-h+j,mat+4)
        L.px(x-3,y-h+1,mat+6);L.px(x+2,y-h+1,mat+4)
        if band:
            for j,c in((n+2,JR+5),(n+3,JY+6),(n+4,JY+6),(n+5,JR+5)):
                rr=prof[j]
                for i in range(-rr,rr): 
                    u=(i+rr)/(2*rr-1); q=c if u<.6 else c-1 if u<.85 else c-2
                    if c==JY+6 and (x+i+(j&1))%3==0: q=JR+4
                    L.px(x+i,y-h+j,q)
def flowers(L,x,y,w,h,seed,t,hang=True):
    """green that hangs down, with blossoms in it"""
    if 'flower' not in ROLE: return
    c=ro('flower',RED); n=noise(w+2,h+2,3,3,seed)
    for i in range(w):
        l=int(h*(.45+.55*h2(i//2,1,seed))*(1-.5*abs(i-w/2)/(w/2)))
        for j in range(l): 
            if n[j,i]>.06: L.px(x+i+(round(.6*w_(t,1,j*.2)) if j>h*.5 else 0),y+j,OLI+(6 if n[j,i]>.66 else 5 if n[j,i]>.45 else 3))
    for q in range(w*h//19):
        a=int(h2(q,2,seed)*(w-1)); b=int(h2(q,3,seed)**1.2*h*.62); L.rect(x+a,y+b,2,2,c+5); L.px(x+a,y+b,c+7 if q%2 else c+6)
def pole(L,x,y0,y1,w=3,mat=None):
    mat=WOO if mat is None else mat
    for i in range(w): L.vl(x+i,y0,y1-y0,mat+(6 if i==0 else 5 if i<w-1 else 3))
    for y in range(y0+7,y1,11): L.px(x+1,y,mat+4)
def olive(L,x,y,t,blobs,seed=0,trunk=True,sc=1):
    if trunk:
        pts=[(x+4,y+1),(x+3,y-14),(x+7,y-26),(x+3,y-38),(x-4,y-52),(x-2,y-66),(x+2,y-92)]
        for i in range(len(pts)-1):
            (ax,ay),(bx,by)=pts[i],pts[i+1]
            for j in range(int(ay-by)+1):
                u=j/(ay-by); cx=ax+(bx-ax)*u; w=max(3,9-(y-(ay-j))*.085+(4*math.exp(-(y-(ay-j))/3.)) ); 
                for k in range(int(-w/2),int(w/2)+1):
                    q=(k+w/2)/w; tw=math.sin(q*9+(ay-j)*.28+math.sin((ay-j)*.11)*2); l=6 if q<.2 else 5 if q<.45 else 4 if q<.72 else 3
                    if tw>.55: l-=1
                    elif tw<-.8: l=min(7,l+1)
                    if h2(cx+k,(ay-j)//2,seed)>.9: l-=1
                    L.px(round(cx+k),round(ay-j),LIM+[0,0,0,1,2,3,5,6][l] if k>-w/2+1.2 else LIM+5)
        for a,b in(((x+4,y-40),(x+22,y-74)),((x+6,y-30),(x+38,y-76)),((x-3,y-60),(x-16,y-82))): L.line(*a,*b,LIM+2,3); L.line(a[0]-1,a[1],b[0]-1,b[1],LIM+4,1)
    lx,ly=-.55,-.83
    for bi,(bx,by,rx,ry) in enumerate(blobs):
        sx=round(.9*w_(t,1,bi*1.3)); nn=noise(int(rx*2+8),int(ry*2+8),4,3,seed+bi)
        for j in range(nn.shape[0]-1):
            for i in range(nn.shape[1]-1):
                dx,dy=(i-rx-3)/rx,(j-ry-3)/ry; d=dx*dx+dy*dy
                if d+(nn[j,i]-.5)*.9<1:
                    l=.52+.52*(dx*lx+dy*ly)+(nn[j,i]-.5)*.5; X,Y=round(bx+i-rx-3)+sx,round(by+j-ry-3)
                    L.px(X,Y,OLI+(1 if l<.22 else 2 if l<.36 else 3 if l<.48 else 4 if l<.62 else 5))
        rr=np.random.RandomState(seed*3+bi)
        for q in range(int(rx*ry*.42)):
            a=rr.rand()*6.28; d=rr.rand()**.6*1.06; X=bx+rx*d*math.cos(a)+sx; Y=by+ry*d*math.sin(a); l=.5+.5*(math.cos(a)*lx+math.sin(a)*ly)*d+rr.rand()*.25-.1; c=OLI+(7 if l>.98 else 6 if l>.78 else 5 if l>.58 else 4 if l>.42 else 2)
            k=rr.randint(0,3); fl=w_(t,2,rr.rand()*6.28)>.6
            if k==0: L.px(X,Y,c); L.px(X+1,Y-(1 if fl else 0),c); L.px(X+2,Y-1,c)
            elif k==1: L.px(X,Y,c); L.px(X+1,Y+(1 if fl else 0),c); 
            else: L.px(X,Y,c); L.px(X-1,Y+1,c); L.px(X-2,Y+(2 if fl else 1),c)
def window(L,x,y,w,h,shut=True,mat=None):
    L.rect(x-1,y-2,w+2,2,MAR+6); L.hl(x-1,y-2,w+2,MAR+7); L.rect(x,y,w,h,MAR+0); L.vl(x+w-1,y,h,MAR+1); L.rect(x-1,y+h,w+2,2,MAR+6); L.hl(x-1,y+h+1,w+2,MAR+4)
    if shut:
        for sx in(x-6,x+w+1):
            S=ro('shutter',BLU); L.rect(sx,y,5,h,S+5); L.vl(sx,y,h,S+6); L.vl(sx+4,y,h,S+4)
            for j in range(y+2,y+h,3): L.hl(sx+1,j,3,S+4)
def door(L,x,y,w,h):
    L.rect(x-3,y-h-4,w+6,4,MAR+6); L.hl(x-3,y-h-4,w+6,MAR+7); L.hl(x-3,y-h-1,w+6,MAR+4); L.rect(x-2,y-h,2,h,MAR+6); L.rect(x+w,y-h,2,h,MAR+4)
    L.rect(x,y-h,w,h,WOO+5); 
    for i in range(0,w,4): L.vl(x+i,y-h,h,WOO+3)
    for yy in(y-h+4,y-h//2,y-5): 
        L.hl(x,yy,w,WOO+4)
        for i in range(2,w,4): L.px(x+i,yy,GLD+6)
    L.hl(x,y-h,w,WOO+2); L.hl(x,y-h+1,w,WOO+3)
def wall(L,x,y0,w,y1,mat,seed,dado=18):
    L.rect(x,y0,w,y1-y0,mat+6); nn=noise(w,y1-y0,16,10,seed); n2=noise(w,y1-y0,4,3,seed+1)
    v=nn*.7+n2*.3
    for j in range(y1-y0):
        for i in range(w):
            c=mat+6
            if v[j,i]>.70: c=mat+7
            elif v[j,i]<.28: c=mat+5
            L.px(x+i,y0+j,c)
    # where the plaster has gone: stones
    for j in range(y1-y0):
        for i in range(w):
            if nn[j,i]<.17 and n2[j,i]<.75:
                b=((j%5)==4) or ((i+(j//5)*5)%10==0); L.px(x+i,y0+j,LIM+(4 if b else 5))
def coin(L,x,y,ph):
    k=int(ph*8)%4; C=ro('coin',GLD)
    if k==0: L.rect(x-1,y-1,3,3,C+6); L.px(x-1,y-1,C+7); L.px(x+1,y+1,C+4); L.px(x,y,C+7)
    elif k==2: L.vl(x,y-1,3,C+7)
    else: L.rect(x,y-1,2,3,C+6); L.px(x,y-1,C+7)
def brazier(L,x,y,t):
    """a bronze lamp on three feet: here he comes back to life"""
    for a,b in((-5,-6),(5,6),(0,0)): L.line(x+a*.6,y-20,x+b,y,BRO+(6 if a<0 else 5 if a==0 else 4)); 
    L.hl(x-4,y-9,9,BRO+5); L.rect(x-6,y-24,13,3,BRO+5); L.hl(x-7,y-25,15,BRO+7); L.rect(x-4,y-21,9,2,BRO+4)
    flame(L,x,y-25,t)
def flame(L,x,y,t,s=1):
    for j in range(11):
        u=j/11; w=(3.6*(1-u)**.8)*(.8+.2*w_(t,3,j)); o=1.5*u*w_(t,2,j*.5)
        for i in range(-4,5):
            d=abs(i-o)
            if d<=w: L.px(x+i,y-1-j,FIR+(3 if d<w*.35 and u<.55 else 2 if d<w*.7 else 1 if u<.8 else 0))
def hanglamp(L,x,y,t,ph=0):
    """a small bronze lamp on a chain; its light lies on the painted wall behind it"""
    m=((XX-x)**2+((YY-y-9)*1.1)**2<(13+.8*w_(t,3,ph))**2); L.app(m&(L.im>=0)&(L.im<N8)&((L.im&7)<4)&(((XX-x)**2+(YY-y-9)**2<64)|(BAY<.5)),UP1)
    s=round(.8*w_(t,1,ph))
    for j in range(8): L.px(x+(s if j>4 else 0),y+j,BRO+(5 if j%2 else 3))
    if 'glow' in ROLE: g=((XX-x)**2+(YY-y-10)**2<(7.5+.6*w_(t,3,ph))**2*(.25+.95*BAY))&(L.im>=RED)&(L.im<RED+8); L.im[g]=EMB+np.minimum(3,(L.im[g]&7)+1)
    L.hl(x-3+s,y+10,7,BRO+6); L.hl(x-2+s,y+11,5,BRO+4); L.px(x-3+s,y+10,BRO+7)
    f=w_(t,4,ph)>0; L.vl(x+s,y+7,3,FIR+3); L.px(x+s+(1 if f else -1),y+8,FIR+2); L.px(x+s+(0 if f else 1),y+6,FIR+1); L.px(x+s+(1 if f else -1),y+9,FIR+1)
def slab(L,x0,x1,y,band='key',seed=0):
    """a roof one can run on: pale edge, painted band. always the same sign, as in the street"""
    w=x1-x0; L.rect(x0,y,w,5,MAR+6); L.hl(x0,y,w,MAR+7); L.hl(x0,y+1,w,MAR+7); L.hl(x0,y+3,w,MAR+5); L.hl(x0,y+4,w,MAR+4)
    for i in range(x0+9,x1,23): L.vl(i,y+1,4,MAR+4)
    if band=='key': meander(L,x0,y+5,w)
    elif band=='blue': meander(L,x0,y+5,w,BLU+5,CLO+6)
    else: meander(L,x0,y+5,w,GRN+5,CLO+6)
    wear(L,x0,y+5,w,9,seed+4,.08); L.hl(x0,y+14,w,MAR+3); L.vl(x0,y,14,MAR+7); L.vl(x1-1,y+1,14,MAR+4)
def bay_(L,x0,x1,y0,seed=0):
    """an open workshop: dark and quiet inside, a beam above, round posts of painted wood"""
    L.rect(x0,y0,x1-x0,G-y0,WOO+1)
    for y in range(y0+9,G,9):
        for x in range(x0,x1):
            if (y*3+x)%23 and h2(x//6,y,seed)>.25: L.px(x,y,WOO+0)
    L.rect(x0-3,y0-4,x1-x0+6,5,WOO+5); L.hl(x0-3,y0-4,x1-x0+6,WOO+7); L.hl(x0-3,y0,x1-x0+6,WOO+3)
def post(L,x,y0,c=None):
    c=RED if c is None else c
    g=ro('post_g',GLD); b=ro('post_b',BLU); c=ro('post_r',RED) if c==RED else b if c==BLU else c
    for i,l in enumerate((6,7,6,5,4,3)): L.vl(x+i,y0+5,G-y0-5,c+l)
    L.rect(x-2,y0,10,3,MAR+6); L.hl(x-2,y0,10,MAR+7); L.rect(x-1,y0+3,8,2,g+5); L.rect(x-1,G-10,8,7,BLU+5); L.vl(x+6,G-10,7,BLU+3); L.hl(x-1,G-11,8,g+6); L.rect(x-2,G-3,10,3,MAR+5); L.hl(x-2,G-3,10,MAR+6)
def kiln(L,x,t):
    """the potter's oven: a beehive of brick, fire in its mouth. x: middle"""
    for y in range(G-54,G):
        for xx in range(x-30,x+31):
            v=(G-y)/54.; r=27*(1-max(0,v-.28)**2*1.85)**.5 if v>.28 else 27+ (2 if v<.08 else 0)
            if v>.9: r=min(r,8)
            u=(xx-x)/r
            if abs(u)<=1:
                row=(G-y)//6; br=((G-y)%6==0) or ((xx+row%2*6+int(u*3))%12==0); l=6 if u<-.55 else 5 if u<.05 else 4 if u<.6 else 3
                l-=1 if br else 0; l+=1 if h2((xx+row%2*6)//12,row,5)>.82 and not br else 0; L.px(xx,y,TER+max(0,min(7,l)))
    for dx,y in((-22,G-17),(22,G-17)): pass
    L.rect(x-27,G-19,54,3,MAR+5); L.hl(x-27,G-19,54,MAR+6); 
    for i in range(x-26,x+26,6): L.rect(i,G-18,2,1,BLU+4)
    for y in range(G-26,G):          # the mouth
        for xx in range(x-12,x+13):
            d=math.hypot((xx-x)/11.5,min(0,(y-G+14))/12.)
            if d<=1: L.px(xx,y,MAR+5 if d>.84 else RED+0)
    for q in range(3): fire(L,x-5+q*5,G-1,t,[11,16,10][q],[3.2,4.4,3.0][q],q)
    for i in range(-7,8,3): L.line(x+i,G-1,x+i+2,G-3,WOO+3)
def fire(L,x,y,t,h,w0,ph):
    for j in range(h):
        u=j/h; w=w0*(1-u)**.7*(.85+.2*w_(t,3,j+ph*2)); o=1.8*u*w_(t,2,j*.45+ph*2)
        for i in range(-6,7):
            d=abs(i-o)
            if d<=w: L.px(x+i,y-j,FIR+(3 if d<w*.4 and u<.45 else 2 if d<w*.75 and u<.7 else 1 if u<.85 else 0))
def rack(L,x,y,w,rows,seed):
    """shelves of finished pots"""
    for r,(yy,kind) in enumerate(rows):
        i=x+5; q=0
        while i<x+w-4:
            k=h2(i,yy,seed); m=[TER,TER,BLU,GLD,CLO][int(k*5)]
            if kind=='jar': amphora(L,i,yy,0,m); i+=9
            elif kind=='tall': amphora(L,i,yy,1,m if m!=CLO else TER); i+=14
            else:
                for j,(a,b) in enumerate(((-4,8),(-4,8),(-3,6),(-1,2),(-2,4))): L.hl(i+a,yy-5+j,b,m+[7,5,5,4,4][j]); L.px(i+a+b-1,yy-5+j,m+3)
                i+=11
        L.rect(x,yy,w,2,WOO+5); L.hl(x,yy,w,WOO+6); L.hl(x,yy+2,w,WOO+0)
def pithos(L,x,y,h=34,mat=None,rope=True):
    """a storing jar as big as a man"""
    mat=TER if mat is None else mat
    for j in range(h):
        v=j/h; r=(6.5 if v<.10 else 5.5 if v<.15 else 5.5+7.5*math.sin(min(1,(v-.15)/.34)*math.pi/2) if v<.49 else 13*(1-((v-.49)/.51)**2*.55))
        for i in range(-int(r),int(r)):
            u=(i+r)/(2*r); l=5 if u<.1 else 7 if u<.24 else 6 if u<.5 else 5 if u<.72 else 4 if u<.9 else 3
            if v<.06: l=min(7,l+1)
            if rope and j in(int(h*.36),int(h*.36)+1,int(h*.66),int(h*.66)+1): q=GLD+[5,6,5,4][(x+i+j)%4]-(1 if u>.7 else 0); L.px(x+i,y-h+j,q); continue
            if rope and j==int(h*.66)+2: l=max(3,l-1)
            L.px(x+i,y-h+j,mat+l)
    L.hl(x-5,y-h+1,10,MAR+0)
def pigeons(L,x,y,t):
    """the pigeon house: a white tower full of holes"""
    w=26; h=34; wall(L,x,y-h,w,y,MAR,88); L.vl(x,y-h,h,MAR+7); L.vl(x+w-1,y-h,h,MAR+4); L.vl(x+w-2,y-h,h,MAR+5)
    L.rect(x-2,y-h,w+4,3,MAR+6); L.hl(x-2,y-h,w+4,MAR+7); L.hl(x-1,y-h+3,w+2,MAR+4); L.hl(x,y-13,w,RED+5); L.hl(x,y-12,w,RED+4)
    tiles(L,x-2,y-h-9,w+4,9,None,7,False)
    for j in range(2):
        for i in range(3):
            a,b=x+4+i*7,y-h+7+j*8; L.rect(a,b,4,5,MAR+0); L.px(a,b,MAR+3); L.px(a+3,b,MAR+3); L.hl(a-1,b+5,6,MAR+4)
    def bird(a,b,fl=1,c=CLO,peck=0):
        for dx,dy,l in((0,0,6),(1,0,6),(2,0,5),(3,0,5),(4,-1,4),(0,-1,7),(1,-1,6),(2,-1,6),(3,-1,5),(-1,-2+peck*2,7),(0,-2+peck,6),(-2,-2+peck*2,GLD+5-c),(1,1,TER+4-c)): L.px(a+dx*fl,b+dy,c+l)
    bird(x+6,y-h-12,1); bird(x+17,y-h-12,-1,BLU); bird(x+12,y-h+11,1)
    return bird
def pipe(L,x,y):
    L.rect(x-1,y-11,8,11,TER+(5 if LIGHT!='B3' else 3)); L.vl(x-1,y-11,11,TER+(6 if LIGHT!='B3' else 3)); L.vl(x+6,y-11,11,TER+(4 if LIGHT!='B3' else 5)); L.rect(x-2,y-13,10,3,MAR+(6 if LIGHT!='B3' else 3)); L.hl(x-2,y-13,10,MAR+7)
def plant(L,x,y):
    """a pot with an oleander: green and rose"""
    L.rect(x,y-8,12,8,BLU+5); L.hl(x-1,y-9,14,BLU+6); L.vl(x+11,y-8,8,BLU+4); L.hl(x,y-5,12,CLO+6)
    for i in range(46):
        a=h2(i,1,3)*6.28; r=h2(i,2,3)**.5; X=x+6+r*11*math.cos(a); Y=y-19+r*9*math.sin(a); c=OLI+(7 if math.sin(a)<-.6 and r>.5 else 6 if math.sin(a)<-.1 else 5 if math.sin(a)<.5 else 3); L.hl(X,Y,3,c); L.px(X+1,Y-1,c)
        if i%6==0: L.rect(X,Y-1,2,2,ro('flower',RED)+6); L.px(X,Y-1,ro('flower',RED)+7)
# ------------------------------------------------------------ new for the level
import figs as PP
def setg(g):
    global G
    G=g
def shade(L,x0,x1,y0,y1,slant=0.,seed=0,rough=5,t=None):
    """the low sun on the left does not reach the street: from an uneven line down everything lies in violet shade"""
    n=noise(W,H,7,5,seed+44); m=(XX>=x0)&(XX<x1)&(YY<y1)&(YY>=y0+(XX-x0)*slant+(n-.5)*rough); L.app(m,SHADE if t is None else t)
def house_(L,x0,x1,top,mat,seed,roof='frieze',wins=(),wy=26,ww=10,wh=15,shut=True,dado=None,edge=54,slant=0.,box=()):
    """a house of the street: wall, edge of the roof, windows, painted foot, and the shade that lies on its lower half"""
    w=x1-x0; h0={'frieze':17,'key':15,'blue':15,'green':15,'tiles':12,'flat':6}[roof]
    wall(L,x0,top+h0,w,G,mat,seed)
    if roof=='frieze':
        L.rect(x0-3,top,w+6,5,MAR+6); L.hl(x0-3,top,w+6,MAR+7); L.hl(x0-3,top+4,w+6,MAR+4); frieze(L,x0-1,top+5,w+2,10,seed); L.rect(x0-1,top+15,w+2,2,MAR+6); L.hl(x0,top+17,w,mat+4); L.hl(x0,top+18,w,mat+5)
        for i in range(x0+9,x1,23): L.vl(i,top,5,MAR+4)
    elif roof=='tiles':
        tiles(L,x0-5,top,w+10,12,None,seed); L.hl(x0,top+12,w,mat+3); L.hl(x0,top+13,w,mat+4)
    elif roof=='flat':
        L.rect(x0-1,top,w+2,6,mat+6); L.hl(x0-1,top,w+2,mat+7); L.hl(x0-1,top+5,w+2,mat+4); L.hl(x0,top+6,w,mat+5)
    else: slab(L,x0,x1,top,roof,seed)
    for i,x in enumerate(wins):
        window(L,x,top+h0+wy-14,ww,wh,shut)
        if x in box: flowerbox(L,x-5,top+h0+wy-14+wh+2,ww+10,seed+i)
    L.vl(x0,top+h0,G-top-h0,mat+7); L.vl(x1-1,top+h0,G-top-h0,mat+4); L.vl(x1-2,top+h0,G-top-h0,mat+5)
    if dado is not None:
        L.rect(x0,G-16,w,16,dado+5); L.hl(x0,G-16,w,GLD+6); L.hl(x0,G-17,w,MAR+6); nn=noise(w,16,7,4,seed+13)
        for j in range(16):
            for i in range(w):
                if nn[j,i]>.78: L.px(x0+i,G-16+j,mat+5)
                elif nn[j,i]>.68: L.px(x0+i,G-16+j,dado+4)
    shade(L,x0-5,x1+6,G-edge,G,slant,seed)
def flowerbox(L,x,y,w,seed):
    L.rect(x,y,w,4,TER+5); L.hl(x-1,y,w+2,TER+7); L.hl(x,y+3,w,TER+4); flowers(L,x-2,y-4,w+4,12,seed,0)
def arch(L,x0,x1,y0,y1,mat=None,dark=None,rim=4,door=False):
    """a round arch of cut stone, dark inside"""
    mat=MAR if mat is None else mat; dark=WOO+1 if dark is None else dark; cx=(x0+x1-1)/2.; r=(x1-x0)/2.; cy=y0+r
    for y in range(int(y0)-rim,y1):
        for x in range(x0-rim,x1+rim):
            d=math.hypot(x-cx,y-cy) if y<cy else abs(x-cx)
            if d<=r: L.px(x,y,dark if d<r-1.6 else dark-1)
            elif d<=r+rim:
                k=int((math.atan2(y-cy,x-cx)+7)*r/5.5) if y<cy else int(y/8)+9; L.px(x,y,mat+((6 if k%2 else 5) if d<r+rim-1 else 4) )
    L.rect(x0-rim-1,int(cy),rim+2,2,mat+7); L.rect(x1-1,int(cy),rim+2,2,mat+6)
def stoa_(L,x0,x1,top,n,seed=0,roof=True,lamps=True,back=None,cols=True,hh=None):
    """an open hall with painted columns in front of an old painted wall; top: ridge of the roof"""
    back=RED if back is None else back; r=14 if roof else 0; y=top+r; w=x1-x0; in0=y+22
    L.rect(x0+4,in0,w-8,G-in0,back+5)
    for x in range(x0+4,x1-4): L.px(x,in0+1,BLU+5); L.vl(x,in0+2,4,BLU+5); L.px(x,in0+6,GLD+6); L.vl(x,G-15,15,BLU+4); L.px(x,G-16,GLD+5)
    st=(w-16)/float(n-1); horse=["......XX.......","....XXXXX......","...XX.XXX......","......XXXXXXXX.","......XXXXXXXXX","......XXXXXXX.X",".....XX.X..XX..","....X...X..X.X.","...X....X.X...X"]
    vase=["..XXXX..","...XX...","..XXXX..",".XXXXXX.","XX.XX.XX","XXXXXXXX",".XXXXXX.","..XXXX..","...XX...","..XXXX.."]; lyre=["X......X","XX....XX",".X....X.",".XXXXXX.",".X.XX.X.",".X.XX.X.",".XXXXXX.","..XXXX.."]
    for i in range(n-1):
        a=int(x0+8+st*(i+.5)); q=[horse,vase,lyre][(i+seed)%3]; L.art(a-len(q[0])//2,in0+ (G-in0)//2-8,q,{'X':GLD+6})
    L.app(L.box(x0+4,in0,w-8,G-in0),SHADE); L.app(L.box(x0+4,in0,w-8,8),DIM)
    if cols:
        for i in range(n): column(L,int(x0+8+i*st),in0,G,13)
    L.rect(x0,y+16,w,7,MAR+6); L.hl(x0,y+16,w,MAR+7); L.hl(x0,y+22,w,MAR+4); L.hl(x0,y+20,w,MAR+5)
    for x in range(x0+2,x1-3,16):
        for k in range(0,6,2): L.px(x+k,y+17,BLU+5)
    L.hl(x0,y+15,w,RED+5); frieze(L,x0,y+4,w,11,seed+4,0); L.rect(x0-3,y,w+6,4,MAR+6); L.hl(x0-3,y,w+6,MAR+7); L.hl(x0-3,y+3,w+6,MAR+3)
    for x in range(x0-2,x1+2,4): L.rect(x,y+2,2,1,BLU+5)
    if roof: tiles(L,x0-4,top,w+8,14,None,seed+3); L.vl(x1+3,top,14,TER+3)
    L.app((XX>=x0)&(XX<x1)&(YY>in0+20+(XX-x0)*.12)&(YY<G),SHADE); L.app((XX>=x0)&(XX<x1)&(YY>=in0)&(YY<in0+7),DIM2)
    if lamps:
        for i in range(n-1): hanglamp(L,int(x0+8+st*(i+.5)),in0+1,i*.7+seed,i*1.9)
def goods(L,x0,x1,y,kinds,seed=0):
    """things that hang from the beam of a shop"""
    i=0
    for x in range(x0+4,x1-2,7):
        k=kinds[int(h2(x,1,seed)*len(kinds))]; l=8+int(h2(x,2,seed)*8); L.vl(x,y,4,WOO+4)
        for j in range(l):
            for q in range(-2,3):
                if abs(q)<=1+(j%3!=0): L.px(x+q,y+4+j,k+(6 if q<0 else 5 if q<1 else 4)-(1 if j%3==2 else 0))
def shop(L,x0,x1,y0,seed=0,hang=(),rows=(),posts=None):
    """an open shop under a beam: dark and quiet inside"""
    bay_(L,x0,x1,y0,seed)
    if rows: rack(L,x0+3,0,x1-x0-6,rows,seed)
    if hang: goods(L,x0,x1,y0+1,hang,seed)
    L.app(L.box(x0,y0+1,x1-x0,G-y0-1),DIM)
    for x in (posts if posts is not None else (x0-3,x1-5)): post(L,x,y0-5,BLU if seed%2 else None)
def awn_shadow(L,x0,x1,y):
    """what an awning throws on the wall: the cloth itself is alive and painted by the game"""
    L.app((XX>=x0+3)&(XX<x1+5)&(YY>=y+13)&(YY<y+31+(XX-x0)*.08),DIM)
def herm(L,x,y):
    """a head on a pillar, as they stood at every corner"""
    L.rect(x-4,y-26,8,26,MAR+5); L.vl(x-4,y-26,26,MAR+7); L.vl(x-3,y-26,26,MAR+6); L.vl(x+3,y-26,26,MAR+3); L.vl(x+2,y-26,26,MAR+4); L.rect(x-6,y-3,12,3,MAR+5); L.hl(x-6,y-3,12,MAR+7); L.rect(x-7,y-24,14,2,MAR+5)
    F=PP.Fig(); B=[MAR+2,MAR+3,MAR+4,MAR+5,MAR+6,MAR+7]; C=[MAR+1,MAR+2,MAR+3,MAR+4]
    F.ball(0,-31,4.6,5.6,B); F.poly([(-3,-29),(5,-29),(3,-23),(-1,-23)],C); F.ball(-1,-35,5.2,3.4,C); F.px(3,-32,MAR+1); F.put(L,x,y)
def marble(L,x,y,kind=0):
    """a marble figure on its block, 46 high"""
    F=PP.Fig(); B=[MAR+2,MAR+3,MAR+4,MAR+5,MAR+6,MAR+7]; C=[MAR+1,MAR+2,MAR+3,MAR+4]
    F.limb(2,-20,3,-2,3.4,2.2,C); F.limb(-2,-20,-3,-2,3.6,2.4,B)
    if kind==0: F.poly([(-7,-26),(6,-26),(8,-2),(-8,-2)],B); F.limb(0,-28,0,-34,5,5.5,B); F.limb(5,-34,11,-44,2.2,1.8,B); F.limb(-5,-34,-9,-26,2.2,2,B); F.ball(12,-47,3.4,3.4,[GLD+4,GLD+5,GLD+6,GLD+7])
    else: F.limb(0,-22,0,-34,5,6,B); F.limb(-6,-35,-12,-30,2.4,2,B); F.limb(-12,-30,-10,-22,2,1.8,B); F.limb(6,-35,10,-44,2.4,2,C); F.ball(11,-46,5,2.4,[BRO+3,BRO+4,BRO+5,BRO+7])
    F.ball(1,-41,3.9,4.6,B); F.ball(0,-44,4.3,2.8,C); F.put(L,x,y)
def block(L,x,y,w,h,band=None):
    """the block a statue stands on"""
    L.rect(x-w//2,y-h,w,h,MAR+6); L.rect(x-w//2-2,y-h-2,w+4,3,MAR+6); L.hl(x-w//2-2,y-h-2,w+4,MAR+7); L.hl(x-w//2,y-h+1,w,MAR+4); L.vl(x+w//2-1,y-h+1,h-1,MAR+3); L.vl(x+w//2-2,y-h+1,h-1,MAR+4); L.rect(x-w//2-2,y-2,w+4,2,MAR+6); L.hl(x-w//2-2,y-2,w+4,MAR+7)
    if h>10: L.rect(x-w//2,y-h//2-2,w-1,4,(BLU if band is None else band)+5); [L.rect(a,y-h//2-1,2,2,GLD+6) for a in range(x-w//2+2,x+w//2-2,4)]
def fountain(L,x0,x1,top):
    """the fountain house: two columns, lion heads that spit, a long trough. The water moves in the game"""
    w=x1-x0; L.rect(x0+5,top+24,w-10,G-top-24,BLU+3)
    for y in range(top+28,G-20,7):
        for x in range(x0+5+(y//7%2)*4,x1-5,9): L.rect(x,y,7,5,BLU+(4 if h2(x,y,3)<.7 else 5))
    L.app(L.box(x0+5,top+24,w-10,G-top-24),SHADE)
    n=3
    for i in range(n):
        x=int(x0+w*(i+1)/(n+1.)); L.ell(x,G-43,5,5,GLD+4); L.ell(x-.5,G-43.5,3.6,3.8,GLD+5); L.px(x-2,G-45,WOO+0); L.px(x+1,G-45,WOO+0); L.rect(x-1,G-42,3,2,WOO+1)
    L.rect(x0+3,G-16,w-6,16,MAR+5); L.rect(x0+1,G-18,w-2,3,MAR+6); L.hl(x0+1,G-18,w-2,MAR+7); L.hl(x0+3,G-15,w-6,MAR+4); waves(L,x0+3,G-12,w-6)
    for x in(x0+5,x1-6): column(L,x,top+22,G,12)
    L.rect(x0-2,top+15,w+4,8,MAR+6); L.hl(x0-2,top+15,w+4,MAR+7); L.hl(x0-2,top+22,w+4,MAR+4); frieze(L,x0-2,top+5,w+4,10,5)
    for i in range(-3,w+3):           # a flat gable
        h=int(20*(1-abs(i-w/2.)/(w/2.+3))); L.vl(x0+i,top+5-h,h,ROS+5); L.px(x0+i,top+5-h,MAR+7); L.px(x0+i,top+6-h,MAR+5)
    L.ell((x0+x1)/2,top-5,5,5,GLD+6); L.ell((x0+x1)/2,top-5,3,3,VER+5)
def gatehouse(L,x0,x1,top,gx):
    """two towers and a beam; the gate itself is a thing of the game and falls at gx-14 to gx-4"""
    for a,b in((x0,gx-20),(gx+6,x1)):
        ashlar(L,a,top,b-a,G-top,MAR,5,12,22,a,.5); L.vl(a,top,G-top,MAR+7); L.vl(b-1,top,G-top,MAR+3); L.vl(b-2,top,G-top,MAR+4); L.rect(a-2,top-6,b-a+4,7,MAR+6); L.hl(a-2,top-6,b-a+4,MAR+7); L.hl(a-2,top,b-a+4,MAR+4)
        for x in range(a-2,b+1,9): L.rect(x,top-12,5,6,MAR+6); L.hl(x,top-12,5,MAR+7); L.vl(x+4,top-12,6,MAR+4)
        frieze(L,a,top+8,b-a,10,a)
    L.rect(gx-20,top+22,26,G-top-22,WOO+1); L.app(L.box(gx-20,top+22,26,G-top-22),DIM)
    L.rect(gx-22,top+8,30,15,MAR+6); L.hl(gx-22,top+8,30,MAR+7); L.hl(gx-22,top+22,30,MAR+4); meander(L,gx-20,top+11,26)
def tree(L,x,y,h,seed,kind='pine'):
    """a stone pine or a cypress between the houses"""
    if kind=='cyp':
        for j in range(h):
            u=j/h; w=max(1,(h*.10+1.5)*math.sin(math.pi*min(1,u*.86+.05))**.7)
            for i in range(int(-w),int(w)+1):
                k=(i+w)/(2*w+.1); v=h2(x+i,(j+i)//2,seed); l=5 if k<.25 else 4 if k<.5 else 3 if k<.8 else 2
                l+= 1 if v>.8 else -1 if v<.2 else 0; L.px(x+i,y-h+j,GRN+max(1,min(6,l)))
        L.rect(x-1,y-4,3,4,WOO+4); return
    for j in range(h-8):
        c=x+round(3*math.sin(j*.05+seed)); L.hl(c-2,y-j,5,TER+3); L.px(c-2,y-j,TER+5); L.px(c-1,y-j,TER+4)
        if h2(j//3,seed)>.6: L.px(c+1,y-j,TER+2)
    r=np.random.RandomState(seed)
    for q in range(11):
        cx=x+r.randint(-27,28); cy=y-h+4+abs(cx-x)*.3+r.randint(-9,5); rx=r.randint(13,21); ry=r.randint(7,11); nn=noise(60,30,4,3,seed*7+q)
        for j in range(-ry,ry+1):
            for i in range(-rx,rx+1):
                d=(i/rx)**2+(j/ry)**2
                if d+(nn[j+12,i+28]-.5)*.7<1: l=.55-i/rx*.25-j/ry*.45+(nn[j+12,i+28]-.5)*.5; L.px(cx+i,cy+j,OLI+(5 if l>.8 else 4 if l>.55 else 3 if l>.3 else 2))
def vine(L,x0,x1,y,seed,l=14):
    """leaves that hang over an edge"""
    for x in range(x0,x1):
        n=int(l*(.25+.75*noise(W,4,9,2,seed)[1,x])); 
        for j in range(n): 
            v=h2(x//2,(j+x)//2,seed)
            if v>.25: L.px(x+(j>6 and j%3==0),y+j,OLI+(5 if v>.75 else 4 if v>.5 else 3))
def crane(L,x,y,h,reach):
    """the post and the arm of a crane; net and rope belong to the game"""
    for j in range(h): L.hl(x-2,y-j,5,WOO+5); L.px(x-2,y-j,WOO+6); L.px(x+2,y-j,WOO+3)
    L.line(x,y-h+4,x+reach,y-h-16,WOO+5,4); L.line(x,y-h+2,x+reach,y-h-18,WOO+6,1); L.line(x,y-h+26,x+reach*.45,y-h-4,WOO+4,3); L.ell(x+reach,y-h-16,4,4,WOO+4); L.ell(x+reach,y-h-16,2,2,GLD+5)
    L.ell(x,y-16,8,8,WOO+4); L.ell(x-.5,y-16.5,6,6,WOO+5); [L.line(x-7*math.cos(a),y-16-7*math.sin(a),x+7*math.cos(a),y-16+7*math.sin(a),WOO+3) for a in(.4,1.5,2.5)]; L.rect(x-5,y-3,11,3,WOO+3)
def vat(L,x,c,r=11,h=20):
    for j in range(h):
        q=r-(j>h-5)-(j>h-3)
        for i in range(-q,q): u=(i+q)/(2*q); L.px(x+i,G-h+j,MAR+(6 if u<.3 else 5 if u<.6 else 4 if u<.85 else 3)-(1 if j in(6,13) else 0))
    L.ell(x-.5,G-h-2,r,4.4,MAR+6); L.ell(x-.5,G-h-2,r-1,3.6,c+3); L.ell(x-.5,G-h-1.4,r-1.8,2.8,c+5); L.hl(x-5,G-h-2,5,c+7)
    for i in range(-r+1,r,4): L.vl(x+i,G-h+2,[3,7,2,5,9,4][(i//4+3)%6],c+5)
def loom(L,x,y):
    """a standing loom with a cloth half done"""
    for a in(x,x+26): L.rect(a,y-44,3,44,WOO+5); L.vl(a,y-44,44,WOO+6)
    L.rect(x-3,y-46,35,4,WOO+5); L.hl(x-3,y-46,35,WOO+7)
    for i in range(x+4,x+25,2): L.vl(i,y-42,34,CLO+4); L.rect(i,y-8,2,4,TER+5)
    for j in range(18):
        for i in range(x+4,x+25): L.px(i,y-42+j,(VER+5 if (j//3)%3==0 else CLO+6 if (j//3)%3==1 else SAF+5) if not((i+j)%6==0 and j>4) else CLO+5)
def sign(L,x,y,kind):
    """a painted board over a shop"""
    L.rect(x-10,y,20,12,WOO+5); L.rect(x-9,y+1,18,10,CLO+5); L.hl(x-10,y,20,WOO+7); q={'fish':["..XXXX...X",".XXXXXX.XX","XXoXXXXXXX",".XXXXXX.XX","..XXXX...X"],'jar':["..XXX..",".X.X.X.",".XXXXX.","..XXX..","..XXX..","...X..."],'bread':["..XXXXXX..",".XXoXXoXX.","XXXXXXXXXX",".XXXXXXXX."],'grape':["...X...","XXXXXXX",".XXXXX.","..XXX..","...X..."],'boot':["XXX....","XXX....","XXXX...","XXXXXXX","XXXXXXX"]}[kind]; L.art(x-len(q[0])//2,y+6-len(q)//2,q,{'X':BLU+4 if kind=='fish' else TER+4,'o':CLO+6})
def pennant(L,x,y,n,t,top=12):
    """a pole with a long flag that points along the road. only in the bright versions"""
    if 'flag' not in ROLE: return
    c=ro('flag',RED); pole(L,x,y-n,y,2); L.rect(x,y-n-2,2,2,ro('coin',GLD)+6)
    for i in range(27):
        u=i/27.; yy=y-n+1+round(2.2*u*w_(t,2,-i*.30)+1.5*u); h=max(2,round(8*(1-u)+1.2)); f=w_(t,2,-i*.30+.9)
        for j in range(h): L.px(x+2+i,yy+j+round(3.2*u),c+(6 if f>.25 else 5 if f>-.55 else 4)-(1 if j==h-1 else 0))

def hill(L,cx=146,y0=84,half=58,sl=190):
    """the height of the temple: big blocks above, gardens in steps below"""
    nn=noise(W+2,H,14,9,31); n2=noise(W+2,H,4,4,32); b3=LIGHT=='B3'
    for x in range(0,W):
        u=(x-cx)/104.; h=half/104.; top=y0+1.2*math.sin(x*.4) if abs(u)<h else y0+(abs(u)-h)**1.25*sl+6*(nn[3,x]-.5)
        for y in range(max(0,int(top)),H):
            d=y-top; v=nn[y,x]*.7+n2[y,x]*.3
            if d<2: c=FAR+(5 if u<.5 or b3 else 2)
            elif abs(u)<h+.06 and d<16+10*nn[40,x]:
                l=(4 if u<.28 else 2)+(LO if u<.28 else 0); c=FAR+l
                if (int(d)%5==4) or ((x+int(d)//5*4)%9==0): c-=1
                if v>.72: c=FAR+l+1 if l>=3 else c
            else:
                l=(.62-u*.5)+(v-.5)*.9-d*.004
                if b3: l=.42+(v-.5)*.8
                c=FTR+(3 if l>.9 else 2 if l>.55 else 1 if l>.2 else 0)
                if v>.70 and d<50: c=FAR+(3 if u<.2 and not b3 else 1)
            L.px(x,y,c)
def garden(L,x0,x1,y,rows,seed):
    """steps of a garden: a low wall, trees of three kinds, a little colour"""
    r=np.random.RandomState(seed)
    for j in range(rows):
        yy=y+j*9; a=x0-j*3; b=x1+j*3
        for x in range(a,b):
            for q in range(9): L.px(x,yy+q,FTR+(2 if h2(x//2,yy+q,seed)<.75 else 1))
        L.hl(a,yy+8,b-a,FTR+0)
        x=a+r.randint(0,6)
        while x<b-4:
            k=r.rand()
            if k<.35: cypress(L,x+2,yy+8,11+r.randint(0,7)); x+=7
            elif k<.8: bush(L,x+4,yy+8,10+r.randint(0,5),8,seed*9+x); x+=11
            else: 
                for q in range(5): L.px(x+q,yy+7-q%2,[RED+5,GLD+6,HPA+1][(x+j)%3]); 
                x+=7

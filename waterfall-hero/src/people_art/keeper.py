"""The shopkeeper: a round old man, bald, with a white moustache that tells what he feels; and his stall."""
from body import *
D=lambda *a,**k: {**{q:w for d in a for q,w in d.items()},**k}
B=dict(hip=12,torso=8.6,sw=5.8,hw=2.4,thigh=6,shin=6.2,up=5.2,fore=5.4,leg=(2.6,2,1.4),arm=(1.9,1.6,1.4),nk=1.8)
TOP=["....5555....",
     "..44555555..",
     ".3445555555.",
     ".3444555555."]
F=dict(
 kind=["ZwW4445455..",
       "WzW45k5k55..",
       ".W44dk5kd5..",
       "..4455cd555.",
       ".wWwwwwwWww.",
       "wWwwWmmWwwWw",
       "..34445554..",
       "...344444..."],
 proud=["ZwW4455455..",
       "WzW4k4k4k5..",
       ".W44d555d5..",
       "..4455cd555.",
       ".wWwwwwwWww.",
       "wWwwWmmWwwWw",
       "..34445554..",
       "...344444..."],
 gasp=["ZwW4544554..",
       "WzWwwk5wwk..",
       ".W4wwk5wwk..",
       "..4455cd555.",
       "wWwwwwwwWwww",
       "WwwWmmmmWwwW",
       "W.34mMMm54.W",
       "...34mm44..."],
 shout=["ZwW4W54W54..",
       "WzW45W5W45..",
       "WW44k545k5.W",
       "wW4455cd55wW",
       "wWwwwwwwWwwW",
       ".WwwmttttmW.",
       "..34mMMMm5..",
       "...3mcccm...",
       "....3mm4...."],
 weep=["ZwW4454455..",
       "WzW44W4W55..",
       ".W4k4k5k4k..",
       "..44F5cd5F5.",
       ".wWwFwwwFww.",
       "wWwwWmmWwwWw",
       "Ww34mmmm54wW",
       "...344444..."])
def K(**p):
    q=dict(DEF,held=None,face='kind',fx=None,behind=None,shake=0); bad=set(p)-set(q); assert not bad,bad; q.update(p); c=new(); k=solve(B,q); hx,hy=k['hip']; cx,cy=k['ch']; nx,ny=k['nk']; hdx,hdy=nx+q['hd'][0],ny+q['hd'][1]
    ar=lambda s,far: arm(c,B,k,s,'ska',far,'cly',slen=.75,wide=.5)
    if q['behind']: q['behind'](c)
    if q['fl']=='b': ar('f',True)
    if q['nl']=='b': ar('n',False)
    leg(c,B,k,'f','ska',True); leg(c,B,k,'n','ska',False)
    l=cloth([('e',cx,cy+.8,6,4.3,1,0),('e',(cx+hx)/2+1,(cy+hy)/2+1.2,6.4,5.8,1,0)],'cly'); l=flesh(P,'cly',[('e',cx,cy+.8,6,4.3,1,0),('e',(cx+hx)/2+1,(cy+hy)/2+1.2,6.4,5.8,1,0)],(-.2,.45),base=0); over(c,l,P,'line')
    k2=dict(k); kilt(c,B,k,'cly',1.1,4.8,'saf',extra=(.8,1))
    a=cloth([('e',(cx+hx)/2+2.4,(cy+hy)/2+1.6,5.4,5.0,1,0),(hx+1.6,hy+1,4.6,hx+1.6,hy+6,4.9,.8)],'snd'); a[a==P('snd',0)]=P('snd',1); over(c,a,P,'line')
    belt(c,k,1,5.6,6.6,'lea',1)
    head(c,TOP+F[q['face']],hdx+.5,hdy+.4,'ska',q['flip'],q['rot'])
    if q['fl']=='f': ar('f',True)
    if q['nl']=='f': ar('n',False)
    if q['fl']=='o': arm(c,B,k,'f','ska',True,'cly',slen=.75,wide=.5,fist=False); palm(c,k['fw'],'ska',far=True)
    if q['nl']=='o': arm(c,B,k,'n','ska',False,'cly',slen=.75,wide=.5,fist=False); palm(c,k['nw'],'ska')
    w=k['fw']
    if q['held']=='melon': fruit(c,w[0]+1,w[1]-4,'grn',3.2)
    if q['held']=='orange': fruit(c,w[0]+1,w[1]-3,'cly',2.2)
    if q['held']=='fish': fish(c,w[0],w[1],q['shake'])
    if not q['air']: c[GY:]=255
    outline(c)
    if q['fx']: q['fx'](c,k)
    return c
def fruit(c,x,y,r,s,sep='line'): over(c,flesh(P,r,[('e',x,y,s,s,0)],(-.1,.6) if P.n[r]==3 else TC,base=0),P,sep)
def fish(c,x,y,up=0):
    r=["...FFFF....F","..TTTTTFF.FF","TTkTTTTTFFF.",".ttTTTTFF.FF","...FFFF....F"]; a=figure_rows(r,'ska'); a=np.rot90(a,1 if not up else 1); over(c,paste(new(),a,x-2,y-11 if not up else y-10),P,'out')
def stall(c,x,coins=1,empty=0):
    """the stall: counter, goods, money bowl. x = its left end; 54 wide, 17 high, awning above"""
    W=54; top=GY-17; l=new()
    for i in range(W):                                       # boards
        for j in range(3,17):
            v=2-(j>12)-(i>W-4); l[top+j,x+i]=P('lea',max(0,v-(1 if j%5==2 else 0)))
    for i in range(-1,W+1): l[top,x+i]=P('lea',2); l[top+1,x+i]=P('lea',2 if i%9 else 1); l[top+2,x+i]=P('lea',0)
    over(c,l,P,'line')
    for i in range(W-4):                                     # a cloth hangs over the front
        d=7+int(1.6*math.sin(i*.9)); 
        for j in range(d): c[top+2+j,x+2+i]=P('red' if (i//5)%2 else 'snd',(2 if (i//5)%2 else 3)-(j>d-2)-(1 if j==0 else 0))
        c[top+2+d,x+2+i]=P('lea',0)
    for a,b,r,s in ((4,-2.5,'grn',3.4),(10.5,-2.5,'grn',3.4),(7.3,-6.5,'grn',3.2)): fruit(c,x+a,top+b,r,s)
    for a,b in ((16.5,-1.6),(20.5,-1.6),(18.5,-4.6)): over(c,flesh(P,'cly',[('e',x+a,top+b,2.3,2.3,0)],(-.55,.2),base=0),P,'line')
    b=paste(new(),figure_rows(["SyyYyyyyS","sSyyyyySs",".sSSSSSs.","..sssss.."],'ska'),x+38,top-4); over(c,b,P,'line')
    if coins: 
        m=paste(new(),figure_rows(["...yY.Y..","..YySyYy.",".yYySyyYS","YySyYySyy"],'ska'),x+38,top-8); over(c,m,P,'line')
def awning(c,x):
    top=GY-66; W=60
    for p in (1,W-3): l=new(); l[top+6:GY,x+p-3]=P('lea',2); l[top+6:GY,x+p-2]=P('lea',1); over(c,l,P,'line')
    l=new()
    for i in range(W):
        s=(i//5)%2; h=11+(1 if i%5 in(1,2,3) else 0)
        for j in range(h):
            k=int((h-j)*.35); X=x-3+i+(k if i<W/2 else -k) if 0 else x-3+i
            v=(3 if not s else 2)-(j>8)-(1 if i>W-9 else 0)-(1 if j==8 else 0); l[top+j,X]=P('snd' if not s else 'red',max(0,v))
    over(c,l,P,'line')
def scene(q,coins=1,x=GX-27,dx=3,fx=None):
    """stall with the keeper behind it on his box; dx: where he stands"""
    c=new(); awning(c,x); outline(c); k=np.roll(np.roll(K(**q),-8,0),dx,1); c[k!=255]=k[k!=255]; s=new(); stall(s,x,coins); outline(s); c[s!=255]=s[s!=255]; return c
def cry(c,k):
    """lines of a shout, no letters"""
    x,y=int(k['nk'][0]+9),int(k['nk'][1]+1)
    for a,b in (((1,-4),(5,-6)),((2,0),(7,0)),((1,4),(5,6))):
        n=5
        for i in range(n+1): c[y+round(a[1]+(b[1]-a[1])*i/n),x+round(a[0]+(b[0]-a[0])*i/n)]=P('wht',1)
S=dict(n=(-4,0,0),f=(4,0,0))
SELL=[D(S,N=(3,7),nb=1,F=(8,4),fb=1,fl='f',held='orange'),D(S,hip=(0,.5),lean=5,N=(4,6.6),nb=1,F=(10,2),fb=1,fl='f',held='orange')]
PROUD=[D(S,lean=-6,N=(-1,7),nb=1,F=(7,-6),fb=-1,fl='f',held='melon',face='proud'),D(S,lean=-7,hip=(0,-.4),N=(-1,7),nb=1,F=(7,-7.5),fb=-1,fl='f',held='melon',face='proud')]
GASP=D(S,lean=-6,hip=(-1,0),N=(-7,-5),nb=1,nl='o',F=(8,-5),fb=-1,fl='o',face='gasp',hd=(0,-1))
SHOUT=[D(S,lean=20,hip=(2,.6),N=(3,8),nb=1,F=(9,-7),fb=-1,fl='f',held='fish',face='shout',fx=cry),D(S,lean=14,hip=(1,0),N=(2,8),nb=1,F=(6,-10),fb=-1,fl='f',held='fish',face='shout',fx=cry)]
WEEP=[D(S,lean=4,N=(4,2),nb=1,F=(3,3),fb=1,fl='f',face='weep')]

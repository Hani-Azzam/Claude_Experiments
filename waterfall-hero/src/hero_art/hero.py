"""The champion of the games: one pose in, one drawn man out."""
from rig import *
P=Pal('#150d1e',
 skin='#5a2430 #9a4a3e #cf8159 #f0b084 #ffdcae #fff4da',
 hair='#4d2519 #8c4a1e #c9832c #f2bd52 #ffe595',
 leaf='#1c5232 #469b3f #b6e05a',
 wht='#565f93 #97a5cf #d6deee #ffffff',
 blu='#172663 #2549ad #4a82e8 #8db8ff',
 gold='#7d4a1c #d6982f #ffe07e',
 lea='#45221e #7e442a #b9763f',
 stl='#33436f #7790bd #b9d2e8 #f6fdff',
 eye='#ffffff #1d1233', mouth='#9c3039',
 s1='#ffffff #c4e9ff #5f97f8 #2c49b0', s2='#ffffff #bdfff0 #45c8cf #1d6d92', s3='#fffdf0 #ffe585 #ff9d3d #b8452c', s4='#ffffff #ddd0ff #9382f4 #4b3ca6')
K=dict(h=P('hair',0),H=P('hair',1),g=P('hair',2),G=P('hair',3),Y=P('hair',4),**{str(i+1):P('skin',i) for i in range(6)},w=P('eye',0),k=P('eye',1),m=P('mouth'),t=P('eye',0),d=P('leaf',0),l=P('leaf',1),L=P('leaf',2))
TH=(-.40,.04,.52,.86)
HAIR=dict(
 a=["....gGg.GG..",
    "..gGYGgGYGg.",
    ".gGGgHgGGgHg",
    "gGgHgGYgHgGg",
    "LHlLHlgLlHlH",
    ".lLLlLLlLLld"],
 b=["...gGg.gGg..",
    ".gGGYGgGYGg.",
    "gGYgHGgHGGgH",
    "GgHgGGgHgGgg",
    "HLlHlLgHLllH",
    "lLLlLLlLLlLd"],
 up=["....G.......",                    # blown straight up: he comes down like a stone
     "...gG.......",
     "...GGg..G...",
     "..gGYG.gG...",
     "..GGYGgGGg..",
     ".gGgGYGGYGg.",
     ".GGHgGGgGHGg",
     "gGgHgGYgHgGg",
     "LHlLHlgLlHlH",
     ".lLLlLLlLLld"],
 up2=[".....G......",
     "....Gg......",
     "...gGG......",
     "...GYg.gG...",
     "..gGYGgGYg..",
     "..GGgGGYGGg.",
     ".gGHGgGgHGgH",
     "gGYHGHgGHGgH",
     "HLlHlLgHLllH",
     "lLLlLLlLLlLd"])
FACE=dict(
 up=["gHh45hh5hk..",
     "YGh345k5k55.",
     "gHH3455555..",
     ".H34555555..",
     "..345mm5....",
     "...2344....."],
 grit=["gHh5hh5hh5..",
       "YGh34hh4hh..",
       "gHH345k5k5..",
       ".H34555565..",
       "..34mtttm...",
       "...23455...."],
 calm=["gGH4HgH5hh..",
       "YGh345k5k5..",
       "gHH345k5k5..",
       ".H34555565..",
       "..3455551..",
       "...24115...."],
 smile=["gGH4HgH5hh..",
       "YGh345k5k5..",
       "gHH345k5k5..",
       ".H34555565..",
       "..3425525...",
       "...23mm5...."],
 grin=["gGH4HgH5hH..",
       "YGh345k5k5..",
       "gHH345k5k5..",
       ".H34555565..",
       "..345mttm...",
       "...23455...."],
 blink=["gGH4HgH5hh..",
       "YGh3455555..",
       "gHH344h4h5..",
       ".H34555565..",
       "..3425525...",
       "...23mm5...."],
 wink=["gGH4HgH5hH..",
       "YGh345k555..",
       "gHH345k4hh..",
       ".H34555565..",
       "..345mttm...",
       "...23455...."],
 shout=["gHhhh45hhh..",
       "YGh34hh5h5..",
       "gHH345k5k5..",
       ".H34555565..",
       "..345tttt...",
       "...2mmmm5..."],
)
# body measures in pixels
M=dict(hip=14.2,torso=9.6,thigh=6.8,shin=6.9,up=5.3,fore=5.5,sn=-6.8,sf=6.0)
DEF=dict(hip=(0,0),ch=(0,0),tw=0.,hd=(0,0),face='smile',hair='a',N=(-3,10),F=(3,10),nb=-1,fb=1,nl='f',fl='b',n=(-4,0,0),f=(5,0,0),kn=-1,kf=-1,sw=None,sl='f',by='n',skirt=0.,hem=0.,lift=0.,back=0,hold=None,shine=-9,air=0)
def leg(c,hx,hy,foot,side,far):
    fx,fy,toe=GX+foot[0],GY-1-foot[1],foot[2]; kn,an=ik((hx,hy),(fx-(.6 if toe>0 else 0),fy-1.5-(1 if toe>0 else 0)),M['thigh'],M['shin'],side); b=-.42 if far else 0.
    ux,uy=an[0]-kn[0],an[1]-kn[1]; n=math.hypot(ux,uy); ux/=n; uy/=n; bk=(-uy,ux) if -uy<0 else (uy,-ux)                # bk: towards the calf
    l=flesh(P,'skin',[(hx,hy,3.0,kn[0],kn[1],2.1,0),(kn[0]+ux*.2,kn[1]+uy*.2,2.1,an[0],an[1],1.25,.3),('e',kn[0]+ux*2+bk[0]*.7,kn[1]+uy*2+bk[1]*.7,1.9,1.9,.6)],TH,bias=b)
    x,y=int(round(an[0])),int(round(an[1])); m=l!=255
    # sandal: sole, toes, two straps round the shin
    for d in (1.4,3.6):
        t=(X_-an[0])*-ux+(Y_-an[1])*-uy; w=m&(abs(t-d)<.62); l[w]=P('lea',0 if far else 1); w2=w&((X_-an[0])*LIGHT[0]<-.2); l[w2]=P('lea',1 if far else 2)
    f=new(); S=P('skin',2 if far else 3); S2=P('skin',3 if far else 4); Z=P('lea',0); Z2=P('lea',1)
    if toe==0: pic=["SSs.","ZsSs","ZZZZ"] if False else [".Ss..","SSSs.","ZZZZZ"]; ox,oy=-1,-1
    elif toe>0: pic=["SS..",".Ss.","ZSs.",".ZZZ"]; ox,oy=-1,-1
    else: pic=["Ss.s","SSSs","ZZZ."]; ox,oy=-1,-1
    stamp(f,pic,x+ox,y+oy+(0 if toe else 0),dict(S=S,s=S2,Z=Z,z=Z2)); over(l,f); over(c,l,P,'line'); return kn,an
def arm(c,s,t,side,far,fist=True,sep='line'):
    el,wr=ik(s,t,M['up'],M['fore'],side); b=-.36 if far else .05; k=.94 if far else 1; ux,uy=el[0]-s[0],el[1]-s[1]; vx,vy=wr[0]-el[0],wr[1]-el[1]
    l=flesh(P,'skin',[('e',s[0]+ux*.08,s[1]+uy*.08,2.9*k,2.8*k,1.4),(s[0]+ux*.3,s[1]+uy*.3,2.2*k,el[0],el[1],1.75*k,.3),('e',s[0]+ux*.58,s[1]+uy*.58,2.25*k,2.25*k,.5),(el[0]+vx*.1,el[1]+vy*.1,2.0*k,wr[0]-vx*.15,wr[1]-vy*.15,1.5*k,.8)],TH,bias=b)
    d=math.hypot(vx,vy); p=((X_-el[0])*vx+(Y_-el[1])*vy)/d; r=abs(-(X_-el[0])*vy+(Y_-el[1])*vx)/d; w=(l!=255)&(p>2.5)&(p<4.7)&(r<2.6); q=new(); q[:]=P('lea',1 if far else 2); q[(p>3.1)&(p<4.0)]=P('lea',0 if far else 1); l[w]=q[w]
    over(c,l,P,sep)
    if fist: hand(c,wr,far)
    return el,wr
def hand(c,wr,far): x,y=round(wr[0]),round(wr[1]); over(c,flesh(P,'skin',[('e',x,y,1.75,1.75,2)],TH,bias=-.3 if far else .15),P,'line')
def sword(c,hx,hy,ang,shine=-9):
    """a broad blade with a blue groove, golden cross and jewel; the hand holds it at hx,hy"""
    hx,hy=round(hx),round(hy); lit=(1 if math.sin(math.radians(ang-135+1e-3))>0 else -1) if LIGHT[0]>0 else (1 if math.sin(math.radians(ang-45+1e-3))>0 else -1)
    def f(u,v):
        w=v*lit
        if -2.6<=u<1.6: return P('blu',1) if abs(v)<=.9 else None
        if -4.4<=u<-2.6: return P('gold',2 if w>.2 else 1) if abs(v)<=1.35 else None
        if 1.6<=u<3.5: return P('gold',2 if w>.3 or u<2.5 else 1) if abs(v)<=4.1-(.9 if u>2.6 else 0) else None
        if 3.5<=u<=28.5:
            t=(u-3.5)/25; W=2.15 if t<.70 else 2.15*(1-(t-.70)/.30)**.8+.12
            if abs(v)>W: return None
            if abs(u-shine)<1.6: return P('wht',3)
            if u>24: return P('stl',3 if w>-.4 else 2)
            if abs(w)<.5 and t<.62: return P('stl',1)
            return P('stl',3) if w>0 else P('stl',2)
    l=along(f,hx,hy,ang); over(c,l,P,'out'); return hx,hy
def torso(c,k):
    cx,cy,hx,hy,tw,sn,sf=(k[q] for q in ('cx','cy','hx','hy','tw','sn','sf')); l=new(); L=LIGHT[0]
    y0,y1=int(round(cy-2)),int(round(hy-1)); H=max(1,cy+8.4-cy)
    for y in range(y0-1,y1+1):
        q=(y-cy)/max(1,hy-1-cy); f=max(0,min(1,q)); mx=cx+(hx-cx)*f
        wl,wr=(-sn[0]+cx+.6),(sf[0]-cx+.4); e=f**1.5; a=mx-(wl*(1-e)+3.3*e); b=mx+(wr*(1-e)+3.6*e)
        if y<cy-.5: n=(cy-.5-y); a=mx-max(2.,wl-1.2-n*2.2); b=mx+max(2.6,wr-.6-n*2.0)
        x0,x1=int(round(a)),int(round(b)); nk=cx+2.2+tw*1.5-(y-(cy-2))*(cx+2.2-(hx-4.6))/(hy-cy+1)*1.0
        for x in range(x0,x1+1):
            p=(x-x0)/max(1,x1-x0); pl=p if L>0 else 1-p
            if x<nk-.5:                                # bare breast
                t=4 if pl<.55 else 3
                if y<cy: t=4 if y<cy-1 else 4
                if abs(y-(cy+3))<.5: t=2
                elif y>cy+3: t=3 if (y-int(cy))%2 else 2
                elif y<cy+1 and x<nk-2.5: t=5 if L>0 else 4
                v=P('skin',t)
            elif x<nk+.8: v=P('blu',2 if y<cy+4 else 1)
            else:
                t=3 if pl<.62 else 2
                d=(x-nk)-(y-y0)*.45
                if abs(y-(cy+3.))<.6 and x<x1: t-=1     # the breast throws a shadow on the cloth
                if y>cy+3 and int(x-hx+20+(y-cy)*.5)%3==0: t-=1
                if pl>.9: t=1
                v=P('wht',t)
            l[y,x]=v
    over(c,l,P,'line')
def skirt(c,k):
    q=k['q']; hx,hy=k['hx'],k['hy']; w=q['skirt']; h=q['hem']; L=LIGHT[0]
    def tone(p,v):
        pl=p if L>0 else 1-p
        if v>.80: return P('blu',2 if pl<.6 else 1)
        f=(p*3.3+.12)%1
        t=3 if f<.55 else 2 if f<.8 else 1
        return P('wht',t-(1 if pl>.72 else 0))
    top=[(hx-3.8,hy-.5),(hx+4,hy-.5)]; bot=[(hx-6-w*2.6,hy+4.2-w*1.6-h),(hx-3-w*1.4,hy+5-w*.8-h),(hx+2-w*.6,hy+5-h*.6),(hx+6,hy+4.2-h*.3)]
    over(c,sheet(top,bot,tone),P,'line')
    b=new(); y=int(round(hy-1)); x0,x1=int(round(hx-3.6)),int(round(hx+3.9))
    for x in range(x0,x1+1):
        g=2 if (x-x0<3 if L>0 else x1-x<3) else 1; b[y-1,x]=P('gold',g); b[y,x]=P('gold',max(0,g-1))
    m=int(round(hx+.8)); b[y-1:y+1,m:m+2]=P('gold',2); b[y,m+1]=P('gold',1); over(c,b,P,'line')
def head(c,k):
    q=k['q']; h=new(); x,y=k['nx'],k['ny']; rows=HAIR[q['hair']]+FACE[q['face']]; stamp(h,rows,x-5,y+1-len(rows),K)
    if LIGHT[0]<0:                                       # relit from the other side: back of the head darker, face brighter
        for n in ('hair','skin'):
            a=P(n,0); z=P.n[n]
            for j in range(FH):
                for i in range(max(0,x-6),x+9):
                    v=int(h[j,i])
                    if a<=v<a+z and not (n=='skin' and v==a) and not (n=='hair' and v==a): h[j,i]=max(a+1,min(a+z-1,v+(1 if i>x+1 else -1 if i<x-2 else 0)))
    over(c,h,P,'line')
def pose(**p):
    """returns the picture without the cape and what the game needs: hand, shoulders, neck"""
    q=dict(DEF); bad=set(p)-set(q); assert not bad,bad; q.update(p); c=new(); tw=q['tw']
    hx,hy=GX+q['hip'][0],GY-M['hip']+q['hip'][1]-q['lift']; cx,cy=hx+q['ch'][0],hy-M['torso']+q['ch'][1]
    sn=(cx+M['sn']+tw*4.6,cy+max(0,tw)*.8); sf=(cx+M['sf']-tw*3.2,cy-max(0,tw)*.3); nx,ny=int(round(cx+.6+tw*1.2+q['hd'][0])),int(round(cy-1.4+q['hd'][1]))
    k=dict(q=q,hx=hx,hy=hy,cx=cx,cy=cy,sn=sn,sf=sf,nx=nx,ny=ny,tw=tw)
    N=(sn[0]+q['N'][0],sn[1]+q['N'][1]); F=(sf[0]+q['F'][0],sf[1]+q['F'][1])
    if q['hold']: N,F=[(GX+q['hold'][0]+d-o,GY-1+q['hold'][1]+2) for d,o in (((-8.5,0),(7.5,0)) if q['hold'][1]<-26 else ((-3.5,0),(3,0)))]      # both palms under a thing
    nw=ik(sn,N,M['up'],M['fore'],q['nb'])[1]; fw=ik(sf,F,M['up'],M['fore'],q['fb'])[1]; w=nw if q['by']=='n' else fw
    sw=lambda: q['sw'] is not None and sword(c,*w,q['sw'],q['shine'])
    if q['back']: sword(c,cx-6,cy-4,-45 if False else -116.57)
    if q['sl']=='b': sw()
    if q['fl']=='b': arm(c,sf,F,q['fb'],True)
    if q['nl']=='b': arm(c,sn,N,q['nb'],False)
    if q['sl']=='m': sw()
    lf=lambda a: (a[0],a[1]+q['lift'],a[2])
    leg(c,hx+2.3,hy+.5,q['f'],q['kf'],True); leg(c,hx-2.2,hy+.5,q['n'],q['kn'],False)
    neck=flesh(P,'skin',[(cx+.3,cy-.5,2.3,nx+.3,ny-1,2.2,0)],TH,bias=-.5); over(c,neck)
    torso(c,k); skirt(c,k)
    if q['sl']=='n': sw()
    head(c,k)
    if q['sl']=='f': sw()
    if q['fl']=='f': arm(c,sf,F,q['fb'],True)
    if q['nl']=='f': arm(c,sn,N,q['nb'],False)
    if q['sl']=='o': sw(); hand(c,w,q['by']!='n')
    c[GY:]=255 if not q['air'] else c[GY:]; outline(c); k['hand']=(round(w[0])-GX,round(w[1])-GY+1); k['cape']=(round(cx-GX-1.5+tw*.5,1),round(cy-GY+.2,1),round(min(sn[0]+.5,cx-3)-GX,1)); return c,k

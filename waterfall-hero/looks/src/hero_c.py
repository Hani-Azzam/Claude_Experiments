"""C - the old legend."""
from body import *
P=Pal(out='#150c1a',skin='#4e1f2c #8d443f #c4745a #e8a37e #f9cfa6 #ffead2',wht='#5a5f80 #9aa3bd #dfe3ea #ffffff',crm='#3a0c20 #6e1428 #a8222e #d8453e',brz='#5a3018 #a86a28 #e6b04c #ffe89c',iron='#1d2440 #3e4c70 #6d80a0 #a8bccb #eef6f4',lea='#2c1720 #53302c #7d4c38',eye='#1c1230',rud='#d9685a',scar='#ffdccb #a84f4a',sw='#fff6ea #ffb47e #dd4338 #741730')
G=dict(h=P('wht',0),H=P('wht',1),g=P('wht',2),G=P('wht',3),**{str(i+1):P('skin',i) for i in range(6)},e=P('eye',0),w=P('wht',3),m=P('skin',0),t=P('wht',3),r=P('rud',0),c=P('crm',2),k=OUT)
HEADS=dict(calm="""
...gGGGg..
..gGgGGGG.
.gG4555GG.
.GH4555556
.gHGGG5GGG
.H34e55e5.
.H34e56e5.
.H3rr56rr5
.gGGGGGGGg
.HGGmmmGGH
.HGGGGGGGH
..HGGgGGg.
..HgGGgGH.
...HgGgH..
....HGH...
""",stern="""
...gGGGg..
..gGgGGGG.
.gG4555GG.
.GHGG555GG
.gH4GG5GG.
.H34e55e5.
.H34e56e5.
.H3rr56rr5
.gGGGGGGGg
.HGGmmmGGH
.HGGGGGGGH
..HGGgGGg.
..HgGGgGH.
...HgGgH..
....HGH...
""",yawn="""
...gGGGg..
..gGgGGGG.
.gG4555GG.
.GHGGG5GGG
.gH4555555
.H34555555
.H3mm56mm5
.H3rr56rr5
.gGGmmmGGg
.HGGmrmGGH
.HGGmrmGGH
..HGGmGGg.
..HgGGgGH.
...HgGgH..
....HGH...
""",laugh="""
...gGGGg..
..gGgGGGG.
.gG4555GG.
.GHGGG5GGG
.gH4555555
.H345m55m5
.H34m5m5m5
.H3rr56rr5
.gGGGGGGGg
.HGtttttGH
.HGGmmmGGH
..HGGgGGg.
..HgGGgGH.
...HgGgH..
....HGH...
""")
class C:
    P=P; name='C'; stand=dict(fn=(-6,0),ff=(7,0))
    M=dict(hip=12.6,torso=9.6,lean=0,thigh=6.3,shin=6.3,legr=(3.9,3,3,1.9),upper=6.3,fore=6,armr=(4.1,3.4,2.8,3.3,2.2),fist=2.4,sn=(-8.8,-1.8,6),sf=(8.4,-1.8,4),head=(-3,-12))
    def shoe(s,l,x,y,toe,far): pass
    def wrist(s,l,el,wr,far): pass
    def sword(s,hx,hy,ang):
        lit=1 if math.sin(math.radians(ang-135+1e-3))>0 else -1; edge=s.edge
        def f(u,v):
            w=v*lit; e=v*edge
            if -6<=u<2: return P('lea',2 if int(u+20)%3 else 1) if abs(v)<=1.1 else None
            if -8<=u<-6: return P('brz',2) if abs(v)<=1.7 else None
            if 2<=u<3.6: return P('brz',2 if w>0 else 1) if abs(v)<=3.4 else None
            if 3.6<=u<=31:
                t=(u-3.6)/27.4; top=3.0+t*.6; bot=3.2+2.6*t
                if t>.9: bot-=(t-.9)*22
                if t>.93: top-=(t-.93)*12
                if e>bot or -e>top: return None
                if 13<u<14.6 and e>bot-1.2 or 22<u<23.4 and e>bot-1: return None       # old notches
                if bot-e<1: return P('iron',4)
                if bot-e<2.1: return P('iron',3)
                if top+e<1: return P('iron',3 if edge*lit<0 else 0)
                if 26<u<28.4 and abs(e+.6)<1.2: return OUT                         # ring hole
                return P('iron',2 if w>-.5 else 1)
        return blade(f,hx,hy,ang)
    edge=1
    def back(s,c,k):
        q=k['q']; w=q["cape"]; x,y=k["cx"],k["cy"]; L=19-3*max(0,w)
        top=[(x-9.5,y-4),(x-2,y-6),(x+8.5,y-4)]
        b=[(x-13-w*11,y+L-2-w*7),(x-11-w*10,y+L-w*7),(x-10-w*9,y+L-2-w*6),(x-7-w*8,y+L-w*5),(x-4-w*6,y+L-2.5-w*4),(x-1-w*5,y+L-.5-w*3),(x+4-w*4,y+L-2),(x+8-w*3,y+L)]
        def tone(p,q_): f=math.sin(p*13+q_*1.4+w*4+q['breath']); return P('crm',3 if f>.72 and .1<q_ else 2 if f>-.1 else 1)
        over(c,sheet(top,b,tone,sag=(-1.5-w*2,-w*2)),P)
    def torso(s,c,k):
        x,y,hx,hy,tw=k['cx'],k['cy'],k['hx'],k['hy'],k['tw']; b=k['q']['breath']*.35
        l=flesh(P,'skin',[('e',x,y+1,8.4,6.4,0),('e',(x+hx)/2+.8,hy-3.6,8+b,5.4+b*.5,2.4),('e',x-3.8+tw*4,y-.3,4.8,3.7,4.6),('e',x+4.2+tw*2,y-.3,4.2,3.5,4.6),('e',x-3.4,y-4,4.2,2.8,2),('e',x+3.4,y-4,4,2.6,2)])
        m=l!=255; X,Y=int(round(x+tw*3)),int(round(y))
        def pt(a,b_,t):
            if m[Y+b_,X+a]: l[Y+b_,X+a]=t
        for a in range(-7,8): pt(a,2 if abs(a) in (1,7,6) else 3,P('skin',1) if a else P('skin',2))
        pt(1,6,P('skin',1)); pt(1,7,P('skin',0))
        for a,b_ in ((-5,4),(-4,5),(-3,6),(4,4),(5,5)): pt(a,b_,P('scar',1))
        for a,b_ in ((-5,5),(-4,6),(4,5),(5,6)): pt(a,b_,P('scar',0))
        over(c,l,P,'line')
    def cloth(s,c,k):
        q=k['q']; hx,hy=k['hx'],k['hy']; w=q['cape']
        f=sheet([(hx-6.5,hy-.5),(hx+6.5,hy-.5)],[(hx-7.5-w,hy+3),(hx-3,hy+4.2),(hx+1,hy+3),(hx+4,hy+4.2),(hx+7.3,hy+2.6)],lambda p,q_: P('lea',2 if p<.45 else 1)); over(c,f,P,'line')
        def tone(p,q_): return P('brz',3 if .42<p<.58 and q_<.7 or (p<.2 and q_<.35) else 2 if p<.68 and q_<.75 else 1)
        r=sheet([(hx-6.6,hy-1.6),(hx-2,hy-.8),(hx+3,hy-.8),(hx+7,hy-1.6)],[(hx-6.6,hy+.5),(hx-2,hy+1.3),(hx+3,hy+1.3),(hx+7,hy+.5)],tone); over(c,r,P,'line')
    def face(s,c,k):
        x,y,nx,ny=k['cx'],k['cy'],k['nx'],k['ny']; w=k['q']['cape']
        # the cloak's collar, and the tied hair behind
        l=sheet([(x-9,y-4.4),(x-3,y-5.6)],[(x-7,y-1.6),(x-2,y-2)],lambda p,q_: P('crm',3 if q_<.4 else 2)); over(c,l,P,'line')
        l=sheet([(x+3,y-5),(x+8.6,y-4.2)],[(x+3,y-2),(x+7.4,y-1.6)],lambda p,q_: P('crm',2 if q_<.6 else 1)); over(c,l,P,'line')
        t=flesh(P,'wht',[(nx+1,ny+3,1.5,nx-1.5-w*3,ny+6-w*3,1.7,0),(nx-1.5-w*3,ny+6-w*3,1.7,nx-2.5-w*5,ny+9.5-w*5,.8,0)],base=1,n=3); over(c,t,P,'line')
        h=new(); stamp(h,HEADS[k['q']['face']],nx,ny,G); over(c,h,P,'line'); 
        if c[ny+3,nx]!=255: c[ny+3,nx]=P('crm',3); 
    def front(s,c,k): pass
H=C()

"""A - the lion-skin strongman."""
from body import *
P=Pal(out='#150b16',skin='#4a1b22 #86392f #bd6239 #e8955a #ffc98a #ffe9bd',hair='#1d1018 #3a2024 #63382c #96593a',pelt='#553522 #98683a #c99b55 #ecc988 #fff0c0',mane='#3f1d18 #74351c #ab5a22 #dd8f35',red='#5a0f24 #a01c2e #dd3a38 #ff7a5c',brz='#5c3016 #a86a24 #e2ac45 #ffe28a #fffbe0',eye='#fff6e6 #1a0e16',mouth='#8a2f35 #fff2e0',sw='#fffbe0 #ffd95e #ee7d2c #9c331f')
G=dict(h=P('hair',0),H=P('hair',1),g=P('hair',2),G=P('hair',3),**{str(i+1):P('skin',i) for i in range(6)},e=P('eye',1),w=P('eye',0),m=P('mouth',0),t=P('mouth',1),k=OUT)
HEADS=dict(calm="""
..gGHgG..
.HGHHgHH.
HgHHHHgHH
HHh555Hh.
hH4gg5gh.
h34e56e5.
h34e56e5.
hh4453554
hHHgHHgH.
.hHHmmHh.
..hHHHh..
""",grin="""
..gGHgG..
.HGHHgHH.
HgHHHHgHH
HHh555Hh.
hh4gg5gh.
h34e56e5.
h34e56e5.
hh4453554
hHgHHHgH.
.httttth.
..hmmmh..
...hhh...
""",shout="""
..gGHgG..
.HGHHgHH.
HgHHHHgHH
HHh555Hh.
hHg4555g.
h344gg5g.
h34e56e5.
hh4453554
hHttttth.
.hmmmmmh.
.hmmmmmh.
..hhhhh..
""")
G2=dict(a=P('mane',0),b=P('mane',1),c=P('mane',2),d=P('mane',3),y=P('pelt',3),o=P('pelt',2),w=P('pelt',4),k=OUT)
MANE="""
..d............d..
.dcb..........dcb.
dccb.d......d.dccb
.dccdcb....dcbdccb
ddcbdccb..dccbdcb.
dccbbdcb..dcbbccb.
.dcbadccbdccbadcba
..baa.bcbcbba.ba..
.......aba........
"""
class A:
    P=P; name='A'; stand={}
    M=dict(hip=11.8,torso=8.6,lean=0,thigh=6.1,shin=6.1,legr=(3.5,2.5,2.6,1.5),upper=5.8,fore=5.8,armr=(3.7,2.9,2.3,2.8,1.8),fist=2.1,sn=(-8.2,-1.8,6),sf=(7.6,-1.8,4),head=(-3,-12.4))
    def shoe(s,l,x,y,toe,far): pass
    def wrist(s,l,el,wr,far):
        for t in (.62,.76):
            x,y=el[0]+(wr[0]-el[0])*t,el[1]+(wr[1]-el[1])*t
            m=(l!=255)&(np.hypot(X_-x,Y_-y)<2.3)&(abs((X_-x)*(wr[0]-el[0])+(Y_-y)*(wr[1]-el[1]))<=np.hypot(wr[0]-el[0],wr[1]-el[1])*.5); l[m]=P('red',1 if far or t>.7 else 2)
    def sword(s,hx,hy,ang):
        lit=-1 if math.cos(math.radians(ang-135))<0 and False else (1 if math.sin(math.radians(ang-135+1e-3))>0 else -1)
        def f(u,v):
            w=v*lit
            if -3.5<=u<2: return P('red',1) if abs(v)<=1 else None
            if -5.5<=u<-3.5: return P('brz',3 if w>0 else 1) if abs(v)<=1.6 else None
            if 2<=u<4: return P('brz',3 if u<3 else 1) if abs(v)<=4.2 else None
            if 4<=u<=27:
                t=(u-4)/23; W=2.5+1.6*math.sin(max(0,t-.15)*math.pi/.75)**1 if t<.72 else 3.55*(1-t)/.28+.2
                W=2.3+1.9*math.sin(min(1,t/.62)*math.pi/2)**2 if t<.62 else 4.2*(1-((t-.62)/.38)**1.6)
                if abs(v)>W: return None
                if abs(v)<.55 and t<.8: return P('brz',1)
                if W-abs(v)<1: return P('brz',4 if w>0 else 2)
                return P('brz',3 if w>0 else 1)
        return blade(f,hx,hy,ang)
    def back(s,c,k):
        q=k['q']; w=q["cape"]; x,y=k["cx"],k["cy"]; L=17-3*max(0,w)
        top=[(x-10,y-4),(x-3,y-6),(x+7,y-4)]
        b=[(x-13-w*10,y+L-2-w*7),(x-10.5-w*9,y+L+1-w*6),(x-8-w*7,y+L-1-w*5),(x-5-w*6,y+L+2-w*4),(x-2-w*4,y+L-w*2),(x+2-w*3,y+L+1)]
        def tone(p,q_):
            f=math.sin(p*11+q_*1.6+w*4+q['breath']); return P('pelt',3 if f>.6 and q_>.12 else 2 if f>-.35 else 1)
        tx,ty=x-11-w*10,y+L-2-w*6; t=flesh(P,'pelt',[(tx,ty,1.3,tx-4-w*2,ty+2-w*4,1.1,0)],base=1,n=3); over(c,t,P); over(c,flesh(P,'mane',[(tx-4-w*3,ty+1-w*5,1.5,tx-6.4-w*3,ty+2.6-w*5,2,0),(tx-6.4-w*3,ty+2.6-w*5,2,tx-9-w*2,ty+2-w*6,.5,0)],base=0,n=4),P,'line')
        over(c,sheet(top,b,tone,sag=(-1.5-w*2,-w*2)),P,'line')
    def torso(s,c,k):
        x,y,hx,hy,tw=k['cx'],k['cy'],k['hx'],k['hy'],k['tw']
        l=flesh(P,'skin',[('e',x,y+1.5,7.6,5.8,0),('e',(x+hx)/2,(y+hy)/2+1.5,5.6,4.2,.5),('e',x-3.4+tw*4,y-.2,4.4,3.5,4),('e',x+3.9+tw*2,y-.2,3.7,3.3,4),('e',x-3,y-4,4,2.6,2),('e',x+3,y-4,3.6,2.4,2)])
        chest_lines(s,l,x,y,hx,hy,tw)
        over(c,l,P,'line')
    def cloth(s,c,k):
        q=k['q']; hx,hy=k['hx'],k['hy']; w=q['cape']
        # lion skin kilt, red sash with hanging end
        f=sheet([(hx-5.5,hy-1),(hx+5.5,hy-1)],[(hx-6.5-w,hy+2),(hx-3,hy+3.4),(hx,hy+2),(hx+3,hy+3.4),(hx+6.5,hy+1.6)],lambda p,q_: P('pelt',(3 if p<.3 else 2 if p<.7 else 1) if q_<.75 else 1)); over(c,f,P,'line')
        r=sheet([(hx-5.3,hy-3),(hx+5.3,hy-3)],[(hx-5.6,hy-1),(hx+5.6,hy-1)],lambda p,q_: P('red',3 if q_<.3 and p<.5 else 2 if p<.75 else 1)); over(c,r,P,'line')
        e=sheet([(hx-1,hy-1.4),(hx+1.6,hy-1.4)],[(hx-1.5-w*5,hy+4.6-w*1.5),(hx+1.4-w*5,hy+5.6-w*1.5)],lambda p,q_: P('red',2 if p<.6 else 1)); over(c,e,P,'line')
    def face(s,c,k):
        x,y,nx,ny=k['cx'],k['cy'],k['nx'],k['ny']
        # mane collar round neck and near shoulder
        l=new(); stamp(l,MANE,int(round(x))-8,k['ny']+4,G2); over(c,l,P,'line')
        h=new(); stamp(h,HEADS[k['q']['face']],nx,ny,G); over(c,h,P,'out')
    def front(s,c,k): pass
H=A()

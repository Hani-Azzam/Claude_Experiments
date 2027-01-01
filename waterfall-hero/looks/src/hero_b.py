"""B - the champion of the games."""
from body import *
P=Pal(out='#130c1c',skin='#57222c #974c3c #cd8258 #f2b685 #ffdcae #fff3d6',hair='#4a2418 #86481f #c47f2e #f0bd58',leaf='#1f5a34 #4fa043 #b9dd63',wht='#4c5688 #8f9cc6 #cfd8ea #ffffff',blu='#16245e #2747a8 #4f86e6',gold='#7a4a1c #d49a36 #ffe28c',lea='#42201c #7a4128 #b06c3c',stl='#2c3a66 #6a84b4 #b4cde6 #f4fcff',eye='#ffffff #1c1230',mouth='#a33c3c',sw='#ffffff #c4e6ff #5f8ff2 #28409f')
G=dict(h=P('hair',0),H=P('hair',1),g=P('hair',2),G=P('hair',3),**{str(i+1):P('skin',i) for i in range(6)},e=P('eye',1),w=P('eye',0),m=P('mouth',0),t=P('eye',0),l=P('leaf',1),L=P('leaf',2),d=P('leaf',0),y=P('gold',2),k=OUT)
HEADS=dict(calm="""
...gGGg..
.gGGgHGGg
gGgHHgGgH
HLlHLlHLl
LlhLl5Ll.
g4hh5hhh.
H45e56e5.
H45e56e5.
.44554565
.3455mm5.
..34555..
""",grin="""
...gGGg..
.gGGgHGGg
gGgHHgGgH
HLlHLlHLl
LlhLl5Ll.
g4hh5hhh.
H45e56e5.
H45e56e5.
.44554565
.345tttt.
..34mm5..
""",wink="""
...gGGg..
.gGGgHGGg
gGgHHgGgH
HLlHLlHLl
LlhLl5Ll.
g45h5hhh.
H45e5655.
H45e56hh.
.44554565
.345tttt.
..34mm5..
""",shout="""
...gGGg..
.gGGgHGGg
gGgHHgGgH
HLlHLlHLl
LlhLl5Ll.
g4h555h5.
H45hh5hh.
H45e56e5.
.44554565
.345tttt.
.345mmm5.
..34mm5..
""")
class B:
    P=P; name='B'; stand=dict(fn=(-5,0),ff=(5,0))
    M=dict(hip=12.2,torso=7.9,lean=0,thigh=6.1,shin=6,legr=(3.1,2.2,2.3,1.3),upper=5.8,fore=5.6,armr=(3.2,2.5,1.9,2.3,1.5),fist=1.9,sn=(-6.6,-2,5),sf=(6.2,-2,3.6),head=(-2,-13.6))
    def shoe(s,l,x,y,toe,far):
        m=l!=255; b=(Y_>=y+1)&m&(abs(X_-x)<4); l[b]=P('lea',0 if far else 1)
        for dy in (-1,-3):
            r=(Y_==y+dy)&m&(abs(X_-x)<4); l[r]=P('lea',1 if far else 2)
    def wrist(s,l,el,wr,far):
        x,y=el[0]+(wr[0]-el[0])*.66,el[1]+(wr[1]-el[1])*.66; L=np.hypot(wr[0]-el[0],wr[1]-el[1])+.01; p=((X_-x)*(wr[0]-el[0])+(Y_-y)*(wr[1]-el[1]))/L
        m=(l!=255)&(np.hypot(X_-x,Y_-y)<2.9)&(abs(p)<=1.5); q=np.zeros_like(l)+P('lea',1 if far else 2); q[(p>-.4)&(p<.5)]=P('lea',0 if far else 1); l[m]=q[m]
    def sword(s,hx,hy,ang):
        lit=1 if math.sin(math.radians(ang-135+1e-3))>0 else -1
        def f(u,v):
            w=v*lit
            if -3<=u<2: return P('blu',1) if abs(v)<=.9 else None
            if -5<=u<-3: return P('gold',2 if w>0 else 1) if abs(v)<=1.5 else None
            if 2<=u<3.8: return P('gold',2 if u<3 else 1) if abs(v)<=3.7 else None
            if 3.8<=u<=28:
                t=(u-3.8)/24.2; W=1.9 if t<.86 else 1.9*(1-(t-.86)/.14)+.15
                if abs(v)>W: return None
                if w>0: return P('stl',3)
                return P('stl',2 if w>-1 else 1)
        return blade(f,hx,hy,ang)
    def back(s,c,k):
        # ribbon of the wreath, flying behind the head
        w=k['q']['cape']; x,y=k['nx']+.5,k['ny']+4; b=k['q']['breath']
        for a,(ex,ey,t) in enumerate(((-5-w*3,3.5-w*3,2),(-4-w*3,6-w*4,1))): over(c,sheet([(x,y),(x,y+1)],[(x+ex,y+ey+math.sin(b)*.8),(x+ex,y+ey+1+math.sin(b)*.8)],lambda p,q_,t=t: P('blu',t),sag=(0,-1-w)),P)
    def torso(s,c,k):
        x,y,hx,hy,tw=k['cx'],k['cy'],k['hx'],k['hy'],k['tw']
        l=flesh(P,'skin',[('e',x,y+1,6.5,5.4,0),('e',(x+hx)/2,(y+hy)/2+1.5,4.5,4.4,.5),('e',x-3+tw*4,y-.4,3.9,3.2,4),('e',x+3.2+tw*2,y-.4,3.4,3,4),('e',x-2.4,y-4,3.2,2.2,2),('e',x+2.4,y-4,3,2.2,2),(x+.3,y-4,1.8,k['nx']+4,k['ny']+8,1.8,3)])
        chest_lines(s,l,x,y,hx,hy,tw); over(c,l,P,'line')
        # one-shouldered tunic: from his left shoulder to the right hip
        def tone(p,q_):
            if p<.1: return P('blu',2 if q_<.6 else 1)
            f=math.sin(p*13+q_*3); return P('wht',3 if p<.45 and f>-.5 else 2 if f>-.2 else 1)
        t=sheet([(x+2.2+tw*2,y-4.6),(x+6.4,y-4)],[(hx-5.2+tw*3,hy-1.5),(hx+4.7,hy-1.5)],tone,sag=(.6,1)); over(c,t,P,'step')
    def cloth(s,c,k):
        q=k['q']; hx,hy=k['hx'],k['hy']; w=q['cape']
        def tone(p,q_):
            if q_>.72: return P('blu',2 if p<.55 else 1)
            f=math.sin(p*17+w*3); return P('wht',3 if f>-.1 and p<.7 else 2 if f>-.75 or p<.4 else 1)
        n=k['q'].get('skirt',0); f=sheet([(hx-4.4,hy-1),(hx+4.6,hy-1)],[(hx-7.5-w*2.5-n,hy+4.5-w*1.5),(hx-2.5-w,hy+5.4-w*.5),(hx+2,hy+5.2),(hx+6.5+n,hy+4)],tone); over(c,f,P,'line')
        r=sheet([(hx-4.4,hy-2.2),(hx+4.5,hy-2.2)],[(hx-4.5,hy-1),(hx+4.5,hy-1)],lambda p,q_: P('gold',2 if .4<p<.6 else 1)); over(c,r,P,'line')
    def face(s,c,k): h=new(); stamp(h,HEADS[k['q']['face']],k['nx'],k['ny'],G); over(c,h,P,'line')
    def front(s,c,k): pass
H=B()

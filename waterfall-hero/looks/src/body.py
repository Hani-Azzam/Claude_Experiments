"""The shared skeleton: one pose in, one drawn man out. Each hero brings his own muscles (M), colours (P), heads, clothes and blade."""
import math
from rig import *
STAND=dict(hip=(0,0),chest=(0,0),head=(0,0),face='calm',tw=0.,hn=(-9,-13),hf=(9,-13),bn=-1,bf=1,fn=(-5,0),ff=(6,0),kn=-1,kf=-1,toe_n=0,toe_f=0,sword=None,slay='front',arm='front',cape=0.,lift=0.,air=0,fist_f=True,breath=0.)
def leg(h,c,hx,hy,fx,fy,side,toe,far):
    M,P=h.M,h.P; kn,an=ik((hx,hy),(fx,fy-2),M['thigh'],M['shin'],side); r=M['legr']; b=-.34 if far else 0.
    l=flesh(P,'skin',[(hx,hy,r[0],kn[0],kn[1],r[1],0),(kn[0]-.3,kn[1]+.6,r[2],an[0],an[1]-.6,r[3],.3)],bias=b)
    f=new(); x,y=int(round(an[0])),int(round(an[1]))
    if toe==0: pts=[(x-2,y+1),(x-1,y+1),(x,y+1),(x+1,y+1),(x+2,y+1),(x-1,y),(x,y),(x+1,y)]; hi=[(x+1,y+1),(x,y)]; 
    elif toe>0: pts=[(x-1,y-1),(x-1,y),(x,y),(x,y+1),(x+1,y+1),(x+2,y+1),(x+1,y),(x,y-1)]; hi=[(x+1,y)]
    else: pts=[(x-2,y),(x-1,y),(x-1,y+1),(x,y),(x-2,y-1),(x-3,y-1),(x-3,y),(x,y-1),(x-1,y-1)]; hi=[(x-1,y)]
    for a,q in pts:
        if 0<=q<FH and 0<=a<FW: f[q,a]=P('skin',2 if far else 3)
    for a,q in hi: 
        if not far: f[q,a]=P('skin',4)
    over(l,f); h.shoe(l,x,y,toe,far); over(c,l,P,'line')
def arm(h,c,sx,sy,hx,hy,side,far,fist=True,sep='line'):
    M,P=h.M,h.P; el,wr=ik((sx,sy),(hx,hy),M['upper'],M['fore'],side); r=M['armr']; b=-.3 if far else .04
    ux,uy=el[0]-sx,el[1]-sy
    l=flesh(P,'skin',[(sx,sy,r[0],sx+ux*.35,sy+uy*.35,r[0]*.86,1.2),(sx+ux*.35,sy+uy*.35,r[1],el[0],el[1],r[2],.4),(el[0]+(wr[0]-el[0])*.12,el[1]+(wr[1]-el[1])*.12,r[3],wr[0],wr[1],r[4],.7)],bias=b)
    h.wrist(l,el,wr,far); over(c,l,P,sep)
    if fist: hand(h,c,wr,far)
    return el,wr
def hand(h,c,wr,far):
    r=h.M['fist']; over(c,flesh(h.P,'skin',[('e',wr[0],wr[1],r,r,2)],bias=-.2 if far else .1),h.P,'line')
def chest_lines(h,l,x,y,hx,hy,tw):
    """the lines that make a chest: under the breast muscles, the breastbone, the belly"""
    P=h.P; m=l!=255; x=int(round(x+tw*3)); y=int(round(y)); d=int(round((hx-x)*.5))
    def pt(a,b,t):
        if 0<=y+b<FH and 0<=x+a<FW and m[y+b,x+a]: l[y+b,x+a]=P('skin',t)
    for a in range(-6,7):
        if a==0: continue
        pt(a,2 if abs(a) in (1,6) else 3,1)
    for b in (-2,-1,0,1): pt(0,b,2)
    pt(0,2,1)
    for b in range(4,8): pt(d,b,1 if b%2 else 2)
    for a in (-3,-2,2,3): pt(a+d,5,2)
def pose(h,**p):
    """returns (frame, hand position); layers from back to front"""
    q=dict(STAND); q.update(h.stand); q.update(p); M,P=h.M,h.P; c=new()
    hx,hy=GX+q['hip'][0],GY-M['hip']+q['hip'][1]-q['lift']; cx,cy=hx+q['chest'][0]+M['lean'],hy-M['torso']+q['chest'][1]; tw=q['tw']
    sn=(cx+M['sn'][0]+tw*M['sn'][2],cy+M['sn'][1]+max(0,tw)*1.5); sf=(cx+M['sf'][0]-tw*M['sf'][2],cy+M['sf'][1]); nx,ny=int(round(cx+q['head'][0]+M['head'][0]+tw*(2.2 if tw>0 else 1.5))),int(round(cy+q['head'][1]+M['head'][1]-max(0,tw)*.5))
    k=dict(q=q,hx=hx,hy=hy,cx=cx,cy=cy,sn=sn,sf=sf,nx=nx,ny=ny,tw=tw); base=(GX,GY-q['air'])
    hn=(hx+q['hn'][0],hy+M['hip']+q['hn'][1]); hf=(hx+q['hf'][0],hy+M['hip']+q['hf'][1])
    if 'hs' in q: hn=(sn[0]+q['hs'][0],sn[1]+q['hs'][1])
    if 'hfs' in q: hf=(sf[0]+q['hfs'][0],sf[1]+q['hfs'][1])
    def sword():
        if q['sword'] is None: return
        el,wr=ik(sn,hn,M['upper'],M['fore'],q['bn']); s=h.sword(wr[0],wr[1],q['sword']); over(c,s,P,'out'); k['sword']=s
    h.back(c,k)
    if q['slay']=='back': sword()
    if q['arm']=='back': k['wrist']=arm(h,c,*sn,*hn,q['bn'],False)[1]
    if q.get('farfront') is None: arm(h,c,*sf,*hf,q['bf'],True,q['fist_f'])
    leg(h,c,hx+2.2,hy,GX+q['ff'][0],GY-q['ff'][1]-q['lift']*0,q['kf'],q['toe_f'],True); leg(h,c,hx-2.4,hy,GX+q['fn'][0],GY-q['fn'][1],q['kn'],q['toe_n'],False)
    h.torso(c,k); h.cloth(c,k); h.face(c,k)
    if q.get('farfront'): arm(h,c,*sf,*hf,q['bf'],False,q['fist_f'])
    if q['slay']=='front': sword()
    if q['arm']=='front': k['wrist']=arm(h,c,*sn,*hn,q['bn'],False)[1]
    h.front(c,k); c[GY:]=255; outline(c); return c,k

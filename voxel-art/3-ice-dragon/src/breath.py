"""Frost breath, ice trailing from wing tips / tail, and motes rushing past: all plain cubes on the dragon grid.
Every particle is a pure function of (its index, loop time), so frame 0 and frame N are identical."""
import numpy as np, math
import rig, motion as Mo, model as M
from palette import *
T=Mo.T; WIND=np.array([0,-6.,-95.]); rng=np.random.default_rng(5)
_cache={}
def bones(t):
    k=int(round((t%T)*240)); 
    if k not in _cache:
        p=Mo.pose(k/240); m,bv,C=rig.matrices(p); _cache[k]=(m,C)
    return _cache[k]
def headpt(C,q): return (C['head']@np.append(q,1))[:3]/rig.VOX+rig.ORG
MOUTH=np.array([0,-.060,.405])
def mouth(C):
    """origin and direction of the blast: the middle of the open gape, halfway between upper and lower jaw"""
    a=headpt(C,MOUTH); b=(C['jaw']@np.append(MOUTH,1))[:3]/rig.VOX+rig.ORG; f=rig.unit(rig.unit(C['head'][:3,:3]@np.array([0,0,1.]))+rig.unit(C['jaw'][:3,:3]@np.array([0,0,1.]))); return (a+b)/2,f
# ---- breath
NB=2700; b_t=3.93+rng.random(NB)*.93; b_t=b_t[np.array([rng.random()<Mo.at(Mo.breath,t) for t in b_t])]; NB=len(b_t)
b_c=rng.normal(size=(NB,2))*[.118,.108]; b_v=194*(.70+.42*rng.random(NB)); b_l=.30+.36*rng.random(NB); b_s=rng.random(NB); b_o=rng.normal(size=(NB,3))*[1.0,.7,1.0]; b_g=rng.integers(0,3,NB)
# ---- trails: emitters (bone, rest point)
EM=[('f1',M.C1,0),('f1',M.C1,1),('f2',M.C2,0),('f2',M.C2,1),('tail6',np.array([0,-.05,-.47]),0)]
NTR=430; r_e=rng.choice(5,NTR,p=[.27,.27,.13,.13,.20]); r_t=rng.random(NTR)*T; r_l=.45+.65*rng.random(NTR); r_j=rng.normal(size=(NTR,3))*[2.2,2.2,2.2]; r_v=rng.normal(size=(NTR,3))*[7,7,12]; r_s=rng.random(NTR)
# ---- motes
NM=46; m_t=rng.random(NM)*T; m_p=np.stack([rng.random(NM)*82+104,rng.random(NM)*135+15],1); m_s=rng.random(NM); MV=230.
def put(G,p,c,r,cube=False):
    i,j,k=int(p[0]),int(p[1]),int(p[2]); nx,ny,nz=G.shape
    if r<=0:
        if 0<=i<nx and 0<=j<ny and 0<=k<nz and not G[i,j,k]: G[i,j,k]=c
        return
    if cube:
        if 0<i<nx-2 and 0<j<ny-2 and 0<k<nz-2 and not G[i:i+2,j:j+2,k:k+2].any(): G[i:i+2,j:j+2,k:k+2]=c
        return
    R=int(math.ceil(r)); g=np.arange(-R,R+1); 
    if i-R<0 or j-R<0 or k-R<0 or i+R>=nx or j+R>=ny or k+R>=nz: return
    D=np.abs(g)[:,None,None]**2+np.abs(g)[None,:,None]**2+np.abs(g)[None,None,:]**2<=r*r+.01; s=G[i-R:i+R+1,j-R:j+R+1,k-R:k+R+1]; s[D&((s==0)|((s>=IC0)&(s<=IC3)&False))]=c
def add(G,C,t,dragon=None):
    t=t%T; solid=None
    # trails
    for n in range(NTR):
        a=(t-r_t[n])%T
        if a>r_l[n]: continue
        bn,q,side=EM[r_e[n]]; m,CC=bones(r_t[n]); pw=(m[side,rig.BI[bn]]@np.append(q,1)) if bn!='tail6' else (CC['tail6']@np.append(q,1))[:3]/rig.VOX+rig.ORG
        p=pw+r_j[n]+r_v[n]*a+WIND*.95*a+[0,0,-6]; u=a/r_l[n]
        put(G,p,(IC3,IC2,IC2,IC1)[min(3,int(u*4))],2 if (r_s[n]>.72 and u<.5) else 0,cube=True)
    # motes: short streaks along the flight direction
    for n in range(NM):
        a=(t-m_t[n])%T; z=296-MV*a
        if z>4:
            for q in range(2+int(m_s[n]*2)): put(G,(m_p[n,0],m_p[n,1],z-q),IC2 if m_s[n]>.4 else IC1,0)
    # breath
    lights=[]; L=[]
    for n in range(NB):
        a=t-b_t[n]
        if a<0 or a>b_l[n]: continue
        _,CC=bones(b_t[n]); o,f=mouth(CC); R=CC['head'][:3,:3]; sx=rig.unit(R@np.array([1.,0,0])); sy=np.cross(f,sx)
        d=rig.unit(f+sx*b_c[n,0]+sy*b_c[n,1]); tau=.42; e=tau*(1-math.exp(-a/tau)); p=o+b_o[n]*(.35+a*4)+d*b_v[n]*e+np.array([0,-20.,-80.])*(a-e)
        u=a/b_l[n]; core=math.hypot(*b_c[n])<.112
        r=(.8+1.25*b_s[n]**1.6)*min(1,.34+a*8)*(1-max(0,u-.45)/.55)**.8*(1.25 if core else .9)
        c=FR0 if (u<.34 and (core or b_g[n]==0)) else (FR1 if u<.50 else (FR2 if u<.80 else FR3))
        if u>.80 or r<.75: r=0
        v=d*b_v[n]*math.exp(-a/tau)+np.array([0,-20.,-80.])*(1-math.exp(-a/tau)); L.append((c!=FR0,p,c,r)); L.append((c!=FR0,p-v*.011,c,r*.72))
        if u<.5: L.append((c!=FR0,p+v*.013,c,0 if r<1.3 else r*.5))
    for _,p,c,r in sorted(L,key=lambda q:q[0]): put(G,p,c,r)
    b=Mo.at(Mo.breath,t)*.7+Mo.at(Mo.breath,t-.12)*.3
    if b>.02:
        o,f=mouth(C); fl=1+.10*math.sin(t*61)+.06*math.sin(t*97)
        for d,g in((3,.7),(13,1.),(26,.9)): lights.append([*(o+f*d),*(np.array([.30,.85,1.15])*230*g*b*fl)])
    return lights

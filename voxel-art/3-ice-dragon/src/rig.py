"""Skeleton, skinning and per-frame voxelisation of the dragon onto the fixed world grid."""
import numpy as np, os, math
from numba import njit, prange
from scipy import ndimage as ndi
import model as M
from model import A,BI,BONES,SEG,WING,LEG,VOX,WORK
from palette import *
GRID=(196,176,300); ORG=A([98.,84.,150.])       # voxel index of mesh-space origin
def Rx(a): c,s=math.cos(a),math.sin(a); return A([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c,s=math.cos(a),math.sin(a); return A([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=math.cos(a),math.sin(a); return A([[c,-s,0],[s,c,0],[0,0,1]])
D2R=math.pi/180
def T4(R=np.eye(3),t=(0,0,0)): m=np.eye(4); m[:3,:3]=R; m[:3,3]=t; return m
def about(p,R): return T4(R,p-R@p)
def unit(v): return v/np.linalg.norm(v)
def frame(d,n): d=unit(d); n=unit(n-d*(n@d)); return np.stack([d,n,np.cross(d,n)],1)
# rest frames of the wing bones: direction + upper-side normal of the membrane
_c=A([0,-.05,-1.])
_d=dict(ua=M.EL-M.SH,fa=M.WR-M.EL,f1=M.T1-M.WR,f2=M.T2-M.WR,f3=M.T3-M.WR)
_n=dict(ua=np.cross(_d['ua'],_c),fa=np.cross(_d['fa'],unit(_d['f3'])+_c*.4),f1=np.cross(_d['f1'],_d['f2']),f3=np.cross(_d['f2'],_d['f3']))
_n['f2']=unit(_n['f1'])+unit(_n['f3'])
REST={b:frame(_d[b],_n[b]) for b in WING}; LEN={b:np.linalg.norm(_d[b]) for b in WING}
MIR=np.diag([-1.,1,1,1])
def axis_y(z): return float(np.interp(z,M.SPINE_Z[::-1],M.SPINE_Y[::-1]))

def wing(w):
    """w: dict of angles in degrees. *_a in-plane angle (0 = straight out, + forward), *_e elevation, *_t pronation"""
    out={}; tgt={}
    for b in WING:
        a,e,t=[x*D2R for x in w[b]]; R=Rz(e)@Rx(t); tgt[b]=R@np.stack([A([math.cos(a),0,math.sin(a)]),A([0,1.,0]),np.cross(A([math.cos(a),0,math.sin(a)]),A([0,1.,0]))],1)
    sh=M.SH+A(w.get('sh',(0,0,0))); el=sh+tgt['ua'][:,0]*LEN['ua']*1.04; wr=el+tgt['fa'][:,0]*LEN['fa']*1.06
    for b,p,q in (('ua',M.SH,sh),('fa',M.EL,el),('f1',M.WR,wr),('f2',M.WR,wr),('f3',M.WR,wr)):
        s=w.get('hand',1.) if b[0]=='f' and b!='fa' else 1.
        R=tgt[b]@REST[b].T*s; out[b]=T4(R,q-R@p)
    return out,tgt['f2'][:,1]

def matrices(p):
    """pose dict -> (2,nb,3,4) in voxel units, billow vectors (2,3), named frames"""
    r=p['root']; HS=p.get('head_scale',1.16)
    piv=A([0,axis_y(.05),.05]); R=Ry(r['yaw']*D2R)@Rx(-r['pitch']*D2R)@Rz(-r['roll']*D2R)
    C={'chest':T4(t=A(r['pos'])*VOX)@about(piv,R)}
    def hinge(z): return A([0,axis_y(z),z])
    ch=[('neck1','chest',.222),('neck2','neck1',.262),('neck3','neck2',.300),('head','neck3',.338),('pelvis','chest',.055)]+[(f'tail{i+1}','pelvis' if i==0 else f'tail{i}',z) for i,z in enumerate((-.085,-.15,-.21,-.27,-.33,-.39))]
    for n,par,z in ch:
        y,pi,ro=p['spine'].get(n,(0,0,0)); C[n]=C[par]@about(hinge(z),Ry(y*D2R)@Rx(-pi*D2R)@Rz(-ro*D2R))
    if 'headR' in p:                       # head orientation given directly in the world (stabilised)
        h=hinge(.338); w=(C['head']@np.append(h,1))[:3]; y,pi,ro=p['headR']; Rw=Ry(y*D2R)@Rx(-pi*D2R)@Rz(-ro*D2R); C['head']=T4(Rw,w-Rw@h)
    h=hinge(.338); C['head']=C['head']@T4(np.eye(3)*HS,h-HS*h)
    C['jaw']=C['head']@about(M.JAW,Rx(p.get('jaw',0)*D2R))
    out=np.zeros((2,len(BONES),4,4)); bil=np.zeros((2,3)); C['wn']=np.zeros((2,3))
    for s,side in enumerate('RL'):
        S=np.eye(4) if s==0 else MIR
        for b in SEG+['jaw']: out[s,BI[b]]=C[b]@S
        W,n=wing(p['wing'+side]); C['wn'][s]=(C['chest']@S)[:3,:3]@n; bil[s]=C['wn'][s]*p.get('billow',(0,0))[s]
        for b in WING: out[s,BI[b]]=C['chest']@S@W[b]
        l=p['leg'+side]; f=about(M.FL0,Ry(l[4]*D2R)@Rx(l[0]*D2R)); out[s,BI['fl1']]=C['chest']@S@f; out[s,BI['fl2']]=C['chest']@S@f@about(M.FL1,Rx(l[1]*D2R))
        f=about(M.HL0,Ry(l[4]*D2R)@Rx(l[2]*D2R)); out[s,BI['hl1']]=C['pelvis']@S@f; out[s,BI['hl2']]=C['pelvis']@S@f@about(M.HL1,Rx(l[3]*D2R))
    m=out[:,:,:3].copy(); m/=VOX; m[...,3]+=ORG; return m,bil,C

@njit(cache=True,parallel=True,fastmath=True)
def skin(P,B,W,m,bv,bil):
    n=len(P); O=np.empty((n,3),np.float32); K=B.shape[1]
    for i in prange(n):
        for a in range(3):
            s=0.
            for k in range(K):
                w=W[i,k]
                if w>0:
                    q=m[B[i,k]]; s+=w*(q[a,0]*P[i,0]+q[a,1]*P[i,1]+q[a,2]*P[i,2]+q[a,3])
            O[i,a]=s+bv[a]*bil[i]
    return O
@njit(cache=True)
def splat(Q,C,cw,Qi,Ci,shape,thr,thi,ncol):
    nx,ny,nz=shape; G=np.zeros((nx,ny,nz),np.uint8); ID=np.zeros((nx,ny,nz),np.int32); n=0
    cap=400000; H=np.zeros((cap,ncol),np.float32); cnt=np.zeros(cap,np.float32); inn=np.zeros(cap,np.float32); IC=np.zeros(cap,np.uint8); V=np.zeros((cap,3),np.int16)
    for s in range(2):
        X=Q if s==0 else Qi; c=C if s==0 else Ci
        for p in range(len(X)):
            i,j,k=int(X[p,0]),int(X[p,1]),int(X[p,2])
            if i<1 or j<1 or k<1 or i>=nx-1 or j>=ny-1 or k>=nz-1: continue
            d=ID[i,j,k]
            if d==0: n+=1; d=n; ID[i,j,k]=d; V[d,0]=i;V[d,1]=j;V[d,2]=k
            if s==0: H[d,c[p]]+=cw[c[p]]; cnt[d]+=1
            else: inn[d]+=1; IC[d]=max(IC[d],c[p])
    for d in range(1,n+1):
        i,j,k=V[d]
        if cnt[d]>thr:
            b=0
            for q in range(1,ncol):
                if H[d,q]>H[d,b]: b=q
            G[i,j,k]=b
        elif inn[d]>thi:
            b=0
            for q in range(1,ncol):
                if H[d,q]>H[d,b]: b=q
            G[i,j,k]=b if cnt[d]>thr*.25 else IC[d]
    return G
@njit(cache=True)
def tidy(G):
    """wing skin clean-up: close one-cell pinholes, recolour lone dark cubes that sit in pale membrane"""
    nx,ny,nz=G.shape; O=G.copy(); h=np.zeros(64,np.int32)
    for i in range(1,nx-1):
        for j in range(1,ny-1):
            for k in range(1,nz-1):
                m=G[i,j,k]
                if m==0:
                    if (G[i-1,j,k]>0 and G[i+1,j,k]>0)+(G[i,j-1,k]>0 and G[i,j+1,k]>0)+(G[i,j,k-1]>0 and G[i,j,k+1]>0)<2: continue
                elif not(m==SC1 or m==SC2 or m==CL0 or m==CL1): continue
                h[:]=0; n=0; w=0
                for a in(-1,0,1):
                    for b in(-1,0,1):
                        for c in(-1,0,1):
                            q=G[i+a,j+b,k+c]
                            if q and (a or b or c): h[q]+=1; n+=1; w+=MB0<=q<=MB3
                if m==0 and w>=4: O[i,j,k]=h.argmax()
                elif m and w>=.75*n and n>3: O[i,j,k]=MB0+h[MB0:MB3+1].argmax()
    return O
def crumbs(G,small=8):
    """drop loose bits that broke away from the finger tips"""
    I=np.argwhere(G); a=I.min(0); b=I.max(0)+1; s=G[a[0]:b[0],a[1]:b[1],a[2]:b[2]]; lab,n=ndi.label(s,np.ones((3,3,3)))
    if n>1: c=np.bincount(lab.ravel()); s[(c<small)[lab]&(lab>0)]=0
    return G
class Dragon:
    def __init__(s):
        z=np.load(os.path.join(WORK,'rest.npz')); s.z={k:z[k] for k in z.files}; z=s.z
        # billow weight: strongest midway between two supports
        W=np.zeros((len(z['P']),len(BONES)),np.float32); np.put_along_axis(W,z['B'].astype(int),z['W'],1); s.Wfull=W
        f=[W[:,BI[b]] for b in WING]; rest=W[:,:len(SEG)].sum(1)
        s.bil=(4*f[2]*f[3]+4*f[3]*f[4]+3*f[4]*(f[0]+f[1]+rest)).clip(0,1).astype('f4')*(f[0]+f[1]+f[2]+f[3]+f[4]).clip(0,1)
        s.rip=s.bil*((.14-z['P'][:,2])/.16).clip(0,1); s.rx=z['P'][:,0]*2*np.pi/.23
        s.bi0=np.zeros(len(z['Pi']),np.float32)
        area=1.0; s.per=len(z['P'])*2/ (1.27/VOX**2)   # samples per voxel-face area (mesh area 1.27)
    def voxels(s,pose,eyes=True):
        m,bv,C=matrices(pose); z=s.z; Q=[];QI=[]
        for k in (0,1):
            bl=pose.get('billow',(0,0))[k]; rp=pose.get('ripple',(0,0)); n=C['wn'][k]      # billow + a flutter that runs from root to tip along the trailing edge
            Q.append(skin(z['P'],z['B'],z['W'],m[k],n,(s.bil*bl+s.rip*rp[0]*np.sin(rp[1]+k*1.9-s.rx)).astype('f4'))); QI.append(skin(z['Pi'],z['Bi'],z['Wi'],m[k],bv[k],s.bi0))
        G=splat(np.concatenate(Q),np.concatenate([z['C']]*2),WEIGHT,np.concatenate(QI),np.concatenate([z['Ci']]*2),GRID,s.per*.33,3.,len(NAMES))
        G=crumbs(tidy(G))
        if eyes: s.eyes(G,C,pose)
        return G,C
    def eyes(s,G,C,pose):
        """hand-drawn face detail, stamped on the grid after voxelising so it never smears"""
        Rh=C['head']; blink=pose.get('blink',0); inv=np.linalg.inv(Rh); g=np.arange(-6,7)
        for sx in (1,-1):
            e=(Rh@np.append(A(M.EYE)*A([sx,1,1]),1))[:3]/VOX+ORG; c0=np.floor(e).astype(int)
            I=c0+np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3); I=I[(I>0).all(1)&(I<A(GRID)-1).all(1)]; v=G[tuple(I.T)]; I=I[(v>0)&((v<IC0)|(v>IC3))]
            o=int(np.sign((Rh[:3,:3]@A([sx,0,0]))[0])); sc=M.VOX_HEAD
            # outermost cube of every (y,z) column on this side of the head
            cols={}
            for i,j,k in I:
                if (j,k) not in cols or (i-cols[j,k])*o>0: cols[j,k]=i
            q=A([(i,j,k) for (j,k),i in cols.items()]).reshape(-1,3); l=((q+.5-ORG)*VOX)@inv[:3,:3].T+inv[:3,3]
            # fixed pixel pattern snapped to the grid: same eye in every frame, it only hops with the head
            cj,ck=int(np.floor(e[1])),int(np.floor(e[2])); dj,dk=q[:,1]-cj,q[:,2]-ck
            PE={(1,-2),(1,-1),(0,-2),(0,-1),(0,0),(0,1),(-1,-1),(-1,0),(-1,1)}; PR={(y+a,z+b) for y,z in PE for a in(-1,0,1) for b in(-1,0,1)}-PE
            eye=np.array([(int(y),int(z)) in PE for y,z in zip(dj,dk)]); ring=np.array([(int(y),int(z)) in PR for y,z in zip(dj,dk)]); dz=dk+.5
            if not eye.any(): continue
            x0=int(np.median(q[eye,0]))                  # flat socket: the eye keeps one clean shape while the head moves
            for (i,j,k),ey,rg_,z_ in zip(q,eye,ring,dz):
                if not(ey or rg_): continue
                lid=ey and (blink>=1 or (blink>0 and j-cj==1) or (blink>0 and j==cj and k-ck<0)); lash=j-cj==-2 or (j-cj==-1 and k-ck<-1)
                if ey or z_>0:
                    for x in range(x0+o,x0+5*o,o): G[x,j,k]=0
                    i=x0
                G[i,j,k]=(SC3 if lid else EY0) if ey else (SC0 if blink<1 or lash else SC2)
                if G[i-o,j,k]==0: G[i-o,j,k]=SC0
            # mouth line and nostril: one cube thick, same shape in every frame
            def dot(x,y,z,c):
                w=(Rh@np.array([x*sx,y,z,1.]))[:3]/VOX+ORG; j,k=int(np.floor(w[1])),int(np.floor(w[2])); r=np.nonzero(G[:,j,k])[0]; r=r[abs(r-w[0])<8]
                if len(r):
                    i=r.max() if o>0 else r.min()
                    if G[i,j,k]<BE0: G[i,j,k]=c
            if pose.get('jaw',0)<7:
                for z in np.arange(.402,.470,.003): dot(.02,float(np.interp(z,[.375,.40,.43,.452,.47],[-.050,-.053,-.058,-.064,-.069])),z,SC0)
            dot(.015,-.034,.456,SC0); dot(.015,-.034,.456+.0072,SC0)
    def point(s,C,bone,q): return (C[bone]@np.append(A(q),1))[:3]/VOX+ORG
def wpose(ua,fa,f1,f2,f3,**k): return dict(ua=ua,fa=fa,f1=f1,f2=f2,f3=f3,**k)
def spread(e=8,**k): return wpose((4,e,0),(24,e+2,2),(-14,e+4,3),(-56,e+3,3),(-97,e+1,3),**k)
def neutral(w=None):
    w=w or spread(); L=(6,52,16,58,0)
    return dict(root=dict(pos=(0,0,0),yaw=0,pitch=0,roll=0),spine={},wingR=w,wingL=w,legR=L,legL=L,jaw=0)

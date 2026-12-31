"""Small voxel path tracer (numba).

Integer-grid DDA, orthographic camera, next-event estimation to every flame voxel (so the
fire is a real, moving, volumetric light) and to a soft moon, two diffuse bounces, sky dome.
Primary visibility is exact and noise free: only the lighting is sampled, then cleaned with
an edge-stopping filter that knows the exact face / plane every pixel belongs to.
All values are irradiance-like: outgoing colour = albedo * E.
"""
import numpy as np, numba as nb, math
from numba import njit, prange
INF=1e9

@njit(cache=True,fastmath=True,inline='always')
def dda(V,nx,ny,nz,ox,oy,oz,dx,dy,dz,tmax,emis,skipem):
    """march; returns (hit material or 0, i,j,k, axis, t)"""
    # clip to box
    t0=0.;ax=-1
    for a in range(3):
        o=(ox,oy,oz)[a]; d=(dx,dy,dz)[a]; n=(nx,ny,nz)[a]
        if abs(d)<1e-9:
            if o<0 or o>=n: return 0,0,0,0,0,INF
        else:
            ta=(0-o)/d; tb=(n-o)/d
            if ta>tb: ta,tb=tb,ta
            if ta>t0: t0=ta; ax=a
            if tb<tmax: tmax=tb
    if t0>=tmax: return 0,0,0,0,0,INF
    px=ox+dx*t0; py=oy+dy*t0; pz=oz+dz*t0
    i=min(max(int(math.floor(px)),0),nx-1); j=min(max(int(math.floor(py)),0),ny-1); k=min(max(int(math.floor(pz)),0),nz-1)
    sx=1 if dx>0 else -1; sy=1 if dy>0 else -1; sz=1 if dz>0 else -1
    ix=1/dx if abs(dx)>1e-9 else INF; iy=1/dy if abs(dy)>1e-9 else INF; iz=1/dz if abs(dz)>1e-9 else INF
    tx=((i+(sx>0))-ox)*ix if abs(dx)>1e-9 else INF
    ty=((j+(sy>0))-oy)*iy if abs(dy)>1e-9 else INF
    tz=((k+(sz>0))-oz)*iz if abs(dz)>1e-9 else INF
    ddx=abs(ix); ddy=abs(iy); ddz=abs(iz); t=t0
    while True:
        m=V[i,j,k]
        if m and not (skipem and emis[m]): return m,i,j,k,ax,t
        if tx<ty and tx<tz:
            t=tx; tx+=ddx; i+=sx; ax=0
            if i<0 or i>=nx: break
        elif ty<tz:
            t=ty; ty+=ddy; j+=sy; ax=1
            if j<0 or j>=ny: break
        else:
            t=tz; tz+=ddz; k+=sz; ax=2
            if k<0 or k>=nz: break
        if t>=tmax: break
    return 0,0,0,0,0,INF

def camera(az,el,center,width):
    a,e=math.radians(az),math.radians(el)
    f=np.array([-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),-math.sin(e)])
    r=np.array([math.cos(a),math.sin(a),0.]); u=np.cross(r,f)
    return np.concatenate([np.array(center,float),r,u,f,[width]])

@njit(cache=True,parallel=True,fastmath=True)
def gbuffer(V,emis,cam,W,H,bev,seam):
    nx,ny,nz=V.shape
    mat=np.zeros((H,W),np.uint8); code=np.zeros((H,W),np.int16); pos=np.zeros((H,W,3),np.float32)
    nrm=np.zeros((H,W,3),np.float32); edge=np.ones((H,W),np.float32); dep=np.full((H,W),1e6,np.float32)
    px=cam[12]/W
    fx,fy,fz=cam[9],cam[10],cam[11]
    s3=(-1 if fx>0 else 1,-1 if fy>0 else 1,-1 if fz>0 else 1)
    for y in prange(H):
        for x in range(W):
            a=(x+.5-W/2)*px; b=-(y+.5-H/2)*px
            ox=cam[0]+cam[3]*a+cam[6]*b-fx*300; oy=cam[1]+cam[4]*a+cam[7]*b-fy*300; oz=cam[2]+cam[5]*a+cam[8]*b-fz*300
            m,i,j,k,ax,t=dda(V,nx,ny,nz,ox,oy,oz,fx,fy,fz,1e6,emis,False)
            if not m: continue
            P=(ox+fx*t,oy+fy*t,oz+fz*t); C=(i,j,k); s=s3[ax]
            mat[y,x]=m; dep[y,x]=t
            n=[0.,0.,0.]; n[ax]=s; c=ax*10+(1 if s>0 else 0)*30
            # nearest side of this voxel face
            best=9.; ba=0; bs=1
            for q in (1,2):
                a2=(ax+q)%3; fr=P[a2]-C[a2]
                if fr<best: best=fr;ba=a2;bs=-1
                if 1-fr<best: best=1-fr;ba=a2;bs=1
            if best<max(bev,seam):
                d=[0,0,0]; d[ba]=bs
                I,J,K=i+d[0],j+d[1],k+d[2]
                m1=V[I,J,K] if (0<=I<nx and 0<=J<ny and 0<=K<nz) else 0
                d[ax]+=s; I,J,K=i+d[0],j+d[1],k+d[2]
                m2=V[I,J,K] if (0<=I<nx and 0<=J<ny and 0<=K<nz) else 0
                if emis[m1] and not emis[m]: m1=0
                if emis[m2] and not emis[m]: m2=0
                if m1==0 and m2==0 and best<bev:
                    n[ba]=bs*.75; l=math.sqrt(1+.75*.75); n[ax]/=l; n[ba]/=l
                    c+=1+ba*2+(1 if bs>0 else 0); edge[y,x]=1.16
                elif m1 and m2==0 and best<seam: edge[y,x]=.80 if m1==m else .88
                elif m2 and best<seam: edge[y,x]=.86
            code[y,x]=c+1
            for q in range(3): pos[y,x,q]=P[q]; nrm[y,x,q]=n[q]
    return mat,code,pos,nrm,edge,dep

@njit(cache=True,inline='always')
def h32(a):
    a=np.uint32(a); a^=a>>np.uint32(16); a*=np.uint32(0x7feb352d); a^=a>>np.uint32(15); a*=np.uint32(0x846ca68b); a^=a>>np.uint32(16); return a

@njit(cache=True,fastmath=True,inline='always')
def rnd(base,dim,s):
    # rank-1 lattice (R_d style) sequence, scrambled per pixel & dimension; fixed seed for every frame
    g=(0.8191725134,0.6710436067,0.5497004779,0.4503024506,0.3688763,0.7548776662,0.5698402910,0.6180339887,0.2207440846,0.8566748839,0.7338918566,0.6287067210,0.5385972572,0.4613994)[dim%14]
    u=h32(np.uint32(base)+np.uint32(dim)*np.uint32(0x9E3779B9))*2.3283064365386963e-10+s*g
    return u-math.floor(u)

@njit(cache=True,fastmath=True,inline='always')
def fire(V,emis,L,cdf,px,py,pz,n0,n1,n2,u,v,w,q,rmin2,out):
    nL=len(cdf); nx,ny,nz=V.shape
    if nL==0: return
    lo=0; hi=nL-1
    while lo<hi:
        mid=(lo+hi)>>1
        if cdf[mid]<u: lo=mid+1
        else: hi=mid
    dx=L[lo,0]+v-px; dy=L[lo,1]+w-py; dz=L[lo,2]+q-pz
    r2=dx*dx+dy*dy+dz*dz; r=math.sqrt(r2)+1e-6; dx/=r;dy/=r;dz/=r
    c=dx*n0+dy*n1+dz*n2
    if c<=0: return
    m,_,_,_,_,_=dda(V,nx,ny,nz,px,py,pz,dx,dy,dz,r-.3,emis,True)
    if m: return
    g=c/(r2+rmin2)
    out[0]+=L[lo,3]*g; out[1]+=L[lo,4]*g; out[2]+=L[lo,5]*g

@njit(cache=True,fastmath=True,inline='always')
def moon(V,emis,M,px,py,pz,n0,n1,n2,u,v,out):
    a=u*6.2831853; r=math.sqrt(v)*M[6]
    dx=M[0]+r*(math.cos(a)*M[7]+math.sin(a)*M[10]); dy=M[1]+r*(math.cos(a)*M[8]+math.sin(a)*M[11]); dz=M[2]+r*(math.cos(a)*M[9]+math.sin(a)*M[12])
    l=1/math.sqrt(dx*dx+dy*dy+dz*dz); dx*=l;dy*=l;dz*=l
    c=dx*n0+dy*n1+dz*n2
    if c<=0: return
    nx,ny,nz=V.shape
    m,_,_,_,_,_=dda(V,nx,ny,nz,px,py,pz,dx,dy,dz,1e6,emis,True)
    if m: return
    out[0]+=M[3]*c; out[1]+=M[4]*c; out[2]+=M[5]*c

@njit(cache=True,parallel=True,fastmath=True)
def light(V,emis,alb,mat,code,pos,nrm,L,cdf,M,sky,spp,bounces,seed):
    """L: flame voxels (x,y,z, rgb power / pdf).  returns direct E, indirect E"""
    H,W=mat.shape; nx,ny,nz=V.shape
    D=np.zeros((H,W,3),np.float32); I=np.zeros((H,W,3),np.float32)
    for y in prange(H):
        d=np.zeros(3); g=np.zeros(3); e=np.zeros(3); th=np.zeros(3)
        for x in range(W):
            m0=mat[y,x]
            if m0==0 or emis[m0]: continue
            base=h32(np.uint32(x*73856093)^np.uint32(y*19349663)^np.uint32(seed))
            n=nrm[y,x]; d[:]=0; g[:]=0
            f=(code[y,x]-1)//10%3; sg=1. if (code[y,x]-1)>=30 else -1.
            P0=[float(pos[y,x,0]),float(pos[y,x,1]),float(pos[y,x,2])]; P0[f]+=sg*2e-3
            for s in range(spp):
                px,py,pz=P0[0],P0[1],P0[2]; n0,n1,n2=float(n[0]),float(n[1]),float(n[2])
                e[:]=0
                for w in range(3): fire(V,emis,L,cdf,px,py,pz,n0,n1,n2,rnd(base,0,s*3+w),rnd(base,1,s*3+w),rnd(base,2,s*3+w),rnd(base,3,s*3+w),45.,e)
                for q in range(3): d[q]+=e[q]/3
                moon(V,emis,M,px,py,pz,n0,n1,n2,rnd(base,4,s),rnd(base,5,s),d)
                th[:]=1.; ga=f; gs=sg
                for b in range(bounces):
                    k=6+b*8
                    u1=rnd(base,k,s); u2=rnd(base,k+1,s)*6.2831853; r=math.sqrt(u1); cz=math.sqrt(1-u1)
                    a1=(ga+1)%3; a2=(ga+2)%3
                    v=[0.,0.,0.]; v[ga]=gs*cz; v[a1]=r*math.cos(u2); v[a2]=r*math.sin(u2)
                    m,i,j,kz,ax,t=dda(V,nx,ny,nz,px,py,pz,v[0],v[1],v[2],1e6,emis,True)
                    if m==0:
                        z=v[2]*.5+.5
                        for q in range(3): g[q]+=th[q]*(sky[0,q]*(1-z)+sky[1,q]*z)
                        break
                    P=[px+v[0]*t,py+v[1]*t,pz+v[2]*t]; ga=ax; gs=-1. if v[ax]>0 else 1.
                    P[ax]+=gs*2e-3; px,py,pz=P[0],P[1],P[2]
                    N=[0.,0.,0.]; N[ax]=gs; e[:]=0
                    fire(V,emis,L,cdf,px,py,pz,N[0],N[1],N[2],rnd(base,k+2,s),rnd(base,k+3,s),rnd(base,k+4,s),rnd(base,k+5,s),45.,e)
                    moon(V,emis,M,px,py,pz,N[0],N[1],N[2],rnd(base,k+6,s),rnd(base,k+7,s),e)
                    for q in range(3):
                        th[q]*=alb[m,q]; g[q]+=th[q]*e[q]
            for q in range(3): D[y,x,q]=d[q]/spp; I[y,x,q]=g[q]/spp
    return D,I

@njit(cache=True,parallel=True,fastmath=True)
def atrous(E,g,code,pos,step,sigd,siglum):
    """edge-stopping a-trous pass: only mixes pixels on the very same plane & bevel class"""
    H,W,_=E.shape; out=np.zeros_like(E); kk=(0.375,0.25,0.0625)
    for y in prange(H):
        for x in range(W):
            c=code[y,x]
            if c==0: continue
            ax=(c-1)//10%3; pl=pos[y,x,ax]; w0=0.; a0=0.;a1=0.;a2=0.
            l0=g[y,x,0]*.4+g[y,x,1]*.4+g[y,x,2]*.2
            for j in range(-2,3):
                yy=y+j*step
                if yy<0 or yy>=H: continue
                for i in range(-2,3):
                    xx=x+i*step
                    if xx<0 or xx>=W or code[yy,xx]!=c or abs(pos[yy,xx,ax]-pl)>.02: continue
                    d2=(pos[yy,xx,0]-pos[y,x,0])**2+(pos[yy,xx,1]-pos[y,x,1])**2+(pos[yy,xx,2]-pos[y,x,2])**2
                    w=kk[abs(i)]*kk[abs(j)]*math.exp(-d2/sigd)
                    if siglum>0:
                        l=g[yy,xx,0]*.4+g[yy,xx,1]*.4+g[yy,xx,2]*.2
                        r=(l-l0)/(siglum*(l+l0)+1e-4); w*=math.exp(-r*r)
                    a0+=E[yy,xx,0]*w;a1+=E[yy,xx,1]*w;a2+=E[yy,xx,2]*w;w0+=w
            out[y,x,0]=a0/w0;out[y,x,1]=a1/w0;out[y,x,2]=a2/w0
    return out

def moonvec(d,col,soft):
    d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(d,a)
    return np.concatenate([d,col,[soft],a,b])

def clean(D,code,pos):
    # direct light: shadow edges are found on a pre-blurred guide so grain cannot steer the filter
    g=atrous(D,D,code,pos,1,.35,0.); g=atrous(g,g,code,pos,2,.5,.45)
    for st in (1,2,3,1): D=atrous(D,g,code,pos,st,1.6,.32)
    return D

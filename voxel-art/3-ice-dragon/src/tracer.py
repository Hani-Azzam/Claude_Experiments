"""Voxel renderer (numba): integer-grid DDA through two grids.

 * dragon grid: 1-unit cubes, rebuilt every frame, lit per cube face with a fixed ray set (no noise, nothing to boil)
 * scenery grid: S-unit cubes, periodic along Z, lit once and baked per face, then scrolled
"""
import numpy as np, math
from numba import njit, prange
INF=1e9
@njit(cache=True,fastmath=True,inline='always')
def dda(V,ox,oy,oz,dx,dy,dz,tmax,skip):
    """returns material, cell, axis entered, distance. `skip`: pass through translucent cubes for the first `skip` units"""
    nx,ny,nz=V.shape; t0=0.; ax=1
    ix=1/dx if abs(dx)>1e-9 else INF; iy=1/dy if abs(dy)>1e-9 else INF; iz=1/dz if abs(dz)>1e-9 else INF
    a=(0-ox)*ix; b=(nx-ox)*ix
    if a>b: a,b=b,a
    if a>t0: t0=a; ax=0
    if b<tmax: tmax=b
    a=(0-oy)*iy; b=(ny-oy)*iy
    if a>b: a,b=b,a
    if a>t0: t0=a; ax=1
    if b<tmax: tmax=b
    a=(0-oz)*iz; b=(nz-oz)*iz
    if a>b: a,b=b,a
    if a>t0: t0=a; ax=2
    if b<tmax: tmax=b
    if t0>=tmax: return 0,0,0,0,0,INF
    i=min(max(int(math.floor(ox+dx*t0)),0),nx-1); j=min(max(int(math.floor(oy+dy*t0)),0),ny-1); k=min(max(int(math.floor(oz+dz*t0)),0),nz-1)
    sx=1 if dx>0 else -1; sy=1 if dy>0 else -1; sz=1 if dz>0 else -1
    tx=((i+(dx>0))-ox)*ix if ix!=INF else INF; ty=((j+(dy>0))-oy)*iy if iy!=INF else INF; tz=((k+(dz>0))-oz)*iz if iz!=INF else INF
    ddx=abs(ix); ddy=abs(iy); ddz=abs(iz); t=t0
    while True:
        m=V[i,j,k]
        if m and t>=skip: return m,i,j,k,ax,t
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

def hemi(n):
    """cosine-weighted directions on +Z, one fixed well spread set"""
    i=np.arange(n)+.5; r=np.sqrt(i/n); a=i*2.399963; return np.stack([r*np.cos(a),r*np.sin(a),np.sqrt(1-r*r)],1).astype(np.float32)

@njit(cache=True,fastmath=True,inline='always')
def skyrad(d0,d1,d2,E,o):
    """environment light used for ambient: E rows = zenith, horizon, ground(cloud bounce), sun-side warm, cool camera fill ; E[5]=sun azimuth, E[6]=fill dir"""
    if d1>=0:
        a=math.sqrt(d1)
        for q in range(3): o[q]=E[1,q]*(1-a)+E[0,q]*a
    else:
        a=min(1.,-d1*2.2)
        for q in range(3): o[q]=E[1,q]*(1-a)+E[2,q]*a
    s=max(0.,d0*E[5,0]+d1*E[5,1]+d2*E[5,2]); s=s*s*s
    f=max(0.,d0*E[6,0]+d1*E[6,1]+d2*E[6,2]); f=f*f
    for q in range(3): o[q]+=E[3,q]*s+E[4,q]*f

@njit(cache=True,parallel=True,fastmath=True)
def faces(V,ID,vox,alb,glow,trans,sun,suncol,E,H,lights,nl,cam,rimd):
    """light every cube face that can face the camera. L[id,face]=irradiance"""
    n=len(vox); L=np.zeros((n,6,4),np.float32); L[:,:,3]=-2.; nx,ny,nz=V.shape; nH=len(H)
    of=np.array([[.25,.25],[.75,.25],[.25,.75],[.75,.75],[.5,.5]])
    for v in prange(n):
        o=np.zeros(3); e=np.zeros(3); g=np.zeros(3); c=(int(vox[v,0]),int(vox[v,1]),int(vox[v,2])); m0=V[c[0],c[1],c[2]]
        rim=0.       # back light: is this cube free towards the sun that hangs behind the dragon?
        for r_ in range(len(rimd)):
            if dda(V,c[0]+.5,c[1]+.5,c[2]+.5,rimd[r_,0],rimd[r_,1],rimd[r_,2],1e4,1.01)[0]==0: rim+=1./len(rimd)
        for f in range(6):
            ax=f>>1; s=1 if f&1 else -1; a1=(ax+1)%3; a2=(ax+2)%3
            face=c[ax]+(1 if s>0 else 0)
            if (cam[ax]-face)*s<=0: continue
            nb=[c[0],c[1],c[2]]; nb[ax]+=s
            if 0<=nb[0]<nx and 0<=nb[1]<ny and 0<=nb[2]<nz and V[nb[0],nb[1],nb[2]]: continue
            e[:]=0
            # sun, soft over the face
            ns=sun[ax]*s; vis=0.; T=trans[m0]
            if ns>0:
                for iu in range(5):
                    u=of[iu,0]; w=of[iu,1]
                    p=[0.,0.,0.]; p[ax]=face+s*1e-3; p[a1]=c[a1]+u; p[a2]=c[a2]+w
                    if dda(V,p[0],p[1],p[2],sun[0],sun[1],sun[2],1e4,0.)[0]==0: vis+=.2
                for q in range(3): e[q]+=suncol[q]*ns*vis
            elif T>0:      # light coming through membrane / ice
                p=[c[0]+.5,c[1]+.5,c[2]+.5]
                if dda(V,p[0],p[1],p[2],sun[0],sun[1],sun[2],1e4,2.6)[0]==0:
                    for q in range(3): e[q]+=(suncol[q]*.45+suncol[1]*.55)*T*(-ns*.8+.04)
            # sky + one bounce
            g[:]=0
            for h in range(nH):
                d=[0.,0.,0.]; d[ax]=H[h,2]*s; d[a1]=H[h,0]; d[a2]=H[h,1]
                p=[0.,0.,0.]; p[ax]=face+s*1e-3; p[a1]=c[a1]+.5; p[a2]=c[a2]+.5
                m,i,j,k,a,t=dda(V,p[0],p[1],p[2],d[0],d[1],d[2],70.,0.)
                if m==0:
                    skyrad(d[0],d[1],d[2],E,o)
                    for q in range(3): g[q]+=o[q]
                else:
                    r=[p[0]+d[0]*t,p[1]+d[1]*t,p[2]+d[2]*t]; sg=-1 if d[a]>0 else 1; r[a]+=sg*1e-3; cs=sun[a]*sg; sv=0.
                    if cs>0 and dda(V,r[0],r[1],r[2],sun[0],sun[1],sun[2],1e4,0.)[0]==0: sv=cs
                    fall=min(1.,t/14.)*.45
                    for q in range(3): g[q]+=alb[m,q]*(suncol[q]*sv*.9+(E[0,q]+E[2,q])*.5*fall)+glow[m]*alb[m,q]*1.4
            for q in range(3): e[q]+=g[q]/nH
            for l in range(nl):      # frost-breath glow
                dx=lights[l,0]-c[0]-.5; dy=lights[l,1]-c[1]-.5; dz=lights[l,2]-c[2]-.5; r2=dx*dx+dy*dy+dz*dz; r=math.sqrt(r2)+1e-6
                cs=(dx,dy,dz)[ax]*s/r
                if cs>0:
                    for q in range(3): e[q]+=lights[l,3+q]*(cs*.8+.2)/(r2+90.)
            for q in range(3): L[v,f,q]=e[q]
            L[v,f,3]=rim*(1-.72*min(1.,T*1.1))
    return L

@njit(cache=True,parallel=True,fastmath=True)
def settle(V,ID,vox,trans,L):
    """average the rim light (all cubes) and the see-through light (membranes, ice) over touching cubes: no lone speckles"""
    n=len(vox); nx,ny,nz=V.shape; O=L.copy()
    for v in prange(n):
        i,j,k=int(vox[v,0]),int(vox[v,1]),int(vox[v,2]); T=trans[V[i,j,k]]
        for f in range(6):
            if L[v,f,3]<=-1.: continue
            w=0.;r=0.;a=0.;b=0.;c=0.;wt=0.
            for di in (-1,0,1):
                for dj in (-1,0,1):
                    for dk in (-1,0,1):
                        x=i+di;y=j+dj;z=k+dk
                        if not(0<=x<nx and 0<=y<ny and 0<=z<nz) or not V[x,y,z]: continue
                        u=ID[x,y,z]
                        if L[u,f,3]<=-1.: continue
                        g=2. if (di==0 and dj==0 and dk==0) else 1.
                        w+=g; r+=g*L[u,f,3]
                        if trans[V[x,y,z]]>0: wt+=g; a+=g*L[u,f,0]; b+=g*L[u,f,1]; c+=g*L[u,f,2]
            r/=w; O[v,f,3]=min(r,1.)*min(1.,.25+r*1.1)
            if T>0 and wt>0: O[v,f,0]=a/wt; O[v,f,1]=b/wt; O[v,f,2]=c/wt
    for v in prange(n):
        for f in range(6): O[v,f,3]=max(0.,O[v,f,3])
    return O

@njit(cache=True,parallel=True,fastmath=True)
def bake(V,alb,sun,suncol,E,H,wrap,SN,mix):
    """scenery irradiance per cell & face, periodic in z. wrap[m]: how much light soaks into the material (clouds)"""
    nx,ny,nz=V.shape; L=np.zeros((nx,ny,nz,6,3),np.float32); nH=len(H)
    for i_ in prange(nx):
        i0=np.int64(i_); o=np.zeros(3); g=np.zeros(3)
        for j0 in range(ny):
            for k0 in range(nz):
                m0=V[i0,j0,k0]
                if not m0: continue
                c=(i0,j0,k0)
                for f in range(6):
                    ax=f>>1; s=1 if f&1 else -1; a1=(ax+1)%3; a2=(ax+2)%3; nb=[i0,j0,k0]; nb[ax]+=s
                    if nb[2]<0: nb[2]+=nz
                    if nb[2]>=nz: nb[2]-=nz
                    if 0<=nb[0]<nx and 0<=nb[1]<ny and V[nb[0],nb[1],nb[2]]: continue
                    if nb[1]<0: continue
                    w=wrap[m0]; mx=mix[m0]; n0=SN[i0,j0,k0,0]*mx; n1=SN[i0,j0,k0,1]*mx; n2=SN[i0,j0,k0,2]*mx
                    nn=[n0,n1,n2]; nn[ax]+=s*(1-mx); l=1/math.sqrt(nn[0]**2+nn[1]**2+nn[2]**2+1e-6); nn[0]*=l;nn[1]*=l;nn[2]*=l
                    ns=sun[0]*nn[0]+sun[1]*nn[1]+sun[2]*nn[2]; cs=max(0.,(ns+w)/(1+w)); vis=0.
                    p=[i0+.5,j0+.5,k0+.5]
                    for q_ in range(3): p[q_]+=nn[q_]*(.51+1.3*mx)
                    if mx<.3: p=[i0+.5,j0+.5,k0+.5]; p[ax]+=s*.501
                    pi_,pj_,pk_=int(math.floor(p[0])),int(math.floor(p[1])),int(math.floor(p[2]))%nz
                    if 0<=pi_<nx and 0<=pj_<ny and V[pi_,pj_,pk_]: p=[i0+.5,j0+.5,k0+.5]; p[ax]+=s*.501
                    if cs>0:
                        for u in range(5):
                            q=[p[0],p[1],p[2]]; q[a1]+=(-.3,.3,-.3,.3,0.)[u]; q[a2]+=(-.3,-.3,.3,.3,0.)[u]
                            vis+=.2*(1-pmarch(V,q[0],q[1],q[2],sun[0],sun[1],sun[2],90.,2.5 if w>0 else 0.)[0])
                    g[:]=0
                    for h in range(nH):
                        d=[0.,0.,0.]; d[ax]=H[h,2]*s; d[a1]=H[h,0]; d[a2]=H[h,1]
                        for q_ in range(3): d[q_]=d[q_]*(1-.5*mx)+nn[q_]*.5*mx
                        hit,t=pmarch(V,p[0],p[1],p[2],d[0],d[1],d[2],26.,0.)
                        if hit<.5: skyrad(d[0],d[1],d[2],E,o)
                        else:
                            fall=min(1.,t/12.)*.55+.12
                            for q in range(3): o[q]=(E[0,q]*.6+E[2,q]*.6)*fall
                        for q in range(3): g[q]+=o[q]
                    for q in range(3): L[i0,j0,k0,f,q]=suncol[q]*cs*vis+g[q]/nH
    return L
@njit(cache=True,fastmath=True)
def pmarch(V,ox,oy,oz,dx,dy,dz,tmax,skip):
    """periodic-in-z march -> (hit, t)"""
    nx,ny,nz=V.shape; i=int(math.floor(ox)); j=int(math.floor(oy)); k=int(math.floor(oz))
    ix=1/dx if abs(dx)>1e-9 else INF; iy=1/dy if abs(dy)>1e-9 else INF; iz=1/dz if abs(dz)>1e-9 else INF
    sx=1 if dx>0 else -1; sy=1 if dy>0 else -1; sz=1 if dz>0 else -1
    tx=((i+(dx>0))-ox)*ix if ix!=INF else INF; ty=((j+(dy>0))-oy)*iy if iy!=INF else INF; tz=((k+(dz>0))-oz)*iz if iz!=INF else INF; t=0.
    while t<tmax:
        if j>=ny and dy>=0: return 0.,INF
        if 0<=i<nx and 0<=j<ny and t>=skip and V[i,j,k%nz]: return 1.,t
        if tx<ty and tx<tz: t=tx; tx+=abs(ix); i+=sx
        elif ty<tz: t=ty; ty+=abs(iy); j+=sy
        else: t=tz; tz+=abs(iz); k+=sz
        if j<0: return 1.,t
    return 0.,INF
@njit(cache=True,fastmath=True,inline='always')
def scene(V,top,ox,oy,oz,dx,dy,dz,tmax):
    """periodic scenery, ray in cell units; `top` = max filled height per column, lets us step columns quickly"""
    nx,ny,nz=V.shape; t0=0.; ax=1
    iy=1/dy if abs(dy)>1e-9 else INF
    if oy>=ny:
        if dy>=0: return 0,0,0,0,0,INF
        t0=(ny-oy)*iy+1e-5
    ix=1/dx if abs(dx)>1e-9 else INF; iz=1/dz if abs(dz)>1e-9 else INF
    a=(0-ox)*ix; b=(nx-ox)*ix
    if a>b: a,b=b,a
    if a>t0: t0=a+1e-5; ax=0
    if b<tmax: tmax=b
    if t0>=tmax: return 0,0,0,0,0,INF
    i=min(max(int(math.floor(ox+dx*t0)),0),nx-1); j=int(math.floor(oy+dy*t0)); k=int(math.floor(oz+dz*t0))
    sx=1 if dx>0 else -1; sy=1 if dy>0 else -1; sz=1 if dz>0 else -1
    tx=((i+(dx>0))-ox)*ix if ix!=INF else INF; ty=((j+(dy>0))-oy)*iy if iy!=INF else INF; tz=((k+(dz>0))-oz)*iz if iz!=INF else INF
    ddx=abs(ix); ddy=abs(iy); ddz=abs(iz); t=t0; km=k%nz
    while True:
        if 0<=j<ny and j<top[i,km]:
            m=V[i,j,km]
            if m: return m,i,j,km,ax,t
        if tx<ty and tx<tz:
            t=tx; tx+=ddx; i+=sx; ax=0
            if i<0 or i>=nx: break
        elif ty<tz:
            t=ty; ty+=ddy; j+=sy; ax=1
            if j<0 or (j>=ny and sy>0): break
        else:
            t=tz; tz+=ddz; km+=sz; ax=2
            if km<0: km=nz-1
            elif km>=nz: km=0
        if t>=tmax: break
    return 0,0,0,0,0,INF

@njit(cache=True,fastmath=True,inline='always')
def skycol(d0,d1,d2,K,o):
    """visible sky: K rows 0..5 gradient stops by elevation, 6 sun dir, 7 glow colour, 8 disc colour"""
    e=d1; st=(-.12,.0,.07,.17,.34,.70)
    if e<=st[0]:
        for q in range(3): o[q]=K[0,q]
    elif e>=st[5]:
        for q in range(3): o[q]=K[5,q]
    else:
        for i in range(5):
            if e<st[i+1]:
                a=(e-st[i])/(st[i+1]-st[i]); a=a*a*(3-2*a)
                for q in range(3): o[q]=K[i,q]*(1-a)+K[i+1,q]*a
                break
    c=d0*K[6,0]+d1*K[6,1]+d2*K[6,2]
    if c>0:
        g=.50*c**6+.55*c**40+.8*c**300
        for q in range(3): o[q]+=K[7,q]*g

@njit(cache=True,parallel=True,fastmath=True)
def primary(V,ID,L,alb,glow,org, SV,ST,SL,salb,cell,sorg,shift0,shift1, cam,W,Hh,ss,K,fog,box,seam,sheen):
    out=np.zeros((Hh,W,3),np.float32); hitm=np.zeros((Hh,W),np.float32)
    cp=cam[0]; R=cam[1]; U=cam[2]; F=cam[3]; tf=cam[4,0]
    for y in prange(Hh):
        col=np.zeros(3); sk=np.zeros(3); acc=np.zeros(3)
        for x in range(W):
            acc[:]=0; hm=0.
            for a in range(ss):
                for b in range(ss):
                    q0=a*ss+b; u=(x+(b+.5)/ss-W/2)/(W/2)*tf; v=-(y+(a+.5)/ss-Hh/2)/(W/2)*tf
                    d0=F[0]+R[0]*u+U[0]*v; d1=F[1]+R[1]*u+U[1]*v; d2=F[2]+R[2]*u+U[2]*v
                    l=1/math.sqrt(d0*d0+d1*d1+d2*d2); d0*=l;d1*=l;d2*=l
                    # dragon grid, clipped to its occupied box
                    ox=cp[0]+org[0]; oy=cp[1]+org[1]; oz=cp[2]+org[2]
                    t0=0.;t1=1e9
                    for q in range(3):
                        d=(d0,d1,d2)[q]; o=(ox,oy,oz)[q]
                        if abs(d)<1e-9: d=1e-9
                        A=(box[0,q]-o)/d; B=(box[1,q]-o)/d
                        if A>B: A,B=B,A
                        t0=max(t0,A); t1=min(t1,B)
                    m=0; t=INF
                    if t0<t1:
                        t0=max(0.,t0-.01); m,i,j,k,ax,t=dda(V,ox+d0*t0,oy+d1*t0,oz+d2*t0,d0,d1,d2,t1-t0+.02,0.); t+=t0
                    if m:
                        hm+=1; s=-1 if (d0,d1,d2)[ax]>0 else 1; f=ax*2+(1 if s>0 else 0); id_=ID[i,j,k]
                        P=(ox+d0*t-i,oy+d1*t-j,oz+d2*t-k); c=(i,j,k)
                        ed=1.
                        for w in (1,2):
                            aa=(ax+w)%3; fr=P[aa]
                            for sd in (-1,1):
                                dist=fr if sd<0 else 1-fr
                                if dist<seam:
                                    n=[i,j,k]; n[aa]+=sd; m1=V[n[0],n[1],n[2]]; n[ax]+=s; m2=V[n[0],n[1],n[2]]
                                    if m2: ed*=.90
                                    elif m1: ed*=.90
                                    else: ed*=1.20
                        gl=glow[m]; nv=abs((d0,d1,d2)[ax]); w=L[id_,f,3]*(.80-.45*nv)
                        for q in range(3): col[q]=alb[m,q]*(L[id_,f,q]*ed+gl*2.0)*(1-w)+sheen[q]*w*ed
                    else:
                        # scenery (cells of size `cell`), with shutter blur spread over the AA samples
                        sh=shift0+(shift1-shift0)*(((q0*5)%(ss*ss))+.5)/(ss*ss)
                        gx=(cp[0]-sorg[0])/cell; gy=(cp[1]-sorg[1])/cell; gz=(cp[2]-sorg[2]+sh)/cell
                        m,i,j,k,ax,t=scene(SV,ST,gx,gy,gz,d0,d1,d2,fog[4]/cell)
                        skycol(d0,max(d1,-.02),d2,K,sk)
                        if m:
                            s=-1 if (d0,d1,d2)[ax]>0 else 1; f=ax*2+(1 if s>0 else 0)
                            P=(gx+d0*t,gy+d1*t,gz+d2*t); ed=1.
                            sw=.05; px=t*cell*2*tf/W/cell    # pixel size in cells
                            fade=max(0.,1-px*3.2)
                            if fade>0:
                                for w in (1,2):
                                    aa=(ax+w)%3; fr=P[aa]-math.floor(P[aa])
                                    if fr<sw or fr>1-sw:
                                        n=[i,j,k]; n[aa]+=(-1 if fr<.5 else 1); n[2]%=SV.shape[2]
                                        m1=SV[n[0],n[1],n[2]] if (0<=n[0]<SV.shape[0] and 0<=n[1]<SV.shape[1]) else 0
                                        ed*=1+(( -.07 if m1 else .10))*fade
                            T=t*cell; hy=cp[1]+d1*T
                            fa=1-math.exp(-max(0.,T-fog[0])/fog[1])
                            low=math.exp(-max(0.,hy-fog[2])/fog[3])*.55*(1-math.exp(-T/1400.)); fa=1-(1-fa)*(1-low)
                            cw=math.exp(-T/2200.)*.75
                            for q in range(3): col[q]=salb[m,q]*SL[i,j,k,f,q]*ed*(1-fa)+(sk[q]*(1-cw)+(.13,.13,.34)[q]*cw)*fa
                        else:
                            for q in range(3): col[q]=sk[q]
                            # pixel-stepped sun disc
                            cx=(d0*K[9,0]+d1*K[9,1]+d2*K[9,2]); cy=(d0*K[10,0]+d1*K[10,1]+d2*K[10,2]); cz=d0*K[6,0]+d1*K[6,1]+d2*K[6,2]
                            if cz>0:
                                gu=math.floor(cx/cz/.0125)+.5; gv=math.floor(cy/cz/.0125)+.5
                                if gu*gu+gv*gv<11.5:
                                    for q in range(3): col[q]=K[8,q]
                    for q in range(3): acc[q]+=min(col[q],6.)
            for q in range(3): out[y,x,q]=acc[q]/(ss*ss)
            hitm[y,x]=hm/(ss*ss)
    return out,hitm
def compact(V):
    I=np.argwhere(V); ID=np.zeros(V.shape,np.int32); ID[tuple(I.T)]=np.arange(len(I)); return I.astype(np.int32),ID
def look(pos,target,fov,roll=0.):
    p,t=np.array(pos,float),np.array(target,float); f=t-p; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    c,s=math.cos(roll),math.sin(roll); r,u=r*c+u*s,u*c-r*s
    return np.stack([p,r,u,f,[math.tan(math.radians(fov)/2),0,0]])

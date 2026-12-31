"""Rest model: textured mesh -> straightened, half-body point cloud with skin weights and palette colours.

Only the clean +X half is kept; the other half is its mirror image, so both wings are the good one.
Everything is in mesh units, Y up, head towards +Z. Cached in work/rest.npz.
"""
import numpy as np, trimesh, os, sys
from scipy import ndimage as ndi, sparse as sp
from scipy.sparse.linalg import cg
from scipy.spatial import cKDTree
from palette import *
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE); WORK=os.path.join(ROOT,'work')
VOX=.0084                 # one dragon voxel, in mesh units
A=np.array
# ---- landmarks on the straightened +X half --------------------------------------------------
SPINE_Z=A([.50,.42,.335,.28,.225,.15,.05,-.05,-.13,-.19,-.25,-.31,-.37,-.43,-.50])
SPINE_Y=A([-.055,-.035,-.03,-.03,-.05,-.08,-.085,-.085,-.095,-.112,-.125,-.13,-.12,-.105,-.06])
MIDX=(A([-.5,-.42,-.36,-.30,-.24,-.12,0,.12,.2,.3,.36,.42,.5]),A([.115,.088,.062,.047,.039,.026,.014,.005,-.006,-.016,-.020,-.021,-.023]))
# hinge positions (z) between consecutive spine bones
SEG=['head','neck3','neck2','neck1','chest','pelvis','tail1','tail2','tail3','tail4','tail5','tail6']
HINGE=[.338,.300,.262,.222,.055,-.085,-.150,-.210,-.270,-.330,-.390]; HALF=[.012,.02,.02,.022,.05,.04,.03,.03,.03,.03,.03]
WING=['ua','fa','f1','f2','f3']; LEG=['fl1','fl2','hl1','hl2']
BONES=SEG+WING+LEG+['jaw']; BI={b:i for i,b in enumerate(BONES)}
SH=A([.055,-.005,.115]); EL=A([.132,.088,.118]); WR=A([.212,.180,.158])
K1=A([.315,.245,.137]); T1=A([.468,.293,.058]); C1=A([.500,.265,-.015])
K2=A([.300,.170,.070]); T2=A([.352,.142,-.050]); C2=A([.383,.110,-.080])
K3=A([.222,.105,.050]); T3=A([.215,.045,-.052]); C3=A([.235,.000,-.080])
FL0,FL1,FL2=A([.070,-.085,.175]),A([.090,-.138,.125]),A([.092,-.235,.195])
HL0,HL1,HL2=A([.062,-.085,-.010]),A([.088,-.165,-.105]),A([.110,-.255,-.090])
VOX_HEAD=1.16
JAW=A([0,-.050,.352]); EYE=A([.052,-.017,.392])

def smooth(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def spine_w(z):
    W=np.zeros((len(z),len(SEG))); s=[1-smooth((h-z)/(2*r)+.5) for h,r in zip(HINGE,HALF)]   # s_k ~1 in front of hinge k
    W[:,0]=s[0]
    for k in range(1,len(HINGE)): W[:,k]=np.clip(s[k]-s[k-1],0,1)
    W[:,-1]=1-s[-1]; return W/W.sum(1,keepdims=True)
def seg_d(P,a,b,t0=0,t1=1):
    d=b-a; t=((P-a)@d)/(d@d); q=np.linalg.norm(P-(a+np.clip(t,0,1)[:,None]*d),axis=1); return np.where((t>=t0)&(t<=t1),q,9),t

def load():
    m=trimesh.load(os.path.join(ROOT,'raw/dragon_sam.glb'),force='scene').to_geometry()
    P,fi=trimesh.sample.sample_surface(m,3000000,seed=0)[:2]
    b=trimesh.triangles.points_to_barycentric(m.triangles[fi],P); uv=(m.visual.uv[m.faces[fi]]*b[...,None]).sum(1)
    im=np.array(m.visual.material.baseColorTexture.convert('RGB')); H,W=im.shape[:2]
    C=im[np.clip(((1-uv[:,1]%1)*H).astype(int),0,H-1),np.clip((uv[:,0]%1*W).astype(int),0,W-1)]
    P=P.copy(); P[:,0]-=np.interp(P[:,2],*MIDX)
    ln=np.interp(P[:,2],[.352,.375,.40,.43,.452,.455,.50],[-.052,-.052,-.055,-.060,-.066,-.071,-.073]); k=(P[:,2]>.36)&(P[:,1]<ln)      # shorter chin, reads as a jaw and not a beak
    P[k,1]=ln[k]+(P[k,1]-ln[k])*np.interp(P[k,2],[.36,.40,.46],[1,.85,.62])
    P[:,0]*=np.interp(P[:,2],[.405,.45,.48],[1,.84,.76]); return P,C.astype(float),m.face_normals[fi]

def build():
    P,C,N=load(); h=VOX/2.4; lo=A([-.56,-.34,-.52]); dim=np.ceil((A([.56,.34,.52])-lo)/h).astype(int)
    g=np.zeros(dim,bool); ix=((P-lo)/h).astype(int); g[tuple(ix.T)]=1
    cl=ndi.binary_closing(g,iterations=2); lab,n=ndi.label(~cl); solid=lab!=lab[0,0,0]; solid|=g
    inner=ndi.binary_erosion(solid,iterations=1)
    cx=lambda I:(I+.5)*h+lo
    keep=P[:,0]>=0; P,C,N=P[keep],C[keep],N[keep]
    I=np.argwhere(solid); X=cx(I); k=X[:,0]>=-h; I,X=I[k],X[k]
    print('solid cells (half)',len(X),'surface samples',len(P))
    # ---- constraints: bones painted into the solid, then harmonic diffusion through the body ----
    nb=len(BONES)-1; fix=np.zeros(len(X),bool); W=np.zeros((len(X),nb))
    ay=np.interp(X[:,2],SPINE_Z[::-1],SPINE_Y[::-1]); r=np.hypot(X[:,0],X[:,1]-ay)
    rad=np.interp(X[:,2],[-.5,-.4,-.25,-.12,-.05,.05,.15,.22,.3,.34,.36,.5],[.1,.1,.06,.045,.035,.04,.035,.04,.05,.05,.09,.2])
    wingish=(X[:,0]>.06)&(X[:,1]>-.03)&(X[:,2]<.25)
    k=(r<rad)&~wingish; W[k,:len(SEG)]=spine_w(X[k,2]); fix|=k
    k=(X[:,2]>.352)&(X[:,1]<.1); W[k]=0; W[k,0]=1; fix|=k
    def bone(name,a,b,R,t0,t1):
        d,t=seg_d(X,a,b,t0,t1); k=(d<R)&~fix; W[k,BI[name]]=1; fix[k]=1
    bone('ua',SH,EL,.022,.38,.86); bone('fa',EL,WR,.022,.16,.80)
    bone('f1',WR,K1,.03,.32,1); bone('f1',K1,T1,.03,0,1); bone('f1',T1,C1,.03,0,1.2)
    bone('f2',WR,K2,.012,.35,1); bone('f2',K2,T2,.014,0,1); bone('f2',T2,C2,.03,0,1.3)
    bone('f3',WR,K3,.012,.30,1); bone('f3',K3,T3,.014,0,1); bone('f3',T3,C3,.03,0,1.3)
    bone('fl1',FL0,FL1,.03,.25,.75); bone('fl2',FL1,FL2,.045,.25,1.6)
    bone('hl1',HL0,HL1,.04,.3,.75); bone('hl2',HL1,HL2,.05,.25,1.6)
    ID=-np.ones(np.array(solid.shape),int); ID[tuple(I.T)]=np.arange(len(X))
    r_,c_,v_=[],[],[]
    for d in [(a,b,c) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) if (a,b,c)>(0,0,0)]:
        J=I+A(d); ok=((J>=0)&(J<A(solid.shape))).all(1); j=np.full(len(I),-1); j[ok]=ID[tuple(J[ok].T)]; q=j>=0
        w=1/np.sqrt(sum(x*x for x in d)); r_+=[np.nonzero(q)[0],j[q]]; c_+=[j[q],np.nonzero(q)[0]]; v_+=[np.full(2*q.sum(),w)]
    Adj=sp.csr_matrix((np.concatenate(v_),(np.concatenate(r_),np.concatenate(c_))),shape=(len(X),)*2)
    ncomp,comp=sp.csgraph.connected_components(Adj); good=np.isin(comp,np.unique(comp[fix])); fr=np.nonzero(~fix&good)[0]; fx=np.nonzero(fix)[0]
    L=sp.diags(np.asarray(Adj.sum(1)).ravel())-Adj; Lff=L[fr][:,fr]; B=-L[fr][:,fx]@W[fx]
    D=sp.diags(1/Lff.diagonal())
    for q in range(nb):
        if abs(B[:,q]).max()==0: continue
        s,info=cg(Lff,B[:,q],rtol=1e-4,maxiter=1500,M=D); W[fr,q]=s
    bad=~good
    if bad.any(): W[bad]=W[good][cKDTree(X[good]).query(X[bad])[1]]
    W=np.clip(W,0,1); W/=W.sum(1,keepdims=True)
    # ---- jaw: hand-placed cut along the mouth line
    def jawmask(Q):
        z,y=Q[:,2],Q[:,1]; line=np.interp(z,[.352,.375,.40,.43,.452,.455,.50],[-.052,-.052,-.055,-.060,-.066,-.071,-.073]); return (z>.352)&(y<line),line
    def finish(Q,Wq):
        jm,_=jawmask(Q); Wj=np.zeros((len(Q),1)); a=smooth((Q[:,2]-.350)/.012)*jm
        Wj[:,0]=Wq[:,0]*a; Wq=Wq.copy(); Wq[:,0]*=1-a; return np.hstack([Wq,Wj])
    T=cKDTree(X); d,j=T.query(P,k=4); w=1/(d+1e-4); w/=w.sum(1,keepdims=True); WP=(W[j]*w[...,None]).sum(1)
    WP=finish(P,WP)
    kin=inner[tuple(I.T)]&(X[:,0]>=0); Xi,Wi=X[kin],finish(X[kin],W[kin])
    col=paint(P,C,N,WP); ci=paint_inner(Xi); near=col[cKDTree(P).query(Xi)[1]]; ci=np.where((ci==MO0)|(ci==MO1),ci,near)
    # teeth: little bone columns hidden inside the opposite jaw while the mouth is closed
    TZ=A([.392,.412,.432,.452,.462]); mouth=lambda z:np.interp(z,[.352,.375,.40,.43,.452,.455,.50],[-.052,-.052,-.055,-.060,-.066,-.071,-.073])
    g3=np.stack(np.meshgrid(*[np.linspace(-.5,.5,6)]*3,indexing='ij'),-1).reshape(-1,3); tp,tw=[],[]
    for n,(z0,bn,ln) in enumerate([(.388,'head',1.5),(.408,'head',1.5),(.428,'head',1.5),(.450,'head',2.6),(.398,'jaw',1.4),(.418,'jaw',1.4),(.440,'jaw',2.0)]):
        k=(abs(P[:,2]-z0)<.006)&(abs(P[:,1]-mouth(z0))<.007); lip=np.percentile(P[k,0],80); sg=-1 if bn=='head' else 1
        q=g3*A([.9,ln,.9])*VOX+A([lip-.85*VOX,mouth(z0)+sg*ln*.5*VOX,z0]); w=np.zeros((len(q),len(BONES))); w[:,BI[bn]]=1; tp.append(q); tw.append(w)
    # claws: three per paw, small bone wedges
    for bn,zz,yy,xs in (('fl2',.226,-.262,(.064,.092,.120)),('hl2',-.050,-.2785,(.086,.114,.142))):
        for x0 in xs:
            for m_,(dz,dy,s_) in enumerate(((-1.4,1.6,1.3),(-.6,.6,1.2),(.3,0,1.15),(1.3,-.6,1.0))):
                q=g3*s_*VOX+A([x0,yy+dy*VOX,zz+dz*VOX]); w=np.zeros((len(q),len(BONES))); w[:,BI[bn]]=1; tp.append(q); tw.append(w)
    ntc=sum(map(len,tp)); hp,hw,hc=horns(); tp.append(hp); tw.append(hw)
    tp=np.concatenate(tp); Xi=np.concatenate([Xi,tp]); Wi=np.concatenate([Wi,np.concatenate(tw)]); ci=np.concatenate([ci,np.full(ntc,CL1,np.uint8),hc])
    def pack(Wq,k=5):
        o=np.argsort(-Wq,1)[:,:k]; v=np.take_along_axis(Wq,o,1); v/=v.sum(1,keepdims=True); return o.astype('u1'),v.astype('f4')
    b1,w1=pack(WP); b2,w2=pack(Wi); os.makedirs(WORK,exist_ok=True)
    np.savez(os.path.join(WORK,'rest.npz'),P=P.astype('f4'),B=b1,W=w1,C=col,Pi=Xi.astype('f4'),Bi=b2,Wi=w2,Ci=ci,N=N.astype('f4'))
    print('interior',len(Xi),'colours used',np.unique(col)); return

def horns():
    """two long swept ice horns and a hard brow ridge, modelled here because the mesh horns were short and merged with the crest"""
    rng=np.random.default_rng(3); tp,tw,tc=[],[],[]
    def spike(pts,rad,cols):
        pts=A(pts); d=np.linalg.norm(np.diff(pts,axis=0),axis=1); s=np.r_[0,np.cumsum(d)]/d.sum(); n=26000; t=rng.random(n); b=rng.normal(size=(n,3)); b*=(rng.random(n)**(1/3)/np.linalg.norm(b,axis=1))[:,None]
        c=np.stack([np.interp(t,s,pts[:,q]) for q in range(3)],1); r=np.interp(t,np.linspace(0,1,len(rad)),rad)*VOX; tp.append(c+b*r[:,None]); w=np.zeros((n,len(BONES))); w[:,0]=1; tw.append(w)
        tc.append(A(cols,np.uint8)[(t*len(cols)).astype(int).clip(0,len(cols)-1)])
    t=np.linspace(0,1,9)[:,None]; a,b,c=A([.043,.030,.352]),A([.066,.078,.312]),A([.100,.120,.225]); spike((1-t)**2*a+2*t*(1-t)*b+t*t*c,(2.6,2.4,2.0,1.4,.65),(IC0,IC0,IC1,IC1,IC2,IC2,IC3,IC3))
    a,b,c=A([.056,-.004,.352]),A([.074,.012,.325]),A([.100,.018,.272]); spike((1-t)**2*a+2*t*(1-t)*b+t*t*c,(1.9,1.8,1.4,.7),(IC0,IC1,IC2,IC3))
    spike([(.057,.013,.364),(.055,.006,.388),(.050,-.002,.404)],(1.2,1.2,1.0),(SC0,SC0,SC0))
    return np.concatenate(tp),np.concatenate(tw),np.concatenate(tc)
def rgb2hsv(c):
    c=c/255.; mx=c.max(1);mn=c.min(1);d=mx-mn+1e-9; h=np.where(mx==c[:,0],((c[:,1]-c[:,2])/d)%6,np.where(mx==c[:,1],(c[:,2]-c[:,0])/d+2,(c[:,0]-c[:,1])/d+4))*60
    return h,d/(mx+1e-9),mx

def paint(P,C,N,W):
    """palette index per surface sample. Decided once per rest-pose cell so colour is glued to the skin."""
    cell=np.floor(P/VOX).astype(int); key=(cell[:,0]+200)*1000000+(cell[:,1]+200)*1000+(cell[:,2]+200)
    u,inv=np.unique(key,return_inverse=True); cnt=np.bincount(inv)
    mean=lambda a:np.bincount(inv,a)/cnt
    Cm=np.stack([mean(C[:,q]) for q in range(3)],1); Pm=np.stack([mean(P[:,q]) for q in range(3)],1); Nm=np.stack([mean(N[:,q]) for q in range(3)],1)
    # classes voted per sample, then per cell
    h,s,v=rgb2hsv(C); L=C@A([.3,.59,.11])
    cry=(h>165)&(h<203)&(s>.45)&(v>.50)
    bone=(s<.28)&(L>95)
    wingw=W[:,[BI[b] for b in WING]].sum(1); x,y,z=P.T
    kind=np.zeros(len(P),int)           # 0 scale 1 crystal 2 pale(belly/claw)
    
    axy=np.interp(z,SPINE_Z[::-1],SPINE_Y[::-1])
    okc=((z<.40)&(z>.29)&((y>.012)|((x>.030)&(z<.375)&(z>.30))))|((x<.024)&(y>axy+.028)&(z<.24))|((z<-.355))|((z>.075)&(z<.112)&(y<-.10)&(x>.06)&(x<.13))
    thumb=(np.linalg.norm(P-A([.232,.185,.205]),axis=1)<.036); tip=np.zeros(len(P),bool)
    for t,c in((T1,C1),(T2,C2),(T3,C3)): tip|=(np.linalg.norm(P-(t+c)/2,axis=1)<.030)&((P-t)@(c-t)>-.0001)
    kind[cry&okc]=1; kind[bone&((wingw<.35)|thumb|tip)&~((z<-.355))]=2
    fc=mean(kind==1); fb=mean(kind==2); K=np.zeros(len(u),int); K[fc>.40]=1; K[fb>.5]=2
    X,Y,Z=Pm.T; ww=mean(wingw); hd=mean(W[:,BI['head']]+W[:,BI['jaw']]); legw=mean(W[:,[BI[b] for b in LEG]].sum(1))
    ay=np.interp(Z,SPINE_Z[::-1],SPINE_Y[::-1]); out=np.full(len(u),SC2,np.uint8); cz=np.floor(Pm/VOX+1e-6).astype(int)
    def dist(*segs):
        d=np.full(len(u),9.)
        for a,b in segs: d=np.minimum(d,seg_d(Pm,a,b)[0] if False else np.linalg.norm(Pm-(a+np.clip(((Pm-a)@(b-a))/((b-a)@(b-a)),0,1)[:,None]*(b-a)),axis=1))
        return d
    # scales: dark along the back, brighter on the flanks, overlapping-scale checker
    hgt=(Y-ay); lum=mean(L); body=(ww<.5)
    ramp=2.35-hgt*12+(lum-105)/60.; tile=((cz[:,2]+2*(cz[:,1]%2))%4==0)&(cz[:,1]%2==0); ramp-=tile*.45
    ramp=np.where(legw>.5,ramp-.1+(Y+.18)*2,ramp); sc=A([SC0,SC1,SC2,SC3,SC4])
    out[:]=sc[np.clip(np.round(ramp),0,4).astype(int)]
    # head: lighter, cleaner
    k=hd>.5; r2=2.3+(Z-.40)*10-(Y+.03)*7; out[k]=sc[np.clip(np.round(r2[k]),1,4).astype(int)]
    # wing: arm and finger bones dark, membrane light with a gradient to the trailing edge
    db=dist((SH,EL),(EL,WR),(WR,K1),(K1,T1)); df=dist((WR,K2),(K2,T2),(WR,K3),(K3,T3)); dw=np.linalg.norm(Pm-WR,axis=1)
    k=ww>=.45; g=np.round(1.75+(dw-.13)*7+((cz[:,0]+cz[:,2])%2)*.12).clip(0,3).astype(int); out[k]=A([MB0,MB1,MB2,MB3])[g[k]]
    k=(ww>=.45)&(db<.027); out[k]=np.where(Nm[k,1]>.2,SC2,SC1)
    k=(ww>=.45)&(df<.0115); out[k]=SC1
    k=(ww>.3)&(Z>.190)&(X>.195); K[k]=2
    # legs: light outside, dark inside, a crease where they meet the body
    k=(legw>.62)&(ww<.3); s_=np.round(2.55+Nm[:,0]*1.05+Nm[:,1]*.35+(lum-105)/110.).clip(1,4).astype(int); out[k]=sc[s_[k]]
    k=(legw>.30)&(legw<=.62)&(ww<.3); out[k]=np.where(Nm[k,0]>.75,SC2,SC1)
    # crystals: facets by height
    k=K==1; q=np.zeros(len(u)); q[:]=.35+(Y-ay)*11+Nm[:,1]*.8+((cz[:,0]+cz[:,1])%3==0)*.5
    out[k]=A([IC0,IC1,IC2,IC3])[np.clip(np.round(q[k]),0,3).astype(int)]
    # crest between the horns stays darker, with a dark gap at the horn roots, so the two horns read on their own
    k=(K==1)&(hd>.5)&(Z>.29)&(Z<.40)&(Y>.012); c_=k&(X<.026); out[c_]=np.where(Y[c_]>.055,IC1,IC0); g_=k&(X>=.022)&(X<.034); out[g_]=SC0
    k=k&(X>=.034); out[k]=np.where(Y[k]<.035,IC0,IC1)
    # pale: claws and belly plates
    k=(K==2); cl=k&(ww>.3)&(legw<.3); be=k&~cl&(hd<.5)&(Y<ay+.01)
    plate=(np.floor((Z+.5)/(VOX*4)*1.0).astype(int)); edge=(cz[:,2]%4==0)
    out[be]=np.where(edge[be],BE0,np.where((np.abs(X[be])<.022),BE2,BE1)); out[cl]=np.where(((cz[cl].sum(1))%3)==0,CL0,CL1)
    jw=mean(W[:,BI['jaw']]); k=(jw>.3)&(Nm[:,1]<-.35)&(X<.034); out[k]=np.where(cz[k,2]%3==0,BE0,BE1)
    k=(hd>.5)&(Z>.392)&(Z<.440)&(X<.007)&(Y>-.03); out[k]=SC2
    # drop one-cell colour specks on the scales: they are what flickers when the skin slides through the world grid
    tr=cKDTree(cz); sc_=np.isin(out,sc); nb=tr.query_ball_point(cz[sc_],1.8); ids=np.nonzero(sc_)[0]
    for _ in range(3):
        new=out.copy()
        for i,q in zip(ids,nb):
            c=np.bincount(out[q],minlength=len(NAMES))
            if c[out[i]]<=max(3,.30*len(q)): c[[n for n in range(len(NAMES)) if n not in sc]]=0; new[i]=c.argmax()
        out=new
    return out[inv]
def paint_inner(X):
    out=np.full(len(X),SC1,np.uint8); line=np.interp(X[:,2],[.352,.40,.43,.452,.50],[-.052,-.055,-.060,-.066,-.073])
    k=(X[:,2]>.345)&(np.abs(X[:,1]-line)<.03); out[k]=MO0; out[k&(X[:,1]<line)&(X[:,0]<.014)]=MO1; return out
if __name__=='__main__': build()

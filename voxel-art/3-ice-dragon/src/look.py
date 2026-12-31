import trimesh,numpy as np,sys
from PIL import Image
m=trimesh.load(sys.argv[1],force='scene').to_geometry() if hasattr(trimesh.Scene,'to_geometry') else trimesh.load(sys.argv[1],force='mesh')
print('verts',len(m.vertices),'faces',len(m.faces),'extents',m.extents.round(3),'bounds',m.bounds.round(3).tolist(),'watertight',m.is_watertight,type(m.visual).__name__)
cc=m.split(only_watertight=False); print('components',len(cc),sorted([len(c.faces) for c in cc])[::-1][:8])
np.random.seed(0); P,fi=trimesh.sample.sample_surface(m,1500000)[:2]; n=m.face_normals[fi]
v=m.visual
if hasattr(v,'uv') and v.uv is not None:
    b=trimesh.triangles.points_to_barycentric(m.triangles[fi],P); uv=(v.uv[m.faces[fi]]*b[...,None]).sum(1); mat=v.material; im=getattr(mat,'baseColorTexture',None) or mat.image; t=np.array(im.convert('RGB')); print('texture',t.shape)
    C=t[np.clip(((1-uv[:,1]%1)*t.shape[0]).astype(int),0,t.shape[0]-1),np.clip((uv[:,0]%1*t.shape[1]).astype(int),0,t.shape[1]-1)].astype(float)
else: C=np.asarray(v.vertex_colors)[m.faces[fi],:3].mean(1).astype(float)
P=(P-m.bounds.mean(0))/m.extents.max()
def view(yaw,pitch,S=420):
    c,s=np.cos(yaw),np.sin(yaw); x=P[:,0]*c+P[:,2]*s; z=-P[:,0]*s+P[:,2]*c; cp,sp=np.cos(pitch),np.sin(pitch); y=P[:,1]*cp-z*sp; d=P[:,1]*sp+z*cp
    nx=n[:,0]*c+n[:,2]*s; nz=-n[:,0]*s+n[:,2]*c; nzz=n[:,1]*sp+nz*cp; sh=.55+.45*np.abs(nzz)
    u=((x*.88+.5)*S).astype(int); w=((.5-y*.88)*S).astype(int); o=np.argsort(d); im=np.full((S,S,3),225,np.uint8); k=(u>=0)&(u<S)&(w>=0)&(w<S); o=o[k[o]]; im[w[o],u[o]]=(C[o]*sh[o,None]).clip(0,255); return im
h=np.pi/2; V=[view(0,.0),view(h,0),view(2*h,0),view(0,h*.98),view(.7,.4),view(-.7,.4)]
Image.fromarray(np.vstack([np.hstack(V[:3]),np.hstack(V[3:])])).save(sys.argv[2])

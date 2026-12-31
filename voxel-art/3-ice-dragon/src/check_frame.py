"""does the whole dragon stay inside the picture? projects every cube of every frame"""
import numpy as np,motion as Mo,rig,json,os
D=rig.Dragon(); r=[]
for f in range(Mo.N):
    t=f/Mo.FPS; G,C=D.voxels(Mo.pose(t)); I=np.argwhere(G)+.5-rig.ORG; c=Mo.camera(t); v=I-c[0]; z=v@c[3]; k=360/c[4,0]; x=360+k*(v@c[1])/z; y=360-k*(v@c[2])/z; r.append((x.min(),x.max(),y.min(),y.max(),len(I),k/np.median(z)))
r=np.array(r); print('left margin',r[:,0].min(),'at',r[:,0].argmin(),'right',720-r[:,1].max(),'at',r[:,1].argmax(),'top',r[:,2].min(),'at',r[:,2].argmin(),'bottom',720-r[:,3].max(),'at',r[:,3].argmax())
print('voxels',r[:,4].min(),r[:,4].max(),'px per voxel',r[:,5].min().round(2),r[:,5].max().round(2),'width px median',np.median(r[:,1]-r[:,0]),'max',(r[:,1]-r[:,0]).max(),'min',(r[:,1]-r[:,0]).min())
print('x range by 12f',[(int(a),int(b)) for a,b in r[::12,:2]])

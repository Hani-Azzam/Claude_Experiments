"""measured checks on the finished files"""
import numpy as np,os,subprocess,json,sys
from PIL import Image
import final,render,motion as Mo,rig,breath
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F=[np.array(Image.open(f'{R}/work/frames/{i:04d}.png')).astype(int) for i in range(Mo.N)]
d=np.array([np.abs(F[(i+1)%Mo.N]-F[i]).mean() for i in range(Mo.N)]); print('mean abs step: loop seam %.2f, neighbours %.2f %.2f, median %.2f, max %.2f at %d'%(d[-1],d[-2],d[0],np.median(d),d.max(),d.argmax()))
S=render.Stage(); a=final.frame(S,Mo.T); print('frame rendered at t=T vs frame 0: max pixel difference',np.abs(a.astype(int)-F[0]).max())
b=final.frame(S,50/Mo.FPS); print('frame 50 rendered again: max difference',np.abs(b.astype(int)-F[50]).max(),'(deterministic, no noise)')
for f in('ice-dragon.mp4','ice-dragon.gif'):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames:format=duration,size','-of','json',f'{R}/{f}'],capture_output=True,text=True).stdout); print(f,j['streams'][0],j['format'])
h=open(f'{R}/ice-dragon.mp4','rb').read(64000); print('faststart',h.find(b'moov')<h.find(b'mdat') if h.find(b'mdat')>0 else h.find(b'moov')>0)

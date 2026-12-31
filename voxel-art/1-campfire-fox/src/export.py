"""python3 export.py vox                -> fox.vox, scene.vox
   python3 export.py media FRAMES_DIR   -> mp4, gif, poster from the rendered 720p frames"""
import sys,os,struct,subprocess,shutil,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def write_vox(path,v):
    import scene as S
    n=np.argwhere(v>0); lo=n.min(0); hi=n.max(0)+1; v=v[lo[0]:hi[0],lo[1]:hi[1],lo[2]:hi[2]]; n=np.argwhere(v>0)
    def ch(i,c,k=b''): return i+struct.pack('<ii',len(c),len(k))+c+k
    xyzi=struct.pack('<i',len(n))+np.concatenate([n,v[v>0][:,None]],1).astype(np.uint8).tobytes()
    pal=np.zeros((256,4),np.uint8); pal[:,3]=255; m=len(S.SRGB); pal[:m-1,:3]=S.SRGB[1:]          # palette slot i holds colour index i+1
    st=lambda t:struct.pack('<i',len(t))+t.encode()
    mats=b''.join(ch(b'MATL',struct.pack('<ii',i,4)+b''.join(st(a)+st(b) for a,b in(('_type','_emit'),('_weight','1'),('_emit','0.6'),('_flux','2')))) for i in np.nonzero(S.EMIS)[0] if (v==i).any())
    body=ch(b'SIZE',struct.pack('<iii',*v.shape))+ch(b'XYZI',xyzi)+ch(b'RGBA',pal.tobytes())+mats
    open(path,'wb').write(b'VOX '+struct.pack('<i',150)+ch(b'MAIN',b'',body)); print(path,v.shape,len(n),'voxels')
def vox():
    import scene as S, action as A
    V,_,_=A.frame(0); write_vox(OUT+'/scene.vox',V)
    F=S.Vol(); p=A.pose(0); info=A.fox(F,0,p); A.arms(F,0,p,info); v=F.v
    v[(v==S.ID['stick'])|(v==S.ID['stick2'])]=0; write_vox(OUT+'/fox.vox',v)
def media(d):
    run=lambda *a:subprocess.run(['ffmpeg','-y','-loglevel','error',*a],check=True)
    run('-framerate','12.5','-i',d+'/%03d.png','-vf','fps=25,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow','-crf','16','-x264-params','aq-mode=3:aq-strength=1.0:deblock=-1,-1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',OUT+'/campfire-fox.mp4')
    g=int(os.environ.get('GIF','480')); b=os.environ.get('DITHER','bayer:bayer_scale=3')
    run('-framerate','12.5','-i',d+'/%03d.png','-filter_complex',f'scale={g}:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=full:max_colors=255[p];[b][p]paletteuse=dither={b}:diff_mode=rectangle','-loop','0',OUT+'/campfire-fox.gif')
    shutil.copy(d+'/%03d.png'%int(os.environ.get('POSTER','24')),OUT+'/poster.png')
if __name__=='__main__': vox() if sys.argv[1]=='vox' else media(sys.argv[2])

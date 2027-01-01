"""python3 make.py [look]  ->  ../../assets/level1.png + level1.json ; with look also an enlarged sheet in work/level/art"""
import sys, json, time
from tools import *
import things_build as TB, importlib
AS=os.path.join(HERE,'../../assets/'); WK=os.path.join(HERE,'../../work/level/art/')
ZONE=dict(op=0,cl=0,bo=0)
def enc(o): return int(o) if isinstance(o,np.integer) else float(o)
def main():
    t=time.time(); S.clear(); mods=[importlib.import_module(m) for m in ('zone1','zone2','zone3','zone4','zone5','zone6','common') if os.path.exists(os.path.join(HERE,m+'.py'))]
    for m in mods:
        m.draw(); print(m.__name__,round(time.time()-t,1),'s')
        if hasattr(m,'boughs'): m.boughs()
    A,J=TB.pack(1024); used=set(int(i) for i in np.unique(A))-{255}; save(A,AS+'level1.png')
    json.dump(dict(note='scenery of level one; same form as things.json. frames: x,y,w,h in level1.png; the pixel ax,ay of the frame lies on the position. Never flip. Written by src/level_art/make.py',sprites=J),open(AS+'level1.json','w'),separators=(',',':'),default=enc)
    print(len(J),'pieces',A.shape[1],'x',A.shape[0],os.path.getsize(AS+'level1.png')//1024,'KB',os.path.getsize(AS+'level1.json')//1024,'KB json; colours not in the world palette:',sorted(u for u in used if u>=249 or u in range(34,40)) or 'none',f'{time.time()-t:.1f} s')
if __name__=='__main__': main()

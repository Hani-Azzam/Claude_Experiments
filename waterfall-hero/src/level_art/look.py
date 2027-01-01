"""python3 look.py out.png zone name [name..]  : pieces enlarged, in the colours of a zone (0..11 of palette.zone_bases)"""
import sys; from tools import *; from PIL import Image
def load(f):
    J=json.load(open(f+'.json')); J=J.get('sprites',J); a=np.array(Image.open(f+'.png')); return {n:dict(frames=[a[y:y+h,x:x+w] for x,y,w,h in s['frames']],**{k:v for k,v in s.items() if k!='frames'}) for n,s in J.items()}
import json
if __name__=='__main__':
    out,z,*names=sys.argv[1:]; D=load(os.path.join(HERE,'../../assets/level1')); k=int(os.environ.get('K','3'))
    import fnmatch; L=[n for n in D if any(fnmatch.fnmatch(n,p) for p in names)]; S.clear(); S.update({n:D[n] for n in L}); sheet(L,out,k,int(os.environ.get('WD','520')),zone=int(z))

"""python3 make.py [street far sky things json]   paints the city of level two into assets/city-*.png, city.png + .json, palette-two.json
   python3 make.py look 3 /some/where.png          one piece of the street, 2x, for the eye"""
import sys,os,json,subprocess
from multiprocessing import Pool
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,'../../assets/')
open(os.path.join(HERE,'places.json'),'w').write(subprocess.check_output(['node','-e',"const {TWO}=require('%s');process.stdout.write(JSON.stringify({ground:TWO.ground,water:TWO.water,platforms:TWO.platforms,thief:TWO.thief,lamps:TWO.lamps}))"%os.path.join(HERE,'../game/levels/level-two.js')]).decode())
import numpy as np
from PIL import Image
import kit
def save(im,name):
    """numbers of the table, 255 = clear"""
    a=np.where(im<0,255,im).astype(np.uint8); i=Image.fromarray(a,'P'); pal=np.zeros((256,3),np.uint8); pal[:kit.NWORLD]=kit.P[:kit.NWORLD]; pal[255]=(255,0,255); i.putpalette(pal.tobytes()); i.save(A+name+'.png',optimize=True); print(name,a.shape[::-1],os.path.getsize(A+name+'.png')//1024,'KB')
def rgb(im): return np.where((im<0)[...,None],np.array([150,190,210]),kit.P[np.maximum(im,0)]).astype(np.uint8)
if __name__=='__main__':
    w=sys.argv[1:] or ['street','far','sky','things','json']
    if w[0]=='look':
        import street
        a,b,im,_=street.piece(int(w[1])); i=Image.fromarray(rgb(im)); i.resize((i.width*2,i.height*2),0).save(w[2]); print(a,b); sys.exit()
    if 'street' in w:
        import street
        with Pool(3) as p: q=p.map(street.piece,range(len(street.PIECES)))
        S=np.full((424,street.END),-1,int); live=[]
        for a,b,im,l in q: S[:,a:b]=im; live+=l
        save(S[:320],'city-street'); save(S[320:],'city-under'); json.dump(live,open(os.path.join(HERE,'alive.json'),'w'))
    if 'far' in w or 'sky' in w: [q.wait() for q in [subprocess.Popen([sys.executable,os.path.join(HERE,'far.py'),k],env=dict(os.environ,CITY_W=str(n))) for k,n in (('sky',860),('far',1960),('near',2960)) if ('sky' if k=='sky' else 'far') in w]]
    if 'things' in w or 'json' in w:
        import things
        im,J=things.build(); save(im,'city'); C=[[int(v) for v in c] for c in kit.P[:kit.NWORLD]]; json.dump({'colours':C,'sprites':J,'alive':json.load(open(os.path.join(HERE,'alive.json')))},open(A+'city.json','w'),separators=(',',':')); print('city.json',len(J),'things',os.path.getsize(A+'city.json')//1024,'KB')
    if 'json' in w:
        f=A+'palette-two.json'; old=json.load(open(f)); names={k:[i,8 if i<kit.N8 else len(kit.HAZ[k])] for k,i in kit.IDX.items()}; C=[[int(v) for v in c] for c in kit.P[:kit.NWORLD]]
        acc={'cloth and flags':names['VER'],'fruit, lamps, fire, what is worth something':names['SAF'],'the quiet third, small':names['ULT'],'light of the kiln':names['EMB'],'flames':names['FIR']}
        json.dump({'name':'V1 A few bright things','note':'made by src/city_art/make.py from themes.py. colours: the table of the city, number i is number 512 + i in the picture. names: first colour and length of each ramp (ramps of 8: 0-3 shade, 4-7 sun). accents: the few strong colours. kit: these numbers of the old table (0 to 255, letters, dust, jars) look like this by day','names':names,'accents':acc,'kit':old['kit'],'colours':C},open(f,'w'),separators=(',',':')); print('palette-two.json',len(C),'colours')

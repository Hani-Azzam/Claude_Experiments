"""peek.py layers | peek.py view out.png scale camx,camy,vw,vh ... : look at things"""
import sys, view, numpy as np
from PIL import Image
def main():
    L=view.loadall()
    if sys.argv[1]=='layers':
        o=[]
        for k,cx in (('sky',3500),('far',3500),('hills',1100),('mid',2400)):
            f=L[k]; p=view.PL.turned(view.PL.at(cx),0)[f]; p[f==255]=(90,40,90)
            for i in range(0,f.shape[1],1500): q=p[:,i:i+1500]; o.append(np.pad(q,((0,0),(0,1500-q.shape[1]),(0,0))))
        Image.fromarray(np.vstack(o)).save('../work/l.png'); return
    try: import sprites; S=sprites.placer()
    except Exception as e: S=None; print('no sprites',e)
    out,sc=sys.argv[2],int(sys.argv[3]); ims=[]
    for a in sys.argv[4:]:
        x,y,w,h=map(int,a.split(',')); f=view.compose(L,x,y,w,h,S); ims.append(np.kron(view.rgbview(f,x+w/2),np.ones((sc,sc,1),np.uint8)))
    H=max(i.shape[0] for i in ims); Image.fromarray(np.hstack([np.pad(i,((0,H-i.shape[0]),(0,8),(0,0))) for i in ims]).astype(np.uint8)).save(out)
main()

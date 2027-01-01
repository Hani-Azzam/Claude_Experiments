"""Exports everything the game needs and the overview pictures. build.py data | map | zones | anim"""
import sys, json, math, numpy as np, os
from PIL import Image
import layout as Y, palette as PL, view, sprites as SP
from paint import save
A,WK,ROOT=view.A,view.WK,os.path.join(view.A,'..')
def rects(mask,v):
    """exact cover of mask==v by rectangles"""
    m=(mask==v).copy(); out=[]
    H,W=m.shape
    for x in range(W):
        y=0
        while y<H:
            if m[y,x]:
                y1=y
                while y1<H and m[y1,x]: y1+=1
                x1=x+1
                while x1<W and m[y:y1,x1].all() and (y==0 or not m[y-1,x1]) and (y1==H or not m[y1,x1]): x1+=1
                m[y:y1,x:x1]=False; out.append([x,y,x1-x,y1-y]); y=y1
            else: y+=1
    return out
def data():
    M=Y.masks(); im=Image.fromarray(M,'P'); im.putpalette([0,0,0,255,255,255,80,220,120]+[0]*759); im.save(f'{A}/collision.png',optimize=True)
    T=[SP.Y_top(x) for x in range(Y.W)]
    R=rects(M,1); O=[dict(x=l['x0'],y=l['top'],kind=l['kind']) for l in Y.ledges]
    camx=list(range(0,Y.W+1,40))
    lv=dict(name='Down the moonlit river',w=Y.W,h=Y.H,spawn=Y.spawn,goal=dict(Y.goal,gate=dict(x=Y.goal['x'],y=Y.goal['y']+2)),physics=Y.PHYS,
     zones=Y.zones,solids=R,oneway=O,moonstones=[dict(x=s['x0'],y=s['y'],w=s['x1']-s['x0'],period=s['period'],on=s['on'],phase=s['phase'],warn=.75,lantern=s['lantern']) for s in Y.stones],
     lilies=[dict(x=s['x0'],y=s['y'],w=s['x1']-s['x0'],sink_after=s['sink_after'],back_after=s['back_after']) for s in Y.lilies],logs=Y.logs,water=Y.water,wind=Y.wind,
     lanterns=[dict(l,y=SP.Y_top(l['x'])) for l in Y.lanterns],petals=Y.petals,ambient=[dict(a,y=SP.Y_top(a['x'])+1 if a['kind']=='frog' else a['y']) for a in Y.ambient],fireflies=Y.fireflies,
     secrets=[dict(name='behind the first fall',x0=88,x1=110),dict(name='the low tunnel under the cavern lantern',x0=1804,x1=1884),dict(name='the knot hole of the hollow pine',x0=2772,x1=2806),dict(name='the high spur over the great falls',x0=3556,x1=3588)],
     camera=dict(hints=[dict(x0=0,x1=230,cam_y=78,why='opening shot: the original picture; ease back to the normal rule over 80 px')],sideways=dict(view_h=[180,200],view_w=[320,420],fox_screen_x=.375,cam_y='clamp(foot_y-128,0,320-view_h), eased; hold still while the fox jumps from and to the same ground',lookahead_px=36),
      upright=dict(view_w=[176,192],view_h=320,fox_screen_x=.36,lookahead_px=30,cam_y=0)),
     parallax=dict(x=view.FX,y=view.FY,note='layer source x = floor(camx*x[k]); source y = floor(R + (camy-R)*y[k]) with R=0.6*(320-view_h); world and front layers use 1; order: sky, moon, far, hills, mid, world, moonpath, sprites, front, fg'),
     moon=dict(keys=[dict(cx=k[0],r=k[1],sx=k[2],y_upright=k[3],y_sideways=k[4]) for k in view.MOONK],note='cx = camera centre in world px; sx = screen x as a share of the view width (first key: fixed 52 px); interpolate; radius rounded to a whole number = frame moon_<r>'))
    json.dump(lv,open(f'{A}/level.json','w'),indent=None,separators=(',',':'))
    json.dump(dict(loop_ms=PL.LOOP_MS,cycles=PL.cyc,names=PL.names,transparent=255,free=[PL.FREE0,254],zone_palettes=[dict(x=x,colours=[[int(round(v)) for v in c] for c in b]) for x,b in PL.ZB],
      note='palette for camera centre x: mix the two neighbouring zone_palettes linearly; then for every cycle and i<length: q=(i-ms/loop_ms*length*turns_per_loop) mod length, colour[start+i]=mix(base[start+floor(q)],base[start+(floor(q)+1)%length],frac(q))'),open(f'{A}/palette.json','w'),separators=(',',':'))
    import moon; 
    for r in range(12,49): SP.reg(f'moon_{r}',[moon.disc(r)],int(r*1.28)+2,int(r*1.28)+2)
    a,j=SP.pack(1024); save(a,f'{A}/sprites.png'); json.dump(j,open(f'{A}/sprites.json','w'),separators=(',',':'))
    # check: rectangles really equal the mask
    q=np.zeros_like(M)
    for x,y,w,h in R: q[y:y+h,x:x+w]=1
    assert ((q==1)==(M==1)).all(); print(len(R),'solid rects',len(O),'one-way',a.shape,{f:os.path.getsize(f'{A}/{f}')//1024 for f in sorted(os.listdir(A))})
def wide():
    import layers; layers.STR=True; L=view.loadall(); f=np.zeros((320,4800),np.uint8); import moon
    view.blit(f,layers.sky().im,0,0); moon.draw(f,12,52,78); moon.draw(f,48,4452,132)
    for g in (layers.far,layers.hills,layers.mid): view.blit(f,g().im,0,0)
    view.blit(f,L['world'],0,0)
    q=SP.S['moonpath_48']; t=np.full(f.shape,255,np.uint8); SP.stamp(t,q['frames'][0],4452-q['ax'],227); m=(t!=255)&SP.water(f); f[m]=t[m]
    SP.placer(.6,('sit',40,232,0,False),True,'open' if len(sys.argv)>2 else True,False)(f,0,0); view.blit(f,L['front'],0,0); return f,L
def colour(f,ms=0):
    o=np.zeros(f.shape+(3,),np.uint8)
    for x in range(0,f.shape[1],8): o[:,x:x+8]=PL.turned(PL.at(x+4),ms)[f[:,x:x+8]]
    return o
def maps():
    f,L=wide(); g=L['fg']; X=np.arange(4800); w=np.full(f.shape,255,np.uint8); c=g[:,40:40+4800]     # foreground hem, shifted as seen from the middle of a screen
    edge=[0]      # cut the plants where two neighbouring camera views happen to look alike, so that no step shows
    for z in range(300,4800,300): edge.append(min(range(z-110,z+110),key=lambda b:(g[250:,int((z-150)*1.2)+b-(z-150)+np.arange(-2,3)]!=g[250:,int((z+150)*1.2)+b-(z+150)+np.arange(-2,3)]).sum()))
    edge.append(4800)
    for i,(a0,b0) in enumerate(zip(edge,edge[1:])): m0=150+i*300; q=np.arange(a0,b0); w[:,a0:b0]=g[:,np.clip(int(m0*1.2)+q-m0,0,g.shape[1]-1)]
    k=np.where(w!=255); f2=f.copy(); m=w!=255; m[:290,250:]=False; f2[m]=w[m]; a=colour(f2); Image.fromarray(a).save(f'{ROOT}/level-map.png',optimize=True); return a
def zones():
    a=np.array(Image.open(f'{ROOT}/level-map.png')); R=[np.kron(a[:,z['x0']:z['x1']],np.ones((3,3,1),np.uint8)) for z in Y.zones]; w=max(r.shape[1] for r in R); o=np.zeros((sum(r.shape[0]+24 for r in R),w,3),np.uint8); y=0
    for r in R: o[y:y+960,:r.shape[1]]=r; y+=984
    Image.fromarray(o).save(f'{WK}/zones.png',optimize=True)
if __name__=='__main__':
    for c in sys.argv[1:2]: dict(data=data,map=maps,zones=zones)[c]()

"""python3 things_build.py : draws everything, packs assets/things.png + things.json, writes work/world/atlas.png and checks the result"""
import json, time, things_art as T
from things_core import *
W='../work/world/'; AS='../assets/'
ALLOWED=set(range(6,13))|set(range(14,34))|set(range(40,100))|set(range(196,249))
def maps():
    wet=np.arange(256); 
    for s,t in (([7,8,9,10,11,12],[6,7,8,9,11,12]),([16,17,18,19],[16,16,17,19]),([211,212,213,214,227],[211,211,212,213,214]),([28,29,30,31],[28,28,29,30]),([230,231],[231,232])): wet[s]=t
    hot=np.arange(256)
    for s,t in (([6,7,8,9,10,11,12],[28,28,29,213,214,227,32]),([16,17,18,19],[17,18,19,32]),([20,21,22,23],[28,28,29,29]),([211,212,213,214,227],[28,213,214,227,32]),([28,29,30,31],[29,30,31,32]),([215,216,217],[216,217,231])): hot[s]=t
    cold=np.arange(256)
    for s,t in (([6,7,8,9,10,11,12],[215,215,215,216,216,217,230]),([16,17,18,19],[215,216,17,217]),([20,21,22,23],[215]*4),([211,212,213,214,227],[215,215,216,232,217]),([28,29,30,31],[215,216,232,217])): cold[s]=t
    flash=np.full(256,230); flash[[6,7,20,21,22,23,28,211,212,215,16]]=217; out=dict(wet=wet,char=T.CM.astype(int),hot=hot,cold=cold,flash=flash)
    for m in out.values(): m[255]=255
    return {k:[int(i) for i in v] for k,v in out.items()}
def pack(width=1024):
    """every sprite is cut to the smallest box that holds all its frames, so it keeps one anchor and put() works as it is; equal pictures are stored once"""
    it=[]
    for n,s in S.items():
        boxes=[]
        for f in s['frames']: m=f!=255; y=np.flatnonzero(m.any(1)); x=np.flatnonzero(m.any(0)); boxes.append((x[0],y[0],x[-1]+1,y[-1]+1) if len(y) else (s['ax'],s['ay'],s['ax']+1,s['ay']+1))
        # put() knows one anchor per sprite, so all frames of a sprite share one box size
        x0,y0,x1,y1=[g(b[i] for b in boxes) for i,g in enumerate((min,min,max,max))]; s['box']=(int(x0),int(y0),int(x1),int(y1))
        for i,f in enumerate(s['frames']): bx=s['box']; it.append((n,i,f[bx[1]:bx[3],bx[0]:bx[2]],bx))
    seen={}; uniq=[]
    for n,i,f,b in it:
        k=(f.shape,f.tobytes())
        if k not in seen: seen[k]=None; uniq.append((k,f))
    uniq.sort(key=lambda q:(-q[1].shape[0],-q[1].shape[1])); sky=[0]*width; H=0        # skyline packing
    for k,f in uniq:
        h,w=f.shape; best=None; x=0
        while x+w<=width:
            y=max(sky[x:x+w]); 
            if best is None or y<best[1]: best=(x,y)
            x+=1 if w<20 else 3
        x,y=best; seen[k]=(x,y)
        for q in range(x,min(width,x+w+1)): sky[q]=y+h+1
        H=max(H,y+h)
    A=np.full((H,width),255,np.uint8)
    for k,f in uniq: x,y=seen[k]; A[y:y+f.shape[0],x:x+f.shape[1]]=f
    J={}
    for n,s in S.items(): J[n]={k:v for k,v in s.items() if k not in('frames','box')}; J[n]['frames']=[]; J[n]['ax']=s['ax']-s['box'][0]; J[n]['ay']=s['ay']-s['box'][1]
    for n,i,f,b in it: x,y=seen[f.shape,f.tobytes()]; J[n]['frames'].append([x,y,f.shape[1],f.shape[0]])
    return A,J
def lonely(a):
    m=a!=255; p=np.pad(m,1).astype(int); k=sum(p[1+dy:p.shape[0]-1+dy,1+dx:p.shape[1]-1+dx] for dx in(-1,0,1) for dy in(-1,0,1) if dx or dy); return int((m&(k==0)).sum())
def light_check():
    """in every step of every turning solid the upper left half must be brighter than the lower right half"""
    P=turned(base(),0).astype(float).mean(1); bad=[]; n=0; low=9
    for k,s in S.items():
        if 'turn' not in s or k.split('_')[0] not in('slab48','slab28','rock12','rock20','rock34','post','log','jar','raft44','pine','shroom','lamp') or any(q in k for q in('burn','char','_crack')) or s['frames'][0].shape[0]<14: continue
        for i,f in enumerate(s['frames']):
            m=f!=255; y,x=np.nonzero(m); d=(x-x.mean())+(y-y.mean()); v=P[f[m]]; 
            if (d<-1).sum()<8 or (d>1).sum()<8: continue
            r=v[d<-1].mean()/v[d>1].mean(); n+=1; low=min(low,r)
            if r<1: bad.append((k,i,round(r,2)))
    return n,bad
def main():
    t=time.time(); T.draw_all(); bad=[n for n,p in T.FIT if not fits(n,p)]; A,J=pack(); used=set(int(i) for i in np.unique(A))-{255}
    save(A,AS+'things.png')
    def enc(o):
        if isinstance(o,np.integer): return int(o)
        if isinstance(o,np.floating): return float(o)
        raise TypeError(type(o))
    angs={str(n):angles(n) for n in (8,16,32)}; angs['half16']=[t_ for t_ in angles(32) if t_<180]
    solid=[n for n in S if n.split('_')[0] in('slab48','slab28','rock12','rock20','rock34','post','raft44','log','jar','wall','soft')]
    lone={n:sum(lonely(f) for f in S[n]['frames']) for n in solid}; lone={k:v for k,v in lone.items() if v}
    for s in J.values():
        if 'turn' in s: s['angles']=str(s['turn'])
        if 'half' in s: s['angles']='half16'
    free=dict(always=[34,35,36,37,38,39],after_remap=[i for i in range(173,196,2)]+[i for i in range(101,120,2)],remap={str(i):i-1 for i in list(range(173,196,2))+list(range(101,120,2))})
    kit=dict(water=dict(pool='pool_tile repeats every 96 x 64 in world coordinates; pool_top: take column x%96 and draw it at the height of the wave, ay=1',fall='fall_tile repeats every 48 x 128; column = (x-x0)%48, row = y%128; fall_edge_l/_r (repeat every 128) on both rims; fall_foot at the water line; fall_cut: leave out the water inside ellipse hole[i] (rx, ry, sheared by slope) and draw the frame over it'),ground=dict(width=96,top_depth=56,fill=64))
    json.dump(dict(note='frames: x,y,w,h in things.png; the pixel ax,ay of the frame lies on the position of the thing. For centred things ax,ay is the pixel right below the centre (the centre is its upper left corner). Never flip.',angles=angs,free_colours=free,maps=maps(),kit=kit,sprites=J),open(AS+'things.json','w'),separators=(',',':'),default=enc)
    import os
    from PIL import Image
    q=Image.fromarray(rgb(A,(24,40,66))); q.resize((q.width*2,q.height*2),0).save(W+'atlas.png')
    print(f'{len(S)} sprites, {sum(len(s["frames"]) for s in S.values())} frames, picture {A.shape[1]} x {A.shape[0]}, png {os.path.getsize(AS+"things.png")//1024} KB, json {os.path.getsize(AS+"things.json")//1024} KB, {time.time()-t:.1f} s')
    print('pieces that do not refill their whole:',bad or 'none',f'({len(T.FIT)} checked)'); print('colours used:',sorted(used)); print('colours outside the agreed ones:',sorted(used-ALLOWED) or 'none'); print('lonely pixels in solid things:',lone or 'none')
    n,l=light_check(); print(f'light from the upper left: {n-len(l)} of {n} turning frames brighter on that side; not:',l[:14])
if __name__=='__main__': main()

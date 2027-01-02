"""python3 pack.py [people] [thief]  ->  assets/people.png + .json, assets/thief.png + .json (the format of docs/level-two.md). preview: python3 pack.py see NAME ... -> contact sheets in work/level2/build/people"""
import sys,json,os,time; from tween import *; from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); AS=os.path.join(HERE,'../../assets/'); OUTD=os.path.join(HERE,'../../work/level2/build/people/'); os.makedirs(OUTD,exist_ok=True)
def pack(name,S,extra):
    """S: sprite -> dict(fr=[(right, left or None)], ms, loop, ...)"""
    used=set(); cells=[]
    for n,s in S.items():
        for side in (0,1):
            if s['fr'][0][side] is None: continue
            for i,f in enumerate(s['fr']):
                c=f[side]; ys,xs=np.nonzero(c!=255); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; a=c[y0:y1,x0:x1]; used|=set(np.unique(a[a!=255]).tolist()); ax,ay=s.get('at',(GX,GY)); cells.append((n+('_l' if side else ''),i,a,int(ax-x0),int(ay-y0)))
    used=sorted(used); lut=np.full(256,255,np.uint8)
    for i,u in enumerate(used): lut[u]=i
    W=1024; x=y=h=0; pos={}; seen={}; order=sorted(range(len(cells)),key=lambda i:(-cells[i][2].shape[0],cells[i][0],cells[i][1]))
    for i in order:
        a=cells[i][2]; k=(a.shape,a.tobytes())
        if k in seen: pos[i]=seen[k]; continue
        if x+a.shape[1]>W: x=0; y+=h; h=0
        pos[i]=seen[k]=(x,y); h=max(h,a.shape[0]); x+=a.shape[1]
    px=np.full((y+h,W),255,np.uint8); J=dict(colours=[list(map(int,P.c[u])) for u in used],**extra,sprites={})
    J['ramps']={r:[used.index(P(r,j)) if P(r,j) in used else -1 for j in range(P.n[r])] for r in P.r if any(P(r,j) in used for j in range(P.n[r]))}
    for i,(n,f,a,ax,ay) in enumerate(cells):
        x,y=pos[i]; px[y:y+a.shape[0],x:x+a.shape[1]]=lut[a]; s=J['sprites'].setdefault(n,dict(ax=0,ay=0,frames=[])); s['frames'].append([x,y,a.shape[1],a.shape[0],ax,ay])
    for n,s in S.items():
        for m in (n,n+'_l'):
            if m in J['sprites']: J['sprites'][m].update({k:v for k,v in s.items() if k not in('fr','sew','at')}); J['sprites'][m]['loop']=s.get('loop',0)
    im=Image.fromarray(px,'L').convert('L'); im=Image.frombytes('P',im.size,im.tobytes()); im.putpalette(sum([list(map(int,P.c[u])) for u in used],[])+[0,0,0]*(255-len(used))+[255,0,255]); im.save(AS+name+'.tmp.png',optimize=True,bits=8); os.replace(AS+name+'.tmp.png',AS+name+'.png'); json.dump(J,open(AS+name+'.json','w'),separators=(',',':')); print(name,px.shape,len(cells),'pictures',len(used),'colours',os.path.getsize(AS+name+'.png')//1024,'KB',os.path.getsize(AS+name+'.json')//1024,'KB json')
def see(S,names,out,k=3,side=0,cols=12):
    T=P.table(); rowsI=[]
    for n in names:
        fs=[f[side] if f[side] is not None else f[0] for f in S[n]['fr']]
        for a in range(0,len(fs),cols):
            im=Image.new('RGB',(cols*62,66),(112,122,134)); im.paste((84,92,106),(0,58,cols*62,66))
            for i,c in enumerate(fs[a:a+cols]):
                r=np.zeros((*c.shape,4),np.uint8); m=c!=255; r[m,:3]=T[c[m]]; r[m,3]=255; g=Image.fromarray(r).crop((GX-31,GY-58,GX+31,GY+8)); im.paste(g,(i*62,0),g)
            rowsI.append(im)
    im=Image.new('RGB',(cols*62,66*len(rowsI)))
    for i,r in enumerate(rowsI): im.paste(r,(0,66*i))
    im.resize((im.width*k,im.height*k),0).save(OUTD+out)
def make(what):
    if what=='thief':
        import thief_moves as M; S={**M.thief(),**M.keeper()}; P.c[P('cap',0):P('cap',0)+4]=[rgb(h) for h in TH_RED()]; return S,dict(cloth=M.rule('b1'),cloth_still=M.rule('b1s'),still=['thief_b_'+m for m in sorted(M.STILL)],sew={n:s['sew'] for n,s in S.items() if 'sew' in s},note='sew: for every picture [sew x, y, head x, y, back] from his feet, looking right. cloth: rules for Cap while he runs, jumps, falls; cloth_still: for the moves in "still", the cap lies flat and its end hangs down his neck')
    import people_moves as M; S,extra=M.people(); return S,extra
def TH_RED(): import thief as TH; return TH.CAPS['b1']['red'].split()
if __name__=='__main__':
    a=sys.argv[1:]; t=time.time()
    if a and a[0]=='see':
        import pickle; f=OUTD+a[1]+'.pkl'; new_=not os.path.exists(f) or any(os.path.getmtime(os.path.join(HERE,q))>os.path.getmtime(f) for q in os.listdir(HERE) if q.endswith('.py'))
        if new_: pickle.dump(make(a[1]),open(f,'wb'))
        S,e=pickle.load(open(f,'rb')); names=[n for n in S if any(n.startswith(q) for q in a[3:])] if a[3:] else list(S); see(S,names,a[2]); print(len(S),names[:40])
    else:
        for w in a or ['people','thief']: S,e=make(w); import pickle; pickle.dump((S,e),open(OUTD+w+'.pkl','wb')); pack(w,S,e); print(round(time.time()-t),'s')

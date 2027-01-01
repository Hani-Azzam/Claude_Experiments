"""Zone 1, the pool: the well-known waterfall picture taken apart. Its own program is run step by step, so cliff, falling water, glitter and foam are its very pixels."""
from tools import *
def parts():
    t=open(os.path.join(orig.SRC,'p2_falls.py')).read(); t=t[:t.index('# shrine lantern')]; sys.path.insert(0,orig.SRC); g={'__name__':'orig','__file__':os.path.join(orig.SRC,'p2_falls.py')}
    marks=['# cliff: stretched','# the falls: every column','# ledge mid-fall','m=np.zeros((H,W),bool)\nfor y in range(150,186)','for x in range(CX-4,CX+11)','# mossy ledge tops','# pines on cliff top','# pool, ripples','gl=(Y>BASE+4)','for y in range(BASE-9,BASE+9):   # foam','# banks: stones at both sides']
    i=[t.index(m) for m in marks]+[len(t)]; exec(compile(t[:i[0]],'o','exec'),g); im=g['im']; out={}
    im[:]=CL; cliff=im.copy(); fall=im.copy(); last=im.copy()
    for k,m in enumerate(marks):
        im[:]=cliff if k!=8 and k!=9 else last; was=im.copy(); exec(compile(t[i[k]:i[k+1]],'o','exec'),g); d=im!=was
        if k in (0,3,5): cliff=im.copy()
        elif k in (1,2,4): fall[d]=im[d]
        elif k==7: last=im.copy()
        elif k in (8,9): a=np.full_like(im,CL); a[d]=im[d]; out[k]=a; last=im.copy()
        elif k==10: a=np.full_like(im,CL); a[d]=im[d]; out['stones']=a
    return cliff,fall,out[8],out[9],out['stones']
WL=195; CX=74       # water line and middle of the fall in the picture
def draw():
    cliff,fall,glit,foam,stones=parts(); c=cliff.copy(); c[WL+2:]=CL
    # the far left foot of the cliff runs into the water
    piece('op_cliff',c,CX,WL)
    piece('op_fall',fall[WL-98:WL+2,CX-22:CX+23],0,0,note='LV.falls art: x0 = middle - 22, x1 = middle + 23, y0 = water line - 98')
    piece('op_foot',foam,CX,WL); piece('op_glitter',glit,30,WL)
    # the cliff to the right of the picture
    L=stage(); w=L; x0,x1=150,364; top=Z.curve([150,168,196,232,262,274,300,312,334,364],[112,108,98,88,96,118,124,160,172,262],x0,x1,5,3,9)
    Z.cliff(x0,x1,top,np.array([264+4*math.sin(x*.07) for x in range(x0,x1)]),bias=-1.0,seed=21,fade=lambda X,Q:-np.clip((Q-170)/80,0,1)*.7+np.clip((X-262)/50,0,1)*.35,vines=.24)
    for a,b,q in ((262,142,3),(210,150,5)):
        for y in range(118,232):
            if w.D[y,a%8]<.8: w.px(a+int(1.5*math.sin(y*.11)),y,WD+int(y*.8+q)%16)
        w.px(a,y,MI)
    tp=[int(t)-239 for t in top]; cut('op_massif',L,(150,70,368,268),150,239,pines=[[x-150,int(top[x-150])-239+3,h] for x,h in ((176,34),(187,26),(199,40),(212,30),(226,44),(240,33),(252,24),(284,26),(297,19),(322,17))],edge=tp)
    # the stones left and right of the pool; solid, feet on the moss
    for nm,st,wd in (('op_bank_l',((4,196,17,9,1),(24,199,9,5,2),(-22,197,22,10,3),(-44,198,16,11,8),(-8,206,20,8,9),(-34,208,22,9,11),(13,207,14,6,12)),None),('op_bank_r',((140,194,20,13,3),(116,199,13,7,4),(164,193,18,13,5),(184,198,16,11,6),(150,206,22,9,7),(176,208,20,9,10),(128,207,12,5,13)),None)):
        L=stage(360,256); o=80
        for a in sorted(st,key=lambda a:a[1]): L.boulder(a[0]+o,a[1],a[2],a[3],a[4],3 if a[1]<200 else 2,0. if a[1]<200 else -.35)
        for a in st:
            if a[1]>204: L.ring(a[0]+o,a[1]+a[3]*.5,a[2]*1.03,a[3]*.55)
        ys,xs=np.nonzero(L.im!=CL); b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); ax={'op_bank_l':33+o,'op_bank_r':103+o}[nm]; im=L.im[b[1]:b[3],b[0]:b[2]]; piece(nm,im.copy(),ax-b[0],WL-b[1],top=tops_of(im,WL-b[1],deep=16),note='anchor: the side towards the pool, water line')
    q=orig.load()['P_LANT'].copy(); a=np.full_like(q,CL); m=(q>=LG)&(q<LW+6); m[:208]=False; a[m]=q[m]; piece('op_gold',a[200:244,100:140].copy(),19,WL-200,note='the lantern in the water: x of the lantern, water line; near')
    L=stage(90,24)
    for q in ((14,10,6,3,6),(60,13,5,2.6,5)): L.boulder(*q); L.ring(q[0],q[1]+q[3]*.5,q[2]*1.05,q[3]*.6)
    cut('op_stones',L,(0,0,90,24),14,8)
    # the old trunk that frames the left side
    L=stage(200,330); o=60; P=lambda *p:[(x+o,y+14) for x,y in p]
    L.limb(P((3,262),(5,200),(1,150),(6,96),(2,40),(8,-12)),15,11,seed=4,bias=-1.0,mossy=.45); L.limb(P((4,112),(14,100),(24,99)),5,1.5,seed=6,bias=-.8); L.limb(P((2,74),(-10,62),(-24,60)),5,1.5,seed=7,bias=-.9)
    for d in (-1,1): L.limb(P((3,250),(3+d*9,259),(3+d*18,263)),6,2,seed=5,bias=-1.,mossy=.5)
    for a in ((6,30,30,15,11,-.9),(22,58,17,8,12,-.7),(4,84,16,8,13,-1.),(24,97,11,5,14,-.8),(-20,18,24,11,15,-1.1),(-24,58,15,7,16,-.9)): L.leaves(a[0]+o,a[1]+14,*a[2:])
    cut('op_trunk',L,(0,0,140,278),3+o,276)
    # landmark: the leaning cloud pine, without the boughs that one can stand on
    L=stage(); Z.bigpine([(505,200),(500,170),(511,138),(503,104),(512,74),(506,54)],17,5,[],8,
        branches=[([(502,176),(484,176),(470,174)],7,3),([(507,140),(480,147),(456,150)],7,2.5),([(506,120),(530,112),(552,113)],6,2),([(508,92),(486,84),(474,85)],5,2)],behind=[(520,104,30,12,20,-1.0),(500,66,26,14,21,-1.0)])
    for a in ((540,108,25,10,22),(561,117,14,6,23),(472,82,20,9,24),(507,52,27,13,25),(524,78,18,8,26),(500,128,12,6,27)): L.leaves(*a)
    for d in (-1,1): L.limb([(505,190),(505+d*11,197),(505+d*22,201)],7,2,seed=9,mossy=.6)
    cut('cloudpine',L,(436,30,584,206),505,199,boughs=[[-45,-29],[-60,-53]],note='boughs: where the middle of a bough_* goes, seen from the foot')
def boughs():
    """leafy pads on a short limb: one can stand on them"""
    for q,(wd,sd,hang) in enumerate(((36,31,(5,18)),(30,63,(4,12)),(46,17,(6,24)),(72,47,(5,20)))):
        L=stage(140,60,seed=q); c=70; L.limb([(c+wd*.62,19),(c+wd*.2,17),(c-wd*.35,15)],4.5,1.5,seed=sd,mossy=.3); [L.leaves(c+dx,15,min(wd/2+1,26),6,31+sd+dx,-.35) for dx in ((0,) if wd<60 else (-16,15))]; t=[12+(0 if 3<i<wd-4 else 1) for i in range(wd)]; 
        for i in range(wd):
            if L.im[13,c-wd//2+i]==CL: L.im[13:15,c-wd//2+i]=MOSS+1
        L.moss(c-wd//2,t,1,.45,hang,.22,sd,3); piece('bough_'+'abcd'[q],L.im.copy(),c,12,w=wd,col=[-wd//2,0,wd-wd//2,4])

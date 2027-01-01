"""The same two skeletons after the first hit: every move once more with bones missing, a split skull that hangs to one side, and a limp.
MOVES['s2_walk'] is the damaged s_walk, and so on: same number of frames, same times, same hands, so the fight itself does not change.
LOST[name][frame] = the bones that fly off when he is hit in that picture of the whole skeleton."""
from rise import *
GONE=dict(s={'loarmF','handF','jaw'},b={'foot','jaw'}); NEW=dict(skull='skull2',ribs='ribs2'); SPLIT=dict(s=((4,-2),(5,1),(3,3)),b=((3,-2),(4,1)))      # SPLIT: where the loose ribs come from, seen from the middle of the ribcage
LOST={}; who_=lambda n: n[0]
def lost(items,w):
    o=[dict(q) for q in items if key(q) in GONE[w]]; c=next(q for q in items if q['k']=='ribs')
    return o+[dict(k='rib',x=c['x']+x,y=c['y']+y,st=(i*3)%8) for i,(x,y) in enumerate(SPLIT[w])]
def strip(items,w): return [dict(q,k=NEW.get(q['k'],q['k'])) for q in items if key(q) not in GONE[w]]
def add2(name,frames):
    w=name[0]; MOVES[name]=[]; META[name]=[]
    for ms,p in frames: it,m=pose(w,**p); MOVES[name].append((ms,strip(it,w))); META[name].append((m,p))
def more(p,k,x=0,y=0): a,b=p.get(k,DEF[k]); return (a+x,b+y)
def sag(w,p,head=1,chest=0):
    """the head hangs, the stump of the arm dangles; the archer stands on a shin without a foot"""
    q=D(p,hd=more(p,'hd',1.2*head,1.4*head),hs=max(-3,min(3,p.get('hs',0)+2*head)),jaw=0)
    if chest: q=D(q,sh=p.get('sh',0)+chest,ch=more(p,'ch',chest,.6*chest))
    if w=='b' and q.get('n',DEF['n'])[2]==0: x,y,t=q.get('n',DEF['n']); q['n']=(x,y-1.7,0)
    return q
def same(n,**k): add2(n[0]+'2'+n[1:],[(ms,sag(n[0],p,**k)) for (ms,_),(m,p) in zip(MOVES[n],META[n])])
for n in ('s_wind','s_swing','s_rest','s_turn','s_fall','b_turn','b_nock','b_fall','b_draw','b_draw_u','b_draw_d','b_loose','b_loose_u','b_loose_d'): same(n)
same('s_idle',chest=1); same('b_idle',chest=2)
# ---- the limp: he drops on to the bad leg, throws his weight over it and drags it after him
f=[]
for i,((ms,_),(m,p)) in enumerate(zip(MOVES['s_walk'],META['s_walk'])):
    on=i>=4; x,y,t=p['f']; q=sag('s',p,chest=1); d=(0,0,0,0,1.6,2.4,2.2,1.2)[i]
    q.update(f=(x,min(y,1.2),t),hip=more(q,'hip',0,d),ch=more(q,'ch',.9*d,.3*d),hs=3 if on else 1,hd=more(q,'hd',.5*d,.2*d),N=more(q,'N',0,-.8*d),F=(1+2*on,9)); f.append((ms,q))
add2('s2_walk',f)
for n in ('b_walk','b_back'):
    f=[]
    for i,((ms,_),(m,p)) in enumerate(zip(MOVES[n],META[n])):
        x,y,t=p['n']; q=sag('b',p,chest=2 if n=='b_walk' else 0); d=(.8,1.8,2.2,1.6,.6,0,0,0)[i if n=='b_walk' else 7-i]
        q.update(n=(x,min(y,1.4)-1.7,0),hip=more(q,'hip',0,d),ch=more(q,'ch',-.9*d,.2*d),hs=(3 if d>1 else 1),hd=more(q,'hd',-.4*d,.2*d),F=more(q,'F',0,-.5*d)); f.append((ms,q))
    add2('b2'+n[1:],f)
for w in 'sb':
    fr=MOVES[w+'_rise']; MOVES[w+'2_rise']=[(ms,strip(it,w)) for ms,it in fr]; META[w+'2_rise']=META[w+'_rise']; MARK[w+'2_rise']=MARK[w+'_rise']
    for _,it in MOVES[w+'2_rise'][14:]:
        for q in it:
            if q['k']=='skull2': q.update(x=q['x']+1,y=q['y']+1.2,sh=q.get('sh',0)+2)
for n in list(LOOP): LOOP.add(n[0]+'2'+n[1:])
for n in list(PX): PX[n[0]+'2'+n[1:]]=PX[n]
# ---- the first hit itself. hurt: struck from the front, hurtf: from behind. Thrown back, whirled round, down on the blade, up again
S0=D(SI,jaw=0); crutch=D(S0,hip=(1,4.2),ch=(4,2.4),sh=3,hd=(2.4,2.6),hs=3,N=(9,5),nb=-1,sw=-64,tw=1,F=(4,9),n=(-7,0,1),f=(6,0,0)); up2=D(S0,hip=(-.6,2.4),ch=(3,1.6),sh=2,hd=(1.6,2),hs=2,N=(-4,8),sw=196,F=(2,9))
add2('s2_hurt',[(60,D(S0,hip=(-3,1),ch=(-2,.4),sh=-2,hd=(-3,-2),hs=-3,N=(-8,3),sw=176,F=(8,-4),fb=1,n=(-6,0,0),f=(5,3,-1))),
 (90,D(S0,hip=(-4,1.6),ch=(-3,.6),sh=-3,hd=(-3,-1),hs=-3,N=(-9.4,-5),sw=140,F=(8,-7),fb=1,n=(-7,0,0),f=(3,4,-1))),
 (90,D(S0,front=1,hip=(-1.6,2.2),ch=(0,.8),sh=-1,hd=(-2.4,1),hs=-2,N=(-8,3),sw=188,tw=3,F=(8,3),fb=1,n=(-6,0,0),f=(4,0,0))),
 (120,crutch),(90,up2)])
add2('s2_hurtf',[(60,D(S0,hip=(2,1),ch=(4,.6),sh=3,hd=(-3,-1),hs=-3,N=(-8,0),sw=160,F=(-7,-3),fb=-1,n=(-7,1,1),f=(6,0,0))),
 (90,D(S0,hip=(3,2.6),ch=(6,2.2),sh=4,hd=(2,1),hs=2,N=(-9,-4),sw=150,F=(-7,2),fb=-1,n=(-8,2,1),f=(8,0,0))),
 (90,D(S0,front=1,hip=(1,2.4),ch=(2,1),sh=1,hd=(-1,1),hs=2,N=(-7,6),sw=204,tw=3,F=(8,5),fb=1,n=(-6,0,0),f=(6,0,0))),
 (120,crutch),(90,up2)])
B0=D(AI,jaw=0); knee=D(B0,hip=(0,4.4),ch=(2.4,2),sh=2,hd=(2,2.4),hs=3,N=(-5,9),F=(9,7),bow=(-52,0),n=(-6,-1.7,0),f=(6,0,0)); upb=D(B0,hip=(-.4,2),ch=(.6,1),sh=1,hd=(1.6,1.6),hs=2,N=(-3,11),F=(9,7),bow=(-20,0),n=(-4,-1.7,0))
add2('b2_hurt',[(60,D(B0,hip=(-3,1),ch=(-2.4,.4),sh=-2,hd=(-3,-2),hs=-3,N=(-8,2),F=(9,-4),bow=(30,0),n=(-6,-1.7,0),f=(5,3,-1))),
 (90,D(B0,hip=(-3.6,1.4),ch=(-3,.8),sh=-2,hd=(-3,-1),hs=-3,N=(-9,0),arr=('hand',20,1),F=(8,-8),bow=(52,0),n=(-6,-1.7,0),f=(3,4,-1))),
 (90,D(B0,front=1,hip=(-1.4,2),ch=(-1,.8),sh=-1,hd=(-2,1),hs=-2,tw=2,N=(-8,5),arr=('hand',-20,1),F=(8,5),bow=(10,0),n=(-5,-1.7,0),f=(4,0,0))),
 (120,knee),(90,upb)])
add2('b2_hurtf',[(60,D(B0,hip=(2,1),ch=(2.6,.6),sh=2,hd=(-3,-1),hs=-3,N=(-8,0),arr=('hand',10,1),F=(7,-3),bow=(24,0),n=(-6,-1,0),f=(6,0,0))),
 (90,D(B0,hip=(3,2.4),ch=(4,2),sh=3,hd=(1.4,1),hs=2,N=(-8,-3),arr=('hand',20,1),F=(9,5),bow=(-34,0),n=(-7,0,0),f=(8,0,0))),
 (90,D(B0,front=1,hip=(1,2.2),ch=(1,1),sh=0,hd=(-1,1),hs=2,tw=2,N=(-7,7),arr=('hand',-50,1),F=(9,5),bow=(-6,0),n=(-5,-1.7,0),f=(5,0,0))),
 (120,knee),(90,upb)])
for n in list(MOVES):
    if n[1]=='_': LOST[n]=[lost(it,n[0]) for _,it in MOVES[n]]

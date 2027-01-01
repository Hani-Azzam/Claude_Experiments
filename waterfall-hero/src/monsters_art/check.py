"""python3 check.py  ->  measures the finished sprites: sizes, feet on the ground, feet that do not slide, bones complete, every table as long as its frames"""
import json,os,sys; import numpy as np; from PIL import Image
sys.dont_write_bytecode=True
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../assets/'); J=json.load(open(A+'monsters.json')); S=np.array(Image.open(A+'monsters.png')); bad=[]
def px(f): X,Y,w,h,ax,ay=f; a=S[Y:Y+h,X:X+w]; return a,ax,ay
def ext(f,lo=1):
    """extent of the bones without the outline, from the feet: left, right, top, bottom"""
    a,ax,ay=px(f); y,x=np.nonzero((a!=255)&(a>=lo)); return x.min()-ax,x.max()-ax,y.min()-ay,y.max()-ay
ok=lambda c,m: c or bad.append(m)
K=J['kinds']
for n,fr in J['sprites'].items():
    for f in fr: a,_,_=px(f); ok(f[2]<=96 and f[3]<=64,f'{n} larger than 96 x 64'); v=a[a!=255]; ok(v.max()<len(J['colours']),n+' colour')
for n,b in J['bones'].items():
    fr=J['sprites'][n]; ok(len(b)==len(fr)==len(J['ms'][n])==len(J['sprites'][n+'_l']),n+' table length')
    for i,l in enumerate(b):
        c=[K[q[0]] for q in l]; hurt=n[6]=='2'; want=dict(skull=1,jaw=1,ribs=1,spine=1,pelvis=1,uparm=2,loarm=2,hand=2,thigh=2,shin=2,foot=2)
        if hurt: want={**want,'skull':0,'ribs':0,'jaw':0,'skull2':1,'ribs2':1,**(dict(loarm=1,hand=1) if n[5]=='s' else dict(foot=1))}
        else: off=[K[q[0]] for q in J['lost'][n][i]]; ok(len(off)==(6 if n[5]=='s' else 4) and 'jaw' in off,f'{n} {i} lost bones')
        [ok(c.count(k)==m,f'{n} {i}: {c.count(k)} {k}') for k,m in want.items()]; ok(c.count('sword' if n[5]=='s' else 'bow')==1,f'{n} {i} weapon')
        for q in l: ok(0<=q[3]<J['steps'][K[q[0]]],f'{n} {i} step')
    for s in ('','_l'):
        for i,f in enumerate(J['sprites'][n+s]):
            e=ext(f); 
            if not n.endswith('fall'): ok(e[3]==0,f'{n}{s} {i} stands at {e[3]}')
    if n[6]=='2' and 'skel_'+n[5]+n[7:] in J['ms'] and 'hurt' not in n: ok(J['ms'][n]==J['ms']['skel_'+n[5]+n[7:]],n+' has other times')
for n in ('skel_s_pile','skel_b_pile'): e=ext(J['sprites'][n][0]); print(n,'bones',e[1]-e[0]+1,'x',e[3]-e[2]+1); ok(e[1]-e[0]<26 and e[3]-e[2]<13,n+' too large')
for n in ('skel_s_idle','skel_b_idle','skel_s_walk','skel_b_walk','skel_b_back'):
    h=[]
    for i in range(len(J['sprites'][n])): sk=[q for q in J['bones'][n][i] if K[q[0]]=='skull'][0]; h.append(-sk[2]+5)
    print(n,'height',min(h),'to',max(h)); ok(max(h)<=32,n+' too tall')
for n,s in (('skel_s_walk',4),('skel_b_walk',3),('skel_b_back',-3)):
    fr=J['bones'][n]; st=[]; ft=lambda i: [(q[1],q[2]) for q in fr[i%8] if K[q[0]]=='foot']
    for i in range(8):
        for j,(x,y) in enumerate(ft(i)):
            x2,y2=ft(i+1)[j]
            if y>=-1 and y2>=-1: st.append(x2-x)
    print(n,'a standing foot moves',sorted(set(st)),'a frame, wanted',-s)
    ok(all(abs(q+s)<=1 for q in st),n+' slides')
for n in ('skel_s_swing','skel_s2_swing'): print(n,'blade reaches x =',[ext(f)[1] for f in J['sprites'][n]],'top',[ext(f)[2] for f in J['sprites'][n]])
t={n:sum(v) for n,v in J['ms'].items()}; print('ms',{n[5:]:v for n,v in t.items() if 'stuck' not in n})
print('OK' if not bad else '\n'.join(bad[:30])); sys.exit(bool(bad))

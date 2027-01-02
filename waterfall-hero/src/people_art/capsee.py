"""python3 capsee.py: the thief WITH the live cloth of his cap, every move played twice, to look at"""
from pack import *; import thief_moves as M, thief as TH; from cloth import *
S=M.thief(); P.c[P('cap',0):P('cap',0)+4]=[rgb(h) for h in TH_RED()]
O={}
for n,s in S.items():
    if 'sew' not in s: continue
    k='b1s' if n[8:] in M.STILL else 'b1'; V=TH.CAPS[k]; ch=None; fr=[]; N=len(s['fr']); v={'run':8,'back':8,'tired':7,'jump':7,'fall':6,'walk':3}.get(n[8:],0); rule=M.rule(k)
    for t in range(N*3):
        i=t%N; sw=s['sew'][i]; x=t*v
        if ch is None: ch=Chain(V,x+sw[0],sw[1],side=sw[4])
        m=max(1,round(s['ms']/15)); cur=(x+sw[0],sw[1],x+sw[2],sw[3]); last=cur if t==0 else last
        for j in range(1,m+1): z=[p+(r-p)*j/m for p,r in zip(last,cur)]; ch.step(z[0],z[1],sw[4],(z[2],z[3],rule['head']),None if n[8:] in('jump','fall','held') else 0)
        last=cur
        if t>=N*2: fr.append((dress(s['fr'][i][0],ribbon(ch,x-GX,-GY)),None))
    O[n]=dict(fr=fr)
see(O,['thief_b_'+m for m in 'stand run walk pant laugh nose mock cower count sit rope steal shove held fall trip'.split()],'cap.png',4,0,8)

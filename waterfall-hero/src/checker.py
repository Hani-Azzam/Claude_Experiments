"""Plays the level with the real physics for every reachable standing state (breadth first), including the timed stones and logs.
Proves: route start -> shrine, no traps, every petal reachable. A second pass with weakened legs (80 % reach, 80 % height) proves the comfort margin."""
import numpy as np, math, sys, json, time
from numba import njit
import layout as Y
W,H=Y.W,Y.H; NP=60; DT=1/120
Q=Y.PHYS; HB=Q['body_w']//2; BH=Q['body_h']; RUN1=Q['run']; GU=Q['g_up']; GD=Q['g_down']; RA=Q['run_accel']; SA=Q['stop']; AA=Q['air_accel']; FM=Q['fall_max']; JC=Q['jump_cut']; SU=Q['step_up']; AS=Q['air_step']; SD=Q['snap_down']; JH=Q['jump_height']
G=Y.masks()
ST=np.array([[s['x0'],s['x1'],s['y'],s['period'],s['on'],-1. if s['phase'] is None else s['phase']] for s in Y.stones],float)
LI=np.array([[s['x0'],s['x1'],s['y']] for s in Y.lilies],float); LG=np.array([[s['xa'],s['xb'],s['w'],s['y'],s['period'],s['phase']] for s in Y.logs],float)
WI=np.array([[s['x0'],s['x1'],s['y0'],s['y1'],s['ay'],s.get('vmax',0)] for s in Y.wind],float)
WA=np.array([[s['x0'],s['x1'],s['y']] for s in Y.water if s['kind']=='deep'],float); SH=np.array([[s['x0'],s['x1'],s['y']] for s in Y.water if s['kind']=='shallow'],float)
PE=np.array([[p['x'],p['y']] for p in Y.petals],float)
TZ=np.zeros(W,np.uint8)     # near timed things the clock is part of the state; elsewhere the player can simply wait
for s_ in Y.stones:
    if s_['phase'] is not None: TZ[s_['x0']-110:s_['x1']+110]=1
for s_ in Y.logs: TZ[s_['xa']-110:s_['xb']+s_['w']+110]=1
@njit(cache=True)
def solid(G,x0,x1,y0,y1):
    if x0<2 or x1>W-1: return True
    for y in range(max(0,y0),min(H,y1)):
        for x in range(x0,x1):
            if G[y,x]==1: return True
    return False
@njit(cache=True)
def support(G,x,fy_old,fy_new,t,ST,LI,LG):
    """highest standable row r with fy_old<=r<=fy_new under the body; returns row,kind (0 none 1 ground 2 oneway 3 stone 4 lily 5+ log)"""
    xi=int(math.floor(x+.5)); a=int(math.ceil(fy_old-1e-6)); b=int(math.floor(fy_new)); best=9999; k=0
    for y in range(max(a,0),min(b,H-1)+1):
        for q in range(xi-HB,xi+HB):
            if 0<=q<W and G[y,q]!=0: best=y; k=G[y,q]; break
        if k: break
    for i in range(len(ST)):
        on=ST[i,5]<0 or ((t/ST[i,3]+ST[i,5])%1.)*ST[i,3]<ST[i,4]
        if on and xi+HB>ST[i,0] and xi-HB<ST[i,1] and a<=ST[i,2]<=b and ST[i,2]<best: best=int(ST[i,2]); k=3
    for i in range(len(LI)):
        if xi+HB>LI[i,0] and xi-HB<LI[i,1] and a<=LI[i,2]<=b and LI[i,2]<best: best=int(LI[i,2]); k=4
    for i in range(len(LG)):
        lx=LG[i,0]+(LG[i,1]-LG[i,0])*(.5-.5*math.cos(2*math.pi*(t/LG[i,4]+LG[i,5])))
        if x+HB>lx and x-HB<lx+LG[i,2] and a<=LG[i,3]<=b and LG[i,3]<best: best=int(LG[i,3]); k=5+i
    return best,k
@njit(cache=True)
def sim(G,ST,LI,LG,WI,WA,PE,got,x,y,vx,t,d,jump,hold,tsw,d2,V0,RUN,tr):
    """returns x,y,vx,t,ok  (ok 1 standing, 0 lost in water)"""
    g=not jump; vy=-V0 if jump else 0.; t0=t; steps=0; n=0; cut=False
    while steps<900:
        el=t-t0; dd=d if el<tsw else d2
        goal=dd*RUN; acc=(RA if dd!=0 else SA) if g else AA
        if vx<goal: vx=min(goal,vx+acc*DT)
        else: vx=max(goal,vx-acc*DT)
        up=g_=0.; air=0.
        for i in range(len(WI)):
            if x+HB>WI[i,0] and x-HB<WI[i,1] and y>WI[i,2] and y-BH<WI[i,3]: air=WI[i,4]; up=WI[i,5]
        if g:
            k0=support(G,x,y-1,y+1,t,ST,LI,LG)[1]
            if k0>=5:
                L=LG[k0-5]; f=lambda q: L[0]+(L[1]-L[0])*(.5-.5*math.cos(2*math.pi*(q/L[4]+L[5])))
                x+=f(t+DT)-f(t)
        nx=x+vx*DT; xi=int(math.floor(nx+.5)); yi=int(math.floor(y))
        if solid(G,xi-HB,xi+HB,yi-BH,yi):
            ok=False
            if g or vy>=0:
                for s in range(1,(SU if g else AS)+1):
                    if not solid(G,xi-HB,xi+HB,yi-BH-s,yi-s): y=yi-s; ok=True; break
            if ok: x=nx
            else: vx=0.
        else: x=nx
        if g:
            r,k=support(G,x,y-3,y+SD,t+DT,ST,LI,LG)
            if k and r<y and solid(G,int(math.floor(x+.5))-HB,int(math.floor(x+.5))+HB,r-BH,r): r,k=support(G,x,y-.01,y+SD,t+DT,ST,LI,LG)
            if k: y=float(r)
            else: g=False; vy=0.
            if g and t-t0>=.1-1e-6 and not jump: t+=DT; break
        if not g:
            if jump and not cut and el>=hold and vy<0: vy*=JC; cut=True
            gr=(GU if vy<0 else GD)+air; ny=y+vy*DT+.5*gr*DT*DT; vy=min(FM,vy+gr*DT)
            if air<0 and vy<-up: vy=min(-up,vy+ (2*GU)*DT) if vy<-up-1 else -up
            if ny<y:
                yi=int(math.floor(ny)); xi=int(math.floor(x+.5))
                if solid(G,xi-HB,xi+HB,yi-BH,yi): vy=0.; ny=y
                y=ny
            else:
                r,k=support(G,x,math.floor(y),ny,t+DT,ST,LI,LG)
                if k: y=float(r); g=True; t+=DT; steps+=1; break
                y=ny
        t+=DT; steps+=1
        for i in range(len(PE)):
            if abs(PE[i,0]-x)<HB+4 and y-BH-5<PE[i,1]<y+5: got[i]=1
        for i in range(len(WA)):
            if WA[i,0]<x<WA[i,1] and y>WA[i,2]+4: return x,y,vx,t,0
        if tr is not None and n<len(tr): tr[n,0]=x; tr[n,1]=y; n+=1
        if y>H-2: return x,y,vx,t,0
    return x,y,vx,t,1 if g else 0
ACT=[(d,0,0.,9.,0) for d in (-1,0,1)]
for d in (-1,0,1):
    for h in (.06,9.):
        ACT.append((d,1,h,9.,0))
        for sw in ((.16,.32,.5) if h>1 else (.2,)): ACT+= [(d,1,h,sw,e) for e in (-1,0,1) if e!=d]
ACT=np.array(ACT,float)
@njit(cache=True)
def bfs(G,ST,LI,LG,WI,WA,PE,ACT,sx,sy,V0,RUN,NMAX,TZ,bad):
    key=np.full((W//2,H,3,NP//2),-1,np.int32); q=np.zeros((NMAX,4),np.int32); E=np.full((NMAX,len(ACT)),-1,np.int32); par=np.full((NMAX,2),-1,np.int32); got=np.zeros(len(PE),np.int32); first=np.full(len(PE),-1,np.int32)
    q[0]=(sx//2,sy,1,0); key[sx//2,sy,1,0]=0; n=1; h=0
    while h<n and n<NMAX-60:
        X_,Y_,V_,P_=q[h]
        for a in range(len(ACT)):
            A=ACT[a]; g0=np.zeros(len(PE),np.int32)
            x,y,vx,t,ok=sim(G,ST,LI,LG,WI,WA,PE,g0,X_*2.+.5,float(Y_),(V_-1)*RUN,P_*6./(NP//2),A[0],A[1]>0,A[2],A[3],A[4],V0,RUN,None)
            for i in range(len(PE)):
                if g0[i] and not got[i]: got[i]=1; first[i]=h
            if not ok: continue
            xi=min(W//2-1,max(0,int(x/2))); vi=1+(1 if vx>.6*RUN else -1 if vx<-.6*RUN else 0); pi=int(round(t/(6./(NP//2))))%(NP//2) if TZ[min(W-1,max(0,int(x)))] else 0; yi=int(y)
            if solid(G,xi*2-HB,xi*2+HB,yi-BH,yi):      # rounding x to 2 px must not push the body into rock: lift on slopes, else step aside
                fix=False
                for dx in (0,1,-1):
                    for up in range(7):
                        if not solid(G,(xi+dx)*2-HB,(xi+dx)*2+HB,yi-BH-up,yi-up): xi+=dx; yi-=up; fix=True; break
                    if fix: break
                if not fix: bad[0]+=1; continue
            k=key[xi,yi,vi,pi]
            if k<0: k=n; key[xi,yi,vi,pi]=n; q[n]=(xi,yi,vi,pi); par[n]=(h,a); n+=1
            E[h,a]=k
        h+=1
    return q[:n],E[:n],par[:n],got,first
@njit(cache=True)
def back(q,E,gx0):
    n=len(q); good=np.zeros(n,np.uint8)
    for i in range(n):
        if q[i,0]*2>=gx0: good[i]=1
    ch=True
    while ch:
        ch=False
        for i in range(n-1,-1,-1):
            if good[i]: continue
            for a in range(E.shape[1]):
                if E[i,a]>=0 and good[E[i,a]]: good[i]=1; ch=True; break
    return good
def run(hs=1.,rs=1.,label=''):
    V0=math.sqrt(2*GU*JH*hs); t=time.time(); bad=np.zeros(1,np.int32)
    q,E,par,got,first=bfs(G,ST,LI,LG,WI,WA,PE,ACT,Y.spawn['x'],Y.solids[0]['top'][Y.spawn['x']],V0,RUN1*rs,1_200_000,TZ,bad)
    good=back(q,E,Y.goal['x']-14); r=dict(states_dropped_by_rounding=0,label=label,jump_scale=hs,run_scale=rs,states=len(q),furthest_x=int(q[:,0].max()*2),goal=bool((q[:,0]*2>=Y.goal['x']-14).any()),trapped_states=int((good==0).sum()),petals_missed=[(int(PE[i,0]),int(PE[i,1])) for i in range(len(PE)) if not got[i]])
    r['states_dropped_by_rounding']=int(bad[0])
    if SPOTS and hs==1:                 # places where he stood after a ground slam (slam-river.cjs writes them): is each of them a place the walk above has reached, and a good one?
        ok={(int(a),int(c)) for (a,c,_,_),g in zip(q,good) if g}; r['slam_spots']=len(SPOTS); r['slam_spots_unknown']=[s for s in SPOTS if not any((int(s[0]/2)+d,int(s[1])+e) in ok for d in range(-3,4) for e in range(-3,4))]
    if r['trapped_states']: b=q[good==0]; r['trap_spots']=sorted({(int(a*2//20*20),int(c)) for a,c in b[:,:2]})[:20]
    if r['goal']:   # shortest route for a look at its length
        i=int(np.argmax(q[:,0]*2>=Y.goal['x']-14)); path=[]
        while i>=0: path.append((i,int(par[i,1]))); i=int(par[i,0])
        path=path[::-1]; tt=0; tr=[]; jumps=0
        for (i,_),(j,a) in zip(path,path[1:]):
            A=ACT[a]; b=np.zeros((900,2)); s=q[i]; g0=np.zeros(len(PE),np.int32)
            _,_,_,t1,_=sim(G,ST,LI,LG,WI,WA,PE,g0,s[0]*2.+.5,float(s[1]),(s[2]-1)*RUN1*rs,s[3]*.2,A[0],A[1]>0,A[2],A[3],A[4],V0,RUN1*rs,b); tt+=t1-s[3]*.2; tr+=[tuple(z) for z in b if z[0]>0]; jumps+=int(A[1])
        r['a_route_seconds']=round(tt,1); r['a_route_jumps']=jumps; r['_trace']=tr
    r['seconds_to_check']=round(time.time()-t,1); return r
SPOTS=json.load(open(sys.argv[1])) if len(sys.argv)>1 else None      # python3 checker.py spots.json
if __name__=='__main__':
    out=[]
    for hs,rs,l in ((1,1,'real physics'),(.8,.8,'80 % jump height and 80 % reach')):
        r=run(hs,rs,l); tr=r.pop('_trace',None); print(json.dumps(r)); out.append(r)
        if tr is not None and hs==1: np.save('../work/route.npy',np.array(tr))
    # static numbers the game team can trust
    print(len(Y.petals),'petals',len(Y.lanterns),'lanterns'); json.dump(out,open('../work/check.json','w'),indent=1)

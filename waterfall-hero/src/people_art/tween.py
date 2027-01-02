"""Between two drawings: poses are plain numbers, so every step between two of them can be drawn anew (nothing is stretched or smeared)."""
from body import *
D=lambda *a,**k: {**{q:w for d in a for q,w in d.items()},**k}
num=lambda v: isinstance(v,(int,float)) and not isinstance(v,bool)
def lerp(a,b,u):
    if num(a) and num(b): return a+(b-a)*u
    if isinstance(a,tuple) and isinstance(b,tuple) and len(a)==len(b) and all(num(x) for x in a+b): return tuple(x+(y-x)*u for x,y in zip(a,b))
    return a if u<.5 else b
def hands_at(B,q):
    k=solve(B,{**DEF,**q}); g=lambda w: (w[0]-GX,GY-1-w[1]); return g(k['nw']),g(k['fw'])
def mix(B,a,b,u):
    """the pose u (0..1, a little less or more is allowed) on the way from a to b"""
    o={}; A,C={**a},{**b}
    for z,i in (('NA',0),('FA',1)):
        if A.get(z) or C.get(z):
            if not A.get(z): A[z]=hands_at(B,a)[i]
            if not C.get(z): C[z]=hands_at(B,b)[i]
    for k in {**A,**C}:
        side=A if u<.5 else C
        if (k not in A or k not in C) and not (num(DEF.get(k)) or isinstance(DEF.get(k),tuple)):      # no number: what the nearer pose says, or the man's own default
            if k in side: o[k]=side[k]
            continue
        x=A.get(k,DEF.get(k)); y=C.get(k,DEF.get(k)); v=lerp(x,y,u)
        if k in('n','f'): v=(v[0],v[1],x[2] if u<.5 else y[2])
        o[k]=v
    return o
def way(B,*keys):
    """keys: pose, [steps to the next, e.g. .3 .7 1], pose ...; a list gives the places between two poses that are drawn"""
    o=[]; 
    for i in range(0,len(keys)-2,2): o+=[mix(B,keys[i],keys[i+2],u) for u in keys[i+1]]
    return o
def wave(B,a,b,n): return [mix(B,a,b,.5-.5*math.cos(i/n*2*math.pi)) for i in range(n)]
def both(fn,q):
    """the picture as it is, and the same lit for the other side (the game mirrors it)"""
    a=fn(**q); LIGHT[0]=-1; b=fn(**q); LIGHT[0]=1; return a,b

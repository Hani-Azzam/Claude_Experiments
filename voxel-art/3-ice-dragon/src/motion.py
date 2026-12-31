"""The performance: every channel is a periodic function of loop time (seconds)."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from rig import wpose
from tracer import look
T=6.4; FPS=30; N=192; SUB=8; M=N*SUB; dt=T/M; TT=np.arange(M)*dt
PERIOD=2052.                      # scenery period = distance flown per loop
def curve(keys,s=.018):
    k=sorted(keys); t=np.array([a for a,_ in k]); v=np.array([b for _,b in k],float)
    t=np.concatenate([t-T,t,t+T]); v=np.tile(v,3); y=PchipInterpolator(t,v)(TT); return gaussian_filter1d(y,s/dt,mode='wrap')
lag=lambda y,d:np.roll(y,int(round(d/dt)))
vel=lambda y:(np.roll(y,-1)-np.roll(y,1))/(2*dt)
def resp(a,f,z):
    """periodic response of a damped spring (natural freq f Hz, damping z) driven by a: gives weight and overlap for free"""
    w=2*np.pi*np.fft.fftfreq(M,dt); w0=2*np.pi*f; return np.fft.ifft(np.fft.fft(a)*w0*w0/(w0*w0-w*w+2j*z*w0*w)).real
# ---- beats: (top, bottom, next top), size
B=[(0.,.44,1.07,1.),(1.07,1.51,2.13,1.06),(2.13,2.59,3.22,1.),(5.40,5.82,6.40,1.04)]
GL=(3.22,4.95)                     # glide window
e,fold,sweep,twist=[],[],[],[]
for n,(a,b,c,g) in enumerate(B):
    d=b-a; u=c-b; top=56*g; bot=-22*g; last=(n==2)
    e+=[(a,top if n!=0 else 56),(a+.22*d,top*.80),(a+.62*d,2),(b,bot),(b+.10*u,bot-1)]
    if last: e+=[(b+.45*u,-6),(b+.80*u,17)]
    else: e+=[(b+.42*u,14),(b+.78*u,46)]
    q=.55 if last else 1.
    fold+=[(a,.10),(a+.25*d,0),(b,0),(b+.12*u,.06),(b+.45*u,.95*q),(b+.62*u,.85*q),(b+.88*u,.22*q)]
    sweep+=[(a,-5),(a+.6*d,7),(b,17),(b+.35*u,6),(b+.7*u,-7)]
    twist+=[(a,2),(a+.4*d,15),(a+.85*d,11),(b+.12*u,-4),(b+.5*u,-15),(b+.85*u,-5)]
e+=[(3.30,17),(3.65,13),(4.15,16),(4.6,11),(4.95,12),(5.2,38)]; fold+=[(3.35,.02),(3.8,0),(4.9,0),(5.12,.30),(5.28,.22)]
sweep+=[(3.4,0),(4.0,3),(4.8,1),(5.2,-5)]; twist+=[(3.4,3),(4.1,4),(4.9,2),(5.15,-10)]
e,fold,sweep,twist=map(curve,(e,fold,sweep,twist)); fold=fold.clip(0,1)
v1=resp(vel(lag(e,.045)),5.,.75); v2=resp(vel(lag(e,.085)),3.6,.7)
bend=lambda v,kd,ku:np.where(v<0,-v*kd,-v*ku)
e1=lag(e,.045)+gaussian_filter1d(bend(v1,.030,.085),6,mode='wrap'); e2=lag(e,.085)+gaussian_filter1d(bend(v2,.050,.135),6,mode='wrap')
glide=curve([(2.75,0),(3.35,1),(4.95,1),(5.3,0),(0.,0),(1.,0),(2.,0),(6.,0)],.05)
bill=resp(-vel(lag(e,.06)),4.,.6)/300*4.6+glide*(1.3+.5*np.sin(2*np.pi*TT*10/T))
# ---- body: lift comes from the downstroke, everything else reacts to it
lift=np.clip(-vel(e),-60,None)/260*(1-.6*fold)+glide*.30; lift-=lift.mean()
y=resp(lift,.62,.42); y=y/np.abs(y).max()*7.5 - glide*2.0; y-=y.mean(); vy=vel(y)
surge=resp(lift,.8,.6); surge=surge/np.abs(surge).max()*3
bank=curve([(0,0),(1.2,2),(2.4,3),(3.2,-6),(3.9,-23),(4.5,-20),(5.0,-7),(5.5,2),(6.,1)],.06)
bank=bank-12*(1-glide)
yaw=curve([(0,0),(1.6,2),(3.0,1),(4.1,-7),(4.9,-5),(5.6,0)],.08)
pitch=resp(lift,1.6,.5); pitch=pitch/np.abs(pitch).max()*4.5+2+curve([(0,0),(3.2,0),(3.9,3),(4.6,-3),(5.2,2),(5.8,0)],.06)
kick=curve([(0,0),(3.92,0),(3.97,1),(4.10,.55),(4.45,.35),(4.64,0),(5.6,0)],.012); rec=resp(kick,1.5,.38)      # recoil of the blast through the whole body
surge=surge-6*rec; pitch=pitch+4.0*resp(kick,1.9,.40)
breath=curve([(3.86,0),(3.96,1),(4.62,1),(4.80,0),(0,0),(2,0),(5.5,0)],.012).clip(0,1)
inhale=curve([(0,0),(2.,0),(3.35,0),(3.78,1),(3.93,.1),(4.05,-.42),(4.60,-.24),(5.0,0),(5.6,0)],.03)
jaw=curve([(0,0),(3.45,0),(3.72,6),(3.86,10),(3.96,31),(4.3,29),(4.62,30),(4.78,4),(4.88,0),(5.6,0)],.014).clip(0,40)
hpitch=8+pitch*.12+16*inhale+2*np.sin(2*np.pi*TT/T); hyaw=yaw*.5+curve([(0,-3),(1.5,-8),(3.,-3),(3.7,-2),(4.05,8),(4.6,14),(5.2,2)],.08)
hroll=bank*.35
blink=np.zeros(M)                      # half shut, shut, shut, half shut
for f in (49,112):
    for q,v in enumerate((.5,1,1,.5)): blink[(f+q)*SUB-SUB//2:(f+q)*SUB+SUB//2]=v
e=e+8.5*lag(rec,.03); sweep=sweep+7*rec; e1=e1+6*lag(rec,.08); e2=e2+7*lag(rec,.17)
S1=lambda n,p:np.sin(2*np.pi*n*TT/T+p)
TIP={1:glide*(3.5*S1(6,.4)+2.2*S1(11,2.)),-1:glide*(3.6*S1(7,2.6)+2.3*S1(10,.3))}      # each wing trims itself in the glide
def at(a,t): x=(t/dt)%M; i=int(x); f=x-i; return float(a[i%M]*(1-f)+a[(i+1)%M]*f)
def wing(t,s):
    b=at(bank,t); el=at(e,t); d=-s*b*.10                 # small left/right asymmetry while banking
    f=at(fold,t); sw=at(sweep,t); tw=at(twist,t)+s*b*.15; a1=at(e1,t)+d; tp=at(TIP[s],t); a1+=.35*at(TIP[s],t+.08); a2=at(e2,t)+d*1.6+tp; tw=tw-tp*.8
    return wpose((4+sw*.9-15*f,el+d,tw*.4),(24+sw+30*f,a1,tw*.9),(-14+sw*.9-40*f,a2,tw),(-56+sw*.7-24*f,a2-2.5,tw),(-97+sw*.5-8*f,.35*a1+.65*a2-3,tw))
def pose(t):
    A=lambda c,d=0.:at(c,t-d)
    yy=A(y); a=-math.degrees((yy*.78)/19.); inh=A(inhale)
    sp={'neck1':(A(yaw,.0)*.2,a*.75+9*inh,0),'neck2':(A(hyaw)*.3,a*.25+5*inh,0),'neck3':(A(hyaw)*.4,-a*.5-6*inh,A(hroll)*.2),'pelvis':(A(yaw,.12)*-.4,A(vy,.05)*.05,A(bank,.10)*-.12+A(bank)*.0)}
    for i in range(6):
        g=.35+.17*i; w=.07+.075*i
        sp[f'tail{i+1}']=(3.4*g*math.sin(2*math.pi*(2*t/T)-i*.75)+A(bank,.15+w)*.16*g*-1, A(vy,w)*.115*g+2.0*g*math.sin(2*math.pi*(3*t/T)-i*.8+1.)-(1.4 if i<3 else -2.2), 0)
    dr=A(vy,.10); dr2=A(vy,.16); L=[]
    for s in (1,-1):
        p=.5*s; L.append((13+dr*.20+3*math.sin(2*math.pi*(2*t/T)+p),78+dr2*.38+4*math.sin(2*math.pi*(3*t/T)+p),20+dr*.30+3*math.sin(2*math.pi*(2*t/T)+1+p),62+dr2*.55+5*math.sin(2*math.pi*(3*t/T)+2+p),0))
    return dict(root=dict(pos=(math.sin(2*math.pi*t/T)*2+A(bank)*.35,yy,A(surge)),yaw=A(yaw),pitch=A(pitch),roll=A(bank)),spine=sp,
        headR=(A(hyaw),A(hpitch),A(hroll)),wingR=wing(t,1),wingL=wing(t,-1),billow=(A(bill),A(bill)),legR=L[0],legL=L[1],jaw=A(jaw),blink=float(blink[int(t/dt+.5)%M]),ripple=(.7+1.3*A(glide),2*math.pi*22*t/T))
CAM_AZ,CAM_EL,CAM_D,CAM_Y,CAM_FOV,LIFT=-39,18,224,0,41,math.radians(4.6)
def shift(t): return PERIOD*(t/T)
def camera(t):
    w=2*math.pi*t/T; g=at(glide,t-.15)
    az=math.radians(CAM_AZ+3.6*math.sin(w-.6)); el=math.radians(CAM_EL-1.5*math.sin(w+.55)-1.*g); d=CAM_D+24*g+4*math.sin(w+2.6)
    tgt=np.array([0.,CAM_Y+2.*math.sin(w+.5)-7*g,1.+5*g]); pos=tgt+d*np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)])
    f=tgt-pos; f/=np.linalg.norm(f); up=np.array([0.,1.,0.]); up-=f*(up@f); up/=np.linalg.norm(up)
    return look(pos,pos+f*math.cos(LIFT)+up*math.sin(LIFT),CAM_FOV,math.radians(1.6*math.sin(w+.3)))      # aim above the dragon: horizon stays in the picture

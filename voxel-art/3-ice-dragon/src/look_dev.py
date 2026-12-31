"""sun, sky, fog: the dawn"""
import numpy as np, tracer as T
def u(v): v=np.array(v,float); return v/np.linalg.norm(v)
AZ=13.                                            # all lights turn with the camera azimuth (set for -51, camera now sits at -38)
def ur(v): a=np.radians(AZ); x,y,z=v; return u([x*np.cos(a)+z*np.sin(a),y,z*np.cos(a)-x*np.sin(a)])
def lin(h): s=np.array([int(h[i:i+2],16) for i in(0,2,4)],float)/255; return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
SUN=ur([.80,.42,.34]); SUNCOL=np.array([1.0,.74,.46])*2.9; SHEENCOL=np.array([1.0,.52,.12])*2.5      # dragon key + gold rim
SUNS=ur([.80,.215,.42]); SUNSCOL=np.array([1.0,.53,.25])*3.5                                             # scenery key: lower, longer shadows
DISC=ur([.866,.058,-.500])                         # where the sun is seen (the key light is swung a little towards us so rims catch it)
#            zenith        horizon       from below    sun-side glow camera fill   (last two rows: directions of those)
E =np.array([[.075,.135,.42],[.15,.17,.42],[.095,.11,.32],[.36,.18,.10],[.08,.11,.26],SUNS,ur([-.75,.15,.65])],np.float32)   # scenery
ED=np.array([[.10,.22,.50],[.26,.32,.50],[.42,.34,.44],[.40,.22,.10],[.66,.88,.92],SUN,ur([-.72,.20,.67])],np.float32)  # dragon
K=np.zeros((11,3)); K[:6]=[lin(h)*g for h,g in (('7f6cae',.45),('ff9350',.90),('dd6470',.62),('70509c',.42),('2f4390',.40),('14205a',.45))]
K[6]=DISC; K[7]=lin('ff9a48')*.7; K[8]=np.array([5.,3.2,1.4]); r=u(np.cross(DISC,[0,1,0])); K[9]=r; K[10]=np.cross(r,DISC)
RIM=np.array([u(DISC+a*r+b*np.array([0,1.,0])) for a,b in((.25,.35),(.6,.5),(.45,.9),(.9,.25))])
FOG=np.array([900.,3700.,-335.,42.,5600.])       # start, falloff, low-layer height, low-layer scale, far limit
def tone(o,expo=1.0):
    o=np.clip(o*expo,0,None); l=o.max(-1,keepdims=True); 
    f=lambda x:x*(1+x/9)/(1+x*.62)*1.18
    a=f(o); b=o*(f(l)/np.maximum(l,1e-6)); return np.clip(a*.6+b*.4,0,1)
def srgb(o): return np.where(o<.0031308,o*12.92,1.055*np.maximum(o,1e-9)**(1/2.4)-.055)

"""Hand-picked palette, one place for every colour in the piece."""
import numpy as np
_P=[('AIR','000000'),
 ('SC0','123a56'),('SC1','1d5874'),('SC2','2b7a94'),('SC3','459db0'),('SC4','74c3c9'),      # teal scales
 ('BE0','c2a06c'),('BE1','f0d59a'),('BE2','ffeabb'),                                        # belly
 ('IC0','1c93cf'),('IC1','2fb6e4'),('IC2','66dcf4'),('IC3','b4f1fc'),                       # crystals
 ('MB0','3f8fae'),('MB1','63b2c8'),('MB2','8ccfdb'),('MB3','b9e6e6'),                       # membranes
 ('MO0','4a2348'),('MO1','b4567a'),                                                         # mouth, tongue
 ('CL0','cfb27c'),('CL1','ffe9b8'),                                                         # claws
 ('EY0','fff2a0'),('EY1','0b1c2e'),                                                         # eye, pupil/lid
  ('FR0','f4fdff'),('FR1','9beefc'),('FR2','4fd2f2'),('FR3','2c9fdc')]                                                                          # frost breath
NAMES=[n for n,_ in _P]
for i,(n,_) in enumerate(_P): globals()[n]=i
HEX=[h for _,h in _P]
SRGB=np.array([[int(h[i:i+2],16) for i in(0,2,4)] for h in HEX],float)/255
LIN=np.where(SRGB<=.04045,SRGB/12.92,((SRGB+.055)/1.055)**2.4).astype(np.float32)
# self-light and translucency per colour
GLOW=np.zeros(len(_P),np.float32); 
for n,g in dict(IC0=.12,IC1=.16,IC2=.16,IC3=.14,EY0=.95,FR0=.62,FR1=.42,FR2=.34,FR3=.22).items(): GLOW[globals()[n]]=g
TRANS=np.zeros(len(_P),np.float32)
for n,g in dict(MB0=.75,MB1=.85,MB2=.9,MB3=.9,FR1=.4,FR2=.4,IC0=.4,IC1=.5,IC2=.5,IC3=.5).items(): TRANS[globals()[n]]=g
WEIGHT=np.ones(len(_P),np.float32)
for n,g in dict(CL0=1.8,CL1=1.8,IC0=1.5,IC1=1.5,IC2=1.5,IC3=1.6,SC1=1.05).items(): WEIGHT[globals()[n]]=g

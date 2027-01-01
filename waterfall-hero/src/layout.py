"""Level layout of "Down the moonlit river": the one source of truth for art, checker and level.json.
All y values are the line the feet stand on (first solid pixel row). x grows to the right."""
import numpy as np, math
W,H=4800,320
T=6.0                      # every timed thing has a period that divides 6 s
def n1(n,s,seed):          # smooth 1-d noise 0..1, global x
    r=np.random.default_rng(seed); g=r.random(int(n/s)+3); x=np.arange(n)/s; i=x.astype(int); u=x-i; u=u*u*(3-2*u); return g[i]*(1-u)+g[i+1]*u
UND=n1(W,9,3)
solids=[]; ledges=[]; stones=[]; lilies=[]; logs=[]; water=[]; wind=[]; lanterns=[]; petals=[]
def top_of(x0,x1,y,rnd=6,und=2.4):
    t=[]
    for x in range(x0,x1):
        d=min(x-x0,x1-1-x)+.5; e=0
        if d<rnd: e=(1-math.sqrt(1-(1-d/rnd)**2))*min(rnd*.55,7)
        t.append(int(round(y+(UND[x]-.35)*und*(1 if rnd>3 else .5)+e)))
    return t
def B(x0,x1,y,bot=H,kind='rock',rnd=11,und=5.5,**k):
    solids.append(dict(x0=x0,x1=x1,y=y,top=top_of(x0,x1,y,rnd,und),bottom=bot,kind=kind,**k))
def C(x0,x1,y,a=6,s=17,kind='ceiling'):      # hanging rock: solid from the top of the world down to y (ragged)
    n=n1(W,s,91); n2=n1(W,5,92); solids.append(dict(x0=x0,x1=x1,y=0,top=[0]*(x1-x0),bottom=[int(y+(n[x]-.5)*2*a+(n2[x]-.5)*3) for x in range(x0,x1)],kind=kind))
def L(x0,x1,y,kind='ledge',und=1.6,top=None,**k):
    ledges.append(dict(x0=x0,x1=x1,y=y,top=top or top_of(x0,x1,y,3,und),kind=kind,**k))
def bridge(x0,x1,y0,y1,sag,**k):
    n=x1-x0; L(x0,x1,min(y0,y1),'bridge',top=[int(round(y0+(y1-y0)*i/n+sag*4*(i/n)*(1-i/n))) for i in range(n)],**k)
def M(x0,x1,y,phase=None,lantern=None,period=3.0,on=2.2): stones.append(dict(x0=x0,x1=x1,y=y,period=period,on=on,phase=phase,lantern=lantern))
def lily(x,y,w=40): lilies.append(dict(x0=x,x1=x+w,y=y,sink_after=1.3,back_after=1.6))
def log(xa,xb,y,w=48,phase=0.): logs.append(dict(xa=xa,xb=xb,w=w,y=y,period=T,phase=phase))      # left edge travels xa..xb, cosine
def P(*pts): petals.extend([dict(x=x,y=y) for x,y in pts])
def LN(x,y,name,lit=False): lanterns.append(dict(id=f'L{len(lanterns)}',x=x,y=y,name=name,lit=lit))

# ---- 1 the pool ------------------------------------------------------------------------------------------------
B(0,46,232,kind='orig',rnd=3,und=0); B(46,60,238,kind='orig',rnd=3,und=0); L(62,80,212,'cliffledge'); L(84,113,184,'veil')
B(60,129,257,kind='poolfloor',rnd=1,und=0); B(70,83,249,kind='orig',rnd=4,und=0); B(115,129,253,kind='orig',rnd=4,und=0)
B(129,154,236,kind='orig',rnd=3,und=0); B(154,198,227,rnd=13); LN(144,236,'the pool',True)
B(198,268,238); B(268,322,216,rnd=15); B(322,366,232); B(366,424,208,rnd=15); B(424,472,226); B(472,544,196,rnd=15); B(544,610,208); B(610,682,232,rnd=13)
L(436,464,170,'ledge'); L(396,426,146,'ledge'); LN(652,232,'the river stones')
P((76,232),(295,199),(396,190)); P((411,128)); P((98,169))
# ---- 2 the river -----------------------------------------------------------------------------------------------
B(706,751,242,kind='stone',rnd=7); B(768,798,238,kind='stone',rnd=7); B(798,868,268,kind='poolfloor',rnd=1,und=0); lily(813,250); B(868,940,238,rnd=13)
L(884,912,210,'needle'); L(924,952,184,'needle'); L(986,1016,166,'needle'); L(1050,1080,158,'needle')
log(962,1014,258); B(1096,1216,250,rnd=13,kind='island'); L(1096,1131,176,'branch'); L(1170,1204,206,'branch'); LN(1124,250,'the old willow')
lily(1244,260); lily(1307,260); B(1364,1411,250,kind='stone',rnd=7); log(1427,1450,256,phase=.5); B(1512,1642,244,rnd=13,kind='threshold')
P((758,222),(833,234),(1017,238),(1295,236)); P((938,168),(1001,150),(1065,142),(1113,160))
# ---- 3 the cavern ----------------------------------------------------------------------------------------------
B(1642,1704,232,kind='cave'); B(1704,1904,268,kind='cavefloor',rnd=1,und=6); L(1780,1804,242,'capstone'); B(1804,1884,214,bot=238,kind='slab',rnd=6); B(1896,1904,214,kind='cave',rnd=1,und=0)
B(1884,1896,214,kind='cave',rnd=1,und=0)
M(1714,1740,218,phase=0.); M(1758,1784,212,phase=.5); LN(1842,214,'the crystal cavern')
M(1926,1966,206,lantern='L3'); M(1988,2028,198,lantern='L3'); B(2042,2093,204,kind='cave'); L(1992,2016,172,'cap'); L(2034,2060,148,'cap'); L(2090,2118,136,'cap')
M(2104,2130,200,phase=0.); B(2140,2196,204,kind='cave'); B(2196,2242,184,kind='cave'); B(2242,2386,162,kind='mouth')
P((1727,202),(1771,196),(1975,180)); P((2004,156),(2047,132),(2104,120)); P((1836,256),(1866,256))
C(1640,1700,92); C(1700,1880,64); C(1880,2060,44); C(2060,2140,56); C(2140,2300,82)
# ---- 4 the pine forest -----------------------------------------------------------------------------------------
LN(2348,162,'the forest gate'); B(2386,3160,280,kind='forest',rnd=1,und=4)
L(2420,2474,174,'deck'); bridge(2474,2584,174,176,11); L(2584,2634,176,'deck'); wind.append(dict(kind='updraft',x0=2646,x1=2692,y0=116,y1=280,ay=-2300,vmax=105))
L(2706,2744,166,'deck'); L(2744,2838,166,'hollow'); L(2772,2806,134,'nook'); bridge(2838,2890,166,172,4); bridge(2914,2966,172,168,4); L(2966,3014,168,'deck')
wind.append(dict(kind='updraft',x0=3036,x1=3080,y0=96,y1=280,ay=-2300,vmax=105)); L(2990,3024,112,'bough'); L(3094,3150,168,'deck'); B(3150,3292,170,kind='cliffedge')
P((2403,146),(2669,140),(2902,146)); P((3008,96)); P((2560,264),(2920,262)); P((2789,118))
# ---- 5 the great falls -----------------------------------------------------------------------------------------
LN(3222,170,'the great falls')
B(3324,3370,156,bot=192,kind='shelf'); M(3390,3430,146,phase=0.); B(3448,3502,138,bot=178,kind='shelf'); B(3532,3584,152,bot=192,kind='shelf')
wind.append(dict(kind='fall',x0=3508,x1=3528,y0=92,y1=300,ay=500)); wind.append(dict(kind='updraft',x0=3598,x1=3644,y0=62,y1=300,ay=-2300,vmax=105))
L(3556,3588,72,'high'); B(3660,3764,108,kind='pinnacle',rnd=13); LN(3712,108,'the pinnacle')
M(3789,3829,116,phase=0.); M(3847,3887,126,phase=.6); B(3899,3942,136,bot=176,kind='shelf'); wind.append(dict(kind='fall',x0=3940,x1=3958,y0=100,y1=300,ay=500)); B(3955,4010,160,bot=202,kind='shelf'); B(4034,4088,186,kind='step'); B(4088,4146,212,kind='step')
P((3347,140),(3410,128),(3621,116),(3809,98),(3867,108),(3984,144)); P((3564,56),(3580,56))
# ---- 6 the lake of the moon ------------------------------------------------------------------------------------
B(4146,4236,244,kind='shore',rnd=13); LN(4196,244,'the lake shore')
B(4260,4304,256,kind='stone',rnd=7); lily(4330,262); B(4390,4436,256,kind='stone',rnd=7); M(4460,4500,252,phase=0.); M(4522,4562,248,phase=.6); B(4580,4800,250,kind='islet',rnd=15)
P((4350,242),(4448,234),(4511,228),(4620,234))
water+= [dict(name='first pool',x0=60,x1=129,y=252,kind='shallow'),dict(name='river',x0=682,x1=798,y=252,kind='deep'),dict(name='lily shallows',x0=798,x1=868,y=252,kind='shallow'),
 dict(name='lower river',x0=940,x1=1512,y=266,kind='deep'),dict(name='cave stream',x0=1904,x1=2140,y=262,kind='deep'),dict(name='gorge',x0=3292,x1=4034,y=300,kind='deep'),dict(name='lake',x0=4236,x1=4580,y=266,kind='deep')]
spawn=dict(x=40,y=232,facing=1); goal=dict(x=4690,y=250,w=28)
zones=[dict(id=1,name='The Pool',x0=0,x1=640),dict(id=2,name='The River Stones',x0=640,x1=1512),dict(id=3,name='The Cavern Behind the Water',x0=1512,x1=2300),dict(id=4,name='The Whispering Pines',x0=2300,x1=3165),dict(id=5,name='The Great Falls',x0=3165,x1=4090),dict(id=6,name='The Lake of the Moon',x0=4090,x1=4800)]
PHYS=dict(body_w=12,body_h=27,run=110.,jump_height=60.,g_up=1330.,g_down=1790.,run_accel=1400.,air_accel=1100.,stop=1600.,fall_max=560.,coyote=.10,buffer=.14,jump_cut=.45,step_up=6,air_step=5,snap_down=6)
def masks():
    """collision pictures: 0 empty, 1 solid, 2 one-way (top row only)"""
    m=np.zeros((H,W),np.uint8)
    for s in ledges:
        for i,t in enumerate(s['top']): m[t,s['x0']+i]=2
    for s in solids:
        for i,t in enumerate(s['top']):
            b=s['bottom']; b=b[i] if isinstance(b,list) else b; m[t:b,s['x0']+i]=1
    return m
# ---- small lives: seen, never harmful ---------------------------------------------------------------------------
ambient=[dict(kind='owl',x=1124,y=176),dict(kind='owl',x=3033,y=104),dict(kind='frog',x=846,y=238+12,hide=True),dict(kind='frog',x=726,y=242),dict(kind='frog',x=1200,y=250),dict(kind='frog',x=4222,y=244),
 dict(kind='fish',x=1070,y=272,period=5.0),dict(kind='fish',x=1219,y=272,period=7.0),dict(kind='fish',x=4306,y=272,period=6.0),dict(kind='fish',x=4502,y=272,period=8.0),
 dict(kind='moth',x=156,y=204,r=12),dict(kind='moth',x=662,y=200,r=12),dict(kind='moth',x=1842,y=182,r=14),dict(kind='moth',x=2362,y=130,r=12),dict(kind='moth',x=3236,y=138,r=12),dict(kind='moth',x=4205,y=212,r=12)]
ambient=[a for a in ambient if not a.pop('hide',False)]
fireflies=[dict(x=x,y=y,r=r) for x,y,r in ((210,214,14),(352,206,16),(570,186,16),(1080,226,18),(1186,214,18),(2320,142,14),(2404,236,20),(2440,226,14),(2496,248,22),(2548,232,18),(2580,214,16),(2640,240,20),(2700,222,14),(2760,232,16),(2830,246,20),(2872,214,18),(2918,236,22),(2960,206,14),(3020,240,18),(3064,222,16),(3118,236,14),(3180,146,14),(4170,222,16),(4606,226,16),(4660,214,14),(4730,226,18))]

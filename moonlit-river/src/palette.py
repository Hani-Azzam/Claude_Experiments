"""One shared palette. Entries 0..207 are exactly those of the original picture (same order, same cycles); 208..248 are new; 249..254 free; 255 transparent."""
import numpy as np, colorsys
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lerp(a,b,t): return tuple(a[i]+(b[i]-a[i])*t for i in range(3))
def ramp(stops,n): s=[rgb(h) for h in stops]; return [lerp(s[int(i*len(s)/n)],s[(int(i*len(s)/n)+1)%len(s)],i*len(s)/n%1) for i in range(n)]
pal=[]; cyc=[]; names={}
def add(name,cols):
    i=len(pal); pal.extend([rgb(c) if isinstance(c,str) else c for c in cols]); names[name]=[i,len(cols)]; return i
def cycle(name,key,cols,turns): i=add(key,cols); cyc.append(dict(name=name,key=key,start=i,length=len(cols),turns_per_loop=turns)); return i
SK=add('SK',('#070b1f','#0a1430','#0f2145','#15325a','#1d4a6e','#2b6a80'))
ROCK=add('ROCK',('#081322','#0e2036','#163350','#204d69','#327283','#5aa79f','#9fdcc0'))
FAR=add('FAR',('#12294a','#183757','#214b69')); MOSS=add('MOSS',('#0f3b3a','#1b6650','#3a9c5f','#8bd873'))
SIL=add('SIL',('#040812','#07101c','#0a1a2a','#10283a')); MOON=add('MOON',('#fdf6d8','#e3e0c4','#b9c6b8','#5f8f9a'))
WOOD=add('WOOD',('#2a1524','#5b2a34','#9a4638','#d9713f','#ffc46b','#fff2b8')); FOX=add('FOX',('#1b1230','#ee7430','#b5432f','#fff0d2','#35d0ba','#ffab52'))
WF=cycle('waterfall','WF',ramp(('#eafff4','#a6ecdf','#5cc3cc','#2f8fb0','#3aa0b8','#74d6d6','#2b7ea6','#58b9c8'),16),6)
PO=cycle('pool ripples','PO',ramp(('#0f2c4c','#133a5c','#1a4f70','#2f8695','#174565','#10304f'),16),2)
RF=cycle('moon glitter','RF',ramp(('#fdf6d8','#8fc3bd','#2f7d90','#174c6c','#174c6c','#4e9aa4'),16),2)
MI=cycle('mist','MI',ramp(('#eafff4','#b5efe4','#7ad3d2','#4aa9b8','#7ad3d2'),12),3)
AU=[cycle('aurora '+k,'AU'+k[0],ramp(c,20),1) for k,c in (('low',('#0f2145','#12385a','#16505f','#12385a','#10284f')),('mid',('#15325a','#1c6a72','#2b9a80','#1f6f7c','#2b3a78')),('high',('#1d4a6e','#38c090','#9df5b0','#3fb5a0','#6a5bc0')))]
TW=cycle('stars','TW',ramp(('#ffffff','#9fb8d8','#2a4470','#16284e','#16284e','#4a6a98'),12),1)
FF=cycle('fireflies','FF',[rgb('#fffbc0')]+[rgb('#07101c')]*21+[rgb('#3a5a34'),rgb('#b8c24a')],1)
LG=cycle('lantern flicker','LG',ramp(('#fff2b8','#ffd88a','#ffc46b','#ffe09a'),6),6)
LW=cycle('lantern glow','LW',ramp(('#5b3a3c','#6b4440','#553638','#75493f'),6),6)
assert len(pal)==208
MID=add('MID',('#0b1a32','#10253f','#17364f')); BARK=add('BARK',('#110f20','#261d30','#43303c','#6e5148'))
CR=add('CR',('#262a68','#5558c0','#b3bcff')); CP=cycle('crystal pulse','CP',ramp(('#eafcff','#a3e6ff','#6aa8f0','#5a68d0','#7a86e8'),8),1)
FX=add('FX',('#1b7f95','#dfb08e','#5a2a3a','#ff8f9a')); PET=add('PET',('#ffffff','#ffe3f1','#d99ac8'))
WD=cycle('deep falls','WD',ramp(('#5cb9c8','#2f86a8','#1d5f88','#154a72','#1a567c','#2a7ca0','#134268','#1f6a90'),16),6)
FREE0=len(pal); CLEAR=255; LOOP_MS=3840
def base():
    a=np.zeros((256,3)); a[:len(pal)]=np.array(pal,float); return a
def grade(a,key,mul=(1,1,1),to=None,t=0.,sat=1.):
    i,n=names[key]; b=a[i:i+n]*np.array(mul)
    if to is not None: b=b*(1-t)+np.array([rgb(c) for c in to],float)*t if len(to)==n else b*(1-t)+np.array(rgb(to[0]),float)*t
    g=b.mean(1,keepdims=True); a[i:i+n]=np.clip(g+(b-g)*sat,0,255)
def zone_bases():
    z=[]; b=base(); z.append((0,b.copy())); z.append((560,b.copy()))
    a=base()   # 2 river: a little greener and calmer
    for k,m in (('AUl',(.95,1,1)),('AUm',(.8,.9,1)),('AUh',(.7,.85,.95))): grade(a,k,m)
    grade(a,'SK',(1.05,1.1,1.05)); grade(a,'ROCK',(1.05,1.03,.98)); z.append((900,a.copy())); z.append((1400,a.copy()))
    a=base()   # 3 cavern: violet blue rock, mint moss
    grade(a,'ROCK',to=('#080a1c','#121534','#20264f','#343f78','#5063a2','#7f9ccc','#c4e2f2'),t=.85); grade(a,'MOSS',to=('#0c2f42','#12606e','#2aa093','#86f0cc'),t=.8)
    grade(a,'PO',to=('#1a2c66',),t=.22); grade(a,'BARK',(.9,.9,1.2)); z.append((1660,a.copy())); z.append((2180,a.copy()))
    a=base()   # 4 forest: green haze
    grade(a,'SK',to=('#06141c','#09202a','#0e303a','#14444a','#1d5e5c','#2f7c70'),t=.8); grade(a,'FAR',to=('#0e2f3a','#134048','#1c5658'),t=.8); grade(a,'MID',to=('#081a24','#0c2831','#143c42'),t=.8)
    grade(a,'ROCK',to=('#07141c','#0c232d','#133841','#1e5355','#34776c','#63a886','#a9dcab'),t=.6); grade(a,'MOSS',(.9,.92,.85)); grade(a,'BARK',(.62,.86,1.08)); grade(a,'WOOD',(.9,.95,1.))
    for k in ('AUl','AUm','AUh'): grade(a,k,(.8,.95,.85))
    z.append((2470,a.copy())); z.append((3010,a.copy()))
    a=base()   # 5 great falls: wide indigo sky, strongest aurora
    grade(a,'SK',(1.0,1.05,1.25)); grade(a,'ROCK',(1.0,1.04,1.12)); grade(a,'AUl',(1.05,1.25,1.2)); grade(a,'AUm',(1.15,1.3,1.2)); grade(a,'AUh',(1.15,1.12,1.12)); grade(a,'FAR',(1,1.05,1.2))
    z.append((3230,a.copy())); z.append((3960,a.copy()))
    a=base()   # 6 lake: silver and lilac
    grade(a,'SK',to=('#0a0f2b','#101c42','#1a2f5e','#294879','#3f6892','#6690a8'),t=.85); grade(a,'FAR',to=('#1b3560','#2a4a78','#416a92'),t=.8); grade(a,'MID',to=('#101f42','#182f58','#23456f'),t=.8)
    grade(a,'ROCK',to=('#0a1428','#122342','#1d3a62','#2e5680','#4b7f9c','#7fb0b8','#c8e6d8'),t=.6); grade(a,'PO',to=('#3a5c90',),t=.28)
    for k in ('AUl','AUm','AUh'): grade(a,k,(.95,.9,1.1))
    z.append((4230,a.copy())); z.append((4800,a.copy())); return z
ZB=zone_bases()
def at(x):
    """base palette for a camera centre x (float array 256x3)"""
    for (x0,a),(x1,b) in zip(ZB,ZB[1:]):
        if x<=x1: t=min(1,max(0,(x-x0)/max(1,x1-x0))); return a+(b-a)*t
    return ZB[-1][1]
def turned(b,ms):
    """palette at time ms: every cycle moves by a fractional offset, as in the original"""
    p=b.copy()
    for c in cyc:
        s,n=c['start'],c['length']; o=ms/LOOP_MS*n*c['turns_per_loop']; q=(np.arange(n)-o)%n; a=q.astype(int)%n; f=(q-np.floor(q))[:,None]; p[s:s+n]=b[s+a]*(1-f)+b[s+(a+1)%n]*f
    return np.clip(np.round(p),0,255).astype(np.uint8)
if __name__=='__main__': print(FREE0,names)

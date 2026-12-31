"""The moon at any whole radius (12..48), drawn like the original one: flat light, a few seas, a dithered halo."""
import numpy as np
from paint import B8
from palette import *
def disc(r):
    p=int(r*1.28)+2; n=2*p+1; Y,X=np.mgrid[-p:p+1,-p:p+1]; k=r/12.; im=np.full((n,n),255,np.uint8); D=B8[Y%8,X%8]; d=np.hypot(X,Y)
    im[(d<r*1.25)&(d>=r)&(D<.45)]=MOON+3; im[(d<r*1.12)&(d>=r)&(D<.6)&(r>14)]=MOON+3; im[d<r]=MOON; e=np.hypot(X+4*k,Y+3*k)
    im[(d<r)&(e+ (D-.5)*(k-1)*1.6>11.2*k)]=MOON+1
    for x,y,q in ((-3,-4,2.6),(4,3,3.2),(2,-7,1.4),(-5,5,1.6))+(((-7.5,-1,1.2),(0,8,1.9),(7,-4,1.3),(-1,1,1.0),(5,8,1.1),(-6,-7.5,.9),(1.5,-1.5,.6)) if r>16 else ()): im[(np.hypot(X-x*k,Y-y*k)+(D-.5)*(k-1)*.9<q*k)&(d<r)]=MOON+1
    if r>20:
        for x,y,q in ((-3.4,-4.3,1.2),(4.6,3.6,1.7),(0.3,8.3,.9)): im[(np.hypot(X-x*k,Y-y*k)+(D-.5)*2<q*k)&(d<r)]=MOON+2
    im[(d<r)&(e+(D-.5)*(k-1)*1.6>13.6*k)]=MOON+2; return im
def draw(f,r,x,y):
    a=disc(r); p=a.shape[0]//2; vh,vw=f.shape
    for j in range(a.shape[0]):
        Y=y-p+j
        if 0<=Y<vh:
            for i in range(a.shape[1]):
                X=x-p+i
                if 0<=X<vw and a[j,i]!=255: f[Y,X]=a[j,i]

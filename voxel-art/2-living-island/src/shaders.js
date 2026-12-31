// One vertex program moves every cube. Time goes in as a uniform, so a frame costs a few uniforms, not matrices.
export const NOBJ = 17;
const COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DShadow;
uniform float uT, uW, uD, uFlight, uNight, uGlow, uStop, uThud;
uniform vec3 uCam, uSun, uSeedP;
uniform mat4 viewMatrix, projectionMatrix, uLightM;
uniform vec4 uObjA[${NOBJ}], uObjB[${NOBJ}], uRip;
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
vec3 flyPos(vec3 c, float r, float w){
  return c + vec3(sin(w*.9+r*40.)*2.2 + sin(w*2.1+r*17.)*.5, sin(w*1.3+r*23.)*1.1 + .4, cos(w*.8+r*31.)*2.2 + sin(w*1.7+r*9.)*.5);
}
float flyLit(float r, float w){ return smoothstep(-.35,.5,sin(w*2.2+r*50.)); }
`;
export const vert = /* glsl */`
in vec3 position;             // x: face axis, yz: corner in 0..1
in vec4 iA;                   // grid position, birth
in vec4 iB;                   // colour change time, dissolve delay, style + sway, random
in vec4 iC, iD;               // colour + emission, second colour + lamp light
in uvec2 iE;                  // corner occlusion, 6 faces x 4 corners x 2 bits
in vec4 iF, iG;               // sky visibility per face, object id
out vec3 vC, vW; out vec2 vUv; flat out vec3 vN; flat out vec4 vAO; flat out vec4 vX; // vX: visibility, lamp, emission, water
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
float back(float t, float s){ t=clamp(t,0.,1.)-1.; return 1.+(s+1.)*t*t*t+s*t*t; }
float bounce(float t){ t=clamp(t,0.,1.); if(t<.6){ t/=.6; return t*t; } t=(t-.8)/.2; return 1.-(1.-t*t)*.09; }
mat3 ry(float a){ float c=cos(a),s=sin(a); return mat3(c,0.,-s,0.,1.,0.,s,0.,c); }
mat3 rz(float a){ float c=cos(a),s=sin(a); return mat3(c,s,0.,-s,c,0.,0.,0.,1.); }
mat3 rx(float a){ float c=cos(a),s=sin(a); return mat3(1.,0.,0.,0.,c,s,0.,-s,c); }
void main(){
  int st=int(iB.z); float ex=fract(iB.z), rnd=iB.w; vec3 P=iA.xyz, sc=vec3(1.); mat3 M=mat3(1.); bool rotd=false, core=false;
  float tb=uT-iA.w, tS=uT-iB.x, emis=iC.a, mixC=smoothstep(0.,.09,tS), water=0.; vec3 cA=iC.rgb, cB=iD.rgb; float fade=1.;
  gl_Position=vec4(2.,2.,2.,1.);
  if(st!=12 && tb<=0.) return; if(st==13){ if(uD<=0.?uT>iB.x:uD<iB.y-.32) return; st=0; tS=-1.; mixC=0.; core=true; }
  if(st==0){ bool clod=ex>.4; float k=clamp(tb/(clod?.3:.46),0.,1.); sc*=back(k,2.3); P.y-=(1.-k)*(1.-k)*(clod?.6:3.5); if(tS>0.&&tS<.36) P.y+=sin(tS/.36*3.14159)*.62; }
  else if(st==1){ float k=clamp(tb/.42,0.,1.); sc*=min(1.,k*5.); P.y+=(1.-bounce(k))*8.; float q=clamp((tb-.42)/.18,0.,1.); }
  else if(st==2){ sc*=back(tb/.5,2.6); if(tS>0.&&tS<.4) sc*=1.+.2*sin(tS/.4*3.14159); }
  else if(st==3){ // water: bands run along the flow, the pond shimmers
    float k=clamp(tb/.34,0.,1.); sc*=back(k,1.6); bool surf=ex>=.5; float e=surf?ex-.5:ex; bool pond=e>=.25; bool fall=(pond?e-.25:e)>=.1;
    float q=uW*(fall?7.:4.2)-iB.x; float band=fract(q*.16+h11(P.x*1.7+P.z*3.1)*.3);
    mixC = pond ? smoothstep(.86,.97,sin(P.x*.9+uW*1.3+sin(P.z*.7-uW*.8)*2.)*.5+.5)*.55 : (fall?.42:.0)+smoothstep(.72,.8,band)*(1.-smoothstep(.93,1.,band))*(fall?.55:.62);
    if(k<1.) mixC=max(mixC,1.-k); water=surf?1.:.5; if(surf) P.y+= pond? sin(uW*1.6+P.x*.5+P.z*.35)*.045-.02 : -.02; }
  else if(st==4){ sc*=back(tb/.3,1.8); }
  else if(st==5){ float z=ex>.85?.46:ex>.65?.62:1.; sc*=back(tb/.42,3.)*z; P.y-=(1.-z)*.5; }
  if(st==2||st==4||st==5){ float a=(st==5)?(ex>.65?.012:0.):ex; P.x+=sin(uW*1.15+rnd*30.)*a*3.2; P.z+=cos(uW*.9+rnd*50.)*a*2.; }
  if(st==5 && ex>.4 && ex<.6) P.y-=.04;
  if(st==6){ // waterfall cubes over the lip
    float per=1.5, q=uW/per+rnd, k=floor(q), f=q-k, em=(k-rnd)*per; if(em<iA.w||em>uStop) return; float s=f*per;
    P.y-=4.*s+13.*s*s; float a=iB.x; P.xz+=vec2(cos(a),sin(a))*(s*1.1)+(vec2(h11(rnd*91.+k),h11(rnd*37.+k*3.))-.5)*f*1.8;
    sc*=.98*(1.-smoothstep(.5,1.,f)*.85); mixC=mix(step(.6,h11(rnd*57.+k))*.75, 1., smoothstep(.25,.8,f)); water=.5; }
  else if(st==7){ // petals, leaves, snow, pollen
    float per=iB.x, q=uW/per+rnd, k=floor(q), f=q-k; if((k-rnd)*per<iA.w-.01||(k-rnd)*per>uStop) return; float hh=h11(rnd*77.+k);
    P.y-=f*iG.w*255.; P.x+=sin(uW*1.1+rnd*60.)*1.3+f*5.; P.z+=cos(uW*.8+rnd*90.)*1.3+f*2.; sc*=.36*smoothstep(0.,.08,f)*(1.-smoothstep(.88,1.,f));
    M=ry(uW*1.3+rnd*9.)*rx(uW*1.9+hh*9.); rotd=true; }
  else if(st==8){ float q=uW*.3+rnd,k=floor(q),f=q-k; if((k-rnd)/.3<iA.w||(k-rnd)/.3>uStop) return; P+=vec3(f*f*3.5+sin(f*7.+rnd*20.)*.4, f*7.5, f*1.2); sc*=mix(.45,1.15,smoothstep(0.,.5,f))*(1.-smoothstep(.55,1.,f)); }
  else if(st==9){ P=flyPos(P,rnd,uW); sc*=.34*uNight*flyLit(rnd,uW); emis=1.; if(sc.x<.02) return; }
  else if(st==10){ float q=uW*1.15+rnd,k=floor(q),f=q-k; if((k-rnd)/1.15<iA.w||(k-rnd)/1.15>uStop) return; float a=h11(rnd*13.+k*1.7)*6.283, early=1.+1.3*(1.-smoothstep(.6,1.8,tb)); P+=vec3(cos(a)*f*1.7,(4.*f*(1.-f))*1.5*early-.2,sin(a)*f*1.7); sc*=.52*(1.-f*.5); }
  else if(st==14){ float s=tb/.6; if(s>=1.||uD>0.) return; float q=1.-(1.-s)*(1.-s), a=iB.x; P+=vec3(cos(a)*(2.1+q*(4.4+rnd*2.)),(rnd*1.2+.2)*4.*q*(1.-q)-q*.8,sin(a)*(2.1+q*(4.4+rnd*2.))); sc*=(.45+.4*rnd)*(1.-s*s); M=ry(a+s*4.)*rx(s*5.); rotd=true; }
  if(st<=5) P.y-=uThud;
  if(st>=6&&st<=10&&uD>0.) sc*=1.-smoothstep(.35,1.5,uD);
  int o=int(iG.z*255.+.5); bool sky=false;
  if(o>0){ vec4 A=uObjA[o],B=uObjB[o]; float s=A.w; if(s<.01) return; if(ex>.7) sc*=.46; else if(ex>.4) P.y+=B.w*max(abs(P.x)-.75,0.)*.6; else if(ex>.1){ P.y-=B.w*2.; P.z+=B.w*.55; }
    vec3 sq=vec3(inversesqrt(B.z),B.z,inversesqrt(B.z)); if(o==2){ float k=clamp((uT-iA.w)/.4,0.,1.); if(k<=0.) return; sc*=back(k,2.2); sq=vec3(1.); }
    M=ry(B.x)*rz(B.y); rotd=true; P=A.xyz+M*(P*s*sq); sc*=s*sq; sky=o>10;
#ifdef DEPTH
    if(sky) return;
#endif
  }
  // ripple from a tap
  if(uRip.w>0.&&!sky){ float d=length(P.xz-uRip.xz), w=uRip.w*26.; float g=exp(-pow((d-w)*.42,2.))*exp(-uRip.w*1.9); P.y+=g*1.5; }
  // collapse: come loose, drop a little, then spiral into the next seed
  float gl=0.; if(uD>0. && iB.y<50.){ float td=clamp((uD-iB.y)/uFlight,0.,1.), sh=clamp((uD-iB.y+.25)/.25,0.,1.);
    if(td>=1.) return; float hr=h11(rnd*311.+iA.x*7.1+iA.y*3.3+iA.z*1.7);
    if(td<=0.) P.xz+=vec2(sin(uD*60.+hr*20.),cos(uD*54.+hr*30.))*.06*sh;
    else { // three arms of cubes, turning and tightening around the seed
      float h2=h11(rnd*173.+iA.z*5.3+iA.x*2.9+iA.y*1.1), lift=smoothstep(.0,.42,td), pull=smoothstep(.22,1.,td); vec2 c=P.xz-uSeedP.xz; float r0=length(c)+.001, a0=atan(c.y,c.x);
      float r1=mix(r0,6.+23.*sqrt(h2),lift*.85), r=r1*(1.-pow(pull,1.55)), ps=r*.165, u=2.0944, k=floor((a0+ps)/u+.5);
      float aa=k*u-ps+(hr-.5)*(.78-.35*pull)+(h2-.5)*.3, a=mix(a0,aa,smoothstep(.04,.5,td)); a-=td*td*(3.-2.*td)*4.4+td*.5;
      float y=mix(P.y,uSeedP.y-2.5*(1.-pull)+(h2-hr)*(1.+r*.16),smoothstep(.02,.62,td)); y-=sin(min(td*3.2,1.)*3.14159)*(1.+hr*2.);
      P=vec3(uSeedP.x+cos(a)*r,y,uSeedP.z+sin(a)*r); float thin=core?1.-smoothstep(.02,.2+.2*hr,td)*1.:1.; sc*=mix(1.,.5,smoothstep(.05,.6,td))*(1.-smoothstep(.9,1.,td))*thin; if(sc.x<.02) return;
      M=ry(td*(4.+hr*5.))*rx(td*(3.+hr*6.))*M; rotd=true; gl=smoothstep(.35,1.,td)*.8; water=0.; } }
  // three faces towards the viewer are enough for a cube
  vec3 V=
#ifdef DEPTH
    uSun;
#else
    uCam-P;
#endif
  if(rotd) V=V*M;
  int ax=int(position.x); vec3 S=vec3(V.x<0.?-1.:1.,V.y<0.?-1.:1.,V.z<0.?-1.:1.); vec2 q=position.yz-.5; vec3 c,n=vec3(0.);
  if(ax==0){ c=vec3(S.x*.5,q.x,q.y); n.x=S.x; } else if(ax==1){ c=vec3(q.x,S.y*.5,q.y); n.y=S.y; } else { c=vec3(q.x,q.y,S.z*.5); n.z=S.z; }
  if(water>.9) { if(c.y>0.) c.y-=.2; }
  c*=sc; vec3 wp=P+(rotd?M*c:c);
#ifdef DEPTH
  gl_Position=uLightM*vec4(wp,1.);
#else
  vN=rotd?M*n:n; vW=wp; vUv=position.yz; gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
  float sg=ax==0?S.x:ax==1?S.y:S.z; int f=ax*2+(sg<0.?1:0); uint bits=((f<3?iE.x:iE.y)>>uint((f%3)*8))&255u;
  vAO=vec4(float(bits&3u),float((bits>>2)&3u),float((bits>>4)&3u),float((bits>>6)&3u))/3.;
  float vis=f==0?iF.x:f==1?iF.y:f==2?iF.z:f==3?iF.w:f==4?iG.x:iG.y;
  vec3 col=mix(lin(cA),lin(cB),clamp(mixC,0.,1.)); col=mix(col,vec3(1.,.80,.50),gl*.6);
  if(st==9) col=vec3(1.,.86,.42);
  vC=col; vX=vec4(vis,iD.a,emis*(st==1?step(rnd*.7,uNight*1.02):1.)+gl*.5+(st==1&&emis>.5?10.:0.),water+(sky?4.:0.));
#endif
}`;
export const vertex = COMMON + vert;
export const frag = /* glsl */`
in vec3 vC, vW; in vec2 vUv; flat in vec3 vN; flat in vec4 vAO; flat in vec4 vX;
uniform vec3 uSunC, uAmbC, uGndC, uFogC, uLampC; uniform sampler2DShadow uSh; uniform float uShT, uVis;
out vec4 o;
float shadow(vec3 p){ vec4 q=uLightM*vec4(p,1.); vec3 s=q.xyz*.5+.5; if(s.x<=0.||s.x>=1.||s.y<=0.||s.y>=1.) return 1.; s.z-=.0009;
  float r=1.5*uShT; return (texture(uSh,s)*2.+texture(uSh,s+vec3(r,r*.4,0.))+texture(uSh,s+vec3(-r*.4,r,0.))+texture(uSh,s+vec3(-r,-r*.4,0.))+texture(uSh,s+vec3(r*.4,-r,0.)))/6.; }
vec3 shoulder(vec3 c){ vec3 t=max(c-.68,0.); return min(c,vec3(.68))+.34*(1.-exp(-t/.34)); }
void main(){
  bool sky=vX.w>3.; float wat=sky?vX.w-4.:vX.w; float ndl=max(dot(vN,uSun),0.);
  float a=mix(mix(vAO.x,vAO.y,vUv.x),mix(vAO.z,vAO.w,vUv.x),vUv.y); float ao=mix(.42,1.,a*a*(3.-2.*a));
  float vis=mix(.78,vX.x,uVis); float sh=ndl>0.?(sky?1.:shadow(vW+vN*.09)):0.;
  vec3 amb=mix(uGndC,uAmbC,vN.y*.5+.5)*mix(.3,1.08,vis)*ao;
  vec3 L=amb+uSunC*ndl*sh*mix(.72,1.,ao);
  float lamp=vX.y*uNight; L+=uLampC*lamp*(.55+.45*max(0.,vN.y+.3))*mix(.7,1.,ao);
  vec3 c=vC*L; float em=vX.z;
  if(em>9.){ em-=10.; vec3 on=vec3(1.,.74,.27)*1.5; c=mix(c,on,clamp(em,0.,1.)*uNight); }
  else c=mix(c,vC*1.25,min(em,1.)*mix(.35,1.,uNight));
  if(wat>.9&&vN.y>.5){ c=mix(c,uFogC,.12); }
  // the cube grid itself: a thin lit bevel on top edges, a soft seam elsewhere
  vec2 fw=max(fwidth(vUv),vec2(1e-4)); vec2 e2=min(vUv,1.-vUv); float w=.055; vec2 k=smoothstep(vec2(w)+fw,vec2(w)-fw*.2,e2); float ed=max(k.x,k.y)*clamp(1.4-max(fw.x,fw.y)*7.,0.,1.);
  c*=1.+ed*(vN.y>.5?.085*ndl*sh+.02-.09*(1.-a):-.10);
  float fog=smoothstep(-4.,-34.,vW.y)*.34+(sky?.10:0.); c=mix(c,uFogC,fog);
  c=shoulder(c); float l=dot(c,vec3(.2126,.7152,.0722)); c=max(mix(vec3(l),c,1.02),0.);
  o=vec4(pow(c,vec3(1./2.2)),1.);
}`;
export const fragment = COMMON + frag;
export const depthFragment = COMMON + 'out vec4 o; void main(){ o=vec4(1.); }';
export const skyVertex = `precision highp float; in vec3 position; out vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,.99999,1.); }`;
export const skyFragment = /* glsl */`precision highp float; in vec2 v; out vec4 o; uniform vec3 uTop,uBot; uniform float uStar,uAz,uAsp,uW,uTilt; uniform vec2 uGl; uniform vec3 uGlC;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
void main(){ float y=v.y; vec3 c=mix(uBot,uTop,smoothstep(.02,1.02,y)); vec2 d=vec2((v.x-.5)*uAsp,y-.52); float r=length(d); c+=(uBot-c)*.55*exp(-r*r*5.5);
  c=mix(c,uGlC,uGl.x*exp(-dot(d-vec2(0.,uGl.y),d-vec2(0.,uGl.y))*14.));
  if(uStar>.01){ float N=26.; vec2 g=vec2((v.x-.5)*uAsp*N/1.+uAz*N*1.5915494,(y+uTilt)*N); vec2 id=floor(g); id.x=mod(id.x,floor(N*10.)); float s=h(id); vec2 f=fract(g); float z=.05+.05*step(.985,s); vec2 p=vec2(h(id+7.),h(id+19.))*.7+.15; vec2 q=abs(f-p); if(s>.86&&q.x<z&&q.y<z) c+=uStar*(.35+.5*h(id+3.))*(.7+.3*sin(uW*2.+s*400.))*smoothstep(.15,.6,y); }
  o=vec4(c+(h(gl_FragCoord.xy)-.5)/255.,1.); }`;
export const haloVertex = COMMON + /* glsl */`
in vec3 position; in vec4 iA, iB; out vec2 v; flat out float vI; // iB: size, strength, kind, random
void main(){ vec3 P=iA.xyz; float I=iB.y, s=iB.x; int k=int(iB.z);
  if(k==0){ I*=uNight*step(iA.w,uT)*(uD>0.?1.-smoothstep(0.,.5,uD):1.)*(.94+.06*sin(uW*5.+iB.w*40.)); } else if(k==1){ P=flyPos(P,iB.w,uW); I*=uNight*flyLit(iB.w,uW)*step(iA.w,uT)*(uD>0.?1.-smoothstep(.2,.9,uD):1.); } else { P=uSeedP; I*=uGlow; s*=1.+.08*sin(uW*6.28318); }
  v=position.xy; vI=I; if(I<.004){ gl_Position=vec4(2.); return; }
  vec4 q=viewMatrix*vec4(P,1.); q.xy+=position.xy*s; q.z+=k==2?3.5:1.6; gl_Position=projectionMatrix*q; }`;
export const haloFragment = `precision highp float; in vec2 v; flat in float vI; out vec4 o; uniform vec3 uHC; void main(){ float r=dot(v,v); if(r>1.) discard; float a=pow(1.-r,3.)*vI; o=vec4(uHC*a,a); }`;

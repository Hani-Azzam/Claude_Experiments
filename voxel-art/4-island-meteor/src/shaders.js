// The island's own vertex program, extended for the film. A cube still gets its place, sway and shimmer from the grid (so the calm
// island is drawn exactly as before), then the film moves it with a position, a turn and a scale per cube, worked out in debris.js.
// All colours leave the fragment programs as linear light above 1 where they glow. The final tone curve is in post.js.
export const NOBJ = 17;
const COMMON = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DShadow;
uniform float uT, uW, uD, uFlight, uNight, uGlow, uStop, uThud, uGem;
uniform vec3 uCam, uSun, uSeedP, uShake;
uniform mat4 viewMatrix, projectionMatrix, uLightM;
uniform vec4 uObjA[${NOBJ}], uObjB[${NOBJ}], uObjQ[${NOBJ}], uRip;
float h11(float p){ p=fract(p*.1031); p*=p+33.33; p*=p+p; return fract(p); }
vec3 flyPos(vec3 c, float r, float w){
  return c + vec3(sin(w*.9+r*40.)*2.2 + sin(w*2.1+r*17.)*.5, sin(w*1.3+r*23.)*1.1 + .4, cos(w*.8+r*31.)*2.2 + sin(w*1.7+r*9.)*.5);
}
mat3 qm(vec4 q){ vec3 a=q.xyz*2., x=a*q.x, w=a*q.w; float yy=a.y*q.y, yz=a.y*q.z, zz=a.z*q.z; return mat3(1.-yy-zz, x.y+w.z, x.z-w.y, x.y-w.z, 1.-x.x-zz, yz+w.x, x.z+w.y, yz-w.x, 1.-x.x-yy); }
vec3 hot(float h){ // heat 0..1.3 to glowing light: dull red, orange, yellow, white
  if(h<=.01) return vec3(0.); vec3 c=mix(vec3(.75,.05,.015),vec3(1.,.27,.035),smoothstep(.12,.45,h)); c=mix(c,vec3(1.,.55,.14),smoothstep(.45,.8,h)); c=mix(c,vec3(1.,.86,.6),smoothstep(.8,1.2,h));
  return c*(h*h*2.6+h*.35); }
float flyLit(float r, float w){ return smoothstep(-.35,.5,sin(w*2.2+r*50.)); }
`;
export const vert = /* glsl */`
in vec3 position;             // x: face axis, yz: corner in 0..1
in vec4 iA;                   // grid position, birth
in vec4 iB;                   // colour change time, dissolve delay, style + sway, random
in vec4 iC, iD;               // colour + emission, second colour + lamp light
in uvec2 iE;                  // corner occlusion, 6 faces x 4 corners x 2 bits
in vec4 iF, iG;               // sky visibility per face, object id
#ifdef FILM
in vec4 iP, iQ, iM;           // film position + scale, turn, (heat, soot, old colour to new colour, shading: 0 old place, 1 loose, 2 new place)
#endif
#ifdef DEBRIS
in uvec2 iE2; in vec4 iF2, iG2, iC2; // the same cube in the new island: corner occlusion, sky visibility, colour
#endif
flat out vec4 vH;             // glowing light, soot
out vec3 vC, vW; out vec2 vUv; flat out vec3 vN; flat out vec4 vAO; flat out vec4 vX; // vX: visibility, lamp, emission, water
vec3 lin(vec3 c){ return c*(c*(c*.305306011+.682171111)+.012522878); }
float back(float t, float s){ t=clamp(t,0.,1.)-1.; return 1.+(s+1.)*t*t*t+s*t*t; }
float bounce(float t){ t=clamp(t,0.,1.); if(t<.6){ t/=.6; return t*t; } t=(t-.8)/.2; return 1.-(1.-t*t)*.09; }
mat3 ry(float a){ float c=cos(a),s=sin(a); return mat3(c,0.,-s,0.,1.,0.,s,0.,c); }
mat3 rz(float a){ float c=cos(a),s=sin(a); return mat3(c,s,0.,-s,c,0.,0.,0.,1.); }
mat3 rx(float a){ float c=cos(a),s=sin(a); return mat3(1.,0.,0.,0.,c,s,0.,-s,c); }
void main(){
  int st=int(iB.z); float ex=fract(iB.z), rnd=iB.w; vec3 P=iA.xyz, sc=vec3(1.); mat3 M=mat3(1.); bool rotd=false, core=false;
  float tb=uT-iA.w, tS=uT-iB.x, emis=iC.a, mixC=smoothstep(0.,.09,tS), water=0.; vec3 cA=iC.rgb, cB=iD.rgb; 
  gl_Position=vec4(2.,2.,2.,1.);
  if(st!=12 && tb<=0.) return; if(st==13){ st=0; tS=-1.; mixC=0.; core=true; } vH=vec4(0.);
#ifdef FILM
  float loose=min(iM.w,1.); if(iP.w<.004) return;
#else
  float loose=0.;
#endif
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
  if(st==2||st==4||st==5){ float a=(st==5)?(ex>.65?.012:0.):ex; a*=1.-loose; P.x+=sin(uW*1.15+rnd*30.)*a*3.2; P.z+=cos(uW*.9+rnd*50.)*a*2.; }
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
  if(st<=5||st==10) P+=uShake;
#ifdef FILM
  if(st==3){ water*=1.-step(.02,loose); } // a thrown drop is a whole cube
  P=iP.xyz+qm(iQ)*(P-iA.xyz); sc*=iP.w; if(iQ.w<.99999){ M=qm(iQ)*M; rotd=true; } vH=vec4(hot(iM.x),iM.y);
#endif
  int o=int(iG.z*255.+.5); bool sky=false;
  if(o>0){ vec4 A=uObjA[o],B=uObjB[o]; float s=A.w; if(s<.01) return; if(ex>.7) sc*=.46; else if(ex>.4) P.y+=B.w*max(abs(P.x)-.75,0.)*.6; else if(ex>.1){ P.y-=B.w*2.; P.z+=B.w*.55; }
    vec3 sq=vec3(inversesqrt(B.z),B.z,inversesqrt(B.z)); if(o==2){ float k=clamp((uT-iA.w)/.4,0.,1.); if(k<=0.) return; sc*=back(k,2.2); sq=vec3(1.); }
    M=qm(uObjQ[o]); rotd=true; P=A.xyz+M*(P*s*sq); sc*=s*sq; sky=o>10;
#ifdef DEPTH
    if(sky) return;
#endif
  }
  // three faces towards the viewer are enough for a cube
  vec3 V=
#ifdef DEPTH
    (uSun.y>900.?uCam-P:uSun);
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
  vec3 col=mix(lin(cA),lin(cB),clamp(mixC,0.,1.)); 
#ifdef DEBRIS
  uint bits2=((f<3?iE2.x:iE2.y)>>uint((f%3)*8))&255u; vec4 ao2=vec4(float(bits2&3u),float((bits2>>2)&3u),float((bits2>>4)&3u),float((bits2>>6)&3u))/3.;
  float vis2=f==0?iF2.x:f==1?iF2.y:f==2?iF2.z:f==3?iF2.w:f==4?iG2.x:iG2.y;
  vAO=iM.w<1.?mix(vAO,vec4(1.),iM.w):mix(vec4(1.),ao2,iM.w-1.); vis=iM.w<1.?mix(vis,.82,iM.w):mix(.82,vis2,iM.w-1.);
  col=mix(col,lin(iC2.rgb),iM.z); emis*=1.-iM.z;
#elif defined(FILM)
  { float k=1.-abs(iM.w-1.); vAO=mix(vAO,vec4(1.),k); vis=mix(vis,.82,k); }
#endif
#ifdef FILM
  if(st==0&&emis>.6) emis=20.+emis; // the crystal
#endif
  if(st==9) col=vec3(1.,.86,.42);
  vC=col; vX=vec4(vis,iD.a,emis*(st==1?step(rnd*.7,uNight*1.02):1.)+(st==1&&emis>.5?10.:0.),water+(sky?4.:0.));
#endif
}`;
export const vertex = COMMON + vert;
export const frag = /* glsl */`
in vec3 vC, vW; in vec2 vUv; flat in vec3 vN; flat in vec4 vAO; flat in vec4 vX; flat in vec4 vH;
uniform vec3 uSunC, uAmbC, uGndC, uFogC, uLampC; uniform sampler2DShadow uSh, uSh2; uniform float uShT, uVis, uShP; uniform vec4 uPL[3]; uniform vec3 uPC[3]; uniform mat4 uLightP;
out vec4 o;
float shadow(vec3 p){ vec4 q=uLightM*vec4(p,1.); vec3 s=q.xyz*.5+.5; if(s.x<=0.||s.x>=1.||s.y<=0.||s.y>=1.) return 1.; s.z-=.0009;
  float r=1.5*uShT; return (texture(uSh,s)*2.+texture(uSh,s+vec3(r,r*.4,0.))+texture(uSh,s+vec3(-r*.4,r,0.))+texture(uSh,s+vec3(-r,-r*.4,0.))+texture(uSh,s+vec3(r*.4,-r,0.)))/6.; }
float shadowP(vec3 p){ vec4 q=uLightP*vec4(p,1.); if(q.w<=0.) return 1.; vec3 s=q.xyz/q.w*.5+.5; if(s.x<=0.||s.x>=1.||s.y<=0.||s.y>=1.) return 1.; s.z-=.0006;
  float r=1.4*uShT; return (texture(uSh2,s)+texture(uSh2,s+vec3(r,r*.4,0.))+texture(uSh2,s+vec3(-r*.4,r,0.))+texture(uSh2,s+vec3(-r*.6,-r,0.)))*.25; }
void main(){ vec2 uv=clamp(vUv,0.,1.); // samples on a cube's edge can lie just outside it
  bool sky=vX.w>3.; float wat=sky?vX.w-4.:vX.w; float ndl=max(dot(vN,uSun),0.);
  float a=mix(mix(vAO.x,vAO.y,uv.x),mix(vAO.z,vAO.w,uv.x),uv.y); float ao=mix(.42,1.,a*a*(3.-2.*a));
  float vis=mix(.78,vX.x,uVis); float sh=ndl>0.?(sky?1.:shadow(vW+vN*.09)):0.;
  vec3 amb=mix(uGndC,uAmbC,vN.y*.5+.5)*mix(.3,1.08,vis)*ao;
  vec3 L=amb+uSunC*ndl*sh*mix(.72,1.,ao);
  for(int i=0;i<3;i++){ if(uPC[i].r+uPC[i].g+uPC[i].b<.004) continue; vec3 l=uPL[i].xyz-vW; float d=length(l), n=dot(vN,l)/max(d,.001); float at=1./(1.+pow(d/uPL[i].w,2.)); // meteor, fireball, core
    float s=(i==0&&uShP>.01&&!sky)?mix(1.,shadowP(vW+vN*.12),uShP):1.; L+=uPC[i]*at*(max(n,0.)*.92*s+(sky?.45:.06))*mix(.55,1.,ao); }
  float lamp=vX.y*uNight; L+=uLampC*lamp*(.55+.45*max(0.,vN.y+.3))*mix(.7,1.,ao);
  vec3 c=vC*L; float em=vX.z;
  float ed0=0.;
  if(em>19.){ em-=20.; float rim=pow(1.-abs(dot(vN,normalize(uSun+vec3(.1)))),2.); c=c*.75+vC*(.30+.35*rim+uGem*(.6+.9*smoothstep(.55,1.,vC.g))); }
  else if(em>9.){ em-=10.; vec3 on=vec3(1.,.74,.27)*1.5; c=mix(c,on,clamp(em,0.,1.)*uNight); }
  else c=mix(c,vC*1.25,min(em,1.)*mix(.35,1.,uNight));
  if(wat>.9&&vN.y>.5){ c=mix(c,uFogC,.12); }
  // the cube grid itself: a thin lit bevel on top edges, a soft seam elsewhere
  vec2 fw=max(fwidth(vUv),vec2(1e-4)); vec2 e2=min(uv,1.-uv); float w=.055; vec2 k=smoothstep(vec2(w)+fw,vec2(w)-fw*.2,e2); float ed=max(k.x,k.y)*clamp(1.4-max(fw.x,fw.y)*7.,0.,1.);
  c*=1.+ed*(vN.y>.5?.085*ndl*sh+.02-.09*(1.-a):-.10);
  c*=1.-vH.a; float ht=dot(vH.rgb,vec3(.34)); c=mix(c,c*.25,min(ht,1.));
  float fog=smoothstep(-4.,-34.,vW.y)*.34+(sky?.10:0.); c=mix(c,uFogC,fog);
  c+=vH.rgb*(1.-ed*.38)*mix(.62,1.,abs(vN.y));
  o=vec4(clamp(c,0.,40.),1.);
}`;
export const fragment = COMMON + frag;
export const depthFragment = 'precision highp float; ' + 'out vec4 o; void main(){ o=vec4(1.); }';

// Cubes that belong to no grid: meteor flames, fire, smoke, dust, clouds, sparks. Placed one by one from fx.js.
export const freeVertex = COMMON + /* glsl */`
in vec3 position; in vec4 iP, iQ, iC, iM; // position + scale, turn, colour (linear) + sky visibility, (heat, glow of its own colour, is sky, soot)
out vec3 vC, vW; out vec2 vUv; flat out vec3 vN; flat out vec4 vAO; flat out vec4 vX; flat out vec4 vH;
void main(){ gl_Position=vec4(2.,2.,2.,1.); if(iP.w<.01) return;
#ifdef DEPTH
  if(iM.z>.5||iM.x>.35) return; vec3 V=(uSun.y>900.?uCam-iP.xyz:uSun);
#else
  vec3 V=uCam-iP.xyz;
#endif
  bool rotd=iQ.w<.99999; mat3 M=rotd?qm(iQ):mat3(1.); if(rotd) V=V*M; int ax=int(position.x); vec3 S=vec3(V.x<0.?-1.:1.,V.y<0.?-1.:1.,V.z<0.?-1.:1.); vec2 q=position.yz-.5; vec3 c,n=vec3(0.);
  if(ax==0){ c=vec3(S.x*.5,q.x,q.y); n.x=S.x; } else if(ax==1){ c=vec3(q.x,S.y*.5,q.y); n.y=S.y; } else { c=vec3(q.x,q.y,S.z*.5); n.z=S.z; }
  vec3 wp=iP.xyz+M*(c*iP.w);
#ifdef DEPTH
  gl_Position=uLightM*vec4(wp,1.);
#else
  vN=M*n; vW=wp; vUv=position.yz; vAO=vec4(1.); vC=iC.rgb; vX=vec4(iC.a,0.,0.,iM.z>.5?4.:0.); vH=vec4(hot(iM.x)+iC.rgb*iM.y,iM.w); gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
#endif
}`;
export const skyVertex = `precision highp float; in vec3 position; out vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,.99999,1.); }`;
// The gradient follows the screen like in the original piece. Stars are squares on a sphere of cells, so they turn with the camera.
export const skyFragment = /* glsl */`precision highp float; in vec2 v; out vec4 o; uniform vec3 uTop,uBot,uGlC,uHz; uniform float uStar,uAsp,uW,uTan,uHaze; uniform vec4 uGl; uniform mat3 uCamR;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fb(vec2 p){ return n2(p)*.5+n2(p*2.1+7.)*.27+n2(p*4.3+3.)*.15+n2(p*8.7)*.08; }
vec2 hz(vec2 p){ return vec2(smoothstep(.28,.85,fb(p*1.6+fb(p*2.2)*1.3)),smoothstep(.45,.9,fb(p*1.1+20.))); }
void main(){ float y=v.y; vec3 c=mix(uBot,uTop,smoothstep(.02,1.02,y)); vec2 d=vec2((v.x-.5)*uAsp,y-.52); float r=length(d); c+=(uBot-c)*.55*exp(-r*r*5.5);
  vec2 g0=vec2((v.x-uGl.x)*uAsp,y-uGl.y); c=mix(c,uGlC,uGl.z*exp(-dot(g0,g0)*uGl.w));
  if(uStar>.01||uHaze>.01){ vec3 dir=normalize(uCamR*vec3((v.x*2.-1.)*uTan*uAsp,(v.y*2.-1.)*uTan,-1.)); vec2 a=vec2(atan(dir.z,dir.x),asin(clamp(dir.y,-1.,1.)));
    if(uHaze>.01){ // a band of far dust across the sky
      vec2 p=vec2(a.x*2.6,a.y*3.2); float band=exp(-pow((a.y-.10-.55*sin(a.x*1.0+.7))*2.6,2.)); vec2 q=hz(p); float s=smoothstep(0.,.9,a.x+3.14159265); if(s<1.) q=mix(hz(p+vec2(16.3362818,0.)),q,s); // no seam where the angle starts again
      c+=uHz*uHaze*band*q.x*1.1; c+=uHz.bgr*uHaze*.28*q.y; }
    for(int k=0;k<2;k++){ float N=k==0?46.:92.; vec2 g=vec2(a.x*N*cos(a.y),a.y*N); float row=floor(g.y); g.x=a.x*N*cos((row+.5)/N); vec2 id=vec2(floor(g.x),row); float s=h(id+float(k)*31.); vec2 f=fract(g); float big=step(.985,s), z=k==0?.055+.05*big:.075; vec2 p=vec2(h(id+7.),h(id+19.))*.7+.15, q=abs(f-p), w=fwidth(g)*.7+.001;
      if(s>(k==0?.84:.9)){ float cov=smoothstep(z+w.x,z-w.x,q.x)*smoothstep(z+w.y,z-w.y,q.y); vec3 tint=mix(vec3(1.,.86,.72),vec3(.72,.86,1.),h(id+41.)); c+=uStar*cov*tint*(.25+.6*h(id+3.)+.5*big)*(.78+.22*sin(uW*1.7+s*400.)); } } }
  vec3 L=pow(max(c,0.),vec3(2.2)); // back through the tone curve of post.js, so the sky keeps its exact colours
  vec3 t=max(L-.68,0.); L=min(L,vec3(.68))-.34*log(max(1.-t/.34,.06)); o=vec4(L,1.); }`;
// Soft round lights and bubbles, always facing the camera.
export const spriteVertex = `precision highp float; uniform mat4 viewMatrix, projectionMatrix; in vec3 position; in vec4 iA, iB; out vec2 v; flat out vec4 vI; flat out float vK; // iA: position, size. iB: light, kind
void main(){ v=position.xy; vI=iB; vK=iB.w; if(iA.w<.001){ gl_Position=vec4(2.); return; } vec4 q=viewMatrix*vec4(iA.xyz,1.); float k=iB.w; vec2 p=position.xy*iA.w; if(k>3.5&&k<4.5) p*=vec2(6.,.10); q.xy+=p; if(k<.5) q.z+=min(iA.w*.35,6.); gl_Position=projectionMatrix*q; }`;
export const spriteFragment = `precision highp float; in vec2 v; flat in vec4 vI; flat in float vK; out vec4 o; uniform float uW;
void main(){ float r=dot(v,v); if(r>1.) discard; if(vK<.5){ o=vec4(vI.rgb*pow(1.-r,3.),0.); return; }
  if(vK<1.5){ float a=sqrt(r), rim=smoothstep(.72,.985,a)*(1.-smoothstep(.985,1.,a)), ang=atan(v.y,v.x); vec3 ir=.6+.4*cos(vec3(0.,2.1,4.2)+ang*2.+a*7.+uW*.8); // soap bubble
    vec2 h=v-vec2(-.42,.48); float hl=exp(-dot(h,h)*38.)+.45*exp(-dot(v-vec2(.45,-.5),v-vec2(.45,-.5))*60.); o=vec4(vI.rgb*(ir*rim*.95+ir*.07*a*a+hl*1.3),.10*rim); return; }
  if(vK<2.5){ o=vec4(vI.rgb*exp(-r*5.)*(1.-r),0.); return; } // haze
  if(vK<3.5){ float a=sqrt(r); float q=exp(-pow((a-.86)*16.,2.)); o=vec4(vI.rgb*q*(1.-smoothstep(.94,1.,a)),0.); return; } // ring
  o=vec4(vI.rgb*pow(1.-r,2.),0.); }`;

// Light above 1 blooms, the shock wave bends the picture, and one soft tone curve (the island's own) ends the chain.
export const fsVertex = `precision highp float; in vec3 position; out vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
export const addFrag = `precision highp float; in vec2 v; uniform sampler2D tA; uniform float uK; out vec4 o; void main(){ o=vec4(min(texture(tA,v).rgb,vec3(24.)),1.)*uK; }`;
export const downFrag = `precision highp float; in vec2 v; uniform sampler2D tA; uniform vec2 uPx; uniform float uFirst; out vec4 o;
vec3 s(vec2 d){ vec3 c=texture(tA,v+d*uPx).rgb; if(uFirst>.5){ float m=max(c.r,max(c.g,c.b)); c*=smoothstep(1.0,2.1,m); c=min(c,vec3(14.)); } return c; }
void main(){ vec3 c=s(vec2(0.))*.25+(s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.)))*.125+(s(vec2(-2.,0.))+s(vec2(2.,0.))+s(vec2(0.,-2.))+s(vec2(0.,2.)))*.0625; o=vec4(c,1.); }`;
export const upFrag = `precision highp float; in vec2 v; uniform sampler2D tA,tB; uniform vec2 uPx; uniform float uK; out vec4 o; vec3 t(vec2 d){ return texture(tA,v+d*uPx).rgb; }
void main(){ vec3 c=(t(vec2(0.))*4.+(t(vec2(1.,0.))+t(vec2(-1.,0.))+t(vec2(0.,1.))+t(vec2(0.,-1.)))*2.+t(vec2(1.,1.))+t(vec2(-1.,1.))+t(vec2(1.,-1.))+t(vec2(-1.,-1.)))/16.; o=vec4(c*uK+texture(tB,v).rgb,1.); }`;
export const endFrag = `precision highp float; in vec2 v; out vec4 o; uniform sampler2D tA,tB; uniform float uBloom,uExp,uVig,uSat,uAsp; uniform vec4 uWave[2]; uniform vec4 uFlash; uniform vec3 uFlashC;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 shoulder(vec3 c){ vec3 t=max(c-.68,0.); return min(c,vec3(.68))+.34*(1.-exp(-t/.34)); }
void main(){ vec2 u=v; for(int i=0;i<2;i++) if(uWave[i].w>.0005){ vec2 d=(v-uWave[i].xy)*vec2(uAsp,1.); float r=length(d), q=(r-uWave[i].z)/(.035+uWave[i].z*.12); float k=exp(-q*q)*uWave[i].w; u-=normalize(d+1e-5)/vec2(uAsp,1.)*k; }
  vec3 c=texture(tA,u).rgb+texture(tB,u).rgb*uBloom; c*=uExp;
  if(uFlash.w>.001){ vec2 d=(v-uFlash.xy)*vec2(uAsp,1.); c+=uFlashC*uFlash.w*(.10+1.8*exp(-dot(d,d)*uFlash.z)); }
  float mx=max(c.r,max(c.g,c.b)); c=mix(c,vec3(mx),smoothstep(1.6,7.,mx)*.55); // very bright goes white, not neon
  c=shoulder(c); float l=dot(c,vec3(.2126,.7152,.0722)); c=max(mix(vec3(l),c,1.02*uSat),0.);
  vec2 q=(v-.5)*vec2(.82,1.); c*=1.-uVig*smoothstep(.16,.62,dot(q,q)*1.7);
  o=vec4(pow(c,vec3(1./2.2))+(h(gl_FragCoord.xy)-.5)/255.,1.); }`;

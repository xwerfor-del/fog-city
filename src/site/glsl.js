// Shared GLSL. Light is baked in Blender Cycles; the shader adds wet highlights, surface relief and glow in the mist.
export const NL=6;
export const AIR=`
uniform vec3 lp[${NL}];uniform vec3 lc[${NL}];uniform vec3 fogC;uniform float fogD,airK,uT,air5;uniform float lin[${NL}];
// light scattered toward the eye by mist around each lamp (closed form of the 1/d2 integral along the ray)
vec3 airlight(vec3 ro,vec3 w){vec3 rd=w-ro;float t=length(rd);rd/=t;vec3 s=vec3(0.);
 for(int i=0;i<${NL};i++){vec3 q=ro-lp[i];float b=dot(rd,q),c=sqrt(max(dot(q,q)-b*b,.012));s+=lc[i]*lin[i]*(i>3?air5:1.)*(atan((t+b)/c)-atan(b/c))/c;}
 return s*airK;}
vec3 mist(vec3 c,vec3 ro,vec3 w){float d=length(w-ro);float h=exp(-max(w.y-1.,0.)*.09);float f=1.-exp(-d*fogD*(.45+.55*h));return mix(c,fogC,f)+airlight(ro,w);}
`;
export const VERT=`
attribute vec4 bk;varying vec2 vUv;varying vec3 vW,vN;varying vec4 vB;
#ifdef GROUND
uniform mat4 rM;varying vec4 vR;
#endif
void main(){vUv=uv;vB=bk;vN=normal;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;
#ifdef GROUND
vR=rM*w;
#endif
gl_Position=projectionMatrix*viewMatrix*w;}`;
export const FRAG=`
varying vec2 vUv;varying vec3 vW,vN;varying vec4 vB;
uniform sampler2D dT,nT,lmT;uniform float lmax,wet,gain;uniform vec3 tint;
#ifdef GROUND
uniform sampler2D rT;varying vec4 vR;
#endif
${AIR}
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
#ifdef GROUND
vec2 rings(vec2 p){vec2 o=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?3.1:4.7)+float(k)*7.3,i=floor(q),f=fract(q)-.5;float r=h21(i+.5),t=fract(uT*(.8+r*.5)+r*9.);vec2 c=(vec2(h21(i+3.1),h21(i+8.7))-.5)*.5;vec2 d=f-c;float l=length(d)+1e-4,w=t*.42;float a=sin((l-w)*62.)*smoothstep(.07,0.,abs(l-w))*(1.-t)*(1.-t);o+=d/l*a;}return o;}
#endif
void main(){
 vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;vec3 Ng=normalize(vN);if(dot(Ng,V)<0.&&dist<60.)Ng=-Ng;
 vec4 td=texture2D(dT,vUv);vec3 tn=texture2D(nT,vUv).xyz;float rough=tn.z;
 vec3 q0=dFdx(vW),q1=dFdy(vW);vec2 s0=dFdx(vUv),s1=dFdy(vUv);vec3 q1p=cross(q1,Ng),q0p=cross(Ng,q0);vec3 Tn=q1p*s0.x+q0p*s1.x,Bn=q1p*s0.y+q0p*s1.y;float iv=1./sqrt(max(max(dot(Tn,Tn),dot(Bn,Bn)),1e-12));
 vec2 nx=(tn.xy*2.-1.);float outd=1.-step(vW.x,-2.5)*step(-18.06,vW.z)*step(vW.z,-11.94)*step(vW.y,3.06);
 float wt=wet*outd;
 vec3 alb=td.rgb*tint;
#ifdef GROUND
 // water collects in the joints and in shallow dips
 float dip=vn(vW.xz*.55+3.)*.65+vn(vW.xz*1.7)*.35;float lum0=dot(td.rgb,vec3(.33));float pud=smoothstep(.50,.66,dip+.16*(1.-smoothstep(.02,.22,lum0)));
 vec2 rg=rings(vW.xz)*outd;nx=mix(nx*.95,rg*.35,pud);rough=mix(max(.24,rough*.52),.04,pud);alb*=mix(.62,.38,pud);
#else
 rough=max(mix(rough,rough*.62,wt),.3);alb*=mix(1.,.72,wt);
#endif
 vec3 N=normalize(Tn*nx.x*iv+Bn*nx.y*iv+Ng*sqrt(max(1.-dot(nx,nx),.05)));
#ifdef LM
 vec3 e=texture2D(lmT,vB.xy).rgb;
#else
 vec3 e=vB.rgb;
#endif
 e=e*e*lmax*gain*mix(1.7,1.,outd);
 // strongest light direction gives relief; baked value supplies the shadow
 vec3 D=vec3(0.),sp=vec3(0.);float ex=0.;float al=rough*rough,a2=max(al*al,.0009);
 for(int i=0;i<${NL};i++){vec3 d=lp[i]-vW;float r2=max(dot(d,d),.05);if(r2>420.)continue;d*=inversesqrt(r2);float w=max(max(lc[i].r,lc[i].g),lc[i].b)*lin[i]/r2,g=max(dot(Ng,d),0.);D+=d*w*g;ex+=w*g;
  vec3 H=normalize(d+V);float nh=max(dot(N,H),0.),nl=max(dot(N,d),0.),k=nh*nh*(a2-1.)+1.;sp+=lc[i]*lin[i]/r2*nl*a2/(k*k)*.08/(.12+dot(d,H)*dot(d,H)*(al+.35));}
 float bl=max(max(e.r,e.g),e.b);float vis=clamp(bl*3.1416*1.25/(ex+.0008),0.,1.);
 vec3 dh=normalize(D+Ng*.02*ex+vec3(0.,.002,0.));float rel=(.28+max(dot(N,dh),0.))/(.28+max(dot(Ng,dh),0.));rel=clamp(rel,.35,2.1);
 vec3 c=alb*e*rel;float F=.04+.96*pow(1.-max(dot(N,V),0.),5.);
 sp=sp/(1.+max(max(sp.r,sp.g),sp.b)*.55);c+=sp*vis*mix(.4,.95,wt)*gain;
#ifdef GROUND
 vec2 ruv=vR.xy/vR.w+(N.xz-Ng.xz)*vec2(.42,.62)*min(1.,2.2/ (dist*.3+1.));float lod=mix(3.6,.3,pud)+rough*2.;
 vec3 rf=textureLod(rT,ruv,lod).rgb;float Fg=.03+.97*pow(1.-max(dot(mix(Ng,N,.35),V),0.),4.);c+=rf*Fg*mix(.62,1.05,pud)*outd;
#endif
#ifdef GLASS
 c=vec3(.004,.006,.009)+F*vec3(.10,.14,.21)*.5+sp*vis;
#endif
#ifdef LIT
 float cu=.55+.45*sin(vW.x*31.+vW.z*31.);cu=mix(.72,1.,cu);float gy=fract(vW.y/3.);c=vec3(1.,.5,.17)*(.25+.95*smoothstep(.95,.25,gy))*cu*.62;
#endif
 gl_FragColor=vec4(mist(c,cameraPosition,vW),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;

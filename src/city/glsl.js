// Shared GLSL. Light is baked in Blender Cycles; the shader adds wet highlights, surface relief and glow in the mist.
export const NL=8;
export const AIR=`
uniform vec3 lp[${NL}];uniform vec3 lc[${NL}];uniform vec3 fogC;uniform int nl;uniform float fogD,airK,uT;uniform vec3 grade;uniform float mirr;uniform float lin[${NL}];uniform float la[${NL}];
// light scattered toward the eye by mist around each lamp (closed form of the 1/d2 integral along the ray)
vec3 airlight(vec3 ro,vec3 w){vec3 rd=w-ro;float t=length(rd);rd/=t;vec3 s=vec3(0.);
 for(int i=0;i<${NL};i++){if(i>=nl)break;vec3 q=ro-lp[i];float b=dot(rd,q),c=sqrt(max(dot(q,q)-b*b,.12));if(lin[i]*la[i]<.001)continue;s+=lc[i]*lin[i]*la[i]*(atan((t+b)/c)-atan(b/c))/c;}
 return s*airK;}
vec3 mist(vec3 c,vec3 ro,vec3 w){float d=length(w-ro);float h=exp(-max(w.y-1.,0.)*.09);float f=1.-exp(-d*fogD*(.45+.55*h));vec3 o=(mix(c,fogC,f)+airlight(ro,w))*grade;if(!(o.r>=0.&&o.g>=0.&&o.b>=0.))o=fogC;return min(o,vec3(9.));}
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
#if defined(GROUND)||defined(WATER)||defined(FACADE)
vec2 rings(vec2 p){vec2 o=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?3.1:4.7)+float(k)*7.3,i=floor(q),f=fract(q)-.5;float r=h21(i+.5),t=fract(uT*(.8+r*.5)+r*9.);vec2 c=(vec2(h21(i+3.1),h21(i+8.7))-.5)*.5;vec2 d=f-c;float l=length(d)+1e-4,w=t*.42;float a=sin((l-w)*62.)*smoothstep(.07,0.,abs(l-w))*(1.-t)*(1.-t);o+=d/l*a;}return o;}

uniform samplerCube pA,pB;uniform vec3 pAp,pAl,pAh,pBp,pBl,pBh;uniform float pMix,useP;
vec3 boxed(vec3 w,vec3 R,vec3 p,vec3 l,vec3 h){R+=vec3(1e-5);vec3 m=max((h-w)/R,(l-w)/R);return w+R*max(min(min(m.x,m.y),m.z),.5)-p;}
vec3 probe(vec3 w,vec3 R,float lod){vec3 c=textureLod(pA,boxed(w,R,pAp,pAl,pAh),lod).rgb;if(pMix>0.)c=mix(c,textureLod(pB,boxed(w,R,pBp,pBl,pBh),lod).rgb,pMix);return min(c,vec3(1.5))*gain;}
#endif
#ifdef WATER
uniform sampler2D rT;uniform mat4 rM;
#endif
void main(){
 vec3 V=cameraPosition-vW;float dist=length(V);V/=dist;vec3 Ng=normalize(vN);if(dot(Ng,V)<0.&&dist<60.)Ng=-Ng;
 vec4 td=texture2D(dT,vUv);vec3 tn=texture2D(nT,vUv).xyz;float rough=tn.z;
 vec3 q0=dFdx(vW),q1=dFdy(vW);vec2 s0=dFdx(vUv),s1=dFdy(vUv);vec3 q1p=cross(q1,Ng),q0p=cross(Ng,q0);vec3 Tn=q1p*s0.x+q0p*s1.x,Bn=q1p*s0.y+q0p*s1.y;float iv=1./sqrt(max(max(dot(Tn,Tn),dot(Bn,Bn)),1e-12));
 vec2 nx=(tn.xy*2.-1.);float outd=1.-step(vW.x,-2.5)*step(-18.06,vW.z)*step(vW.z,-11.94)*step(vW.y,3.06);
 float wt=wet*outd;
 vec3 alb=td.rgb*tint;
#ifdef FACADE
 alb*=mix(vec3(.62,.60,.70),vec3(1.12,1.02,.92),vB.a);
 #ifndef BAYS
 #define BAYS 4.
 #endif
#endif
#ifdef GRASS
 alb=mix(vec3(.020,.034,.014),vec3(.055,.075,.026),vn(vW.xz*2.3))*(.55+.75*vn(vW.xz*11.));rough=.8;
#endif
#ifdef GROUND
 // water collects in the joints and in shallow dips
 float dip=vn(vW.xz*.55+3.)*.65+vn(vW.xz*1.7)*.35;float lum0=dot(td.rgb,vec3(.33));float pud=smoothstep(.50,.66,dip+.16*(1.-smoothstep(.02,.22,lum0)));
 vec2 rg=rings(vW.xz)*outd;nx=mix(nx*.95,rg*.35,pud);rough=mix(max(.24,rough*.52),.04,pud);alb*=mix(.62,.38,pud);
#else
 rough=max(mix(rough,rough*.62,wt),.3);alb*=mix(1.,.72,wt);
#endif
#ifdef WATER
 {float sw=1./(1.+dist*.03);vec2 p=vW.xz;vec2 w=vec2(0.);
  for(int k=0;k<4;k++){float f=.35*pow(1.9,float(k)),a=float(k)*1.9+.4;vec2 q=p*f+vec2(cos(a),sin(a))*uT*(.55+.25*float(k));float e=.35;float h0=vn(q);w+=vec2(vn(q+vec2(e,0.))-h0,vn(q+vec2(0.,e))-h0)/(1.+float(k)*.55);}
  w=w*.62*sw+rings(p*.8)*.10*sw;vec3 N=normalize(vec3(-w.x,1.,-w.y));vec3 e=texture2D(lmT,vB.xy).rgb;e=e*e*lmax;
  vec3 R=reflect(-V,normalize(vec3(-w.x*.35,1.,-w.y*.35)));vec3 Q=vW+R*(-vW.y/max(R.y,.06));Q.y=0.;vec4 r4=rM*vec4(Q,1.);vec2 ru=r4.xy/r4.w+w*vec2(.016,.085);
  float edge=smoothstep(0.,.04,ru.x)*smoothstep(1.,.96,ru.x)*step(0.,ru.y)*step(ru.y,1.);vec3 rf;if(useP>.5)rf=probe(vW,R,1.2);else rf=mix(fogC*1.2,textureLod(rT,clamp(ru,.002,.998),dist*.012).rgb,edge);
  float F=.14+.86*pow(1.-max(dot(N,V),0.),2.6);vec3 sp=vec3(0.);for(int i=0;i<${NL};i++){if(i>=nl)break;vec3 d=lp[i]-vW;float r2=dot(d,d);d*=inversesqrt(r2);float nh=max(dot(N,normalize(d+V)),0.);sp+=lc[i]*lin[i]/r2*pow(nh,220.)*7.;}
  vec3 c=vec3(.0035,.006,.009)+e*vec3(.02,.03,.035)+rf*F*1.6+sp;gl_FragColor=vec4(mix(c*grade,mist(c,cameraPosition,vW),.55),1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  return;}
#endif
#ifdef SKYL
 {vec3 a=abs(vN);vec2 u=a.x>.5?vec2(vW.z,vW.y):vec2(vW.x,vW.y);vec3 c=vec3(.0035,.003,.007)*(1.+a.x);if(a.y<.5){vec2 g=u/vec2(2.3,3.2),id=floor(g),f=fract(g);float r=h21(id+floor(vW.xz*0.)+a.x*17.);float w=step(.28,f.x)*step(f.x,.70)*step(.25,f.y)*step(f.y,.74);float fw=clamp(1.2-fwidth(g.x)*1.6,0.,1.);c+=mix(.10,w,fw)*step(.80,r)*mix(vec3(1.,.46,.13),vec3(1.,.72,.42),h21(id+4.))*.62*(.5+r*.5);}
  gl_FragColor=vec4(mist(c,cameraPosition,vW),1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  return;}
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
 for(int i=0;i<${NL};i++){if(i>=nl)break;vec3 d=lp[i]-vW;float r2=max(dot(d,d),.05);if(r2>900.||lin[i]<.001)continue;d*=inversesqrt(r2);float w=max(max(lc[i].r,lc[i].g),lc[i].b)*lin[i]/r2,g=max(dot(Ng,d),0.);D+=d*w*g;ex+=w*g;
  vec3 H=normalize(d+V);float nh=max(dot(N,H),0.),nl=max(dot(N,d),0.),k=nh*nh*(a2-1.)+1.;sp+=lc[i]*lin[i]/r2*nl*a2/(k*k)*.08/(.12+dot(d,H)*dot(d,H)*(al+.35));}
 float bl=max(max(e.r,e.g),e.b);float vis=clamp(bl*3.1416*1.25/(ex+.0008),0.,1.);
 vec3 dh=normalize(D+Ng*.02*ex+vec3(0.,.002,0.));float rel=(.28+max(dot(N,dh),0.))/(.28+max(dot(Ng,dh),0.));rel=clamp(rel,.35,2.1);
 vec3 c=alb*e*rel;float F=.04+.96*pow(1.-max(dot(N,V),0.),5.);
 sp=sp/(1.+max(max(sp.r,sp.g),sp.b)*.55);c+=sp*vis*mix(.4,.95,wt)*gain;
#ifdef GROUND
 vec2 ruv=vR.xy/vR.w+(N.xz-Ng.xz)*vec2(.42,.62)*min(1.,2.2/ (dist*.3+1.));float lod=mix(3.6,.3,pud)+rough*2.;
 vec3 rf;if(useP>.5){vec3 Nr=normalize(vec3(N.x*mix(.55,.3,pud),1.,N.z*mix(.55,.3,pud)));rf=probe(vW,reflect(-V,Nr),mix(2.6,.15,pud));}else rf=textureLod(rT,ruv,lod).rgb;float Fg=.03+.97*pow(1.-max(dot(mix(Ng,N,.35),V),0.),4.);c+=rf*Fg*mix(.62,1.05,pud)*outd;
#endif
#ifdef STAIN
 {vec2 q=vec2(vW.x+vW.z,vW.y)*vec2(5.2,4.4);q+=.5*vec2(vn(q*.9),vn(q*.9+9.));vec2 i=floor(q),f=fract(q);float r=h21(i+3.);vec3 k=r<.32?vec3(.75,.07,.04):r<.62?vec3(.06,.13,.62):r<.86?vec3(.85,.42,.08):vec3(.05,.34,.16);c=k*.17*(.5+.9*vn(vW.xy*.6+vW.z*.5))*smoothstep(.02,.12,min(min(f.x,1.-f.x),min(f.y,1.-f.y)))*gain+sp*vis*.3;}
#endif
#ifdef FACADE
 if(td.a<.6){ // rooms behind the glass: the eye ray is followed into a box
  float bw=12./BAYS,uu=vUv.x*BAYS,gf=step(vW.y,4.8),fh=mix(3.6,4.8,gf),fl_=gf>.5?0.:1.+floor((vW.y-4.8)/3.6);vec2 id=vec2(floor(uu)+floor(vB.a*251.)*7.,fl_*3.+floor(vB.a*83.));float r=h21(id+.37),r2=h21(id*1.7+4.1);
  vec3 Tu=normalize(Tn);vec3 Up=vec3(0.,1.,0.);if(abs(dot(Tu,Up))>.5)Tu=normalize(cross(Up,Ng));vec2 f=vec2(fract(uu),gf>.5?vW.y/4.8:fract((vW.y-4.8)/3.6));vec3 e_=vec3(dot(-V,Tu),-V.y,max(dot(V,Ng),.02));vec3 o=vec3(f.x*bw,f.y*fh,0.),R3=vec3(bw,fh,3.4);
  vec3 g=(step(vec3(0.),e_)*R3-o)/(e_+vec3(1e-5));float tt=min(min(max(g.x,0.),max(g.y,0.)),g.z);vec3 h=o+e_*tt;float shop=gf*step(.5,1.);float lit=step(1.-mix(.24,.40,gf),r);
  vec3 wall=mix(mix(vec3(.62,.44,.26),vec3(.40,.46,.34),step(.4,r2)),vec3(.56,.30,.24),step(.75,r2));vec3 k=wall;if(tt>=g.z-1e-4){float dado=step(h.y,1.05);k=mix(k*(.86+.14*step(.5,fract(h.x*2.8))),vec3(.16,.09,.05),dado);vec2 pq=abs(h.xy-vec2(bw*(.3+.4*r2),2.0));if(pq.x<.34&&pq.y<.26)k=pq.x<.28&&pq.y<.20?vec3(.20,.24,.20):vec3(.42,.28,.09);if(abs(h.x-bw*(.82-.5*step(.5,r2)))<.42&&h.y<2.15)k=vec3(.13,.07,.04);}
  else if(tt==g.y||h.y<.01)k=e_.y<0.?vec3(.15,.085,.045):vec3(.62,.58,.50);
  vec3 lm_=vec3(bw*.5,fh*.80,1.7);float dl=length(h-lm_);k*=2.0/(1.+dl*dl*.9);k+=vec3(1.4)*smoothstep(.17,.10,length(cross(normalize(e_),lm_-o)));
  // something stands in the room, and cloth hangs at the glass
  {float t2=2.2/e_.z;vec3 q=o+e_*t2;float w_=bw*(.25+.5*h21(id+9.)),sil=step(abs(q.x-w_),.55)*step(q.y,.5+1.1*h21(id+5.));if(t2<tt)k=mix(k,k*.13,sil);}
  float side=min(f.x,1.-f.x)*bw,cu=smoothstep(.62+.2*r2,.50+.2*r2,side)*(1.-gf);float blind=(1.-gf)*step(1.-.55*h21(id+2.2),f.y*1.02)*step(.35,h21(id+7.));vec3 cl=mix(vec3(.62,.40,.22),vec3(.50,.16,.11),step(.6,h21(id+6.)))*(.55+.35*sin(f.x*bw*34.));k=mix(k,cl*.42,max(cu,blind*.9));
  vec3 warm=mix(vec3(1.,.58,.25),vec3(1.,.74,.44),h21(id+3.3));float far_=smoothstep(26.,60.,dist);vec3 flatc=wall*.52;k=mix(k,flatc,far_);
  vec3 rn=reflect(-V,N);float Fr=.05+.95*pow(1.-max(dot(Ng,V),0.),5.);vec3 sk=mix(probe(vW,rn+vec3(0.,.02,0.),1.6)*.9,fogC*(.8+1.2*max(rn.y,0.)),smoothstep(30.,70.,dist));
  c=k*warm*lit*(.42+.5*h21(id+8.))*(1.-Fr)*gain+vec3(.0022,.0024,.004)+sk*(Fr*1.2+.10)+sp*max(vis,.35)*1.1;}
#endif
#ifdef GLASS
 c=vec3(.003,.004,.007)+F*vec3(.13,.11,.24)*.5+sp*vis;
#endif
#ifdef LIT
 float cu=.55+.45*sin(vW.x*31.+vW.z*31.);cu=mix(.72,1.,cu);float gy=fract(vW.y/3.);c=vec3(1.,.5,.17)*(.25+.95*smoothstep(.95,.25,gy))*cu*.62*gain;
#endif
 gl_FragColor=vec4(mist(c,cameraPosition,vW),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;

export const NEONV=`attribute vec4 bk;varying vec2 vUv;varying vec3 vW,vN;varying vec2 vM;void main(){vUv=uv;vM=vec2(floor(bk.x*8.+.5),bk.y);vN=normal;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
// neon: additive glass tubes. mode 0 steady, 1 chasing bulbs, 2 failing tube, 3 slow pulse, 4 shop window
export const NEONF=`varying vec2 vUv;varying vec3 vW,vN;varying vec2 vM;uniform sampler2D dT;uniform float power,gain;${AIR}
void main(){vec3 c=texture2D(dT,vUv).rgb;float k=1.;
 if(vM.x>.5&&vM.x<1.5)k=.62+.38*step(.5,fract(uT*1.6+vM.y));
 else if(vM.x>1.5&&vM.x<2.5){float s=sin(uT*1.7+vM.y*40.)+sin(uT*4.3+vM.y*17.);k=s>1.45?(sin(uT*70.)>0.?.12:.9):1.;}
 else if(vM.x>2.5&&vM.x<3.5)k=.72+.28*sin(uT*2.2+vM.y*6.283);
 float p=power;if(vM.x>3.5)p=.95;if(vM.x>4.5){p=1.5;k=.7+.3*sin(uT*13.+vM.y*20.)*sin(uT*7.3+vM.y*9.);}
 vec3 V=normalize(cameraPosition-vW);if(vM.x<4.5)k*=smoothstep(.0,.25,dot(V,normalize(vN)));
 float d=length(vW-cameraPosition);c*=c*.55+.45;gl_FragColor=vec4(c*gain*k*p*exp(-d*fogD*.55),vM.x>3.5&&vM.x<4.5?1.:0.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;

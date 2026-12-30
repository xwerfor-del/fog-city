import re
g=open('city/glsl.js').read()
def R(s,a,b,n=1):
    assert s.count(a)>=1,(a[:70],s.count(a));return s.replace(a,b) if n==0 else s.replace(a,b,n)
g=R(g,'uniform vec3 fogC;uniform float fogD,airK,uT;','uniform vec3 fogC;uniform int nl;uniform float fogD,airK,uT;')
g=re.sub(r'for\(int i=0;i<\$\{NL\};i\+\+\)\{(?!vec3 d=lp\[i\]-p)',r'for(int i=0;i<${NL};i++){if(i>=nl)break;',g)
g=R(g," if(mirr>.5&&vW.y<-.02)discard; // the mirror pass is for street level, not for what floats below it\n","")
g=R(g,"if(mirr>.5&&vW.y<-.02)discard;","")
# reflection probes: a cube per spot, corrected for the size of the street around it
P='''
uniform samplerCube pA,pB;uniform vec3 pAp,pAl,pAh,pBp,pBl,pBh;uniform float pMix,useP;
vec3 boxed(vec3 w,vec3 R,vec3 p,vec3 l,vec3 h){R+=vec3(1e-5);vec3 m=max((h-w)/R,(l-w)/R);return w+R*max(min(min(m.x,m.y),m.z),.5)-p;}
vec3 probe(vec3 w,vec3 R,float lod){vec3 c=textureLod(pA,boxed(w,R,pAp,pAl,pAh),lod).rgb;if(pMix>0.)c=mix(c,textureLod(pB,boxed(w,R,pBp,pBl,pBh),lod).rgb,pMix);return c*gain;}
#endif
#ifdef WATER'''
g=R(g,'#endif\n#ifdef WATER\nuniform sampler2D rT',P+'\nuniform sampler2D rT')
g=R(g,"vec3 rf=mix(fogC*1.2,textureLod(rT,clamp(ru,.002,.998),dist*.012).rgb,edge);","vec3 rf;if(useP>.5)rf=probe(vW,R,1.2);else rf=mix(fogC*1.2,textureLod(rT,clamp(ru,.002,.998),dist*.012).rgb,edge);")
g=R(g,"vec3 rf=textureLod(rT,ruv,lod).rgb;","vec3 rf;if(useP>.5){vec3 Nr=normalize(vec3(N.x*mix(.55,.3,pud),1.,N.z*mix(.55,.3,pud)));rf=probe(vW,reflect(-V,Nr),mix(2.6,.15,pud));}else rf=textureLod(rT,ruv,lod).rgb;")
g=R(g,"c=vec3(1.,.5,.17)*(.25+.95*smoothstep(.95,.25,gy))*cu*.62;","c=vec3(1.,.5,.17)*(.25+.95*smoothstep(.95,.25,gy))*cu*.62*gain;")
g=R(g,"uniform float power;${AIR}","uniform float power,gain;${AIR}")
g=R(g,"gl_FragColor=vec4(c*k*p*exp(","gl_FragColor=vec4(c*gain*k*p*exp(")
open('city/glsl.js','w').write(g)

m=open('city/main.js').read()
m=R(m,"let dpr=Math.min(devicePixelRatio,2);","const SAVE=(()=>{try{return JSON.parse(localStorage.getItem('fogcity')||'{}')}catch(e){return{}}})();const SET=Object.assign({q:'auto',fps:1,sens:1,btn:1,fix:0,rain:1,sfx:1,mus:1,pos:{}},SAVE.set);\nlet dpr=Math.min(devicePixelRatio,SET.q==='nice'?2:1.6);")
m=R(m,"la:{value:[]},lmax","nl:{value:6},useP:{value:1},pMix:{value:0},pA:{value:null},pB:{value:null},pAp:{value:new T.Vector3()},pAl:{value:new T.Vector3()},pAh:{value:new T.Vector3()},pBp:{value:new T.Vector3()},pBl:{value:new T.Vector3()},pBh:{value:new T.Vector3()},la:{value:[]},lmax")
# decode off the main thread and upload one texture at a time
a=m.index("const tex=async");b=m.index("\n",a)
m=m[:a]+"""const frame=()=>new Promise(k=>requestAnimationFrame(k)),upQ=[];let quick=true;
const tex=async(f,srgb,flip=true)=>{const b=await bytes('t/'+f);let im;try{im=await createImageBitmap(b,{imageOrientation:flip?'flipY':'none',premultiplyAlpha:'none',colorSpaceConversion:'none'})}catch(e){im=new Image();im.src=URL.createObjectURL(b);await im.decode()}const t=new T.Texture(im);t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=maxA;t.flipY=im instanceof Image&&flip;t.needsUpdate=true;return t};
const upload=async t=>{if(t.userData.up)return;t.userData.up=1;if(!quick)await frame();r.initTexture(t);if(!quick)await frame()};"""+m[b:]
m=R(m,"t.anisotropy=1;return t});","t.anisotropy=1;await upload(t);return t});").replace(".then(t=>{t.wrapS",".then(async t=>{t.wrapS")
m=R(m,"g.boundingSphere=new T.Sphere(V(.5,.5,.5),1);\n","")
a=m.index("  const me=new T.Mesh(g,mat);");b=m.index("\n",a)
m=m[:a]+"""  for(const u of['dT','nT'])if(mat.uniforms?.[u])await upload(mat.uniforms[u].value);
  const gr=m.k==='lm'&&(m.m==='ground'||m.m==='sett'||m.m==='pave'||m.m==='water');if(gr)grMats.add(mat);
  for(const c of m.ch){const q=new T.BufferGeometry();for(const k in g.attributes)q.setAttribute(k,g.attributes[k]);q.setIndex(g.index);q.setDrawRange(c[0],c[1]);q.boundingSphere=new T.Sphere(V(.5,.5,.5),1);const me=new T.Mesh(q,mat);me.position.set(...m.min);me.scale.set(...m.size);me.updateMatrix();me.matrixAutoUpdate=false;me.frustumCulled=false;me.userData={c,s:new T.Sphere(V(c[4],c[5],c[6]),c[7]),base:gr?5:m.m==='neon'?7:0,sm:c[7]<9&&m.k!=='lm'};if(gr)grounds.push(me);if(!quick)me.visible=false;G.add(me);chunks.push(me);bb.expandByPoint(tmp0.set(c[4]-c[7],c[5]-c[7],c[6]-c[7])).expandByPoint(tmp0.set(c[4]+c[7],c[5]+c[7],c[6]+c[7]))}"""+m[b:]
m=R(m,"const cache={};","const cache={},chunks=[],grMats=new Set();")
m=R(m," s.add(G);zones.push({g:G,bb,zone,fog:h.fog});"," G.updateMatrixWorld(true);if(!quick){await frame();r.setRenderTarget(comp.renderTarget1);await r.compileAsync(G,cam,s).catch(()=>{});r.setRenderTarget(null)}s.add(G);zones.push({g:G,bb,zone,fog:h.fog});")
m=R(m,"sky.renderOrder=-1;","sky.renderOrder=4.5;")
open('city/main.js','w').write(m)

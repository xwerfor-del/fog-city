import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {NL,AIR,VERT,FRAG} from './glsl.js';
const $=i=>document.getElementById(i),V=(x,y,z)=>new T.Vector3(x,y,z),clamp=T.MathUtils.clamp,qs=new URLSearchParams(location.search);
const r=new T.WebGLRenderer({antialias:false,powerPreference:'high-performance'});let dpr=Math.min(devicePixelRatio,2);r.setPixelRatio(dpr);r.shadowMap.enabled=true;r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=1.5;document.body.prepend(r.domElement);
const s=new T.Scene(),cam=new T.PerspectiveCamera(55,1,.08,160);s.background=new T.Color(0x05070b);
const FOG=new T.Color(.0105,.0145,.0225);
const U={lp:{value:[]},lc:{value:[]},lin:{value:[]},fogC:{value:FOG},fogD:{value:.026},airK:{value:.0034},uT:{value:0},air5:{value:.22},lmax:{value:1.6},gain:{value:1}};
// ---------- loading
let got=0;const TOTAL=11810290,tick=n=>{got+=n;$('bar').firstChild.style.width=Math.min(100,got/TOTAL*100)+'%'};
const bytes=async f=>{const a=await fetch(f);if(!a.ok)throw Error(f+' '+a.status);const rd=a.body.getReader(),p=[];for(;;){const{done,value}=await rd.read();if(done)break;p.push(value);tick(value.length)}return new Blob(p)};
const maxA=Math.min(8,r.capabilities.getMaxAnisotropy());
const tex=async(f,srgb,flip=true)=>{const b=await bytes('t/'+f),im=new Image();im.src=URL.createObjectURL(b);await im.decode();const t=new T.Texture(im);t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=maxA;t.flipY=flip;t.needsUpdate=true;return t};
const ALIAS={plasterE_v:'plasterE',wood_v:'floor',roomwall_v:'roomwall',vintage_oil_lamp_flame:0,glass_dark:0,glass_lit:0,cable:0};
const TILE=new Set(['ground','brickA','brickB','brickC','plasterD','plasterE','floor','roomwall']);
const TINT={plasterD:[.80,.78,.74],plasterE:[.72,.72,.74],brickA:[.8,.74,.72],roomwall:[.62,.72,.60],modular_metal_gutter:[.45,.45,.47],wood_v:[.6,.55,.5],Armchair_01:[.42,.13,.10],modular_urban_apartments_facade_trim_02:[.5,.47,.44],exterior_aircon_unit_01:[.55,.55,.55],exterior_aircon_unit_rusted_01:[.55,.52,.5]};
let refl,ground;const RM=new T.Matrix4();
async function world(){
 const b=await bytes('world.bin');const buf=await new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 const hl=new DataView(buf).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,hl))),o=4+hl;
 for(const l of h.lights){U.lp.value.push(V(...l.p));U.lc.value.push(V(...l.c).multiplyScalar(l.P/(4*Math.PI**2)));U.lin.value.push(1)}
 const lm=tex('lm.webp',false).then(t=>{t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.generateMipmaps=false;t.minFilter=T.LinearFilter;t.anisotropy=1;return t});const flat=new T.DataTexture(new Uint8Array([60,60,60,255]),1,1);flat.needsUpdate=true;const nf=new T.DataTexture(new Uint8Array([128,128,140,255]),1,1);nf.needsUpdate=true;const cache={};
 refl=new T.WebGLRenderTarget(512,512,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,samples:0});
 await Promise.all(h.meshes.map(async m=>{
  const g=new T.BufferGeometry(),B=(A,k,n)=>new A(buf,o+m[k],n);
  g.setAttribute('position',new T.BufferAttribute(B(Uint16Array,'p',m.n*4),4,true));g.setAttribute('normal',new T.BufferAttribute(B(Int8Array,'nr',m.n*4),4,true));g.setAttribute('uv',m.f?new T.BufferAttribute(B(Float32Array,'uv',m.n*2),2):new T.Float16BufferAttribute(B(Uint16Array,'uv',m.n*2),2));
  g.setAttribute('bk',m.k==='lm'?new T.BufferAttribute(B(Uint16Array,'x',m.n*2),2,true):new T.BufferAttribute(B(Uint8Array,'x',m.n*4),4,true));g.setIndex(new T.BufferAttribute(B(Uint32Array,'i',m.c),1));
  g.boundingSphere=new T.Sphere(V(.5,.5,.5),1);
  let mat;
  if(m.m.startsWith('lamp')||m.m==='vintage_oil_lamp_flame'){const i='ABCDEF'.indexOf(m.m[4]),c=i>=0&&m.m.startsWith('lamp')?U.lc.value[i]:V(1,.45,.12);mat=new T.MeshBasicMaterial({color:new T.Color(c.x,c.y,c.z).multiplyScalar(5/Math.max(c.x,c.y,c.z)),side:T.DoubleSide});mat.userData.lamp=i}
  else{
   const n=m.m in ALIAS?ALIAS[m.m]:m.m,fl=TILE.has(n);if(n&&!cache[n])cache[n]=[tex(n+'_d.webp',true,fl),tex(n+'_n.jpg',false,fl)];const[d,nn]=n?await Promise.all(cache[n]):[flat,nf];
   const def={};if(m.k==='lm')def.LM=1;if(m.m==='ground')def.GROUND=1;if(m.m==='glass_dark')def.GLASS=1;if(m.m==='glass_lit')def.LIT=1;
   mat=new T.ShaderMaterial({vertexShader:VERT,fragmentShader:FRAG,defines:def,side:m.k==='lm'?T.FrontSide:T.DoubleSide,uniforms:{...U,dT:{value:d},nT:{value:nn},lmT:{value:await lm},wet:{value:m.m==='floor'?0:1},tint:{value:new T.Color(...(TINT[m.m]||[1,1,1]))},rT:{value:refl.texture},rM:{value:RM}}});
  }
  const me=new T.Mesh(g,mat);me.position.set(...m.min);me.scale.set(...m.size);me.updateMatrix();me.matrixAutoUpdate=false;me.frustumCulled=false;if(m.m==='ground'){ground=me;me.renderOrder=5}s.add(me);
 }));
 return h}
// normals were stored in world space, so the shader reads them unscaled
// ---------- sky dome, rain, splashes
const sky=new T.Mesh(new T.SphereGeometry(80,24,12),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:U,vertexShader:`varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`varying vec3 vW;${AIR}
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.23)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec3 d=normalize(vW-cameraPosition);vec2 p=d.xz/(abs(d.y)+.25)*1.6+uT*.01;float c=n(p)*.5+n(p*2.1)*.3+n(p*4.3)*.2;vec3 k=fogC*(.8+1.6*c*smoothstep(0.,.7,d.y));gl_FragColor=vec4(k+airlight(cameraPosition,cameraPosition+d*60.),1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));sky.renderOrder=-1;sky.frustumCulled=false;s.add(sky);
const RN=2600,rg=new T.InstancedBufferGeometry();rg.setAttribute('position',new T.BufferAttribute(new Float32Array([-1,0,0,1,0,0,1,1,0,-1,1,0]),3));rg.setIndex([0,1,2,0,2,3]);rg.setAttribute('sd',new T.InstancedBufferAttribute(new Float32Array(RN*4).map(()=>Math.random()),4));rg.instanceCount=RN;
const rain=new T.Mesh(rg,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{...U},vertexShader:`attribute vec4 sd;varying float vA;varying vec3 vC;uniform float uT;uniform vec3 lp[${NL}];uniform vec3 lc[${NL}];uniform float lin[${NL}];
void main(){vec3 B=vec3(13.,9.,13.);vec3 p=sd.xyz*B;p.y-=uT*(8.5+sd.w*3.);p.x+=uT*.5;p=mod(p-cameraPosition,B)-B*vec3(.5,.42,.5)+cameraPosition;
 bool inr=p.x<-2.35&&p.z<-12.&&p.z>-18.;vec3 v=normalize(p-cameraPosition);vec3 up=normalize(vec3(.05,-1.,0.));vec3 sdv=normalize(cross(up,v));float len=.24+.2*sd.w;vec3 w=p+sdv*position.x*.0019*(1.+length(p-cameraPosition)*.12)-up*position.y*len;
 vec3 c=vec3(.012,.016,.024);for(int i=0;i<${NL-2};i++){vec3 d=lp[i]-p;c+=lc[i]*lin[i]/(dot(d,d)+.6)*.10;}vC=c;vA=(inr||p.y<0.)?0.:smoothstep(1.2,3.,length(p-cameraPosition));if(vA==0.)w=vec3(0.,-99.,0.);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,fragmentShader:`varying float vA;varying vec3 vC;void main(){gl_FragColor=vec4(vC*1.15*vA,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));rain.frustumCulled=false;rain.renderOrder=9;s.add(rain);
// ---------- collisions. boxes are [x0,x1,s0,s1,height], s=-z
const BOX=[[-12,-2.4,-6,12,99],[-2.7,-2.4,12,12.9,99],[-2.7,-2.4,14.1,18,99],[-12,-8.1,12,18,99],[-12,-2.4,18,30,99],[2.4,14,-6,21,99],[7,14,21,24,99],[2.4,14,24,30,99],[-16,-8.4,30,42,99],[6.6,16,30,42,99],[-16,16,42,50,99],[-2.4,2.4,-8,-2.68,99],[1.43,1.77,36.33,36.67,3],[-6.65,-4.35,14.55,15.65,.7],[-7.35,-6.45,13.85,14.75,1],[-6.6,-5.2,17.35,18,2],[-8.1,-7.15,15.35,17.05,1],[-7.85,-7.3,12.3,12.85,.9],[-3.85,-2.95,16.9,17.7,.5]];
const RAD=.3;
const push=p=>{let z=-p.z;for(let k=0;k<2;k++)for(const b of BOX){if(p.y>b[4])continue;const cx=clamp(p.x,b[0],b[1]),cz=clamp(z,b[2],b[3]);let dx=p.x-cx,dz=z-cz,d=Math.hypot(dx,dz);if(d>=RAD)continue;if(d>1e-5){p.x=cx+dx/d*RAD;z=cz+dz/d*RAD}else{const e=[p.x-b[0],b[1]-p.x,z-b[2],b[3]-z],m=e.indexOf(Math.min(...e));if(m===0)p.x=b[0]-RAD;if(m===1)p.x=b[1]+RAD;if(m===2)z=b[2]-RAD;if(m===3)z=b[3]+RAD}}p.z=-z};
// first hit of a horizontal segment with tall boxes, 0..1
const ray=(ax,az,bx,bz,pad)=>{let best=1;for(const b of BOX){if(b[4]<99)continue;let t0=0,t1=1;const O=[ax,-az],D=[bx-ax,az-bz];let ok=true;for(let i=0;i<2;i++){const lo=b[i*2]-pad,hi=b[i*2+1]+pad;if(Math.abs(D[i])<1e-6){if(O[i]<lo||O[i]>hi){ok=false;break}}else{let u=(lo-O[i])/D[i],v=(hi-O[i])/D[i];if(u>v)[u,v]=[v,u];t0=Math.max(t0,u);t1=Math.min(t1,v);if(t0>t1){ok=false;break}}}if(ok&&t0<best)best=t0}return best};
const inRoom=p=>p.x<-2.5&&p.z<-12&&p.z>-18;
// ---------- post
const comp=new EffectComposer(r,new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4}));comp.addPass(new RenderPass(s,cam));const bloom=new UnrealBloomPass(new T.Vector2(256,256),.34,.6,1.15);comp.addPass(bloom);comp.addPass(new OutputPass());
const size=()=>{const w=innerWidth,h=innerHeight;r.setPixelRatio(dpr);r.setSize(w,h,false);comp.setPixelRatio(dpr);comp.setSize(w,h);bloom.setSize(w*dpr*.5,h*dpr*.5);cam.aspect=w/h;cam.fov=cam.aspect<1?62:48;cam.updateProjectionMatrix();if(refl){const k=Math.min(1,560/Math.max(w,h));refl.setSize(w*k|0,h*k|0)}};addEventListener('resize',size);
// ---------- hero and its lights
const hemi=new T.HemisphereLight(0x74808f,0x4a3a2c,.5);s.add(hemi);const PL=[];const key=new T.DirectionalLight(0xffffff,0);key.castShadow=true;key.shadow.mapSize.set(1024,1024);key.shadow.radius=5;key.shadow.bias=-.0008;key.shadow.normalBias=.02;Object.assign(key.shadow.camera,{left:-2.2,right:2.2,top:2.2,bottom:-2.2,near:.5,far:14});s.add(key,key.target);
const shadowM=new T.ShadowMaterial({opacity:.6,color:0,polygonOffset:true,polygonOffsetFactor:-2});const shp=new T.Mesh(new T.PlaneGeometry(7,7),shadowM);shp.rotation.x=-Math.PI/2;shp.receiveShadow=true;shp.renderOrder=6;s.add(shp);
let hero,mix,acts={},cur,busy='',vy=0,yaw=Math.PI,camYaw=0,pitch=.07,speed=0,run=false,crouch=false,mv={x:0,y:0},started=false,kd=V(0,1,0),steps=0,lastP=0,camD=3;const keys={},pos=V(.3,0,-2.2);
const play=(n,f=.2,o={})=>{const a=acts[n];if(!a||(cur===a&&!o.once))return;a.reset();a.setLoop(o.once?T.LoopOnce:T.LoopRepeat,o.once?1:Infinity);a.clampWhenFinished=!!o.once;a.timeScale=o.rate||1;a.setEffectiveWeight(1).play();if(cur&&cur!==a)a.crossFadeFrom(cur,f,false);cur=a};
const once=(n,rate=1)=>{if(busy||!started)return;busy=n;play(n,.12,{once:1,rate})};
const jump=()=>{if(busy||!started)return;busy='air';vy=4.6;play('Jump_Loop',.15)};
const toggle=n=>{if(n==='run'){run=!run;crouch=false}else{crouch=!crouch;run=false}$('run').classList.toggle('on',run);$('crouch').classList.toggle('on',crouch)};
const act={jab:()=>once('Punch_Jab',1.25),cross:()=>once('Punch_Cross',1.25),roll:()=>once('Roll',1.35),jump,run:()=>toggle('run'),crouch:()=>toggle('crouch')};
for(const k in act){$(k).addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();act[k]()});$(k).addEventListener('keydown',e=>{if(e.key==='Enter')act[k]()})}
const st=$('stick');let sid=null,lid=null,lx,ly;const drag=e=>{const b=st.getBoundingClientRect();let x=(e.clientX-b.left-62)/48,y=(e.clientY-b.top-62)/48;const l=Math.hypot(x,y);if(l>1){x/=l;y/=l}mv={x,y};$('knob').style.transform=`translate(${x*40}px,${y*40}px)`};
const end=e=>{if(e.pointerId===sid){sid=null;mv={x:0,y:0};$('knob').style.transform=''}if(e.pointerId===lid)lid=null};
st.addEventListener('pointerdown',e=>{e.stopPropagation();sid=e.pointerId;drag(e)});r.domElement.addEventListener('pointerdown',e=>{lid=e.pointerId;lx=e.clientX;ly=e.clientY});
addEventListener('pointermove',e=>{if(e.pointerId===sid)drag(e);else if(e.pointerId===lid){camYaw-=(e.clientX-lx)*.0065;pitch=clamp(pitch+(e.clientY-ly)*.004,-.42,.75);lx=e.clientX;ly=e.clientY}});
addEventListener('pointerup',end);addEventListener('pointercancel',end);addEventListener('blur',()=>{for(const k in keys)keys[k]=0});
addEventListener('keydown',e=>{if(e.repeat)return;keys[e.code]=1;({Space:jump,KeyJ:act.jab,KeyK:act.cross,KeyL:act.roll,KeyC:act.crouch,ShiftLeft:act.run})[e.code]?.()});addEventListener('keyup',e=>keys[e.code]=0);
// ---------- sound: recorded rain, everything else synthesised
let ac,lpf,noiseB,master;
async function sound(){try{ac=new(window.AudioContext||webkitAudioContext)();ac.resume();master=ac.createGain();master.gain.value=0;master.gain.linearRampToValueAtTime(.9,ac.currentTime+3);master.connect(ac.destination);lpf=ac.createBiquadFilter();lpf.type='lowpass';lpf.frequency.value=9000;lpf.connect(master);
 noiseB=ac.createBuffer(1,ac.sampleRate*2,ac.sampleRate);const d=noiseB.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
 const wd=ac.createBufferSource(),wf=ac.createBiquadFilter(),wg=ac.createGain(),lf=ac.createOscillator(),lg=ac.createGain();wd.buffer=noiseB;wd.loop=true;wf.type='bandpass';wf.frequency.value=210;wf.Q.value=2.2;wg.gain.value=.16;lf.frequency.value=.07;lg.gain.value=90;lf.connect(lg).connect(wf.frequency);wd.connect(wf).connect(wg).connect(master);wd.start();lf.start();
 for(const f of[41.2,43.6]){const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=f;g.gain.value=.07;o.connect(g).connect(master);o.start()}
 const b=await ac.decodeAudioData(await(await fetch('rain.mp3')).arrayBuffer());for(const k of[0,1]){const q=ac.createBufferSource(),g=ac.createGain();q.buffer=b;q.loop=true;q.loopStart=.1;q.loopEnd=b.duration-.1;g.gain.value=.42;q.connect(g).connect(lpf);q.start(0,k*b.duration/2)}}catch(e){console.warn('sound',e)}}
const step1=v=>{if(!ac||ac.state!=='running'||!noiseB)return;const t=ac.currentTime,q=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain(),room=inRoom(pos);q.buffer=noiseB;f.type='bandpass';f.frequency.value=room?240:900+Math.random()*500;f.Q.value=room?1.6:.8;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+(room?.16:.12));q.connect(f).connect(g).connect(master);q.start(t,Math.random()*1.5,.25);const o=ac.createOscillator(),h=ac.createGain();o.frequency.setValueAtTime(105,t);o.frequency.exponentialRampToValueAtTime(45,t+.09);h.gain.setValueAtTime(v*.9,t);h.gain.exponentialRampToValueAtTime(.001,t+.11);o.connect(h).connect(master);o.start(t);o.stop(t+.13)};
// ---------- per frame
const angle=(a,b,k)=>a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*k,tg=V(0,1.4,0),tmp=V(0,0,0);let first=true,rm=0;
const step=(dt,now)=>{
 U.uT.value=now;
 // lamps: A breathes like gas light, B is a dying tube, D is steady red
 const L=U.lin.value;L[0]=1+.05*Math.sin(now*7.1)+.04*Math.sin(now*17.3);const fl=Math.sin(now*1.3)+Math.sin(now*3.7+1);L[1]=fl>1.15?(Math.sin(now*61)>0?.25:.95):1;L[2]=1+.04*Math.sin(now*6.3+2);L[4]=1+.03*Math.sin(now*2.1);
 const x=mv.x+(keys.KeyD||0)-(keys.KeyA||0),y=mv.y+(keys.KeyS||0)-(keys.KeyW||0),l=started?Math.min(1,Math.hypot(x,y)):0,move=l>.15,lock=busy&&busy!=='air'&&busy!=='Roll';
 if(move&&!lock&&busy!=='Roll')yaw=angle(yaw,Math.atan2(x,y)+camYaw,1-Math.exp(-dt*10));
 const top=crouch?1:run?4.6:1.55;let want=lock?0:move?top*(run?1:Math.max(.6,l)):0;if(busy==='Roll')want=cur.time<.95?3.4:.4;
 speed+=(want-speed)*(1-Math.exp(-dt*9));pos.x+=Math.sin(yaw)*speed*dt;pos.z+=Math.cos(yaw)*speed*dt;push(pos);
 if(busy==='air'){vy-=12*dt;pos.y+=vy*dt;if(pos.y<=0){pos.y=0;busy='';step1(.5)}}
 if(!busy){if(crouch){play(move?'Crouch_Fwd_Loop':'Crouch_Idle_Loop',.25);if(move)cur.timeScale=speed/.66}else if(!move)play('Idle_Loop',.25);else if(run){play('Jog_Fwd_Loop',.2);cur.timeScale=Math.max(.6,speed/4.8)}else{play('Walk_Loop',.25);cur.timeScale=Math.max(.7,speed/1.06)}
  if(move){const ph=(cur.time/cur.getClip().duration*2+.2)%1;if(ph<lastP)step1(crouch?.05:run?.42:.2);lastP=ph}}
 mix.update(dt);hero.position.copy(pos);hero.rotation.y=yaw;
 // each lamp reaches the hero only if no wall stands between
 const w=V(0,0,0);let sum=0;PL.forEach((p,i)=>{const q=U.lp.value[i],on=ray(pos.x,pos.z,q.x,q.z,-.35)>.97?1:0;p.userData.k+=((on)-p.userData.k)*(1-Math.exp(-dt*7));p.intensity=p.userData.I*p.userData.k*L[i];tmp.subVectors(q,pos).setY(q.y-1);const d2=tmp.lengthSq(),e=p.intensity/Math.max(d2,1);if(p.userData.k>.05){w.addScaledVector(tmp.normalize(),e*e);sum+=e}});
 if(w.lengthSq()>1e-9)kd.lerp(w.normalize(),1-Math.exp(-dt*5)).normalize();kd.y=Math.max(kd.y,.32);key.position.copy(pos).addScaledVector(kd,7);key.target.position.copy(pos);key.target.updateMatrixWorld();shadowM.opacity=clamp(.2+sum*.9,0,.72);shp.position.set(pos.x,inRoom(pos)?.022:.008,pos.z);
 // camera over the shoulder, kept out of walls
 const room=inRoom(pos),wantD=room?2.1:crouch?2.7:3.15,h=(crouch?1.02:1.5)+pos.y*.5,sh=.42;tmp.set(pos.x+Math.cos(camYaw)*sh,h,pos.z-Math.sin(camYaw)*sh);const k0=ray(pos.x,pos.z,tmp.x,tmp.z,.14);tmp.x=pos.x+(tmp.x-pos.x)*k0;tmp.z=pos.z+(tmp.z-pos.z)*k0;first?tg.copy(tmp):tg.lerp(tmp,1-Math.exp(-dt*14));
 const cp=Math.cos(pitch),ex=tg.x+Math.sin(camYaw)*cp*wantD,ez=tg.z+Math.cos(camYaw)*cp*wantD,k=ray(tg.x,tg.z,ex,ez,.16),d=Math.max(.45,wantD*k);camD=d<camD?d:camD+(d-camD)*(1-Math.exp(-dt*4));if(first)camD=d;first=false;
 cam.position.set(tg.x+Math.sin(camYaw)*cp*camD,clamp(tg.y+Math.sin(pitch)*camD+.08,.2,room?2.7:9),tg.z+Math.cos(camYaw)*cp*camD);cam.lookAt(tg.x,tg.y+(cam.aspect<1?-.26:.06),tg.z);hero.visible=camD>.7;
 rm+=((room?1:0)-rm)*(1-Math.exp(-dt*3));U.airK.value=.0034-.0022*rm;U.fogD.value=.026-.016*rm;U.air5.value=.22;
 if(lpf)lpf.frequency.value+=((room?700:9000)-lpf.frequency.value)*(1-Math.exp(-dt*4))};
// planar mirror for the wet ground
const mc=new T.PerspectiveCamera(),mir=()=>{cam.updateMatrixWorld();mc.fov=cam.fov;mc.aspect=cam.aspect;mc.near=cam.near;mc.far=cam.far;mc.projectionMatrix.copy(cam.projectionMatrix);const dir=cam.getWorldDirection(tmp);mc.position.set(cam.position.x,-cam.position.y,cam.position.z);mc.up.set(0,-1,0);mc.lookAt(cam.position.x+dir.x,-(cam.position.y+dir.y),cam.position.z+dir.z);mc.updateMatrixWorld();
 // looking with up=(0,-1,0) mirrors the image left-right as well, so flip u back
 RM.set(.5,0,0,.5, 0,.5,0,.5, 0,0,.5,.5, 0,0,0,1).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse);
 ground.visible=rain.visible=shp.visible=false;const a=r.shadowMap.autoUpdate,tm=r.toneMapping;r.shadowMap.autoUpdate=false;r.toneMapping=T.NoToneMapping;r.setRenderTarget(refl);r.clear();r.render(s,mc);r.setRenderTarget(null);r.shadowMap.autoUpdate=a;r.toneMapping=tm;ground.visible=rain.visible=shp.visible=true};
let slow=0,n0=0,lvl=0;
const draw=()=>{mir();comp.render()};
const adapt=ms=>{n0++;if(n0<40)return;slow=slow*.95+ms*.05;if(n0%60===0&&slow>(lvl<2?25:36)&&lvl<4){lvl++;if(lvl===1)dpr=Math.min(dpr,1.5);if(lvl===2)dpr=1.15;if(lvl===3)bloom.enabled=false;if(lvl===4)dpr=.9;size();n0=0;slow=16}};
// ---------- start
try{
 const [h,hb]=await Promise.all([world(),bytes('hero.glb')]);for(const c of h.col)BOX.push(c);
 const g=await new GLTFLoader().parseAsync(await hb.arrayBuffer(),'');hero=g.scene;
 hero.traverse(o=>{if(o.isMesh){o.castShadow=true;o.frustumCulled=false;const m=o.material;m.side=T.FrontSide;m.onBeforeCompile=q=>{Object.assign(q.uniforms,U);q.vertexShader='varying vec3 vWw;\n'+q.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvWw=(modelMatrix*vec4(transformed,1.)).xyz;');q.fragmentShader='varying vec3 vWw;\n'+AIR+q.fragmentShader.replace('#include <opaque_fragment>','outgoingLight=mist(outgoingLight,cameraPosition,vWw);\n#include <opaque_fragment>')};m.roughness*=.85}});s.add(hero);
 U.lp.value.slice(0,5).forEach((p,i)=>{const c=U.lc.value[i],m=Math.max(c.x,c.y,c.z),q=new T.PointLight(new T.Color(c.x/m,c.y/m,c.z/m),0,0,2);q.position.copy(p);q.userData={I:m,k:0};s.add(q);PL.push(q)});
 mix=new T.AnimationMixer(hero);for(const a of g.animations)acts[a.name]=mix.clipAction(a);mix.addEventListener('finished',()=>{busy=''});play('Idle_Loop',0);size();
 const enter=()=>{if(started)return;started=true;sound();$('load').style.opacity=0;setTimeout(()=>$('load').remove(),1200)};
 $('msg').textContent='فيك تفوت عالغرفة المضوية، وفي مكان مظلم للتخباية';$('bar').remove();$('go').style.display='block';$('go').onclick=enter;
 window.__g={pos,step,draw,enter,cam,set:o=>{if('yaw'in o)yaw=o.yaw;if('camYaw'in o)camYaw=o.camYaw;if('pitch'in o)pitch=o.pitch;if(o.p)pos.set(o.p[0],0,-o.p[1]);first=true},info:r.info,stop:()=>r.setAnimationLoop(null)};
 let t=performance.now();r.setAnimationLoop(n=>{const ms=n-t,dt=Math.min(.05,ms/1000);t=n;step(dt,n/1000);draw();if(started&&ms<250)adapt(ms)});
}catch(e){$('msg').textContent='ما تحمّل الزقاق. حدّث الصفحة وجرّب مرة تانية.';console.error(e)}

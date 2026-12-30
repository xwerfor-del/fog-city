m=open('city/main.js').read()
def R(a,b):
    global m
    assert m.count(a)==1,(a[:80],m.count(a));m=m.replace(a,b)
def line(start,new):
    global m
    a=m.index(start);b=m.index('\n',a);m=m[:a]+new+m[b:]
R("import {load} from './store.js';","import {load} from './store.js';\nimport {clone as skClone} from 'three/addons/utils/SkeletonUtils.js';")
# post chain that can be rebuilt per quality
R("new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4})","new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:SET.q==='nice'?4:2})")
R("bloom.setSize(w*dpr*.5,h*dpr*.5)","bloom.setSize(w*dpr*(SET.q==='nice'?.5:.34),h*dpr*(SET.q==='nice'?.5:.34))")
R("cam.fov=cam.aspect<1?62:48;","fov0=cam.aspect<1?62:50;cam.fov=fov0;")
R("const comp=new EffectComposer","let fov0=50;const comp=new EffectComposer")
R("key.shadow.mapSize.set(1024,1024)","key.shadow.mapSize.set(512,512)")
# actions
a=m.index("const once=(n,rate=1)=>");b=m.index("// ---------- touch: a stick")
m=m[:a]+"""const once=(n,rate=1,f=.1)=>{busy=n;play(n,f,{once:1,rate})};
let lockRun=false,lastLook=-9;
const crouchT=()=>{if(!started||me.dead)return;crouch=!crouch;lockRun=false;st.classList.remove('lock');$('crouch').classList.toggle('on',crouch)};
const act={hit:()=>hitDown(),roll:()=>rollDown(),crouch:crouchT},rel={hit:()=>hitUp(),roll:()=>rollUp()};
"""+m[b:]
R("sid=null;if(st.classList","sid=null;if(st.classList")
R("else{ox=Math.max(66,e.clientX);oy=Math.min(innerHeight-66,e.clientY);","else if(SET.fix){ox=cx;oy=cy}else{ox=Math.max(66,e.clientX);oy=Math.min(innerHeight-66,e.clientY);")
R("if(e.pointerId===lid)lid=null;for(const k in act)$(k).classList.remove('dn')}","if(e.pointerId===lid)lid=null;for(const k in act)if(!('pid' in e)&&$(k)._p===e.pointerId){$(k).classList.remove('dn');$(k)._p=null;rel[k]?.()}}")
R("$(k).classList.add('dn');act[k]();look(e)});","if(editing)return;$(k).classList.add('dn');$(k)._p=e.pointerId;act[k]();look(e)});")
R("camYaw-=(e.clientX-lx)*.0068;pitch=clamp(pitch+(e.clientY-ly)*.0042,-.5,.75);","lastLook=gt;camYaw-=(e.clientX-lx)*.0068*SET.sens;pitch=clamp(pitch+(e.clientY-ly)*.0042*SET.sens,-.5,.75);")
R("({Space:jump,KeyJ:attack,KeyL:act.roll,KeyC:crouchT})[e.code]?.()});addEventListener('keyup',e=>keys[e.code]=0);","if(!started)return;({KeyJ:hitDown,KeyL:rollDown,KeyC:crouchT,KeyU:()=>tryCast(0),KeyI:()=>tryCast(1)})[e.code]?.()});addEventListener('keyup',e=>{keys[e.code]=0;({KeyJ:hitUp,KeyL:rollUp})[e.code]?.()});")
# smart button is owned by the game code
a=m.index("let nearA=null,going=false;");b=m.index("// ---------- minimap")
m=m[:a]+"""let going=false;const use=$('use');
const goTo=t=>{if(going)return;going=true;const f=$('fade');f.style.opacity=1;setTimeout(()=>{pos.set(t.x,t.y,-t.s);fy=t.y;yaw=t.yaw;camYaw=t.cam;pitch=fy?.02:.05;first=true;speed=0;setTimeout(()=>{f.style.opacity=0;going=false},350)},620)};
"""+m[b:]
R("mx.drawImage(big,-(pos.x+MX)*MS,-(pos.z+48)*MS);mx.restore();","mx.drawImage(big,-(pos.x+MX)*MS,-(pos.z+48)*MS);mapDots(mx,MS);mx.restore();")
# sound buses
R("master.connect(ac.destination);","master.connect(ac.destination);busR=ac.createGain();busS=ac.createGain();busM=ac.createGain();for(const b of[busR,busS,busM])b.connect(master);vols();")
R("let ac,lpf,noiseB,master;","let ac,lpf,noiseB,master,busR,busS,busM;const vols=()=>{if(!ac)return;busR.gain.value=SET.rain;busS.gain.value=SET.sfx;busM.gain.value=SET.mus};")
R("lpf.connect(master);","lpf.connect(busR);")
R(".connect(wg).connect(master);wd.start()",".connect(wg).connect(busR);wd.start()")
R("o.connect(g).connect(master);o.start()}\n","o.connect(g).connect(busM);o.start()}\n")
R("q.connect(f).connect(g).connect(master);q.start(t,Math.random()*1.5,.25);","q.connect(f).connect(g).connect(busS);q.start(t,Math.random()*1.5,.25);")
R("o.connect(h).connect(master);o.start(t);o.stop(t+.13)","o.connect(h).connect(busS);o.start(t);o.stop(t+.13)")
# lamps: fewer slots in smooth mode, and a city-wide dimmer
R("const best=new Set(ALLL.slice(0,NL));","const NA=U.nl.value,best=new Set(ALLL.slice(0,NA));")
R("SL.forEach((q,i)=>{if(!q.l","SL.forEach((q,i)=>{if(i>=NA){if(q.l){q.l.slot=-1;q.l=null;q.w=0}U.lin.value[i]=0;return}if(!q.l")
R("U.lin.value[i]=q.w*k});","U.lin.value[i]=q.w*k*U.gain.value});")
R("fgD+=((fy?.0045:zf.fog[3])-fgD)*e;","fgD+=((fy?.0045:zf.fog[3])+fogX-fgD)*e;")
# movement
a=m.index(" const x=mv.x+(keys.KeyD||0)");b=m.index(" sky.position.copy(cam.position);")
m=m[:a]+""" const x=mv.x+(keys.KeyD||0)-(keys.KeyA||0),y=(lockRun?-1:mv.y)+(keys.KeyS||0)-(keys.KeyW||0),kb=keys.KeyW||keys.KeyA||keys.KeyS||keys.KeyD,free=started&&!me.dead&&now>me.stun&&!holding,l=free?Math.min(1,Math.hypot(x,y)):0,move=l>.15;if(holding&&Math.hypot(x,y)>.3)stopHold();
 run=!crouch&&!me.shield&&(lockRun||(mv.l||0)>1.12||!!(kb&&keys.ShiftLeft));const rolling=busy==='Roll',lock=busy&&busy!=='air'&&!rolling;
 if(move&&!lock&&!rolling)yaw=angle(yaw,Math.atan2(x,y)+camYaw,1-Math.exp(-dt*(run?9:13)));
 const top=me.shield?1.2:crouch?1.35:run?6.4:l>.72?3.5:1.7;let want=lock?0:move?top*(run||l>.72?1:Math.max(.6,l)):0;if(rolling)want=cur.time<.95?5.4:.6;if(lunge.t>now){want=lunge.v;speed=lunge.v}
 speed+=(want-speed)*(1-Math.exp(-dt*(want>speed?7:11)));pos.x+=Math.sin(yaw)*speed*dt;pos.z+=Math.cos(yaw)*speed*dt;push(pos);
 // running into something low: jump it without a button
 if(run&&!busy&&speed>4){const fx=pos.x+Math.sin(yaw)*.95,fs=-pos.z-Math.cos(yaw)*.95;for(const b of BOX)if(b[4]<=1.15&&b[4]>.3&&Math.min(b[1]-b[0],b[3]-b[2])<1.3&&fx>b[0]-.1&&fx<b[1]+.1&&fs>b[2]-.1&&fs<b[3]+.1){busy='air';vy=5.8;play('Jump_Loop',.1);break}}
 if(busy==='air'){vy-=13*dt;pos.y+=vy*dt;if(pos.y<=fy){pos.y=fy;busy='';step1(.5);noise(me,9)}}
 if(!busy&&!me.dead){if(holding||now<me.stun)play(holding?'Crouch_Idle_Loop':'Idle_Loop',.2);else if(crouch){play(move?'Crouch_Fwd_Loop':'Crouch_Idle_Loop',.25);if(move)cur.timeScale=Math.min(1.9,speed/.66)}else if(!move)play('Idle_Loop',.25);else if(run){play('Sprint_Loop',.18);cur.timeScale=Math.max(.6,speed/6.6)}else if(speed>2.4){play('Jog_Fwd_Loop',.2);cur.timeScale=Math.max(.6,speed/4.3)}else{play('Walk_Loop',.25);cur.timeScale=Math.max(.7,speed/1.15)}
  if(move){const ph=(cur.time/cur.getClip().duration*2+.2)%1;if(ph<lastP){step1(crouch?.03:run?.46:speed>2.4?.3:.16);noise(me,crouch?1.5:run?17:speed>2.4?10:5)}lastP=ph}}
 game(dt,now);
"""+m[b:]
R("sky.position.copy(cam.position);near();map(now);mix.update(dt);","sky.position.copy(cam.position);if(started)map(now);mix.update(dt);")
R("PL.forEach((p,i)=>{const sl=SL[i].l;if(!sl)","PL.forEach((p,i)=>{const sl=SL[i].l;if(!sl||i>=U.nl.value)")
R("const room=inRoom(pos),wantD=room?2.1:(crouch?2.7:3.15)+(pos.z>3?.55:0)+(fy?-.5:0),","const room=inRoom(pos),wantD=(room?2.1:(crouch?2.7:3.15)+(pos.z>3?.55:0)+(fy?-.5:0)+(run&&speed>5?.35:0)+(foe?.5:0))*(cine.on?.8:1),")
R("cam.lookAt(tg.x,tg.y+(cam.aspect<1?-.26:.06),tg.z);hero.visible=camD>.7;","cam.lookAt(tg.x,tg.y+(cam.aspect<1?-.26:.06),tg.z);hero.visible=camD>.7;if(!started)lobbyCam(now);const fw=fov0+(run&&speed>5?7:0)-(cine.on?8:0)+kick;if(Math.abs(cam.fov-fw)>.05){cam.fov+=(fw-cam.fov)*(1-Math.exp(-dt*6));cam.updateProjectionMatrix()}if(trauma>0){const q=trauma*trauma;cam.position.x+=.12*q*Math.sin(now*71);cam.position.y+=.1*q*Math.sin(now*83+1);cam.rotation.z+=.03*q*Math.sin(now*67+2);trauma=Math.max(0,trauma-dt*1.8)}kick*=Math.exp(-dt*6);")
R("lpf.frequency.value+=((room?700:9000)-lpf.frequency.value)*(1-Math.exp(-dt*4))};","lpf.frequency.value+=((room?700:3500+6500*rainK)-lpf.frequency.value)*(1-Math.exp(-dt*4));if(busR)busR.gain.value=SET.rain*(.25+.95*rainK)};")
# culling by cell, with thinner detail far away
a=m.index("const fr=new T.Frustum()");b=m.index("// planar mirror for the wet ground")
m=m[:a]+"""const fr=new T.Frustum(),fm=new T.Matrix4();let shown=0;const cull=c=>{fr.setFromProjectionMatrix(fm.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse));shown=0;const p=c.position,k=SET.q==='nice'?1.5:1;for(const z of zones){const on=z.g.visible=fr.intersectsBox(z.bb)&&seen(z.zone);if(!on)continue;for(const h of z.g.children){const u=h.userData,d=p.distanceTo(u.s.center)-u.s.radius;if(!(h.visible=!(u.sm&&d>75*k)&&fr.intersectsSphere(u.s)))continue;const n=d<24*k?1:d<48*k?2:3;h.geometry.drawRange.count=u.c[n];h.renderOrder=u.base+Math.max(0,d)*.002;shown++}}};
// ---------- reflection probes: the street seen from a few fixed spots, drawn once and reused, instead of drawing the city twice a frame
const PB=[['square',12,-12,-23.4,-39,23.4,-3,20,256],['square',-12,-12,-23.4,-39,23.4,-3,20,256],['square',12,-29,-23.4,-39,23.4,-3,20,256],['square',-12,-28,-23.4,-39,23.4,-3,20,256],['square',0,-49,-6,-61,6,-37,20,128],
 ['alley',0,3,-2.4,-3,2.4,12,13,128],['alley',0,13,-2.4,3,2.4,23,13,128],['alley',0,24,-2.4,14,4,31,13,128],['alley',-1,36,-8.4,30,6.6,42,13,128],
 ['river',-26,-68,-46,-110,44,-61,22,128],['river',0,-68,-46,-110,44,-61,22,128],['river',26,-68,-46,-110,44,-61,22,128],['river',0,-93,-46,-133,44,-60,24,128],['river',-20,-120,-46,-134,44,-75,22,128],['river',20,-120,-46,-134,44,-75,22,128]].map(q=>({zone:q[0],p:V(q[1],1.4,-q[2]),l:V(q[3],-.02,-q[6]),h:V(q[5],q[7],-q[4]),n:q[8],rt:null}));
let pCur=null,pNext=null;const setP=(k,q)=>{U['p'+k].value=q.rt.texture;U['p'+k+'p'].value.copy(q.p);U['p'+k+'l'].value.copy(q.l);U['p'+k+'h'].value.copy(q.h)};
const hideAll=v=>{for(const q of grounds)q.visible=v;rain.visible=shp.visible=fx.visible=v;if(hero)hero.visible=v;for(const b of bots)b.g.visible=v&&b.vis};
async function shoot(zone){for(const q of PB){if(q.zone!==zone)continue;const rt=new T.WebGLCubeRenderTarget(q.n,{type:T.HalfFloatType,generateMipmaps:false,minFilter:T.LinearMipmapLinearFilter}),cc=new T.CubeCamera(.1,300,rt);cc.coordinateSystem=r.coordinateSystem;cc.updateCoordinateSystem();cc.position.copy(q.p);cc.updateMatrixWorld(true);
  const lamps=[...ALLL].sort((a,b)=>Math.max(b.c.x,b.c.y,b.c.z)/(b.p.distanceToSquared(q.p)+14)-Math.max(a.c.x,a.c.y,a.c.z)/(a.p.distanceToSquared(q.p)+14)).slice(0,NL);
  for(let f=0;f<6;f++){if(!quick)await frame();const keep=[U.nl.value,U.gain.value,U.lp.value.map(v=>v.clone()),U.lc.value.map(v=>v.clone()),[...U.lin.value],[...U.la.value],r.toneMapping,r.shadowMap.autoUpdate];
   lamps.forEach((l,i)=>{U.lp.value[i].copy(l.p);U.lc.value[i].copy(l.c);U.lin.value[i]=1;U.la.value[i]=l.air});U.nl.value=lamps.length;U.gain.value=1;hideAll(false);const c=cc.children[f];fr.setFromProjectionMatrix(fm.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse));for(const z of zones){z.g.visible=true;for(const h of z.g.children){const u=h.userData;h.visible=u.base!==5&&u.s.center.distanceTo(q.p)-u.s.radius<90&&fr.intersectsSphere(u.s);h.geometry.drawRange.count=u.c[3]}}
   sky.position.copy(q.p);r.toneMapping=T.NoToneMapping;r.shadowMap.autoUpdate=false;rt.texture.generateMipmaps=f===5;r.setRenderTarget(rt,f);r.clear();r.render(s,c);r.setRenderTarget(null);
   hideAll(true);U.nl.value=keep[0];U.gain.value=keep[1];U.lp.value.forEach((v,i)=>v.copy(keep[2][i]));U.lc.value.forEach((v,i)=>v.copy(keep[3][i]));U.lin.value.splice(0,NL,...keep[4]);U.la.value.splice(0,NL,...keep[5]);r.toneMapping=keep[6];r.shadowMap.autoUpdate=keep[7]}
  q.rt=rt;if(!pCur){pCur=q;setP('A',q);setP('B',q)}}}
const pickProbe=dt=>{let b=null,bd=1e9;for(const q of PB)if(q.rt){const d=(q.p.x-pos.x)**2+(q.p.z-pos.z)**2;if(d<bd){bd=d;b=q}}if(pNext){U.pMix.value+=dt*2.5;if(U.pMix.value>=1){setP('A',pNext);pCur=pNext;pNext=null;U.pMix.value=0}}else if(b&&b!==pCur){const d0=(pCur.p.x-pos.x)**2+(pCur.p.z-pos.z)**2;if(bd<d0*.8){pNext=b;setP('B',b)}}};
"""+m[b:]
R("RM.set(.5,0,0,.5, 0,.5,0,.5, 0,0,.5,.5, 0,0,0,1).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse);","RM.set(.5,0,0,.5, 0,.5,0,.5, 0,0,.5,.5, 0,0,0,1).multiply(mc.projectionMatrix).multiply(mc.matrixWorldInverse);cull(mc);\n {const pl=new T.Plane(V(0,1,0),.02).applyMatrix4(mc.matrixWorldInverse),c4=new T.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),e=mc.projectionMatrix.elements,q=new T.Vector4((Math.sign(c4.x)+e[8])/e[0],(Math.sign(c4.y)+e[9])/e[5],-1,(1+e[10])/e[14]);c4.multiplyScalar(2/c4.dot(q));e[2]=c4.x;e[6]=c4.y;e[10]=c4.z+1;e[14]=c4.w}")
R("for(const q of grounds)q.visible=false;rain.visible=shp.visible=false;cull(mc);const a=","for(const q of grounds)q.visible=false;rain.visible=shp.visible=fx.visible=false;const a=")
R("for(const q of grounds)q.visible=true;rain.visible=shp.visible=true;cull(cam)};","for(const q of grounds)q.visible=true;rain.visible=shp.visible=fx.visible=true;cull(cam)};")
a=m.index("let slow=0,n0=0,lvl=0;");b=m.index("// ---------- start")
m=m[:a]+"""let slow=16,n0=0,lvl=0,mirrorOn=false;
const quality=()=>{const n=SET.q==='nice';mirrorOn=n;U.useP.value=n?0:1;U.nl.value=n?8:6;dpr=Math.min(devicePixelRatio,n?2:1.6);bloom.enabled=true;lvl=0;n0=0;slow=16;comp.renderTarget1.samples=comp.renderTarget2.samples=n?4:2;comp.renderTarget1.dispose();comp.renderTarget2.dispose();size()};
const draw=()=>{if(mirrorOn)mir();else{cam.updateMatrixWorld();cull(cam)}comp.render()};
// if the phone falls behind, give up sharpness first, then lamps, then glow
const adapt=ms=>{n0++;if(n0<50||SET.q==='nice'&&lvl>1)return;slow=slow*.96+ms*.04;if(n0%50===0&&slow>19.5&&lvl<6){lvl++;if(lvl===1)dpr=Math.min(dpr,1.3);if(lvl===2)U.nl.value=5;if(lvl===3)dpr=1.1;if(lvl===4){U.nl.value=4;rg.instanceCount=1300}if(lvl===5)bloom.enabled=false;if(lvl===6)dpr=.9;size();n0=0;slow=16}};
//GAME
"""+m[b:]
# start sequence
R("['hero.glb','t/signs.webp']" if False else "const hb=await bytes('hero.glb');","const hb=await bytes('hero.glb'),lod=new Uint32Array(await(await bytes('herolod.bin')).arrayBuffer());")
a=m.index("const gate=[-6,6");b=m.index(" const g=await new GLTFLoader()")
m=m[:a]+"const gate=[-6,6,-62,-59,99];BOX.push(gate);\n"+m[b:]
R("m.onBeforeCompile=q=>{Object.assign(q.uniforms,U);","skin(m)}});s.add(hero);\n /*") if False else None
a=m.index(" hero.traverse(o=>{if(o.isMesh)");b=m.index("\n",a)
m=m[:a]+" hero.traverse(o=>{if(o.isMesh){o.castShadow=true;o.frustumCulled=false;skin(o.material);o.material.roughness*=.85}});s.add(hero);"+m[b:]
a=m.index(" mix=new T.AnimationMixer(hero);");b=m.index("}catch(e){$('msg')")
m=m[:a]+""" mix=new T.AnimationMixer(hero);for(const a of g.animations)acts[a.name]=mix.clipAction(a);mix.addEventListener('finished',e=>{if(e.action===cur&&!me.dead)busy=''});play('Idle_Loop',0);quality();drawMap();
 makeBots(g.animations,lod);quality();pos.set(SAFE.x-1.6,0,-SAFE.s);yaw=-Math.PI/2;await shoot('square');nav();
 window.__g={zones,ready:()=>all,pos,step,draw,enter:()=>enterCity(),cam,E:()=>({me,bots,orbs,caches,SAVE_,foe,shown,lvl,busy,speed,cur:cur.getClip().name}),dbg,set:o=>{if('yaw'in o)yaw=o.yaw;if('camYaw'in o)camYaw=o.camYaw;if('pitch'in o)pitch=o.pitch;if('fy'in o)fy=o.fy;if(o.p)pos.set(o.p[0],fy,-o.p[1]);first=true},info:r.info,stop:()=>{r.setAnimationLoop(null);frameOff=true}};
 // draw everything once behind the loading screen, so nothing has to be prepared in the middle of play
 step(.016,0);for(const z of zones){z.g.visible=true;for(const h of z.g.children)h.visible=true}comp.render();step(.016,.02);draw();quick=false;ready0();
 (async()=>{for(const[i,z]of[[2,'alley'],[1,'tower'],[3,'river']]){await open_(PACKS[i],()=>{});await world(z);if(z==='alley')ready=true;if(z==='river')BOX.splice(BOX.indexOf(gate),1);await shoot(z);drawMap();nav()}all=true;populate()})().catch(e=>console.error(e));
 let t=performance.now();r.setAnimationLoop(n=>{const ms=n-t;t=n;tickFps(ms);const dt=Math.min(.05,ms/1000);if(hitstop>0){hitstop-=dt}const k=hitstop>0?.06:cine.slow>0?.35:1;if(cine.slow>0)cine.slow-=dt;gt+=dt*k;step(dt*k,gt);draw();if(started&&ms<250)adapt(ms)});
"""+m[b:]
R("import {load} from './store.js';","import {load} from './store.js';") 
m=m.replace("ما تحمّل الزقاق. حدّث الصفحة وجرّب مرة تانية.","ما تحمّلت المدينة. حدّث الصفحة وجرّب مرة تانية.")
open('city/main.js','w').write(m)
b=open('bundle.py').read()
b=b.replace("['hero.glb','t/signs.webp']","['hero.glb','herolod.bin','t/signs.webp']").replace(".replace('TOTALBYTES',str(tot))",".replace('TOTALBYTES',str(tot)).replace('//GAME',open('city/game.js').read())")
open('bundle.py','w').write(b)

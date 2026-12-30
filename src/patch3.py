s=open('game.v1.js').read();m=open('city/main.js').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:70],s.count(a));s=s.replace(a,b)
def M(a,b,n=1):
    global m
    assert m.count(a)==n,(a[:70],m.count(a));m=m.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# ---- characters: rim flash and a dissolve with a burning edge
cut("q.fragmentShader='varying vec3 vWw;uniform float gh;","};m.customProgramCacheKey","""q.fragmentShader='varying vec3 vWw;uniform float gh;uniform vec3 fl;\\n'+AIR+q.fragmentShader.replace('#include <opaque_fragment>',`float rm_=pow(max(1.-abs(dot(normal,normalize(vViewPosition))),.0001),2.2);vec3 eg=vec3(0.);
if(gh>.01){vec3 q=vWw*7.;float n=fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584))))*.35+.65*(.5+.5*sin(q.x+2.*sin(q.y*1.3-uT*2.))*sin(q.z+q.y-uT));float e=n-gh+rm_*.55;if(e<0.)discard;eg=vec3(.32,.12,.95)*(smoothstep(.16,0.,e)*.9+rm_*.5)*min(1.,gh*2.);}
outgoingLight=mist(outgoingLight*(1.-gh*.8)+eg+fl*(.10+2.2*rm_),cameraPosition,vWw);
#include <opaque_fragment>`)""")
R("m.customProgramCacheKey=()=>'char'","m.customProgramCacheKey=()=>'char2'")
# ---- placeholder for look.js right after the fx group exists
R("const dotT=(()=>","//LOOK\nconst dotT=(()=>")
R("const wireG=new T.BufferGeometry();","const wireG0=0;")
cut("wireG.setAttribute('position'","const safeR=","")
s=s.replace("const wireG0=0;","")
# ---- hits
R("t.hp-=am;t.hitT=gt;t.flash=1;const c=tmpC.set(t.pos.x,1.25+t.pos.y,t.pos.z),big=o.heavy||back;burst(c,back?'#c9a8ff':t.shield?'#8fd0ff':'#ffcf9a',big?12:6,big?5:3.2);","t.hp-=am;t.hitT=gt;t.flash=1;const big=o.heavy||back;impact(t,src,big,back?'#b99bff':t.shield?'#8fd0ff':null);")
R("hitstop=big?.075:.03;","hitstop=big?.10:.05;if(big)kick=-4;")
R("if(big&&!t.shield){busy='';once(back?'Hit_Head':'Hit_Chest',1);me.stun=gt+.3}","if(o.down&&!t.shield&&t.hp>0){lunge.t=0;once('Hit_Knockback',1.1,.05);me.stun=gt+1.55;me.ifr=gt+1.7}else if(!t.shield&&(big||gt>(me.stag||0))){me.stag=gt+1.1;busy='';swing=null;once(big?'Hit_Head':'Hit_Chest',big?.85:1.2,.05);me.stun=gt+(big?.4:.18)}")
R("else if(big||gt>t.stag){t.stag=gt+1.7;","else if(o.down&&t.hp>0){t.stag=gt+2.4;t.swing=null;t.stun=gt+1.75;t.ifr=gt+1.55;t.downP=1;bplay(t,'Hit_Knockback',{once:1,rate:1.1,f:.05});t.one=gt+.76}else if(big||gt>t.stag){t.stag=gt+1.7;")
R("else{bplay(l,'Death01',{once:1,f:.1});","else{bplay(l,l.kb&&Math.hypot(l.kb.x,l.kb.z)>4?'Hit_Knockback':'Death01',{once:1,f:.06});")
# push is set before the death check, so a last blow can throw the body
R(" if(t===me){hurtV=1;stopHold();"," if(o.push&&src){const a=Math.atan2(t.pos.x-src.pos.x,t.pos.z-src.pos.z);t.kb={x:Math.sin(a)*o.push,z:Math.cos(a)*o.push}}\n if(t===me){hurtV=1;stopHold();")
R(" if(o.push&&src){const a=Math.atan2(t.pos.x-src.pos.x,t.pos.z-src.pos.z);t.kb={x:Math.sin(a)*o.push,z:Math.cos(a)*o.push}}\n if(t.hp<=0)"," if(t.hp<=0)")
# ---- four different blows in a chain, then a throw
cut("function strike(heavy){","const rollDown=","""const BLOW=[{a:'Punch_Jab',r:1.75,h:.27,e:.52,d:6.5,b:'hand_L'},{a:'Punch_Cross',r:1.75,h:.36,e:.66,d:7.5,b:'hand_R'},{a:'Melee_Hook',r:1.12,h:.29,e:.47,d:9,b:'hand_R'},{a:'Sword_Regular_A',r:1.05,h:.24,e:.55,d:12,b:'hand_R',fin:1},{a:'Sword_Dash',r:1.05,h:.32,e:.80,d:17,b:'hand_R',fin:1}];
function strike(heavy){stopHold();queued=false;const t=aimT&&flat2(aimT.pos,pos)<(heavy?5:4.2)?aimT:lockOn(heavy?4.6:3.6);if(gt-comboT>1.25)combo=0;const B=heavy?BLOW[4]:BLOW[combo%4];combo=heavy?0:combo+1;comboT=gt;if(t)yaw=Math.atan2(t.pos.x-pos.x,t.pos.z-pos.z);else if(Math.hypot(mv.x,mv.y)>.3)yaw=Math.atan2(mv.x,mv.y)+camYaw;
 const unaware=t&&!t.foe&&t.state!=='chase'&&facing(t,me)<-.1,cut=me.inv>gt;swing={t:gt,at:gt+B.h/B.r,end:gt+B.e/B.r,heavy:!!B.fin,dmg:B.d,tgt:t,back:t&&(unaware||cut&&facing(t,me)<.6),done:false};once(B.a,B.r,.05);SFX.swing(pos);noise(me,heavy?10:6);trail(me,B.b,me.inv>gt?'#9a7bff':B.fin?'#ffd2a0':'#cfd8ff',(B.h+.08)/B.r,B.fin?.12:.075);
 if(t){const d=flat2(t.pos,pos);if(d>1.05){lunge.t=swing.at;lunge.v=Math.min(12,(d-.98)/(swing.at-gt))}}else{lunge.t=swing.at;lunge.v=B.fin?3.2:1.5}me.inv=Math.min(me.inv,swing.at)}
""")
R("hurt(e,swing.dmg,me,{heavy:swing.heavy,back:swing.back&&e===swing.tgt,push:swing.heavy?5:1.5})","hurt(e,swing.dmg,me,{heavy:swing.heavy,down:swing.heavy,back:swing.back&&e===swing.tgt,push:swing.heavy?6.5:1.8})")
R("if(n){if(swing.back)toast('غدرة','good')}else kick=1}","if(n){if(swing.back)toast('غدرة','good')}else kick=1}")
R("if(me.glow>4){me.shield=true;}else me.shield=false}","if(me.glow>4&&!busy)me.shield=true;else if(me.glow<=4)me.shield=false}")
# ---- casting
R("const c=TYPES[P.t].c;burst(tmpC.set(at.x,1.2+at.y,at.z),c,10,2.4,.16,.6,1);ring(at,c,2.2);SFX.cast(at);","const c=TYPES[P.t].c;SFX.cast(at);")
R("if(dir!=null&&id!=='coat'&&id!=='crow')e.yaw=dir;","if(dir!=null&&id!=='coat'&&id!=='crow')e.yaw=dir;if(id!=='wire')castLook(e,id,7*Math.max(.8,k));")
R("once('Punch_Cross',.9,.05);lunge.t=gt+.38;lunge.v=L/.38}","once('Sword_Dash',1.15,.05);lunge.t=gt+.38;lunge.v=L/.38}");R("bplay(e,'Punch_Cross',{once:1,rate:.9,f:.05})}e.fist","bplay(e,'Sword_Dash',{once:1,rate:1.15,f:.05})}e.fist")
R("const pa=wireG.attributes.position;pa.setXYZ(0,at.x,1.3+at.y,at.z);","")
R("if(t===me){busy='';swing=null}pa.setXYZ(1,t.pos.x,1.2,t.pos.z);hurt(t,6*k,e,{})}else{const f=ray(at.x,at.z,at.x+dx*14,at.z+dz*14,0);pa.setXYZ(1,at.x+dx*14*f,1.2,at.z+dz*14*f);","if(t===me){busy='';swing=null}castLook(e,id,0,t);hurt(t,6*k,e,{})}else{const f=ray(at.x,at.z,at.x+dx*14,at.z+dz*14,0);wireS.p.set(at.x+dx*14*f,1.1,at.z+dz*14*f);castLook(e,id,0,null);")
R("pa.needsUpdate=true;wireL.visible=true;wireT=.35;if(e===me)once('Spell_Simple_Shoot',1,.05);else bplay(e,'Spell_Simple_Shoot',{once:1,f:.05})}","if(e===me)once('OverhandThrow',2.1,.05);else bplay(e,'OverhandThrow',{once:1,rate:2.1,f:.05})}")
R("if(id==='step'){const D=tgt?flat2(tgt.pos,at):15,","if(id==='step'){const D=far||(tgt?flat2(tgt.pos,at):13),")
R("function cast(e,id,dir,tgt){","function cast(e,id,dir,tgt,far){")
R("t:gt,n:0,by:e,k});if(e===me)once('Spell_Simple_Shoot',1,.05)","t:gt,n:0,by:e,k,fx:at.x,fz:at.z});if(e===me)once('Spell_Simple_Shoot',1,.05)")
R("const tryCast=(i,dir)=>{","const tryCast=(i,dir,far)=>{")
R("cast(me,id,dir,id==='step'?t:null);hud(true)}","cast(me,id,dir,id==='step'&&!far?t:null,far);hud(true)}")
R("ring(o.pos,'#ff7a5c',3.4);","fistLand(o);");R("hurt(o,f.dmg,e,{heavy:true,push:9})","hurt(o,f.dmg,e,{heavy:true,down:true,push:10})")
# decoy leaves footprints that walk away by themselves
R("ring(d.p,'#7ff0c0',1.6,.4);hiss(900,.9,.1,.4*near01(d.p));","const a_=Math.atan2(d.p.x-d.fx,d.p.z-d.fz),K=Math.min(1,n/6),s_=n%2?.14:-.14;stamp(shoes,d.fx+(d.p.x-d.fx)*K+Math.cos(a_)*s_,d.fz+(d.p.z-d.fz)*K-Math.sin(a_)*s_,.30,.52,a_+Math.PI,1.9,1);dome({x:d.fx+(d.p.x-d.fx)*K,z:d.fz+(d.p.z-d.fz)*K},.9,.35);hiss(900,.9,.1,.4*near01(d.p));")
R("ring(d.p,'#7ff0c0',4,.5);burst(tmpC.set(d.p.x,.8,d.p.z),'#7ff0c0',12,4);","dome(d.p,4.2,.8);dome(d.p,2.6,.55);for(let i=0;i<14;i++)spray(v2.set(d.p.x,.1,d.p.z).clone(),i*.45,1,5,white,{up:3.4});")
# ---- others: swings
R("bplay(b,hv?'Punch_Cross':'Punch_Jab',{once:1,rate:hv?.5:.62,f:.1});","const cl=hv?'Sword_Dash':Math.random()<.5?'Melee_Hook':'Punch_Jab';bplay(b,cl,{once:1,rate:hv?.46:cl==='Melee_Hook'?.62:.60,f:.1});b.swing.bone=cl==='Punch_Jab'?'hand_L':'hand_R';")
R("else{SFX.swing(b.pos);const d=flat2(b.pos,w.t.pos);","else{SFX.swing(b.pos);trail(b,w.bone||'hand_R',w.heavy?'#ff7a4a':'#cfd8ff',.12,.09);const d=flat2(b.pos,w.t.pos);")
R("{heavy:w.heavy,push:w.heavy?4:1}","{heavy:w.heavy,down:w.heavy,push:w.heavy?6:1.4}")
R("else if(gt<b.stun){b.spd=0;if(gt>b.one)bplay(b,'Idle_Loop')}","else if(gt<b.stun){b.spd=0;if(gt>b.one){if(b.downP){b.downP=0;bplay(b,'LayToIdle',{once:1,rate:1.7,f:.08});b.one=gt+.88}else bplay(b,'Idle_Loop')}}")
R("bplay(b,'Spell_Simple_Shoot',{once:1,rate:.6,f:.1})}break","bplay(b,id==='fist'?'Sword_Dash':'Spell_Simple_Shoot',{once:1,rate:id==='fist'?.42:.6,f:.1})}break")
# silhouettes through walls
R("b.mark=mkSpr('#8fd0ff',1.1,false);b.mark.scale.set(.8,2.1,1);b.mark.visible=false;","b.mark=null;g.traverse(o=>{if(o.isSkinnedMesh)b.src=o});{const q=new T.SkinnedMesh(b.src.geometry,xrayM);q.bind(b.src.skeleton,b.src.bindMatrix);q.frustumCulled=false;q.visible=false;q.renderOrder=8;b.src.parent.add(q);b.mark=q}")
R("if(b.mark.visible){b.mark.position.set(b.pos.x,1.1,b.pos.z);b.mark.material.opacity=.4+.2*Math.sin(gt*6)}","")
R("u.fl.value.setRGB(.22,.1,.06).multiplyScalar(b.flash)","u.fl.value.setRGB(1.1,.52,.26).multiplyScalar(b.flash);if(b===aimT)u.fl.value.add(tC.setRGB(.10,.05,.02));if(reveal)u.fl.value.add(tC.setRGB(.02,.10,.26))")
R("u.fl.value.setRGB(.2,.07,.045).multiplyScalar(me.flash)","u.fl.value.setRGB(.9,.28,.16).multiplyScalar(me.flash)")
R("(.05,.12,.2)","(.10,.26,.5)");R("me.inv>gt?.72:0","me.inv>gt?.80:0")
# ---- objects on the ground
cut("const orbs=[];function mkOrb(","let nextPow=0","""const orbs=[];function mkOrb(kind,p,id,only){const pw=kind==='power',q=pw?relicObj(id,TYPES[POW[id].t].c):RELIC.medal.clone(),o={kind,id,p:p.clone(),q,only,t:rnd(0,6)};if(!pw)q.scale.setScalar(.17);q.position.set(p.x,0,p.z);fx.add(q);orbs.push(o);return o}
const rmOrb=o=>{const i=orbs.indexOf(o);if(i>=0)orbs.splice(i,1);fx.remove(o.q);if(o.kind==='power')for(let k=0;k<6;k++)puff(o.p.x+rnd(-.3,.3),1+rnd(-.3,.3),o.p.z+rnd(-.3,.3),TYPES[POW[o.id].t].c,{a:.35,s1:1.2,l:.6})};
""")
cut(" for(const o of orbs){o.q.position.y="," for(const o of parts)if"," lookStep(dt);aimStep(dt);for(const o of orbs){const d=flat2(o.p,cam.position);o.q.visible=d<60;if(d>60)continue;if(o.kind==='power'){const u=o.q.userData;u.o.position.y=1.02+Math.sin(gt*1.8+o.t)*.07;u.o.rotation.y=gt*.9+o.t;u.b.rotation.y=Math.atan2(cam.position.x-o.p.x,cam.position.z-o.p.z);u.b.material.uniforms.k.value=.42+.10*Math.sin(gt*2+o.t);u.b.visible=d>1.2}else{o.q.position.y=.5+Math.sin(gt*2+o.t)*.06;o.q.rotation.y=gt*2.2+o.t}}\n")
R(" if(wireT>0){wireT-=dt;wireL.material.opacity=wireT/.35;if(wireT<=0)wireL.visible=false}","")
R("ring(pos,h.c||'#ffb45c',3);","ring(pos,h.c||'#ffb45c',2.4);")
# ---- aiming with the power button
cut("// aim a power by dragging its button","// ---------- frames per second","""// hold a power to see its shape on the ground, drag to turn it, let go to use it
let aimT=null;const aimStep=dt=>{aimT=started&&!me.dead?(foe||lockOn(7.5,-.2)):null;const id=me.powers[aimS.i],shaped=aimS.on&&id&&id!=='coat'&&id!=='crow'&&!me.dead&&!sheetOn;if(aimT){ret.visible=!shaped||id!=='step';ret.position.set(aimT.pos.x,.06+aimT.pos.y,aimT.pos.z);const h=foe===aimT;reticle.uniforms.col.value.set(h?'#ff5a3a':'#ffe0b0');reticle.uniforms.k.value+=((h?1.1:.55)-reticle.uniforms.k.value)*Math.min(1,dt*9);const q=1+.10*Math.max(0,1-(gt-comboT)*5);ret.scale.setScalar(q)}else{reticle.uniforms.k.value*=Math.exp(-dt*12);if(reticle.uniforms.k.value<.03)ret.visible=false}
 lane.visible=shaped;land.visible=shaped&&id==='step';if(!shaped)return;const c=TYPES[POW[id].t].c,L=id==='fist'?7*Math.max(.8,eff(me,id)):id==='wire'?14:4+11*aimS.far;if(!aimS.drag){const t=lockOn(id==='fist'?8:15,.2);aimS.dir=t?Math.atan2(t.pos.x-pos.x,t.pos.z-pos.z):camYaw+Math.PI}const f=ray(pos.x,pos.z,pos.x+Math.sin(aimS.dir)*L,pos.z+Math.cos(aimS.dir)*L,.1),l=Math.max(1,L*f);lane.position.set(pos.x,.07+pos.y,pos.z);lane.rotation.y=aimS.dir;lane.scale.set(id==='fist'?1.7:id==='wire'?.7:.5,1,l);laneM.uniforms.L.value=l;laneM.uniforms.mode.value=id==='fist'?0:1;laneM.uniforms.col.value.set(c);laneM.uniforms.k.value=(me.cd[id]||0)>gt||me.glow<POW[id].cost?.3:1.15;if(land.visible){land.position.set(pos.x+Math.sin(aimS.dir)*l,.08,pos.z+Math.cos(aimS.dir)*l);land.scale.setScalar(3.4/.84*.5);land.material.uniforms.k.value=1}if(speed<.6&&!busy)yaw=angle(yaw,aimS.dir,1-Math.exp(-dt*10))};
for(let i=0;i<5;i++){const b=$('p'+i);let id=null,x0,y0;b.addEventListener('pointerdown',e=>{e.preventDefault();if(editing||!canAct())return;id=e.pointerId;x0=e.clientX;y0=e.clientY;b.classList.add('dn');Object.assign(aimS,{on:true,i,drag:false,far:.8});try{b.setPointerCapture(id)}catch(q){}});b.addEventListener('pointermove',e=>{if(e.pointerId!==id)return;const x=e.clientX-x0,y=e.clientY-y0,d=Math.hypot(x,y);if(d>16||aimS.drag){aimS.drag=true;aimS.dir=Math.atan2(x,y)+camYaw;aimS.far=clamp((d-16)/85,0,1)}});const up=e=>{if(e.pointerId!==id)return;id=null;b.classList.remove('dn');const P=me.powers[i],sh=P&&P!=='coat'&&P!=='crow';if(e.type==='pointerup')tryCast(i,sh&&aimS.drag?aimS.dir:null,P==='step'&&aimS.drag?4+11*aimS.far:0);aimS.on=aimS.drag=false};b.addEventListener('pointerup',up);b.addEventListener('pointercancel',up);b.addEventListener('keydown',e=>{if(e.key==='Enter')tryCast(i)})}
""")
# ---- HUD buttons carry the object itself
R("b.innerHTML=svg(POW[id].i)+'<em></em>'","b.innerHTML=`<img src=\"${IMG['s_'+id]}\" alt=\"\"><em></em>`")
# ---- the case
R("},ico=id=>`<span class=\"ico\"" if False else "ico=id=>`<span class=\"ico\" style=\"--c:${TYPES[POW[id].t].c}\">${svg(POW[id].i)}</span>`","ico=id=>`<span class=\"ico\" style=\"--c:${TYPES[POW[id].t].c}\"><img src=\"${IMG['s_'+id]}\" alt=\"\"></span>`")
R("const btn=(t,fn,c='')=>","""const card=(id,lab,fn,small)=>{const b=el('button','card',`<span class="art"><img src="${IMG[id]}" alt=""></span><b>${POW[id].n}</b>${chip(POW[id].t)}<small>${small||POW[id].d}</small><u>${lab}</u>`);b.style.setProperty('--c',TYPES[POW[id].t].c);b.onclick=fn;return b},deal=a=>{const d=el('div','deal');a.forEach((c,i)=>{c.style.animationDelay=i*.09+'s';d.append(c)});return d};
const btn=(t,fn,c='')=>""")
R("l.powers.map(id=>row(id,'',()=>{closeSheet();gain(id)},'خودها')),{close:false,cls:'win'})","[deal(l.powers.map(id=>card(id,'خودها',()=>{closeSheet();gain(id)})))],{close:false,cls:'win wide'})")
R("[row(id),el('hr'),...me.powers.map((q,i)=>row(q,'',()=>{me.powers[i]=id;mkOrb('power',V(pos.x+Math.sin(yaw)*1.3,0,pos.z+Math.cos(yaw)*1.3),q);closeSheet();buttons();save()},'اتركها'))],{onclose:","[deal(me.powers.map((q,i)=>card(q,'اتركها',()=>{me.powers[i]=id;mkOrb('power',V(pos.x+Math.sin(yaw)*1.3,0,pos.z+Math.cos(yaw)*1.3),q);closeSheet();buttons();save()})))],{cls:'wide',onclose:")
R("me.powers.map(id=>row(id,'',()=>{closeSheet();stash(p,id)},'خبّيها')))","[deal(me.powers.map(id=>card(id,'خبّيها',()=>{closeSheet();stash(p,id)})))],{cls:'wide'})")
cut("const boxScreen=()=>{","const recScreen=","""const BAR={crow:[0,5,1,3],coat:[4,1,4,2],fist:[5,3,1,5],wire:[2,5,3,4],step:[2,4,2,3]},BN=['الضرر','المدى','الهدوء','السرعة'];let boxSel='p0';
const boxScreen=()=>{const ok=!started||safe(pos),w=$('sheet'),k=boxSel[0],i=+boxSel.slice(1),id=k==='p'?me.powers[i]:k==='c'?caches[i]?.id:null;sheetOn=true;mv={x:0,y:0,l:0};lockRun=false;st.classList.remove('lock');
 const slot=(key,inner,cls='',cap='')=>`<button class="slot ${cls} ${boxSel===key?'sel':''}" data-k="${key}">${inner}${cap?`<i>${cap}</i>`:''}</button>`,pic=q=>`<img src="${IMG[q]}" alt="${POW[q].n}">`;
 const mine=[0,1,2,3,4].map(n=>n>=slots()?slot('l'+n,'','shut',`${[10,20,30][n-2]} قدرة`):slot('p'+n,me.powers[n]?pic(me.powers[n]):'',me.powers[n]?'':'none',`زر ${n+1}`)).join(''),hid=[0,1,2].map(n=>slot('c'+n,caches[n]?pic(caches[n].id):'',caches[n]?'':'none',caches[n]?place(caches[n]):'فاضي')).join(''),sh=Math.min(3,SAVE_.shards),med=`<button class="medal ${boxSel==='m0'?'sel':''}" data-k="m0"><img src="${IMG.medal}" alt="" class="dim"><img src="${IMG.medal}" alt="" style="--n:${sh*120}deg"><i>${SAVE_.shards} / 3 قطع</i></button>`;
 let show;if(id){const P=POW[id],t=TYPES[P.t];show=`<div class="stage" style="--c:${t.c}"><img src="${IMG[id]}" alt=""></div><div class="info"><h3>${P.n}</h3><p class="kind">${chip(P.t)} · ${P.cost} وهج · بترجع بعد ${P.cd} ثانية</p><p>${P.d}</p><p class="bad">${P.bad}</p><div class="bars" style="--c:${t.c}">${BN.map((n,j)=>`<span>${n}</span><em>${'<b></b>'.repeat(BAR[id][j])}${'<s></s>'.repeat(5-BAR[id][j])}</em>`).join('')}</div><p class="kind">قوتها معك ${Math.round(eff(me,id)*100)}%${k==='c'?` · مخبّاية ب${place(caches[i])}`:''}</p></div>`}
 else if(k==='m')show=`<div class="stage" style="--c:#ffb45c"><img src="${IMG.medal}" alt=""></div><div class="info"><h3>ساعة مكسورة</h3><p>كل 3 قطع بيتركبوا لساعة كاملة، وبتعطيك قدرة عشوائية.</p><p class="kind">بتلاقي القطع بالشوارع، وبيطلعلك وحدة كل ما تنغلب.</p></div>`;
 else show=`<div class="stage" style="--c:#6a5a80"></div><div class="info"><h3>${k==='l'?'خانة مقفولة':k==='c'?'مخبأ فاضي':'خانة فاضية'}</h3><p>${k==='l'?`بتنفتح لما تجمع ${[10,20,30][i-2]} قدرة بحياتك. صرت جامع ${SAVE_.total}.`:k==='c'?'دوّر على علامة مربعة صغيرة بزوايا المدينة، وخبّي قدرة فيها. اللي بالمخبأ ما بيروح إذا انغلبت.':'دوّر على غرض طاير جوّا عمود ضو، أو خود وحدة من حدا بتغلبه.'}</p></div>`;
 w.innerHTML=`<div class="case"><div class="cn a"></div><div class="cn b"></div><div class="cn c"></div><div class="cn d"></div><div class="top"><h2>صندوق القدرات</h2><span>نوعك ${chip(me.origin)}</span><button class="x2" aria-label="سكّر"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div><div class="show">${show}<div class="do"></div></div><div class="tray"><h4>معي</h4><div class="line five">${mine}</div><h4>مخابئي</h4><div class="line">${hid}${med}</div></div></div>`;w.style.display='grid';
 for(const b of w.querySelectorAll('[data-k]'))b.onclick=()=>{boxSel=b.dataset.k;tone(620,820,.07,.08,'triangle');boxScreen()};w.querySelector('.x2').onclick=closeSheet;const D=w.querySelector('.do');
 if(k==='p'&&id&&me.powers.length>1){const n=(i+1)%me.powers.length;D.append(btn(`بدّلها مع زر ${n+1}`,()=>{[me.powers[i],me.powers[n]]=[me.powers[n],me.powers[i]];boxSel='p'+n;save();buttons();boxScreen()}))}
 if(k==='m'){const can=SAVE_.shards>=3,b=btn(can?(ok?'ركّب الساعة':'بالمنطقة الآمنة بس'):`ناقصك ${3-SAVE_.shards}`,()=>{SAVE_.shards-=3;closeSheet();const rest=PK.filter(p=>!me.powers.includes(p)),g=pick(rest.length?rest:PK);gain(g);if(!sheetOn){boxSel='p'+Math.max(0,me.powers.indexOf(g));boxScreen()}},can&&ok?'main':'');b.disabled=!(can&&ok);D.append(b)}};
""")
R("const spotted=b=>","const IMG={};\nconst spotted=b=>")
# ---- engine side
M("+(foe?.5:0))*(cine.on?.8:1)","+(foe?-.12:0)+(aimS.on?-.55:0))*(cine.on?.72:1)")
M("sh=.42;","sh=.42+(foe||aimS.on?.20:0);")
M("-(cine.on?8:0)+kick","-(cine.on?10:0)-(aimS.on?6:0)+kick")
M("if(trauma>0){","cam.position.x+=jolt.x;cam.position.z+=jolt.z;if(trauma>0){")
M("play(holding?'Crouch_Idle_Loop':'Idle_Loop',.2)","play(holding?'Fixing_Kneeling':'Idle_Loop',.2)")
M("else if(!move)play('Idle_Loop',.25);","else if(me.shield)play('Idle_Shield_Loop',.12);else if(!move)play('Idle_Loop',.25);")
M("mix.addEventListener('finished',e=>{if(e.action===cur&&!me.dead)busy=''})","mix.addEventListener('finished',e=>{if(e.action!==cur||me.dead)return;if(busy==='Hit_Knockback')once('LayToIdle',1.9,.08);else busy=''})")
M("lod=new Uint32Array(await(await bytes('herolod.bin')).arrayBuffer());","lod=new Uint32Array(await(await bytes('herolod.bin')).arrayBuffer());for(const k of files.keys())if(k.startsWith('ui/')){const n=k.slice(3).split('.')[0],u=URL.createObjectURL(new Blob([await bytes(k)],{type:k.endsWith('woff2')?'font/woff2':'image/webp'}));IMG[n]=u;if(n==='kufi'){const f=new FontFace('Kufi',`url(${u})`,{weight:'700'});await f.load().then(()=>document.fonts.add(f)).catch(()=>{})}else document.documentElement.style.setProperty('--'+n,`url(${u})`)}for(const k of['hit','roll','crouch'])$(k).innerHTML=`<img src=\"${IMG['i_'+k]}\" alt=\"\">`;{const pg=new T.PMREMGenerator(r);await loadRelics(pg.fromScene(new RoomEnvironment(),.03).texture)}")
M("import {load} from './store.js';","import {load} from './store.js';\nimport {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';")
if "'2'" : pass
# prepare every relic and effect once during loading
M("comp.render();step(.016,.02);","const warm=[];for(const id of PK){const o=relicObj(id,'#fff');o.position.set(pos.x-2,0,pos.z);fx.add(o);warm.push(o)}{const o=RELIC.medal.clone();o.position.set(pos.x-2,1,pos.z);fx.add(o);warm.push(o)}const hid=[];fx.traverse(o=>{if(!o.visible){o.visible=true;hid.push(o)}});for(const b of bots){b.g.visible=true;b.mark.visible=true}dropG.count=1;comp.render();dropG.count=0;for(const o of hid)o.visible=false;for(const b of bots){b.g.visible=false;b.mark.visible=false}for(const o of warm)fx.remove(o);step(.016,.02);")
open('city/game.js','w').write(s);open('city/main.js','w').write(m)
b=open('bundle.py').read()
if 'look.js' not in b:
    b=b.replace("open('city/game.js').read())","open('city/game.js').read().replace('//LOOK',open('city/look.js').read()))").replace("'herolod.bin','t/signs.webp']","'herolod.bin','t/signs.webp']+[f'{k}.glb' for k in 'crow coat fist wire step medal'.split()]+sorted('ui/'+f for f in os.listdir('site/ui'))")
    open('bundle.py','w').write(b)

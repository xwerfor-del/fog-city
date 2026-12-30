const {chromium}=require('/opt/npm-tools/node_modules/playwright'),fs=require('fs');(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:844,height:390}});p.on('console',m=>/Driver/.test(m.text())||console.log(m.text().slice(0,600)));p.on('pageerror',e=>console.log('ERR',e.message));
await p.route('https://cdn.jsdelivr.net/npm/three@*/**',r=>{const u=r.request().url().replace(/.*three@[^/]+/,'node_modules/three');r.fulfill({body:fs.readFileSync(u),contentType:'text/javascript'})});
await p.goto('http://127.0.0.1:8124/alley/out/');await p.waitForFunction(()=>window.__g,null,{timeout:200000});await p.evaluate(()=>{__g.stop();__g.enter()});await p.waitForFunction(()=>__g.ready(),null,{timeout:300000});
const wk=(o,k,n,run)=>p.evaluate(([o,k,n,run])=>{if(o)__g.set(o);window.T=window.T||9;if(run)dispatchEvent(new KeyboardEvent('keydown',{code:'ShiftLeft'}));dispatchEvent(new KeyboardEvent('keydown',{code:k}));for(let i=0;i<n;i++)__g.step(1/30,(T+=1/30));dispatchEvent(new KeyboardEvent('keyup',{code:k}));dispatchEvent(new KeyboardEvent('keyup',{code:'ShiftLeft'}));return[__g.pos.x.toFixed(1),__g.pos.y.toFixed(1),(-__g.pos.z).toFixed(1),document.getElementById('use').style.display]},[o,k,n,run]);
console.log('avenue to river',await wk({p:[0,-41],fy:0,camYaw:3.1416},'KeyW',400,1));
console.log('over the bridge',await wk({p:[0,-72],camYaw:3.1416},'KeyW',420,1));
console.log('off bridge side',await wk({p:[0,-90],camYaw:3.1416},'KeyA',300,1));
console.log('off embankment',await wk({p:[20,-70],camYaw:3.1416},'KeyW',300,1));
console.log('off quay',await wk({p:[-28,-116],camYaw:0},'KeyW',300,1));
console.log('harbour west',await wk({p:[-28,-130],camYaw:0},'KeyA',300,1));
console.log('tower door',await wk({p:[0,-115],camYaw:3.1416},'KeyW',200));
await p.evaluate(()=>document.getElementById('use').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true})));await p.waitForTimeout(1500);console.log('up',await wk(null,'KeyX',3));
console.log('gallery edge',await wk(null,'KeyW',200,1),'side',await wk(null,'KeyD',200,1),'round',await wk(null,'KeyS',400,1));
await p.evaluate(()=>{__g.set({p:[0,-119.4],fy:34,camYaw:3.14});});console.log('back at door',await wk(null,'KeyX',3));
await p.evaluate(()=>document.getElementById('use').dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true})));await p.waitForTimeout(1500);console.log('down',await wk(null,'KeyX',3));await b.close()})()

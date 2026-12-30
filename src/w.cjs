const {chromium}=require('/opt/npm-tools/node_modules/playwright'),fs=require('fs');(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await b.newPage({viewport:{width:390,height:780},hasTouch:true});p.on('console',m=>/Driver/.test(m.text())||console.log(m.text().slice(0,900)));p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('FAIL',r.url()));
await p.route('https://cdn.jsdelivr.net/npm/three@*/**',r=>{const u=r.request().url().replace(/.*three@[^/]+/,'node_modules/three');r.fulfill({body:fs.readFileSync(u),contentType:'text/javascript'})});
await p.goto('http://127.0.0.1:8124/alley/out/');await p.waitForFunction(()=>window.__g,{timeout:200000});await p.waitForTimeout(500);await p.screenshot({path:'l.png'});await p.click('#go',{timeout:60000});await p.waitForTimeout(3000);
console.log('overlay gone',await p.evaluate(()=>{__g.stop();return !document.getElementById('load')}));
const sim=(o,keys,n)=>p.evaluate(([o,keys,n])=>{__g.set(o);for(const k of keys)dispatchEvent(new KeyboardEvent('keydown',{code:k}));let mx=0;for(let i=0;i<n;i++){__g.step(1/30,i/30)}for(const k of keys)dispatchEvent(new KeyboardEvent('keyup',{code:k}));return [__g.pos.x.toFixed(2),(-__g.pos.z).toFixed(2),'cam',__g.cam.position.toArray().map(v=>v.toFixed(2)).join()]},[o,keys,n]);
console.log('forward 40s',await sim({p:[.3,2.2],camYaw:0,yaw:3.14},['KeyW'],1200));
console.log('back',await sim({p:[.3,2.2],camYaw:0},['KeyS'],300));
console.log('into left wall',await sim({p:[0,8],camYaw:0},['KeyA'],200));
console.log('into room door',await sim({p:[0,13.5],camYaw:0},['KeyA'],100));
console.log('room far wall',await sim({p:[-4,13.2],camYaw:0},['KeyA'],300));
console.log('window closed?',await sim({p:[-1,16.5],camYaw:0},['KeyA'],200));
console.log('niche',await sim({p:[1,22.5],camYaw:0},['KeyD'],300));
await p.click('#roll');console.log('roll',await sim({p:[0,33],camYaw:0,yaw:3.14},[],45));
await p.evaluate(()=>{__g.set({p:[.1,17],camYaw:.15,yaw:3.0,pitch:.1});dispatchEvent(new KeyboardEvent('keydown',{code:'KeyW'}));for(let i=0;i<40;i++)__g.step(1/30,5+i/30);__g.draw()});await p.screenshot({path:'w.png',timeout:90000});await b.close()})()

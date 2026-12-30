const L=require('./lib.cjs');(async()=>{const{b,p}=await L.open({save:{g:{powers:['crow','fist'],caches:[],shards:2,total:12,wins:2,losses:1,streak:0,play:900,origin:'force',news:[],hint:9}}});const ev=(f,a)=>p.evaluate(f,a);
await ev(()=>{const D0=Date.now;const e=Math.ceil(D0()/6e5)*6e5+2e5;window.cl=0;Date.now=()=>e+cl;__g.enter();run(5);__g.E().bots.forEach(b=>b.on=false)});let n=0;const S=async(k=14)=>{await ev(async k=>{await __g.probeRun();run(20);for(let i=0;i<k;i++){__g.draw();await new Promise(r=>setTimeout(r,30));run(1)}__g.draw()},k);await p.waitForTimeout(300);await p.screenshot({path:'c'+(n++)+'.png'})};
const at=async(x,z,a,pt,fy)=>{await ev(([x,z,a,pt,fy])=>{__g.set({p:[x,-z],yaw:a+Math.PI,camYaw:a,pitch:pt??.03,fy:fy||0});run(25)},[x,z,a,pt,fy||0]);await S()};
await at(-150,-118,1.9);await at(166,-148,1.2,-.25);await at(0,-49,0,0);await at(0,118.6,0.5,.05,34);console.log(await ev(()=>{const I=__g.info;I.autoReset=false;I.reset();__g.draw();const R=[I.render.calls,I.render.triangles];I.autoReset=true;return R}));
await ev(()=>{__g.set({p:[-56,-90],fy:0});run(3);__g.cityMap()});await S();await ev(()=>document.querySelector('.x2').click());
await at(-56,92,3.0,.05);
// timing of the parts that run on the processor
console.log(await ev(()=>{__g.set({p:[118,-60],fy:0,camYaw:0});__g.E().bots.forEach(b=>{b.on=true;b.pos.set(118+Math.random()*20,0,60+Math.random()*20)});run(30);let t=performance.now();run(300);const a=(performance.now()-t)/300;t=performance.now();for(let i=0;i<200;i++)__g.cull(__g.cam);return[a.toFixed(2),((performance.now()-t)/200).toFixed(2),__g.chunks.length,JSON.stringify(__g.E().bots.map(b=>[b.state,b.pos.x|0,b.pos.z|0]))]}));
await b.close()})()

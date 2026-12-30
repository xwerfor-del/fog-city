const L=require('./lib.cjs');(async()=>{const{b,p}=await L.open({save:{g:{powers:['crow','fist'],caches:[],shards:2,total:12,wins:2,losses:1,streak:0,play:900,origin:'force',news:[],hint:9}}});const ev=(f,a)=>p.evaluate(f,a);
await ev(()=>{__g.enter();run(5);__g.E().bots.forEach(b=>b.on=false)});let n=0;const S=async()=>{await ev(async()=>{for(let i=0;i<14;i++){__g.draw();await new Promise(r=>setTimeout(r,30));run(1)}__g.draw()});await p.waitForTimeout(300);await p.screenshot({path:'c'+(n++)+'.png'});console.log(await ev(()=>{const I=__g.info;I.autoReset=false;I.reset();__g.draw();const R=[I.render.calls,I.render.triangles];I.autoReset=true;return[...R,__g.pos.x.toFixed(1),__g.pos.y.toFixed(1),__g.pos.z.toFixed(1),__g.opts()?.n].join(' ')}))};
const at=async(x,z,a,pt)=>{await ev(([x,z,a,pt])=>{__g.set({p:[x,-z],yaw:a+Math.PI,camYaw:a,pitch:pt??.03});run(25)},[x,z,a,pt]);await S()};
await at(-150,-118,1.9);await at(150,-116,2.6,-.12);
await at(87,206,0,-.2);
const st=await ev(()=>__g.town.sta.map(q=>[q.foot,q.up]));console.log(JSON.stringify(st));
// station: wait for the train there
await ev(()=>{const q=__g.town.sta[1];__g.set({p:[q.foot[0],-q.foot[1]],yaw:0,camYaw:2.2,pitch:-.05});run(10)});await S();
await ev(()=>{const t=Date.now();let k=0;while(!(__g.trainAt(t+k).st===1&&__g.trainAt(t+k).left<14))k+=200;window.Dn=Date.now;const base=t+k;window.cl=0;Date.now=()=>base+cl;__g.use()});await p.waitForTimeout(1200);await ev(()=>run(10));await S();
await ev(()=>{const q=__g.town.sta[1];const c=__g.cars_[2];__g.set({p:[q.up[0],-c.z],fy:q.py});run(10)});await S();
await ev(()=>{__g.use();run(5)});await S();
await ev(()=>{for(let i=0;i<900;i++){cl+=33.3;run(1,1/30)}});await S();console.log(await ev(()=>[__g.tS.v,__g.tS.st,!!__g.ride]));
await b.close()})()

const L=require('./lib.cjs');(async()=>{const{b,p}=await L.open({save:{g:{powers:['crow','fist'],caches:[],shards:2,total:12,wins:2,losses:1,streak:0,play:900,origin:'force',news:[],hint:9}}});const ev=(f,a)=>p.evaluate(f,a);
await ev(()=>{const D0=Date.now;const e=Math.ceil(D0()/6e5)*6e5+2e5;window.cl=0;Date.now=()=>e+cl;window.go=n=>{for(let i=0;i<n;i++){cl+=33.3;run(1,1/30)}};__g.enter();run(5);__g.E().bots.forEach(b=>b.on=false)});let n=0;const S=async(k=14)=>{await ev(async k=>{await __g.probeRun();run(20);for(let i=0;i<k;i++){__g.draw();await new Promise(r=>setTimeout(r,30));run(1)}__g.draw()},k);await p.waitForTimeout(300);await p.screenshot({path:'c'+(n++)+'.png'})};
const C=()=>ev(()=>{const I=__g.info;I.autoReset=false;I.reset();__g.draw();const R=[I.render.calls,I.render.triangles];I.autoReset=true;return R});
await ev(()=>{__g.set({p:[0,-118.75],yaw:Math.PI,camYaw:0,pitch:.02,fy:34});run(25)});await S();console.log(await C());
await ev(()=>{__g.set({p:[-1.4,-47],yaw:0,camYaw:3.14,fy:0});run(20)});await S();
await ev(()=>{__g.cityMap()});await S();await ev(()=>document.querySelector('.x2').click());
const need=st=>ev(st=>{const t=Date.now();let k=0;while(!(__g.trainAt(t+k).st===st&&__g.trainAt(t+k).left<14))k+=200;cl+=k;run(2)},st);
await need(2);await ev(()=>{__g.dbg.duel=1;__g.E().bots[1].on=true;__g.E().bots[1].hp=100;const q=__g.town.sta[2],c=__g.cars_[2];__g.set({p:[c.x+1,-q.up[1]],fy:q.py});run(6);window.R=[__g.opts()?.n];__g.use();go(5);const b=__g.E().bots.find(b=>b.ride);R.push(!!__g.ride,!!b);go(30)});await S();
console.log(await ev(()=>{const e=__g.E(),b=e.bots.find(b=>b.ride);const out=[...R,b&&b.state,e.me.hp|0];go(400);out.push('after',b.state,b.hp|0,e.me.hp|0,e.me.dead,!!__g.ride,__g.pos.toArray().map(v=>v.toFixed(1)).join(),b.pos.toArray().map(v=>v.toFixed(1)).join());return out}));
// roof then leap
console.log(await ev(()=>{const e=__g.E();e.bots.forEach(b=>{b.on=false;b.ride=false});e.me.dead=0;e.me.hp=100;document.getElementById('sheet').style.display='none';return[!!__g.ride,e.busy]}));
await ev(()=>{const c=__g.cars_[__g.ride.i];__g.pos.x=c.x+Math.sin(c.a)*5.8;__g.pos.z=c.z+Math.cos(c.a)*5.8;run(3);window.o1=__g.opts()?.n;__g.use();run(20);__g.set({camYaw:c.a+2.4,pitch:.12});go(20)});await S();
console.log(await ev(()=>{const c=__g.cars_[__g.ride.i];__g.pos.x=c.x;__g.pos.z=c.z;while(__g.tS.v<5)go(5);go(3);const n=__g.opts()?.n;const y=__g.pos.y;__g.use();const h0=__g.E().me.hp;go(60);return[o1,n,y.toFixed(1),h0|0,__g.E().me.hp|0,!!__g.ride,__g.pos.toArray().map(v=>v.toFixed(1)).join(),__g.E().busy]}));await S();
await b.close()})()

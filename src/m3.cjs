const L=require('./lib.cjs');(async()=>{const{b,p}=await L.open({save:{g:{powers:['crow','fist'],caches:[],shards:2,total:12,wins:2,losses:1,streak:0,play:900,origin:'force',news:[],hint:9}}});const ev=(f,a)=>p.evaluate(f,a);
await ev(()=>{const D0=Date.now;const e=Math.ceil(D0()/6e5)*6e5+2e5;window.cl=0;Date.now=()=>e+cl;__g.enter();run(5);__g.E().bots.forEach(b=>b.on=false)});let n=0;const S=async()=>{await ev(async()=>{for(let i=0;i<14;i++){__g.draw();await new Promise(r=>setTimeout(r,30));run(1)}__g.draw()});await p.waitForTimeout(300);await p.screenshot({path:'c'+(n++)+'.png'})};
const at=async(x,z,a,pt)=>{await ev(([x,z,a,pt])=>{__g.set({p:[x,-z],yaw:a+Math.PI,camYaw:a,pitch:pt??.03});run(25)},[x,z,a,pt]);await S()};
await at(4,24,2.2);await at(-150,-118,1.9);await at(151,-122,2.9,-.12);await at(145,-150,1.2,-.1);
await at(87,202,0,-.35);await at(-213,-70,2.2,-.1);
await ev(()=>{const t=Date.now();let k=0;while(!(__g.trainAt(t+k).st===1&&__g.trainAt(t+k).left<14))k+=200;cl+=k;run(2);const q=__g.town.sta[1];const c=__g.cars_[2];__g.set({p:[q.up[0],-c.z],fy:q.py,camYaw:-2.2});run(10)});await S();
console.log(await ev(()=>{const n=__g.opts()?.n;__g.use();run(5);return[n,!!__g.ride]}));
await ev(()=>{for(let i=0;i<900;i++){cl+=33.3;run(1,1/30)}__g.set({camYaw:__g.cars_[2].a+2.6,pitch:.0});run(8)});await S();console.log(await ev(()=>[__g.tS.v,__g.tS.st,!!__g.ride,__g.opts()?.n]));
await b.close()})()

const L=require('./lib.cjs');(async()=>{const{b,p}=await L.open();const S=async(n,ui=300)=>{await p.evaluate(()=>__g.draw());await p.waitForTimeout(ui);await p.screenshot({path:n+'.png'})},ev=(f,a)=>p.evaluate(f,a),st=()=>ev(()=>{const e=__g.E();return JSON.stringify({pow:e.me.powers,hp:e.me.hp|0,gl:e.me.glow|0,tot:e.SAVE_.total,sh:e.SAVE_.shards,dead:!!e.me.dead,c:e.caches.length,w:e.SAVE_.wins,l:e.SAVE_.losses,hint:document.getElementById('hint').textContent,sheet:document.querySelector('#sheet h2')?.textContent,vis:document.getElementById('sheet').style.display})});
await ev(()=>{run(2);__g.draw()});await S('y0');
await ev(()=>{window.B=()=>__g.E().bots;window.off=k=>B().forEach((b,i)=>{if(i!==k){b.on=false;b.pos.set(-40,0,120)}});window.dn=(id,up)=>{const e=document.getElementById(id),q=e.getBoundingClientRect(),o={pointerId:7,clientX:q.left+q.width/2,clientY:q.top+q.height/2,bubbles:true,cancelable:true};e.dispatchEvent(new PointerEvent('pointerdown',o));if(up)e.dispatchEvent(new PointerEvent('pointerup',o))};__g.enter();run(5);off(0);B()[0].powers=['wire'];__g.set({p:[16.9,-26.9],yaw:-1.57,camYaw:1.57});run(3)});
console.log('option',await ev(()=>[document.getElementById('use').style.display,document.getElementById('use').textContent]));
await ev(()=>{dn('use');run(30)});await p.waitForTimeout(500);console.log('took',await st());
// backstab an unaware rival
await ev(()=>{const b=B()[0];b.pos.set(4,0,12);b.yaw=0;b.state='roam';b.goal={x:4,y:0,z:12};b.wait=1e9;b.foe=null;b.hear=null;__g.set({p:[4,-10.4],yaw:0,camYaw:Math.PI});run(2);dn('hit',1);run(4)});await S('y1',50);
console.log('after stab',await ev(()=>{run(12);const b=B()[0];return[b.hp|0,b.state,b.foe&&b.foe.name]}));
// keep punching, let him fight back
const log=await ev(()=>{const b=B()[0],o=[];for(let i=0;i<40&&!b.dead&&!__g.E().me.dead;i++){__g.set({yaw:Math.atan2(b.pos.x-__g.pos.x,b.pos.z-__g.pos.z)});dn('hit',1);run(14);o.push([b.hp|0,__g.E().me.hp|0,b.state,+Math.hypot(b.pos.x-__g.pos.x,b.pos.z-__g.pos.z).toFixed(1)].join('/'))}return o});console.log(log.join(' '));await S('y2');
await ev(()=>run(20));await p.waitForTimeout(1900);await S('y3');console.log('won',await st());
await ev(()=>{document.querySelector('#sheet .row')?.click();run(10)});console.log('stole',await st());
// a power
console.log('power',await ev(()=>{const b=B()[1];off(1);b.on=true;b.dead=0;b.hp=100;b.stun=0;b.wait=1e9;b.state='roam';b.foe=null;b.pos.set(-8,0,33);__g.set({p:[-2,-33],yaw:-Math.PI/2,camYaw:Math.PI/2});run(30);const i=__g.E().me.powers.indexOf('wire');dn('p'+i,1);run(3);return i}));await S('y4',50);
console.log(await ev(()=>{run(15);const b=B()[1];return[b.hp|0,Math.hypot(b.pos.x-__g.pos.x,b.pos.z-__g.pos.z).toFixed(1)]}));
await b.close()})()

const L=require('./lib.cjs');(async()=>{const{b,p}=await L.open();const ev=(f,a)=>p.evaluate(f,a),S=async n=>{await ev(()=>__g.draw());await p.waitForTimeout(250);await p.screenshot({path:n+'.png'})};
console.log(await ev(()=>{run(3);const o=[];__g.scene?.traverse?.(()=>0);const h=__g.hero;return JSON.stringify(__g.PLs?.map(q=>[q.intensity,q.position.x]))}));await S('x0');
await ev(()=>{__g.draw();run(60);});await S('x1');await b.close()})()

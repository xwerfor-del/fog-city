const L=require('./lib.cjs');(async()=>{const t=Date.now(),{b,p}=await L.open();console.log('ready',Date.now()-t);
await p.evaluate(()=>{run(3);__g.draw()});await p.screenshot({path:'z0.png'});
await p.evaluate(()=>{__g.enter();run(20);__g.draw()});await p.waitForTimeout(900);await p.screenshot({path:'z1.png'});
console.log(await p.evaluate(()=>JSON.stringify([__g.info.render,__g.E().shown,__g.E().bots.map(b=>[b.name,b.state,b.pos.x|0,-b.pos.z|0,b.powers])])));
await b.close()})()

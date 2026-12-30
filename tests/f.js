const S=require('./shot.js');(async()=>{await S({vp:{width:1280,height:760}},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(([n,d])=>{for(let i=0;i<n;i++)plum.tick(d)},[n,d]);
 await p.click('[data-m=sample]');await T(5);await p.evaluate(()=>{const b=[...Sim.G.B.values()].find(b=>b.z=='r'&&b.st&&b.y==26);Sim.ignite(b);window.fb=b.id;View.goto(View.TZ[1],b.x*256+128,b.y*256+100,1);plum.setSpeed(1)});
 for(let i=0;i<14;i++){await T(50,.05);if(i==5)await p.screenshot({path:'/tmp/w/out/g6.png'});console.log(await p.evaluate(()=>{const b=Sim.G.B.get(fb);return JSON.stringify(b?[b.fire,b.dmg|0,b.crew,View.rovers.filter(r=>r.kind=='engine').map(r=>[r.s|0,r.p.length])]:'gone')}))}
 await p.evaluate(()=>{View.goto(View.TZ[2],28*256,30*256,1)});await T(30);await p.screenshot({path:'/tmp/w/out/d3.png'});
})})()

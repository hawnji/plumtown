const S=require('./shot.js');(async()=>{await S({vp:{width:412,height:860},dpr:2,touch:1},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(([n,d])=>{for(let i=0;i<n;i++)plum.tick(d)},[n,d]),O=n=>p.screenshot({path:'/tmp/w/out/'+n+'.png'});
 await T(5);await p.tap('[data-m=metro]');await p.waitForFunction(()=>plum.playing,{timeout:40000});await T(20);await p.tap('#tabs [data-i="1"]');await T(5);await O('q1');
 await p.tap('[data-p=maps]');await T(5);await p.tap('[data-m=slow]');await T(15);await O('q2');await p.tap('[data-m=lines]');await T(15);await p.tap('[data-l="3"]');await T(60);await O('q3');await p.evaluate(()=>plum.close());
 await p.evaluate(()=>{while(Math.floor(Sim.G.tod)!=8)Sim.step(.25);const G=Sim.G,c=[...G.C.values()].find(c=>c.jw&&c.jw.m==2&&c.j&&Sim.transit(Sim.trips(c)[0].o.a,Sim.trips(c)[0].o.b)&&Sim.path(Sim.trips(c)[0])&&Sim.trips(c)[0].o.lg[0].filter(l=>l.ride).length>1);plum.select({c:c.id})});await T(12);await p.tap('[data-a=way]');await T(40);await O('q4');
 await p.evaluate(()=>{const G=Sim.G,s=Sim.stops().filter(s=>s.m==1)[6];plum.close();View.goto(View.TZ[1],(s.t%256)*256,(s.t/256|0)*256,1)});await T(300,.05);await O('q5');
 console.log(await p.evaluate(()=>JSON.stringify([View.rovers.map(r=>r.kind).reduce((o,k)=>(o[k]=(o[k]||0)+1,o),{}),document.documentElement.scrollWidth])));
})})()

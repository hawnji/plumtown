const S=require('./shot.js');(async()=>{await S({vp:{width:1400,height:860}},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(([n,d])=>{for(let i=0;i<n;i++)plum.tick(d)},[n,d]);const go=(l,x,y)=>p.evaluate(([l,x,y])=>View.goto(View.TZ[l],x*256,y*256,1),[l,x,y]);const shot=n=>p.screenshot({path:'/tmp/w/out/'+n+'.png'});
 await p.click('[data-m=sandbox]');await p.click('[data-n="64"]');await p.click('[data-m^=start]');await T(3);
 console.log(await p.evaluate(()=>{const G=Sim.G;G.free=true;G.peak=1e5;for(let i=0;i<4096;i++){const x=i%64;G.terr[i]=x>33&&x<38?1:0;G.road[i]=0}const t=Sim.save();Sim.load(t);View.reset();Sim.G.free=true;const r=(t,x0,y0,x1=x0,y1=y0)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);const q=Sim.build(t,a);return q.err?t+' '+x0+','+y0+' '+q.err+'; ':''};let o='';
  o+=r('road',4,20,30,20)+r('road',4,26,33,26)+r('road',4,20,4,38)+r('avenue',16,14,16,38)+r('highway',0,32,63,32)+r('road',28,20,28,38)+r('road',38,26,58,26)+r('road',42,20,42,38)+r('road',42,20,58,20)+r('road',58,20,58,38)+r('road',4,38,30,38);
  o+=r('rail',10,23,60,23)+r('rail',10,17,10,23)+r('rail',0,17,10,17);o+=r('station',12,24)+r('station',50,24)+r('station',22,24)+r('railyard',46,21)+r('road',46,24,46,25);
  o+=r('ferry',33,25)+r('ferry',38,25)+r('ferry',38,33)+r('ferry',33,33)+r('lights',16,20,16,38)+r('round',28,26)+r('round',42,26);
  o+=r('busdepot',18,18)+r('road',18,19,19,19)+r('busstop',8,26)+r('busstop',12,26)+r('busstop',20,26)+r('busstop',24,26)+r('busstop',16,23)+r('busstop',16,29)+r('busstop',28,29);
  o+=r('tunnel',5,29,57,29)+r('metro',5,29)+r('metro',15,29)+r('metro',27,29)+r('metro',43,29)+r('metro',57,29)+r('road',12,25)+r('road',22,25)+r('road',50,25);
  for(let i=0;i<5;i++)o+=r('coal',44+i*2,34); o+=r('road',43,36,54,36)+r('line',30,25,30,25)+r('line',33,26,38,26);
  o+=r('r',5,27,15,28)+r('r',17,27,27,28)+r('r',5,24,11,25)+r('r',17,30,27,31)+r('r',5,30,15,31)+r('c',17,21,27,22)+r('i',43,27,57,28)+r('i',43,30,57,31)+r('c',5,21,9,22)+r('c',43,24,45,25);
  return o}));
 console.log(await p.evaluate(()=>{for(let i=0;i<24*45;i++)Sim.step(1);while(Math.floor(Sim.G.tod)!=8)Sim.step(.25);plum.setSpeed(1);const s=Sim.stats();return JSON.stringify([s,Sim.G.trips,Sim.stops().length,Sim.links().length,Sim.yards.length,[...Sim.G.B.values()].filter(b=>b.k&&Sim.KIND[b.k].net).map(b=>[b.k,b.x,b.y,b.st,b.pow,b.emp.length,b.nt])])}));
 await go(1,14,23);await T(400,.05);await shot('w1');console.log(await p.evaluate(()=>JSON.stringify(View.rovers.map(r=>r.kind).reduce((o,k)=>(o[k]=(o[k]||0)+1,o),{}))));
 await go(1,36,28);await T(300,.05);await shot('w2');await go(1,48,23);await T(100,.05);await shot('w3');await go(2,30,28);await T(20);await shot('w4');
 await go(0,16,26);for(let i=0;i<1;i++)await T(200,.04);await shot('w5');await go(0,12.5,23.5);await T(100,.04);await shot('w6');
 await p.evaluate(()=>{View.goto(View.TZ[2],30*256,28*256,1);plum.setTool('tunnel')});await T(5);await shot('w7');
 await p.evaluate(()=>{plum.setTool('look');const c=[...Sim.G.C.values()].find(c=>c.j&&c.jw&&c.jw.m==1&&Sim.stuck(Sim.trips(c)[0]).length>1)||[...Sim.G.C.values()].find(c=>c.j&&c.jw&&c.jw.m==1);plum.select({c:c.id})});await T(12);await p.click('[data-a=way]');await T(40,.05);await shot('w8');
 await p.evaluate(()=>{const c=[...Sim.G.C.values()].find(c=>c.j&&c.jw&&c.jw.m==2);if(c)plum.select({c:c.id})});await T(12);await p.click('[data-a=way]');await T(40,.05);await shot('w9');
 await p.evaluate(()=>{plum.close();plum.open('maps')});await T(12);await p.click('[data-m=slow]');await T(12);await shot('w10');
 console.log(await p.evaluate(()=>Sim.save().length));
})})()

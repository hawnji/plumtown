const S=require('./shot.js');(async()=>{await S({vp:{width:1400,height:860}},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(([n,d])=>{for(let i=0;i<n;i++)plum.tick(d)},[n,d]);const go=(l,x,y)=>p.evaluate(([l,x,y])=>View.goto(View.TZ[l],x*256,y*256,1),[l,x,y]);const shot=n=>p.screenshot({path:'/tmp/w/out/'+n+'.png'});
 await p.click('[data-m=sample]');await T(5);
 console.log(await p.evaluate(()=>{const G=Sim.G;G.free=true;const r=(t,x0,y0,x1=x0,y1=y0)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);const q=Sim.build(t,a);return q.err?t+' '+x0+','+y0+' '+q.err+'; ':''};let o='';
  o+=r('avenue',18,30,36,30)+r('highway',0,30,17,30)+r('highway',37,30,63,30)+r('lights',24,30,30,30)+r('round',30,27)+r('round',24,33);
  o+=r('rail',0,13,63,13)+r('station',23,14)+r('road',22,15,25,15)+r('road',24,16,24,20)+r('station',50,14)+r('road',50,15,51,29)+r('railyard',31,14)+r('road',31,16,37,16);
  for(const[x,y]of[[21,30],[27,30],[33,30],[21,24],[27,24],[21,36],[27,36],[33,36],[33,24],[24,18]])o+=r('busstop',x,y);o+=r('busdepot',26,16)+r('road',25,17,28,17)+r('line',38,17,38,17);
  o+=r('ferry',45,33);return o}));
 await p.evaluate(()=>{for(let i=0;i<72;i++)Sim.step(1);while(Math.floor(Sim.G.tod)!=8)Sim.step(.25);plum.setSpeed(1)});
 console.log(await p.evaluate(()=>JSON.stringify([Sim.G.trips,Sim.stops().length,Sim.links().length,Sim.yards.length,[...Sim.G.B.values()].filter(b=>b.k&&Sim.KIND[b.k].net).map(b=>[b.k,b.x,b.y,b.st,b.pow,b.emp.length,b.nt])])));
 await go(1,27,27);await T(300,.05);await shot('v1');console.log(await p.evaluate(()=>JSON.stringify(View.rovers.map(r=>r.kind).reduce((o,k)=>(o[k]=(o[k]||0)+1,o),{}))));
 await go(0,24.5,30);await T(60);await shot('v2');await go(0,27.5,24);await T(60);await shot('v3');await go(1,46,24);await T(200);await shot('v4');await go(2,30,28);await T(20);await shot('v5');
})})()

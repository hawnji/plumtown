// pictures of the joined lots and big public buildings
const S=require('./shot.js');(async()=>{await S({vp:{width:1280,height:760}},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(async([n,d])=>{for(let i=0;i<n;i++){plum.tick(d);if(i%10==9)await new Promise(r=>setTimeout(r))}},[n,d]),O=n=>p.screenshot({path:'/tmp/w/out/x'+n+'.png'});
 await p.click('[data-m=metro]');await p.waitForFunction(()=>plum.playing);await p.evaluate(()=>plum.setSpeed(1));
 const go=(k,z,dy=0,sel=0)=>p.evaluate(([k,z,dy,sel])=>{const b=[...Sim.G.B.values()].find(b=>Sim.spriteOf(b)==k&&b.st);View.goto(z,(b.x+b.w/2)*256,(b.y+b.h/2+dy)*256,1);if(sel)plum.select({b:b.id})},[k,z,dy,sel]);
 await p.evaluate(()=>Sim.G.tod=8);await go('airport',.5,0,1);for(let i=0;i<4;i++){await T(90);await O('air'+i)}await p.evaluate(()=>plum.close());await go('stadium',.5);await T(30);await O('stad');await go('r5a',.5,-.5,1);await T(30);await O('home');await p.evaluate(()=>plum.close());await go('hospital',.5);await T(30);await O('hosp');
 await p.evaluate(()=>{plum.zoomTo(2)});await T(60);await O('city');await p.evaluate(()=>{Sim.G.tod=21});await go('stadium',.5);await T(30);await O('nstad');await go('airport',.125);await T(60);await O('ncity');await p.evaluate(()=>plum.zoomTo(3));await T(200);await O('map');
 await p.evaluate(()=>{Sim.G.tod=10;Sim.G.free=true;const b=[...Sim.G.B.values()].filter(b=>b.w==2&&b.z).slice(0,3);for(const x of b){x.st=0;x.t=9}Sim.G.ver++;View.goto(.5,(b[0].x+1)*256,(b[0].y+1)*256,1)});await T(30);await O('site');
})})()

const S=require('./shot.js');(async()=>{await S({vp:{width:1280,height:760}},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(([n,d])=>{for(let i=0;i<n;i++)plum.tick(d)},[n,d]),O=n=>p.screenshot({path:'/tmp/w/out/'+n+'.png'}),st=()=>p.evaluate(()=>{const s=Sim.stats();return[Sim.G.money|0,Sim.G.day,s.pop,s.jobless,s.approve,Sim.G.goal]});
 const xy=(x,y)=>p.evaluate(([x,y])=>View.screen((x+.5)*256,(y+.5)*256),[x,y]);
 const drag=async(t,a,b)=>{if(!await p.$(`#tools [data-t="${t}"]`))await p.click(`#tabs [data-i="${await p.evaluate(t=>({coal:2,wind:2,line:2,bigpower:2,fire:3,school:3,police:3,r:0,c:0,i:0,road:0,clear:0})[t]??1,t)}"]`);await p.click(`#tools [data-t="${t}"]`);await T(3);await p.evaluate(y=>{View.goto(View.TZ[1],25*256,y*256,1)},t=='coal'?29:31);await T(3);const[u,v]=await xy(...a),[q,w]=await xy(...b);await p.mouse.move(u,v);await p.mouse.down();await p.mouse.move((u+q)/2,(v+w)/2);await p.mouse.move(q,w);await T(2);if(t=='r')await O('g1');await p.mouse.up();await T(2)};
 await p.click('[data-m=challenge]');await p.click('[data-n="64"]');await p.fill('#cname','Testville <b>');await p.click('.gold');await T(40);
 await drag('coal',[29,28],[29,28]);await drag('r',[20,31],[25,31]);await drag('i',[25,29],[27,29]);await drag('c',[26,31],[28,31]);console.log(await st());
 await p.click('[data-s="3"]');await T(700,.05);console.log(await st());await O('g2');
 // undo
 const m=await p.evaluate(()=>Sim.G.money);await drag('road',[21,33],[24,35]);await p.keyboard.press('Control+z');console.log('undo',m-(await p.evaluate(()=>Sim.G.money)));
 await p.keyboard.press('Escape');await p.click('[data-p=maps]');await p.click('[data-m=val]');await T(5);await O('g3');
 // save + continue
 await p.click('[data-p=menu]');await p.click('[data-a=title]');await O('g4');const a=await st();await p.reload();await p.waitForFunction(()=>window.plum);await p.click('[data-m=go]');await T(20);console.log('reload',a,await st());
 // building and lot taps
 await p.evaluate(()=>{const b=[...Sim.G.B.values()].find(b=>b.z=='r');plum.select({b:b.id})});await T(12);await O('g5');
 // fire
 await p.evaluate(()=>{plum.close();Sim.G.money=9e4;Sim.build('fire',[[24,28-0]]);});await T(300,.05);await p.evaluate(()=>{const b=[...Sim.G.B.values()].find(b=>b.z=='i'&&b.st);Sim.ignite(b);window.fb=b.id;View.goto(View.TZ[1],b.x*256+128,b.y*256,1);plum.setSpeed(1)});await T(120,.05);await O('g6');for(let i=0;i<8;i++){await T(90,.05);console.log(await p.evaluate(()=>{const b=Sim.G.B.get(fb);return b?[b.fire,b.dmg,b.crew,JSON.stringify(View.rovers.filter(r=>r.kind=='engine').map(r=>[r.s|0,r.p.length]))]:'gone'}))}
 // game over
 await p.evaluate(()=>{Sim.G.day=35;Sim.G.tod=23.9;for(const c of Sim.G.C.values())c.mood=10;});await T(30,.05);await O('g7');const r=await p.$('[data-m=relax]');console.log('over',!!r);if(r){await r.click();await T(10);console.log(await st())}
})})()

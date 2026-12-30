// a metropolis in the real page: pictures and frame times. node m.js [phone]
const S=require('./shot.js'),ph=process.argv[2]=='phone',q=ph?'mp':'md';(async()=>{await S(ph?{vp:{width:412,height:860},dpr:2.625,touch:1}:{vp:{width:1280,height:760}},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(async([n,d])=>{for(let i=0;i<n;i++){plum.tick(d);if(i%10==9)await new Promise(r=>setTimeout(r))}},[n,d]),O=n=>p.screenshot({path:'/tmp/w/out/'+q+n+'.png'});
 await T(5);await O(0);await p.click('[data-m=metro]');await p.waitForFunction(()=>plum.playing);await p.evaluate(()=>plum.setSpeed(1));
 for(const l of[3,2,1,0]){await p.evaluate(l=>{Sim.G.tod=8;plum.zoomTo(l)},l);await T(70);await O(l+'day')} 
 await p.evaluate(()=>{Sim.G.tod=21});for(const l of[2,3]){await p.evaluate(l=>plum.zoomTo(l),l);await T(70);await O(l+'night')}
 console.log(JSON.stringify(await p.evaluate(async()=>{const o={pop:Sim.G.C.size};for(const s of[1,3])for(const l of[3,2,1,0]){Sim.G.tod=7.3;plum.setSpeed(s);View.goto(View.TZ[l],View.cam.x,View.cam.y,1);for(let i=0;i<50;i++)plum.tick(.016);const a=[];for(let i=0;i<150;i++){const t=performance.now();plum.tick(.016);a.push(performance.now()-t);if(i%20==0)await new Promise(r=>setTimeout(r))}a.sort((x,y)=>x-y);o['speed'+s+' view'+l]=[50,95,100].map(k=>+a[Math.min(149,k*1.5|0)].toFixed(1))}return o})));
})})()

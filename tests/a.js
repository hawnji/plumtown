const S=require('./shot.js');(async()=>{await S({vp:{width:1280,height:760}},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(([n,d])=>{for(let i=0;i<n;i++)plum.tick(d)},[n,d]);
 await T(10);await p.screenshot({path:'/tmp/w/out/d0.png'});
 await p.click('[data-m=sample]');await T(40);await p.screenshot({path:'/tmp/w/out/d1.png'});
 await p.evaluate(()=>{const V=View;V.goto(V.TZ[0],24.5*256,29.7*256,1)});await T(80);await p.screenshot({path:'/tmp/w/out/d2.png'});
 await p.evaluate(()=>{const V=View;V.goto(V.TZ[2],30*256,30*256,1)});await T(80);await p.screenshot({path:'/tmp/w/out/d3.png'});
 await p.evaluate(()=>{Sim.G.tod=21.5;const V=View;V.goto(V.TZ[1],28*256,30*256,1)});await T(80);await p.screenshot({path:'/tmp/w/out/d4.png'});
})})()

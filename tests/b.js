const S=require('./shot.js');(async()=>{await S({vp:{width:412,height:860},dpr:2.625,touch:1},async p=>{
 const T=(n=3,d=.03)=>p.evaluate(([n,d])=>{for(let i=0;i<n;i++)plum.tick(d)},[n,d]),O=n=>p.screenshot({path:'/tmp/w/out/'+n+'.png'});
 await T(10);await O('p0');await p.tap('[data-m=sample]');await T(60);await O('p1');
 await p.tap('[data-l="0"]');await T(60);await O('p2');
 const h=await p.evaluate(()=>{const h=View.hits.filter(h=>h.cy>600&&h.cy<1500&&h.cx>100&&h.cx<980)[0];return h&&[h.cx/View.dpr,h.cy/View.dpr]});console.log('hit',h);if(h){await p.touchscreen.tap(...h);await T(60);await O('p3')}
 await p.evaluate(()=>plum.close());await p.tap('[data-l="1"]');await T(60);await p.tap('[data-p=budget]');await T(20);await O('p4');await p.tap('[data-p=people]');await T(20);await O('p5');
 console.log('frame ms',await p.evaluate(()=>{const o={};for(const l of[2,1,0]){View.goto(View.TZ[l],28*256,30*256,1);for(let i=0;i<60;i++)plum.tick(.03);const t=performance.now();for(let i=0;i<20;i++)plum.tick(.016);View.cam;o[l]=(performance.now()-t)/20}return o}));
})})()

// traffic on the ready-made metropolis: node tr.js save.json days
const S=require('../game/sim.js'),fs=require('fs');S.load(fs.readFileSync(process.argv[2],'utf8'));const G=S.G;
const q=(a,p)=>a[Math.floor(a.length*p)];
for(let d=0;d<+process.argv[3];d++){let mx=0;const t0=Date.now();for(let i=0;i<24*8;i++){const t=performance.now();S.step(.125);mx=Math.max(mx,performance.now()-t)}
 const s=S.stats(),fl=[],sl=[];for(let i=0;i<G.road.length;i++)if(G.road[i]){fl.push(S.flow[i]|0);sl.push(S.maps.slow[i])}fl.sort((a,b)=>a-b);sl.sort((a,b)=>a-b);
 const T=G.trips;console.log(d,'pop',s.pop,'jl',s.jobless,'ok',s.approve,'net',G.last.net,'| walk',T.walk,'car',T.car,'pt',T.transit,'late',T.late.toFixed(2),'min',T.min|0,'rid',T.riders+'','| flow',[.5,.8,.95,.99,.999].map(p=>q(fl,p)).join(),'slow',[.5,.8,.95,.99].map(p=>q(sl,p)).join(),'ms',Date.now()-t0,'max',mx|0)}

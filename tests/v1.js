// cities saved by the first version load, keep everything, and can be given more land
const O=require(process.env.OLD||'./v1/sim.js'),S=require('../game/sim.js');
const cnt=()=>{const s=S.stats();return[s.pop,s.work,s.jobless,s.homeless,S.G.B.size,S.G.road.reduce((a,b)=>a+b,0),S.G.money|0].join()};
for(const seed of[0,7,99]){ if(seed){O.create({mode:'challenge',seed});for(const[t,x0,y0,x1,y1]of[['coal',36,28,36,28],['i',28,31,33,31],['r',18,29,25,29],['c',18,31,22,31]]){const a=[];for(let x=x0;x<=x1;x++)a.push([x,y0]);O.build(t,a)}}else O.sample();for(let i=0;i<240;i++)O.step(1);
 const o=O.stats();S.load(O.save());console.log('v1',seed,[o.pop,o.work,o.jobless,o.homeless,O.G.B.size].join(),'->',cnt());S.load(S.save());console.log(' v2 again',cnt());const terr=S.G.terr.slice(),t=Date.now();S.expand(256);let bad=0;for(let y=0;y<64;y++)for(let x=0;x<64;x++)if(S.G.terr[(y+96)*256+x+96]!=terr[y*64+x])bad++;
 // does the river carry on past the old edge?
 let seam=0;for(let x=0;x<64;x++){for(const[a,b]of[[95,96],[159,160]])if((S.G.terr[a*256+x+96]==1)!=(S.G.terr[b*256+x+96]==1))seam++}
 console.log(' 256:',cnt(),'land',S.G.land,'changed',bad,'edge mismatch',seam,Date.now()-t+'ms');for(let i=0;i<240;i++)S.step(1);console.log(' +10 days',cnt());S.load(S.save());console.log(' reload',cnt()) }

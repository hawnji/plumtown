const S=require('../game/sim.js');const row=(t,x0,y0,x1,y1)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);const r=S.build(t,a);if(r.err)console.log(t,r.err)};
const rep=()=>{const s=S.stats(),G=S.G;console.log(G.day,'pop',s.pop,'jl',s.jobless,'hl',s.homeless,'vac',s.vac,'open',s.open,'appr',s.approve,'$',G.money|0,'net',G.last&&G.last.net,'pw',s.used+'/'+s.supply,G.over)};
const run=d=>{for(let h=0;h<24*d;h++)S.step(1);rep()};
S.sample();rep();run(12);
for(const seed of[7,21]){console.log('seed',seed);S.create({mode:'challenge',seed});for(let i=0;i<4096;i++)if(S.G.terr[i]==1)S.G.terr[i]=0;
row('coal',36,28,36,28);row('i',30,31,35,31);row('r',12,29,21,29);row('c',22,29,26,29);run(3);
row('road',11,27,11,29);row('road',11,27,24,27);row('road',24,27,24,27);row('r',12,28,23,28);row('r',12,26,23,26);run(3);row('i',30,29,35,29);row('school',22,31,22,31);run(4);row('police',20,31,20,31);row('clinic',18,31,18,31);row('c',12,31,17,31);row('garden',10,29,10,29);run(6);row('fire',25,31,25,31);run(8);run(12);run(12)}

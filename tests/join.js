// when do a small town and a mouse-sized new city get their first big buildings, and does everybody survive a merge?
const S=require('../game/sim.js');const sum=()=>{const o={};for(const b of S.G.B.values())if(b.z){const k=b.z+b.lv;o[k]=(o[k]||0)+1}return JSON.stringify(o)};
const chk=()=>{let bad=0;const why={},w=k=>why[k]=(why[k]||0)+1;const G=S.G;for(const c of G.C.values()){const h=G.B.get(c.h),j=G.B.get(c.j);if(c.h&&!(h&&h.res.includes(c.id))){bad++;w('home'+(h?h.z+h.lv+h.st:'gone'))};if(c.j&&!(j&&(c.a<18?j.pup:j.emp).includes(c.id))){bad++;w('job'+(j?(j.z||j.k)+(j.lv||'')+j.st:'gone')+(c.a<18?'kid':''))}}for(const b of G.B.values()){for(let y=0;y<b.h;y++)for(let x=0;x<b.w;x++)if(G.bat[(b.y+y)*S.N+b.x+x]!=b.id)bad++;for(const i of[...b.res,...b.emp])if(!G.C.has(i)){bad++;w('ghost')}}if(bad)console.log(JSON.stringify(why));return bad};
const row=(t,x0,y0,x1,y1)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);const r=S.build(t,a);if(r.err)console.log(t,r.err)};
S.sample();let first=0;S.hooks.news=n=>{if(/making way/.test(n.t)&&!first++)console.log('  first join, day',n.day,n.t)};
for(let k=0;k<4;k++){for(let i=0;i<24*8;i++)S.step(1);const s=S.stats();console.log('sample',S.G.day,s.pop,'ok',s.approve,sum(),'dem',Object.values(S.G.dem).map(Math.round).join(),'bad',chk())}
first=0;S.create({size:128,seed:11,mode:'sandbox'});S.G.free=true;const x=64-33,y=S.G.hy;for(let i=0;i<S.N*S.N;i++){const a=i%S.N,b=i/S.N|0;if(a>x-12&&a<x+30&&b>y-14&&b<y+14&&S.G.terr[i]==1)S.G.terr[i]=0}
for(let j=-3;j<=3;j++)row('road',x,y+j*3,x+24,y+j*3);for(let i=0;i<4;i++)row('road',x+i*8,y-9,x+i*8,y+9);row('coal',x+26,y-2,x+26,y-2);row('coal',x+26,y+1,x+26,y+1);
S.build('school',[[x+1,y+1]]);S.build('police',[[x+9,y+1]]);S.build('fire',[[x+9,y-2]]);S.build('clinic',[[x+1,y-2]]);for(const[a,b]of[[3,4],[12,-5],[11,5],[4,-5]])S.build('plaza',[[x+a,y+b]]);
row('c',x+3,y+1,x+15,y+2);row('i',x+17,y-8,x+23,y+8);row('r',x+1,y-8,x+15,y-1);row('r',x+1,y+4,x+15,y+8);
for(let k=0;k<5;k++){for(let i=0;i<24*8;i++)S.step(1);const s=S.stats();console.log('new',S.G.day,s.pop,'ok',s.approve,sum(),'dem',Object.values(S.G.dem).map(Math.round).join(),'pw',s.used+'/'+s.supply,'bad',chk())}
const t=S.save(),a=[S.stats().pop,S.G.B.size,sum()].join();S.load(t);console.log('reload same',a==[S.stats().pop,S.G.B.size,sum()].join(),'bad',chk());
for(const f of[require('path').join(__dirname,'v2-metropolis.json')]){S.load(require('fs').readFileSync(f,'utf8'));const p=S.stats().pop;for(let i=0;i<48;i++)S.step(1);console.log('yesterday’s save',p,'->',S.stats().pop,sum(),'bad',chk())}

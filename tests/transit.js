// each new transport idea in a small made-up town, with the claim it has to live up to
const S=require('../game/sim.js');let bad=0;const ok=(t,c,x='')=>{if(!c)bad++;console.log((c?'ok   ':'FAIL ')+t,x)};
const rect=(t,x0,y0,x1=x0,y1=y0)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);const r=S.build(t,a);if(r.err)console.log('  ',t,x0,y0,r.err);return r};
const run=d=>{for(let h=0;h<24*d;h++)S.step(1);return S.stats()};
const flat=(size,water)=>{S.create({size,seed:11,mode:'sandbox'});const G=S.G,N=S.N;G.free=true;G.peak=1e5;for(let i=0;i<N*N;i++){G.terr[i]=water&&water(i%N,i/N|0)?1:0;G.road[i]=0}S.load(S.save());S.G.free=true;return S.G};
const homesAt=(x,y,n=20)=>{rect('road',x,y,x+n,y);rect('r',x,y-2,x+n,y-1);rect('r',x,y+1,x+n,y+2)}, workAt=(x,y,n=20)=>{rect('road',x,y,x+n,y);rect('i',x,y-2,x+n,y-1);rect('c',x,y+1,x+n,y+2)};
const power=(x,y,n=1)=>{for(let i=0;i<n;i++)rect('coal',x+i*2,y)};
// train across 150 tiles
{let G=flat(256);homesAt(20,40);rect('road',0,40,19,40);workAt(190,40);rect('road',211,40,255,40);rect('line',41,40,189,40);rect('coal',211,41);rect('coal',213,41);rect('coal',215,41);
 let s=run(12);const w0=s.work;for(const x of[36,192])for(let k=0;k<2;k++){rect('clear',x,38,x,39);if(k==0)rect('clear',x,38,x,39)}rect('road',36,38,36,39);rect('road',192,38,192,39);rect('station',36,37);rect('station',192,37);rect('rail',34,36,196,36);run(1);s=run(25);const far=[...S.G.C.values()].filter(c=>c.j&&c.jw&&c.jw.m==2&&Math.abs(S.G.B.get(c.j).x-S.G.B.get(c.h).x)>100);
 if(process.env.DBG){console.log(s,[...S.G.B.values()].filter(b=>b.k).map(b=>[b.k,b.st,b.pow,b.emp.length,b.nt,S.entry(b)]),S.links().length,S.G.dem,S.G.zone.reduce((a,b)=>a+(b>0),0),[...S.G.B.values()].filter(b=>b.z=='r').length,S.maps.conn[40*256+30],S.maps.pow[39*256+30])}
 ok('train carries people past 100 tiles',far.length>20,`${far.length} riders, work ${w0} -> ${s.work}, homeless ${s.homeless}, trains ${G.trips&&S.G.trips.riders}`);
 const c=far[0];if(c){const t=S.trips(c)[0],p=S.path(t);ok('the trip has walk, wait, ride, walk',p&&t.o.lg[0].map(l=>l.m+(l.wait?'w':'')).join()=='4,1w,1,4'&&t.o.lg[1].map(l=>l.m+(l.wait?'w':'')).join()=='4,1w,1,4',p&&t.o.lg[0].map(l=>l.m+(l.wait?'w':'')+l.p.length).join()+' h '+t.d.toFixed(2))}
 const a=S.save();S.load(a);const f2=[...S.G.C.values()].filter(c=>c.j&&c.jw&&c.jw.m==2).length;run(3);const f3=[...S.G.C.values()].filter(c=>c.j&&c.jw&&c.jw.m==2).length;ok('riders survive save and reload',f2>=far.length&&f3>20,f2+' then '+f3)}
// ferry to an island
{let G=flat(64,(x,y)=>x>28&&x<36);homesAt(4,30);rect('road',0,30,3,30);rect('road',25,30,28-0,30);rect('ferry',28,29);rect('road',37,30,58,30);rect('ferry',36,29);rect('road',36,30,36,30);rect('i',38,28,58,29);rect('c',38,31,58,32);rect('line',26,33,40,33);rect('line',26,31,26,33);power(8,34,2);rect('line',9,33,26,33);
 const s=run(16);const n=[...S.G.B.values()].filter(b=>b.z&&b.x>36&&b.st&&b.emp.length).length;ok('an island with no bridge lives by ferry',n>2&&S.G.trips.riders[3]>10,`${n} island businesses, ferry riders ${S.G.trips.riders[3]}, jobless ${s.jobless}`)}
// freight, bypass, junctions, buses, subway on a denser town with one main street
const town=()=>{const G=flat(64);for(const y of[20,23,26,29])homesAt(4,y,16);rect('road',20,20,20,29);rect('road',4,20,4,29);rect('road',0,26,3,26);rect('road',21,26,40,26);for(const y of[20,23,26,29])workAt(40,y,16);rect('road',40,20,40,29);rect('road',56,20,56,29);rect('road',57,26,63,26);for(const x of[8,13,18,43,48,53])for(const y of[21,24,27])rect('plaza',x,y);for(const x of[10,46])for(const y of[22,25,28]){rect('clinic',x,y);rect('police',x+4,y)}power(22,28,8);rect('line',22,27,37,27);return G};
const main=()=>S.maps.slow[26*64+30],lost=()=>S.G.trips;
{town();let s=run(60);const T=lost(),f=S.flow[26*64+30];console.log('   town',s.pop,'open',s.open,'vac',s.vac,'jl',s.jobless,'pw',s.used,s.supply,JSON.stringify(S.G.dem),'main street',f|0,'slowed',main()+'%','late',T.late.toFixed(2),'min',T.min|0);
 const keep=S.save(),again=fn=>{S.load(keep);S.G.free=true;fn();run(5);return{f:S.flow[26*64+30],slow:main(),j:S.wt[26*64+20]+S.wt[26*64+40],...S.G.trips}};
 const none=again(()=>{}),by=again(()=>{rect('road',21,20,39,20)}),av=again(()=>rect('avenue',20,26,40,26)),hw=again(()=>rect('highway',20,26,40,26)),lt=again(()=>rect('lights',20,26,40,26)),rd=again(()=>rect('round',20,26,40,26));
 const yard=again(()=>{rect('rail',30,33,63,33);rect('railyard',46,31);S.build('clear',[[46,30],[47,30],[48,30]])});
 const bus=again(()=>{rect('busdepot',22,24);rect('road',22,25,23,25);for(const y of[20,23,26,29])for(const x of[8,12,16,44,48,52])rect('busstop',x,y)}),sub=again(()=>{rect('tunnel',4,24,56,24);for(const x of[7,13,19,43,49,55]){S.build('clear',[[x,24]]);rect('metro',x,24)}});
 const f2=o=>`flow ${o.f|0}, slowed ${o.slow}%, ${o.min|0} min, late ${o.late.toFixed(2)}, riders ${o.riders}`;
 for(const[k,o]of Object.entries({none,by,av,hw,lt,rd,yard,bus,sub}))console.log('   '+k.padEnd(5),f2(o));
 ok('a second road takes cars off the main street',by.f<none.f*.75);ok('avenue is quicker',av.min<none.min);ok('highway is quicker still',hw.min<av.min);ok('lights help',lt.j<none.j&&rd.j<none.j,`junction time ${none.j}, lights ${lt.j}, roundabout ${rd.j}`);ok('people take the bus',bus.riders[0]>60&&bus.car<none.car);ok('people take the subway',sub.riders[2]>60&&sub.car<none.car);
 S.load(keep);const i1=[...S.G.B.values()].find(b=>b.z=='i'&&b.emp.length);S.haul(i1,1);ok('trucks leave town',i1.trucks>0&&!i1.yard,i1.trucks+' a day')
 }
console.log(bad?bad+' FAILED':'all passed');process.exit(bad?1:0);

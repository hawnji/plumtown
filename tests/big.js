// lays a planned city and lets it grow; prints timing
const S=require('../game/sim.js'),fs=require('fs');const [,,size,days,out,cover]=process.argv;const N=+size;
S.create({size:N,seed:4242,mode:'sandbox',name:'Port Marlow'});const G=S.G;G.free=true;const c=(N-64)/2+32,hy=G.hy;
const ok=(t,x,y)=>S.build(t,[[x,y]]);
const R=Math.floor(N/2*(+cover||.9));
function block(bx,by,ring){ // a 7x6-ish block: road frame, two rows of lots back to back
}
const put=(k,x,y)=>S.can(k,x,y)&&ok(k,x,y);
const inR=(x,y)=>Math.hypot((x-c),(y-hy)*1.05)<R*(.9+.18*Math.sin(Math.atan2(y-hy,x-c)*3+1));
const roads=[],lots=[];for(let y=0;y<N;y++)for(let x=0;x<N;x++){const w=G.terr[y*N+x]==1;const rx=((x-c)%8+8)%8==0,ry=((y-hy)%3+3)%3==0,main=((x-c)%16+16)%16==0||((y-hy)%12+12)%12==0;if(!inR(x,y))continue;if(w?main&&(rx||ry):rx||ry)roads.push([x,y])}
S.build('road',roads);
let n=0;for(let by=-60;by<60;by++)for(let bx=-30;bx<30;bx++){const x0=c+bx*8+1,y0=hy+by*3+1;if(!inR(x0+3,y0))continue;const d=Math.hypot(x0+3-c,y0-hy)/R,ind=(((bx%8+8)%8)>4&&(((by+(bx>>3)*5)%16+16)%16)<13)&&d>.25;const k=((bx%4+4)%4)+((by%8+8)%8)*4;
 const svc={1:'police',6:'clinic',11:'fire',12:'school',17:'school',22:'depot',26:'school',29:'garden',3:'plaza',20:'play',15:'garden',9:'plaza'}[k];if(svc&&!ind)put(svc,x0+(k%3)*2,y0+1);
 const z=ind?'i':d<.22?(by%2?'c':'r'):Math.abs(by%4)==0?'c':'r';const t=[];for(let j=0;j<2;j++)for(let i=0;i<7;i++)t.push([x0+i,y0+j]);if(ind&&((bx+by)%5==0)){for(let i=0;i<6;i+=2)put('coal',x0+i,y0)}S.build(z,t)}
G.peak=200;put('hall',c+2,hy+1)||S.build('hall',[[c+9,hy+1]]);S.calcMaps();
let mx=0,tot=0,cnt=0;const st=()=>{const s=S.stats();return`d${G.day} pop ${s.pop} jl ${s.jobless} hl ${s.homeless} vac ${s.vac} open ${s.open} ok ${s.approve}% B ${G.B.size} pw ${s.used}/${s.supply} net ${G.last&&G.last.net} $${G.money|0}`};
for(let d=0;d<+days;d++){mx=0;tot=0;cnt=0;const big=[];for(let i=0;i<24*40;i++){const t=process.hrtime.bigint();S.step(1/40);const e=Number(process.hrtime.bigint()-t)/1e6;big.push(e);tot+=e}big.sort((a,b)=>b-a);if(d%10==9||d<2)console.log(st(),'| day',tot.toFixed(0),'ms worst',big.slice(0,3).map(v=>v.toFixed(0)).join(),'median',big[480].toFixed(2))}
if(out){G.free=false;G.money=250000;G.news=[];G.tod=9;G.goal=99;const t=Date.now(),s=S.save();console.log('save',Date.now()-t,'ms chars',s.length);fs.writeFileSync(out,s);const a=st(),t2=Date.now();S.load(s);console.log('load',Date.now()-t2);console.log(a);console.log(st())}

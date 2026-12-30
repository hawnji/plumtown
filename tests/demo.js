// grows the ready-made metropolis: node demo.js out.json
const S=require('../game/sim.js'),fs=require('fs');const N=256;S.create({size:N,seed:4242,mode:'sandbox',name:'Port Marlow'});const G=S.G,c=128,hy=G.hy;G.free=true;G.peak=9000;
const wet=(x,y)=>x<0||y<0||x>=N||y>=N||G.terr[y*N+x]==1, put=(k,x,y)=>S.can(k,x,y)&&!S.build(k,[[x,y]]).err;
const D=(x,y)=>Math.hypot(x-c,(y-hy)*1.08), inR=(x,y)=>D(x,y)<53+9*Math.sin(Math.atan2(y-hy,x-c)*3+1)+4*Math.sin(Math.atan2(y-hy,x-c)*7);
const near=(x,y,q)=>{for(let j=-q;j<=q;j++)for(let i=-q;i<=q;i++)if(wet(x+i,y+j))return true;return false};
const park=(x,y)=>x>c-15&&x<c-8&&y>hy+3&&y<hy+15; // the big park downtown
const roads=[];for(let y=0;y<N;y++)for(let x=0;x<N;x++){if(!inR(x,y)||park(x,y))continue;const zone=Math.floor((y-hy)/15),off=((zone%2)+2)%2*4,mx=(((x-c)%16)+16)%16==0,my=(((y-hy)%15)+15)%15==0;const v=mx||(((x-c+off)%8)+8)%8==0&&!wet(x,y),h=my||(((y-hy)%3)+3)%3==0&&!wet(x,y);if(wet(x,y)?mx&&Math.abs(x-c)%32==0||my:v||h)roads.push([x,y])}
S.build('road',roads);
for(let y=hy+4;y<hy+15;y++)for(let x=c-14;x<c-8;x++){const k=(x*3+y*5)%7;put(k==0?'plaza':k==3?'play':'garden',x,y)}
const big3=(k,x,y)=>{const K=S.KIND[k];for(let j=0;j<K.h;j++)for(let i=0;i<K.w;i++){const q=(y+j)*N+x+i;if(G.terr[q]!=1)G.road[q]=0}const e=S.build(k,[[x,y]]);if(e.err)console.log(k,e.err);S.build('road',Array.from({length:K.w+2},(_,i)=>[x-1+i,y+K.h]))};
big3('stadium',c-20,hy+4);big3('airport',c+38,hy+13);
// ways to get around: wide roads, two railways with freight yards, three subway lines, buses and ferries
const line=(t,x0,y0,x1,y1)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);return S.build(t,a)},M=(v,k)=>((v%k)+k)%k==0,on=f=>{const a=[];for(let y=0;y<N;y++)for(let x=0;x<N;x++)if(G.road[y*N+x]&&f(x-c,y-hy))a.push([x,y]);return a};
S.build('avenue',on((x,y)=>M(x,16)||M(y,15)));S.build('highway',on((x,y)=>M(x,64)||M(y,60)));S.build('lights',on((x,y)=>M(x,16)||M(y,15)));S.build('round',on((x,y)=>M(x,8)&&M(y,9)&&!M(x,16)&&!M(y,15)));
line('rail',0,hy+22,N-1,hy+22);line('rail',0,hy-23,N-1,hy-23);let ns=0,nm=0,nf=0,nb=0;for(let k=-6;k<=6;k++){if(inR(c+k*8+2,hy+23))ns+=put('station',c+k*8+2,hy+23);if(inR(c+k*8+2,hy-22))ns+=put('station',c+k*8+2,hy-22)}
for(const[x,y]of[[c+33,hy+20],[c-39,hy+20],[c+25,hy-25],[c-31,hy-25]]){for(let j=0;j<2;j++)for(let i=0;i<3;i++)if(G.terr[(y+j)*N+x+i]!=1)G.road[(y+j)*N+x+i]=0;console.log('yard',S.build('railyard',[[x,y]]).err||'ok')}
line('tunnel',c-50,hy-2,c+50,hy-2);line('tunnel',c-46,hy+17,c+46,hy+17);line('tunnel',c+1,hy-46,c+1,hy+46);line('tunnel',c-31,hy-40,c-31,hy+40);
for(let k=-6;k<=6;k++){nm+=put('metro',c+k*8+3,hy-2);nm+=put('metro',c+k*8+3,hy+17)}for(let k=-14;k<=14;k+=2){nm+=put('metro',c+1,hy+k*3+1);nm+=put('metro',c-31,hy+k*3+1)}
for(const[x,y]of on((x,y)=>M(y,6)&&M(x-2+(M(y,12)?4:0),8)))nb+=put('busstop',x,y);
{const ds=[];for(let y=hy-55;y<hy+55;y++)for(let x=c-55;x<c+55;x++)if(inR(x,y)&&S.can('ferry',x,y)&&S.lotRoad(x,y)&&!ds.some(([a,b])=>Math.abs(a-x)+Math.abs(b-y)<13)&&nf<10&&put('ferry',x,y)){ds.push([x,y]);nf++}}
console.log('stations',ns,'subway',nm,'bus stops',nb,'docks',nf);
const seen=new Set(),svc=['police','school','clinic','plaza','school','fire','garden','depot','play','school','plaza','garden'];let si=0,bn=0,big=0;
for(let y=1;y<N-2;y++)for(let x=1;x<N-9;x++){ if(!inR(x,y)||seen.has(y*N+x)||wet(x,y)||G.road[y*N+x]||G.bat[y*N+x]||!G.road[(y-1)*N+x]||!G.road[y*N+x-1])continue;
  let w=0;while(w<9&&!G.road[y*N+x+w]&&!wet(x+w,y))w++;const t=[];for(let j=0;j<2;j++)for(let i=0;i<w;i++){seen.add((y+j)*N+x+i);t.push([x+i,y+j])} bn++;
  const d=D(x,y),a=Math.atan2(y-hy,x-c),row=Math.round((y-hy)/3),ind=d>17&&(Math.abs(a-.35)<.42||Math.abs(a+2.5)<.45||a>1.75&&a<2.3&&d>26)||d>24&&row%9==4&&w>5;
  if(ind&&big<14&&w>=7&&bn%3==0){put('bigpower',x+1,y);big++}
  if(near(x+2,y,2)&&bn%3==0&&!ind)for(const[i,j]of t)if(near(i,j,1))put((i+j)%5?'garden':'plaza',i,j);
  if(!ind||bn%4==0){const k=svc[si++%svc.length];put(k,x+w-2>x?x+w-2:x,y+1);if(!ind&&bn%2)put(['garden','plaza','play'][bn%3],x,y+(bn>>1)%2)}
  if(w>=5&&bn%23==7)put('busdepot',x+2,y+1);
  if(!ind&&w>=5&&bn%47==20&&put('hospital',x+1,y)||!ind&&w>=5&&bn%31==12&&put('highschool',x+1,y)){}
  const z=ind?'i':d<12?(row%2?'c':'r'):row%6==0||bn%13==0?'c':'r';S.build(z,t) }
S.build('hall',[[c+2,hy+2]]).err&&S.build('hall',[[c+2,hy+1]]);S.calcMaps();
for(let d=0;d<28;d++){for(let i=0;i<96;i++)S.step(.25);if(d%9==8){const s=S.stats();console.log(G.day,s.pop,'jl',s.jobless,'hl',s.homeless,'open',s.open,'ok',s.approve,'pw',s.used,s.supply,'net',G.last.net,JSON.stringify(G.trips),JSON.stringify(G.dem),big,G.B.size,JSON.stringify([...G.B.values()].reduce((o,b)=>{if(b.w>1){const k=b.z?b.z+b.lv+b.v:b.k;o[k]=(o[k]||0)+1}return o},{})))}}
G.free=false;G.money=400000;G.news=[];G.tod=8;G.goal=99;G.peak=S.stats().pop;fs.writeFileSync(process.argv[2],S.save());console.log(fs.statSync(process.argv[2]).size>>10,'KB')

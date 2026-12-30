// Plumtown: drawing. Street (1:1), neighborhood (1:4) and city (1:16) each have their own artwork. Maps bigger than 64 tiles add a view of the whole region (1:64).
// World units are street-art pixels; one map tile is 256 of them.
'use strict';
const View=(()=>{
const T=256,K=[1,4,16,64]; let N=Sim.N,WW=N*T; const clamp=(v,a,b)=>v<a?a:v>b?b:v, mod=(a,b)=>((a%b)+b)%b, hash=Sim.hash;
const canvas=document.querySelector('#view'), out=canvas.getContext('2d',{alpha:false}); const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const cv=()=>{const c=document.createElement('canvas');c.width=c.height=1;c.g=c.getContext('2d');return c};
const A=cv(),E=cv(),L=cv(),GL=cv(),OV=cv(),OE=cv(); const S=[{},{},{}]; let D;
const FILES=['street-buildings','street-buildings-glow','street-large','street-large-glow','street-move','street-move-glow','street-figures','street-figures-glow','mid','mid-glow','city','city-glow'];
async function load(tick){ let n=0; const img={},one=()=>tick(++n/(FILES.length+1));
  await Promise.all([fetch('art/art.json').then(r=>{if(!r.ok)throw Error('art.json');return r.json()}).then(d=>{D=d;one()}),...FILES.map(f=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>{img[f]=i;one();ok()};i.onerror=()=>no(Error(f));i.src='art/'+f+'.webp'}))]);
  const reg=(l,j,f)=>{for(const n in j)S[l][n]={im:img[f],ge:img[f+'-glow'],r:j[n]}}; reg(0,D.street,'street-buildings');reg(0,D.streetBig,'street-large');reg(0,D.streetMove,'street-move');reg(0,D.streetFx,'street-figures');reg(1,D.mid,'mid');reg(2,D.city,'city');
  GL.width=GL.height=64; const q=GL.g.createRadialGradient(32,32,0,32,32,32); for(let i=0;i<=8;i++){const f=(1-i/8)**1.5;q.addColorStop(i/8,`rgba(255,255,255,${f})`)} GL.g.fillStyle=q;GL.g.fillRect(0,0,64,64);
  for(const c of['#ffc874','#ffd890','#ffe6b0','#5a90ff','#d0fff0','#ff6040']){const g=cv();g.width=g.height=64;g.g.drawImage(GL,0,0);g.g.globalCompositeOperation='source-in';g.g.fillStyle=c;g.g.fillRect(0,0,64,64);tinted[c]=g} }
const tinted={}; const tintOf=c=>tinted[c]||(tinted[c]=(()=>{const g=cv();g.width=g.height=64;g.g.drawImage(GL,0,0);g.g.globalCompositeOperation='source-in';g.g.fillStyle=c;g.g.fillRect(0,0,64,64);return g})());

// ---------- camera ----------
let clock=0,dpr=1,vw=1,vh=1,cam={x:28*T,y:30.5*T,z:1},fly=null,vel={x:0,y:0},TZ=[3,.75,.19],b0,b1,b2,zmin,zmax,settle=0,cur=1,prev=1,fade=1,follow=null;
function size(first){ dpr=Math.min(devicePixelRatio||1,3);vw=Math.max(1,Math.round(innerWidth*dpr));vh=Math.max(1,Math.round(innerHeight*dpr));canvas.width=vw;canvas.height=vh;
  const s=clamp(Math.round(Math.min(vw/560,vh/380)),2,14),m=clamp(Math.round(Math.min(vw/560,vh/340)),2,12),cover=Math.max(vw,vh)/(N*16),c=Math.max(Math.ceil(cover),2);
  TZ=[s,m/4,c/16];b0=0;b2=Math.sqrt(TZ[0]*TZ[1]);b1=Math.sqrt(TZ[1]*TZ[2]);zmin=Math.min(cover,c)/16; if(N>64){TZ[3]=zmin=Math.min(vw,Math.max(vh*.5,vh-(innerHeight<560?90:215)*dpr))/(N*T);b0=Math.max(1/16,Math.sqrt(zmin*TZ[2]))} zmax=Math.max(s*2,6); if(first)cam.z=TZ[1]; cam.z=clamp(cam.z,zmin,zmax);bound(cam) }
const level=z=>z>=b2?0:z>=b1?1:z>=b0?2:3;
function bound(c){const hw=vw/c.z/2,hh=vh/c.z/2,m=T*1.5;c.x=WW<2*hw?WW/2:clamp(c.x,hw-m*0,WW-hw);c.y=WW<2*hh?WW/2+(N>64&&innerHeight>=560?48*dpr/c.z:0):clamp(c.y,hh-T*2,WW-hh+T*3)}
function zoomAt(px,py,z){z=clamp(z,zmin,zmax);const wx=cam.x+(px-vw/2)/cam.z,wy=cam.y+(py-vh/2)/cam.z;cam.z=z;cam.x=wx-(px-vw/2)/z;cam.y=wy-(py-vh/2)/z;bound(cam)}
function goto(z,x=cam.x,y=cam.y,ms=800){const to={x,y,z:clamp(z,zmin,zmax)};bound(to);if(still||document.hidden){cam=to;fly=null;return}fly={a:{...cam},b:to,t:0,ms}}
const snapZ=z=>{const l=level(z),k=K[l]; if(l==3)return z; const s=Math.max(1,Math.round(z*k))/k;return level(s)==level(z)&&s>=zmin&&s<=zmax?s:z};
const world=(px,py)=>[cam.x+(px-vw/2)/cam.z,cam.y+(py-vh/2)/cam.z], screen=(x,y)=>[(x-cam.x)*cam.z+vw/2,(y-cam.y)*cam.z+vh/2];

// ---------- light through the day ----------
const KEYS=[[0,70,78,140,1],[5,74,82,146,1],[6.4,236,190,184,.55],[7.8,255,250,240,0],[17.2,255,250,238,0],[18.8,244,182,160,.6],[20.2,96,96,158,1],[24,70,78,140,1]]; let mood=[255,255,255,0], allday=false;
function light(t){ if(allday)return[255,255,255,0]; for(let i=1;i<KEYS.length;i++)if(t<=KEYS[i][0]){const a=KEYS[i-1],b=KEYS[i],f=(t-a[0])/(b[0]-a[0]);return[1,2,3,4].map(k=>a[k]+(b[k]-a[k])*f)}return[255,255,255,0] }

// ---------- people and cars on the road ----------
const DX=[0,1,0,-1],DY=[-1,0,1,0], CAR_E=207,CAR_W=126,CAR_S=80,CAR_N=176;
const dirOf=(a,b)=>b==a+1?1:b==a-1?3:b>a?2:0;
function wayp(p,i,rev,car,side){ // corner-to-corner point for step i of a route
  const n=p.length,g=j=>p[rev?n-1-j:j],c=g(i),d0=i>0?dirOf(g(i-1),c):-1,d1=i<n-1?dirOf(c,g(i+1)):-1,hd=[d0,d1].find(d=>d==1||d==3),vd=[d0,d1].find(d=>d==0||d==2); let x=128,y=128;
  const wide=Sim.G.road[c]>1;
  if(car){ if(car==2){if(hd!=null)y=hd==1?190:100;if(vd!=null)x=vd==2?84:172;if(hd==null)y=150} else if(car==3){y=170} // trains keep to the right-hand track, boats to the middle of the water
    else if(wide){const q=side&2; if(hd!=null)y=hd==1?(q?184:240):(q?118:66);if(vd!=null)x=vd==2?(q?90:38):(q?164:217);if(hd==null&&vd!=null)y=150} else {if(hd!=null)y=hd==1?CAR_E:CAR_W;if(vd!=null)x=vd==2?CAR_S:CAR_N;if(hd==null&&vd!=null)y=150} }
  else if(wide){y=side&1?9:252;x=side&16?6:250;if(vd==null)x=128;if(hd==null&&n>1)y=128}
  else{y=side&1?24+(side>>1&7):238+(side>>1&7);x=side&16?16+(side>>1&7):232+(side>>1&7);if(vd==null)x=128;if(hd==null&&n>1)y=128;}
  return[(c%N)*T+x,(c/N|0)*T+y] }
// Cars slow down where the traffic does: cum holds the time to each tile of the way.
function along(cum,f,rev){const n=cum.length,g=(rev?1-f:f)*cum[n-1];let a=0,b=n-1;while(b-a>1){const m=a+b>>1;cum[m]<=g?a=m:b=m}const u=a+(cum[b]>cum[a]?(g-cum[a])/(cum[b]-cum[a]):0);return(rev?n-1-u:u)/(n-1)}
let blocked=new Set(),live=1; const red=(i,hz)=>Sim.G.junc[i]==1&&(mod(clock+(i%5)*1.7,10)<5)==hz; // which way a traffic light is stopping
function drive(t,f,side,o){ // a resident at the wheel: waits at red lights and level crossings, then catches up
  const p=t.o.p,n=p.length; if(t.o.cum&&n>1)f=along(t.o.cum,clamp(f,0,1),t.rev); if(n<3||live>1)return onRoute(p,f,t.rev,true,side,o);
  const d=f*(n-1),dt=clamp(clock-(t.hc??clock),0,.1); t.hc=clock; let h=t.hold||0,at=d-h; const i=Math.floor(at),q=at-i; if(i>=0&&i<n-1&&q>.02&&q<.3){const a=p[t.rev?n-1-i:i],b=p[t.rev?n-2-i:i+1];if(h<3.5&&(blocked.has(b)||red(b,Math.abs(a-b)==1)))h+=Math.max(0,d-(t.dd??d));else h=Math.max(0,h-dt*2.2)}else h=Math.max(0,h-dt*2.2); t.dd=d;t.hold=h; return onRoute(p,Math.max(0,d-h)/(n-1),t.rev,true,side,o) }
function onRoute(p,f,rev,car,side,o){ const n=p.length; if(n<2){const a=wayp(p,0,0,car,side);o.x=a[0]-100+200*(rev?1-f:f);o.y=a[1];o.d=rev?3:1;o.s=f*200;return o}
  const u=clamp(f,0,.9999)*(n-1),i=Math.floor(u),t=u-i,a=wayp(p,i,rev,car,side),b=wayp(p,i+1,rev,car,side); o.x=a[0]+(b[0]-a[0])*t;o.y=a[1]+(b[1]-a[1])*t;o.s=u*T; const dx=b[0]-a[0],dy=b[1]-a[1];o.d=Math.abs(dx)>=Math.abs(dy)?(dx>=0?1:3):dy>0?2:0;return o }
const CARS=['car0','car1','car2','car3','car4'];
// working vehicles and patrols: driven by residents who are on shift
let rovers=[],rt=0;
function randomRoad(from){const G=Sim.G,f=Sim.field(from);for(let k=0;k<24;k++){const i=(clamp((from/N|0)+Math.floor(Math.random()*45)-22,0,N-1))*N+clamp(from%N+Math.floor(Math.random()*45)-22,0,N-1);if(G.road[i]&&Sim.dist(f,i)<26&&Sim.dist(f,i)>3)return i}return -1}
let burning=[];
function manageRovers(){ // only the ones near the camera are played out; everyone else's shift is just as real, but nobody is looking
  const G=Sim.G,want=new Map(),close=[],cx=cam.x/T,cy=cam.y/T; let n=0; burning=[];
  for(const b of G.B.values()){ if(b.fire>0)burning.push(b); if(b.emp.length&&(b.k=='police'||b.k=='depot'||b.k=='busdepot'||b.z=='i')){const d=Math.max(Math.abs(b.x-cx),Math.abs(b.y-cy));if(d<44)close.push([d,b])} }
  if(cur<3){close.sort((a,b)=>a[0]-b[0]); for(const[,b]of close){ if(n>54)break; for(const id of b.emp){const c=G.C.get(id);if(!c)continue; const r=Sim.roleOf(b,c.ro)[0],kind=r=='Taxi driver'?'taxi':r=='Delivery driver'?'van':r=='Police officer'?(c.id%2?'cop':'walk'):0; if(!kind)continue; if(Sim.doing(c).work){want.set(c.id,[kind,b]);n++}} }}
  rovers=rovers.filter(r=>r.kind=='engine'||r.free||want.has(r.id)&&G.C.has(r.id)); fleet(cx,cy,close); const have=new Set(rovers.map(r=>r.id)); for(const[id,[kind,b]]of want)if(!have.has(id)){const e=Sim.entry(b);if(e>=0)rovers.push({id,kind,at:e,p:null,s:0,n:id%5})}
  for(const b of burning)if(!b.sent){ let best=null,bd=1500; for(const s of G.B.values())if(s.k=='fire'&&s.st&&s.emp.length>1&&s.pow){const e=Sim.entry(s),t=Sim.entry(b);if(e<0||t<0||Math.abs(s.x-b.x)+Math.abs(s.y-b.y)>99)continue;const d=Sim.dist(Sim.field(e),t);if(d<bd){bd=d;best=[s,Sim.route(e,t)]}} if(best){b.sent=1;rovers.push({id:best[0].emp[0],kind:'engine',p:best[1],s:0,to:b.id,at:Sim.entry(best[0]),st:best[0].id,n:0})} } }
// Buses, trucks, trains and boats. Each has a driver from the city's own workforce where there is one.
const driverOf=(b,role)=>{if(b)for(const id of b.emp){const c=Sim.G.C.get(id);if(c&&Sim.roleOf(b,c.ro)[0]==role)return id}return 0};
let yardT=0;
function fleet(cx,cy,close){ const G=Sim.G,L=Sim.links(),S_=Sim.stops(),cnt={}; for(const r of rovers)cnt[r.kind]=(cnt[r.kind]||0)+1;
  const away=i=>Math.max(Math.abs(i%N-cx),Math.abs((i/N|0)-cy))>46; for(const r of rovers)if((r.kind=='bus'||r.kind=='truck')&&(r.p?away(r.p[Math.min(r.p.length-1,r.s/T|0)]):away(r.at)))r.dead=1;
  if(cur<3){ const ns=S_.filter(s=>s.m==0&&!away(s.e)&&s.out.some(l=>l.m==0)); if(ns.length&&(cnt.bus||0)<Math.min(14,Sim.busDrivers(),1+ns.length/2)){const busy=new Set(rovers.map(r=>r.id));let id=0;find:for(const b of G.B.values())if(b.k=='busdepot')for(const i of b.emp){const c=G.C.get(i);if(c&&!busy.has(i)&&Sim.roleOf(b,c.ro)[0]=='Bus driver'){id=i;break find}} const s=ns[Math.random()*ns.length|0];if(id)rovers.push({id,kind:'bus',free:1,at:s.e,p:null,s:0,n:0,rest:0})}
    const f=close.filter(a=>a[1].z=='i'&&a[0]<34); if(f.length&&(cnt.truck||0)<Math.min(12,f.length)&&Math.random()<.6){const b=f[Math.random()*f.length|0][1],p=Sim.haul(b);if(p&&p.length>2){const home=Math.random()<.4;rovers.push({id:driverOf(b,'Delivery driver'),kind:'truck',free:1,p:home?p.slice().reverse():p,s:home?Math.max(0,p.length-30)*T:0,once:1,at:p[0],n:0})}} }
  for(const[m,kind,cap]of[[1,'train',18],[3,'boat',8]]){ const l=L.filter(k=>k.m==m&&k.p&&k.p.length>1); if((cnt[kind]||0)<Math.min(cap,Math.ceil(l.length/3))){const k=l[Math.random()*l.length|0],b=G.B.get(S_[k.a].b);if(!rovers.some(r=>r.lk==k.a+'>'+k.b))rovers.push({id:driverOf(b,m==1?'Train driver':'Ferry captain'),kind,free:1,p:k.p,lk:k.a+'>'+k.b,to:k.p[k.p.length-1],s:kind=='train'?Math.min(3*T,(k.p.length-1)*T):0,rest:0,at:k.p[0]})} }
  if((yardT-=.5)<=0){yardT=24;for(const b of Sim.yards)if(b.out&&b.out.length>3){const inb=Math.random()<.5;rovers.push({id:driverOf(b,'Freight driver'),kind:'freight',free:1,once:1,p:inb?[...b.out].reverse():b.out,s:inb?0:Math.min(5*T,(b.out.length-1)*T),at:b.nt})}} }
function nextLeg(r){ // where a bus, train or boat goes after a stop
  const m=r.kind=='bus'?0:r.kind=='train'?1:3,s=Sim.stops().find(s=>s.m==m&&(m?s.t==r.to:s.e==r.at)); if(!s){r.dead=1;return} let o=s.out.filter(l=>l.m==m); if(m==1)o=o.filter(l=>!rovers.some(q=>q!=r&&q.lk==l.a+'>'+l.b)); if(!o.length){if(!s.out.some(l=>l.m==m))r.dead=1;return} const nb=o.filter(l=>l.b!=r.from); const l=(nb.length?nb:o)[Math.random()*(nb.length||o.length)|0];
  const p=m?l.p:Sim.route(s.e,Sim.stops()[l.b].e); if(!p||p.length<2)return; const old=r.p; r.from=s.n;r.lk=l.a+'>'+l.b; r.to=p[p.length-1]; if(m==1&&old&&p.length>1&&old[old.length-2]!=p[1]&&old.length>4){const tail=old.slice(-5,-1);r.p=tail.concat(p);r.s=4*T}else{r.p=p;r.s=m==1?Math.min(3*T,(p.length-1)*T):0} r.at=p[0] }
function moveFleet(r,dt,sp){ if(r.rest>0){r.rest-=dt*sp;return} if(!r.p){nextLeg(r);if(!r.p){r.rest=1;return}} const G=Sim.G,len=(r.p.length-1)*T,i=r.p[Math.min(r.p.length-1,r.s/T|0)];
  const v={bus:270,truck:280,train:820,freight:620,boat:210}[r.kind],k=r.kind=='bus'||r.kind=='truck'?clamp(8/(Sim.wt[i]||8),.4,2):r.kind=='boat'?1:Math.min(1,.25+Math.min(len-r.s+40,r.s+300)/900); r.s+=dt*sp*v*k; if(r.s>=len){ r.s=len; if(r.once){r.dead=1;return} r.rest=r.kind=='bus'?1.6:r.kind=='boat'?4:3; if(r.kind=='bus'){r.at=r.p[r.p.length-1];r.p=null}else nextLeg(r) } }
// Who is out and about: a rolling look over the whole population, so each frame only handles people who could be seen.
let act=new Set(),walk=null;
const outdoors=(c,w)=>{const G=Sim.G;if(!w.at)return !c.h&&c.spot!=null;const b=G.B.get(w.at);if(!b)return false;const q=hash(c.id*3+G.day);if(w.home)return q<=.10&&G.tod>=8&&G.tod<=20.5;return !b.z&&Sim.KIND[b.k].park&&b.k!='hall'||q<=.05};
function sweep(dt,sp){ const C=Sim.G.C,tod=Sim.G.tod,ahead=1.3*sp/7.5+.05; let n=Math.max(300,Math.ceil(C.size*Math.min(dt,.05)*1.1)); if(!act.size)n=Math.max(n,6000); n=Math.min(n,C.size);
  while(n-->0){ if(!walk)walk=C.values(); const v=walk.next(); if(v.done){walk=null;continue} const c=v.value,w=Sim.doing(c); let on=!!w.trip; if(!on)for(const t of c.tr)if((t.t-tod+24)%24<ahead){on=true;break} if(on||outdoors(c,w))act.add(c);else if(act.delete(c))for(const t of c.tr){t.o.p=null;t.o.pv=0} } }
function moveRovers(dt,sp){ live=sp; blocked.clear(); for(const r of rovers){ if(r.free){ const a=r.kind=='train'||r.kind=='freight'?Sim.G.rail:r.kind=='boat'?null:Sim.G.road; if(r.p&&a&&r.p.some(i=>!a[i])){r.dead=1;continue} if(r.kind=='bus'&&!r.p&&!Sim.G.stop[r.at]){r.dead=1;continue} moveFleet(r,dt,sp); if(a==Sim.G.rail&&r.p)for(let k=-6;k<4;k++){const i=r.p[(r.s/T|0)+k];if(i!=null&&Sim.G.road[i])blocked.add(i)} continue }
    if(r.p&&(r.p.some(i=>!Sim.G.road[i]))){r.p=null;if(r.kind=='engine')r.dead=1} if(!r.p){ if(r.kind=='engine'){r.dead=1;continue} if(!Sim.G.road[r.at]){r.dead=1;continue} const t=randomRoad(r.at);if(t<0){r.dead=!Sim.G.C.has(r.id);continue}r.p=Sim.route(r.at,t);r.s=0;if(!r.p)continue}
    const w_=Sim.wt[r.p[Math.min(r.p.length-1,r.s/T|0)]]||8, v=(r.kind=='walk'?62:r.kind=='engine'?520*clamp(8/(8+(w_-8)*.45),.35,1.8):300*clamp(8/w_,.35,2))*sp; // sirens help, but a jam still costs a fire engine time
    r.s+=dt*v; const len=(r.p.length-1)*T; if(r.s>=len){r.s=len; if(r.kind=='engine'){const b=Sim.G.B.get(r.to);if(!r.back){if(b&&b.fire>0){b.crew=1}else{r.back=1;if(b)b.sent=0;r.p=[...r.p].reverse();r.s=0}}else r.dead=1}else{r.at=r.p[r.p.length-1];r.p=null}} }
  rovers=rovers.filter(r=>!r.dead) }

// ---------- painting ----------
const STACK={coal:[[69,-590,1],[139,-560,1],[330,-530,2],[416,-510,2]],i4b:[[80,-640,1],[172,-600,1],[264,-560,1],[404,-540,0]],bigpower:[[118,-575,2],[300,-605,2],[408,-515,2]],i2a:[[55,-388,1],[129,-370,1]],i2b:[[55,-388,1]],i3b:[[55,-448,1],[129,-430,1]]};
const TREES=['tree0','tree1','tree4','tree0','tree1','tree4','tree2','tree3']; let hits=[],view={overlay:null,ghost:null,sel:null,dim:false,under:false,route:null};
function spr(g,s,x,y,f=0,flip=false){const r=s.r,w=r[2],h=r[3];if(flip){g.save();g.translate(x+1,0);g.scale(-1,1);g.drawImage(s.im,r[0]+f*w,r[1],w,h,-r[4],y-r[5],w,h);g.restore()}else g.drawImage(s.im,r[0]+f*w,r[1],w,h,x-r[4],y-r[5],w,h)}
function glow(g,s,x,y,f=0,flip=false){const r=s.r;if(r.length<8)return;const w=r[8],h=r[9]; if(flip){g.save();g.translate(x+1,0);g.scale(-1,1);g.drawImage(s.ge,r[6]+f*w,r[7],w,h,-r[4]+r[10],y-r[5]+r[11],w,h);g.restore()}else g.drawImage(s.ge,r[6]+f*w,r[7],w,h,x-r[4]+r[10],y-r[5]+r[11],w,h)}
const roadMask=(R,x,y)=>(y>0&&R[y*N-N+x]?1:0)|(x==N-1||R[y*N+x+1]?2:0)|(y<N-1&&R[y*N+N+x]?4:0)|(x==0||R[y*N+x-1]?8:0);
const RD=['','road','ave','hwy'];
function ground(g,l,x,y,X,Y){ // one tile of land, water, road or lot
  const G=Sim.G,i=y*N+x,s=S[l],ts=T/K[l],bl=(n,a=X,b=Y)=>{const q=s[n],r=q.r;g.drawImage(q.im,r[0],r[1],r[2],r[3],a,b,r[2],r[3])}, b=G.bat[i]&&G.B.get(G.bat[i]);
  if(b&&(b.z=='c'||b.k&&!Sim.KIND[b.k].park&&b.k!='wind'||b.k=='hall'))bl('lot_c'); else if(b&&b.z=='i')bl('lot_i'); else if(b&&s['park_'+b.k]&&b.st)bl('park_'+b.k); else bl('grass'+(y%3*3+x%3));
  if(G.terr[i]==1){ const w=(a,b)=>a<0||b<0||a>=N||b>=N||G.terr[b*N+a]==1,m=(w(x,y-1)?0:1)|(w(x+1,y)?0:2)|(w(x,y+1)?0:4)|(w(x-1,y)?0:8);bl('water'+m); const c=(n,dx,dy)=>{if(w(x+dx,y)&&w(x,y+dy)&&!w(x+dx,y+dy))bl(n)};c('wc_nw',-1,-1);c('wc_ne',1,-1);c('wc_sw',-1,1);c('wc_se',1,1) }
  if(G.road[i])bl(RD[G.road[i]]+roadMask(G.road,x,y));
  if(G.rail[i]){const m=roadMask(G.rail,x,y);bl(G.road[i]?'trkx'+(m&5&&!(m&10)||(roadMask(G.road,x,y)&10)==10?5:10):'trk'+(m||10))} if(G.junc[i]==2)bl('rbt'); if(G.stop[i])bl('bay'+(roadMask(G.road,x,y)&10?0:1));
  if(G.zone[i]&&!b){g.globalAlpha=l==2?.5:.3;g.fillStyle=['','#8fe06a','#5ab4f0','#ffc83a'][G.zone[i]];g.fillRect(X+(l<2?2:0),Y+(l<2?2:0),ts-(l<2?4:1),ts-(l<2?4:1));g.globalAlpha=1; if(l<2){g.strokeStyle=['','#c8ff9a','#a8dcff','#ffe89a'][G.zone[i]];g.lineWidth=l?1:3;g.setLineDash(l?[4,4]:[16,12]);g.strokeRect(X+(l?3.5:12),Y+(l?3.5:12),ts-(l?7:24),ts-(l?7:24));g.setLineDash([])} }
  if(b&&b.z&&!b.st&&l==2){g.fillStyle='rgba(200,170,120,.6)';g.fillRect(X+1,Y+6,ts-2,ts-7)} }
function tileProps(put,l,x,y){ const G=Sim.G,i=y*N+x,X=x*T,Y=y*T,h=hash(i*7+3),b=G.bat[i];
  if(G.terr[i]==2&&!b){put(TREES[h*8|0],X+60+h*30,Y+130+h*30);put(TREES[hash(i+99)*8|0],X+176+hash(i+5)*30,Y+232);if(h<.4)put(TREES[hash(i+77)*8|0],X+120,Y+60)}
  if(b){const k=G.B.get(b);if(k.k=='garden'&&k.x==x){put('tree3',X+40,Y+84);put('tree1',X+206,Y+90)}else if(k.k=='play'){put('tree0',X+128,Y+84);put('tree4',X+226,Y+76)}else if(k.k=='plaza'){put('tree2',X+26,Y+72);put('tree2',X+230,Y+72);if(h<.6)put('kiosk',X+128,Y+70)}}
  if(G.road[i]&&l<2){ const wide=G.road[i]>1,m=G.junc[i]||G.stop[i]||G.rail[i]?roadMask(G.road,x,y):0,lamp=(x+y)%2==0&&!G.junc[i]&&!G.stop[i]&&!G.rail[i];
    if(G.junc[i]==1){const f=red(i,true)?1:0;put('sig',X+(wide?250:240),Y+(wide?20:34),0,f);put('sig',X+(wide?8:18),Y+254,0,f)}
    if(G.stop[i]){if(m&10){put('shelter',X+128,Y+(wide?14:30));put('flag',X+196,Y+253)}else{put('flag',X+(wide?8:20),Y+120);put('flag',X+(wide?250:238),Y+170)}} if(G.rail[i]&&m&10&&!(m&5)){put('gate',X+18,Y+38);put('gate',X+18,Y+252)}
    if(lamp){put('lamp',X+14,Y+32,1);put('lamp',X+242,Y+250,1)} const up=y>0&&G.B.get(G.bat[i-N]); if(up&&up.z=='c'&&h<.7&&!wide&&!G.stop[i]&&!G.junc[i])put(['planter','bin','hydrant','mail','bikes','cafe','crates'][hash(i+31)*7|0],X+(h<.35?52:206),Y+(h<.35?20:18)); }
  if(G.line[i])put('pole',X+128,Y+(G.road[i]?28:170)); if(G.zone[i]&&!b&&l<2&&(x+y)%2==0)put('sign_'+Sim.ZN[G.zone[i]],X+128,Y+170) }
function wires(g,l,x0,y0,tx0,ty0,tx1,ty1){const G=Sim.G,k=K[l];g.strokeStyle='#2a2438';g.lineWidth=l?1:2;g.beginPath();const top=(i)=>{const x=i%N,y=i/N|0;return G.line[i]?[(x*T+128)/k-x0,(y*T+(G.road[i]?28:170)-164)/k-y0]:null};
  for(let y=ty0;y<=ty1;y++)for(let x=tx0;x<=tx1;x++){const a=top(y*N+x);if(!a)continue;for(const[dx,dy]of[[1,0],[0,1]])if(x+dx<N&&y+dy<N){const b=top((y+dy)*N+x+dx);if(!b)continue;for(const o of l?[0]:[-28,28]){g.moveTo(a[0]+o,a[1]);g.quadraticCurveTo((a[0]+b[0])/2+o,(a[1]+b[1])/2+26/k,b[0]+o,b[1])}}}g.stroke()}
// The far view changes slowly, so it is painted in blocks of 16 by 16 tiles that are kept and only redone when something in them changes.
const CH=16,CP=256; let chunks=new Map(),ovSig=new Int32Array(1),ovAt=0,scratch=null,stamp=0;
function signature(cx,cy){ const G=Sim.G;let h=17; for(let y=Math.max(0,cy*CH-1);y<Math.min(N,cy*CH+CH+5);y++)for(let x=Math.max(0,cx*CH-4);x<Math.min(N,cx*CH+CH+1);x++){const i=y*N+x,b=G.bat[i]&&G.B.get(G.bat[i]);h=Math.imul(h,31)+(G.terr[i]|G.road[i]<<2|G.line[i]<<4|G.zone[i]<<5|G.rail[i]<<7|G.junc[i]<<8|G.stop[i]<<10)|0;if(b)h=Math.imul(h,31)+(b.id<<7^(b.lv||0)<<3^(b.st?1:0)^(b.pow?2:0)^(b.v?b.v.charCodeAt(0)<<12:0))|0} return h||1 }
function paintChunk(c,cx,cy){ const G=Sim.G,g=c.a.g,e=c.e.g,ox=cx*CP,oy=cy*CP,s=S[2]; if(c.a.width!=CP){c.a.width=c.a.height=c.e.width=c.e.height=CP} g.imageSmoothingEnabled=e.imageSmoothingEnabled=false; e.clearRect(0,0,CP,CP);
  for(let y=cy*CH;y<cy*CH+CH;y++)for(let x=cx*CH;x<cx*CH+CH;x++)ground(g,2,x,y,x*16-ox,y*16-oy);
  const cut=(q,X,Y)=>{spr(g,q,X,Y);e.globalCompositeOperation='destination-out';spr(e,q,X,Y);e.globalCompositeOperation='source-over'},put=(n,a,b)=>{const q=s[n];q&&cut(q,Math.round(a/16)-ox,Math.round(b/16)-oy)};
  for(let y=Math.max(0,cy*CH);y<Math.min(N,cy*CH+CH+5);y++)for(let x=Math.max(0,cx*CH-4);x<Math.min(N,cx*CH+CH+1);x++){ const i=y*N+x; if(G.terr[i]==2||G.line[i]||G.bat[i])tileProps(put,2,x,y);
    const b=G.bat[i]&&G.B.get(G.bat[i]); if(b&&b.x==x&&b.y+b.h-1==y){if(b.st||b.z&&b.lv>1&&b.w==1){const q=s[Sim.spriteOf(b)],X=x*16-ox,Y=(y+1)*16-oy;if(q){cut(q,X,Y);if(b.pow&&b.st)glow(e,q,X,Y)}}else for(let j=b.h-1;j>=0;j--)for(let i=0;i<b.w;i+=2)cut(s[b.w-i>1?'site2':'site1'],(x+i)*16-ox,(y+1-j)*16-oy)} } }
const newChunk=()=>({a:cv(),e:cv(),sig:0,ver:-1,use:0});
function toOverview(c,cx,cy){ const g=OV.g,e=OE.g; g.imageSmoothingEnabled=e.imageSmoothingEnabled=true;g.imageSmoothingQuality=e.imageSmoothingQuality='medium'; g.drawImage(c.a,cx*64,cy*64,64,64);e.clearRect(cx*64,cy*64,64,64);e.drawImage(c.e,cx*64,cy*64,64,64);ovSig[cy*(N/CH)+cx]=c.sig }
function chunkAt(cx,cy,end){ // returns the block, repainting it while there is time left in this frame
  const G=Sim.G,k=cy*64+cx; let c=chunks.get(k); if(c&&(c.ver==G.ver||performance.now()>end)){c.use=stamp;return c} if(!c){ if(performance.now()>end)return null; if(chunks.size>=110){let o=null,ok;for(const[j,d]of chunks)if(d.use<stamp&&(!o||d.use<o.use)){o=d;ok=j}if(o){chunks.delete(ok);c=o;c.sig=0}} c=c||newChunk();chunks.set(k,c)}
  const s=signature(cx,cy); if(s!=c.sig){c.sig=s;paintChunk(c,cx,cy);toOverview(c,cx,cy)} c.ver=G.ver;c.use=stamp;return c }
function overview(ms){ const m=N/CH,end=performance.now()+ms,G=Sim.G; for(let k=0;k<m*m;k++){ ovAt=(ovAt+1)%(m*m); const cx=ovAt%m,cy=ovAt/m|0,s=signature(cx,cy); if(s!=ovSig[ovAt]){const own=chunks.get(cy*64+cx),c=own||(scratch=scratch||newChunk());c.sig=s;paintChunk(c,cx,cy);if(own)own.ver=G.ver;toOverview(c,cx,cy)} if(performance.now()>end)break } }
function sketch(){ // a quick flat map, shown until the painted blocks are ready
  const G=Sim.G,c=cv();c.width=c.height=N;const im=c.g.createImageData(N,N),d=new Uint32Array(im.data.buffer);for(let i=0;i<N*N;i++)d[i]=G.bat[i]?0xff8a9aa8:G.road[i]?0xff5c5450:G.rail[i]?0xff70687a:G.terr[i]==1?0xffa88438:G.terr[i]==2?0xff3e7c44:0xff52a064;c.g.putImageData(im,0,0);OV.width=OV.height=OE.width=OE.height=N*4;OV.g.imageSmoothingEnabled=false;OV.g.drawImage(c,0,0,N*4,N*4) }
function region(){ // the whole map at once
  const g=A.g,f=N*T*cam.z,x=vw/2-cam.x*cam.z,y=vh/2-cam.y*cam.z; if(A.width<vw||A.height<vh){A.width=E.width=vw+8;A.height=E.height=vh+8} g.globalAlpha=1;g.fillStyle='#16242e';g.fillRect(0,0,vw,vh); g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high'; g.drawImage(OV,x,y,f,f);
  if(mood[0]<254||mood[1]<254){g.globalCompositeOperation='multiply';g.fillStyle=`rgb(${mood[0]|0},${mood[1]|0},${mood[2]|0})`;g.fillRect(0,0,vw,vh);if(mood[3]>.02){g.globalCompositeOperation='lighter';g.globalAlpha=mood[3];g.drawImage(OE,x,y,f,f);g.globalAlpha=1}g.globalCompositeOperation='source-over'}
  out.imageSmoothingEnabled=false;out.drawImage(A,0,0,vw,vh,0,0,vw,vh); hits=[] }
const inSight=(t,x0,x1,y0,y1,end)=>{ const o=t.o; // could this trip pass through the screen? The route itself is only worked out if so
  if(!o.p||o.pv!==Sim.rv){const a=o.a%N,b=o.b%N,c=o.a/N|0,d=o.b/N|0;if(Math.max(a,b)<x0-10||Math.min(a,b)>x1+10||Math.max(c,d)<y0-10||Math.min(c,d)>y1+10)return false; if(!o.p&&performance.now()>end||!Sim.path(t))return false} return o.x1>=x0&&o.x0<=x1&&o.y1>=y0&&o.y0<=y1};
function render(l,now){
  if(l==3)return region();
  const G=Sim.G,k=K[l],s=cam.z*k,at=S[l],x0=Math.floor((cam.x-vw/2/cam.z)/k),y0=Math.floor((cam.y-vh/2/cam.z)/k),w=Math.ceil(vw/s)+2,h=Math.ceil(vh/s)+2,g=A.g,e=E.g,ts=T/k,lit=mood[3]>.02,t=still?0:now;
  if(A.width<w||A.height<h||A.width>w*1.7+64){A.width=E.width=w+8;A.height=E.height=h+8;L.width=(w>>2)+4;L.height=(h>>2)+4}
  g.imageSmoothingEnabled=e.imageSmoothingEnabled=false;g.globalAlpha=1;g.fillStyle='#16242e';g.fillRect(0,0,w+8,h+8); if(lit)e.clearRect(0,0,w+8,h+8);
  const tx0=clamp(Math.floor(x0/ts),0,N-1),ty0=clamp(Math.floor(y0/ts),0,N-1),tx1=clamp(Math.floor((x0+w)/ts),0,N-1),ty1=clamp(Math.floor((y0+h)/ts),0,N-1),list=[],hit=[];
  const see=(x,y,q)=>x-q.r[4]<w&&x-q.r[4]+q.r[2]>0&&y-q.r[5]<h&&y-q.r[5]+q.r[3]>0;
  const put=(n,wx,wy,o,f=0,flip=false)=>{const q=at[n];if(!q)return;const x=Math.round(wx/k)-x0,y=Math.round(wy/k)-y0;if(see(x,y,q)||o&&o.b)list.push({n,q,x,y,f,flip,o,k:y})};
  if(l==2){ stamp++; const end=performance.now()+7; for(let cy=ty0>>4;cy<=ty1>>4;cy++)for(let cx=tx0>>4;cx<=tx1>>4;cx++){const c=chunkAt(cx,cy,end),X=cx*CP-x0,Y=cy*CP-y0;if(c){g.drawImage(c.a,X,Y);if(lit)e.drawImage(c.e,X,Y)}else{g.drawImage(OV,cx*64,cy*64,64,64,X,Y,CP,CP);if(lit)e.drawImage(OE,cx*64,cy*64,64,64,X,Y,CP,CP)}} }
  else{ for(let y=ty0;y<=ty1;y++)for(let x=tx0;x<=tx1;x++)ground(g,l,x,y,x*ts-x0,y*ts-y0);
    // light on the water
    for(let y=ty0;y<=ty1;y++)for(let x=tx0;x<=tx1;x++)if(G.terr[y*N+x]==1&&!G.road[y*N+x])for(let j=0;j<4;j++){const p=mod(t*.22+hash(x*31+y*77+j),1),a=Math.sin(p*3.14);g.globalAlpha=a*.7;g.fillStyle='#c8eef4';g.fillRect(Math.round((x*T+50+hash(x+y*9+j*5)*130+p*18)/k)-x0,Math.round((y*T+50+j*46)/k)-y0,l?4:14,l?1:2)} g.globalAlpha=1;
    // bridges
    for(let y=ty0;y<=ty1;y++)for(let x=tx0;x<=tx1;x++){const i=y*N+x;if(G.road[i]&&G.terr[i]==1){const m=roadMask(G.road,x,y),q=(n,a,b)=>{const r=at[n].r;g.drawImage(at[n].im,r[0],r[1],r[2],r[3],a,b,r[2],r[3])},X=x*ts-x0,Y=y*ts-y0;if(!(m&1))q('railH',X,Y-Math.round(10/k));if(!(m&4))q('railH',X,Y+ts-Math.round(26/k));if(!(m&8))q('railV',X,Y);if(!(m&2))q('railV',X+ts-Math.round(10/k),Y)}}
    const ly1=Math.min(N-1,ty1+5),lx0=Math.max(0,tx0-1),lx1=Math.min(N-1,tx1+1);
    for(let y=ty0;y<=ly1;y++)for(let x=lx0;x<=lx1;x++){ tileProps((n,a,b,lamp,f)=>put(n,a,b,lamp?{lamp:1}:0,f||0),l,x,y); const b=G.bat[y*N+x]&&G.B.get(G.bat[y*N+x]); if(b&&(b.x==x||x==lx0)&&b.y+b.h-1==y&&!at['park_'+b.k]){ if(b.st)put(Sim.spriteOf(b),b.x*T,(b.y+b.h)*T-10,{b});else for(let j=b.h-1;j>=0;j--)for(let i=0;i<b.w;i+=2)put(b.w-i>1?'site2':'site1',(b.x+i)*T,(b.y+b.h-j)*T-10,{b}); } }
    for(let y=ty0;y<=ly1;y++)for(let x=lx0;x<=lx1;x++){ const b=G.bat[y*N+x]&&G.B.get(G.bat[y*N+x]); if(!b||!(b.x==x||x==lx0)||b.y+b.h-1!=y)continue; const X=b.x*T,Y=(b.y+b.h)*T-10; if(!b.st)continue; if(b.k=='wind')put('blades',X+128,Y-462,{top:Y+1},b.pow||1?Math.floor(mod(t*7+b.id,6)):0); if(b.closed)put('closed',X,Y+2,{top:Y+2}); if(b.k=='airport'&&b.pow&&b.emp.length>8){ const p=mod(t/26+b.id*.37,1); if(p<.42){const u=p/.42,run=u*u*3100-160,up=Math.max(0,run-620)*.42; if(up<60)put('shade',X+run,Y-118,{top:Y+1}); put('plane',X+run,Y-116-up,{top:Y+900})} }
      const sk=STACK[Sim.spriteOf(b)]; if(sk&&b.pow&&(b.emp.length||b.k))sk.forEach(([a,c,z],n)=>{for(let j=0;j<4;j++){const p=mod(t*.13+j/4+n*.13,1);put('smoke'+Math.min(2,Math.floor(p*2+z-1)),X+a+p*70+Math.sin(p*6+n)*8,Y+c-p*150,{top:Y+3,al:.75*(1-p)})}}); }
    for(const x of list)if(x.o&&x.o.top)x.k=Math.round(x.o.top/k)-y0;
  }
  for(const b of burning)if(b.fire>0&&G.B.has(b.id)){const X=b.x*T,Y=(b.y+b.h)*T-10,n=l==2?1:b.w*2;for(let j=0;j<n;j++)put('fire_fx',X+b.w*T*(j+.5)/n,Y-(j%2?90:4)*(l==2?0:1),{top:Y+4+j,glow:1},Math.floor(mod(t*9+j*1.7,4)))}
  // residents and traffic
  const vx0=(x0*k)/T-1,vx1=((x0+w)*k)/T+1,vy0=(y0*k)/T-1,vy1=((y0+h)*k)/T+2;
  const cars=[],P={}; const car=(kind,o,id,run=1)=>{cars.push({kind,x:o.x,y:o.y,d:o.d,id,run})};
  for(const r of rovers){ if(!r.p)continue; if(r.kind=='train'||r.kind=='freight'||r.kind=='boat'){haulage(r);continue} const len=Math.max(1,(r.p.length-1)*T);onRoute(r.p,r.s/len,0,r.kind!='walk',r.kind=='bus'||r.kind=='truck'?0:r.id*13&31,P); if(r.kind=='walk'){const c=G.C.get(r.id);if(c&&l<2)person(c,P,'cop',P.s)}else car(r.kind,P,r.id,r.s<len) }
  function haulage(r){ const n=r.p.length,len=Math.max(1,(n-1)*T); if(!r.p.some((i,k)=>k%3==0&&i%N>vx0-12&&i%N<vx1+12&&(i/N|0)>vy0-12&&(i/N|0)<vy1+12))return;
    if(r.kind=='boat'){onRoute(r.p,r.s/len,0,3,0,P);const bob=Math.sin(now*2+r.at)*3;put('v_boat'+'URDL'[P.d],P.x,P.y+bob,{c:r.id,car:{d:P.d,kind:'boat'},sm:1});return}
    const cars=r.kind=='train'?['loco','coach','coach','loco']:['freight','wagon','wagon','wagon','wagon','wagon']; for(let k=0;k<cars.length;k++){const q=r.s-k*252;if(q<-1)break;onRoute(r.p,Math.max(0,q)/len,0,2,0,P);const d=k==3&&r.kind=='train'?(P.d+2)%4:P.d;put('v_'+cars[k]+'URDL'[P.d&1?d:k==3&&r.kind=='train'?P.d:P.d],P.x,P.y+(P.d%2?0:60),{c:r.id,car:{d:P.d,kind:'rail',mid:k>0},sm:1})} }
  function person(c,o,look,dist,pose){ const f=pose!=null?pose:o.d==1||o.d==3?Math.floor(mod(dist/36,1)*8):o.d==2?8+Math.floor(mod(dist/30,1)*4):12+Math.floor(mod(dist/30,1)*4); put('h_'+look,o.x,o.y,{c:c.id,man:1,sit:pose>=19},f,pose==null&&o.d==3) }
  const tEnd=performance.now()+4;
  for(const c of act){ if(G.C.get(c.id)!==c){act.delete(c);continue} const w=Sim.doing(c); if(l==2&&!(w.trip&&w.trip.car))continue; if(w.trip&&!inSight(w.trip,vx0,vx1,vy0,vy1,tEnd))continue; if(w.trip&&w.trip.car){car(CARS[c.id%5],drive(w.trip,w.f,c.id*7&31,P),c.id);continue} const job=c.j&&G.B.get(c.j),uni=job&&c.a>=18?Sim.roleOf(job,c.ro)[1]:c.lk;
    if(w.trip&&w.trip.m==2){ const q=Sim.leg(w.trip,w.f); if(!q||q.leg.ride)continue; const v=c.tr.indexOf(w.trip)<2&&c.j?uni:c.lk; if(q.leg.wait){const i=q.leg.p[0],bus=q.leg.m==0,z=hash(c.id*9+2);P.x=(i%N)*T+(G.stop[i]&&!(roadMask(G.road,i%N,i/N|0)&10)?12+z*10:58+z*150);P.y=(i/N|0)*T+(G.road[i]>1?16:30)+(bus?4:0)+hash(c.id)*6;P.d=2;person(c,P,v,0,mod(now*.3+z*7,1)>.85?18:16)}else{const o=onRoute(q.leg.p,q.f,0,false,c.id*7&31,P);person(c,o,v,o.s)} }
    else if(w.trip){ const p=w.trip,o=onRoute(p.o.p,w.f,p.rev,p.car,c.id*7&31,P); person(c,o,c.tr.indexOf(p)<2&&c.j?uni:c.lk,o.s) }
    else if(l<2){ if(w.at){const b=G.B.get(w.at),q=hash(c.id*3+G.day); if(!b||w.home&&(q>.10||G.tod<8||G.tod>20.5))continue; const park=!b.z&&Sim.KIND[b.k].park&&b.k!='hall';if(!w.home&&!park&&q>.05)continue; P.d=2; if(park){P.x=b.x*T+40+hash(c.id)*180;P.y=b.y*T+(b.k=='garden'?168+hash(c.id+2)*18:100+hash(c.id+4)*140)}else{P.x=(b.x+.2+hash(c.id+1)*.6)*T;P.y=(b.y+b.h)*T+6+hash(c.id+2)*14} person(c,P,w.home||!w.work?c.lk:uni,0,mod(now*.4+q*9,1)>.94?18:mod(now*.3+q*5,1)>.5?17:16) }
      else if(!c.h&&c.spot!=null){const X=(c.spot%N)*T+50+hash(c.id)*150,Y=(c.spot/N|0)*T+18+hash(c.id+1)*8;put('tent',X-44,Y-2);P.x=X+16;P.y=Y+2;P.d=2;person(c,P,c.id%2?'drifter':'drifter2',0,mod(now*.3+hash(c.id),1)>.9?20:19)} } }
  // keep cars in the same lane from driving through each other
  const lanes=new Map(); for(const c of cars){const hz=c.d==1||c.d==3,key=c.d+':'+Math.round((hz?c.y:c.x)/24);(lanes.get(key)||lanes.set(key,[]).get(key)).push(c)}
  for(const a of lanes.values()){const c0=a[0],hz=c0.d==1||c0.d==3,sg=c0.d==1||c0.d==2?1:-1;a.sort((p,q)=>sg*((hz?q.x:q.y)-(hz?p.x:p.y)));let last=1e9;for(const c of a){let v=sg*(hz?c.x:c.y);const gap=hz?(c.kind=='engine'||c.kind=='bus'||c.kind=='truck'?300:190):124,v0=v;if(last<1e8&&last-v<gap)v=last-gap;if(v0-v>T*.8&&c.kind!='engine'){c.off=1;continue}last=v;hz?c.x=v*sg:c.y=v*sg}}
  for(const c of cars){ if(c.off)continue; if(l==2){const tx=c.x/T|0,ty=c.y/T|0;let hid=false;for(let d=1;d<4&&!hid;d++){const b=ty+d<N&&G.B.get(G.bat[(ty+d)*N+tx]);if(b&&b.st&&at[Sim.spriteOf(b)]&&at[Sim.spriteOf(b)].r[5]>d*16+4)hid=true}if(hid)continue}
    const n='v_'+c.kind+'URDL'[c.d]; if(at[n]){put(n,c.x,c.y,{c:c.id,car:c,sm:1})} }
  list.sort((a,b)=>a.k-b.k);
  // daylight and lamplight
  const useL=mood[0]<254||mood[1]<254,lg=L.g,m3=mood[3];
  if(useL){ lg.globalCompositeOperation='source-over';lg.globalAlpha=1;lg.fillStyle=`rgb(${mood[0]|0},${mood[1]|0},${mood[2]|0})`;lg.fillRect(0,0,L.width,L.height);
    if(lit){lg.globalCompositeOperation='lighter';lg.imageSmoothingEnabled=true;const spot=(c,X,Y,rx,ry,a)=>{const q=4*k;rx/=q;ry/=q;X/=4;Y/=4;if(rx<.8)return;lg.globalAlpha=Math.min(1,a*m3);lg.drawImage(tintOf(c),X-rx,Y-ry,rx*2,ry*2)};
      if(l==2){const thin=(tx1-tx0)*(ty1-ty0)>2600;for(let y=ty0;y<=ty1;y++)for(let x=tx0;x<=tx1;x++){const i=y*N+x;if(thin&&(x+y)%2)continue;if(G.road[i])spot('#ffc874',x*16+8-x0,y*16+8-y0,210*(thin?1.35:1),150*(thin?1.35:1),.62);else{const b=G.bat[i]&&G.B.get(G.bat[i]);if(b&&b.pow&&b.st)spot('#ffd890',x*16+8-x0,y*16+12-y0,190,140,.4)}}}
      else for(const i of list){const o=i.o;if(!o)continue;if(o.lamp){spot('#ffc874',i.x,i.y,190,86,.95);spot('#ffd890',i.x,i.y-150/k,60,60,.5)} else if(o.b&&o.b.pow&&o.b.st){for(const v of D.lights[i.n]||[])spot(v[4],i.x+v[0]/k,i.y+v[1]/k,v[2],v[3],v[5]*.8)} else if(o.glow)spot('#ff6040',i.x,i.y-40/k,220,200,.9); else if(o.car&&!o.car.mid){const d=o.car.d;spot('#ffe6b0',i.x+DX[d]*130/k,i.y+(DY[d]*90-8)/k,d%2?110:60,d%2?28:60,.8)}}
      lg.globalAlpha=1} }
  const wi=()=>wires(g,l,x0,y0,Math.max(0,tx0-1),Math.max(0,ty0-1),tx1,Math.min(N-1,ty1+1)); let wired=l==2;
  for(const i of list){ const{q,x,y,f,flip,o}=i;
    if(o&&l<2){ if(o.man&&!o.sit){g.fillStyle='rgba(26,16,56,.30)';l?g.fillRect(x-2,y-1,5,2):g.fillRect(x-9,y-2,19,4)} else if(o.car&&o.car.kind!='boat'){g.fillStyle='rgba(26,16,56,.36)';const a=o.car.d%2;l?g.fillRect(x-q.r[4]+1,y-3,q.r[2]-1,4):g.fillRect(x-q.r[4]+5,y-10,q.r[2]-8,a?14:12)} }
    const dim=view.dim&&o&&o.b&&q.r[5]*k>300; if(dim)g.globalAlpha=.45; if(o&&o.al)g.globalAlpha=o.al; spr(g,q,x,y,f,flip); g.globalAlpha=1;
    if(lit){ e.globalCompositeOperation='destination-out';if(dim)e.globalAlpha=.45;spr(e,q,x,y,f,flip);e.globalAlpha=1;e.globalCompositeOperation='source-over';if(!(o&&o.b&&(!o.b.pow||!o.b.st))){if(dim)e.globalAlpha=.45;glow(e,q,x,y,f,flip);e.globalAlpha=1} }
    if(o&&o.c&&!(o.car&&o.car.kind=='engine')&&G.C.has(o.c))hit.push([o.c,x,y,q.r]); }
  if(!wired)wi();
  if(useL){g.globalCompositeOperation='multiply';g.imageSmoothingEnabled=true;g.drawImage(L,0,0,L.width*4,L.height*4);g.globalCompositeOperation='source-over';g.imageSmoothingEnabled=false}
  if(lit){g.globalAlpha=m3;g.drawImage(E,0,0);g.globalAlpha=1}
  const ox=Math.round((x0*k-cam.x)*cam.z+vw/2),oy=Math.round((y0*k-cam.y)*cam.z+vh/2); out.imageSmoothingEnabled=false; out.drawImage(A,0,0,w,h,ox,oy,w*s,h*s);
  hits=hit.map(([c,x,y,r])=>({c,x:ox+(x-r[4])*s,y:oy+(y-r[5])*s,w:r[2]*s,h:r[3]*s,cx:ox+x*s,cy:oy+(y-r[5]*.5)*s,fx:ox+x*s,top:oy+(y-r[5])*s}));
}
// ---------- information drawn over the scene ----------
const MAPC={pow:v=>v==2?'rgba(255,208,64,.55)':v==1?'rgba(230,60,50,.65)':null,pol:v=>v>3?`rgba(120,40,90,${.12+v/130})`:null,val:v=>`hsla(${v*1.25},75%,50%,.55)`,crime:v=>v>4?`rgba(220,40,40,${.1+v/75})`:null,slow:v=>`hsla(${Math.max(0,118-v*1.7)},85%,50%,.75)`,fire:v=>v>2?`rgba(240,110,40,${.1+v/160})`:null,police:v=>v>2?`rgba(60,120,240,${.1+v/160})`:null,clinic:v=>v>2?`rgba(60,200,170,${.1+v/160})`:null};
function glyph(g,k,x,y,u){ g.fillStyle='#16242e';g.fillRect(x-7*u,y-7*u,14*u,14*u);g.fillRect(x-1.5*u,y+7*u,3*u,3*u);g.fillStyle=k=='pow'?'#ffc84a':k=='road'?'#ff8a70':'#fff4d8'; if(k=='pow')for(const[a,b,c]of[[1,-5,2],[0,-4,2],[-1,-3,2],[-2,-2,2],[-3,-1,6],[0,0,2],[-1,1,2],[-2,2,2],[-3,3,2]])g.fillRect(x+a*u,y+b*u,c*u,u); else {g.fillRect(x-u,y-5*u,2*u,6*u);g.fillRect(x-u,y+3*u,2*u,2*u)} }
const SH=cv();let shKey='',shT=0; function tint(g){ // colors for a whole map are made as a tiny picture and stretched
  const o=view.overlay,key=o+N; if(key!=shKey||clock-shT>.6||clock<shT){ shKey=key;shT=clock; const a=Sim.maps[o],G=Sim.G,p=cv();p.width=256;p.height=1;p.g=p.getContext('2d',{willReadFrequently:true});for(let v=0;v<256;v++){const c=MAPC[o](v);if(c){p.g.fillStyle=c;p.g.fillRect(v,0,1,1)}} const pal=new Uint32Array(p.g.getImageData(0,0,256,1).data.buffer);
    SH.width=SH.height=N;const im=SH.g.createImageData(N,N),d=new Uint32Array(im.data.buffer);for(let i=0;i<N*N;i++)if(!(G.terr[i]==1&&o!='pow'&&o!='slow')&&!(o=='slow'&&!G.road[i]))d[i]=pal[Math.min(255,a[i])];SH.g.putImageData(im,0,0) }
  const[x,y]=screen(0,0);g.imageSmoothingEnabled=false;g.drawImage(SH,x,y,WW*cam.z,WW*cam.z) }
function marks(now){ const G=Sim.G,l=cur,ts=T*cam.z,[ax,ay]=world(0,0),[bx,by]=world(vw,vh),X0=clamp(Math.floor(ax/T),0,N-1),X1=clamp(Math.floor(bx/T),0,N-1),Y0=clamp(Math.floor(ay/T),0,N-1),Y1=clamp(Math.floor(by/T),0,N-1),g=out;
  if(view.overlay&&ts<14*dpr)tint(g); else if(view.overlay){const a=Sim.maps[view.overlay],f=MAPC[view.overlay];for(let y=Y0;y<=Y1;y++)for(let x=X0;x<=X1;x++){const i=y*N+x;if(G.terr[i]==1&&view.overlay!='pow'&&view.overlay!='slow')continue;if(view.overlay=='pow'&&!a[i])continue;if(view.overlay=='slow'&&!G.road[i])continue;const c=f(a[i]);if(!c)continue;const[p,q]=screen(x*T,y*T);g.fillStyle=c;g.fillRect(p|0,q|0,Math.ceil(ts)+1,Math.ceil(ts)+1)}}
  if(view.dim&&ts>14*dpr){g.strokeStyle='rgba(255,255,255,.16)';g.lineWidth=1;g.beginPath();for(let x=X0;x<=X1+1;x++){const p=Math.round(screen(x*T,0)[0])+.5;g.moveTo(p,0);g.lineTo(p,vh)}for(let y=Y0;y<=Y1+1;y++){const q=Math.round(screen(0,y*T)[1])+.5;g.moveTo(0,q);g.lineTo(vw,q)}g.stroke()}
  const u=Math.max(1,Math.round(clamp(ts/52,1,3)*dpr*.5*(l==2?.8:1.3))),bob=still?0:Math.round(Math.sin(now*3)*2*dpr);
  if(ts>12*dpr)for(let y=Y0;y<=Math.min(N-1,Y1+3);y++)for(let x=X0;x<=X1;x++){const b=G.bat[y*N+x]&&G.B.get(G.bat[y*N+x]);if(!b||!b.st||b.x!=x||b.y!=y)continue;const far=Sim.entry(b)<0||!Sim.maps.conn[Sim.entry(b)],bad=!b.pow&&b.k!='play'&&b.k!='plaza'&&b.k!='garden'&&b.k!='wind'&&b.k!='coal'&&b.k!='bigpower'&&'pow'||(far&&(b.z||Sim.KIND[b.k].jobs)||b.k&&Sim.KIND[b.k].net&&b.k!='busdepot'&&b.nt<0)&&'road';if(bad){const[p,q]=screen((b.x+b.w/2)*T,(b.y+b.h)*T-150);glyph(g,bad,Math.round(p),Math.round(q)+bob,u)}}
  if(ts>12*dpr)for(let y=Y0;y<=Y1;y++)for(let x=X0;x<=X1;x++){const i=y*N+x;if(!G.zone[i]||G.bat[i])continue;const k=!Sim.linked(x,y)?'road':Sim.maps.pow[i]!=2?'pow':0;if(k){const[p,q]=screen((x+.5)*T,(y+.5)*T);glyph(g,k,Math.round(p),Math.round(q)+bob,Math.max(1,u*.8|0))}}
  if(l==3)for(const b of burning)if(b.fire>0&&(still||Math.floor(now*3)%2)){const[p,q]=screen((b.x+.5)*T,(b.y+.5)*T),d=4*dpr;g.fillStyle='#16242e';g.fillRect(p-d-1,q-d-1,2*d+2,2*d+2);g.fillStyle='#ff5a30';g.fillRect(p-d,q-d,2*d,2*d)}
  const h=view.ghost; if(h){ for(const[x,y,ok]of h.tiles){const[p,q]=screen(x*T,y*T);g.fillStyle=ok?'rgba(120,255,150,.42)':'rgba(255,70,60,.45)';g.fillRect(p,q,ts,ts);if(h.tiles.length>500)continue;g.strokeStyle=ok?'#eafff0':'#ffd0c8';g.lineWidth=Math.max(1,dpr);g.strokeRect(p+.5,q+.5,ts-1,ts-1)}
    if(h.spr&&cur<2){const s=S[cur][h.spr],k=K[cur]*cam.z,r=s&&s.r;if(s){const[p,q]=screen(h.tiles[0][0]*T,(h.tiles[h.tiles.length-1][1]+1)*T-10);g.globalAlpha=.65;g.drawImage(s.im,r[0],r[1],r[2],r[3],p-r[4]*k,q-r[5]*k,r[2]*k,r[3]*k);g.globalAlpha=1}} }
  if(view.under)lines(g,X0,Y0,X1,Y1,ts,now); if(view.route)trail(g,view.route,ts);
  const sel=view.sel; if(sel&&sel.b){const b=G.B.get(sel.b);if(b){const[p,q]=screen(b.x*T,b.y*T),W=b.w*ts,H=b.h*ts,c=Math.min(18*dpr,ts/3),o=2*dpr+bob;g.strokeStyle='#ffc84a';g.lineWidth=3*dpr;g.beginPath();for(const[a,d,i,j]of[[p-o,q-o,1,1],[p+W+o,q-o,-1,1],[p-o,q+H+o,1,-1],[p+W+o,q+H+o,-1,-1]]){g.moveTo(a+c*i,d);g.lineTo(a,d);g.lineTo(a,d+c*j)}g.stroke()}}
  if(sel&&sel.c){const t=hits.find(i=>i.c==sel.c);if(t){const x=Math.round(t.fx),y=Math.round(t.top)-10*dpr+bob,d=dpr;g.fillStyle='#16242e';g.fillRect(x-7*d,y-9*d,14*d,8*d);g.fillRect(x-4*d,y-1*d,8*d,3*d);g.fillStyle='#ffc84a';g.fillRect(x-5*d,y-7*d,10*d,3*d);g.fillRect(x-3*d,y-4*d,6*d,3*d);g.fillRect(x-1*d,y-1*d,2*d,2*d)}}
}
// The public transport map: tunnels, track, boats and stops, drawn over a dimmed city. It is also what you see while digging.
const LINE=['#4ad0c0','#ff8a70','#b890ff','#6ac0ff','#fff4d8'];
function lines(g,X0,Y0,X1,Y1,ts,now){ const G=Sim.G,W=Math.max(2*dpr,Math.min(ts*.16,9*dpr)),c=i=>screen((i%N+.5)*T,((i/N|0)+.5)*T); g.fillStyle='rgba(16,20,36,.58)';g.fillRect(0,0,vw,vh);g.lineCap=g.lineJoin='round';
  for(const[a,col]of[[G.rail,LINE[1]],[G.sub,LINE[2]]]){ g.beginPath(); for(let y=Math.max(0,Y0-1);y<=Y1;y++)for(let x=Math.max(0,X0-1);x<=X1;x++){const i=y*N+x;if(!a[i])continue;const[p,q]=c(i);let n=0;if(x<N-1&&a[i+1]){g.moveTo(p,q);g.lineTo(p+ts,q);n=1}if(y<N-1&&a[i+N]){g.moveTo(p,q);g.lineTo(p,q+ts);n=1}if(!n){g.moveTo(p,q);g.lineTo(p+.1,q)}} g.strokeStyle='#10141f';g.lineWidth=W*1.9;g.stroke();g.strokeStyle=col;g.lineWidth=W;g.stroke() }
  const S_=Sim.stops(); g.lineWidth=W*.7;g.setLineDash([W*1.5,W*1.5]); for(const l of Sim.links())if((l.m==3||l.m==0)&&l.a<l.b){g.strokeStyle=LINE[l.m];g.globalAlpha=l.m?1:.4;g.beginPath();const p=l.p||[S_[l.a].e,S_[l.b].e];p.forEach((i,k)=>{const[a,b]=c(i);k?g.lineTo(a,b):g.moveTo(a,b)});g.stroke()} g.globalAlpha=1;g.setLineDash([]);
  if(!still)for(const l of Sim.links())if(l.m==2&&l.p.length>1){const u=mod(now*3.2/l.p.length+l.i*.37,1)*(l.p.length-1),i=u|0,[a,b]=c(l.p[i]),[d,e]=c(l.p[i+1]??l.p[i]),f=u-i;g.fillStyle='#fff';g.beginPath();g.arc(a+(d-a)*f,b+(e-b)*f,W*.62,0,7);g.fill()}
  for(const s of S_){const[a,b]=c(s.m==2?s.t:s.e),r=W*(s.m?1.5:1);g.beginPath();g.arc(a,b,r,0,7);g.fillStyle=s.on?'#fff8e8':'#8a8e9a';g.fill();g.lineWidth=W*.6;g.strokeStyle=LINE[s.m];g.stroke()} g.lineCap='butt' }
function trail(g,t,ts){ const p=Sim.path(t); if(!p||p.length<2)return; const W=Math.max(3*dpr,Math.min(ts*.09,8*dpr)),parts=t.m==2?t.o.lg[t.rev].filter(q=>!q.wait):[{m:t.car?5:4,p}],at=(q,i)=>{const a=q.p,m=q.m; if(m==1||m==2||m==3){return screen((a[i]%N+.5)*T,((a[i]/N|0)+.5)*T)} const[x,y]=wayp(a,i,t.m==2?0:t.rev,m==5||m==0,0);return screen(x,y-(m==5||m==0?22:0))};
  g.lineCap=g.lineJoin='round'; for(const[w,k]of[[W*2,1],[W,0]])for(const q of parts){ if(q.p.length<2)continue; g.setLineDash(q.m==4?[.1,W*2.2]:[]); g.lineWidth=w; g.beginPath();for(let i=0;i<q.p.length;i++){const[x,y]=at(q,i);i?g.lineTo(x,y):g.moveTo(x,y)} g.strokeStyle=k?'#10141f':q.m==5?'#ffd860':LINE[q.m];g.stroke(); if(!k&&q.m==5){g.strokeStyle='#ff5a48';const n=q.p.length,G=i=>q.p[t.rev?n-1-i:i];g.beginPath();for(let i=1;i<n;i++){const j=G(i);if(Sim.maps.slow[j]>42){const[a,b]=at(q,i-1),[c,d]=at(q,i);g.moveTo(a,b);g.lineTo(c,d)}}g.stroke()} } g.setLineDash([]);g.lineCap='butt';
  for(const[i]of Sim.stuck(t)){const[x,y]=screen((i%N+.5)*T,((i/N|0)+.5)*T),u=Math.max(1,Math.round(dpr));g.fillStyle='#10141f';g.fillRect(x-9*u,y-9*u,18*u,18*u);g.fillStyle='#ff5a48';g.fillRect(x-7*u,y-7*u,14*u,14*u);g.fillStyle='#fff';g.fillRect(x-u,y-5*u,2*u,6*u);g.fillRect(x-u,y+3*u,2*u,2*u)} }
function posOf(c){ // where to point the camera for a resident
  const G=Sim.G,r=rovers.find(r=>r.id==c.id&&r.kind!='engine'&&r.p); if(r)return onRoute(r.p,r.s/Math.max(1,(r.p.length-1)*T),0,{walk:0,train:2,freight:2,boat:3}[r.kind]??1,c.id*13&31,{}); const w=Sim.doing(c);
  if(w.trip&&w.trip.m==2&&Sim.path(w.trip)){const q=Sim.leg(w.trip,w.f);if(q)return onRoute(q.leg.p,q.f,0,q.leg.m==4?0:q.leg.m==0?1:q.leg.m==3?3:2,c.id*7&31,{})}
  if(w.trip&&w.trip.car&&Sim.path(w.trip))return drive(w.trip,w.f,c.id*7&31,{});
  if(w.trip&&Sim.path(w.trip))return onRoute(w.trip.o.p,w.f,w.trip.rev,w.trip.car,c.id*7&31,{}); const b=G.B.get(w.at); if(b)return{x:(b.x+b.w/2)*T,y:(b.y+b.h)*T-60}; return c.spot!=null?{x:(c.spot%N+.5)*T,y:(c.spot/N|0)*T}:null }
function frame(dt,simh,sp,keys){ clock+=dt;
  if(fly){fly.t=Math.min(1,fly.t+dt*1000/fly.ms);const u=fly.t,q=u<.5?4*u*u*u:1-(-2*u+2)**3/2,a=fly.a,b=fly.b;cam.z=a.z*(b.z/a.z)**q;const m=Math.abs(b.z-a.z)<1e-6?q:(1/a.z-1/cam.z)/(1/a.z-1/b.z);cam.x=a.x+(b.x-a.x)*m;cam.y=a.y+(b.y-a.y)*m;bound(cam);if(u>=1){cam={...b};fly=null}}
  else{ if(Math.abs(vel.x)+Math.abs(vel.y)>8){cam.x+=vel.x*dt;cam.y+=vel.y*dt;const f=Math.exp(-dt*5);vel.x*=f;vel.y*=f;bound(cam)} if(settle>0&&(settle-=dt)<=0){const z=snapZ(cam.z);if(Math.abs(z-cam.z)>1e-4)goto(z,cam.x,cam.y,180)}
    if(follow){const c=Sim.G.C.get(follow),p=c&&posOf(c);if(p){const f=1-Math.exp(-dt*4);cam.x+=(p.x-cam.x)*f;cam.y+=(p.y-30-cam.y+vh*.12/cam.z)*f;bound(cam)}else if(!c)follow=null} }
  if(keys.x||keys.y){fly=null;follow=null;cam.x+=keys.x*dt*vw*.7/cam.z;cam.y+=keys.y*dt*vw*.7/cam.z;bound(cam)}
  if((rt-=dt)<=0){rt=.5;manageRovers()} if(sp)moveRovers(dt,Math.min(sp,4));
  sweep(dt,sp); mood=light(Sim.G.tod); const l=level(cam.z);if(l!=cur){prev=cur;cur=l;fade=still?1:0} fade=Math.min(1,fade+dt*4.5);
  out.globalAlpha=1;if(fade<1)render(prev,clock);out.globalAlpha=fade;render(cur,clock);out.globalAlpha=1;if(N>64||cur==2)overview(cur==3?7:cur==2?1.5:.4);marks(clock) }
function hitTest(px,py){ // a resident first, then a building
  const pad=(cur==0?6:12)*dpr;let best=null,bd=1e9;if(cur<2)for(const h of hits){if(px<h.x-pad||px>h.x+h.w+pad||py<h.y-pad||py>h.y+h.h+pad)continue;const d=Math.hypot(px-h.cx,py-h.cy);if(d<bd){bd=d;best=h.c}} if(best)return{c:best};
  const[wx,wy]=world(px,py);let bb=null;for(const b of Sim.G.B.values()){const s=S[0][b.st?Sim.spriteOf(b):b.w>1?'site2':'site1'],up=s?Math.min(s.r[5],1300):b.h*T;if(wx>=b.x*T&&wx<(b.x+b.w)*T&&wy<=(b.y+b.h)*T&&wy>=(b.y+b.h)*T-Math.max(up,b.h*T)&&(!bb||b.y+b.h>bb.y+bb.h))bb=b} return bb?{b:bb.id}:null }
function icon(c,name,l=1,frame=0,W=48,H=44){ // small picture for a button or card
  const g=c.getContext('2d'),s=S[l][name],d=Math.min(3,Math.ceil(devicePixelRatio||1)+1);c.width=W*d;c.height=H*d;c.style.width=W+'px';c.style.height=H+'px';if(!s)return;const r=s.r,z=Math.min(W*d/r[2],H*d/r[3]),k=z>=1?Math.floor(z):z;g.imageSmoothingEnabled=z<1;g.imageSmoothingQuality='high';g.drawImage(s.im,r[0]+frame*r[2],r[1],r[2],r[3],Math.round((W*d-r[2]*k)/2),Math.round(H*d-r[3]*k),r[2]*k,r[3]*k)}
return{load,size,goto,zoomAt,world,screen,frame,hitTest,icon,bound,posOf,view,T,level,get cam(){return cam},set cam(c){cam=c},get TZ(){return TZ},get cur(){return cur},get dpr(){return dpr},get vw(){return vw},get vh(){return vh},vel,stop(){fly=null;vel.x=vel.y=0},settle(v=.25){settle=v},get follow(){return follow},set follow(v){follow=v},reset(){N=Sim.N;WW=N*T;rovers=[];burning=[];act=new Set();walk=null;chunks=new Map();ovSig=new Int32Array((N/CH)**2);shKey='';follow=null;fly=null;view.sel=null;view.route=null;sketch();size()},get hits(){return hits},get rovers(){return rovers},get active(){return act.size},set allday(v){allday=v},get allday(){return allday}};
})();

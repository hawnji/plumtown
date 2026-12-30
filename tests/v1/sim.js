// Plumtown: the city rules. No drawing in here, so it can also run in tests without a browser.
'use strict';
const Sim=(()=>{
const N=64, NN=N*N, INF=65535;
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const hash=s=>{let t=Math.imul(s^0x9e3779b9,0x85ebca6b);t^=t>>>13;t=Math.imul(t,0xc2b2ae35);return((t^t>>>16)>>>0)/4294967296};

// ---------- what can be built ----------
// jobs = positions, power = units used, make = units supplied, r = reach in tiles, upkeep = $ per month on top of wages
const KIND={
 coal:{n:'Coal power station',w:2,h:2,cost:3000,jobs:12,make:420,upkeep:60,pol:85,pr:9,d:'Powers about 60 full lots. Smoky, so keep it away from homes.'},
 wind:{n:'Wind turbine',w:1,h:1,cost:700,jobs:1,make:34,upkeep:6,d:'Clean power for a few streets.'},
 fire:{n:'Fire station',w:2,h:1,cost:600,jobs:10,power:4,r:15,upkeep:20,d:'Crews drive out to fires. Works best fully staffed.'},
 police:{n:'Police station',w:2,h:1,cost:600,jobs:10,power:4,r:15,upkeep:20,d:'Officers patrol on foot and by car, and crime falls nearby.'},
 clinic:{n:'Clinic',w:2,h:1,cost:700,jobs:12,power:5,r:15,upkeep:25,d:'Keeps the people around it healthy and happier.'},
 school:{n:'School',w:2,h:1,cost:600,jobs:8,power:4,r:16,upkeep:20,pupils:60,d:'A desk for 60 children, and work for teachers.'},
 depot:{n:'Taxi depot',w:2,h:1,cost:500,jobs:10,power:3,r:18,upkeep:10,d:'Hires taxi drivers. Fares pay the city and shorten long commutes.'},
 garden:{n:'Garden',w:1,h:1,cost:80,jobs:1,upkeep:2,park:14,d:'Raises land value nearby. Needs one gardener.'},
 play:{n:'Playground',w:1,h:1,cost:100,jobs:0,upkeep:3,park:14,d:'Families like living close to one.'},
 plaza:{n:'Fountain plaza',w:1,h:1,cost:160,jobs:0,upkeep:4,park:20,d:'The biggest boost to land value for its size.'},
 hall:{n:'City hall',w:2,h:1,cost:1500,jobs:14,power:5,upkeep:30,need:150,one:1,park:16,d:'Lifts approval across the whole city. Opens at 150 residents.'}};
const ZN=['','r','c','i'];
const CAP={r:[0,4,10,24,44],c:[0,4,9,20,40],i:[0,6,14,28]}, POW={r:[0,1,3,7,13],c:[0,2,5,10,18],i:[0,4,9,14]};
const VAR={r:['','abcde','abc','abc','ab'],c:['','abcdefgh','abcd','ab','ab'],i:['','abc','ab','ab']};
const NAMES={c1a:'Marigold Bakery',c1b:'Juniper Books',c1c:'Night Owl Noodles',c1d:'Plum St. Market',c1e:'Wild Fern Flowers',c1f:'Clip & Co. Barber',c1g:'Copper Kettle',c1h:'Tinker Toys',c2a:'Copper Kettle',c2b:'Plum St. Market',c2c:'Clip & Co. Barber',c2d:'Juniper Books',c3a:'Harbor Ledger',c3b:'Pennyworth Bank',c4a:'Tallow & Reed',c4b:'Lumen Press',
 i1a:'Anvil & Ace',i1b:'Larch Joinery',i1c:'Piper Pottery',i2a:'Dover Cannery',i2b:'Rook Machine Co.',i3a:'Brightwire Works',i3b:'Oxbow Foundry',fire:'Fire Station 4',police:'Police Station',clinic:'Plum St. Clinic',school:'Plum St. School',depot:'City Cabs',hall:'City Hall',coal:'Kettle Hill Power',wind:'Wind turbine',garden:'Garden',play:'Playground',plaza:'Fountain plaza'};
// role: title, outfit in the art, monthly wage
const ROLE={c1a:[['Baker','baker',2300],['Shop assistant','clerk',1900]],c1b:[['Bookseller','clerk2',2200]],c1c:[['Noodle cook','baker',2300],['Waiter','clerk',1900]],c1d:[['Grocer','clerk2',2100],['Cashier','clerk',1900]],c1e:[['Florist','gardener',2100]],c1f:[['Barber','clerk2',2200]],c1g:[['Barista','clerk',2000],['Pastry chef','baker',2300]],c1h:[['Toy maker','worker',2200],['Shop assistant','clerk',1900]],
 c3:[['Office clerk','office',3000],['Manager','exec',3900],['Analyst','office',3300]],c4:[['Editor','exec',4000],['Accountant','office',3500],['Designer','artist',3600]],i1a:[['Blacksmith','worker',2500],['Packer','worker2',2100]],i1b:[['Joiner','worker',2500],['Delivery driver','post',2200]],i1c:[['Potter','worker2',2400],['Delivery driver','post',2200]],i2:[['Machinist','worker',2700],['Packer','worker2',2200],['Delivery driver','post',2300],['Site builder','builder',2600]],i3:[['Technician','worker2',3300],['Machinist','worker',2900],['Engineer','builder',3600]],
 fire:[['Firefighter','fire',3000],['Firefighter','fire2',3000]],police:[['Police officer','cop',3000]],clinic:[['Nurse','nurse',2900],['Doctor','nurse',4300],['Nurse','nurse',2900]],school:[['Teacher','teacher',2800]],depot:[['Taxi driver','cabbie',2300]],coal:[['Boiler engineer','builder',3000],['Coal handler','worker',2500]],wind:[['Wind technician','builder',2900]],garden:[['Gardener','gardener',2100]],hall:[['City clerk','office',2800],['Planner','exec',3400]]};
const rolesOf=b=>{const s=spriteOf(b);if(b.z=='c'&&b.lv==2)return ROLE[{a:'c1g',b:'c1d',c:'c1f',d:'c1b'}[b.v]];return ROLE[s]||ROLE[s.slice(0,2)]||[['Worker','worker',2200]]};
const roleOf=(b,i)=>{const r=rolesOf(b);return r[i%r.length]};
const spriteOf=b=>b.z?b.z+b.lv+b.v:b.k;
const nameOf=b=>b.z=='r'?(['','Cottage','Row houses','Apartments','Apartment tower'][b.lv]):NAMES[spriteOf(b)]||b.k;
const FIRST='Ada Bram Cleo Dov Edie Faris Greta Hana Idris June Kofi Lena Mateo Nia Otis Priya Quinn Rosa Sami Tess Umar Vera Wes Yara Zane Alma Boris Cora Dina Emil Flora Gus Hilde Ivo Jonah Kira Levi Mina Noor Oscar Pearl Reza Silas Talia Ugo Violet Wanda Yusuf Zora Anton Bea Carlo Delia Esme Femi Gia'.split(' ');
const LAST='Abara Birch Castell Dunmore Ekwueme Fairley Garrow Holt Ibsen Jarvis Kettering Lund Marsh Nakano Okafor Pell Quill Rashid Sorrel Thorne Underhill Varga Wren Yates Zeller Ashby Bellamy Cho Delgado Everly Finch Gupta Hale Iqbal Joshi Kaur Larkin Moss Novak Orr Prado Reyes Sato Tully Vance Whitlock'.split(' ');
const LOOKS=['r0','r1','r2','r3','r4','r5','r6','r7','r8','r9','r10','r11','r12','r13','student','shopper','elder','artist','gent','parent'], KIDS=['kid','kid2','kid3','kid4'];

let G=null;      // the whole city
let rv=1;        // road version, bumps when roads or entrances change
let fields=new Map(), hooks={news(){},change(){},over(){}};
const R=()=>{G.seed=(Math.imul(G.seed,1664525)+1013904223)>>>0;return G.seed/4294967296};
const pick=a=>a[Math.floor(R()*a.length)], at=(x,y)=>y*N+x, inb=(x,y)=>x>=0&&y>=0&&x<N&&y<N;

// ---------- a new city ----------
function create(o={}){
  G={v:1,name:o.name||'Plumtown',mode:o.mode||'sandbox',free:false,fires:o.mode=='challenge',seed:(o.seed||Math.random()*1e9)>>>0,money:o.mode=='challenge'?20000:50000,tax:8,fund:100,loan:0,day:0,tod:8,red:0,peak:0,goal:0,
   terr:new Uint8Array(NN),road:new Uint8Array(NN),line:new Uint8Array(NN),zone:new Uint8Array(NN),bat:new Uint16Array(NN),B:new Map(),C:new Map(),nb:1,nc:1,hist:[],last:null,news:[],over:null,dem:{r:0,c:0,i:0},ver:1};
  terrain(G.seed%9973); wipe(); return G;
}
function terrain(s){
  const v=(x,y,f,k)=>{const X=x/f,Y=y/f,i=Math.floor(X),j=Math.floor(Y),a=X-i,b=Y-j,u=a*a*(3-2*a),w=b*b*(3-2*b),h=(p,q)=>hash(p*131+q*7919+s*17+k*991);return(h(i,j)*(1-u)+h(i+1,j)*u)*(1-w)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*w};
  const rx=y=>46+Math.sin(y/9+s)*4+Math.sin(y/4.1+s*2)*1.4, lx=12+hash(s)*10, ly=48+hash(s+1)*6;
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){ const i=at(x,y), river=Math.abs(x-rx(y))<1.9+v(x,y,7,1)*1.6, lake=Math.hypot(x-lx,(y-ly)*1.4)<4+v(x,y,4,2)*3.4;
    G.terr[i]=river||lake?1:(v(x,y,8,3)*.7+v(x,y,3,4)*.45>.68&&Math.abs(y-30)>1?2:0); }
  for(let x=0;x<N;x++){G.road[at(x,30)]=1;if(G.terr[at(x,30)]==2)G.terr[at(x,30)]=0}
}
const B0=()=>new Uint8Array(NN);
let maps={pol:B0(),val:B0(),crime:B0(),fire:B0(),police:B0(),clinic:B0(),traf:new Uint16Array(NN),park:B0(),pow:B0(),conn:B0()}, dirty=true, supply=0, used=0;
function wipe(){rv++;fields.clear();dirty=true;maps={pol:B0(),val:B0(),crime:B0(),fire:B0(),police:B0(),clinic:B0(),traf:new Uint16Array(NN),park:B0(),pow:B0(),conn:B0()};calcMaps()}
function changed(){G.ver++;dirty=true;hooks.change()}

// ---------- roads and routes ----------
function entry(b){ // the road tile in front of a building; the south side is its front
  if(b.ev===rv)return b.e; let e=-1;
  for(const[dx,dy]of b.w>1?[[0,b.h],[1,b.h]]:[[0,b.h]]) if(inb(b.x+dx,b.y+dy)&&G.road[at(b.x+dx,b.y+dy)]){e=at(b.x+dx,b.y+dy);break}
  if(e<0)for(let j=0;j<b.h&&e<0;j++)for(const dx of[-1,b.w])if(inb(b.x+dx,b.y+j)&&G.road[at(b.x+dx,b.y+j)]){e=at(b.x+dx,b.y+j);break}
  if(e<0)for(let i=0;i<b.w;i++)if(inb(b.x+i,b.y-1)&&G.road[at(b.x+i,b.y-1)]){e=at(b.x+i,b.y-1);break}
  b.ev=rv;return b.e=e;
}
const lotRoad=(x,y,w=1,h=1)=>{for(let i=0;i<w;i++){if(inb(x+i,y+h)&&G.road[at(x+i,y+h)]||inb(x+i,y-1)&&G.road[at(x+i,y-1)])return true}for(let j=0;j<h;j++){if(inb(x-1,y+j)&&G.road[at(x-1,y+j)]||inb(x+w,y+j)&&G.road[at(x+w,y+j)])return true}return false};
const linked=(x,y,w=1,h=1)=>{const c=maps.conn;for(let i=0;i<w;i++)if(inb(x+i,y+h)&&c[at(x+i,y+h)]||inb(x+i,y-1)&&c[at(x+i,y-1)])return true;for(let j=0;j<h;j++)if(inb(x-1,y+j)&&c[at(x-1,y+j)]||inb(x+w,y+j)&&c[at(x+w,y+j)])return true;return false};
const Q=new Uint16Array(NN);
function field(src){ // steps by road from every road tile to src
  let f=fields.get(src); if(f)return f; f=new Uint16Array(NN).fill(INF); f[src]=0; let a=0,b=0; Q[b++]=src;
  while(a<b){const i=Q[a++],x=i%N,d=f[i]+1;
    if(x>0&&G.road[i-1]&&f[i-1]==INF){f[i-1]=d;Q[b++]=i-1} if(x<N-1&&G.road[i+1]&&f[i+1]==INF){f[i+1]=d;Q[b++]=i+1}
    if(i>=N&&G.road[i-N]&&f[i-N]==INF){f[i-N]=d;Q[b++]=i-N} if(i<NN-N&&G.road[i+N]&&f[i+N]==INF){f[i+N]=d;Q[b++]=i+N}}
  if(fields.size>500)fields.delete(fields.keys().next().value); fields.set(src,f); return f;
}
function route(from,to){ // road tiles from one entrance to another, or null
  if(from<0||to<0)return null; const f=field(to); if(f[from]==INF)return null; const p=[from]; let i=from,last=0;
  while(i!=to){const d=f[i]-1,x=i%N,opt=[]; if(x>0&&f[i-1]==d)opt.push(-1); if(x<N-1&&f[i+1]==d)opt.push(1); if(i>=N&&f[i-N]==d)opt.push(-N); if(i<NN-N&&f[i+N]==d)opt.push(N); const s=opt.includes(last)?last:opt[0]; last=s; i+=s; p.push(i)}
  return p;
}

// ---------- building and clearing ----------
const costRoad=i=>G.terr[i]==1?60:10;
function can(tool,x,y){ // is this tile free for the tool?
  if(!inb(x,y))return false; const i=at(x,y);
  if(tool=='road')return !G.road[i]&&!G.bat[i];
  if(tool=='line')return !G.line[i]&&!G.bat[i];
  if(tool=='r'||tool=='c'||tool=='i')return G.terr[i]!=1&&!G.road[i]&&!G.bat[i]&&!G.line[i]&&ZN[G.zone[i]]!=tool;
  if(tool=='clear')return !!(G.road[i]||G.line[i]||G.bat[i]||G.zone[i]||G.terr[i]==2);
  const k=KIND[tool]; if(!k)return false;
  for(let b=0;b<k.h;b++)for(let a=0;a<k.w;a++){if(!inb(x+a,y+b))return false;const j=at(x+a,y+b);if(G.terr[j]==1||G.road[j]||G.bat[j]||G.line[j])return false}
  return true;
}
function price(tool,x,y){const i=at(x,y);return tool=='road'?costRoad(i):tool=='line'?(G.terr[i]==1?25:5):tool=='clear'?(G.bat[i]?20:2):tool.length==1?15:KIND[tool].cost}
const locked=tool=>{const k=KIND[tool];return k&&(k.need&&G.peak<k.need?`Opens at ${k.need} residents`:k.one&&[...G.B.values()].some(b=>b.k==tool)?'You already have one':'')||''};
function build(tool,tiles){ // returns {spent,n,undo} or {err}
  let sum=0; const ok=[]; for(const[x,y]of tiles)if(can(tool,x,y)){sum+=price(tool,x,y);ok.push([x,y])}
  if(!ok.length)return{err:tool=='clear'?'Nothing to clear there':'Something is in the way'}; if(locked(tool))return{err:locked(tool)};
  if(!G.free&&sum>G.money)return{err:`That costs $${sum.toLocaleString('en-US')}. The city has $${Math.floor(G.money).toLocaleString('en-US')}.`};
  if(!G.free)G.money-=sum; const undo={tool,ok,sum,was:ok.map(([x,y])=>[G.terr[at(x,y)],G.zone[at(x,y)]])};
  for(const[x,y]of ok){const i=at(x,y);
    if(tool=='road'){G.road[i]=1;G.zone[i]=0;if(G.terr[i]==2)G.terr[i]=0}
    else if(tool=='line'){G.line[i]=1;G.zone[i]=0;if(G.terr[i]==2)G.terr[i]=0}
    else if(tool=='clear'){ if(G.bat[i])raze(G.B.get(G.bat[i])); else if(G.line[i])G.line[i]=0; else if(G.road[i]){G.road[i]=0} else if(G.zone[i])G.zone[i]=0; else G.terr[i]=0 }
    else if(tool.length==1){G.zone[i]=ZN.indexOf(tool);if(G.terr[i]==2)G.terr[i]=0}
    else{const k=KIND[tool];for(let b=0;b<k.h;b++)for(let a=0;a<k.w;a++){const j=at(x+a,y+b);G.zone[j]=0;if(G.terr[j]==2)G.terr[j]=0} undo.id=add({k:tool,x,y,w:k.w,h:k.h,st:k.w>1?0:1}).id}
  }
  if(tool=='road'||tool=='clear'){rv++;fields.clear()} changed(); return{spent:sum,n:ok.length,undo};
}
function undo(u){ // puts the last piece back, if nothing has grown on it since
  if(u.tool=='clear')return false;
  u.ok.forEach(([x,y],n)=>{const i=at(x,y); if(u.id){const b=G.B.get(u.id);b&&raze(b);G.terr[i]=u.was[n][0]} else {if(G.bat[i])return; if(u.tool=='road')G.road[i]=0; else if(u.tool=='line')G.line[i]=0; G.zone[i]=u.was[n][1];G.terr[i]=u.was[n][0]}});
  if(!G.free)G.money+=u.sum; rv++;fields.clear();changed();return true;
}
function add(b){b.id=G.nb++;b.res=[];b.emp=[];b.pup=[];b.t=b.st?0:b.z?3:5;b.fire=0;b.dmg=0;b.idle=0;b.cust=0;b.want=99;b.pow=0;G.B.set(b.id,b);for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)G.bat[at(b.x+i,b.y+j)]=b.id;return b}
function raze(b){ if(!b)return;
  for(const id of b.res){const c=G.C.get(id);if(c){c.h=0;c.hd=0;c.spot=streetSpot(b);touch(c)}}
  for(const id of[...b.emp,...b.pup]){const c=G.C.get(id);if(c){c.j=0;c.ud=0;touch(c)}}
  for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)G.bat[at(b.x+i,b.y+j)]=0; G.B.delete(b.id);
}
const homes=b=>b.z=='r'&&b.st?CAP.r[b.lv]:0;
const jobCap=b=>!b.st||b.closed?0:b.z=='r'?0:b.z?CAP[b.z][b.lv]:Math.max(KIND[b.k].jobs?1:0,Math.round(KIND[b.k].jobs*Math.min(1,G.fund/100)));
const jobsWanted=b=>{if(b.fire>0)return b.emp.length;const c=jobCap(b);if(b.z&&!b.pow)return 0;return b.z=='c'&&b.lv<3?Math.min(c,b.want):c};
const staff=b=>{const k=KIND[b.k];return !k||!k.jobs?1:clamp(b.emp.length/k.jobs,0,1)};

// ---------- power, pollution, land value ----------
function calcMaps(){
  dirty=false; const m=maps; m.pow.fill(0); supply=used=0; const seen=new Uint8Array(NN), cond=i=>G.road[i]||G.line[i]||G.bat[i]||G.zone[i];
  for(const b of G.B.values())b.pow=0;
  for(const p of G.B.values()){ const k=KIND[p.k]; if(!k||!k.make||!p.st)continue; const s=at(p.x,p.y); if(seen[s])continue;
    const q=[s]; seen[s]=1; let cap=0; const order=[]; for(let a=0;a<q.length;a++){const i=q[a],x=i%N,id=G.bat[i]; if(id&&!order.includes(id))order.push(id);
      for(const j of[x>0?i-1:-1,x<N-1?i+1:-1,i-N,i+N])if(j>=0&&j<NN&&!seen[j]&&cond(j)){seen[j]=1;q.push(j)}}
    for(const id of order){const b=G.B.get(id),kk=KIND[b.k];if(kk&&kk.make&&b.st&&!b.fire)cap+=kk.make*(.5+.5*staff(b))}
    supply+=cap; for(const id of order){const b=G.B.get(id),u=b.z?POW[b.z][b.lv]:KIND[b.k].power||0; if(cap>=u){cap-=u;used+=u;b.pow=1}else b.pow=0}
    for(const i of q)m.pow[i]=G.bat[i]?(G.B.get(G.bat[i]).pow?2:1):cap>0?2:1;
  }
  m.conn.fill(0); const cq=[]; for(let k=0;k<N;k++)for(const i of[k,NN-N+k,k*N,k*N+N-1])if(G.road[i]&&!m.conn[i]){m.conn[i]=1;cq.push(i)}
  for(let a=0;a<cq.length;a++){const i=cq[a],x=i%N;for(const j of[x>0?i-1:-1,x<N-1?i+1:-1,i-N,i+N])if(j>=0&&j<NN&&!m.conn[j]&&G.road[j]){m.conn[j]=1;cq.push(j)}}
  const pol=new Float32Array(NN),park=new Float32Array(NN),cov={fire:new Float32Array(NN),police:new Float32Array(NN),clinic:new Float32Array(NN)},dens=new Float32Array(NN);
  const stamp=(a,b,v,r)=>{const cx=b.x+(b.w-1)/2,cy=b.y+(b.h-1)/2;for(let y=Math.max(0,Math.ceil(cy-r));y<=Math.min(N-1,cy+r);y++)for(let x=Math.max(0,Math.ceil(cx-r));x<=Math.min(N-1,cx+r);x++){const d=Math.hypot(x-cx,y-cy)/r;if(d<1)a[at(x,y)]+=v*(1-d*d)}};
  for(const b of G.B.values()){ if(!b.st)continue; const k=KIND[b.k];
    if(b.z=='i')stamp(pol,b,[0,20,34,b.v=='a'?8:40][b.lv],[0,3.5,4.5,5][b.lv]); if(k&&k.pol)stamp(pol,b,k.pol,k.pr); if(k&&k.park)stamp(park,b,k.park*(k.jobs?.4+.6*staff(b):1),b.k=='hall'?7:4.5);
    if(cov[b.k]&&(b.pow||0))stamp(cov[b.k],b,130*staff(b),k.r); if(b.z=='r'||b.z=='c')stamp(dens,b,b.lv*2,4); }
  const jl=stats().rate;
  for(let i=0;i<NN;i++){ const x=i%N,y=i/N|0; let w=0; for(let d=1;d<=3;d++){if(x>=d&&G.terr[i-d]==1||x<N-d&&G.terr[i+d]==1||y>=d&&G.terr[i-d*N]==1||y<N-d&&G.terr[i+d*N]==1){w=(4-d)*4;break}}
    const p=clamp(pol[i]+Math.min(20,m.traf[i]*.25),0,100); m.pol[i]=p; for(const k of['fire','police','clinic'])m[k][i]=clamp(cov[k][i],0,100);
    m.crime[i]=clamp((dens[i]>0?6+dens[i]*.7+jl*90:0)-m.police[i]*.45,0,100); m.park[i]=clamp(park[i],0,40);
    m.val[i]=clamp(30+w+m.park[i]+Math.min(26,dens[i]*.8)+m.clinic[i]*.05+m.fire[i]*.04+m.police[i]*.04-p*.55-m.crime[i]*.35,0,100); }
}

// ---------- residents ----------
let st=null;
function stats(){ let kids=0,work=0,jobless=0,homeless=0,mood=0,happy=0; for(const c of G.C.values()){mood+=c.mood;if(c.mood>=50)happy++;if(!c.h)homeless++;if(c.a<18)kids++;else if(c.j)work++;else jobless++}
  let cap=0,vac=0,open=0,jc=0,ji=0,js=0; for(const b of G.B.values()){const hc=b.z=='r'?CAP.r[b.lv]:0;if(b.st&&hc){cap+=hc;vac+=Math.max(0,hc-b.res.length)}else if(hc)cap+=0;const w=jobsWanted(b);open+=Math.max(0,w-b.emp.length);if(b.z=='c')jc+=CAP.c[b.lv];else if(b.z=='i')ji+=CAP.i[b.lv];else if(!b.z)js+=jobCap(b)}
  const n=G.C.size; return st={pop:n,kids,work,jobless,homeless,rate:work+jobless?jobless/(work+jobless):0,mood:n?mood/n:60,approve:n?Math.round(happy/n*100):100,cap,vac,open,jc,ji,js,supply:Math.round(supply),used}; }
const touch=c=>{c.tv=0};
function newcomer(home,fam,kid){ const c={id:G.nc++,n:pick(FIRST)+' '+fam,a:kid?5+Math.floor(R()*12):19+Math.floor(R()*44),h:home.id,j:0,ro:0,m:1600+Math.floor(R()*2600),mood:62,ud:0,hd:0,s:0,sh:R(),lk:0,bd:G.day};c.lk=pick(kid?KIDS:LOOKS);G.C.set(c.id,c);home.res.push(c.id);touch(c);return c }
function leave(c){ quit(c); if(c.h){const b=G.B.get(c.h);b&&(b.res=b.res.filter(i=>i!=c.id))} G.C.delete(c.id) }
function quit(c){ if(c.j){const b=G.B.get(c.j);if(b){b.emp=b.emp.filter(i=>i!=c.id);b.pup=b.pup.filter(i=>i!=c.id)}} c.j=0;touch(c) }
const where=c=>{const b=c.h&&G.B.get(c.h);return b?entry(b):c.spot==null?-1:c.spot};
function streetSpot(b){ // someone without a home stays near a park, or on a pavement close by
  let best=-1,bd=1e9; for(const p of G.B.values())if(KIND[p.k]&&KIND[p.k].park&&p.k!='hall'){const d=Math.hypot(p.x-b.x,p.y-b.y)+R()*16,e=entry(p);if(d<bd&&e>=0){bd=d;best=e}} if(best>=0)return best;
  for(let r=1;r<20;r++)for(let k=0;k<8;k++){const x=b.x+Math.round((R()*2-1)*r),y=b.y+Math.round((R()*2-1)*r);if(inb(x,y)&&G.road[at(x,y)])return at(x,y)} return at(1,30); }
function seekJob(c,min=0){ const e=where(c); if(e<0)return; const f=field(e); let best=null,bs=min;
  for(const b of openJobs){ if(b.emp.length>=jobsWanted(b))continue; const t=entry(b); if(t<0||f[t]==INF)continue; const ri=b.emp.length%rolesOf(b).length, s=rolesOf(b)[ri][2]*(.75+R()*.5)-f[t]*28+(b.k?500:0); if(s>bs){bs=s;best=[b,ri]} }
  if(best){quit(c);c.j=best[0].id;c.ro=best[1];c.ud=0;c.sh=R();best[0].emp.push(c.id);touch(c);return true} }
let openJobs=[];
function seekHome(c){ const e=where(c); let o=[...G.B.values()].filter(b=>homes(b)>b.res.length&&!b.fire); if(!o.length)return; const f=e>=0?field(e):null; o=o.filter(b=>entry(b)>=0&&(!f||f[entry(b)]<INF)); if(!o.length)return; const b=pick(o); c.h=b.id;c.hd=0;c.spot=null;b.res.push(c.id);touch(c);return true }
function seekShop(c){ const e=where(c); c.s=0; if(e<0)return; const f=field(e); let bs=1e9; for(const b of G.B.values())if(b.z=='c'&&b.lv<3&&b.st&&b.emp.length&&!b.closed||KIND[b.k]&&KIND[b.k].park){const t=entry(b);if(t<0||f[t]==INF)continue;const d=(f[t]+2)*(.5+R())*(b.z?1:1.8);if(d<bs){bs=d;c.s=b.id}} touch(c) }
// Each resident's day: out to work or school, back, and an errand. Times are hours; trips are real routes along roads.
function trips(c){ if(c.tv===rv)return c.tr; c.tv=rv; c.tr=[]; const h=where(c), j=G.B.get(c.j), taxi=c.h&&maps.taxi;
  const go=(to,t0,stay)=>{const p=route(h,to);if(!p)return;const car=p.length>9&&c.a>=18,sp=car?10:2.3,d=clamp(p.length/sp,.25,3.4);c.tr.push({t:(t0+24)%24,d,p,car,rev:0},{t:(t0+d+stay)%24,d,p,car,rev:1,in:stay});};
  if(h<0)return c.tr;
  if(j){ const t=entry(j),svc=['fire','police','clinic','coal','depot'].includes(j.k)?c.sh:0, s=c.a<18?7.4+c.sh*.7:svc>.8?21+c.sh:svc>.55?13+c.sh*2:6.3+c.sh*3.1; if(t>=0)go(t,s,c.a<18?6.5:8); c.work=[s,c.a<18?6.5:8] } else c.work=null;
  const s=G.B.get(c.s); if(s&&entry(s)>=0&&c.a>=16){ const base=!j?9.5+c.sh*8:(c.work[0]<10?18+c.sh*2.4:c.work[0]<20?8+c.sh*2:14+c.sh*2.5); go(entry(s),base,.6+c.sh) }
  return c.tr; }
const commute=c=>{const t=trips(c);return t.length&&c.j?t[0].p.length-1:0};
function doing(c,tod=G.tod){ // where is this person right now?
  for(const t of trips(c)){const k=(tod-t.t+24)%24;if(k<t.d)return{trip:t,f:k/t.d}} 
  for(let i=0;i<c.tr.length;i+=2){const o=c.tr[i],b=c.tr[i+1],k=(tod-o.t+24)%24;if(k>=o.d&&k<o.d+b.in)return{at:i==0&&c.j?c.j:c.s,work:i==0&&!!c.j}} return{at:c.h,home:1} }

// ---------- the clock ----------
function step(h){ // h = hours to advance
  if(G.over)return; const a=Math.floor(G.tod); G.tod+=h; if(G.tod>=24){G.tod-=24;G.day++;hour(0);midnight()} else if(Math.floor(G.tod)!=a)hour(Math.floor(G.tod)); }
let grew=0;
function hour(h){
  if(dirty)calcMaps(); const s=stats(), P=s.pop, tf=1+(8-G.tax)*.045, all=[...G.B.values()];
  let pr=0,pc=0,pi=0; for(const b of all)if(!b.st&&b.z){const v=CAP[b.z][b.lv];b.z=='r'?pr+=v:b.z=='c'?pc+=v:pi+=v}
  const jobs=s.open-s.jobless; // positions nobody in town can fill
  G.dem={r:clamp((10+jobs*1.15-s.vac-pr+(s.mood-55)*.3)*tf+(P<30?6:0),-60,120),c:clamp((4+P*.38-s.jc)*tf,-60,120),i:clamp((14+P*.43-s.ji)*tf,-60,120)};
  // construction
  for(const b of all)if(!b.st&&(b.t-=1)<=0){b.st=1;changed()}
  // new lots
  const lots={r:[],c:[],i:[]}; for(let i=0;i<NN;i++)if(G.zone[i]&&!G.bat[i]&&maps.pow[i]==2&&linked(i%N,i/N|0))lots[ZN[G.zone[i]]].push(i);
  for(const z of'rci'){ let d=G.dem[z],n=Math.min(5,Math.ceil(d/14)); while(n-->0&&d>1&&lots[z].length){const k=lots[z].map(i=>[i,maps.val[i]*(z=='i'?-.3:1)+R()*50]).sort((a,b)=>b[1]-a[1])[0][0]; lots[z].splice(lots[z].indexOf(k),1);add({z,lv:1,v:pick(VAR[z][1]),x:k%N,y:k/N|0,w:1,h:1,st:0});d-=CAP[z][1];changed()} }
  // busy lots grow taller where land is worth it
  for(let n=0;n<Math.ceil(all.length/14);n++){const b=pick(all);if(!b||!b.z||!b.st||b.closed||b.fire||!b.pow)continue;const c=CAP[b.z],top=c.length-1; if(b.lv>=top)continue; const full=b.z=='r'?b.res.length/c[b.lv]:b.emp.length/c[b.lv],gain=c[b.lv+1]-c[b.lv],v=maps.val[at(b.x,b.y)],need=b.z=='i'?[0,0,18][b.lv]:[0,33,47,62][b.lv]; const older=G.day-(b.born||0)>=1;
    if(older&&full>=.75&&G.dem[b.z]>gain*.35&&v>=need){b.lv++;b.v=pick(VAR[b.z][b.lv]);b.st=0;b.t=2+b.lv;b.born=G.day;for(const id of b.emp){const p=G.C.get(id);p&&(p.ro%=rolesOf(b).length)}changed()}}
  // work: people look for jobs themselves
  openJobs=all.filter(b=>b.emp.length<jobsWanted(b)); let tries=70; for(const c of G.C.values()){ if(c.id%24!=h&&(c.a<18||c.j||tries--<=0))continue;
    if(c.a<18){ if(!c.j&&R()<.6)schoolSeek(c,all) } else if(!c.j)seekJob(c); else if(R()<.05){const b=G.B.get(c.j),w=b?roleOf(b,c.ro)[2]:0;seekJob(c,w*1.12+(b&&b.k?500:0))}
    if(!c.h&&(c.j||c.m>500))seekHome(c); if(c.id%24==h){if(!c.s||R()<.35)seekShop(c);feel(c)} }
  // people move to town
  if(s.vac>0&&s.jobless<4+s.work*.06){ let n=Math.min(s.vac,Math.ceil((3+Math.max(0,jobs)*.22)*clamp(s.mood/58,.2,1.4))); const o=all.filter(b=>homes(b)>b.res.length&&b.pow&&!b.fire&&entry(b)>=0&&maps.conn[entry(b)]); while(n>0&&o.length){const b=pick(o),room=homes(b)-b.res.length;if(room<=0){o.splice(o.indexOf(b),1);continue}const fam=pick(LAST),k=Math.min(room,1+Math.floor(R()*R()*4.5));for(let i=0;i<k;i++)newcomer(b,fam,i>1||i==1&&R()<.25);n-=k} }
  burn(all,h); stats(); if(P>G.peak){const o=G.peak;G.peak=P;for(const[m,t]of[[50,'a hamlet'],[150,'a village'],[400,'a town'],[1000,'a city'],[2000,'a big city']])if(o<m&&P>=m){news(`${G.name} is now ${t} with ${m} residents.`,'good');if(m==150)news('City hall is ready to build.','good')}}
}
function schoolSeek(c,all){ const e=where(c);if(e<0)return;const f=field(e);let b=null,d=40;for(const s of all)if(s.k=='school'&&s.st&&s.pow&&s.emp.length&&s.pup.length<60*staff(s)){const t=entry(s);if(t>=0&&f[t]<d){d=f[t];b=s}}if(b){c.j=b.id;b.pup.push(c.id);touch(c)} }
function feel(c){ const b=G.B.get(c.h),i=b?at(b.x,b.y):0; let t=46; const why=[]; const add_=(v,s)=>{t+=v;if(Math.abs(v)>=3)why.push([Math.round(v),s])};
  if(c.a>=18)c.j?add_(12,'Has a job'):add_(-18,'Out of work'); else c.j?add_(10,'Goes to school'):add_(-4,'No school place');
  if(!b)add_(-30,'No home');else{const v=maps.val[i];add_((v-35)*.28,v>=35?'Nice neighborhood':'Shabby neighborhood');add_(-maps.pol[i]*.3,'Bad air');add_(-maps.crime[i]*.3,'Crime nearby');add_(maps.clinic[i]*.07,'Clinic nearby');if(!b.pow)add_(-16,'Power is out')}
  add_((8-G.tax)*2,G.tax>8?'High taxes':'Low taxes'); const k=commute(c);if(k>14)add_(-Math.min(12,(k-14)*.6)*(taxis()?.5:1),'Long trip to work'); if(hall())add_(4,'Proud of city hall');
  c.mood=clamp(c.mood+(clamp(t,0,100)-c.mood)*.45,0,100); c.why=why.sort((a,b)=>Math.abs(b[0])-Math.abs(a[0])).slice(0,4); }
const hall=()=>{for(const b of G.B.values())if(b.k=='hall'&&b.st&&b.emp.length>3)return 1;return 0}, taxis=()=>{let n=0;for(const b of G.B.values())if(b.k=='depot'&&b.st)n+=b.emp.length;return n};
function midnight(){ // one day on the street is one month on the calendar
  const s=stats(); maps.traf.fill(0); let wages=0,biz=0,svc=0,up=0,roads=0,cust=new Map();
  for(const c of [...G.C.values()]){ const j=G.B.get(c.j); for(const t of trips(c))if(t.car)for(const i of t.p)maps.traf[i]++; if(c.s)cust.set(c.s,(cust.get(c.s)||0)+1);
    if(c.a>=18){ if(j){const w=roleOf(j,c.ro)[2];wages+=w;c.m=Math.min(6500,c.m+w*.2);c.ud=0;if(j.z)biz+=w*.55;else svc+=9*G.fund/100}else{c.ud++;c.m-=1500} }
    if(c.h&&c.m<0&&!c.j&&c.a>=18){const b=G.B.get(c.h);if(b){b.res=b.res.filter(i=>i!=c.id);c.spot=streetSpot(b)}c.h=0;c.hd=0;c.m=0;touch(c)} else if(!c.h){c.hd++;if(c.m<0)c.m=0}
    if(!c.h&&c.hd>7&&R()<.4||c.ud>9&&R()<.25||c.mood<14&&R()<.3)leave(c); }
  for(const b of[...G.B.values()]){ if(!b.st)continue; const k=KIND[b.k]; if(k)up+=k.upkeep;
    if(b.z=='c'&&b.lv<3){ b.cust=Math.round((b.cust||0)*.4+(cust.get(b.id)||0)*.6); b.want=Math.max(2,Math.ceil(b.cust/1.7)+1); if(b.emp.length>b.want+1){const c=G.C.get(b.emp[b.emp.length-1]);c&&quit(c)} }
    if(b.z=='c'||b.z=='i'){ if(!b.emp.length){b.idle++; if(b.idle>=4&&!b.closed){b.closed=1;news(`${nameOf(b)} closed. It could not find workers.`,'bad');changed()} if(b.idle>=9){raze(b);changed()} }else{b.idle=0;b.closed=0} } if(b.closed&&s.jobless>4&&R()<.4){b.closed=0;b.idle=0;changed()} }
  for(let i=0;i<NN;i++)if(G.road[i])roads+=.35;
  const t=G.tax/100,L={homes:Math.round(wages*t*.014),business:Math.round(biz*t*.013),fares:Math.round(Math.min(taxis()*14,s.pop*.6)),pay:-Math.round(svc),upkeep:-Math.round(up),roads:-Math.round(roads),loan:0};
  if(G.loan>0){L.loan=-Math.min(G.loan,275);G.loan+=L.loan} L.net=Object.values(L).reduce((a,b)=>a+b,0); G.last=L; if(!G.free)G.money+=L.net;
  dirty=true; G.hist.push([G.day,s.pop,Math.round(G.money),s.approve,Math.round(s.rate*100)]); if(G.hist.length>240)G.hist.shift();
  if(G.mode=='sandbox'&&G.money<0){G.money=5000;news('A state grant of $5,000 tops up the city. Sandbox cities never go broke.','good')}
  if(G.mode=='challenge'){ if(G.money<0){G.red++;news(G.red<3?`The city is in debt. ${3-G.red} month${G.red==2?'':'s'} left to fix it.`:'The city is bankrupt.','bad');if(G.red>=3)return end('broke')}else G.red=0;
    if(G.day%12==11&&G.day>12)news('Election next month. More than half of residents need to be happy.','info'); if(G.day%12==0&&G.day>=24&&s.pop>=20){if(s.approve>=50)news(`You won the election with ${s.approve}% of the vote.`,'good');else return end('vote',s.approve)} }
  if(s.pop>20){ if(s.rate>.18&&G.day%3==0)news(`${s.jobless} people are out of work. Zone more shops or industry.`,'bad'); else if(s.open>s.pop*.25&&s.vac<4&&G.day%3==0)news('Businesses cannot find workers. Zone more homes.','info'); if(s.homeless>3&&G.day%2==0)news(`${s.homeless} people have no home tonight.`,'bad'); if(supply<used*1.08+4&&G.day%2)news('Power is nearly used up. Build another plant.','bad') }
  changed(); }
function end(why,v){G.over={why,v};news(why=='vote'?`Voted out with ${v}% support.`:'The city is bankrupt.','bad');hooks.over(G.over)}
function burn(all,h){
  if(G.fires&&G.C.size>120&&G.day>=8&&R()<.0011*Math.sqrt(G.B.size)){const o=all.filter(b=>b.st&&!b.fire&&!(KIND[b.k]&&(KIND[b.k].park||KIND[b.k].make)));if(o.length){const b=pick(o);ignite(b)}}
  for(const b of all){ if(!b.fire||!G.B.has(b.id))continue; if(b.crew){b.fire-=34*b.crew;if(b.fire<=0){b.fire=0;b.dmg=0;b.crew=0;news(`Firefighters saved ${nameOf(b)}.`,'good');changed();continue}} else b.fire=Math.min(100,b.fire+9+(b.pow?0:2)); b.dmg+=b.fire*.07;
    if(b.fire>70&&R()<.10){const i=[[1,0],[-1,0],[0,1],[0,-1]][Math.floor(R()*4)],x=b.x+i[0],y=b.y+i[1];const o=inb(x,y)&&G.B.get(G.bat[at(x,y)]);if(o&&!o.fire&&o.id!=b.id&&R()<1-maps.fire[at(x,y)]/130)ignite(o,1)}
    if(b.dmg>=100){news(`${nameOf(b)} burned down.`,'bad');raze(b);changed()} } }
function ignite(b,q){b.fire=22;b.dmg=0;b.crew=0;if(!q)news(`Fire at ${nameOf(b)}!`,'bad',b);hooks.fire&&hooks.fire(b);changed()}
function news(t,k='info',b){const e={t,k,day:G.day,x:b?b.x:null,y:b?b.y:null};G.news.unshift(e);if(G.news.length>30)G.news.pop();hooks.news(e)}
function borrow(){if(G.loan>0)return false;G.money+=5000;G.loan=5500;return true}

// ---------- save and load ----------
const pack=a=>{let s='',i=0;while(i<a.length){let n=1;while(i+n<a.length&&a[i+n]==a[i]&&n<999)n++;s+=(n>1?n:'')+String.fromCharCode(97+a[i]);i+=n}return s};
const unpack=(s,a)=>{let i=0;for(const m of s.matchAll(/(\d*)([a-z])/g)){const n=m[1]?+m[1]:1;a.fill(m[2].charCodeAt(0)-97,i,i+n);i+=n}return a};
function save(){const o={...G,terr:pack(G.terr),road:pack(G.road),line:pack(G.line),zone:pack(G.zone),bat:0};
  o.B=[...G.B.values()].map(b=>({...b,res:0,ev:undefined,e:undefined,crew:0})); o.C=[...G.C.values()].map(c=>[c.id,c.n,c.a,c.h,c.j,c.ro,Math.round(c.m),Math.round(c.mood),c.ud,c.hd,c.s,+c.sh.toFixed(3),c.lk,c.spot??null]); return JSON.stringify(o)}
function load(txt){const o=JSON.parse(txt);if(o.v!==1)throw Error('save version');for(const k of['terr','road','line','zone'])o[k]=unpack(o[k],new Uint8Array(NN));o.bat=new Uint16Array(NN);
  o.B=new Map(o.B.map(b=>[b.id,Object.assign(b,{res:[],emp:[],pup:[]})]));for(const b of o.B.values())for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)o.bat[at(b.x+i,b.y+j)]=b.id;
  o.C=new Map(o.C.map(a=>{const[id,n,ag,h,j,ro,m,mood,ud,hd,s,sh,lk,spot]=a;return[id,{id,n,a:ag,h,j,ro,m,mood,ud,hd,s,sh,lk,spot,tv:0}]}));
  for(const c of o.C.values()){const h=o.B.get(c.h),j=o.B.get(c.j);h?h.res.push(c.id):c.h=0;j?(c.a<18?j.pup:j.emp).push(c.id):c.j=0} G=o;wipe();stats();return G}

// ---------- a small town to look at first ----------
function sample(){ create({name:'Plumtown',mode:'sandbox',seed:4242}); G.free=true; const rect=(t,x0,y0,x1,y1)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);const r=build(t,a);return r};
  for(let i=0;i<NN;i++){const x=i%N,y=i/N|0;if(G.terr[i]==1&&x<38&&x>14&&y>17&&y<43)G.terr[i]=0}
  for(const y of[21,24,27,33,36,39])rect('road',18,y,36,y); for(const x of[18,24,30,36])rect('road',x,21,x,39);
  rect('coal',38,21,38,21); rect('coal',38,18,38,18); rect('coal',38,15,38,15); rect('road',37,15,37,23); rect('road',36,24,37,24); rect('road',37,27,41,27);
  for(const[k,x,y]of[['fire',22,29],['police',28,29],['clinic',19,32],['school',25,32],['depot',31,32],['hall',26,29],['plaza',25,29],['garden',21,26],['play',22,35],['garden',28,38],['plaza',27,32],['play',33,38],['garden',19,38],['wind',39,26],['wind',40,26],['wind',41,26]])rect(k,x,y,x,y);
  rect('c',19,28,35,29); rect('c',19,31,35,32); rect('r',19,22,23,26); rect('r',25,22,29,26); rect('r',19,34,35,35); rect('r',19,37,35,38); rect('i',31,22,35,26); rect('i',37,26,38,26);rect('i',37,28,41,28);rect('i',13,29,17,29);rect('i',13,31,17,31); G.peak=150; rect('hall',26,29,26,29);
  for(let h=0;h<24*14;h++)step(1); G.free=false; G.money=30000; G.news=[]; G.tod=9; G.goal=99; stats(); return G }
return {N,KIND,CAP,ZN,create,load,save,sample,step,build,undo,can,price,locked,entry,route,field,trips,doing,commute,feel,stats,news,borrow,ignite,rolesOf,roleOf,spriteOf,nameOf,homes,jobCap,jobsWanted,staff,lotRoad,linked,hash,calcMaps,taxis,POW,
  get G(){return G},get maps(){return maps},get st(){return st||stats()},get rv(){return rv},hooks,set quiet(v){}}
})();
if(typeof module!='undefined')module.exports=Sim;

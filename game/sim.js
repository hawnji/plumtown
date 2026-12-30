// Plumtown: the city rules. No drawing in here, so it can also run in tests without a browser.
'use strict';
const Sim=(()=>{
const REACH=100, FAR=65535; // nobody drives or walks further than this many road tiles, but trains, subways and ferries can take them on
// Travel time is counted in units: a car crosses a quiet street tile in 8, and 80 units make an hour of the street clock.
let N=64, NN=N*N;
const clamp=(v,a,b)=>v<a?a:v>b?b:v;
const hash=s=>{let t=Math.imul(s^0x9e3779b9,0x85ebca6b);t^=t>>>13;t=Math.imul(t,0xc2b2ae35);return((t^t>>>16)>>>0)/4294967296};

// ---------- what can be built ----------
// jobs = positions, power = units used, make = units supplied, r = reach in tiles, upkeep = $ per month on top of wages
const KIND={
 coal:{n:'Coal power station',w:2,h:2,cost:3000,jobs:12,make:420,upkeep:60,pol:85,pr:9,d:'Powers about 60 full lots. Smoky, so keep it away from homes.'},
 bigpower:{n:'Big power station',w:2,h:2,cost:16000,jobs:40,make:3200,upkeep:420,need:1000,pol:30,pr:6,d:'Runs a whole district, about 4,500 people. Opens at 1,000 residents.'},
 wind:{n:'Wind turbine',w:1,h:1,cost:700,jobs:1,make:34,upkeep:6,d:'Clean power for a few streets.'},
 fire:{n:'Fire station',w:2,h:1,cost:600,jobs:10,power:4,r:15,upkeep:20,d:'Crews drive out to fires. Works best fully staffed.'},
 police:{n:'Police station',w:2,h:1,cost:600,jobs:10,power:4,r:15,upkeep:20,d:'Officers patrol on foot and by car, and crime falls nearby.'},
 clinic:{n:'Clinic',w:2,h:1,cost:700,jobs:12,power:5,r:15,upkeep:25,d:'Keeps the people around it healthy and happier.'},
 school:{n:'School',w:2,h:1,cost:600,jobs:8,power:4,r:16,upkeep:20,pupils:60,d:'A desk for 60 children, and work for teachers.'},
 depot:{n:'Taxi depot',w:2,h:1,cost:500,jobs:10,power:3,r:18,upkeep:10,d:'Hires taxi drivers. Fares pay the city and shorten long commutes.'},
 garden:{n:'Garden',w:1,h:1,cost:80,jobs:1,upkeep:2,park:14,d:'Raises land value nearby. Needs one gardener.'},
 play:{n:'Playground',w:1,h:1,cost:100,jobs:0,upkeep:3,park:14,d:'Families like living close to one.'},
 plaza:{n:'Fountain plaza',w:1,h:1,cost:160,jobs:0,upkeep:4,park:20,d:'The biggest boost to land value for its size.'},
 hall:{n:'City hall',w:2,h:1,cost:1500,jobs:14,power:5,upkeep:30,need:150,one:1,park:16,d:'Lifts approval across the whole city. Opens at 150 residents.'},
 // new kinds go at the end: saved cities refer to them by position
 hospital:{n:'Hospital',w:2,h:2,cost:6500,jobs:60,power:18,r:36,upkeep:170,need:1500,cov:'clinic',plus:8,d:'Looks after a whole district, far beyond what a clinic can reach. Opens at 1,500 residents.'},
 highschool:{n:'High school',w:2,h:2,cost:4800,jobs:32,power:12,upkeep:110,need:1000,pupils:300,from:12,plus:6,d:'Desks for 300 pupils aged 12 and up, which frees space in the smaller schools. Opens at 1,000 residents.'},
 stadium:{n:'Stadium',w:3,h:3,cost:18000,jobs:50,power:30,upkeep:380,need:4000,one:1,fun:1,plus:14,d:'Tickets earn money, people spend evenings here, and the whole city is happier. Opens at 4,000 residents.'},
 airport:{n:'Airport',w:4,h:3,cost:42000,jobs:90,power:40,upkeep:700,need:8000,one:1,pol:45,pr:9,d:'Visitors bring money, and shops and industry grow faster. Loud, so keep it away from homes. Opens at 8,000 residents.'},
 busdepot:{n:'Bus depot',w:2,h:1,cost:900,jobs:14,power:4,upkeep:30,net:1,d:'Hires bus drivers. Each driver carries about 60 riders a day between your bus stops.'},
 station:{n:'Train station',w:2,h:1,cost:1500,jobs:12,power:6,upkeep:45,net:1,plus:3,d:'Place it touching railway track, with a road on another side. Trains run between linked stations, however far apart.'},
 railyard:{n:'Rail yard',w:3,h:2,cost:4000,jobs:26,power:10,upkeep:90,net:1,pol:14,pr:4,d:'Factories send their goods here instead of driving them out of town. Place it touching track that runs to the edge of the map.'},
 metro:{n:'Subway station',w:1,h:1,cost:2500,jobs:6,power:6,upkeep:60,net:1,plus:4,d:'Place it on top of a subway tunnel. Fast, quiet, and nothing has to be knocked down.'},
 ferry:{n:'Ferry dock',w:1,h:1,cost:1200,jobs:6,power:2,upkeep:35,net:1,plus:3,d:'Place it on the shore beside a road. Boats run between docks on the same water.'}};
const ROADS=['','Street','Avenue','Highway'], MODES=['Bus','Train','Subway','Ferry'];
// Four full lots in a square can join into one building of the level below, two tiles by two.
const BIG={r:5,c:5,i:4}, sizeOf=(z,lv)=>lv>=BIG[z]?2:1;
const ZN=['','r','c','i'];
const CAP={r:[0,4,10,24,44,240],c:[0,4,9,20,40,220],i:[0,6,14,28,150]}, POW={r:[0,1,3,7,13,64],c:[0,2,5,10,18,88],i:[0,4,9,14,68]};
const VAR={r:['','abcde','abc','abc','ab','ab'],c:['','abcdefgh','abcd','ab','ab','abc'],i:['','abc','ab','ab','ab']};
const NAMES={c1a:'Marigold Bakery',c1b:'Juniper Books',c1c:'Night Owl Noodles',c1d:'Plum St. Market',c1e:'Wild Fern Flowers',c1f:'Clip & Co. Barber',c1g:'Copper Kettle',c1h:'Tinker Toys',c2a:'Copper Kettle',c2b:'Plum St. Market',c2c:'Clip & Co. Barber',c2d:'Juniper Books',c3a:'Harbor Ledger',c3b:'Pennyworth Bank',c4a:'Tallow & Reed',c4b:'Lumen Press',c5a:'Tallow & Reed Tower',c5b:'Lumen Plaza',c5c:'Harbor Ledger Building',r5a:'Orchard Towers',r5b:'Larkspur Court',i4a:'Brightwire Campus',i4b:'Oxbow Steelworks',hospital:'City Hospital',highschool:'High School',stadium:'Plum Park',airport:'Marigold Field Airport',
 i1a:'Anvil & Ace',i1b:'Larch Joinery',i1c:'Piper Pottery',i2a:'Dover Cannery',i2b:'Rook Machine Co.',i3a:'Brightwire Works',i3b:'Oxbow Foundry',fire:'Fire Station 4',police:'Police Station',clinic:'Plum St. Clinic',school:'Plum St. School',depot:'City Cabs',hall:'City Hall',coal:'Kettle Hill Power',busdepot:'Bus Depot',station:'Train Station',railyard:'Freight Yard',metro:'Subway Station',ferry:'Ferry Dock',bigpower:'Cloudworks Power',wind:'Wind turbine',garden:'Garden',play:'Playground',plaza:'Fountain plaza'};
// role: title, outfit in the art, monthly wage
const ROLE={c1a:[['Baker','baker',2300],['Shop assistant','clerk',1900]],c1b:[['Bookseller','clerk2',2200]],c1c:[['Noodle cook','baker',2300],['Waiter','clerk',1900]],c1d:[['Grocer','clerk2',2100],['Cashier','clerk',1900]],c1e:[['Florist','gardener',2100]],c1f:[['Barber','clerk2',2200]],c1g:[['Barista','clerk',2000],['Pastry chef','baker',2300]],c1h:[['Toy maker','worker',2200],['Shop assistant','clerk',1900]],
 c3:[['Office clerk','office',3000],['Manager','exec',3900],['Analyst','office',3300]],c4:[['Editor','exec',4000],['Accountant','office',3500],['Designer','artist',3600]],i1a:[['Blacksmith','worker',2500],['Packer','worker2',2100]],i1b:[['Joiner','worker',2500],['Delivery driver','post',2200]],i1c:[['Potter','worker2',2400],['Delivery driver','post',2200]],i2:[['Machinist','worker',2700],['Packer','worker2',2200],['Delivery driver','post',2300],['Site builder','builder',2600]],i3:[['Technician','worker2',3300],['Machinist','worker',2900],['Engineer','builder',3600]],
 fire:[['Firefighter','fire',3000],['Firefighter','fire2',3000]],police:[['Police officer','cop',3000]],clinic:[['Nurse','nurse',2900],['Doctor','nurse',4300],['Nurse','nurse',2900]],school:[['Teacher','teacher',2800]],depot:[['Taxi driver','cabbie',2300]],busdepot:[['Bus driver','cabbie',2600],['Bus driver','cabbie',2600],['Bus driver','cabbie',2600],['Mechanic','worker',2700]],station:[['Train driver','cabbie',3300],['Ticket clerk','clerk',2100],['Conductor','post',2500],['Track worker','builder',2700]],railyard:[['Freight driver','worker',3100],['Crane operator','builder',3000],['Yard hand','worker2',2300]],metro:[['Subway driver','cabbie',3200],['Station guard','cop',2400],['Cleaner','worker2',2100]],ferry:[['Ferry captain','exec',3500],['Deckhand','worker',2300]],coal:[['Boiler engineer','builder',3000],['Coal handler','worker',2500]],bigpower:[['Control engineer','worker2',3500],['Technician','builder',3000]],wind:[['Wind technician','builder',2900]],garden:[['Gardener','gardener',2100]],hospital:[['Nurse','nurse',3000],['Surgeon','nurse',5200],['Doctor','nurse',4500],['Paramedic','nurse',3000],['Cleaner','worker2',2100]],highschool:[['Teacher','teacher',3000],['Science teacher','teacher',3200],['Coach','teacher',2900]],stadium:[['Groundskeeper','gardener',2300],['Ticket seller','clerk',2000],['Ball player','worker2',4800],['Snack seller','baker',2000]],airport:[['Pilot','exec',5200],['Baggage handler','worker',2400],['Check-in clerk','clerk',2300],['Aircraft mechanic','builder',3700],['Air traffic controller','office',4600]],hall:[['City clerk','office',2800],['Planner','exec',3400]]};
const rolesOf=b=>b.rl&&b.rk===b.lv+(b.v||"")?b.rl:(b.rk=b.lv+(b.v||""),b.rl=roles0(b));
const roles0=b=>{const s=spriteOf(b);if(b.z=='c'&&b.lv==2)return ROLE[{a:'c1g',b:'c1d',c:'c1f',d:'c1b'}[b.v]];return ROLE[s]||ROLE[{c5:'c4',i4:'i3'}[s.slice(0,2)]||s.slice(0,2)]||[['Worker','worker',2200]]};
const roleOf=(b,i)=>{const r=rolesOf(b);return r[i%r.length]};
const spriteOf=b=>b.z?b.z+b.lv+b.v:b.k;
const nameOf=b=>b.z=='r'?(['','Cottage','Row houses','Apartments','Apartment tower',NAMES['r5'+b.v]][b.lv]):NAMES[spriteOf(b)]||b.k;
const FIRST='Ada Bram Cleo Dov Edie Faris Greta Hana Idris June Kofi Lena Mateo Nia Otis Priya Quinn Rosa Sami Tess Umar Vera Wes Yara Zane Alma Boris Cora Dina Emil Flora Gus Hilde Ivo Jonah Kira Levi Mina Noor Oscar Pearl Reza Silas Talia Ugo Violet Wanda Yusuf Zora Anton Bea Carlo Delia Esme Femi Gia'.split(' ');
const LAST='Abara Birch Castell Dunmore Ekwueme Fairley Garrow Holt Ibsen Jarvis Kettering Lund Marsh Nakano Okafor Pell Quill Rashid Sorrel Thorne Underhill Varga Wren Yates Zeller Ashby Bellamy Cho Delgado Everly Finch Gupta Hale Iqbal Joshi Kaur Larkin Moss Novak Orr Prado Reyes Sato Tully Vance Whitlock'.split(' ');
const LOOKS=['r0','r1','r2','r3','r4','r5','r6','r7','r8','r9','r10','r11','r12','r13','student','shopper','elder','artist','gent','parent'], KIDS=['kid','kid2','kid3','kid4'];

let G=null;      // the whole city
let rv=1;        // road version, bumps when roads or entrances change
let fields=new Map(), fieldRoom=1500, hooks={news(){},change(){},over(){}};
const R=()=>{G.seed=(Math.imul(G.seed,1664525)+1013904223)>>>0;return G.seed/4294967296};
const pick=a=>a[Math.floor(R()*a.length)], at=(x,y)=>y*N+x, inb=(x,y)=>x>=0&&y>=0&&x<N&&y<N;

// ---------- a new city ----------
const SIZES=[64,128,256]; // tiles along one side
const LAYERS=['terr','road','line','zone','junc','rail','sub','stop']; // road: 1 street, 2 avenue, 3 highway. junc: 1 lights, 2 roundabout. sub: tunnels, which pass under anything
const landArrays=()=>{const o={bat:new Uint32Array(NN)};for(const k of LAYERS)o[k]=new Uint8Array(NN);return o};
function resize(n){N=n;NN=n*n}
const laid=()=>{let n=0;for(let i=0;i<NN;i++)if(G.road[i])n++;return n}; // G.hw: highway beyond the first 64 tiles, which the state looks after
function create(o={}){
  resize(SIZES.includes(o.size)?o.size:64);
  G={v:3,size:N,name:o.name||'Plumtown',mode:o.mode||'sandbox',free:false,fires:o.mode=='challenge',seed:(o.seed||Math.random()*1e9)>>>0,money:o.mode=='challenge'?20000:50000,tax:8,fund:100,loan:0,day:0,tod:8,red:0,peak:0,goal:0,
   ...landArrays(),B:new Map(),C:new Map(),nb:1,nc:1,hist:[],last:null,news:[],over:null,dem:{r:0,c:0,i:0},ver:1};
  G.land=G.seed%9973; terrain(G.land); const m=(N-64)/2; if(N>64)for(let y=0;y<N;y++){const i=at(m+32,y);G.road[i]=1;if(G.terr[i]==2)G.terr[i]=0}
  G.hy=m+30; G.hw=laid()-64; wipe(); return G;
}
function landOf(terr){ // cities saved before maps could grow did not note which land they stand on, so find the pattern that fits their water
  let best=0,bm=1e9; for(let s=0;s<9973;s++){ let miss=0; const lx=12+hash(s)*10,ly=48+hash(s+1)*6,V=(x,y,f,k)=>{const X=x/f,Y=y/f,i=Math.floor(X),j=Math.floor(Y),a=X-i,b=Y-j,u=a*a*(3-2*a),w=b*b*(3-2*b),h=(p,q)=>hash(p*131+q*7919+s*17+k*991);return(h(i,j)*(1-u)+h(i+1,j)*u)*(1-w)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*w};
    for(let y=1;y<64&&miss<bm;y+=5)for(let x=38;x<56;x++){const q=Math.abs(x-46-Math.sin(y/9+s)*4-Math.sin(y/4.1+s*2)*1.4),wet=q<1.9||q<3.5&&q<1.9+V(x,y,7,1)*1.6;if(wet!=(terr[y*64+x]==1))miss++}
    if(miss<bm){bm=miss;best=s;if(!miss)break} } return best }
// The land is one endless pattern. A 64-tile map is its middle, and bigger maps show more of it, so a small city can be given more land later.
function terrain(s){
  const v=(x,y,f,k)=>{const X=x/f,Y=y/f,i=Math.floor(X),j=Math.floor(Y),a=X-i,b=Y-j,u=a*a*(3-2*a),w=b*b*(3-2*b),h=(p,q)=>hash(p*131+q*7919+s*17+k*991);return(h(i,j)*(1-u)+h(i+1,j)*u)*(1-w)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*w};
  const m=(N-64)/2, rx=y=>46+Math.sin(y/9+s)*4+Math.sin(y/4.1+s*2)*1.4, lakes=[[12+hash(s)*10,48+hash(s+1)*6,4,3.4]];
  for(let k=0;k<26;k++){const x=-96+hash(s+k*3+50)*256,y=-96+hash(s+k*3+51)*256,q=4+hash(s+k*3+52)*7; if(x>-14&&x<78&&y>-14&&y<78||Math.abs(y-30)<q+6||Math.abs(x-32)<q*1.3+6)continue; lakes.push([x,y,q,5])}
  const stream=x=>-52+Math.sin(x/17+s)*7+Math.sin(x/6.3+s)*2;
  for(let Y=0;Y<N;Y++)for(let X=0;X<N;X++){ const x=X-m,y=Y-m,i=at(X,Y), river=Math.abs(x-rx(y))<1.9+v(x,y,7,1)*1.6||x<rx(y)&&Math.abs(y-stream(x))<1.2+v(x,y,6,5)*1.4;
    let lake=false; for(const[lx,ly,q,n]of lakes)if(Math.abs(x-lx)<q+n&&Math.hypot(x-lx,(y-ly)*1.4)<q+v(x,y,4,2)*n){lake=true;break}
    G.terr[i]=river||lake?1:(v(x,y,8,3)*.7+v(x,y,3,4)*.45>.68&&Math.abs(y-30)>1?2:0); }
  for(let x=0;x<N;x++){const i=at(x,m+30);G.road[i]=1;if(G.terr[i]==2)G.terr[i]=0}
}
function expand(n){ // gives the current city more land on every side and keeps everything in it
  if(!SIZES.includes(n)||n<=N)return false; const o=N,g=G,d=(n-o)/2,was=laid(),old=Object.fromEntries(LAYERS.map(k=>[k,g[k]])),oldFlow=flow; if(g.land==null)g.land=landOf(g.terr); resize(n); Object.assign(g,landArrays()); g.size=n;g.v=3; terrain(g.land);
  for(const k in old)for(let y=0;y<o;y++)g[k].set(old[k].subarray(y*o,y*o+o),(y+d)*n+d);
  if(o==64)for(let y=0;y<n;y++)if(y<d||y>=d+o){const i=at(d+32,y);g.road[i]=1;if(g.terr[i]==2)g.terr[i]=0}
  const move=i=>i==null?i:((i/o|0)+d)*n+i%o+d;
  for(const b of g.B.values()){b.x+=d;b.y+=d;b.ev=0;for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)g.bat[at(b.x+i,b.y+j)]=b.id} for(const c of g.C.values()){c.spot=move(c.spot);touch(c)} for(const e of g.news)if(e.x!=null){e.x+=d;e.y+=d}
  g.hy=(g.hy??30)+d; for(const c of g.C.values())c.tr=null; wipe();
  // a road that used to leave the map carries on to the new edge, if nothing else links it
  for(let k=d;k<d+o;k++)for(const[x,y,p,q]of[[k,d,0,-1],[k,d+o-1,0,1],[d,k,-1,0],[d+o-1,k,1,0]])if(g.road[at(x,y)]&&!maps.conn[at(x,y)]){let a=x+p,b=y+q;while(inb(a,b)&&!g.road[at(a,b)]){const i=at(a,b);g.road[i]=1;if(g.terr[i]==2)g.terr[i]=0;a+=p;b+=q}calcMaps()}
  g.hw=(g.hw||0)+laid()-was; for(let y=0;y<o;y++)flow.set(oldFlow.subarray(y*o,y*o+o),(y+d)*n+d); roadsChanged();changed();calcMaps();stats();return true }
const B0=()=>new Uint8Array(NN), blank=()=>({pol:B0(),val:B0(),crime:B0(),fire:B0(),police:B0(),clinic:B0(),traf:new Uint32Array(NN),park:B0(),pow:B0(),conn:B0(),slow:B0()});
let maps=blank(), tnext=new Uint32Array(NN), shore=new Uint8Array(NN), dirty=true, supply=0, used=0;
function wipe(){ rv++;fields.clear();maps=blank();tnext=new Uint32Array(NN);part=new Uint32Array(NN);coldFlow=true;flow=new Float32Array(NN);wt=new Uint8Array(NN);ft=new Uint8Array(NN);mark=new Int32Array(NN);markN=0;board=new Map();boardNext=new Map();riders=[0,0,0,0];ridersNext=[0,0,0,0];crowd=[0,0,0,0];nv++;roadsChanged();shore=new Uint8Array(NN);roll=null;idle=[];tent=[];st=null; const t=G.terr;
  for(let i=0;i<NN;i++){const x=i%N,y=i/N|0;for(let d=1;d<=3;d++)if(x>=d&&t[i-d]==1||x<N-d&&t[i+d]==1||y>=d&&t[i-d*N]==1||y<N-d&&t[i+d*N]==1){shore[i]=(4-d)*4;break}} calcMaps(); }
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
// Roads carry a number of cars a day. Past that they slow down, and so do junctions, so the quickest way is not always the shortest.
const BASE=[0,8,6,3], HOLD=[0,1100,3600,11000]; let flow=new Float32Array(NN), wt=new Uint8Array(NN), ft=new Uint8Array(NN), coldFlow=true, exitF=null, yardF=null;
const arms=i=>{const x=i%N;return(i<N||G.road[i-N]?1:0)+(x==N-1||G.road[i+1]?1:0)+(i>=NN-N||G.road[i+N]?1:0)+(x==0||G.road[i-1]?1:0)};
function weigh(){ // travel time over every road tile: now (wt) and with nobody else about (ft)
  const R=G.road,J=G.junc; for(let i=0;i<NN;i++){ const r=R[i]; if(!r){wt[i]=ft[i]=maps.slow[i]=0;continue}
    const q=flow[i]/HOLD[r]; let f=BASE[r],w=f*Math.min(4,1+.4*q*q);
    if(arms(i)>2){ const j=J[i],b=r==3?1:j==1?4:j==2?2:3,c=r==3?1.1:j==1?1.5:j==2?1.15:.7,p=q/c; f+=b;w+=b+Math.min(34,7*p*p) }
    if(G.rail[i]){f+=3;w+=3}
    ft[i]=f;wt[i]=Math.min(120,Math.round(w));maps.slow[i]=wt[i]>f?Math.round(100*(1-f/wt[i])):0 }
  fields.clear();exitF=yardF=null }
function roadsChanged(){rv++;nv++;weigh()}
const PM=400000, pt=new Int32Array(PM), pn=new Int32Array(PM), head=new Int32Array(128);
function dial(src,x0,y0,w,h,max){ // quickest time from src (one tile or several) to every road tile in a window of land
  const a=new Uint16Array(w*h).fill(FAR),n=N,g=wt; head.fill(-1); let pc=0,live=0;
  for(const s of src){const l=((s/n|0)-y0)*w+s%n-x0;if(a[l]){a[l]=0;pt[pc]=l;pn[pc]=head[0];head[0]=pc++;live++}}
  for(let d=0;live>0&&d<=max;d++){ let e=head[d&127]; if(e<0)continue; head[d&127]=-1;
    for(;e>=0;e=pn[e]){ live--; const l=pt[e]; if(a[l]!=d)continue; const y=l/w|0,x=l-y*w,m=(y+y0)*n+x+x0; let t,c;
      if(x>0&&(t=g[m-1])&&(c=d+t)<a[l-1]&&pc<PM){a[l-1]=c;pt[pc]=l-1;pn[pc]=head[c&127];head[c&127]=pc++;live++}
      if(x<w-1&&(t=g[m+1])&&(c=d+t)<a[l+1]&&pc<PM){a[l+1]=c;pt[pc]=l+1;pn[pc]=head[c&127];head[c&127]=pc++;live++}
      if(y>0&&(t=g[m-n])&&(c=d+t)<a[l-w]&&pc<PM){a[l-w]=c;pt[pc]=l-w;pn[pc]=head[c&127];head[c&127]=pc++;live++}
      if(y<h-1&&(t=g[m+n])&&(c=d+t)<a[l+w]&&pc<PM){a[l+w]=c;pt[pc]=l+w;pn[pc]=head[c&127];head[c&127]=pc++;live++} } }
  return {a,x0,y0,w,h} }
function field(src){ // times from src to everything within reach, kept until the traffic changes
  let f=fields.get(src); if(f)return f; const sx=src%N,sy=src/N|0,x0=Math.max(0,sx-REACH),y0=Math.max(0,sy-REACH);
  f=dial([src],x0,y0,Math.min(N-1,sx+REACH)-x0+1,Math.min(N-1,sy+REACH)-y0+1,2600); if(fields.size>=fieldRoom)fields.delete(fields.keys().next().value); fields.set(src,f); return f }
const dist=(f,i)=>{if(i<0)return FAR;const x=i%N-f.x0,y=(i/N|0)-f.y0;return x<0||y<0||x>=f.w||y>=f.h?FAR:f.a[y*f.w+x]};
let TN=0,TF=0;
function trace(f,to,k,out){ // walks the quickest way back from a tile. Counts tiles (TN) and quiet time (TF), and adds k cars to the traffic or lists the tiles
  const{a,w,h,x0,y0}=f; let x=to%N-x0,y=(to/N|0)-y0,l=y*w+x,m=to,last=0; TN=TF=0; if(dist(f,to)==FAR)return false;
  for(;;){ if(k)tnext[m]+=k; if(out)out.push(m); const d=a[l]-wt[m]; if(!a[l])return true; TN++;TF+=ft[m];
    const ok=s=>s==-1?x>0&&a[l-1]==d:s==1?x<w-1&&a[l+1]==d:s==-2?y>0&&a[l-w]==d:y<h-1&&a[l+w]==d, s=last&&ok(last)?last:ok(-1)?-1:ok(1)?1:ok(-2)?-2:ok(2)?2:0;
    if(!s)return false; last=s; if(s==-1){l--;m--;x--}else if(s==1){l++;m++;x++}else if(s==-2){l-=w;m-=N;y--}else{l+=w;m+=N;y++} } }
const back=(f,to)=>{const p=[];return trace(f,to,0,p)?p:null}; // from the tile towards the source
function route(from,to){if(from<0||to<0)return null;const p=back(field(from),to);return p&&p.reverse()} // road tiles from one entrance to another, or null
const whole=src=>dial(src,0,0,N,N,60000);

// ---------- buses, trains, subway and ferries ----------
// Stops and the links between them make a small network of their own. TT holds the time between every pair of stops, PL the last link used.
let stops=[],links=[],TT=null,PL=null,SN=0,stopAt=new Map(),near_=new Map(),nv=1,netv=0,mark=new Int32Array(NN),markN=0,crews='',drivers=0,yardsOn=[];
let board=new Map(),boardNext=new Map(),riders=[0,0,0,0],ridersNext=[0,0,0,0],crowd=[0,0,0,0]; const WAIT=[12,14,7,12,0], STEP=15;
const around=(b,fn)=>{for(let i=0;i<b.w;i++)for(const y of[b.y-1,b.y+b.h])if(inb(b.x+i,y)&&fn(at(b.x+i,y)))return at(b.x+i,y);for(let j=0;j<b.h;j++)for(const x of[b.x-1,b.x+b.w])if(inb(x,b.y+j)&&fn(at(x,b.y+j)))return at(x,b.y+j);return -1};
const spotOf=b=>b.k=='station'||b.k=='railyard'?around(b,i=>G.rail[i]):b.k=='metro'?(G.sub[at(b.x,b.y)]?at(b.x,b.y):-1):b.k=='ferry'?around(b,i=>G.terr[i]==1&&!G.road[i]):-1;
function flowOut(from,ok,limit,hit){ // spreads out from a tile over track, tunnel or water, and reports what it meets
  const q=[from],pr=[-1],dp=[0]; mark[from]=++markN; for(let a=0;a<q.length;a++){ const i=q[a]; if(hit(i,a,()=>{const p=[];for(let k=a;k>=0;k=pr[k])p.push(q[k]);return p.reverse()}))continue; if(dp[a]>=limit)continue; const x=i%N;
    for(const j of[x>0?i-1:-1,x<N-1?i+1:-1,i-N,i+N])if(j>=0&&j<NN&&mark[j]!=markN&&ok(j)){mark[j]=markN;q.push(j);pr.push(a);dp.push(dp[a]+1)} } }
function net(){ if(netv===nv)return; netv=nv; stops=[];links=[];stopAt=new Map();near_=new Map();drivers=0;yardsOn=[];yardF=null; const yards=[];
  for(const b of G.B.values()){ if(!b.k||!KIND[b.k].net)continue; b.nt=spotOf(b); if(!b.st||!b.pow||b.fire)continue; if(b.k=='busdepot'){for(const id of b.emp){const c=G.C.get(id);if(c&&roleOf(b,c.ro)[0]=='Bus driver')drivers++}continue} const e=entry(b); if(b.nt<0||e<0)continue; if(b.k=='railyard'){yards.push(b);continue}
    if(stops.length<460)stops.push({m:b.k=='station'?1:b.k=='metro'?2:3,e,t:b.nt,b:b.id,on:b.emp.length}) }
  if(drivers)for(let i=0;i<NN&&stops.length<460;i++)if(G.stop[i]&&G.road[i])stops.push({m:0,e:i,t:i,b:0,on:1});
  SN=stops.length; const by=[new Map(),new Map(),new Map(),new Map()]; stops.forEach((s,n)=>{s.n=n;s.out=[];const a=by[s.m].get(s.t);a?a.push(s):by[s.m].set(s.t,[s]);const c=stopAt.get(s.e);c?c.push(s):stopAt.set(s.e,[s])});
  const link=(s,t,m,u,p)=>{const l={a:s.n,b:t.n,m,u,p,i:links.length};links.push(l);s.out.push(l)};
  for(const s of stops){
    if(s.m==1||s.m==2){ const a=s.m==1?G.rail:G.sub; for(const t of by[s.m].get(s.t))if(t!=s&&(s.on||t.on))link(s,t,s.m,2,[s.t]); flowOut(s.t,i=>a[i],600,(i,k,path)=>{const o=k&&by[s.m].get(i);if(!o)return false;const p=path();for(const t of o)if(s.on||t.on)link(s,t,s.m,Math.round(p.length*(s.m==1?1.6:1.9))+(s.m==1?6:4),p);return true}) }
    else if(s.m==3){ let n=0; flowOut(s.t,i=>G.terr[i]==1,150,(i,k,path)=>{if(n>4)return true;const o=k&&by[3].get(i);if(!o)return false;const p=path();for(const t of o)if(s.on||t.on){n++;link(s,t,3,p.length*5+8,p)}return false}) }
    else { const x=s.e%N,y=s.e/N|0,x0=Math.max(0,x-26),y0=Math.max(0,y-26),f=dial([s.e],x0,y0,Math.min(N-1,x+26)-x0+1,Math.min(N-1,y+26)-y0+1,330),o=[]; for(const t of stops)if(t.m==0&&t!=s){const d=dist(f,t.e);if(d<FAR)o.push([d,t])} o.sort((p,q)=>p[0]-q[0]); for(const[d,t]of o.slice(0,6))link(s,t,0,Math.round(d*.8)+5,null) } }
  for(const s of stops)for(const[n,w]of access(s.e,4))if(n!=s.n)link(s,stops[n],4,w*STEP,null);
  TT=new Uint16Array(SN*SN).fill(FAR);PL=new Int32Array(SN*SN).fill(-1); const md=new Int8Array(SN),inq=new Uint8Array(SN);
  for(let s=0;s<SN;s++){ const o=s*SN,q=[s]; TT[o+s]=0;md.fill(-1); for(let a=0;a<q.length;a++){ const i=q[a];inq[i]=0; const d=TT[o+i]; for(const l of stops[i].out){ if(l.m==4&&(i==s||md[i]==4))continue; const c=d+l.u+(l.m!=4&&l.m!=md[i]?WAIT[l.m]+crowd[l.m]:0); if(c<TT[o+l.b]){TT[o+l.b]=c;PL[o+l.b]=l.i;md[l.b]=l.m;if(!inq[l.b]){inq[l.b]=1;q.push(l.b)}} } } }
  for(const b of yards){b.out=null;if(!b.emp.length)continue;flowOut(b.nt,i=>G.rail[i],1000,(i,k,path)=>{const x=i%N,y=i/N|0;if(!b.out&&(x==0||y==0||x==N-1||y==N-1))b.out=path();return !!b.out});if(b.out)yardsOn.push(b)} }
function access(i,r=8){ // stops within a short walk of a road tile
  const key=i*16+r; let o=near_.get(key); if(o)return o; o=[]; const q=[i],dp=[0]; mark[i]=++markN; for(let a=0;a<q.length&&o.length<9;a++){ const t=q[a],s=stopAt.get(t); if(s)for(const k of s)if(k.m||dp[a]<6)o.push([k.n,dp[a]]); if(dp[a]>=r)continue; const x=t%N; for(const j of[x>0?t-1:-1,x<N-1?t+1:-1,t-N,t+N])if(j>=0&&j<NN&&mark[j]!=markN&&G.road[j]&&G.road[j]<3){mark[j]=markN;q.push(j);dp.push(dp[a]+1)} }
  near_.set(key,o); return o }
function transit(a,b){ // the best way between two road tiles by public transport, if there is one
  if(!SN||a<0||b<0)return null; const p=access(a),q=p.length?access(b):p; let best=1e9,s=0,z=0,w=0; for(const[i,n]of p)for(const[j,m]of q)if(i!=j){const t=TT[i*SN+j];if(t<FAR){const c=t+(n+m)*STEP;if(c<best){best=c;s=i;z=j;w=n+m}}}
  if(best>5e3)return null; const t=TT[s*SN+z],x=Math.abs(a%N-b%N)+Math.abs((a/N|0)-(b/N|0)); return{cost:best,u:t+w*9,h:clamp(soft(w*.36+t/80),.3,5),n:Math.min(255,x),a:s,z} }
function chain(s,z){const o=[];for(let j=z,k=0;j!=s&&k++<500;){const l=links[PL[s*SN+j]];if(!l)return[];o.push(l);j=l.a}return o.reverse()}
function rideOn(a,z){ // counts a passenger there and back
  let m=-1; for(const l of chain(a,z)){if(l.m!=m&&l.m<4){ridersNext[l.m]+=2;for(const s of[stops[l.a]]){const k=s.t*4+s.m;boardNext.set(k,(boardNext.get(k)||0)+2)}}m=l.m} }
const boarded=(m,t)=>board.get(t*4+m)||0;
function settleRiders(){ riders=ridersNext;ridersNext=[0,0,0,0];board=boardNext;boardNext=new Map(); const n=[drivers*120,0,0,0]; for(const s of stops)if(s.m&&s.on)n[s.m]+=[0,900,1500,500][s.m]; crowd=riders.map((r,m)=>n[m]?Math.round(Math.min(120,Math.max(0,r/n[m]-1)*70)*.6+crowd[m]*.4):0) }
const soft=h=>h<3?h:3+(h-3)*.25; // very long trips are shortened a little so that everyone still gets a day
const plain=(n,a)=>{const m=n>9&&a>=18?1:0,h=clamp(m?soft(n/10):n/2.6,.25,3.4);return{m,n,u:n*8,h,fh:h}}; // from saves made before traffic mattered
const drives=c=>hash(c.id*11+5)>.2; // most adults own a car
function way(c,f,e,to){ // how someone would get there: on foot (0), by car (1) or by public transport (2)
  if(e<0||to<0)return null; const u=dist(f,to); let w=null,cost=1e9;
  if(u<FAR&&trace(f,to,0)){ const n=Math.min(255,TN); if(n<=9||c.a<18){const h=clamp(n/2.6,.25,3.4);w={m:0,n,u:n*8,h,fh:h};cost=n*STEP}else{w={m:1,n,u,h:clamp(soft(u/80),.25,5),fh:clamp(soft(TF/80),.25,5)};cost=u+(drives(c)?130:260)} }
  if(SN&&(!w||w.n>5)){const t=transit(e,to);if(t&&t.cost*(.8+.4*hash(c.id*5+1))<cost)w={m:2,n:t.n,u:t.u,h:t.h,fh:t.h,a:t.a,z:t.z}} return w }
function haul(b,k){ // goods leave a factory by truck: to a rail yard if there is one, or else all the way out of town
  const e=entry(b); if(e<0)return null; if(!yardF&&yardsOn.length)yardF=whole(yardsOn.map(entry).filter(i=>i>=0)); if(!exitF){const s=[];for(let i=0;i<N;i++)for(const j of[i,NN-N+i,i*N,i*N+N-1])if(G.road[j])s.push(j);exitF=whole(s)}
  const y=yardF?dist(yardF,e):FAR,x=dist(exitF,e); if(y==FAR&&x==FAR)return null; const f=y<x*1.6+80?yardF:exitF; b.yard=f==yardF&&!!yardF; if(k){const n=[0,2,4,8,22][b.lv]*Math.min(1,b.emp.length/CAP.i[b.lv]);b.trucks=Math.max(1,Math.round(n));trace(f,e,Math.round(b.trucks*5));return b} return back(f,e) }
function stuck(t){ // the worst places on a drive: [tile, units lost]
  const p=t.car&&path(t);return p?p.map(i=>[i,wt[i]-ft[i]]).filter(a=>a[1]>5).sort((a,b)=>b[1]-a[1]).slice(0,4):[] }
function path(t){ // the tiles of a trip, worked out only when someone needs to see it
  const o=t.o; if(o.pv===rv)return o.p; if(o.p&&t.m!=2&&o.p.every(i=>G.road[i])){o.pv=rv;return o.p}
  o.pv=rv;o.p=null;o.lg=null; if(t.m==2)legs(o);else{o.p=route(o.a,o.b);if(t.car&&o.p){const c=new Float32Array(o.p.length);for(let i=1;i<c.length;i++)c[i]=c[i-1]+(wt[o.p[i]]+wt[o.p[i-1]])/2;o.cum=c}}
  if(o.p){let x0=N,x1=0,y0=N,y1=0;for(const i of o.p){const x=i%N,y=i/N|0;if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}o.x0=x0;o.x1=x1;o.y0=y0;o.y1=y1} return o.p }
function legs(o){ // a public transport trip in parts: walk, wait, ride, walk. One list for the way out and one for the way back
  const t=transit(o.a,o.b); if(!t)return; const c=chain(t.a,t.z),s0=stops[t.a],s1=stops[t.z],parts=[]; if(!c.length)return; const w0=route(o.a,s0.e),w1=route(s1.e,o.b); if(!w0||!w1)return;
  parts.push({m:4,p:w0,u:w0.length*30}); for(const l of c){const p=l.p||route(stops[l.a].e,stops[l.b].e);if(!p)return;const q=parts[parts.length-1];if(l.m<4&&q.m==l.m&&q.ride){q.p=q.p.concat(p.slice(1));q.u+=l.u;q.to=l.b}else if(l.m==4&&q.m==4){q.p=q.p.concat(p.slice(1));q.u=q.p.length*30}else parts.push({m:l.m,p,u:l.m==4?p.length*30:l.u,ride:l.m<4,from:l.a,to:l.b})} const z=parts[parts.length-1]; if(z.m==4){z.p=z.p.concat(w1.slice(1));z.u=z.p.length*30}else parts.push({m:4,p:w1,u:w1.length*30});
  const lay=(a,rev)=>{const r=[];for(const q of a){const p=rev?[...q.p].reverse():q.p;if(q.ride)r.push({m:q.m,wait:1,p:[stops[rev?q.to:q.from].e],u:WAIT[q.m]+crowd[q.m]+8,s:rev?q.to:q.from});r.push({m:q.m,p,u:Math.max(1,q.u),ride:q.ride})} const sum=r.reduce((x,q)=>x+q.u,0);let x=0;for(const q of r){q.f0=x/sum;x+=q.u;q.f1=x/sum}return r};
  o.lg=[lay(parts,0),lay([...parts].reverse(),1)]; o.p=parts.flatMap(q=>q.p) }
function leg(t,f){ if(!t.o.lg)return null; const a=t.o.lg[t.rev]; for(const q of a)if(f<q.f1)return{leg:q,f:(f-q.f0)/(q.f1-q.f0)}; return{leg:a[a.length-1],f:1} }

// ---------- building and clearing ----------
const RTOOL={road:1,avenue:2,highway:3}, RCOST=[0,10,40,120], JTOOL={lights:1,round:2};
const wetX=i=>G.terr[i]==1?6:1;
function can(tool,x,y){ // is this tile free for the tool?
  if(!inb(x,y))return false; const i=at(x,y),r=RTOOL[tool];
  if(r)return G.road[i]<r&&!G.bat[i];
  if(JTOOL[tool])return G.road[i]>0&&G.road[i]<3&&G.junc[i]!=JTOOL[tool]&&!G.rail[i]&&arms(i)>2;
  if(tool=='busstop')return G.road[i]>0&&G.road[i]<3&&!G.stop[i]&&G.terr[i]!=1&&arms(i)<3&&!G.rail[i];
  if(tool=='rail')return !G.rail[i]&&!G.bat[i]&&!G.stop[i]&&!(G.road[i]&&arms(i)>2);
  if(tool=='tunnel')return !G.sub[i];
  if(tool=='line')return !G.line[i]&&!G.bat[i];
  if(tool=='r'||tool=='c'||tool=='i')return G.terr[i]!=1&&!G.road[i]&&!G.bat[i]&&!G.line[i]&&!G.rail[i]&&ZN[G.zone[i]]!=tool;
  if(tool=='clear')return !!(G.road[i]||G.line[i]||G.bat[i]||G.zone[i]||G.rail[i]||G.terr[i]==2);
  if(tool=='fill')return !!G.sub[i];
  const k=KIND[tool]; if(!k)return false;
  for(let b=0;b<k.h;b++)for(let a=0;a<k.w;a++){if(!inb(x+a,y+b))return false;const j=at(x+a,y+b);if(G.terr[j]==1||G.road[j]||G.bat[j]||G.line[j]||G.rail[j])return false}
  if(tool=='ferry'&&around({x,y,w:1,h:1},j=>G.terr[j]==1&&!G.road[j])<0)return false;
  return true;
}
function price(tool,x,y){const i=at(x,y),r=RTOOL[tool];return r?(RCOST[r]-RCOST[G.road[i]])*wetX(i):tool=='lights'?150:tool=='round'?300:tool=='busstop'?40:tool=='rail'?12*wetX(i):tool=='tunnel'?120:tool=='fill'?10:tool=='line'?(G.terr[i]==1?25:5):tool=='clear'?(G.bat[i]?20:2):tool.length==1?15:KIND[tool].cost}
const locked=tool=>{const k=KIND[tool];return k&&(k.need&&G.peak<k.need?`Opens at ${k.need.toLocaleString('en-US')} residents`:k.one&&[...G.B.values()].some(b=>b.k==tool)?'You already have one':'')||''};
const WHY={lights:'Traffic lights go on a junction, where three or more streets or avenues meet',round:'A roundabout goes on a junction, where three or more streets or avenues meet',busstop:'A bus stop goes on a straight street or avenue',ferry:'A ferry dock has to touch the water',avenue:'That is already an avenue or a highway',highway:'That is already a highway',tunnel:'There is a tunnel there already',fill:'There is no tunnel there',clear:'Nothing to clear there'};
function build(tool,tiles){ // returns {spent,n,undo} or {err}
  let sum=0; const ok=[]; for(const[x,y]of tiles)if(can(tool,x,y)){sum+=price(tool,x,y);ok.push([x,y])}
  if(!ok.length)return{err:WHY[tool]||'Something is in the way'}; if(locked(tool))return{err:locked(tool)};
  if(!G.free&&sum>G.money)return{err:`That costs $${sum.toLocaleString('en-US')}. The city has $${Math.floor(G.money).toLocaleString('en-US')}.`};
  if(!G.free)G.money-=sum; const undo={tool,ok,sum,was:ok.map(([x,y])=>LAYERS.map(k=>G[k][at(x,y)]))};
  for(const[x,y]of ok){const i=at(x,y);
    if(RTOOL[tool]){G.road[i]=RTOOL[tool];G.zone[i]=0;if(G.terr[i]==2)G.terr[i]=0;if(tool=='highway')G.stop[i]=G.junc[i]=0}
    else if(JTOOL[tool]){G.junc[i]=JTOOL[tool];G.stop[i]=0}
    else if(tool=='busstop')G.stop[i]=1;
    else if(tool=='rail'){G.rail[i]=1;G.zone[i]=0;if(G.terr[i]==2)G.terr[i]=0}
    else if(tool=='tunnel')G.sub[i]=1; else if(tool=='fill')G.sub[i]=0;
    else if(tool=='line'){G.line[i]=1;G.zone[i]=0;if(G.terr[i]==2)G.terr[i]=0}
    else if(tool=='clear'){ if(G.bat[i])raze(G.B.get(G.bat[i])); else if(G.line[i])G.line[i]=0; else if(G.rail[i])G.rail[i]=0; else if(G.stop[i]||G.junc[i])G.stop[i]=G.junc[i]=0; else if(G.road[i]){G.road[i]=0} else if(G.zone[i])G.zone[i]=0; else G.terr[i]=0 }
    else if(tool.length==1){G.zone[i]=ZN.indexOf(tool);if(G.terr[i]==2)G.terr[i]=0}
    else{const k=KIND[tool];for(let b=0;b<k.h;b++)for(let a=0;a<k.w;a++){const j=at(x+a,y+b);G.zone[j]=0;if(G.terr[j]==2)G.terr[j]=0} undo.id=add({k:tool,x,y,w:k.w,h:k.h,st:k.w>1?0:1}).id}
  }
  tidy(tool,ok); changed(); return{spent:sum,n:ok.length,undo};
}
function tidy(tool,ok){ // after roads change: lights need a junction, stops need a plain street
  if(!RTOOL[tool]&&!['clear','lights','round','busstop','rail','tunnel','fill'].includes(tool))return;
  for(const[x,y]of ok)for(const[a,b]of[[0,0],[1,0],[-1,0],[0,1],[0,-1]])if(inb(x+a,y+b)){const i=at(x+a,y+b);if(G.junc[i]&&(!G.road[i]||arms(i)<3))G.junc[i]=0;if(G.stop[i]&&(!G.road[i]||arms(i)>2))G.stop[i]=0;if(G.rail[i]&&G.road[i]&&arms(i)>2)G.junc[i]=0}
  if(tool=='tunnel'||tool=='fill'||tool=='busstop'||tool=='rail'&&!ok.some(([x,y])=>G.road[at(x,y)]))nv++;else roadsChanged() }
function undo(u){ // puts the last piece back, if nothing has grown on it since
  if(u.tool=='clear')return false;
  u.ok.forEach(([x,y],n)=>{const i=at(x,y),w=u.was[n]; if(u.id){const b=G.B.get(u.id);b&&raze(b);G.terr[i]=w[0]} else {if(G.bat[i]&&u.tool!='tunnel'&&u.tool!='fill')return;LAYERS.forEach((k,j)=>G[k][i]=w[j])}});
  if(!G.free)G.money+=u.sum; roadsChanged();changed();return true;
}

function add(b){b.id=G.nb++;b.res=[];b.emp=[];b.pup=[];b.t=b.st?0:b.z?3:5;b.fire=0;b.dmg=0;b.idle=0;b.cust=0;b.want=99;b.pow=0;G.B.set(b.id,b);for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)G.bat[at(b.x+i,b.y+j)]=b.id;if(b.k)nv++;return b}
function raze(b){ if(!b)return; if(b.k)nv++;
  for(const id of b.res){const c=G.C.get(id);if(c){c.h=0;c.hd=0;c.spot=streetSpot(b);touch(c)}}
  for(const id of[...b.emp,...b.pup]){const c=G.C.get(id);if(c){c.j=0;c.jd=FAR;c.jw=null;c.ud=0;touch(c)}}
  for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)G.bat[at(b.x+i,b.y+j)]=0; G.B.delete(b.id);
}
const homes=b=>b.z=='r'&&b.st?CAP.r[b.lv]:0;
const jobCap=b=>!b.st||b.closed?0:b.z=='r'?0:b.z?CAP[b.z][b.lv]:Math.max(KIND[b.k].jobs?1:0,Math.round(KIND[b.k].jobs*Math.min(1,G.fund/100)));
const jobsWanted=b=>{if(b.fire>0)return b.emp.length;const c=jobCap(b);if(b.z&&!b.pow)return 0;return b.z=='c'&&b.lv<3?Math.min(c,b.want):c};
const staff=b=>{const k=KIND[b.k];return !k||!k.jobs?1:clamp(b.emp.length/k.jobs,0,1)};

// ---------- power, pollution, land value ----------
const spreads={},spread=r=>spreads[r]||(spreads[r]=(()=>{const o=[],q=Math.floor(r);for(let y=-q;y<=q;y++)for(let x=-q;x<=q;x++){const d=(x*x+y*y)/r/r;if(d<1)o.push([x,y,1-d])}return o})());
function calcMaps(){
  dirty=false; const m=maps; m.pow.fill(0); supply=used=0; const seen=new Uint8Array(NN), cond=i=>G.road[i]||G.line[i]||G.bat[i]||G.zone[i]||G.rail[i];
  for(const b of G.B.values())b.pow=0;
  for(const p of G.B.values()){ const k=KIND[p.k]; if(!k||!k.make||!p.st)continue; const s=at(p.x,p.y); if(seen[s])continue; const got=new Set();
    const q=[s]; seen[s]=1; let cap=0; for(let a=0;a<q.length;a++){const i=q[a],x=i%N,id=G.bat[i]; if(id)got.add(id);
      for(const j of[x>0?i-1:-1,x<N-1?i+1:-1,i-N,i+N])if(j>=0&&j<NN&&!seen[j]&&cond(j)){seen[j]=1;q.push(j)}}
    const order=[...got].map(id=>G.B.get(id)); for(const b of order){const kk=KIND[b.k];if(kk&&kk.make&&b.st&&!b.fire)cap+=kk.make*(.5+.5*staff(b))}
    supply+=cap; for(const b of order){const u=b.z?POW[b.z][b.lv]:KIND[b.k].power||0; if(cap>=u){cap-=u;used+=u;b.pow=1}else b.pow=0}
    for(const i of q)m.pow[i]=G.bat[i]?(G.B.get(G.bat[i]).pow?2:1):cap>0?2:1;
  }
  m.conn.fill(0); const cq=[]; for(let k=0;k<N;k++)for(const i of[k,NN-N+k,k*N,k*N+N-1])if(G.road[i]&&!m.conn[i]){m.conn[i]=1;cq.push(i)}
  let a0=0; const reach=()=>{for(;a0<cq.length;a0++){const i=cq[a0],x=i%N;for(const j of[x>0?i-1:-1,x<N-1?i+1:-1,i-N,i+N])if(j>=0&&j<NN&&!m.conn[j]&&G.road[j]){m.conn[j]=1;cq.push(j)}}}; reach();
  net(); for(let go=true;go;){go=false;for(const l of links)if(l.m>0&&l.m<4&&m.conn[stops[l.a].e]&&!m.conn[stops[l.b].e]){m.conn[stops[l.b].e]=1;cq.push(stops[l.b].e);reach();go=true}} // a district can hang on a train, subway or ferry alone
  const pol=new Float32Array(NN),park=new Float32Array(NN),cov={fire:new Float32Array(NN),police:new Float32Array(NN),clinic:new Float32Array(NN)},dens=new Float32Array(NN),dn=new Uint8Array(NN);
  const stamp=(a,b,v,r)=>{ if(!v)return; if(b.w==1&&b.h==1&&r<8){for(const[dx,dy,f]of spread(r)){const x=b.x+dx,y=b.y+dy;if(x>=0&&y>=0&&x<N&&y<N)a[y*N+x]+=v*f}return}
    const cx=b.x+(b.w-1)/2,cy=b.y+(b.h-1)/2;for(let y=Math.max(0,Math.ceil(cy-r));y<=Math.min(N-1,cy+r);y++)for(let x=Math.max(0,Math.ceil(cx-r));x<=Math.min(N-1,cx+r);x++){const d=((x-cx)**2+(y-cy)**2)/r/r;if(d<1)a[at(x,y)]+=v*(1-d)}};
  for(const b of G.B.values()){ if(!b.st)continue; const k=KIND[b.k];
    if(b.z=='i')stamp(pol,b,[0,20,34,b.v=='a'?8:40,b.v=='a'?16:80][b.lv],[0,3.5,4.5,5,6][b.lv]); if(k&&k.plus)stamp(park,b,k.plus*(.3+.7*staff(b)),8); if(k&&k.pol)stamp(pol,b,k.pol,k.pr); if(k&&k.park)stamp(park,b,k.park*(k.jobs?.4+.6*staff(b):1),b.k=='hall'?7:4.5);
    const cv=k&&(k.cov||b.k); if(cv&&cov[cv]&&(b.pow||0))stamp(cov[cv],b,130*staff(b),k.r); if(b.z=='r'||b.z=='c')for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)dn[at(b.x+i,b.y+j)]=b.lv*2; }
  for(let i=0;i<NN;i++)if(G.road[i]>1){const x=i%N,y=i/N|0,q=G.road[i]==3?9:3;for(const[dx,dy,f]of spread(2.4)){const a=x+dx,b=y+dy;if(a>=0&&b>=0&&a<N&&b<N)pol[b*N+a]+=q*f}} // big roads are loud
  for(let i=0;i<NN;i++)if(dn[i]){const x=i%N,y=i/N|0;for(const[dx,dy,f]of spread(4)){const a=x+dx,b=y+dy;if(a>=0&&b>=0&&a<N&&b<N)dens[b*N+a]+=dn[i]*f}}
  const jl=(st||stats()).rate;
  for(let i=0;i<NN;i++){ const w=shore[i];
    const p=clamp(pol[i]+Math.min(20,m.traf[i]*.25),0,100); m.pol[i]=p; m.fire[i]=Math.min(100,cov.fire[i]);m.police[i]=Math.min(100,cov.police[i]);m.clinic[i]=Math.min(100,cov.clinic[i]);
    m.crime[i]=clamp((dens[i]>0?6+Math.min(62,dens[i]*.7)+jl*90:0)-m.police[i]*.6,0,100); m.park[i]=clamp(park[i],0,40);
    m.val[i]=clamp(30+w+m.park[i]+Math.min(26,dens[i]*.8)+m.clinic[i]*.05+m.fire[i]*.04+m.police[i]*.04-p*.55-m.crime[i]*.35,0,100); }
}

// ---------- residents ----------
let st=null, idle=[], tent=[]; // idle: adults without work, tent: people without a home
function stats(){ idle=[];tent=[]; let kids=0,work=0,jobless=0,homeless=0,mood=0,happy=0; for(const c of G.C.values()){mood+=c.mood;if(c.mood>=50)happy++;if(!c.h){homeless++;tent.push(c)}if(c.a<18)kids++;else if(c.j)work++;else{jobless++;idle.push(c)}}
  let cap=0,vac=0,open=0,jc=0,ji=0,js=0; for(const b of G.B.values()){const hc=b.z=='r'?CAP.r[b.lv]:0;if(b.st&&hc){cap+=hc;vac+=Math.max(0,hc-b.res.length)}else if(hc)cap+=0;const w=jobsWanted(b);open+=Math.max(0,w-b.emp.length);if(b.z=='c')jc+=CAP.c[b.lv];else if(b.z=='i')ji+=CAP.i[b.lv];else if(!b.z)js+=jobCap(b)}
  const n=G.C.size; return st={pop:n,kids,work,jobless,homeless,rate:work+jobless?jobless/(work+jobless):0,mood:n?mood/n:60,approve:n?Math.round(happy/n*100):100,cap,vac,open,jc,ji,js,supply:Math.round(supply),used}; }
const touch=c=>{c.tv=0};
function newcomer(home,fam,kid){ const c={id:G.nc++,n:pick(FIRST)+' '+fam,a:kid?5+Math.floor(R()*12):19+Math.floor(R()*44),h:home.id,j:0,ro:0,m:1600+Math.floor(R()*2600),mood:62,ud:0,hd:0,s:0,sh:R(),lk:0,bd:G.day};c.lk=pick(kid?KIDS:LOOKS);c.jd=c.sd=FAR;G.C.set(c.id,c);home.res.push(c.id);touch(c);return c }
function leave(c){ quit(c); if(c.h){const b=G.B.get(c.h);b&&(b.res=b.res.filter(i=>i!=c.id))} G.C.delete(c.id) }
function quit(c){ if(c.j){const b=G.B.get(c.j);if(b){b.emp=b.emp.filter(i=>i!=c.id);b.pup=b.pup.filter(i=>i!=c.id)}} c.j=0;c.jd=FAR;c.jw=null;touch(c) }
const where=c=>{const b=c.h&&G.B.get(c.h);return b?entry(b):c.spot==null?-1:c.spot};
function streetSpot(b){ // someone without a home stays near a park, or on a pavement close by
  let best=-1,bd=60; for(const p of parks()){const d=Math.hypot(p.x-b.x,p.y-b.y)+R()*16;if(d<bd){const e=entry(p);if(e>=0){bd=d;best=e}}} if(best>=0)return best;
  for(let r=1;r<20;r++)for(let k=0;k<8;k++){const x=b.x+Math.round((R()*2-1)*r),y=b.y+Math.round((R()*2-1)*r);if(inb(x,y)&&G.road[at(x,y)])return at(x,y)} return at(1,G.hy??30); }
let parkList=[],parkVer=-1; const parks=()=>{if(parkVer!==G.ver){parkVer=G.ver;parkList=[...G.B.values()].filter(p=>KIND[p.k]&&KIND[p.k].park&&p.k!='hall')}return parkList};
// Places are looked up by neighborhood, so a search costs the same in a village and in a metropolis.
const CELL=16; let openJobs=[],jobCells=new Map(),shopCells=new Map(),vacant=[],schools=[];
function cells(list){const m=new Map();for(const b of list){const k=(b.y/CELL|0)*64+(b.x/CELL|0),a=m.get(k);a?a.push(b):m.set(k,[b])}return m}
function near(m,e,want,fn,reach=Math.ceil(REACH/CELL)){ // visits places outward from tile e until enough have been seen
  const cx=e%N/CELL|0,cy=(e/N|0)/CELL|0; let n=0; for(let r=0;r<=reach&&n<want;r++)for(let y=cy-r;y<=cy+r;y++)for(let x=cx-r;x<=cx+r;x+=y==cy-r||y==cy+r||!r?1:2*r){if(x<0||y<0||x>63)continue;const a=m.get(y*64+x);if(a)for(const b of a)if(fn(b))n++} }
function lookup(all){ openJobs=all.filter(b=>b.emp.length<jobsWanted(b)); jobCells=cells(openJobs); shopCells=cells(all.filter(b=>b.st&&(b.z=='c'&&b.lv<3&&b.emp.length&&!b.closed||KIND[b.k]&&(KIND[b.k].park||KIND[b.k].fun&&b.pow&&b.emp.length)))); vacant=all.filter(b=>homes(b)>b.res.length&&!b.fire); schools=all.filter(b=>b.k&&KIND[b.k].pupils&&b.st&&b.pow&&b.emp.length) }
const setWay=(c,k,w)=>{c[k+'w']=w;c[k+'d']=w?w.u:FAR;touch(c)};
function seekJob(c,min=0){ const e=where(c); if(e<0)return; const f=field(e); let best=null,bs=min;
  const rate=(b,d)=>{const rs=rolesOf(b),ri=b.emp.length%rs.length,s=rs[ri][2]*(.75+R()*.5)-d*28+(b.k?500:0);if(s>bs){bs=s;best=[b,ri]}};
  near(jobCells,e,60,b=>{ if(!G.B.has(b.id)||b.emp.length>=jobsWanted(b))return; const d=dist(f,entry(b)); if(d==FAR)return; rate(b,d/8); return 1 });
  if(SN){const a=access(e);if(a.length)for(let k=0;k<3;k++){const o=a[Math.floor(R()*a.length)][0],z=Math.floor(R()*SN);if(stops[z].m&&TT[o*SN+z]<500)near(jobCells,stops[z].e,3,b=>{if(!G.B.has(b.id)||b.emp.length>=jobsWanted(b))return;const t=transit(e,entry(b));if(t)rate(b,t.u/8);return 1},1)}} // work near a station down the line
  if(best){const w=way(c,f,e,entry(best[0]));if(!w)return;quit(c);c.j=best[0].id;c.ro=best[1];c.ud=0;c.sh=R();setWay(c,'j',w);best[0].emp.push(c.id);return true} }
function seekHome(c){ // prefers a free home that keeps the way to work short
  if(!vacant.length)return; const j=G.B.get(c.j),e=j?entry(j):where(c),f=e>=0?field(e):null; let best=null,bd=1e9;
  for(let k=0;k<Math.min(24,vacant.length*2);k++){const b=pick(vacant),t=entry(b);if(!G.B.has(b.id)||homes(b)<=b.res.length||t<0||!maps.conn[t])continue;let d=f?dist(f,t):FAR;if(f&&SN){const q=transit(t,e);if(q&&q.u<d)d=q.u}if(d==FAR&&j&&c.hd<3)continue;const s=(d==FAR?300:d/8)+R()*30;if(s<bd){bd=s;best=[b,d]}}
  if(!best)return; const[b,d]=best; if(j&&d==FAR)quit(c); c.h=b.id;c.hd=0;c.spot=null;c.s=0;c.sw=null;b.res.push(c.id);if(c.j){const t=entry(b);setWay(c,'j',way(c,field(t),t,e))}touch(c);return true }
function seekShop(c){ const e=where(c); c.s=0;c.sd=FAR;c.sw=null; if(e<0)return; const f=field(e); let bs=1e9; near(shopCells,e,14,b=>{ if(!G.B.has(b.id))return; const n=dist(f,entry(b)); if(n==FAR)return; const d=(n/8+2)*(.5+R())*(b.z?1:b.k=='stadium'?.7:1.8); if(d<bs){bs=d;c.s=b.id} return 1 }); if(c.s)setWay(c,'s',way(c,f,e,entry(G.B.get(c.s)))); touch(c) }

// Each resident's day: out to work or school, back, and an errand. Times are hours; trips are real routes along roads.
function trips(c){ if(c.tv===rv)return c.tr; const was=c.tr; c.tv=rv; c.tr=[]; const h=where(c), j=G.B.get(c.j);
  const go=(to,t0,stay,w)=>{ const old=was&&was.find(t=>t.o.a==h&&t.o.b==to&&t.m==w.m),o=old?old.o:{a:h,b:to,p:null,pv:0},d=w.h,m=w.m,n=w.n,car=m==1;c.tr.push({t:(t0+24)%24,d,o,n,m,w,car,rev:0},{t:(t0+d+stay)%24,d,o,n,m,w,car,rev:1,in:stay});};
  if(h<0)return c.tr;
  if(j){ const t=entry(j),svc=['fire','police','clinic','coal','bigpower','depot','hospital','airport','busdepot','station','metro','ferry','railyard'].includes(j.k)?c.sh:0, s=c.a<18?7.4+c.sh*.7:svc>.8?21+c.sh:svc>.55?13+c.sh*2:6.3+c.sh*3.1; if(t>=0&&c.jw)go(t,s,c.a<18?6.5:8,c.jw); c.work=[s,c.a<18?6.5:8] } else c.work=null;
  const s=G.B.get(c.s); if(s&&entry(s)>=0&&c.a>=16){ const base=!j?9.5+c.sh*8:(c.work[0]<10?18+c.sh*2.4:c.work[0]<20?8+c.sh*2:14+c.sh*2.5); if(c.sw)go(entry(s),base,.6+c.sh,c.sw) }
  return c.tr; }
const commute=c=>c.j&&c.jw?c.jw.u/8:0; // how long the way to work feels, in quiet street tiles
function doing(c,tod=G.tod){ // where is this person right now?
  for(const t of trips(c)){const k=(tod-t.t+24)%24;if(k<t.d)return{trip:t,f:k/t.d}} 
  for(let i=0;i<c.tr.length;i+=2){const o=c.tr[i],b=c.tr[i+1],k=(tod-o.t+24)%24;if(k>=o.d&&k<o.d+b.in)return{at:i==0&&c.j?c.j:c.s,work:i==0&&!!c.j}} return{at:c.h,home:1} }

// ---------- the clock ----------
function step(h){ // h = hours to advance
  if(G.over)return; const a=Math.floor(G.tod); G.tod+=h; if(G.tod>=24){G.tod-=24;G.day++;rounds(1);hour(0);midnight();roll=null}else{rounds(G.tod/24);if(Math.floor(G.tod)!=a)hour(Math.floor(G.tod))} }
// Everyone gets one look at their life each day, home by home, spread evenly over the day so a big city never stutters.
let roll=null, rc=0, eighth=0, part=new Uint32Array(NN);
// Drivers hear about jams through the day, an eighth of the city at a time, so they spread out over the roads instead of all switching at once.
function hearTraffic(){ const a=coldFlow?.5:.14; coldFlow=false; for(let i=0;i<NN;i++)if(G.road[i]){const v=(tnext[i]-part[i])*8;part[i]=tnext[i];flow[i]+=(v-flow[i])*a}else flow[i]=0; weigh() }
function rounds(f){ if(!roll){roll=[];for(const b of G.B.values())if(b.z=='r'&&b.res.length||b.z=='i'&&b.emp.length)roll.push(b.id);for(const c of G.C.values())if(!c.h)roll.push(-c.id);rc=f<1?Math.floor(roll.length*f):0; eighth=Math.floor(f*8); for(let i=roll.length-1;i>0;i--){const j=Math.floor(R()*(i+1)),t=roll[i];roll[i]=roll[j];roll[j]=t} }
  for(const end=Math.floor(roll.length*f);rc<end;rc++){const i=roll[rc]; if(i<0){const c=G.C.get(-i);c&&!c.h&&look(c,where(c))}else{const b=G.B.get(i);if(b&&b.z=='i')haul(b,1);else if(b){const e=entry(b);for(const id of b.res.slice()){const c=G.C.get(id);c&&look(c,e)}}}}
  const k=Math.floor(f*8); if(k!=eighth){eighth=k;hearTraffic()} }
function look(c,e){ const f=e>=0?field(e):null, busy=c.tv===rv&&!!doing(c).trip;
  const far=(k,id)=>{ const b=G.B.get(id),w=b&&f?way(c,f,e,entry(b)):null,o=c[k+'w']; if(!w){if(o)setWay(c,k,null);return FAR} // a plan only changes when it is worth it, and not while someone is on the road
    if(!busy&&(!o||o.m!=w.m||Math.abs(o.h-w.h)>.12+o.h*.06))setWay(c,k,w);else if(o){o.fh=Math.min(o.h,w.fh)} return w.u };
  if(c.j&&far('j',c.j)==FAR&&R()<.35)quit(c); if(c.s)far('s',c.s);
  if(c.a<18){if(!c.j&&R()<.6)schoolSeek(c)} else if(!c.j)seekJob(c); else if(R()<.05){const b=G.B.get(c.j),w=b?roleOf(b,c.ro)[2]:0;seekJob(c,w*1.12+(b&&b.k?500:0))}
  if(!c.s||R()<.35)seekShop(c); feel(c);
  if(f)for(const t of trips(c))if(!t.rev){if(t.car)trace(f,t.o.b,2);else if(t.m==2){const q=transit(e,t.o.b);if(q)rideOn(q.a,q.z)}} }

let grew=0;
function hour(h){
  const s=stats(); { let q='';for(const b of G.B.values())if(b.k&&KIND[b.k].net&&b.st&&b.pow&&!b.fire)q+=b.id+(b.emp.length?(b.k=='busdepot'?'d'+(b.emp.length>>1):'s'):'n');if(q!==crews){crews=q;nv++;dirty=true} } if(dirty)calcMaps(); ride=taxis();proud=hall();cheer=running('stadium');fly=running('airport'); const P=s.pop, tf=1+(8-G.tax)*.045; let all=[...G.B.values()];
  let pr=0,pc=0,pi=0; for(const b of all)if(!b.st&&b.z){const v=CAP[b.z][b.lv];b.z=='r'?pr+=v:b.z=='c'?pc+=v:pi+=v}
  const jobs=s.open-s.jobless; // positions nobody in town can fill
  const top=Math.max(120,P*.1); // a bigger city builds more at once
  G.dem={r:clamp((10+jobs*1.15-s.vac-pr+(s.mood-55)*.3)*tf+(P<30?6:0),-60,top),c:clamp((4+P*.38*(1+.1*fly)-s.jc)*tf,-60,top),i:clamp((14+P*.43*(1+.06*fly+(yardsOn.length?.05:0))-s.ji)*tf,-60,top)};
  // construction
  for(const b of all)if(!b.st&&(b.t-=1)<=0){b.st=1;if(b.k)nv++;changed()}
  // new lots
  const lots={r:[],c:[],i:[]}; for(let i=0;i<NN;i++)if(G.zone[i]&&!G.bat[i]&&maps.pow[i]==2&&linked(i%N,i/N|0))lots[ZN[G.zone[i]]].push(i);
  for(const z of'rci'){ let d=G.dem[z],n=Math.min(5+Math.floor(P/700),Math.ceil(d/14)); if(n<1||d<=1||!lots[z].length)continue; const best=lots[z].map(i=>[i,maps.val[i]*(z=='i'?-.3:1)+R()*50]).sort((a,b)=>b[1]-a[1]);
    for(const[k]of best){if(n--<=0||d<=1)break;add({z,lv:1,v:pick(VAR[z][1]),x:k%N,y:k/N|0,w:1,h:1,st:0});d-=CAP[z][1];changed()} }
  // busy lots grow taller where land is worth it
  for(let n=0;n<Math.ceil(all.length/14);n++){const b=pick(all);if(!b||!b.z||!b.st||b.closed||b.fire||!b.pow||!G.B.has(b.id))continue;const c=CAP[b.z],top=BIG[b.z]-1; if(b.w>1)continue; if(b.lv>=top-1&&join(b))continue; if(b.lv>=top)continue; const full=b.z=='r'?b.res.length/c[b.lv]:b.emp.length/c[b.lv],gain=c[b.lv+1]-c[b.lv],v=maps.val[at(b.x,b.y)],need=b.z=='i'?[0,0,18][b.lv]:[0,33,47,62][b.lv]; const older=G.day-(b.born||0)>=1;
    if(older&&full>=.75&&G.dem[b.z]>gain*.35&&v>=need){b.lv++;b.v=pick(VAR[b.z][b.lv]);b.st=0;b.t=2+b.lv;b.born=G.day;for(const id of b.emp){const p=G.C.get(id);p&&(p.ro%=rolesOf(b).length)}changed()}}
  // work: people look for jobs themselves
  all=[...G.B.values()]; // some lots may just have been joined
  lookup(all); const some=(a,fn)=>{const n=Math.min(a.length,Math.max(70,Math.ceil(a.length/8))),o=Math.floor(R()*a.length);for(let k=0;k<n;k++){const c=a[(o+k)%a.length];if(G.C.has(c.id))fn(c)}};
  some(idle,c=>{if(!c.j)seekJob(c)});
  // a public building with hardly any crew wins people over from shops and factories, so a new station does not stand empty
  for(const b of openJobs)if(b.k&&b.emp.length<Math.ceil(KIND[b.k].jobs*.35))for(let k=0;k<5;k++){const o=pick(all);if(!o.z||o.z=='r'||o.emp.length<3)continue;const c=G.C.get(pick(o.emp)),e=c?where(c):-1;if(e<0)continue;const w=way(c,field(e),e,entry(b));if(!w||w.u>(c.jw?c.jw.u*1.3+80:400))continue;quit(c);c.j=b.id;c.ro=b.emp.length%rolesOf(b).length;c.sh=R();b.emp.push(c.id);setWay(c,'j',w);if(k>2)break} some(tent,c=>{if(!c.h&&(c.j||c.m>500))seekHome(c)});
  // people move to town
  if(s.vac>0&&s.jobless<4+s.work*.06){ let n=Math.min(s.vac,Math.ceil((3+Math.max(0,jobs)*.22)*clamp(s.mood/58,.2,1.4))); const o=all.filter(b=>homes(b)>b.res.length&&b.pow&&!b.fire&&entry(b)>=0&&maps.conn[entry(b)]); while(n>0&&o.length){const b=pick(o),room=homes(b)-b.res.length;if(room<=0){o.splice(o.indexOf(b),1);continue}const fam=pick(LAST),k=Math.min(room,1+Math.floor(R()*R()*4.5));for(let i=0;i<k;i++)newcomer(b,fam,i>1||i==1&&R()<.25);n-=k} }
  burn(all,h); if(P<4000)stats(); if(P>G.peak){const o=G.peak;G.peak=P;for(const[m,t]of[[50,'a hamlet'],[150,'a village'],[400,'a town'],[1000,'a city'],[2000,'a big city'],[5000,'a metropolis'],[15000,'a great metropolis'],[40000,'a megacity']])if(o<m&&P>=m){news(`${G.name} is now ${t} with ${m.toLocaleString('en-US')} residents.`,'good');if(m==150)news('City hall is ready to build.','good');if(m==1000)news('The big power station is ready to build.','good')}}
}
// Four neighbors in a square, all nearly as tall as they can get, are replaced by one big building. Everybody keeps their home and job.
function join(b){ const z=b.z,top=BIG[z],need={r:46,c:52,i:0}[z],cap=CAP[z][top];
  for(const[ox,oy]of[[0,0],[-1,0],[0,-1],[-1,-1]]){ const x=b.x+ox,y=b.y+oy,four=[]; let have=0,used=0,val=0;
    for(let j=0;j<2;j++)for(let i=0;i<2;i++){const o=inb(x+i,y+j)&&G.B.get(G.bat[at(x+i,y+j)]);if(!o||o.z!=z||o.w>1||o.lv<top-2||!o.st||o.fire||o.closed||!o.pow)continue;four.push(o);have+=CAP[z][o.lv];used+=z=='r'?o.res.length:o.emp.length;val+=maps.val[at(x+i,y+j)]/4}
    if(four.length<4||z!='i'&&four.filter(o=>o.lv==top-1).length<2||used<have*.72||val<need||G.dem[z]<(cap-have)*.3)continue;
    const n={z,lv:top,v:pick(VAR[z][top]),x,y,w:2,h:2,st:0},res=[],emp=[]; for(const o of four){res.push(...o.res);emp.push(...o.emp);o.res=[];o.emp=[];raze(o)}
    add(n);n.t=7;n.born=G.day;n.pow=1;n.res=res;n.emp=emp; const rn=rolesOf(n).length; for(const id of res){const c=G.C.get(id);c.h=n.id;touch(c)} for(const id of emp){const c=G.C.get(id);c.j=n.id;c.ro%=rn;touch(c)}
    G.dem[z]-=cap-have; G.joined=(G.joined||0)+1; if(G.joined<4||G.joined%25==0)news(`Four ${{r:'homes',c:'offices',i:'factories'}[z]} are making way for ${nameOf(n)}.`,'good',n); changed(); return true }
  return false }
function schoolSeek(c){ const e=where(c);if(e<0||!schools.length)return;const f=field(e);let b=null,d=60;for(const s of schools){const k=KIND[s.k];if(!G.B.has(s.id)||k.from>c.a||s.pup.length>=k.pupils*staff(s))continue;const t=dist(f,entry(s))/8-(k.from?12:0)+(k.from?0:20);if(t<d){d=t;b=s}}if(b){c.j=b.id;setWay(c,'j',way(c,f,e,entry(b)));b.pup.push(c.id);touch(c)} }
function feel(c){ const b=G.B.get(c.h),i=b?at(b.x,b.y):0; let t=46; const why=[]; const add_=(v,s)=>{t+=v;if(Math.abs(v)>=3)why.push([Math.round(v),s])};
  if(c.a>=18)c.j?add_(12,'Has a job'):add_(-18,'Out of work'); else c.j?add_(10,'Goes to school'):add_(-4,'No school place');
  if(!b)add_(-30,'No home');else{const v=maps.val[i];add_((v-35)*.28,v>=35?'Nice neighborhood':'Shabby neighborhood');add_(-maps.pol[i]*.3,'Bad air');add_(-maps.crime[i]*.3,'Crime nearby');add_(maps.clinic[i]*.07,'Clinic nearby');if(!b.pow)add_(-16,'Power is out')}
  add_((8-G.tax)*2,G.tax>8?'High taxes':'Low taxes'); const k=commute(c);if(k>14)add_(-Math.min(12,(k-14)*.6)*(ride&&c.jw.m<2?.5:1),'Long trip to work'); if(c.j&&c.jw&&c.jw.m==1&&c.jw.h-c.jw.fh>.25)add_(-Math.min(10,(c.jw.h-c.jw.fh)*7),'Stuck in traffic'); if(proud)add_(4,'Proud of city hall'); if(cheer>.3)add_(5*cheer,'Loves the home team');
  c.mood=clamp(c.mood+(clamp(t,0,100)-c.mood)*.45,0,100); c.why=why.sort((a,b)=>Math.abs(b[0])-Math.abs(a[0])).slice(0,4); }
let ride=0,proud=0,cheer=0,fly=0; const running=k=>{for(const b of G.B.values())if(b.k==k&&b.st&&b.pow&&!b.fire)return staff(b);return 0};
const hall=()=>{for(const b of G.B.values())if(b.k=='hall'&&b.st&&b.emp.length>3)return 1;return 0}, taxis=()=>{let n=0;for(const b of G.B.values())if(b.k=='depot'&&b.st)n+=b.emp.length;return n};
function midnight(){ // one day on the street is one month on the calendar
  const s=stats(); maps.traf=tnext;tnext=new Uint32Array(NN);part.fill(0); settleRiders(); nv++; const T_={walk:0,car:0,transit:0,late:0,min:0,n:0}; let shut=0, wages=0,biz=0,svc=0,up=0,roads=0,cust=new Map();
  for(const c of [...G.C.values()]){ const j=G.B.get(c.j); if(c.s)cust.set(c.s,(cust.get(c.s)||0)+1);
    if(c.a>=18){ if(j){const w=roleOf(j,c.ro)[2];wages+=w;c.m=Math.min(6500,c.m+w*.2);c.ud=0;const jw=c.jw,lt=jw?Math.max(0,jw.h-jw.fh):0;if(jw){T_.n++;T_[jw.m==1?'car':jw.m?'transit':'walk']++;T_.min+=jw.h*60;if(lt>.6)T_.late++} if(j.z)biz+=w*.55*(1-Math.min(.4,lt*.25));else svc+=9*G.fund/100}else{c.ud++;c.m-=1500} }
    if(c.h&&c.m<0&&!c.j&&c.a>=18){const b=G.B.get(c.h);if(b){b.res=b.res.filter(i=>i!=c.id);c.spot=streetSpot(b)}c.h=0;c.hd=0;c.m=0;touch(c)} else if(!c.h){c.hd++;if(c.m<0)c.m=0}
    if(!c.h&&c.hd>7&&R()<.4||c.ud>9&&R()<.25||c.mood<14&&R()<.3)leave(c); }
  for(const b of[...G.B.values()]){ if(!b.st)continue; const k=KIND[b.k]; if(k)up+=k.upkeep;
    if(b.z=='c'&&b.lv<3){ b.cust=Math.round((b.cust||0)*.4+(cust.get(b.id)||0)*.6); b.want=Math.max(2,Math.ceil(b.cust/1.7)+1); if(b.emp.length>b.want+1){const c=G.C.get(b.emp[b.emp.length-1]);c&&quit(c)} }
    if(b.z=='c'||b.z=='i'){ if(!b.emp.length){b.idle++; if(b.idle>=4&&!b.closed){b.closed=1;if(++shut<3)news(`${nameOf(b)} closed. It could not find workers.`,'bad');changed()} if(b.idle>=9){raze(b);changed()} }else{b.idle=0;b.closed=0} } if(b.closed&&s.jobless>4&&R()<.4){b.closed=0;b.idle=0;changed()} }
  if(shut>2)news(shut==3?'Another business closed. It could not find workers.':`${shut-2} more businesses closed. They could not find workers.`,'bad');
  let tracks=0; for(let i=0;i<NN;i++){if(G.road[i])roads+=[0,.35,.9,2.2][G.road[i]]+G.junc[i]*1.5;if(G.rail[i])tracks+=.5;if(G.sub[i])tracks+=1.2;if(G.stop[i])tracks+=.6} roads=Math.max(0,roads-(G.hw||0)*.35); G.trips={walk:T_.walk,car:T_.car,transit:T_.transit,late:T_.n?T_.late/T_.n:0,min:T_.n?T_.min/T_.n:0,riders:riders.slice()};
  const t=G.tax/100,L={homes:Math.round(wages*t*.014),business:Math.round(biz*t*.013),fares:Math.round(Math.min(taxis()*14,s.pop*.6)),pay:-Math.round(svc),upkeep:-Math.round(up),roads:-Math.round(roads),tracks:-Math.round(tracks),transit:Math.round(riders.reduce((a,b)=>a+b,0)*.09),loan:0};
  L.tickets=Math.round(Math.min(s.pop*.22,2600)*cheer);L.flights=Math.round(Math.min(s.pop*.2,5200)*fly);
  if(G.loan>0){L.loan=-Math.min(G.loan,275);G.loan+=L.loan} L.net=Object.values(L).reduce((a,b)=>a+b,0); G.last=L; if(!G.free)G.money+=L.net;
  dirty=true; G.hist.push([G.day,s.pop,Math.round(G.money),s.approve,Math.round(s.rate*100)]); if(G.hist.length>240)G.hist.shift();
  if(G.mode=='sandbox'&&G.money<0){G.money=5000;news('A state grant of $5,000 tops up the city. Sandbox cities never go broke.','good')}
  if(G.mode=='challenge'){ if(G.money<0){G.red++;news(G.red<3?`The city is in debt. ${3-G.red} month${G.red==2?'':'s'} left to fix it.`:'The city is bankrupt.','bad');if(G.red>=3)return end('broke')}else G.red=0;
    if(G.day%12==11&&G.day>12)news('Election next month. More than half of residents need to be happy.','info'); if(G.day%12==0&&G.day>=24&&s.pop>=20){if(s.approve>=50)news(`You won the election with ${s.approve}% of the vote.`,'good');else return end('vote',s.approve)} }
  if(s.pop>300&&G.trips.late>.22&&G.day%4==1)news(`${Math.round(G.trips.late*100)}% of workers are late because of traffic. Wider roads, buses or a subway would help.`,'bad');
  if(s.pop>20){ if(s.rate>.18&&G.day%3==0)news(`${s.jobless} people are out of work. Zone more shops or industry.`,'bad'); else if(s.open>s.pop*.25&&s.vac<4&&G.day%3==0)news('Businesses cannot find workers. Zone more homes.','info'); if(s.homeless>3&&G.day%2==0)news(`${s.homeless} people have no home tonight.`,'bad'); if(supply<used*1.08+4&&G.day%2)news('Power is nearly used up. Build another plant.','bad') }
  changed(); }
function end(why,v){G.over={why,v};news(why=='vote'?`Voted out with ${v}% support.`:'The city is bankrupt.','bad');hooks.over(G.over)}
function burn(all,h){
  if(G.fires&&G.C.size>120&&G.day>=8&&R()<.0011*Math.sqrt(G.B.size)){const o=all.filter(b=>b.st&&!b.fire&&!(KIND[b.k]&&(KIND[b.k].park||KIND[b.k].make)));if(o.length){const b=pick(o);ignite(b)}}
  for(const b of all){ if(!b.fire||!G.B.has(b.id))continue; if(b.crew){b.fire-=34*b.crew;if(b.fire<=0){b.fire=0;b.dmg=0;b.crew=0;news(`Firefighters saved ${nameOf(b)}.`,'good');changed();continue}} else b.fire=Math.min(100,b.fire+9+(b.pow?0:2)); b.dmg+=b.fire*(b.w>1?.045:.07);
    if(b.fire>70&&R()<.10){const i=[[1,0],[-1,0],[0,1],[0,-1]][Math.floor(R()*4)],x=b.x+i[0],y=b.y+i[1];const o=inb(x,y)&&G.B.get(G.bat[at(x,y)]);if(o&&!o.fire&&o.id!=b.id&&R()<1-maps.fire[at(x,y)]/130)ignite(o,1)}
    if(b.dmg>=100){news(`${nameOf(b)} burned down.`,'bad');raze(b);changed()} } }
function ignite(b,q){b.fire=22;b.dmg=0;b.crew=0;if(!q)news(`Fire at ${nameOf(b)}!`,'bad',b);hooks.fire&&hooks.fire(b);changed()}
function news(t,k='info',b){const e={t,k,day:G.day,x:b?b.x:null,y:b?b.y:null};G.news.unshift(e);if(G.news.length>30)G.news.pop();hooks.news(e)}
function borrow(){if(G.loan>0)return false;G.money+=5000;G.loan=5500;return true}

// ---------- save and load ----------
const pack=a=>{let s='',i=0;while(i<a.length){let n=1;while(i+n<a.length&&a[i+n]==a[i]&&n<999)n++;s+=(n>1?n:'')+String.fromCharCode(97+a[i]);i+=n}return s};
const unpack=(s,a)=>{let i=0;for(const m of s.matchAll(/(\d*)([a-z])/g)){const n=m[1]?+m[1]:1;a.fill(m[2].charCodeAt(0)-97,i,i+n);i+=n}return a};
// Residents and buildings are packed 15 bits to a character, so even a huge city fits in the browser's small storage.
function writer(){let s=[],t='',c=0,n=0;return{put(v,b){v=clamp(Math.round(v)||0,0,2**b-1);while(b>0){const k=b<15-n?b:15-n;c|=(v&(1<<k)-1)<<n;v>>>=k;n+=k;b-=k;if(n==15){t+=String.fromCharCode(256+c);c=n=0;if(t.length>4000){s.push(t);t=''}}}},end(){if(n)t+=String.fromCharCode(256+c);return s.join('')+t}}}
function reader(s){let i=0,c=0,n=0;return b=>{let v=0,g=0;while(b>0){if(!n){c=s.charCodeAt(i++)-256;n=15}const k=Math.min(b,n);v|=(c&(1<<k)-1)<<g;c>>=k;n-=k;g+=k;b-=k}return v}}
const index=a=>new Map(a.map((v,i)=>[v,i])), FI=index(FIRST), LI=index(LAST);
const KINDS=Object.keys(KIND), LK=[...LOOKS,...KIDS], KI=index(LK);
function save(){ const B=[...G.B.values()],ix=new Map(B.map((b,i)=>[b.id,i+1])),w=writer(),q=writer(); let n=0;
  for(const b of B){w.put(b.x,8);w.put(b.y,8);w.put(b.z?'rci'.indexOf(b.z):3+KINDS.indexOf(b.k),5);w.put(b.lv||0,3);w.put(b.v?b.v.charCodeAt(0)-97:0,3);w.put(b.st?1:0,1);w.put(b.t,4);w.put(b.fire,7);w.put(b.dmg,7);w.put(b.closed?1:0,1);w.put(b.idle,4);w.put(b.cust,12);w.put(b.want,7);w.put(b.born||0,14)}
  for(const c of G.C.values()){n++;const[f,l]=c.n.split(' ');q.put(FI.get(f),6);q.put(LI.get(l),6);q.put(c.a,7);q.put(ix.get(c.h)||0,16);q.put(ix.get(c.j)||0,16);q.put(ix.get(c.s)||0,16);q.put(c.ro,3);q.put((c.m+2000)/4,12);q.put(c.mood,7);q.put(c.ud,5);q.put(c.hd,5);q.put(c.sh*1023,10);q.put(KI.get(c.lk),5);for(const w of[c.j&&c.jw,c.s&&c.sw]){q.put(w?1:0,1);if(w){q.put(w.m,2);q.put(w.n,8);q.put(w.u/2,11);q.put(w.h*20,7);q.put(w.fh*20,7)}}const o=!c.h&&c.spot!=null;q.put(o?1:0,1);if(o)q.put(c.spot,16)}
  return JSON.stringify({...G,v:3,size:N,pop:n,nB:B.length,...Object.fromEntries(LAYERS.map(k=>[k,pack(G[k])])),flow:pack(Array.from(flow,v=>v<4?0:Math.min(25,Math.round(Math.log(v/4)/Math.log(1.4))+1))),bat:0,B:w.end(),C:q.end()}) }
function load(txt){ const o=JSON.parse(txt); if(![1,2,3].includes(o.v))throw Error('save version'); const old=o.v<3,fl=o.flow; delete o.flow; resize(o.v>1?o.size:64); const land=landArrays(); for(const k of LAYERS)if(o[k])land[k]=unpack(o[k],land[k]); Object.assign(o,land);
  let B,C;
  if(o.v==1){ B=o.B; C=o.C.map(a=>{const[id,n,ag,h,j,ro,m,mood,ud,hd,s,sh,lk,spot]=a;return{id,n,a:ag,h,j,ro,m,mood,ud,hd,s,sh,lk,spot,tv:0}}) }
  else{ const r=reader(o.B),q=reader(o.C); B=[];C=[]; for(let i=1;i<=o.nB;i++){const x=r(8),y=r(8),k=r(5),lv=r(3),v=r(3),b={id:i,x,y,w:1,h:1}; if(k<3){b.z='rci'[k];b.lv=lv;b.w=b.h=sizeOf(b.z,lv);b.v=String.fromCharCode(97+v)}else{b.k=KINDS[k-3];b.w=KIND[b.k].w;b.h=KIND[b.k].h} b.st=r(1);b.t=r(4);b.fire=r(7);b.dmg=r(7);b.closed=r(1);b.idle=r(4);b.cust=r(12);b.want=r(7);b.born=r(14);b.pow=0;B.push(b)}
    for(let i=1;i<=o.pop;i++){const c={id:i,n:FIRST[q(6)]+' '+LAST[q(6)],a:q(7),h:q(16),j:q(16),s:q(16),ro:q(3),m:q(12)*4-2000,mood:q(7),ud:q(5),hd:q(5),sh:q(10)/1023,lk:LK[q(5)],spot:null,tv:0};for(const k of'js'){let w=null;if(old){const n=q(8);if(n<255)w=plain(n,c.a)}else if(q(1))w={m:q(2),n:q(8),u:q(11)*2,h:q(7)/20,fh:q(7)/20};c[k+'w']=w;c[k+'d']=w?w.u:FAR}if(q(1))c.spot=q(16);C.push(c)} o.nb=o.nB+1;o.nc=o.pop+1 }
  o.B=new Map();for(const b of B){b.res=[];b.emp=[];b.pup=[];b.sent=b.crew=0;o.B.set(b.id,b);for(let j=0;j<b.h;j++)for(let i=0;i<b.w;i++)o.bat[at(b.x+i,b.y+j)]=b.id}
  o.C=new Map();for(const c of C){o.C.set(c.id,c);const h=o.B.get(c.h),j=o.B.get(c.j);h?h.res.push(c.id):c.h=0;j?(c.a<18?j.pup:j.emp).push(c.id):c.j=0} delete o.nB;delete o.pop; o.v=3;o.size=N;o.hy=o.hy??30; G=o;wipe(); coldFlow=!fl; if(fl){flow=Float32Array.from(unpack(fl,new Uint8Array(NN)),v=>v?4*1.4**(v-1):0);roadsChanged();nv++;calcMaps()} stats();lookup([...G.B.values()]);return G }

// ---------- a small town to look at first ----------
function sample(){ create({name:'Plumtown',mode:'sandbox',seed:4242}); G.free=true; const rect=(t,x0,y0,x1,y1)=>{const a=[];for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)a.push([x,y]);const r=build(t,a);return r};
  for(let i=0;i<NN;i++){const x=i%N,y=i/N|0;if(G.terr[i]==1&&x<38&&x>14&&y>17&&y<43)G.terr[i]=0} wipe();
  for(const y of[21,24,27,33,36,39])rect('road',18,y,36,y); for(const x of[18,24,30,36])rect('road',x,21,x,39);
  rect('coal',38,21,38,21); rect('coal',38,18,38,18); rect('coal',38,15,38,15); rect('road',37,15,37,23); rect('road',36,24,37,24); rect('road',37,27,41,27);
  for(const[k,x,y]of[['fire',22,29],['police',28,29],['clinic',19,32],['school',25,32],['depot',31,32],['hall',26,29],['plaza',25,29],['garden',21,26],['play',22,35],['garden',28,38],['plaza',27,32],['play',33,38],['garden',19,38],['wind',39,26],['wind',40,26],['wind',41,26]])rect(k,x,y,x,y);
  rect('c',19,28,35,29); rect('c',19,31,35,32); rect('r',19,22,23,26); rect('r',25,22,29,26); rect('r',19,34,35,35); rect('r',19,37,35,38); rect('i',31,22,35,26); rect('i',37,26,38,26);rect('i',37,28,41,28);rect('i',13,29,17,29);rect('i',13,31,17,31); G.peak=150; rect('hall',26,29,26,29);
  rect('avenue',18,30,36,30); rect('lights',24,30,30,30); rect('round',30,27,30,27); rect('round',24,33,24,33); rect('rail',0,13,63,13); rect('railyard',31,14,31,14); rect('road',31,16,37,16); rect('road',24,17,24,20); rect('road',25,17,28,17); rect('busdepot',26,16,26,16);rect('line',38,17,38,17);
  for(const[x,y]of[[21,30],[27,30],[33,30],[21,24],[27,24],[33,24],[21,36],[27,36],[33,36]])rect('busstop',x,y,x,y);
  for(let h=0;h<24*14;h++)step(1); G.free=false; G.money=30000; G.news=[]; G.tod=9; G.goal=99; stats(); return G }
return {ROADS,MODES,LAYERS,back,haul,leg,links:()=>links,stops:()=>stops,transit,access,arms,get wt(){return wt},get ft(){return ft},get flow(){return flow},get riders(){return riders},get yards(){return yardsOn},boarded,stuck,busDrivers:()=>drivers,BIG,join,get N(){return N},SIZES,expand,path,dist,REACH,KIND,CAP,ZN,create,load,save,sample,step,build,undo,can,price,locked,entry,route,field,trips,doing,commute,feel,stats,news,borrow,ignite,rolesOf,roleOf,spriteOf,nameOf,homes,jobCap,jobsWanted,staff,lotRoad,linked,hash,calcMaps,taxis,POW,
  get G(){return G},get maps(){return maps},get st(){return st||stats()},get rv(){return rv},hooks,set quiet(v){}}
})();
if(typeof module!='undefined')module.exports=Sim;

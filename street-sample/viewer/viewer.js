// Art viewer only: it moves painted figures along fixed paths. There is no game or simulation here.
{
const $=s=>document.querySelector(s), view=$('#view'), out=view.getContext('2d');
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
// World units are street-view pixels. Each level is its own artwork at 1, 4 or 16 units per pixel.
const BX=2640, BY=1344, W=2400, G=700, CITY=BX*7, CX0=-3*BX, CY0=-4*BY;
const LV=[
 {k:1, x:0,   y:0,   w:W,    h:BY,   name:'street'},
 {k:4, x:-BX, y:-BY, w:3*BX, h:3*BY, name:'mid'},
 {k:16,x:CX0, y:CY0, w:CITY, h:9*BY, name:'city'}];
const img={}; let D,SP;
const files=['street','street-glow','street-shadow','street-light','mid','mid-glow','mid-light','city','city-glow','city-light','sprites','sprites-glow'];
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), mod=(a,b)=>((a%b)+b)%b;
const rnd=s=>{let t=Math.imul(s^0x9e3779b9,0x85ebca6b);t^=t>>>13;t=Math.imul(t,0xc2b2ae35);return((t^t>>>16)>>>0)/4294967296};
const cv=(w=1,h=1)=>{const c=document.createElement('canvas');c.width=w;c.height=h;c.g=c.getContext('2d');return c};
const A=cv(),E=cv(),L=cv(); let sil;

// ---------- light ----------
const MOOD={day:{a:[255,255,255],l:0,g:0,s:1},dusk:{a:[242,184,172],l:.5,g:.8,s:.55},night:{a:[66,74,134],l:1,g:1,s:0}};
let mood=structuredClone(MOOD.day), goal='day', rain=0, rainGoal=0;

// ---------- cast ----------
const walkers=[], idle=[], cars=[];
function cast(){
  const names=D.outfits.filter(n=>!['jogger','kid','kid2','parent','baker','gardener'].includes(n));
  let n=0;
  const add=(o)=>walkers.push({umb:rnd(n*7+3)<.55?n%4:-1,...o,id:n++});
  for(let r=-1;r<2;r++){
    const y0=r*BY, len=3*BX;
    for(let i=0;i<30;i++){ const far=i%5<3, d=rnd(i+r*50+9)<.5?1:-1;
      add({k:names[(i*7+r*5+20)%names.length],x:i*len/30+rnd(i*3+r)*150,y:y0+(far?[718,744,758,771][i%4]:[1022,1036,1050][i%3]),d,v:30+rnd(i+77)*12,c:36}); }
    for(let i=0;i<3;i++){ const x=i*len/3+500+r*300;
      add({k:'parent',x,y:y0+1040,d:1,v:29,c:36}); add({k:i%2?'kid2':'kid',x:x+34,y:y0+1046,d:1,v:29,c:25,umb:-1});
      add({k:'shopper',x:x+900,y:y0+752,d:-1,v:31,c:36,umb:-1,dog:i%2}); }
  }
  for(const[x,d,y]of[[300,1,1236],[1700,-1,1250]]) walkers.push({k:'jogger',x,y,d,v:88,c:52,umb:-1,id:n++,span:[-60,W+60],skip:[880,1440]});
  for(const[k,x,y,f]of[['fire',905,738],['fire2',962,744],['cabbie',2040,748],['baker',486,722],['gent',300,1207,1],['artist',622,1207,1],['student',662,1207,1],['kid2',1090,1296],['gardener',2262,1202],['elder',2106,1207,1],['nurse',2098,753,1],['cop',1062,744]])
    idle.push({k,x,y,sit:f,id:n++});
  const kinds=['taxi','car0','car1','bus','car2','van','car3','taxi','car4','car0','car2'];
  for(let r=-4;r<5;r++)for(const d of[1,-1])for(let i=0;i<24;i++){ if(rnd(i*13+r*71+d*5)<.12)continue;
    cars.push({k:kinds[Math.floor(rnd(i*31+r*17+d*3+400)*kinds.length)],x:i*770+rnd(i+r*9+d)*200,r,d,v:d>0?118:104}); }
}
const posW=(w,t)=>{ if(w.span){const[a,b]=w.span;return a+mod(w.x+w.d*w.v*t-a,b-a)} return -BX+mod(w.x+w.d*w.v*t,3*BX) };
const posC=(c,t)=>CX0+mod(c.x+c.d*c.v*t,CITY);

// ---------- camera ----------
let dpr=1,vw=1,vh=1,cam={x:820,y:745,z:3},fly=null,vel={x:0,y:0},T=[1,1,1],b1,b2,zmin,zmax;
let cur=0,prev=0,fade=1;
function size(first){
  dpr=Math.min(devicePixelRatio||1,3); vw=Math.max(1,Math.round(innerWidth*dpr)); vh=Math.max(1,Math.round(innerHeight*dpr)); view.width=vw; view.height=vh;
  const s=clamp(Math.round(Math.min(vw/330,vh/270)),2,14), m=clamp(Math.round(Math.min(vw/260,vh/240)),2,12),
        cover=Math.max(vw/1155,vh/756), c=Math.max(Math.round(Math.min(vw/520,vh/330)),Math.ceil(cover));
  const fit0=Math.max(vw/W,vh/BY), fit1=Math.max(vw/(3*BX),vh/(3*BY));
  T=[Math.max(s,Math.ceil(fit0)),Math.max(m/4,Math.ceil(fit1*4)/4),c/16];
  b2=Math.max(Math.sqrt(T[0]*T[1]),fit0); if(b2>=T[0])b2=T[0]*.99; b1=Math.max(Math.sqrt(T[1]*T[2]),fit1);
  zmin=cover/16; zmax=Math.max(T[0]*2.5,8); if(first)cam.z=T[0]; cam.z=clamp(cam.z,zmin,zmax);
}
const level=z=>z>=b2?0:z>=b1?1:2;
function bound(c){
  const l=level(c.z), B=LV[l]; let x0=B.x,y0=B.y,x1=B.x+B.w,y1=B.y+B.h;
  if(l){ const N=LV[l-1], lo=l==1?b1:zmin, hi=l==1?b2:b1; let t=clamp(Math.log(c.z/lo)/Math.log(hi/lo),0,1); t=t*t*t;   // glide toward the finished area while zooming in
    x0+=(N.x-x0)*t;y0+=(N.y-y0)*t;x1+=(N.x+N.w-x1)*t;y1+=(N.y+N.h-y1)*t; }
  const hw=vw/c.z/2,hh=vh/c.z/2;
  c.x=x1-x0<2*hw?(x0+x1)/2:clamp(c.x,x0+hw,x1-hw); c.y=y1-y0<2*hh?(y0+y1)/2:clamp(c.y,y0+hh,y1-hh);
}
function zoomAt(px,py,z){ z=clamp(z,zmin,zmax); const wx=cam.x+(px-vw/2)/cam.z, wy=cam.y+(py-vh/2)/cam.z; cam.z=z; cam.x=wx-(px-vw/2)/z; cam.y=wy-(py-vh/2)/z; bound(cam); }
function goto(z,x=cam.x,y=cam.y,ms=900){ const to={x,y,z}; bound(to); if(still){cam=to;return} fly={a:{...cam},b:to,t:0,ms}; }
let settle=0;
const snapZ=z=>{ const k=LV[level(z)].k, s=Math.max(1,Math.round(z*k))/k; return level(s)==level(z)&&s>=zmin&&s<=zmax?s:z };

// ---------- painting ----------
function spr(g,im,s,x,y,f=0,flip=false){ const[a,b,w,h,ax,ay]=s; 
  if(flip){g.save();g.translate(x+1,0);g.scale(-1,1);g.drawImage(im,a+f*w,b,w,h,-ax,y-ay,w,h);g.restore()} else g.drawImage(im,a+f*w,b,w,h,x-ax,y-ay,w,h); }
function render(l,t){
  const B=LV[l],k=B.k,s=cam.z*k, x0=Math.floor((cam.x-vw/2/cam.z-B.x)/k), y0=Math.floor((cam.y-vh/2/cam.z-B.y)/k),
        w=Math.ceil(vw/s)+2,h=Math.ceil(vh/s)+2,g=A.g,e=E.g,lit=mood.g>.01;
  if(A.width<w||A.height<h||A.width>w*1.6+64){A.width=E.width=w+8;A.height=E.height=h+8;L.width=(w>>2)+4;L.height=(h>>2)+4}
  g.imageSmoothingEnabled=e.imageSmoothingEnabled=false; g.setTransform(1,0,0,1,0,0); e.setTransform(1,0,0,1,0,0);
  const at=(g,im)=>g.drawImage(im,-x0,-y0);
  g.globalAlpha=1; at(g,img[B.name]); 
  if(l==0&&mood.s>.01){g.globalAlpha=mood.s*(1-rain*.7);at(g,img['street-shadow']);g.globalAlpha=1}
  if(lit){e.clearRect(0,0,w+8,h+8);at(e,img[B.name+'-glow'])}
  // wet ground mirrors the shopfronts
  if(rain>.01&&l<2) for(let r=l?-1:0;r<(l?2:1);r++){ const gy=(G+r*BY-B.y)/k-y0, len=230/k, st=l?1:3; if(gy>h||gy+len<0)continue;
      for(let j=0;j<len;j+=st){ const y=gy+j; if(y<-st||y>h)continue; const p=j/len, dx=Math.round(Math.sin(j*1.9+(still?0:t)*2.4)*(l?1:1+p*3)), a=rain*(1-p)*(rnd(j+9)<.3?.35:1);
        const sy=Math.round(gy+y0-j*1.05-st), im=img[B.name]; g.globalAlpha=a*.2; g.drawImage(im,x0,sy,w,st,dx,y,w,st); if(lit){e.globalAlpha=a*.42; e.drawImage(img[B.name+'-glow'],x0,sy,w,st,dx,y,w,st)} }
      g.globalAlpha=e.globalAlpha=1; }
  const list=[],see=(x,y,m)=>x>-m&&x<w+m&&y>-8&&y<h+m, put=(n,x,y,f=0,flip=false,o)=>{x=Math.round(x-x0);y=Math.round(y-y0);const S=SP[n];if(S&&see(x,y,S[2]+S[3]))list.push({n,S,x,y,f,flip,o})}, tt=still?0:t;
  if(l==0){
    for(const[n,x,y]of D.props)put(n,x,y); for(const[n,x,y]of D.parked)put(n,x,y,0,false,{car:n,x:0});
    for(const p of walkers){const x=posW(p,tt);if(p.skip&&x>p.skip[0]&&x<p.skip[1])continue; if(p.y<0||p.y>BY)continue; const ph=mod(x*p.d/p.c+p.id*.37,1);
      put('h_'+p.k,x,p.y,Math.floor(ph*8),p.d<0,{man:1,u:p.umb,ph}); if(p.dog!=null)put('dog'+p.dog,x+p.d*40,p.y+2,Math.floor(mod(x*p.d/22,1)*4),p.d<0,{man:1,u:-1,lead:p.d}); }
    for(const p of idle){const q=mod(tt*.45+p.id*.31,1);put('h_'+p.k,p.x,p.y+(p.sit?.4:0),p.sit?(q>.94?12:11):q>.95?10:q>.5?9:8,false,{man:1,u:-1,sit:p.sit})}
    for(let i=0;i<7;i++){const q=rnd(Math.floor(tt*1.6+i*.7)+i*99);put('pigeon',1090+i*47+(i%3)*11,1300+(i*29)%38,q>.55?1:0,i%2>0,{man:1,u:-1})}
    for(const c of cars)if(c.r==0){const x=posC(c,tt);put(c.k+(c.d>0?'R':'L'),x,c.d>0?990:912,0,false,{car:c.k+(c.d>0?'R':'L'),x:x*c.d,d:c.d,run:1})}
  }else if(l==1){
    for(const[x,y]of D.midLamps)put('m_lamp',x,y); for(const[x,y,i]of D.midTrees)put('m_tree'+i,x,y);
    const M=(x,y)=>[(x-B.x)/4,(y-B.y)/4];
    for(const[n,x,y]of D.parked)put('m_'+n,...M(x,y),0,false,{c:1});
    for(const p of walkers){const x=posW(p,tt);if(p.skip&&x>p.skip[0]&&x<p.skip[1])continue;const bx=mod(x+BX,BX);if(bx>W-20)continue;put('p_'+p.k,...M(x,p.y),Math.floor(mod(x*p.d/p.c+p.id*.37,1)*4),p.d<0,{u:p.umb})}
    for(const p of idle)put('p_'+p.k,...M(p.x,p.y),p.sit?5:4,false,{u:-1});
    for(const c of cars)if(Math.abs(c.r)<2)put('m_'+c.k+(c.d>0?'R':'L'),...M(posC(c,tt),(c.d>0?990:912)+c.r*BY),0,false,{c:1,d:c.d,run:1});
  }else{
    const ci={taxi:0,car0:1,car1:2,car2:3,car4:4,car3:1,van:3,bus:5};
    for(const c of cars)put('c'+ci[c.k]+(c.d>0?'R':'L'),(posC(c,tt)-CX0)/16,(c.r+4)*84+(c.d>0?61:54),0,false,{c:1,d:c.d,run:1});
  }
  list.sort((a,b)=>a.y-b.y);
  // light buffer
  const lg=L.g, useL=mood.l>.01||mood.a[0]<254||rain>.01;
  if(useL){ const R=1-rain*.16; lg.setTransform(1,0,0,1,0,0);lg.globalCompositeOperation='source-over';lg.fillStyle=`rgb(${mood.a[0]*R*(1-rain*.08)|0},${mood.a[1]*R|0},${Math.min(255,mood.a[2]*(1-rain*.07))|0})`;lg.fillRect(0,0,L.width,L.height);
    if(mood.l>.01){lg.globalCompositeOperation='lighter';lg.globalAlpha=mood.l;lg.imageSmoothingEnabled=true;lg.drawImage(img[B.name+'-light'],-x0/4,-y0/4);
      const u=[1,.25,.09][l]; for(const i of list)if(i.o&&i.o.run){ const cx=(i.x+i.o.d*(i.S[2]/2+70*u))/4,cy=(i.y-10*u)/4,rx=100*u/4,ry=26*u/4; if(rx<1.2)continue; lg.save();lg.translate(cx,cy);lg.scale(rx,ry);const q=lg.createRadialGradient(-i.o.d*.5,0,0,0,0,1);q.addColorStop(0,'rgba(255,236,180,.85)');q.addColorStop(1,'rgba(255,220,150,0)');lg.fillStyle=q;lg.fillRect(-1,-1,2,2);lg.restore(); }
      lg.globalAlpha=1} }
  // figures: shadow, reflection, then body
  for(const i of list){ const{S,x,y,f,flip,o}=i;
    if(o&&(o.man||o.car)&&l==0){
      if(o.man){ if(mood.s>.05&&!o.sit){g.save();g.globalAlpha=.3*mood.s*(1-rain*.7);g.setTransform(1,0,-.52,-.2,x,y);spr(g,sil,S,0,0,f,flip);g.restore()}
        g.fillStyle='rgba(26,16,56,.28)'; if(!o.sit)g.fillRect(x-8,y-1,17,3); }
      else {g.fillStyle='rgba(26,16,56,.38)';g.fillRect(x-S[4]+5,y-8,S[2]-8,13)}
      if(rain>.01&&!o.sit){g.save();g.globalAlpha=.2*rain;g.setTransform(1,0,0,-.55,x,y+1);spr(g,img.sprites,S,0,0,f,flip);g.restore(); if(lit&&S[6]){e.save();e.globalAlpha=.35*rain;e.setTransform(1,0,0,-.55,x,y+1);spr(e,img['sprites-glow'],S,0,0,f,flip);e.restore()}}
    } else if(l==1){ g.fillStyle='rgba(26,16,56,.3)'; if(i.n[0]=='p')g.fillRect(x-3,y-1,7,2);else if(o&&o.c)g.fillRect(x-S[4]+2,y-3,S[2]-2,4);else if(i.n[2]=='t')g.fillRect(x-8,y-2,26,4) }
    spr(g,img.sprites,S,x,y,f,flip);
    if(lit){e.globalCompositeOperation='destination-out';spr(e,img.sprites,S,x,y,f,flip);e.globalCompositeOperation='source-over';if(S[6])spr(e,img['sprites-glow'],S,x,y,f,flip)}
    if(o&&o.car&&l==0){const V=D.veh[o.car],fr=o.run?mod(Math.floor(o.x/(V.r*1.2566/4)),4):0;for(const wx of V.wheels){const wf=o.d<0?3-fr:fr,q=SP['w'+V.r+'_'+wf];g.drawImage(img.sprites,q[0],q[1],q[2],q[3],x-S[4]+wx-V.r,y-2*V.r,q[2],q[3])}}
    if(o&&o.lead){g.strokeStyle='#5a3038';g.lineWidth=1;g.beginPath();g.moveTo(x+o.lead*4+.5,y-17.5);g.lineTo(x-o.lead*36+.5,y-30.5);g.stroke()}
    if(rain>.5&&o&&o.u>=0){ if(l==0)spr(g,img.sprites,SP['u'+o.u],x+(flip?-7:7),y-34); else if(l==1){g.fillStyle=['#e0584a','#3f7a9c','#e8b838','#5f9a58'][o.u];g.fillRect(x-5,y-20,11,3);g.fillRect(x-3,y-22,7,2)} }
  }
  if(l==0){ // fountain
    g.fillStyle='#e8fbff'; for(let i=0;i<44;i++){const p=mod(tt*.9+i/44*5,1),a=(i*2.4)%6.28,hh=26,x=1210+Math.cos(a)*(8+p*34),y=1112+Math.sin(a)*p*9-Math.sin(p*3.1)*hh+p*44;g.globalAlpha=.85-p*.4;g.fillRect(Math.round(x-x0),Math.round(y-y0),2,p<.5?3:2)} g.globalAlpha=1; }
  if(useL){g.globalCompositeOperation='multiply';g.imageSmoothingEnabled=true;g.drawImage(L,0,0,L.width*4,L.height*4);g.globalCompositeOperation='source-over'}
  if(lit){g.globalAlpha=mood.g;g.drawImage(E,0,0);g.globalAlpha=1}
  if(rain>.01){ const n=w*h/[620,520,700][l]|0,len=[15,7,3][l]; g.fillStyle='#cfe6f4';
    for(let i=0;i<n;i++){const sp=1.1+rnd(i)*.7,p=mod(tt*sp+rnd(i+5e3),1),x=mod(rnd(i+1e4)*(w+60)-x0-p*30,w+60)-30,y=p*(h+40)-20;g.globalAlpha=.34*rain;for(let j=0;j<len;j+=3)g.fillRect(Math.round(x-j/4),Math.round(y+j),1,3);}
    if(l==0)for(let i=0;i<n/2;i++){const c=Math.floor(tt*3+rnd(i)*9),p=mod(tt*3+rnd(i)*9,1),x=rnd(c*31+i)*w,y=rnd(c*17+i*3)*h;if(y+y0<G+6)continue;g.globalAlpha=.5*rain*(1-p);const q=1+Math.floor(p*4);g.fillRect(x-q|0,y|0,2,1);g.fillRect(x+q|0,y|0,2,1);p<.4&&g.fillRect(x|0,y-2|0,1,2)}
    g.globalAlpha=1; }
  out.imageSmoothingEnabled=false; out.drawImage(A,0,0,w,h,Math.round((B.x+x0*k-cam.x)*cam.z+vw/2),Math.round((B.y+y0*k-cam.y)*cam.z+vh/2),w*s,h*s);
}
let last=0,clock=20;
function frame(now){
  const dt=Math.min(.05,(now-last)/1000||0); last=now; clock+=dt; step(dt); draw(); requestAnimationFrame(frame);
}
function step(dt){
  if(fly){ fly.t=Math.min(1,fly.t+dt*1000/fly.ms); const u=fly.t,q=u<.5?4*u*u*u:1-(-2*u+2)**3/2,a=fly.a,b=fly.b; cam.z=a.z*(b.z/a.z)**q; const m=Math.abs(b.z-a.z)<1e-6?q:(1/a.z-1/cam.z)/(1/a.z-1/b.z); cam.x=a.x+(b.x-a.x)*m;cam.y=a.y+(b.y-a.y)*m; bound(cam); if(u>=1){cam={...b};fly=null} }
  else if(!ptr.size){ if(Math.abs(vel.x)+Math.abs(vel.y)>8){cam.x+=vel.x*dt;cam.y+=vel.y*dt;const f=Math.exp(-dt*5);vel.x*=f;vel.y*=f;bound(cam)}
    if(settle>0&&(settle-=dt)<=0){const z=snapZ(cam.z);if(Math.abs(z-cam.z)>1e-4)goto(z,cam.x,cam.y,180)} }
  let kx=0,ky=0; if(keys.has('arrowleft')||keys.has('a'))kx--;if(keys.has('arrowright')||keys.has('d'))kx++;if(keys.has('arrowup')||keys.has('w'))ky--;if(keys.has('arrowdown')||keys.has('s'))ky++;
  if(kx||ky){fly=null;cam.x+=kx*dt*vw*.6/cam.z;cam.y+=ky*dt*vw*.6/cam.z;bound(cam)}
  const M=MOOD[goal],f=still?1:1-Math.exp(-dt*4); for(let i=0;i<3;i++){mood.a[i]+=(M.a[i]-mood.a[i])*f; if(Math.abs(M.a[i]-mood.a[i])<1)mood.a[i]=M.a[i]} for(const k of'lgs'){mood[k]+=(M[k]-mood[k])*f;if(Math.abs(M[k]-mood[k])<.01)mood[k]=M[k]} rain+=(rainGoal-rain)*f; if(Math.abs(rainGoal-rain)<.01)rain=rainGoal;
  const l=level(cam.z); if(l!=cur){prev=cur;cur=l;fade=still?1:0;ui()} fade=Math.min(1,fade+dt*4);
}
function draw(){ out.globalAlpha=1; if(fade<1)render(prev,clock); out.globalAlpha=fade; render(cur,clock); out.globalAlpha=1; }

// ---------- input ----------
const ptr=new Map(),keys=new Set(); let pinch=0,lastMove=0;
const hideHint=()=>{$('#hint').style.opacity=0};
view.addEventListener('pointerdown',e=>{view.setPointerCapture(e.pointerId);ptr.set(e.pointerId,{x:e.clientX*dpr,y:e.clientY*dpr});fly=null;vel={x:0,y:0};pinch=0});
view.addEventListener('pointermove',e=>{const p=ptr.get(e.pointerId);if(!p)return;const x=e.clientX*dpr,y=e.clientY*dpr;
  if(ptr.size==1){const dx=(p.x-x)/cam.z,dy=(p.y-y)/cam.z,dt=Math.max(4,e.timeStamp-lastMove)/1000;cam.x+=dx;cam.y+=dy;if(!still)vel={x:vel.x*.6+dx/dt*.4,y:vel.y*.6+dy/dt*.4};bound(cam)}
  p.x=x;p.y=y;lastMove=e.timeStamp;
  if(ptr.size==2){const[a,b]=[...ptr.values()],d=Math.hypot(a.x-b.x,a.y-b.y),mx=(a.x+b.x)/2,my=(a.y+b.y)/2;if(pinch){cam.x-=(mx-pinch.x)/cam.z;cam.y-=(my-pinch.y)/cam.z;zoomAt(mx,my,cam.z*d/pinch.d)}pinch={d:Math.max(d,1),x:mx,y:my};settle=.25}
  hideHint()});
const up=e=>{ptr.delete(e.pointerId);if(pinch)vel={x:0,y:0};pinch=0;if(e.timeStamp-lastMove>80)vel={x:0,y:0}};
view.addEventListener('pointerup',up);view.addEventListener('pointercancel',up);
view.addEventListener('wheel',e=>{e.preventDefault();fly=null;vel={x:0,y:0};const d=e.deltaY*(e.deltaMode?30:1);zoomAt(e.clientX*dpr,e.clientY*dpr,cam.z*Math.exp(-clamp(d,-120,120)*(e.ctrlKey?.008:.0026)));settle=.25;hideHint()},{passive:false});
view.addEventListener('dblclick',e=>{const x=cam.x+(e.clientX*dpr-vw/2)/cam.z,y=cam.y+(e.clientY*dpr-vh/2)/cam.z,l=level(cam.z);goto(l?T[l-1]:Math.min(zmax,cam.z*2),x,y)});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;const k=e.key.toLowerCase();if(k.startsWith('arrow')||'wasd'.includes(k)){keys.add(k);if(k.startsWith('arrow'))e.preventDefault()}
  if(k=='1')pick(2);if(k=='2')pick(1);if(k=='3')pick(0);if(k=='+'||k=='='){fly=null;zoomAt(vw/2,vh/2,cam.z*1.25);settle=.25}if(k=='-'){fly=null;zoomAt(vw/2,vh/2,cam.z/1.25);settle=.25}});
addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));addEventListener('blur',()=>keys.clear());
function pick(l){ const o={...cam}; if(l<level(cam.z)&&(o.x<0||o.x>W||o.y<0||o.y>BY)){o.x=820;o.y=745} if(l==0&&level(cam.z)>0&&o.y<600)o.y=720; goto(T[l],o.x,o.y,1100); hideHint(); }
function ui(){ document.querySelectorAll('#zoom button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.l==cur)); document.querySelectorAll('#time button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t==goal)); $('#rain').setAttribute('aria-pressed',!!rainGoal); }
$('#zoom').onclick=e=>{const b=e.target.closest('button');if(b)pick(+b.dataset.l)};
$('#time').onclick=e=>{const b=e.target.closest('button');if(b){goal=b.dataset.t;ui()}};
$('#rain').onclick=()=>{rainGoal=rainGoal?0:1;ui()};
addEventListener('resize',()=>{size();bound(cam);settle=.1});

// ---------- start ----------
(async()=>{ let done=0; const tick=()=>{$('#pct').textContent=Math.round(++done/(files.length+1)*100)+'%'};
  try{
    const j=fetch('scene.json').then(r=>{if(!r.ok)throw Error('scene.json');return r.json()}).then(d=>{D=d;SP=d.sprites;tick()});
    await Promise.all([j,...files.map(n=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>{img[n]=i;tick();ok()};i.onerror=()=>no(Error(n));i.src=n+'.webp'}))]);
    sil=cv(img.sprites.width,img.sprites.height);sil.g.drawImage(img.sprites,0,0);sil.g.globalCompositeOperation='source-in';sil.g.fillStyle='#1a1038';sil.g.fillRect(0,0,sil.width,sil.height);
    cast(); size(true); cur=prev=level(cam.z); bound(cam); ui(); $('#load').remove(); setTimeout(hideHint,9000);
    window.artTest={goto:(l,x,y)=>{cam.z=T[l];cam.x=x;cam.y=y;bound(cam);step(0);fade=1},mood:(m,r)=>{goal=m;rainGoal=r;mood=structuredClone(MOOD[m]);rain=r;ui()},draw,info:()=>({T,b1,b2,zmin,cam,cur})};
    if(!window.noLoop)requestAnimationFrame(frame);
  }catch(e){ $('#load').textContent='The artwork did not load. Reload the page to try again.'; console.error(e) }
})();
}

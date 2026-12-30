// Plumtown: sound effects and an original tune, played live on simple square and triangle voices.
'use strict';
const Sound=(()=>{ let ac,master,mus,on={fx:true,music:false},timer,step=0,next=0;
const start=()=>{if(!ac){const C=window.AudioContext||window.webkitAudioContext;if(!C)return false;ac=new C();master=ac.createGain();master.gain.value=.5;master.connect(ac.destination);mus=ac.createGain();mus.gain.value=.16;mus.connect(master)}if(ac.state=='suspended')ac.resume().catch(()=>{});return true};
function tone(f,t,d,type='square',v=.12,to=master,slide){const o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.setValueAtTime(f,t);if(slide)o.frequency.exponentialRampToValueAtTime(slide,t+d);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.008);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g);g.connect(to);o.start(t);o.stop(t+d+.02)}
const hz=n=>440*2**((n-69)/12);
const FX={place:t=>{tone(330,t,.07);tone(494,t+.05,.09)},road:t=>tone(180,t,.08,'square',.12,master,120),clear:t=>tone(160,t,.2,'sawtooth',.12,master,50),no:t=>{tone(170,t,.1);tone(140,t+.09,.14)},tap:t=>tone(620,t,.04,'square',.06),good:t=>[60,64,67,72].forEach((n,i)=>tone(hz(n+12),t+i*.08,.16,'square',.09)),bad:t=>[62,58,55].forEach((n,i)=>tone(hz(n),t+i*.12,.2,'square',.1)),fire:t=>{for(let i=0;i<3;i++){tone(660,t+i*.36,.17,'square',.1);tone(520,t+i*.36+.18,.17,'square',.1)}}};
// a slow stroll in G: four bars that answer four bars, 6 beats each
const CH=[[43,59,62,66],[40,55,59,62],[48,60,64,67],[50,57,60,66],[43,59,62,67],[47,57,62,66],[45,57,60,64],[50,60,62,66]];
const ME=[[74,0,71,0,69,71],[67,0,0,64,67,0],[72,0,76,74,0,72],[69,0,0,0,66,69],[71,0,74,0,79,78],[74,0,0,71,69,0],[72,0,71,69,0,64],[66,0,69,0,0,0]];
function music(){ if(!on.music||!ac)return; while(next<ac.currentTime+.35){const bar=Math.floor(step/6)%16,b=step%6,c=CH[bar%8],m=ME[bar%8][b],B=.29; if(b%3==0)tone(hz(c[0]-(b?5:0)),next,B*2.6,'triangle',.7,mus); tone(hz(c[1+b%3]),next,B*.9,'square',.11,mus); if(m&&bar!=14)tone(hz(m+(bar>7&&bar%2?12:0)),next,B*1.7,'square',.2,mus); step++;next+=B}}
return{fx(n){if(on.fx&&start())FX[n](ac.currentTime+.01)},setMusic(v){on.music=v;clearInterval(timer);if(v&&start()){next=ac.currentTime+.1;timer=setInterval(music,120)}},setFx(v){on.fx=v},pause(p){if(ac)p?ac.suspend():ac.resume()},on}; })();

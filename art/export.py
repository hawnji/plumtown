"""Paint everything once at street size, then make the neighborhood (1/4) and city (1/16) versions, and pack three atlases."""
import json,sys,os,time
from lib import *
import tiles,street,props,people,transport
from midtest import shrink
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); t0=time.time()
V=tiles.allveh(); V.update(transport.vehicles()); C=street.build(); A={}   # name -> dict(i,e,ax,ay,fw,l)
def add(n,i,ax=0,ay=0,e=None,fw=0,l=None,g=0): A[n]=dict(i=i,e=e if e is not None and e.getbbox() else None,ax=ax,ay=ay,fw=fw,l=l or [],g=g)
for n,d in C.items(): add(n,d['i'],d['ax'],d['ay'],d['e'],l=[[round(v[0]-street.OX),round(v[1]-street.G),v[2],v[3],v[4],v[5]] for v in d['l']],g=1)
for m in range(16): add('road%d'%m,tiles.road(m).i,g=2); add('water%d'%m,tiles.water(m).i,g=2)
for c in('nw','ne','sw','se'): add('wc_'+c,tiles.water(0,c).i,g=2)
for m in range(16):
    for k,n in((2,'ave'),(3,'hwy')): add(n+str(m),transport.wide(m,k).i,g=2)
    if m: add('trk%d'%m,transport.track(m).i,g=2)
for m in(5,10): add('trkx%d'%m,transport.track(m,True).i,g=2)
add('rbt',transport.island().i,g=2); add('bay0',transport.bay(0).i,g=2); add('bay1',transport.bay(1).i,g=2)
s_,e_=transport.signal(); add('sig',s_.i,20,146,e_.i,fw=40); s_,e_=transport.gate(); add('gate',s_.i,12,116,e_.i); s_,e_=transport.shelter(); add('shelter',s_.i,85,112,e_.i); add('flag',transport.flag().i,20,126)
gr=tiles.sheet_grass_.i
for i in range(9): add('grass%d'%i,gr.crop((i%3*256,i//3*256,i%3*256+256,i//3*256+256)),g=2)
for k in 'ci': add('lot_'+k,tiles.lot(k).i,g=2)
for k in('garden','play','plaza'): add('park_'+k,tiles.park(k).i,g=2)
for i,a in enumerate((('tree0','#5a9a4c',1),('tree1','#6fa848',2,.94),('tree2','#d8783c',3,.9,['#f0b050']),('tree3','#d87a9a',4,.88,['#ffd8e4','#fff']),('tree4','#4a8650',6,.8))): props.tree(*a)
for n in('tree0','tree1','tree2','tree3','tree4','lamp','bench','hydrant','mail','bin','planter','cafe','bikes','kiosk','crates'):
    p=props.SP[n]; b=p['i'].getbbox(); add(n,p['i'].crop(b),p['ax']-b[0],p['ay']-b[1],p['e'].crop(b) if p['e'] else None)
for k,c in(('r','#4f9a50'),('c','#3f7fb0'),('i','#d8a030')): add('sign_'+k,tiles.sign(c,k).i,35,82)
add('pole',tiles.pole().i,40,187); add('railH',tiles.rail(0).i,0,0); add('railV',tiles.rail(1).i,0,0)
fr=[tiles.fire(i) for i in range(4)]; s=S(110*4,130); [s.a(f,i*110,0) for i,f in enumerate(fr)]; add('fire_fx',s.i,55,126,s.i,fw=110)
for i in range(3): m=tiles.smoke(i); add('smoke%d'%i,m.i,m.w//2,m.h//2)
s=S(240*6,240)
for k in range(6): b=street.blades(k).i.resize((240,240),Image.LANCZOS); b=np.array(b); b[...,3]=np.where(b[...,3]>110,255,0); s.a(Image.fromarray(b),k*240,0)
add('blades',s.i,120,120,fw=240)
m=street.plane(); add('plane',m.i,165,118); s=S(260,16); s.e(0,0,260,16,(20,14,40,90)); add('shade',s.i,130,8); m=street.closed_overlay(); add('closed',m.i,0,110); m=street.tent(); add('tent',m.i,46,60)
for n,(i,e,ax,ay) in V.items(): add('v_'+n,i,ax,ay,e)
for k in people.OUT: add('h_'+k,people.sheet(k).i,people.FX,people.FY,fw=people.CW)
for i,(a,b) in enumerate((('#d8a868','#f8ecd4'),('#5a4a50','#d8b89a'))): add('dog%d'%i,people.dog(a,b).i,24,32,fw=48)
def small(d,k):
    "same sprite for a farther zoom level: reduce around the anchor so every level lines up"
    im=d['i']; fw=d['fw'] or im.width; n=im.width//fw; ax,ay=d['ax'],d['ay']; L=-(-ax//k); Rr=-(-(fw-ax)//k); U=-(-ay//k); Dn=max(0,-(-(im.height-ay)//k)); w,h=L+Rr,U+Dn
    if d['g']==2 or w<1: L=U=0; w,h=im.width//k,im.height//k; 
    out,eo=Image.new('RGBA',(w*n,h)),None
    if d['e'] is not None: eo=Image.new('RGBA',(w*n,h))
    for f in range(n):
        for src,dst in((im,out),(d['e'],eo)):
            if src is None: continue
            c=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); c.paste(src.crop((f*fw,0,f*fw+fw,im.height)),(L*k-ax if not d['g']==2 else 0,U*k-ay if not d['g']==2 else 0)); dst.paste(shrink(c,k,.6 if k==4 else .8),(f*w,0))
    return dict(i=out,e=eo if eo and eo.getbbox() else None,ax=L,ay=U,fw=w if d['fw'] else 0,l=d['l'],g=d['g'])
def pack(D,name,W):
    x=y=rh=0; pos={}; ex=ey=eh=0; ep={}
    for n in sorted(D,key=lambda n:(-D[n]['i'].height,n)):
        w,h=D[n]['i'].size
        if x+w>W: x=0;y+=rh+1;rh=0
        pos[n]=(x,y); x+=w+1; rh=max(rh,h)
        if D[n]['e'] is not None:
            b=D[n]['e'].getbbox(); w,h=b[2]-b[0],b[3]-b[1]
            if D[n]['fw']: b=(0,0)+D[n]['e'].size; w,h=b[2],b[3]
            if ex+w>W//2: ex=0;ey+=eh+1;eh=0
            ep[n]=(ex,ey,b); ex+=w+1; eh=max(eh,h)
    I,E=Image.new('RGBA',(W,y+rh)),Image.new('RGBA',(W//2,max(1,ey+eh))); J={}
    for n,d in D.items():
        I.paste(d['i'],pos[n]); r=[*pos[n],d['fw'] or d['i'].width,d['i'].height,d['ax'],d['ay']]
        if n in ep: X,Y,b=ep[n]; E.paste(d['e'].crop(b),(X,Y)); r+=[X,Y,(d['fw'] or b[2]-b[0]),b[3]-b[1],b[0],b[1]]
        J[n]=r
    a=np.array(I); a[a[...,3]==0]=0; I=Image.fromarray(a)
    I.save(f'{OUT}/{name}.webp',lossless=True,quality=80,method=4); E.save(f'{OUT}/{name}-glow.webp',lossless=True,quality=80,method=4); print(name,I.size,E.size,os.path.getsize(f'{OUT}/{name}.webp')//1024,os.path.getsize(f'{OUT}/{name}-glow.webp')//1024,round(time.time()-t0,1)); return J
meta={}
B0={n:d for n,d in A.items() if d['g']}; B1={n:d for n,d in A.items() if not d['g']}
LARGE=[n for n in B0 if n[:2] in('r5','c5','i4') or n in('hospital','highschool','stadium','airport')]
NEW=[n for n in B0 if n[:3] in('ave','hwy','trk','rbt','bay') or n in('busdepot','station','metro','ferry','railyard')]
meta['streetMove']=pack({n:B0.pop(n) for n in NEW},'street-move',4096)
meta['streetBig']=pack({n:B0.pop(n) for n in LARGE},'street-large',4096); meta['street']=pack(B0,'street-buildings',4096); meta['streetFx']=pack(B1,'street-figures',3600)
meta['mid']=pack({n:small(d,4) for n,d in A.items()},'mid',2048)
meta['city']=pack({n:small(d,16) for n,d in A.items() if n[:2]!='h_' and n[:3]!='dog'},'city',512)
meta['lights']={n:d['l'] for n,d in A.items() if d['l']}; meta['people']=list(people.OUT)
open(OUT+'/art.json','w').write(json.dumps(meta,separators=(',',':')))

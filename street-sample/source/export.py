import json, scene, bld, people, props, mid, city
from lib import *
pp=scene.build(); O='../viewer/'
def save(i,n): i.save(O+n+'.webp',lossless=True,quality=100,method=5,exact=False)
save(scene.B.i.convert('RGB'),'street'); save(scene.E.i,'street-glow'); save(scene.SH.i,'street-shadow'); save(scene.lightmap(bld.LIGHTS,2400,1344,1),'street-light')
m,e,ML,LP,T=mid.mid(); save(m.i.convert('RGB'),'mid'); save(e.i,'mid-glow'); save(scene.lightmap(ML,m.w,m.h,1),'mid-light')
c,ce,CL=city.city(); save(c.i.convert('RGB'),'city'); save(ce.i,'city-glow'); save(scene.lightmap(CL,c.w,c.h,1),'city-light')
S_={}
for n,p in props.SP.items(): S_[n]=(p['i'],p['e'],p['ax'],p['ay'],0)
for k,s in pp.items(): S_['h_'+k]=(s.i,None,people.FX,people.FY,people.CW)
for i,q in enumerate(('#e0584a','#3f7a9c','#e8b838','#5f9a58')): S_['u%d'%i]=(people.umb(q).i,None,31,48,0)
for i,(a,b) in enumerate((('#d8a868','#f8ecd4'),('#5a4a50','#d8b89a'))): S_['dog%d'%i]=(people.dog(a,b).i,None,24,32,48)
S_['pigeon']=(people.pigeon().i,None,9,14,20)
for n,(s,e_,ax,ay) in {**mid.sprites(),**city.ccars()}.items(): S_[n]=(s.i,e_.i if e_ else None,ax,ay,12 if n[:2]=='p_' else 0)
W=2048; x=y=rh=0; pos={}
for n in sorted(S_,key=lambda n:-S_[n][0].height):
    w,h=S_[n][0].size
    if x+w>W: x=0;y+=rh+1;rh=0
    pos[n]=(x,y); x+=w+1; rh=max(rh,h)
A=S(W,y+rh); G=S(W,y+rh); J={}
for n,(i,e_,ax,ay,fw) in S_.items():
    A.i.paste(i,pos[n]); e_ and G.i.paste(e_,pos[n]); has=bool(e_ and e_.getbbox()); J[n]=[*pos[n],fw or i.width,i.height,ax,ay,int(has and (n[-1]!='P' or n=='taxiP'))]
save(A.i,'sprites'); save(G.i,'sprites-glow')
D=dict(sprites=J,veh=props.VEH,props=scene.P,parked=[[n+'P',x,y] for n,x,y in scene.PARK],midLamps=LP,midTrees=[[x,y,['#5a9a4c','#6fa848','#d8783c','#d87a9a'].index(c)] for x,y,c in T],outfits=list(pp))
open(O+'scene.json','w').write(json.dumps(D,separators=(',',':'),default=int))
print(A.i.size)

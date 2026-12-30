"""Street-level buildings for the game. One map tile is 256 street pixels. Each builder paints on the shared
canvas with its front wall standing on y=G and its left edge at x=OX; take() cuts the finished sprite out."""
from bld import *
import bld, row
from row import goods_bakery, goods_books, goods_noodle, goods_market, goods_clinic
from ground import bush
import props
T=256; OX=90
def clear():
    for L in(B,E): L.i=Image.new('RGBA',(W,H),(0,0,0,0)); L.d=ImageDraw.Draw(L.i); L.d.fontmode='1'
    LIGHTS.clear()
def take():
    b=B.i.getbbox(); return dict(i=B.i.crop(b),e=E.i.crop(b) if E.i.crop(b).getbbox() else None,ax=OX-b[0],ay=G-b[1])
def goods_flowers(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#f0dfe0'); R=rng('fl')
    for sy in(18,44):
        I.r(0,sy+20,w,3,'#b8809a')
        for x in range(4,w-12,15):
            c=R.choice(['#f0607a','#f7c548','#b070d0','#fff','#f08a3c']); I.p([(x+1,sy+9),(x+12,sy+9),(x+10,sy+20),(x+3,sy+20)],'#8fb0b8')
            for _ in range(9): I.r(x+R.randint(0,10),sy+R.randint(-5,7),3,3,R.choice([c,c,'#4f8f48']))
    bulb(I,w//2,2)
def goods_barber(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#d8e4e8'); [I.r(x,h-14+((x//8)%2)*7,8,7,'#4a5464') for x in range(0,w,8)]
    for x in range(8,w-24,34): I.r(x,8,22,24,'#8a5a3c'); I.r(x+2,10,18,20,'#b8dce4'); I.l((x+4,28,x+14,12),'#f0fcff',2); I.r(x+4,h-30,16,8,'#c83a3a'); I.r(x+3,h-42,5,20,'#a82a30'); I.r(x+10,h-22,4,10,'#c4ccd4'); I.r(x+5,h-12,14,3,'#8a94a0')
def goods_cafe(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#7a5440'); I.r(0,0,w,20,'#8f6448')
    for x in range(12,w,26): bulb(I,x,5)
    for x in range(6,w-24,32): I.e(x+3,h-46,16,17,['#f0c39c','#b97a50','#7a4a34'][x%3]); I.e(x+2,h-49,18,10,'#3a2430'); I.e(x,h-32,23,22,['#4fa098','#d8584a','#e8b84a'][x%3]); I.r(x+18,h-22,10,2,'#e8c890'); I.r(x+20,h-28,6,6,'#fff8ec')
    I.r(0,h-14,w,14,'#a8683f'); I.r(0,h-14,w,2,'#e0a860')
def goods_toys(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#f4d878'); R=rng('toy')
    for sy in(24,54):
        I.r(0,sy+12,w,3,'#c8683c')
        for x in range(4,w-14,17):
            k=R.randint(0,3); c=R.choice(['#d8483f','#3f7a9c','#5f9a50','#b070d0'])
            if k==0: I.e(x+2,sy-1,12,12,'#a8683f'); I.e(x,sy-3,6,6,'#a8683f'); I.e(x+10,sy-3,6,6,'#a8683f'); I.r(x+5,sy+3,2,2,'#2a1830'); I.r(x+9,sy+3,2,2,'#2a1830')
            elif k==1: I.e(x+1,sy-1,13,13,c); I.r(x+1,sy+4,13,3,'#fff4d8')
            elif k==2: I.r(x+1,sy+2,8,9,c); I.r(x+5,sy-6,8,8,mix(c,'#fff',.4))
            else: I.p([(x,sy+11),(x+7,sy-6),(x+14,sy+11)],c); I.r(x+6,sy-8,3,4,'#f0c860')
def shell(x,w,top,mat,wall,trim,roofc,seed,rd=74,corn=22,quoin=False,dent=True):
    roof(x,top-rd,w,rd,roofc,trim,seed)
    if mat=='brick': B.a(brick(w,G-top,wall,seed,var=.1),x,top)
    elif mat=='clap':
        q=ramp(wall); B.r(x,top,w,G-top,q[3]); [(B.r(x,y,w,1,q[4]),B.r(x,y+5,w,2,q[2])) for y in range(top,G,8)]
    elif mat=='panel':
        q=ramp(wall); B.r(x,top,w,G-top,q[3]); [B.r(x,y,w,1,q[2]) for y in range(top,G,18)]; [B.r(xx,top,1,G-top,q[2]) for xx in range(x,x+w,36)]
    else: q=ramp(wall); B.a(noise(w,G-top,[q[3],q[3],mix(q[3],q[4],.3),mix(q[3],q[2],.35)],seed),x,top)
    dark(x+w-3,top,3,G-top,.3); cornice(x+4 if corn else x,top-6,w-8,corn,trim,dent) if corn else None
    if quoin: quoins(x,top+20,w,G-top-20,trim)
def roofbits(x,y,w,bits,seed):
    "bits: string of a=air unit v=vent t=tank g=garden s=skylight p=solar"
    n=len(bits); step=(w-24)/max(1,n)
    for i,k in enumerate(bits):
        X=int(x+14+i*step)
        if k=='a': ac(X,y+16)
        if k=='v': vent(X+8,y+30); vent(X+28,y+24)
        if k=='t': tank(X,y-20)
        if k=='g': B.r(X,y+28,58,30,'#a8764c'); [B.r(X,yy,58,1,'#7a4f38') for yy in range(y+28,y+58,6)]; flowerbox(X+4,y+40,48,seed)
        if k=='s': B.p([(X,y+18),(X+54,y+18),(X+54,y+52),(X,y+52)],'#6a90a0'); [B.r(X+j*18,y+18,2,34,'#e4ece8') for j in range(4)]; B.o(X-1,y+17,57,36,'#e4ece8')
        if k=='p': [ (B.r(X+j*28-1,y+19,26,34,'#e8f0f0'),B.r(X+j*28,y+20,24,32,'#28487a'),[B.r(X+j*28+m*8,y+20,1,32,'#5a80b0') for m in range(3)],B.r(X+j*28,y+36,24,1,'#5a80b0')) for j in(0,1)]
def upper(x,w,y0,fl,fh,n,ws,hs,style,frame,seed,lintel=None,shut=None,boxes=0,skip=()):
    for f in range(fl):
        for i in range(n):
            if i in skip: continue
            xx=int(x+w*(i+.5)/n-ws/2); y=y0+f*fh; window(xx,y,ws,hs,(seed,f,i),frame=frame,style=style,lintel=lintel,box=boxes and (f*3+i)%boxes==1)
            if shut:
                for s_ in(-13,ws+5): q=ramp(shut); X=xx+s_; B.r(X,y-4,9,hs+9,q[0]); B.r(X+1,y-3,7,hs+7,q[3]); [B.r(X+1,yy,7,1,q[1]) for yy in range(y,y+hs+2,3)]
SHOPS={ # name: sign font,size,sign colour,text colour,goods,awning,wall,trim,mat,door
 'bakery':('Marigold Bakery','script',23,'#7a2f3c','#ffe2a0',goods_bakery,('#f6ead0','#e8925a'),'#d99a5a','#f0e2c4','brick','#c8683c'),
 'books':('JUNIPER BOOKS','fat',22,'#1f4a58','#ffe6a8',goods_books,None,'#2f6f78','#f0dca8','clap','#d8503c'),
 'noodles':('NIGHT OWL NOODLES','bungee',16,'#c8382f','#fff0c8',goods_noodle,None,'#5a5470','#8a7a98','brick','#a85a34'),
 'market':('PLUM ST. MARKET','anton',23,'#2f7a58','#fff2c8',goods_market,('#3f9a68','#f8f0d8'),'#e6d6b0','#e4ddc8','stucco','#2f7a58'),
 'flowers':('Wild Fern Flowers','script',21,'#4f7a58','#fff4d8',goods_flowers,('#e0607a','#f8f0e4'),'#c8d0b0','#f4ecdc','clap','#e0607a'),
 'barber':('CLIP & CO. BARBER','right',19,'#28507a','#fff4d8',goods_barber,None,'#b2503f','#efe2c6','brick','#28507a'),
 'cafe':('Copper Kettle','script',24,'#5a3a30','#ffd8a0',goods_cafe,('#c8683c','#f6ead0'),'#c98a55','#efe2c6','brick','#3f7a6a'),
 'toys':('TINKER TOYS','bungee',20,'#e8b030','#7a2430',goods_toys,('#d8503c','#fff0c0'),'#7a86a0','#f4ecdc','brick','#d8503c')}
def ground_shop(x,w,key,seed):
    txt,f,sz,sc,tc,goods,aw,wall,trim,mat,door=SHOPS[key]; sy=G-140; signband(x+6,sy,w-12,32,sc,txt,f,sz,tc)
    q=ramp(sc if key!='toys' else '#c8683c'); B.r(x,sy+37,w,G-sy-37,q[1]); B.r(x+2,sy+37,w-4,G-sy-37,q[2]); B.r(x,G-18,w,18,q[1]); B.r(x,G-18,w,1,q[4])
    right=key in('books','noodles','barber'); dx=x+w-62 if right else x+w//2-22
    if right: shopwin(x+16,sy+48,w-96,68,trim,goods,seed,3)
    else: shopwin(x+16,sy+48,w//2-50,66,trim,goods,seed,2); shopwin(x+w//2+34,sy+48,w//2-50,66,trim,goods,seed+1,2)
    shop_door(dx,sy+46,42,G-sy-46,door,seed)
    if aw: awning(x+8,sy+35,w-16,24,*aw)
    else: lampwall(dx-14,sy+46)
    if key=='barber':
        for L in(B,E): L.r(x+5,sy+48,8,40,'#fff'); [L.p([(x+5,y),(x+13,y-5),(x+13,y),(x+5,y+5)],c) for y,c in zip(range(sy+52,sy+88,7),['#d8382f','#28507a']*3)]
def shop1(key,seed,bits='av',fl=1):
    x,w=OX,T-8; x+=4; txt,f,sz,sc,tc,goods,aw,wall,trim,mat,door=SHOPS[key]; top=G-140-fl*84-30; shell(x,w,top,mat,wall,trim,'#8c8890',seed); roofbits(x,top-74,w,bits,seed)
    style={'books':'grid','noodles':'grid','toys':'case'}.get(key,'sash'); upper(x,w,top+38,fl,84,3,38,48,style,trim if mat!='clap' else '#f6eedc',seed,lintel=trim if mat=='brick' and key!='noodles' else None,shut={'bakery':'#4f7f74','flowers':'#5a8a68'}.get(key),boxes=2 if key in('flowers','cafe','bakery') else 0); ground_shop(x,w,key,seed)
def cottage(wall,rf,door,seed,mat='clap'):
    x=OX; q=ramp(wall); r=ramp(rf); hx0,hw=x+26,190; b=G-34; t=b-98; R=rng('cot',seed)
    # yard
    grassy(x,G-118,T,118,seed)
    bush(B,x+206,b-66,52,58,'#5a9a4c',seed)
    dark(hx0+hw,t+14,20,b-t-8,.26)
    B.r(hx0,t,hw,b-t,q[3]); 
    if mat=='clap': [(B.r(hx0,y,hw,1,q[4]),B.r(hx0,y+5,hw,2,q[2])) for y in range(t,b,8)]
    else: B.a(brick(hw,b-t,wall,seed),hx0,t)
    B.r(hx0+hw-3,t,3,b-t,q[2]); B.r(hx0,b-8,hw,8,'#8a8078'); B.r(hx0,b-8,hw,1,'#c8bcb0')
    # roof, chimney
    B.a(brick(24,50,'#a34a3c',seed),hx0+136,t-108); B.r(hx0+132,t-112,32,7,'#d8c0a0'); B.r(hx0+132,t-106,32,1,'#6a4a40')
    B.p([(hx0-14,t+8),(hx0+10,t-82),(hx0+hw-10,t-82),(hx0+hw+14,t+8)],r[0]); B.p([(hx0-12,t+6),(hx0+11,t-80),(hx0+hw-11,t-80),(hx0+hw+12,t+6)],r[3])
    for j,y in enumerate(range(t-74,t+6,9)):
        k=(t+6-y)/86*23; a,z=int(hx0-12+k),int(hx0+hw+12-k); B.r(a,y,z-a,2,r[2]); [B.r(xx,y-7,1,7,r[2]) for xx in range(a+(j%2)*7+4,z,14)]; [B.r(R.randint(a,z-12),y-6,11,4,r[4]) for _ in range(4)]
    B.r(hx0+11,t-80,hw-22,3,r[5]); B.r(hx0-12,t+4,hw+24,5,'#f6eedc'); B.r(hx0-12,t+9,hw+24,1,r[0]); dark(hx0,t+10,hw,8,.35)
    # dormer
    d=hx0+44; B.r(d,t-46,42,34,q[3]); B.p([(d-7,t-44),(d+21,t-68),(d+49,t-44)],r[1]); B.p([(d-3,t-46),(d+21,t-66),(d+45,t-46)],r[4]); window(d+10,t-38,22,20,(seed,'d'),frame='#f6eedc',sill=False)
    window(hx0+18,t+28,40,40,(seed,0),frame='#f6eedc',box=True); window(hx0+136,t+28,36,40,(seed,1),frame='#f6eedc',box=seed%2==0)
    # porch & door
    dx=hx0+80; D=ramp(door); B.p([(dx-12,t+22),(dx+18,t+2),(dx+48,t+22)],r[2]); B.r(dx-12,t+21,60,4,'#f6eedc'); [B.r(dx+k,t+25,4,b-t-25,'#f0e8d4') for k in(-9,41)]
    B.r(dx,t+30,36,b-t-30,D[0]); B.r(dx+2,t+32,32,b-t-32,D[3]); B.r(dx+2,t+32,32,1,D[5]); I=S(24,18); I.r(0,0,24,18,'#f4c878'); put_glass(dx+6,t+37,I,True,seed); B.o(dx+6,t+60,24,20,D[1]); B.r(dx+28,t+62,3,4,'#f0c860'); B.r(dx-6,b-4,48,8,'#c8bcb0'); B.r(dx-6,b-4,48,1,'#f0e8dc'); 
    B.a(noise(34,34,['#d8ccb8','#cfc2ac','#e0d4c0'],seed),dx+1,b+2); lit(dx+18,b,70,50,'#ffc070',.6); lampwall(dx+42,t+34)
    for xx in(hx0+4,hx0+56,hx0+134): bush(B,xx,b-16,40,20,'#4f8f4c',seed+xx,['#f0a0c0','#fff'] if xx%2==0 else None)
    # picket fence
    for xx in range(x,x+T-6,10):
        if dx-10<xx<dx+36: continue
        B.r(xx,G-22,7,20,'#b8b0a4'); B.r(xx,G-23,6,20,'#fbf6ea'); B.p([(xx,G-23),(xx+3,G-27),(xx+5,G-23)],'#fbf6ea'); 
    for a,z in((x,dx-8),(dx+38,x+T-4)): B.r(a,G-16,z-a,3,'#fff'); B.r(a,G-13,z-a,1,'#a8a098')
    m=B.i.getpixel
    B.r(dx-9,G-32,3,30,'#5a4a50'); B.r(dx-16,G-34,14,9,'#c8503f'); B.r(dx-16,G-34,14,2,'#f08a70')
def grassy(x,y,w,h,seed):
    B.a(noise(w,h,['#6aa656','#6aa656','#6fab59','#66a154'],seed),x,y); R=rng('gy',seed)
    from ground import tuft
    [tuft(x+R.randint(2,w-10),y+R.randint(8,h-2),R) for _ in range(w*h//420)]
def rowhouses(cols,seed):
    for k,(wall,door,trim) in enumerate(cols):
        x,w=OX+4+k*124,124; fl=2+(k+seed)%2; top=G-116-fl*80-20; shell(x,w,top,'brick',wall,trim,'#8a8690',seed+k,rd=64); roofbits(x,top-64,w,'v' if k else 'g',seed)
        upper(x,w,top+34,fl,80,2,34,48,'sash','#f4ecdc',(seed,k),lintel=trim,boxes=3)
        y=G-104; q=ramp(trim); B.r(x,y-8,w,6,q[3]); B.r(x,y-8,w,1,q[5]); B.r(x,y-2,w,1,q[1]); window(x+14,y+18,38,46,(seed,k,'g'),lintel=trim,on=True)
        dx=x+76; D=ramp(door); B.r(dx-8,y+4,48,G-y-4,q[1]); B.r(dx-6,y+6,44,G-y-6,q[4]); B.r(dx,y+16,32,G-y-16,D[0]); I=S(28,10); I.r(0,0,28,10,'#f4c878'); put_glass(dx+2,y+18,I,True); B.r(dx+2,y+30,28,G-y-44,D[3]); B.o(dx+6,y+34,20,20,D[1]); B.o(dx+6,y+58,20,14,D[1]); B.r(dx+25,y+54,3,3,'#f0c860')
        for j in range(3): B.r(dx-6-j*3,G-14+j*5,44+j*6,5,'#cfc2b4'); B.r(dx-6-j*3,G-14+j*5,44+j*6,1,'#f0e8dc')
        lampwall(dx-18,y+22); [B.r(x+8+i*5,G-22,1,22,'#2c2a3a') for i in range(11)]; B.r(x+6,G-23,58,2,'#2c2a3a'); lit(dx+16,G,60,34,'#ffc070',.6); pipe(x+w-6,top+20,G-top-20)
def flats(wall,trim,seed,fl=4,esc=True,mat='brick',base='#c4a888',no='41',bits='gta',balc=False):
    x,w=OX+2,T-4; top=G-124-fl*76-14; shell(x,w,top,mat,wall,trim,'#8a8078',seed,quoin=mat=='brick'); roofbits(x,top-74,w,bits,seed)
    upper(x,w,top+34,fl,76,4,34,46,'sash' if not balc else 'case',"#f4ecdc",seed,lintel=trim if mat=='brick' else None,boxes=4)
    if balc:
        for f in range(fl):
            y=top+34+f*76+36
            for i in(0,2): X=int(x+w*(i+.5)/4-28); dark(X+3,y+18,120,8,.3); B.r(X,y,118,18,'#e8ecec'); B.r(X,y,118,2,'#fff'); [B.r(X+j,y+4,1,12,'#9ab0b8') for j in range(4,118,6)]; B.r(X,y+17,118,2,'#7a8a94'); flowerbox(X+60,y-6,40,(seed,f,i))
        E.d.rectangle((0,0,1,1),fill=(0,0,0,0))
    if esc: escape(x+int(w*.25)+4,top+34,fl,76,int(w*.5)-10)
    y=G-116; q=ramp(trim); B.r(x,y-6,w,8,q[3]); B.r(x,y-6,w,2,q[5]); B.r(x,y+2,w,1,q[1]); B.a(brick(w,G-y-3,base,seed+9,24,14,mortar='#8a6a60'),x,y+3)
    window(x+22,y+24,46,52,(seed,'a'),lintel=trim,on=True); window(x+w-68,y+24,46,52,(seed,'b'),lintel=trim,box=True)
    dx=x+w//2-24; B.r(dx-14,y+6,76,G-y-6,q[1]); B.r(dx-12,y+8,72,G-y-8,q[4]); B.r(dx-12,y+8,72,2,q[5]); B.r(dx,y+20,48,G-y-20,q[0]); D=ramp('#2f6a5a' if seed%2 else '#8a2430'); I=S(44,12); I.r(0,0,46,14,'#f4c878'); put_glass(dx+2,y+22,I,True); B.r(dx+2,y+36,44,G-y-40,D[3])
    for i in(0,23): B.o(dx+5+i,y+40,16,24,D[1]); B.r(dx+6+i,y+41,14,22,D[4]); B.r(dx+7+i,y+42,13,21,D[3])
    B.r(dx+23,y+36,2,G-y-40,D[0]); B.r(dx+19,y+66,3,4,'#f0c860'); B.r(dx+26,y+66,3,4,'#f0c860'); B.t(dx+24,y+15,no,'slab',11,'#5a3a30'); lampwall(dx-24,y+24); lampwall(dx+70,y+24); lit(dx+24,G+4,110,44,'#ffc070',.8)
@over
def escape(X,y0,fl,fh,WW):
    m='#2c2a3a'; hi='#6a6a80'
    for f in range(fl):
        y=y0+f*fh+54; dark(X+6,y+4,WW,10,.3); B.r(X,y,WW,3,m); B.r(X,y,WW,1,hi); [B.r(X+i,y-20,1,20,m) for i in range(0,WW,6)]; B.r(X,y-21,WW,2,m); B.r(X,y-21,WW,1,hi)
        if f<fl-1: B.l((X+24,y+2,X+84,y+fh-18),m,2); B.l((X+38,y+2,X+98,y+fh-18),m,2); [B.l((X+26+i*5,y+4+i*5,X+38+i*5,y+4+i*5),m) for i in range(12)]
def tower(wall,glass,trim,seed,fl,kind='glass',crown='flat',name=None,rnd=1,x=None,w=None,n=None):
    x,w=OX+6 if x is None else x,w or T-12; N=n; gh=112; fh=46; top=G-gh-fl*fh-16; R=rng('tw',seed); q=ramp(wall); shell(x,w,top,'panel',wall,trim,'#7a7884',seed,rd=66,corn=16,dent=False)
    if crown=='step': 
        hh=54; X,ww=x+50,w-100; B.r(X,top-66-hh+30,ww,hh,q[2]); B.r(X,top-66-hh+30,ww,2,q[5]); [B.r(X+6+i*18,top-66-hh+38,12,34,'#3f5f78') for i in range(ww//18)]; [E.r(X+6+i*18,top-66-hh+38,12,34,'#ffd890') for i in range(ww//18)]; B.r(X-3,top-66-hh+24,ww+6,8,ramp(trim)[4]); B.r(X+ww//2-2,top-66-hh-50,4,76,'#5a5868'); B.r(X+ww//2-2,top-66-hh-50,1,76,'#c0c4d0')
        for L in(B,E): L.r(X+ww//2-3,top-66-hh-54,6,6,'#ff5a4a')
        lit(X+ww//2,top-66-hh-50,40,40,'#ff5040',.6)
    elif crown=='flat': roofbits(x,top-66,w,('asv' if seed%2 else 'gap')*(2 if w>400 else 1),seed)
    G_=ramp(glass)
    for f in range(fl):
        y=top+16+f*fh; n=N or (6 if kind=='glass' else 5)
        for i in range(n):
            a=int(x+8+(w-16)*i/n); z=int(x+8+(w-16)*(i+1)/n)-(3 if kind=='glass' else 11); hh=fh-(7 if kind=='glass' else 15)
            I=S(z-a,hh); t=R.random(); I.r(0,0,z-a,hh,mix('#d8c8a0','#a8b0b8',R.random())); I.r(0,hh-12,z-a,12,'#8a7868')
            if t<.3: px=R.randint(4,max(5,z-a-14)); c=R.choice(['#c9503f','#3f7a8c','#e0b050','#7a5a9c']); I.e(px-3,hh-20,16,22,c); I.e(px,hh-30,10,12,R.choice(['#f0c39c','#b97a50','#7a4a34'])); I.e(px-1,hh-32,12,7,'#2a2030')
            elif t<.6: I.r(4,hh-18,16,3,'#6a4a3c'); I.r(8,hh-28,10,9,'#3a4454'); I.r(9,hh-27,8,6,'#8fd0e0')
            elif t<.8: [I.r(0,j,z-a,2,'#e4e0d0') for j in range(0,R.randint(8,hh-4),4)]
            put_glass(a,y,I,R.random()<.62,(seed,f,i),.52 if kind=='glass' else .3)
            if kind=='glass': im=B.i.crop((a,y,z,y+hh)); B.a(tint(im,glass,.30),a,y)
            else: B.r(a-3,y+hh,z-a+6,4,ramp(trim)[4]); B.r(a-3,y+hh+3,z-a+6,1,ramp(trim)[1])
        if kind=='glass': B.r(x+4,y+fh-6,w-8,4,q[4]); B.r(x+4,y+fh-3,w-8,1,q[1])
        if kind=='balc':
            for i in range(1,n,2): X=int(x+8+(w-16)*i/n)-6; dark(X+2,y+fh-2,52,5,.3); B.r(X,y+20,48,16,'#dfe8ea'); B.r(X,y+20,48,2,'#fff'); [B.r(X+j,y+23,1,12,'#8aa4b0') for j in range(3,48,5)]; B.r(X,y+35,48,3,'#6a7a88')
    y=G-gh; t=ramp(trim); B.r(x-2,y-6,w+4,12,t[4]); B.r(x-2,y-6,w+4,2,t[5]); B.r(x-2,y+5,w+4,1,t[1]); B.r(x,y+6,w,gh-6,q[2])
    if name: 
        for L in(B,E): L.t(x+w//2,y+20,name,'anton',18,'#ffe8b0')
    I=S(w//2-44,60); I.r(0,0,w,60,'#d8c8a8'); I.r(0,46,w,14,'#a89880'); [I.r(12+i*30,30,18,16,['#c85a48','#3f7a8c','#e0b050'][i%3]) for i in range(max(3,w//80))]; I.r(6,26,3,24,'#5a3a30'); I.e(0,14,14,16,'#4f8f4c')
    put_glass(x+14,y+36,I,True,seed); put_glass(x+w-14-I.w,y+36,I,True,seed+1); [B.o(a-1,y+35,I.w+2,62,t[4]) for a in(x+14,x+w-14-I.w)]
    dx=x+w//2-24; B.r(dx-6,y+28,60,gh-28,t[1]); I=S(48,72); I.r(0,0,48,72,'#e0cfa8'); I.r(14,30,22,24,'#8a5a40'); put_glass(dx,y+34,I,True); bars(dx+23,y+34,3,74,t[4]); B.r(dx-14,y+26,76,6,t[4]); B.r(dx-14,y+31,76,1,t[0]); lit(dx+24,G+4,150,48,'#ffe0a0',.9)
def workshop(wall,sign,seed):
    x,w=OX+6,T-12; top=G-150; q=ramp(wall); B.a(noise(w,70,['#8a8c94','#84868e','#90929a'],seed),x,top-70)
    n=3
    for i in range(n):
        a=x+i*w//n; z=x+(i+1)*w//n; B.p([(a,top+2),(a,top-88),(z-1,top-30),(z-1,top+2)],'#5a6470'); B.p([(a,top-88),(a+14,top-112),(z+6 if i<n-1 else z-1,top-52),(z-1,top-30)],'#b8c0c4'); B.l((a+14,top-112,z-1,top-54),'#eef2f2',2); [B.l((a+3+j*12,top-88+j*9,a+15+j*12,top-108+j*9),'#8a94a0') for j in range(6)]
        I=S(50,36); I.r(0,0,50,36,'#e8c890'); put_glass(a+10,top-40,I,True,seed+i); [bars(a+10+j*17,top-40,2,36,'#c8d0d0') for j in(1,2)]; B.o(a+9,top-41,52,38,'#c8d0d0')
    B.a(brick(w,150,wall,seed),x,top); B.r(x-2,top-4,w+4,9,'#d8ccb4'); B.r(x-2,top-4,w+4,2,'#fff4dc'); B.r(x-2,top+5,w+4,1,'#4a3038'); dark(x,top+6,w,6,.35)
    for i in range(2): window(x+18+i*52,top+72,34,38,(seed,i),frame='#8a9aa4',style='grid',on=True)
    signband(x+12,top+16,w-24,30,sign[1],sign[0],'slab',18,'#fff0c8'); d=x+w-114; B.r(d-4,G-86,104,86,'#3a3040'); [ (B.r(d,G-82+j*8,96,7,'#a4b0b4'),B.r(d,G-82+j*8,96,1,'#dfe8ea')) for j in range(6)]; I=S(96,32); I.r(0,0,96,34,'#6a5a58'); I.r(8,14,30,20,'#d8a050'); I.r(44,8,24,26,'#c88a48'); I.r(72,18,18,16,'#a86a3c'); B.a(I,d,G-34); E.a(glass_night(I),d,G-34); [B.p([(d+i*12,G-86),(d+6+i*12,G-86),(d+2+i*12,G-82),(d-4+i*12,G-82)],'#f4c838') for i in range(8)]
    lampwall(d-16,G-84); lit(d+48,G+4,90,36,'#ffd090',.9); crate(x+8,G-26); crate(x+38,G-26); crate(x+22,G-50)
def crate(x,y,s=26,c='#c08a50'):
    q=ramp(c); B.r(x-1,y-1,s+2,s+2,q[0]); B.r(x,y,s,s,q[3]); [B.r(x,y+i*s//4,s,1,q[1]) for i in range(1,4)]; B.o(x,y,s,s,q[2]); B.l((x+2,y+s-3,x+s-3,y+2),q[4],3); B.r(x,y,s,1,q[5])
def stack(x,top,w=34,c='#a8564a',seed=1,base=None):
    base=base or G; B.a(brick(w,base-top,c,seed),x,top); B.r(x,top,5,base-top,(255,255,255,40)) if 0 else None; dark(x+w-9,top,9,base-top,.32); B.r(x-4,top-6,w+8,12,'#d8c0a0'); B.r(x-4,top-6,w+8,2,'#fff0d8'); B.r(x-4,top+5,w+8,1,'#4a3038'); B.r(x+2,top-5,w-4,3,'#3a2a34'); B.r(x,top+26,w,10,'#f0ece0'); B.r(x,top+46,w,10,'#f0ece0')
def factory(wall,sign,seed,stacks=2,hh=210,x=None,w=None):
    x,w=OX+4 if x is None else x,w or T-8; top=G-hh
    for i in range(stacks): stack(x+34+i*74,top-170+i*18,seed=seed+i,base=top)
    shell(x,w,top,'panel',wall,'#d8d0c0','#8a8c94',seed,rd=60,corn=14,dent=False); ac(x+w-70,top-52)
    if stacks: [stackbase(x+34+i*74,top-22) for i in range(stacks)]
    for f in range((hh-110)//58):
        for i in range(w//62):
            window(x+16+i*59,top+26+f*58,46,32,(seed,f,i),frame='#9aaab0',style='grid',on=(i+f+seed)%3!=0,sill=False)
    signband(x+8,G-104,w-16,28,sign[1],sign[0],'anton',18,'#fff0c8')
    for k in range(2 if w<300 else 4):
        d=x+14+k*84; B.r(d-3,G-66,76,66,'#3a3040'); [(B.r(d,G-62+j*8,70,7,'#c8b070' if k else '#a4b0b4'),B.r(d,G-62+j*8,70,1,'#f4ecd0')) for j in range(8)]; lampwall(d+32,G-82) if 0 else None
    shop_door(x+w-54,G-68,36,68,'#4a6a8c',seed,sign=None); lit(x+90,G+4,150,40,'#ffd8a0',.8); pipe(x+w-10,top+14,hh-14); [B.r(x+178,G-44+i*14,6,10,'#e8c048') for i in range(3)]
def stackbase(x,y): dark(x-4,y,44,12,.35)
def techworks(seed):
    x,w=OX+4,T-8; top=G-250; shell(x,w,top,'panel','#c8d4d8','#eef4f0','#94a0a4',seed,rd=70,corn=12,dent=False); roofbits(x,top-70,w,'pap',seed)
    for f in range(3):
        y=top+22+f*52; I=S(w-20,34); I.r(0,0,w,34,'#b8c8c8'); [ (I.r(6+i*27,10,16,24,['#4a5a6a','#e8e4d8','#7a8a94'][i%3]),I.r(9+i*27,13,10,5,['#6ae0c0','#f0a050','#8ad0f0'][i%3])) for i in range(9)]; put_glass(x+10,y,I,True,(seed,f),.3); [bars(x+10+i*38,y,2,34,'#eef4f0') for i in range(1,6)]; B.o(x+9,y-1,w-18,36,'#eef4f0')
    signband(x+8,G-88,w-16,28,'#2f6a7a','BRIGHTWIRE WORKS','right',19,'#d8fff4'); d=x+16; B.r(d-3,G-54,100,54,'#3a3040'); [(B.r(d,G-50+j*8,94,7,'#8fb0b8'),B.r(d,G-50+j*8,94,1,'#dff0f0')) for j in range(7)]; shop_door(x+w-60,G-56,40,56,'#e8784a',seed,sign=None); lit(x+120,G+4,150,40,'#d0fff0',.8)
def fire():
    # the sample street's fire station, fitted to a 2-tile lot
    row.firehouse(OX+16,480)
    B.a(noise(16,300,['#8a7a70','#94847a'],3),OX,G-10) if 0 else None
def police():
    x,w=OX+8,T*2-16; top=G-300; shell(x,w,top,'panel','#a8b8c8','#eef0f0','#8a94a0',5,rd=80); roofbits(x,top-80,w,'avpav',5); upper(x,w,top+40,1,84,7,42,50,'case','#eef4f8',501)
    # antenna
    B.r(x+w-46,top-170,4,110,'#5a6070'); [B.r(x+w-60+j*3,top-160+j*16,32-j*6,3,'#7a8090') for j in range(4)]
    for L in(B,E): L.r(x+w-47,top-174,6,6,'#ff5a4a')
    y=G-158; signband(x+90,y-8,w-180,36,'#28406a','POLICE STATION','slab',23,'#fff4d8'); B.r(x,y+34,w,G-y-34,'#7a8ca0'); [B.r(x,yy,w,1,'#5a6a80') for yy in range(y+34,G,14)]
    for i in range(2): X=x+22+i*340; window(X,y+52,50,56,(5,'g',i),frame='#eef4f8',on=True,style='grid'); window(X+62,y+52,50,56,(5,'h',i),frame='#eef4f8',on=True,style='grid')
    dx=x+w//2-44; B.r(dx-14,y+36,116,G-y-36,'#3a4a68'); B.r(dx-10,y+40,108,G-y-40,'#eef0f0'); I=S(88,82); I.r(0,0,88,82,'#d8d0b8'); I.r(14,40,60,28,'#8a5a40'); I.e(38,20,14,16,'#b97a50'); I.r(36,18,18,6,'#28406a'); I.e(34,34,22,20,'#38558c'); put_glass(dx,G-90,I,True); bars(dx+42,G-90,4,86,'#eef0f0'); [B.r(dx-14-j*6,G-9+j*3,116+j*12,3,['#e8e4dc','#cfc8bc','#b0a89c'][j]) for j in range(3)]
    for X in(dx-34,dx+112):
        for L in(B,E): L.r(X,y+50,16,24,'#5a9af0' if L is B else '#9ac8ff'); 
        B.o(X-1,y+49,18,26,'#28304a'); lit(X+8,y+64,110,90,'#5a90ff',.8)
    B.e(x+w//2-22,top+42,44,48,'#28406a'); star(x+w//2,top+66,19,'#f8d860')
def star(cx,cy,r,c):
    for L in(B,E): L.p([(cx+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5),cy-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5)) for i in range(10)],c)
def clinic(): 
    row.clinic(OX+76,360); x=OX+6; B.r(x,G-110,70,110,'#8fa4a8'); B.r(x,G-114,70,8,'#f4f8f4'); B.r(x+10,G-84,56,84,'#5a6a74'); I=S(52,80); I.r(0,0,52,80,'#dff0ec'); I.r(6,18,40,46,'#f4f4f0'); I.r(6,42,40,5,'#e8784a'); I.r(20,24,12,14,'#e8784a'); I.r(8,60,10,10,'#2a2434'); I.r(34,60,10,10,'#2a2434'); B.a(I,x+12,G-80); E.a(glass_night(I),x+12,G-80)
    bush(B,x+2,G-22,18,22,'#4f8f4c',1); x=OX+438; B.a(noise(68,120,['#6aa656','#6fab59'],3),x,G-120); bush(B,x+4,G-74,60,54,'#5a9a4c',3,['#ffd0e0','#fff']); bush(B,x+2,G-30,62,30,'#4f8f4c',4)
def school():
    x,w=OX+8,T*2-16; top=G-236; shell(x,w,top,'brick','#b8604a','#f0e2c4','#8c8890',7,rd=78,quoin=True); roofbits(x,top-78,w,'av  gs',7)
    upper(x,w,top+34,1,80,8,38,48,'grid','#f6eedc',701,lintel='#f0e2c4',skip=(3,4)); 
    c=x+w//2-60; B.a(brick(120,G-top+50,'#c06a50',8),c,top-50); q=ramp('#f0e2c4'); B.p([(c-10,top-46),(c+60,top-92),(c+130,top-46)],q[1]); B.p([(c-6,top-48),(c+60,top-88),(c+126,top-48)],q[3]); B.r(c-8,top-48,136,6,q[5])
    for L in(B,E): L.e(c+38,top-32,46,46,'#fff6e0'); L.l((c+61,top-9,c+61,top-24),'#2a1830',2); L.l((c+61,top-9,c+71,top-4),'#2a1830',2)
    B.d.ellipse((c+37,top-33,c+84,top+14),outline=(74,42,56)); signband(c-60,top+36,240,34,'#2f6a5a','PLUM ST. SCHOOL','slab',21,'#fff0c8')
    y=G-104; upper(x,w,y+18,1,80,8,40,50,'grid','#f6eedc',702,skip=(3,4)); D=ramp('#3f7a9c'); B.r(c+14,y+10,92,G-y-10,q[1]); B.r(c+18,y+14,84,G-y-14,q[4]); 
    for i in(0,1): B.r(c+24+i*37,y+24,35,G-y-24,D[3]); I=S(25,34); I.r(0,0,25,34,'#f0d8a0'); put_glass(c+29+i*37,y+30,I,True); B.o(c+29+i*37,y+72,25,24,D[1])
    B.r(x+w-70,top-150,4,130,'#8a8e9a'); B.r(x+w-66,top-148,44,28,'#4fa098'); B.e(x+w-54,top-143,18,18,'#fff0c8'); lit(c+60,G+4,160,46,'#ffe0a0',.8)
def depot():
    x,w=OX+8,T*2-16; top=G-190; shell(x,w,top,'brick','#8a8a94','#f0c040','#7a7884',9,rd=80,dent=False); roofbits(x,top-80,w,'vasav',9)
    signband(x+60,top+20,w-120,40,'#2a2434','CITY CABS','bungee',26,'#ffd040'); [B.r(x+64+i*12,top+(12 if i%2 else 12),12,6,'#1f1c2c' if i%2 else '#f5b82e') for i in range((w-128)//12)]
    for k in range(3):
        d=x+20+k*122; B.r(d-4,G-110,112,110,'#f0c040'); I=S(104,102); I.r(0,0,104,102,'#6a6470'); I.r(0,84,104,18,'#4a4454'); I.r(8,14,30,24,'#d8c8a0'); I.r(12,20,20,3,'#c8503f'); [I.e(70+j*10,10,9,16,'#e8d8b0') for j in range(3)]
        B.a(times(I.i,(.8,.78,.86)),d,G-106); E.a(glass_night(I),d,G-106); dark(d,G-106,104,12,.4)
        if k!=1:
            p=props.SP['taxiP']; im=p['i'].crop((20,0,122,p['i'].height)); B.a(im,d+1,G-im.height-2)
            for wx in(24,): 
                wh=props.SP['w13_0']['i']; B.a(wh,d+wx-7,G-wh.height-1)
    ox=x+w-108; window(ox+6,G-88,44,46,(9,'o'),frame='#f0c040',on=True); shop_door(ox+60,G-86,38,86,'#c83a3a',9,sign='TAXI'); lit(x+180,G+4,240,50,'#ffe0a0',.9)
def cityhall():
    x,w=OX+10,T*2-20; top=G-250; st='#e4dccb'; shell(x,w,top,'stucco',st,'#f4eee0','#9a98a0',11,rd=84); q=ramp(st)
    [B.r(x,y,w,1,q[2]) for y in range(top+20,G,16)]; upper(x,w,top+44,1,90,9,36,54,'grid','#6a7a88',1101,lintel='#f4eee0',skip=(3,4,5)); upper(x,w,G-110,1,90,9,36,54,'grid','#6a7a88',1102,skip=(3,4,5))
    # portico
    px,pw=x+w//2-100,200; B.r(px,top+30,pw,G-top-30,q[1]); I=S(pw-20,G-top-80); I.r(0,0,pw,400,'#e0c890'); [I.r(20+i*52,40,30,90,'#8a5a40') for i in range(3)]; B.a(times(I.i,(.75,.7,.75)),px+10,top+56); E.a(glass_night(I),px+10,top+56)
    for i in range(5):
        X=px+6+i*43; L=ramp('#f4eee0'); B.r(X-3,top+44,22,8,L[4]); B.r(X,top+52,16,G-top-76,L[3]); B.r(X,top+52,4,G-top-76,L[5]); B.r(X+12,top+52,4,G-top-76,L[2]); B.r(X-3,G-26,22,8,L[4])
    B.p([(px-18,top+34),(px+pw//2,top-26),(px+pw+18,top+34)],q[0]); B.p([(px-12,top+32),(px+pw//2,top-20),(px+pw+12,top+32)],'#f4eee0'); B.p([(px+18,top+28),(px+pw//2,top-8),(px+pw-18,top+28)],q[2]); B.r(px-16,top+32,pw+32,14,'#f4eee0'); B.r(px-16,top+45,pw+32,1,q[1]); B.t(px+pw//2,top+39,'CITY HALL','slab',12,'#6a5a50'); [B.r(px-12-j*8,G-18+j*6,pw+24+j*16,6,['#f4eee0','#dcd4c4','#c0b8ac'][j]) for j in range(3)]
    # dome
    cx=x+w//2; d=ramp('#4fa098'); B.r(cx-56,top-92,112,40,q[3]); [ (B.r(cx-48+i*20,top-86,10,28,'#4a6a80'),E.r(cx-48+i*20,top-86,10,28,'#ffd890')) for i in range(5)]; B.r(cx-62,top-98,124,8,'#f4eee0'); B.r(cx-62,top-54,124,6,'#f4eee0')
    B.d.pieslice((cx-57,top-160,cx+57,top-38),180,360,fill=hx(d[0])); B.d.pieslice((cx-55,top-158,cx+55,top-40),180,360,fill=hx(d[3])); B.d.pieslice((cx-46,top-154,cx+6,top-44),180,360,fill=hx(d[4])); [B.d.arc((cx-55+k,top-158,cx+55-k,top-40),180,360,fill=hx(d[2])) for k in(20,38)]; B.r(cx-10,top-182,20,26,'#f4eee0'); B.p([(cx-13,top-181),(cx,top-206),(cx+13,top-181)],'#e8b830'); B.r(cx-1,top-236,3,34,'#8a8e9a'); B.r(cx+2,top-234,30,17,'#c8503f'); B.r(cx+2,top-228,30,4,'#fff0c8'); lit(cx,G+4,230,56,'#ffe8b0',1)
def coal():
    x,w=OX+10,T*2-20; top=G-230; B.a(noise(T*2,250,['#6a6670','#65616b','#706c76'],1),OX,G-250)
    for i in range(2):  # cooling towers behind
        cx=x+330+i*86-10; t=G-520+i*20; b=G-150; q=ramp('#d0c8bc')
        for y in range(t,b): 
            k=(y-t)/(b-t); r=int(46+26*(k-.35)**2*2.4*(1.6 if k>.35 else 1)); B.r(cx-r,y,2*r,1,q[3]); B.r(cx-r,y,r//2,1,q[4]); B.r(cx+r-r//2,y,r//2,1,q[2]); B.r(cx+r-5,y,5,1,q[1])
        B.e(cx-52,t-9,104,20,q[1]); B.e(cx-46,t-6,92,14,'#4a4450'); B.r(cx-49,t+36,98,12,'#c8503f')
    for i in range(2): stack(x+40+i*70,G-580+i*30,38,seed=i+1,base=top)
    shell(x,300,top,'brick','#9a5a4c','#d8c8b0','#7a7884',13,rd=70); roofbits(x,top-70,300,'avva',13); [stackbase(x+40+i*70,top-20) for i in range(2)]
    for i in range(5): window(x+18+i*56,top+40,40,70,(13,i),frame='#8a9aa4',style='grid',on=True,sill=False)
    signband(x+16,G-100,268,30,'#3a3444','KETTLE HILL POWER','slab',19,'#ffd070'); [ (B.r(x+20+i*96,G-60,72,60,'#3a3040'),[B.r(x+23+i*96,G-57+j*8,66,7,'#a4b0b4') for j in range(7)]) for i in range(2)]; shop_door(x+230,G-62,38,62,'#c8503f',13,sign=None)
    # transformer yard + coal heap
    X=x+312; B.p([(X,G-10),(X+40,G-86),(X+70,G-100),(X+110,G-70),(X+140,G-10)],'#2a2634'); R=rng('coal'); [B.r(R.randint(X+20,X+118),R.randint(G-60,G-14),4,3,R.choice(['#4a4658','#1c1824','#5a566a'])) for _ in range(110)]
    for i in range(2): z=X+148+0*i; 
    for i in range(3): B.r(X+134,G-120+i*0,4,110,'#5a6070'); 
    for xx in range(OX+300,OX+T*2-6,8): B.r(xx,G-30,1,28,'#9aa4b0')
    B.r(OX+300,G-31,T*2-306,2,'#c8d0d8'); lit(x+150,G+4,230,50,'#ffd8a0',.9); lit(x+75,G-560,60,50,'#ff6040',.3)
def bigpower():
    x,w=OX+10,T*2-20; B.a(noise(T*2,240,['#6a6a78','#64646f','#70707e'],4),OX,G-240)
    q=ramp('#dcd6ca')
    for cx,t,b in((OX+118,G-560,G-120),(OX+300,G-590,G-170),(OX+408,G-500,G-140)):  # three cooling towers
        for y in range(t,b):
            k=(y-t)/(b-t); r=int(54+34*(k-.32)**2*(2.9 if k>.32 else 1.6)*1.0); B.r(cx-r-1,y,2*r+2,1,q[0]); B.r(cx-r,y,2*r,1,q[3]); B.r(cx-r,y,r//2,1,q[4]); B.r(cx-r//2+4,y,3,1,q[4]); B.r(cx+r-r//2,y,r//2,1,q[2]); B.r(cx+r-7,y,7,1,q[1])
        B.e(cx-61,t-11,122,24,q[1]); B.e(cx-54,t-8,108,17,'#4a4450'); B.e(cx-46,t-3,92,11,'#9a94a4')
        for d in(44,58): B.r(cx-57,t+d,114,7,'#3f8f96')
    top=G-190; shell(x,330,top,'brick','#5a7f94','#e8e0cc','#7a7884',17,rd=54); roofbits(x,top-54,330,'vav',17)
    for i in range(6): window(x+16+i*52,top+30,36,56,(17,i),frame='#c8d4d8',style='grid',on=True,sill=False)
    signband(x+16,G-92,298,30,'#24404c','CLOUDWORKS POWER','slab',19,'#a8f0e8'); [(B.r(x+20+i*92,G-54,70,54,'#3a3040'),[B.r(x+23+i*92,G-51+j*8,64,7,'#a4b0b4') for j in range(6)]) for i in range(2)]; shop_door(x+232,G-62,38,62,'#2f8088',17,sign=None)
    for i in range(3):  # switchyard
        X=x+352+i*46; B.r(X,G-66,30,56,'#2a2634'); B.r(X+1,G-65,28,54,'#7c90a0'); B.r(X+1,G-65,28,5,'#b4c8d4'); [B.r(X+4+j*8,G-52,4,36,'#506474') for j in range(3)]; [B.r(X+5+j*9,G-82,3,17,'#e8d0b0') for j in range(3)]
    for xx in range(OX+346,OX+T*2-6,8): B.r(xx,G-30,1,28,'#9aa4b0')
    B.r(OX+346,G-31,T*2-352,2,'#c8d0d8'); lit(x+160,G+4,230,50,'#d0fff0',.9); lit(x+290,G-560,70,60,'#ff6040',.3)
# ---------- four lots joined into one, and the big public buildings ----------
def podium(x,w,h,wall,trim,seed,shops,garden=True):
    "a low block across the front that ties the towers together"
    top=G-h; roof(x,top-56,w,56,'#8a8890',trim,seed)
    if garden:
        B.a(noise(w-40,26,['#6aa656','#6fab59','#64a052'],seed),x+20,top-44); [bush(B,xx,top-52,40,28,'#5a9a4c',seed+xx,['#f0a0c0','#fff'] if xx%3==0 else None) for xx in range(x+26,x+w-60,58)]
    q=ramp(wall); B.a(brick(w,h,wall,seed),x,top); cornice(x+4,top-6,w-8,20,trim); n=w//62
    for i in range(n): window(int(x+w*(i+.5)/n-17),top+26,34,38,(seed,'p',i),frame='#f4ecdc',lintel=None)
    sw=w//len(shops)
    for i,(txt,f,sz,c,tc,goods,aw) in enumerate(shops):
        X=x+i*sw; signband(X+8,G-112,sw-16,26,c,txt,f,sz,tc); shopwin(X+18,G-72,sw-96,54,trim,goods,seed+i,3); shop_door(X+sw-60,G-76,36,76,c,seed+i,sign=None)
        if aw: awning(X+12,G-84,sw-88,16,*aw)
        lit(X+sw//2,G+4,150,46,'#ffd090',.85)
def bigflats():
    x,w=OX+6,T*2-12; tower('#d8b89a','#7ab0c4','#f4e8d0',161,16,'balc','step',x=x+4,w=236); tower('#c08a72','#7ab0c4','#f0dcb8',162,12,'balc','flat',x=x+w-240,w=236)
    podium(x,w,168,'#b06a52','#f0e2c4',163,[('GREENGROCER','anton',17,'#2f7a58','#fff2c8',goods_market,('#3f9a68','#f8f0d8')),('ORCHARD TOWERS','slab',13,'#5a3a50','#ffe2a0',goods_cafe,None),('Laundry','script',17,'#28507a','#fff4d8',goods_clinic,('#5a9ac0','#f8f4e8'))])
def bigcourt():
    x,w=OX+6,T*2-12; tower('#8a9ab0','#8ac0d0','#eef0ec',171,13,'balc','step',x=x+130,w=240)
    for X,sd in((x,172),(x+w-190,173)): tower('#e0d0b4','#7ab0c4','#f6ecd8',sd,8,'balc','flat',x=X,w=190,n=4)
    podium(x,w,150,'#7a8aa0','#f0ece0',174,[('LARKSPUR COURT','slab',14,'#3a4a68','#fff0c8',goods_flowers,None),('BOOKS','fat',18,'#7a2f3c','#ffe6a8',goods_books,('#c8503f','#fff0d0')),('NOODLES','bungee',14,'#c8382f','#fff0c8',goods_noodle,None)])
def skyscraper():
    x,w=OX+6,T*2-12; tower('#4a7a90','#4fa8c0','#e4f2f0',181,20,'glass','step',x=x+82,w=336,n=8)
    for X in(x,x+w-104): tower('#3f6a80','#5ab0c0','#d8ecec',182+X%7,9,'glass','plain',x=X,w=104,n=3)
    podium(x,w,132,'#5a7486','#e4f0ee',183,[('CAFE','right',18,'#28505a','#d8fff4',goods_cafe,None),('TALLOW & REED','anton',18,'#1f3a48','#ffe8b0',goods_books,None),('MARKET','right',18,'#28505a','#d8fff4',goods_market,None)],True)
def twinoffice():
    x,w=OX+6,T*2-12; tower('#7a6a98','#8a90d8','#ece4f4',191,17,'glass','step',x=x+6,w=238,n=5); tower('#6a7aa0','#90a8e0','#e4ecf4',192,13,'glass','step',x=x+w-244,w=238,n=5)
    y=G-560; I=S(38,34); I.r(0,0,38,34,'#c8c8d8'); I.e(12,10,10,12,'#7a4a34'); I.r(10,20,14,14,'#c9503f'); put_glass(x+236,y+6,I,True); B.r(x+232,y,46,5,'#ece4f4'); B.r(x+232,y+41,46,5,'#a89ac0')  # sky bridge
    podium(x,w,140,'#6a5e84','#ece4f4',193,[('LUMEN PLAZA','slab',15,'#3a2f58','#ffe8b0',goods_books,None),('Copper Kettle','script',17,'#5a3a30','#ffd8a0',goods_cafe,('#c8683c','#f6ead0')),('TOYS','bungee',16,'#e8b030','#7a2430',goods_toys,('#d8503c','#fff0c0'))])
def decotower():
    x,w=OX+6,T*2-12; tower('#c8b08a','#7ab0c4','#f8ecd0',201,18,'stone','step',x=x+150,w=200,n=4); tower('#c0a67e','#7ab0c4','#f4e6c8',202,11,'stone','flat',x=x+72,w=356,n=7); tower('#b89c74','#7ab0c4','#f0e0c0',203,5,'stone','flat','HARBOR LEDGER BUILDING',x=x,w=w,n=9)
def bigtech():
    x,w=OX+6,T*2-12; top=G-420; shell(x+40,w-80,top,'panel','#b8ccd4','#eef6f4','#94a0a4',211,rd=70,corn=12,dent=False); roofbits(x+40,top-70,w-80,'ppapv',211)
    def rows(X,WW,t,fl,sd):
        for f in range(fl):
            y=t+20+f*52; I=S(WW-20,34); I.r(0,0,WW,34,'#b8c8c8'); [(I.r(6+i*27,10,16,24,['#4a5a6a','#e8e4d8','#7a8a94'][i%3]),I.r(9+i*27,13,10,5,['#6ae0c0','#f0a050','#8ad0f0'][(i+f)%3])) for i in range(WW//27)]; put_glass(X+10,y,I,True,(sd,f),.3); [bars(X+10+i*38,y,2,34,'#eef4f0') for i in range(1,WW//38)]; B.o(X+9,y-1,WW-18,36,'#eef4f0')
    rows(x+40,w-80,top,4,1); t2=G-196; shell(x,w,t2,'panel','#d4dfe0','#f4faf6','#9aa6aa',212,rd=60,corn=12,dent=False); roofbits(x,t2-60,w,'pgpgp',212); rows(x,w,t2,1,2)
    signband(x+90,G-112,w-180,34,'#2f6a7a','BRIGHTWIRE CAMPUS','right',24,'#d8fff4')
    for d in(x+20,x+w-124): B.r(d-3,G-62,110,62,'#3a3040'); [(B.r(d,G-58+j*8,104,7,'#8fb0b8'),B.r(d,G-58+j*8,104,1,'#dff0f0')) for j in range(8)]
    I=S(120,58); I.r(0,0,120,58,'#e0ecdc'); I.r(10,20,30,30,'#4f8f4c'); I.r(70,24,40,20,'#8a5a40'); put_glass(x+w//2-60,G-62,I,True); [bars(x+w//2-60+i*40,G-62,3,62,'#eef4f0') for i in range(4)]; lit(x+w//2,G+4,220,50,'#d0fff0',.9)
def steelworks():
    x,w=OX+4,T*2-8; top=G-300
    for i in range(3): stack(x+60+i*92,top-330+i*40,44,c='#9a5548',seed=220+i,base=top)
    q=ramp('#7a8088')  # blast furnace with its lift
    fx=x+w-150; B.p([(fx,top+10),(fx+16,top-220),(fx+84,top-220),(fx+104,top+10)],q[0]); B.p([(fx+3,top+10),(fx+18,top-218),(fx+82,top-218),(fx+101,top+10)],q[3]); B.p([(fx+3,top+10),(fx+18,top-218),(fx+36,top-218),(fx+26,top+10)],q[4]); B.p([(fx+80,top+10),(fx+68,top-218),(fx+82,top-218),(fx+101,top+10)],q[1])
    for j in range(5): B.r(fx+2,top-190+j*44,100,5,q[1]); B.r(fx+2,top-190+j*44,100,1,q[5])
    B.e(fx+12,top-240,76,36,q[1]); B.e(fx+16,top-238,68,28,'#ff9a50'); E.e(fx+16,top-238,68,28,'#ffb060'); lit(fx+50,top-226,170,130,'#ff8040',.9); B.l((fx-90,top,fx+20,top-214),'#3a3444',8); B.l((fx-90,top-3,fx+20,top-217),'#8a8e9a',3)
    factory('#a87a68',('OXBOW STEELWORKS','#4a2a38'),221,0,300,x=x,w=w); [stackbase(x+64+i*92,top-22) for i in range(3)]
    for i in range(2): X=x+w-130+i*58; t=ramp('#c4ccd0'); B.r(X-1,G-86,52,84,t[0]); B.r(X,G-85,50,82,t[3]); B.r(X+4,G-85,8,82,t[5]); B.r(X+38,G-85,12,82,t[2]); B.e(X,G-96,50,22,t[4]); [B.r(X,G-60+j*24,50,2,t[2]) for j in range(3)]
def hospital():
    x,w=OX+8,T*2-16; top=G-470; X=x+90; WW=w-180; shell(X,WW,top,'panel','#e4ecec','#f8fcfa','#94a4a8',231,rd=90,corn=14,dent=False); ac(X+16,top-66); ac(X+66,top-66)
    B.e(X+WW-152,top-84,120,70,'#5a6a74'); B.e(X+WW-148,top-82,112,64,'#8a9aa2'); B.d.ellipse((X+WW-140,top-77,X+WW-46,top-24),outline=(255,246,216),width=3); B.t(X+WW-92,top-50,'H','slab',34,'#fff4d8')
    for f in range(5):
        y=top+30+f*56; I=S(WW-28,36); I.r(0,0,WW,36,'#cfe6e0'); R=rng('hos',f)
        for i in range(WW//40): I.r(8+i*40,20,24,12,'#fff'); I.r(8+i*40,18,6,8,'#8ac0d8'); (I.e(10+i*40,12,9,9,'#b97a50') if R.random()<.5 else I.r(26+i*40,4,3,16,'#8a9aa4'))
        put_glass(X+14,y,I,True,f,.3); [bars(X+14+i*40,y,3,36,'#f8fcfa') for i in range(1,WW//40)]; B.r(X+8,y+39,WW-16,5,'#5ac0a8'); B.r(X+8,y+39,WW-16,1,'#c0f4e4')
    y=G-176; shell(x,w,y,'panel','#d4e2e2','#f8fcfa','#9aaab0',232,rd=66,corn=14,dent=False); roofbits(x,y-66,90,'v',2); upper(x,w,y+26,1,60,9,38,40,'case','#f8fcfa',233)
    for L in(B,E): L.r(x+w//2-26,top+250,52,52,'#2f9a86' if L is B else '#5ae0c0'); L.r(x+w//2-7,top+257,14,38,'#fff'); L.r(x+w//2-19,top+269,38,14,'#fff')
    signband(x+130,G-104,w-260,28,'#2f8a7a','CITY HOSPITAL','slab',19,'#f0fff8'); 
    I=S(150,70); I.r(0,0,150,70,'#e0f0ea'); I.r(20,34,50,30,'#5ac0a8'); I.e(36,18,14,16,'#7a4a34'); I.r(100,30,34,20,'#e8784a'); put_glass(x+w//2-75,G-70,I,True); [bars(x+w//2-75+i*50,G-70,3,70,'#f8fcfa') for i in range(4)]
    d=x+16; B.r(d-4,G-84,116,84,'#d83a3a'); B.r(d,G-66,108,66,'#4a4a58'); B.t(d+54,G-75,'EMERGENCY','pix',16,'#fff'); E.t(d+54,G-75,'EMERGENCY','pix',16,'#ffb0a0')
    q=ramp('#f4f4f0'); B.r(d+10,G-50,86,42,q[0]); B.r(d+11,G-49,84,40,q[3]); B.r(d+11,G-49,84,3,q[5]); B.r(d+11,G-28,84,7,'#d83a3a'); B.r(d+18,G-43,28,13,'#5a90a8'); B.r(d+60,G-43,28,13,'#5a90a8'); [B.e(d+a,G-16,16,16,'#1c1828') for a in(18,72)]; [B.r(d+a,G-54,12,5,'#5a9af0') for a in(16,78)]
    bush(B,x+w-116,G-32,54,30,'#5a9a4c',3,['#fff','#f0a0c0']); bush(B,x+w-62,G-28,50,26,'#4f8f4c',4); lit(x+w//2,G+4,230,50,'#d8fff0',.9); lit(d+54,G,100,46,'#ff9080',.7)
def highschool():
    x,w=OX+8,T*2-16; top=G-330; shell(x,w,top,'brick','#a85848','#f0e6cc','#8c8890',241,rd=90,quoin=True); roofbits(x,top-90,w,'ap  sg',241)
    for f in range(3): upper(x,w,top+36+f*88,1,80,10,36,50,'grid','#f6eedc',(242,f),lintel='#f0e6cc' if f<2 else None,skip=(4,5))
    c=x+w//2-66; B.a(brick(132,G-top+130,'#b8644e',8),c,top-130); q=ramp('#f0e6cc'); cornice(c+2,top-134,128,18,'#f0e6cc'); B.r(c+20,top-190,92,58,q[1]); B.r(c+22,top-188,88,56,q[3]); [B.r(c+30+i*28,top-180,18,44,'#3a2436') for i in range(3)]; B.p([(c+10,top-188),(c+66,top-250),(c+122,top-188)],'#2f5a68'); B.p([(c+18,top-190),(c+66,top-244),(c+66,top-190)],'#4a8494'); B.r(c+65,top-282,3,40,'#5a5868')
    for L in(B,E): L.e(c+40,top-104,52,52,'#fff6e0'); L.l((c+66,top-78,c+66,top-98),'#2a1830',3); L.l((c+66,top-78,c+80,top-72),'#2a1830',3)
    B.d.ellipse((c+39,top-105,c+92,top-52),outline=(74,42,56)); signband(c-54,top+44,240,36,'#28406a','HIGH SCHOOL','slab',24,'#ffe8b0'); window(c+26,top+108,80,60,(243,1),frame='#f6eedc',style='grid',on=True)
    D=ramp('#28506a'); B.r(c+8,G-112,116,112,q[1]); B.r(c+12,G-108,108,108,q[4]); 
    for i in range(3): B.r(c+18+i*33,G-98,30,98,D[3]); I=S(22,40); I.r(0,0,22,40,'#f0d8a0'); put_glass(c+22+i*33,G-92,I,True)
    for X in(x+20,x+w-72): B.r(X+22,top-60,4,100,'#8a8e9a') if 0 else None; bush(B,X,G-34,52,32,'#5a9a4c',X)
    B.r(x+118,G-44,56,6,'#a8683f'); B.r(x+122,G-38,4,36,'#3a3040'); B.r(x+166,G-38,4,36,'#3a3040'); lit(c+66,G+4,190,50,'#ffe0a0',.9)
def stadium():
    "a bowl seen from above and in front, three tiles by three"
    w=T*3; cx,cy=OX+w//2,G-400; B.a(noise(w,T*3-60,['#a8a4a0','#a29e9a','#aeaaa6'],251,40),OX,G-T*3+60); R=np.random.RandomState(9)
    def oval(rx,ry,oy,c): B.e(cx-rx,cy-ry+oy,2*rx,2*ry,c)
    wall=ramp('#c8744f'); 
    for oy in range(150,-1,-1): oval(366,262,oy,wall[2] if oy>146 else wall[3])
    a=np.array(B.i); yy,xx=np.mgrid[0:H,0:W]; front=((xx-cx)/366.)**2+((yy-cy-150)/262.)**2<=1; rim=((xx-cx)/366.)**2+((yy-cy)/262.)**2<=1; face=front&~rim; th=np.arcsin(np.clip((xx-cx)/366.,-1,1)); arch=((th*15).astype(int)); fr=(th*15)-np.floor(th*15); base=cy+262*np.sqrt(np.clip(1-((xx-cx)/366.)**2,0,1)); d=yy-base
    shade=1-.42*np.clip(th/1.57,0,1)-.10*np.clip(-th/1.57,0,1); a[face,:3]=(a[face,:3]*shade[face][:,None]).astype('uint8')
    hole=face&(fr>.22)&(fr<.78)&(((d>22)&(d<66))|((d>88)&(d<140))); a[hole,:3]=(58,42,60); band=face&(((d>8)&(d<16))|((d>74)&(d<82))); a[band,:3]=(np.array([240,226,196])*shade[band][:,None]).astype('uint8')
    B.i=Image.fromarray(a); B.d=ImageDraw.Draw(B.i); B.d.fontmode='1'; e=np.array(E.i); e[hole]=(255,200,120,255); E.i=Image.fromarray(e); E.d=ImageDraw.Draw(E.i); E.d.fontmode='1'
    oval(366,262,0,'#4a3448'); oval(362,258,0,'#f0e2c4'); oval(346,243,2,'#8a7a8a')
    # seats: rings of a colored crowd, cut by aisles
    a=np.array(B.i); e=np.array(E.i); rr=np.sqrt(((xx-cx)/344.)**2+((yy-cy-2)/241.)**2); seat=(rr<1)&(rr>.56); ang=np.arctan2((yy-cy)/241.,(xx-cx)/344.); cell=((xx//4)*7919+(yy//4)*104729)%997; pal=np.array([hx(c) for c in['#d8483f','#f0c860','#3f7a9c','#f4ecdc','#7a5a9c','#5f9a50','#e8905a','#4a3a50','#c8b8b0','#5a6a8a']]); k=np.array([R.randint(0,10) for _ in range(997)])[cell]; col=pal[k]*(.72+.36*(rr[...,None]-.5)); row_=((rr*60).astype(int)%3==0); col=np.where(row_[...,None],col*.62,col); aisle=(np.abs(((ang*180/math.pi)%24)-12)<.9)|(np.abs(rr-.78)<.012); col=np.where(aisle[...,None],np.array([206,196,188]),col); a[seat,:3]=col[seat].clip(0,255); e[seat]=np.concatenate([(col[seat]*1.05+18).clip(0,255),np.full((seat.sum(),1),255)],1)
    grass=rr<=.56; st=((xx-cx+400)//36)%2; g=np.where(st[...,None]==0,np.array([98,168,84]),np.array([84,152,74])); a[grass,:3]=g[grass]; e[grass]=np.concatenate([(g[grass]*1.12+14).clip(0,255),np.full((grass.sum(),1),255)],1); B.i=Image.fromarray(a.astype('uint8')); E.i=Image.fromarray(e.astype('uint8'))
    for L in(B,E):
        L.d=ImageDraw.Draw(L.i); L.d.fontmode='1'; L.d.rectangle((cx-130,cy-82,cx+130,cy+86),outline=(244,250,236),width=3); L.l((cx,cy-82,cx,cy+86),'#f4faec',3); L.d.ellipse((cx-32,cy-24,cx+32,cy+28),outline=(244,250,236),width=3)
        for sx in(-1,1): L.d.rectangle(tuple(sorted((cx+sx*130,cx+sx*92)))[:1]+(cy-36,)+tuple(sorted((cx+sx*130,cx+sx*92)))[1:]+(cy+40,),outline=(244,250,236),width=3)
        for i,(px,py) in enumerate(((-80,-30),(-40,30),(-60,56),(30,-50),(60,10),(84,50),(16,34),(-14,-58),(104,-10),(-108,4))): L.r(cx+px,cy+py,7,9,'#d8483f' if i%2 else '#f4f4f0'); L.r(cx+px+1,cy+py-6,5,6,'#8a5a40'); L.r(cx+px+1,cy+py+9,2,6,'#2a2434'); L.r(cx+px+4,cy+py+9,2,6,'#2a2434')
    for sx in(-1,1):  # floodlights
        X=cx+sx*318; B.r(X-4,cy-420,8,300,'#5a6070'); B.r(X-4,cy-420,2,300,'#a8b0bc'); B.r(X-36,cy-470,72,52,'#3a4050')
        for L in(B,E): [L.e(X-32+i*17,cy-466+j*16,14,13,'#fff8d8') for i in range(4) for j in range(3)]
        lit(X,cy-444,190,150,'#fff4d0',.8)
    signband(cx-150,G-154,300,42,'#28406a','PLUM PARK','slab',30,'#ffe8b0'); B.r(cx-62,G-100,124,88,'#2a2034'); [B.r(cx-56+i*30,G-94,26,80,'#4a3a50') for i in range(4)]; E.r(cx-56,G-94,116,80,'#ffd890'); lit(cx,cy,420,260,'#f4ffe0',.9); lit(cx,G-20,260,70,'#ffe0a0',.9)
    for X in(OX+8,OX+72,OX+w-130,OX+w-66): bush(B,X,G-50,56,38,'#5a9a4c',X)
def plane(c='#c8503f',flip=False):
    "an airliner from the side"
    s=S(330,120); q=ramp('#eef2f0'); t=ramp(c); s.p([(8,18),(44,18),(78,58),(20,58)],t[0]); s.p([(11,20),(42,20),(74,56),(23,56)],t[3]); s.p([(11,20),(24,20),(52,56),(23,56)],t[4])
    f=lambda d:(d.rounded_rectangle((16,50,306,86),18,fill=255),d.polygon([(16,58),(60,50),(60,80)],fill=255)); s.part(f,q,1,5); s.r(30,68,262,5,t[3]); s.r(30,73,262,2,t[1])
    [s.r(76+i*13,57,7,8,'#3a5a78') for i in range(15)]; s.p([(284,56),(298,56),(304,64),(284,64)],'#3a5a78'); s.r(270,56,9,18,q[2])
    s.p([(116,74),(176,74),(132,104),(92,104)],q[0]); s.p([(119,75),(172,75),(130,102),(97,102)],q[2]); s.p([(119,75),(172,75),(168,79),(114,79)],q[5]); s.r(142,86,40,16,t[0]); s.r(143,87,38,14,'#d8dcdc'); s.r(174,87,7,14,'#4a5060'); s.p([(14,62),(50,62),(30,74),(4,74)],q[2])
    for X in(120,256): s.r(X,86,4,20,'#5a6070'); s.e(X-6,102,16,15,'#1c1828'); s.e(X-2,106,8,7,'#8a8e9a')
    return s
def airport():
    "four tiles by three: terminal at the back, aircraft stands, and the runway along the front"
    w=T*4; x=OX; B.a(noise(w,T*3-20,['#8a8c94','#868890','#90929a'],261,60),x,G-T*3+20); ry=G-210
    B.a(noise(w,30,['#6aa656','#6fab59','#64a052'],262),x,ry-34); B.a(noise(w,150,['#54535f','#504f5a','#585763'],263,50),x,ry); B.r(x,ry+4,w,4,'#f0ece0'); B.r(x,ry+142,w,4,'#f0ece0'); [B.r(x+130+i*88,ry+70,52,9,'#f4f0e0') for i in range(9)]; [B.r(x+20,ry+18+j*15,70,8,'#f4f0e0') for j in range(8)]; B.a(noise(w,56,['#6aa656','#6fab59','#64a052'],264),x,G-58)
    for i in range(12):
        for yy in(ry-6,G-56):
            for L in(B,E): L.r(x+34+i*86,yy,7,6,'#ffe08a' if i%2 else '#7ab8ff')
            lit(x+37+i*86,yy+3,34,24,'#ffe08a' if i%2 else '#7ab8ff',.6)
    top=G-600; X=x+30; WW=700; TB=G-430   # the terminal stands on TB
    roof(X,top-70,WW,70,'#a8b4b8','#eef4f2',265); roofbits(X,top-70,WW,'aspvspa',265); B.r(X,top,WW,TB-top,'#c4d4d8'); I=S(WW-24,96); I.r(0,0,WW,96,'#e0dcc8'); I.r(0,76,WW,20,'#a89c8c'); R=rng('air')
    for i in range(24): px=14+i*28; I.e(px,40,12,14,R.choice(['#f0c39c','#b97a50','#7a4a34'])); I.r(px-2,54,16,24,R.choice(['#c9503f','#3f7a8c','#e0b050','#7a5a9c','#5f8c50'])); I.r(px+14,64,8,12,'#3a3040')
    [ (I.r(60+i*170,8,90,18,'#1c2434'),[I.r(66+i*170+j*14,13,10,3,'#ffc84a') for j in range(6)]) for i in range(4)]; put_glass(X+12,top+44,I,True,3,.22); [bars(X+12+i*42,top+44,4,96,'#f4faf8') for i in range(1,17)]; B.r(X,top+140,WW,TB-top-140,'#8a9aa2'); cornice(X+4,top-4,WW-8,16,'#eef4f2',False); signband(X+190,top+12,320,28,'#28506a','MARIGOLD FIELD AIRPORT','right',21,'#ffe8b0'); lit(X+350,TB+10,420,70,'#ffe8b8',.8)
    # control tower
    cx=x+w-150; tt=G-900; q=ramp('#e4dccb'); B.r(cx-34,tt+110,68,TB-tt-110,q[1]); B.r(cx-32,tt+110,64,TB-tt-110,q[3]); B.r(cx-32,tt+110,16,TB-tt-110,q[4]); B.r(cx+16,tt+110,16,TB-tt-110,q[2]); [B.r(cx-5,yy,10,16,'#3a5a78') for yy in range(tt+140,TB-40,50)]; [E.r(cx-5,yy,10,16,'#ffe0a0') for yy in range(tt+140,TB-40,50)]
    B.p([(cx-70,tt+30),(cx+70,tt+30),(cx+46,tt+112),(cx-46,tt+112)],'#2a2434'); B.p([(cx-66,tt+34),(cx+66,tt+34),(cx+51,tt+84),(cx-51,tt+84)],'#6ab0c0'); E.p([(cx-66,tt+34),(cx+66,tt+34),(cx+51,tt+84),(cx-51,tt+84)],'#c8f0d8'); [bars(cx-40+i*26,tt+34,3,50,'#e4ecec') for i in range(4)]; B.p([(cx-54,tt+86),(cx+54,tt+86),(cx+44,tt+110),(cx-44,tt+110)],q[3]); B.r(cx-78,tt+18,156,14,'#c8503f'); B.r(cx-78,tt+18,156,3,'#f08a70'); B.r(cx-3,tt-50,6,70,'#5a6070')
    for L in(B,E): L.r(cx-5,tt-56,10,8,'#ff5a4a')
    lit(cx,tt-50,60,50,'#ff5040',.8); lit(cx,tt+60,140,90,'#c8f0d8',.6)
    # stands, painted lines and parked aircraft
    [B.l((x+90+i*230,TB+20,x+90+i*230,ry-40),'#f0c84a',4) for i in range(5)]
    for i,c in enumerate(('#c8503f','#3f7a9c','#e0a030')):
        p=plane(c); X2=x+40+i*318; dark(X2+20,TB+112,280,12,.35); B.a(p,X2,TB+8); [E.r(X2+76+j*13,TB+65,7,8,'#ffe8a8') for j in range(15)]
    X3=x+w-250; B.r(X3,TB-34,64,30,'#e8b830'); B.r(X3,TB-34,64,4,'#ffe08a'); B.r(X3+50,TB-28,12,12,'#3a5a78'); [B.e(X3+8+k,TB-10,14,14,'#1c1828') for k in(0,40)]
def turbine():
    x=OX+T//2; grassy(OX,G-90,T,90,21); top=G-470; q=ramp('#eef0ec'); B.e(x-32,G-26,64,18,'#b8b0a8'); B.p([(x-11,G-16),(x-5,top),(x+5,top),(x+11,G-16)],q[0]); B.p([(x-9,G-17),(x-4,top),(x+4,top),(x+9,G-17)],q[3]); B.p([(x+3,G-17),(x+1,top),(x+4,top),(x+9,G-17)],q[2]); B.r(x-10,top-12,24,16,q[0]); B.r(x-9,top-11,22,14,q[4])
    c=ramp('#5a8a9a'); B.r(x+44,G-46,44,38,c[0]); B.r(x+45,G-45,42,36,c[3]); B.r(x+45,G-45,42,4,c[5]); B.r(x+54,G-34,14,25,c[1]); bush(B,OX+14,G-40,56,36,'#5a9a4c',5)
def blades(k):
    s=S(360,360); 
    for i in range(3):
        a=k*2*math.pi/3/6+i*2*math.pi/3; dx,dy=math.sin(a),-math.cos(a); nx,ny=-dy,dx; s.p([(180+nx*7,180+ny*7),(180+dx*50+nx*10,180+dy*50+ny*10),(180+dx*172,180+dy*172),(180+dx*50-nx*5,180+dy*50-ny*5),(180-nx*7,180-ny*7)],'#4a4a5c'); s.p([(180+nx*5,180+ny*5),(180+dx*50+nx*8,180+dy*50+ny*8),(180+dx*169,180+dy*169),(180+dx*50-nx*3,180+dy*50-ny*3),(180-nx*5,180-ny*5)],'#f4f6f0'); s.l((180,180,180+dx*166,180+dy*166),'#c4ccd0',1)
    s.e(170,170,21,21,'#4a4a5c'); s.e(171,171,19,19,'#dfe4e2'); return s
def scaffold(tiles=1):
    x,w=OX+10,T*tiles-20; B.a(noise(w,60,['#b89468','#a8845c','#c4a074'],3),x,G-60); h=230; B.r(x+20,G-150,w-40,150,'#c8bca8'); B.a(brick(w-40,96,'#b2705a',5),x+20,G-96)
    for i in range(0,w-60,50): B.r(x+36+i,G-134,30,34,'#4a4450')
    for i in range(0,w+1,44): B.r(x+min(i,w-4),G-h,4,h,'#d8a040'); B.r(x+min(i,w-4),G-h,1,h,'#ffe0a0')
    for j in range(4): B.r(x-4,G-h+20+j*56,w+8,6,'#a8764c'); B.r(x-4,G-h+20+j*56,w+8,1,'#e0b080'); B.r(x-4,G-h+4+j*56,w+8,2,'#d8a040')
    for i in range(0,w-44,88): B.l((x+i,G-h+20,x+i+44,G-h+76),'#b08030',2); B.l((x+i+44,G-h+76,x+i,G-h+132),'#b08030',2)
    signband(x+w//2-70,G-70,140,26,'#e8a830','COMING SOON','pix',8,'#3a2430',glow=False); crate(x+8,G-26)
def closed_overlay():
    s=S(256,110); 
    for x in range(20,230,70): s.r(x,30,54,60,'#6a4a38'); [s.r(x-3,34+j*15,60,11,'#b8854f') or s.r(x-3,34+j*15,60,2,'#e0b080') for j in range(4)]
    s.r(76,4,104,22,'#3a2430'); s.r(78,6,100,18,'#fff0d0'); s.t(129,16,'CLOSED','slab',14,'#b83a3a'); return s
def tent():
    s=S(96,64); 
    for c,k in(('#2a1830',0),('#d8784a',2)): s.p([(6+k,58),(40,8+k),(88-k,58)],c)
    s.p([(40,10),(58,57),(86,57)],'#a85238'); s.p([(26,57),(40,14),(50,57)],'#4a2a38'); s.p([(28,57),(40,14),(36,57)],'#f0a070'); s.r(2,57,92,3,'#3a5a3a'); return s
CAT={}
def reg(n,f,*a,**k): clear(); f(*a,**k); d=take(); d['l']=[list(v) for v in LIGHTS]; CAT[n]=d
WORKS=[('ANVIL & ACE','#7a2f3c'),('LARCH JOINERY','#2f6a5a'),('PIPER POTTERY','#28507a')]
def build(only=None):
    j={}
    def r(n,f,*a,**k): 
        if only is None or any(n.startswith(o) for o in only): reg(n,f,*a,**k)
    COT=[('#e8d8b8','#a84a40','#3f6a7a'),('#a8c0c0','#6a5a70','#d8a030'),('#e0c078','#4a6a80','#a8483a'),('#d8b8b8','#5a7a5a','#5a4a78'),('#c8d0b0','#8a5a40','#c8503f')]
    for i,c in enumerate(COT): r('r1%s'%'abcde'[i],cottage,*c,i+1)
    r('r2a',rowhouses,[('#a34a3c','#2f6a5a','#e6d2ae'),('#c98a55','#28507a','#f0e2c4')],31); r('r2b',rowhouses,[('#7a86a0','#c8503f','#e8e4d8'),('#8f4a48','#e0a030','#e6d2ae')],42); r('r2c',rowhouses,[('#d9b98a','#8a2430','#f4ecdc'),('#4f7f88','#e8c878','#f0dca8')],53)
    r('r3a',flats,'#a34a3c','#d8c09a',2); r('r3b',flats,'#d9b98a','#8a5a48',4,fl=5,mat='stucco',no='7',bits='avg',esc=False,balc=True); r('r3c',flats,'#6a7a94','#e4e0d0',5,fl=4,no='18',bits='vta')
    r('r4a',tower,'#d8c0a0','#7ab0c4','#f0e4cc',61,8,'balc','flat'); r('r4b',tower,'#a86a58','#7ab0c4','#f0dcb8',62,10,'balc','step')
    for i,k in enumerate(SHOPS): r('c1%s'%'abcdefgh'[i],shop1,k,100+i,['av','vg','a','ga','vs','av','gv','sv'][i])
    r('c2a',shop1,'cafe',121,'avg',3); r('c2b',shop1,'market',122,'tav',3); r('c2c',shop1,'barber',123,'vat',3); r('c2d',shop1,'books',124,'avs',2)
    r('c3a',tower,'#5f7f98','#5aa0c0','#dfe8ec',71,5,'glass','flat','HARBOR LEDGER'); r('c3b',tower,'#c8b89a','#7ab0c4','#f0e4cc',72,5,'stone','flat','PENNYWORTH BANK'); r('c4a',tower,'#4f7f88','#4fb0b8','#dff0ec',73,11,'glass','step','TALLOW & REED'); r('c4b',tower,'#7a6a90','#8a90d0','#e8e0f0',74,9,'glass','step','LUMEN PRESS')
    r('i1a',workshop,'#a86a58',WORKS[0],81); r('i1b',workshop,'#c0a070',WORKS[1],82); r('i1c',workshop,'#7a8a94',WORKS[2],83); r('i2a',factory,'#c0a888',('DOVER CANNERY','#8a3a30'),84); r('i2b',factory,'#98a4a8',('ROOK MACHINE CO.','#3a4a5a'),85,1); r('i3a',techworks,86); r('i3b',factory,'#b88a78',('OXBOW FOUNDRY','#4a2a38'),87,2,270)
    r('fire',fire); r('police',police); r('clinic',clinic); r('school',school); r('depot',depot); r('hall',cityhall); r('coal',coal); r('bigpower',bigpower); r('wind',turbine); r('r5a',bigflats); r('r5b',bigcourt); r('c5a',skyscraper); r('c5b',twinoffice); r('c5c',decotower); r('i4a',bigtech); r('i4b',steelworks); r('hospital',hospital); r('highschool',highschool); r('stadium',stadium); r('airport',airport); __import__('transport').register(r); r('site1',scaffold,1); r('site2',scaffold,2)
    return CAT
if __name__=='__main__':
    import sys,time; props.cars(); t=time.time(); build(sys.argv[2:] or None); print(time.time()-t)
    x=y=rh=0; o=S(3000,6000,(106,166,86,255)); 
    rows=[]; cur=[]; cw=0
    for n,d in CAT.items():
        if cw+d['i'].width>2900: rows.append(cur); cur=[]; cw=0
        cur.append((n,d)); cw+=d['i'].width+8
    rows.append(cur); y=0
    for rw in rows:
        h=max(d['i'].height for _,d in rw); x=0
        for n,d in rw: o.a(d['i'],x,y+h-d['i'].height); x+=d['i'].width+8
        y+=h+10
    o.i.crop((0,0,2950,y)).convert('RGB').save(sys.argv[1]); print(o.i.size,y)

from lib import *
W,H,G=1220,1340,1300
B=S(W,H); E=S(W,H); SH=S(W,H)
LIGHTS=[]   # x,y,rx,ry,color,strength  (night only)
def lit(x,y,rx,ry,c,s=1): LIGHTS.append([int(x),int(y),int(rx),int(ry),'#%02x%02x%02x'%hx(c),s])
def dark(x,y,w,h,a,c='#1a1238'):
    im=Image.new('RGBA',(int(w),int(h)),(*hx(c),int(a*255))); B.a(im,x,y)
def glass_day(I,seed=0,k=.27):
    import zlib; seed=zlib.crc32(repr(seed).encode())%97
    w,h=I.w,I.h; a=np.array(I.i).astype(float)[...,:3]*.80
    yy,xx=np.mgrid[0:h,0:w]; t=(np.floor(yy/h*5)/5)[...,None]
    sky=np.array(hx('#8fc4d6'))*(1-t)+np.array(hx('#4a7396'))*t
    a=a*(1-k)+sky*k
    d=(xx+yy*.9+seed*13)%(max(44,w*.9))
    for lo,hi_,s in((6,15,.20),(18,22,.13)): 
        m=(d>lo)&(d<hi_); a[m]=a[m]*(1-s)+np.array(hx('#e2f6f4'))*s
    return Image.fromarray(np.dstack([a,np.full((h,w),255)]).clip(0,255).astype('uint8'))
def glass_night(I,c=(1.12,.98,.74),lift=22):
    a=np.array(I.i).astype(float)[...,:3]; h,w=a.shape[:2]
    yy=np.linspace(1.08,.86,h)[:,None,None]; a=(a+lift)*np.array(c)*yy
    return Image.fromarray(np.dstack([a,np.full((h,w),255)]).clip(0,255).astype('uint8'))
def bulb(I,x,y,c='#ffe9a8'):
    I.l((x,0,x,y),'#4a3a3a'); I.p([(x-5,y+5),(x-2,y),(x+2,y),(x+5,y+5)],'#c9583f'); I.r(x-2,y+5,5,2,c)
def room(w,h,seed):
    R=rng('room',seed); I=S(w,h); wall=R.choice(['#d8b48a','#b9c4a0','#cfa08c','#a8b4c4','#d9c79a','#b794a8'])
    I.r(0,0,w,h,wall)
    if R.random()<.4:
        for x in range(2,w,6): I.r(x,0,2,h,mix(wall,'#fff',.12))
    I.r(0,h-9,w,9,mix(wall,'#4a2a30',.45)); k=R.random()
    if k<.25: # bookshelf
        I.r(w//2,h-34,w//2-3,34,'#6b4030')
        for sy in(h-32,h-20):
            x=w//2+2
            while x<w-6: ww=R.choice([2,3]); hh=R.randint(7,10); I.r(x,sy+10-hh,ww,hh,R.choice(['#c9503f','#3f7a8c','#e0b050','#5f8c50','#e8dcc0'])); x+=ww
    elif k<.5: # person
        px=R.randint(10,max(11,w-12)); sk=R.choice(['#f0c39c','#b97a50','#7a4a34','#e2a878']); hr=R.choice(['#3a2430','#7a4428','#d8a850','#20202c','#b0b0b8'])
        tc=R.choice(['#c9503f','#3f7a8c','#e0b050','#7a5a9c','#5f8c50']); I.e(px-9,h-24,19,30,tc); I.r(px-2,h-26,5,4,mul(sk,.8)); I.e(px-6,h-39,13,15,sk); I.e(px-7,h-42,15,9,hr); I.r(px-7,h-38,3,6,hr); I.r(px-3,h-32,2,2,'#2a1830'); I.r(px+2,h-32,2,2,'#2a1830')
    elif k<.75: # picture + lamp
        I.r(6,10,14,11,'#5a3a2c'); I.r(7,11,12,9,'#7fb0a8'); I.p([(7,19),(12,13),(18,19)],'#4f7a50')
        I.r(w-13,h-26,2,20,'#4a3038'); I.p([(w-19,h-24),(w-16,h-34),(w-9,h-34),(w-6,h-24)],'#ffe3a0')
    else: bulb(I,w//2,10)
    c=R.choice(['#e9dfc8','#c9685a','#6f94a4','#d9a85a','#e9dfc8','#8aa078']); rp=ramp(c); k=R.random()
    if k<.7:
        cw=R.randint(6,max(7,w//4))
        for s_ in(0,1):
            for j in range(cw):
                x=j if s_==0 else w-1-j; I.r(x,0,1,h-(j//3),[rp[2],rp[3],rp[4],rp[3]][j%4])
        I.r(0,0,w,4,rp[2])
    elif k<.88:
        bh=R.randint(h//4,h*2//3)
        for y in range(0,bh,3): I.r(0,y,w,2,rp[3]); I.r(0,y+2,w,1,rp[2])
        I.r(w//2,bh,1,6,rp[1])
    return I
def put_glass(x,y,I,on,seed=0,k=.27):
    B.a(glass_day(I,seed,k),x,y)
    if on: E.a(glass_night(I),x,y)
def bars(x,y,w,h,c):   # mullion, appears on both layers
    B.r(x,y,w,h,c); 
    if E.i.getpixel((min(x,W-1),y))[3]: E.r(x,y,w,h,mix(mul(c,.42),'#7a3a20',.35))
def window(x,y,w,h,seed,frame='#efe6d0',style='sash',on=None,sill=True,lintel=None,box=False):
    R=rng('win',seed); f=ramp(frame); on=R.random()<.68 if on is None else on
    B.r(x-4,y-4,w+8,h+8,f[1]); B.r(x-3,y-3,w+6,h+6,f[3]); B.r(x-3,y-3,w+6,1,f[5]); B.r(x-3,y-3,1,h+6,f[4]); B.r(x+w+2,y-3,1,h+6,f[2]); B.r(x-1,y-1,w+2,h+2,f[1])
    put_glass(x,y,room(w,h,seed),on,seed)
    dark(x,y,w,3,.45); dark(x,y+3,3,h-3,.25)
    if style=='sash':
        bars(x,y+h//2-1,w,3,f[3]); B.r(x,y+h//2+2,w,1,f[1])
        if w>34: bars(x+w//2-1,y,2,h,f[3])
    elif style=='grid':
        for i in(1,2): bars(x+w*i//3-1,y,2,h,f[3])
        bars(x,y+h//3,w,2,f[3])
    elif style=='case': bars(x+w//2-1,y,3,h,f[3])
    if sill:
        B.r(x-7,y+h+4,w+14,6,f[3]); B.r(x-7,y+h+4,w+14,2,f[5]); B.r(x-7,y+h+9,w+14,1,f[1]); dark(x-6,y+h+10,w+14,4,.32)
    if lintel:
        p=ramp(lintel); B.p([(x-9,y-16),(x+w+8,y-16),(x+w+4,y-5),(x-5,y-5)],p[3]); B.r(x-9,y-16,w+18,2,p[5]); B.l((x-5,y-5,x+w+4,y-5),p[1])
        kx=x+w//2; B.p([(kx-6,y-19),(kx+6,y-19),(kx+4,y-4),(kx-4,y-4)],p[4]); B.l((kx+6,y-19,kx+4,y-4),p[1])
    if box: flowerbox(x-4,y+h-1,w+8,seed)
def flowerbox(x,y,w,seed,c='#8a4a34'):
    R=rng('fb',seed); q=ramp(c); 
    for i in range(w//2): 
        xx=x+R.randint(-1,w-3); yy=y-R.randint(0,8); B.r(xx,yy,4,3,R.choice(['#3f7a48','#2f6040','#6aa352'])); 
    for i in range(w//5):
        xx=x+1+i*5+R.randint(0,2); yy=y-R.randint(2,11); fc=R.choice([['#f0607a','#ffb0b8'],['#f7c548','#fff0a0'],['#f4f0f0','#fff'],['#d85a9a','#f8a8d0']]); B.r(xx,yy,3,3,fc[0]); B.px(xx+1,yy,fc[1])
    B.r(x,y+2,w,10,q[1]); B.r(x+1,y+2,w-2,8,q[3]); B.r(x+1,y+2,w-2,2,q[5])
    for i in range(R.randint(2,4)):
        xx=x+R.randint(3,w-6)
        for j in range(R.randint(2,5)): B.r(xx+(j%2),y+8+j*3,3,2,'#4f8f4c')
def cornice(x,y,w,h,c,dent=True):
    q=ramp(c); B.r(x-4,y,w+8,h,q[3]); B.r(x-4,y,w+8,3,q[5]); B.r(x-4,y+3,w+8,2,q[4]); B.r(x-4,y+h//2,w+8,2,q[2]); B.r(x-4,y+h-1,w+8,1,q[1])
    if dent:
        for i in range(x,x+w-5,12): B.r(i,y+h//2+2,7,h//2-3,q[4]); B.r(i+7,y+h//2+2,1,h//2-3,q[1]); B.r(i,y+h-3,7,1,q[2])
    dark(x,y+h,w,7,.38); dark(x,y+h+7,w,4,.18)
def roof(x,y,w,d,c,rim,seed):
    q=ramp(rim); B.r(x,y,w,d,q[1]); B.a(noise(w-2,d,[c,c,c,mul(c,.93),mul(c,1.06),mul(c,.86)],seed,30),x+1,y)
    B.r(x,y,w,9,q[4]); B.r(x,y,w,2,q[5]); B.r(x,y+9,w,3,q[1]); B.r(x,y,8,d,q[3]); B.r(x,y,2,d,q[5]); B.r(x+w-8,y,8,d,q[2]); B.r(x+w-1,y,1,d,q[0])
    dark(x+8,y+12,w-16,6,.30); dark(x+8,y+18,8,d-18,.28); B.r(x,y+d-7,w,7,q[4]); B.r(x,y+d-7,w,1,q[1])
def ac(x,y,w=44,h=24,dp=16):
    dark(x+w,y+8,12,h+dp-8,.3); q=ramp('#c4c8c4'); B.r(x-1,y-1,w+2,h+dp+2,q[0]); B.r(x,y,w,dp,q[4]); B.r(x,y,w,1,q[5]); B.r(x,y+dp,w,h,q[3]); B.r(x,y+dp,w,1,q[5]); B.r(x+w-2,y+dp,2,h,q[2])
    B.e(x+w//2-9,y+1,19,13,q[1]); B.e(x+w//2-7,y+2,15,10,q[2]); B.l((x+w//2-6,y+7,x+w//2+6,y+7),q[0]); B.l((x+w//2,y+3,x+w//2,y+11),q[0])
    for i in range(y+dp+4,y+dp+h-3,3): B.r(x+4,i,w-8,1,q[1])
    B.r(x+3,y+dp+h,5,2,q[0]); B.r(x+w-8,y+dp+h,5,2,q[0])
def vent(x,y):
    dark(x+9,y+12,8,8,.3); q=ramp('#9aa0a4'); B.r(x,y+5,10,16,q[0]); B.r(x+1,y+5,8,15,q[3]); B.r(x+2,y+5,2,15,q[5]); B.r(x+7,y+5,2,15,q[2]); B.e(x-3,y,16,9,q[0]); B.e(x-2,y+1,14,7,q[4]); B.e(x+1,y+2,6,3,q[5])
def tank(x,y):
    dark(x+50,y+30,22,56,.28)
    for i in(4,24,44): B.r(x+i,y+62,4,26,'#3a2838'); B.r(x+i,y+62,1,26,'#7a5a58')
    B.l((x+6,y+66,x+46,y+86),'#3a2838',2); B.l((x+46,y+66,x+6,y+86),'#3a2838',2)
    q=ramp('#a8693f'); B.r(x-1,y+20,54,46,q[0])
    for i in range(52):
        t=i/51; c=q[4] if .12<t<.3 else q[3] if t<.55 else q[2] if t<.85 else q[1]; B.r(x+i,y+20,1,45,c if i%6 else mix(c,q[0],.45))
    for yy in(27,42,57): B.r(x,y+yy,52,2,'#4a3a48'); B.r(x+7,y+yy,8,1,'#b0a0a0')
    r=ramp('#7a8088'); B.p([(x-4,y+21),(x+26,y-3),(x+55,y+21)],r[0]); B.p([(x-2,y+20),(x+26,y-1),(x+53,y+20)],r[3]); B.p([(x-2,y+20),(x+26,y-1),(x+18,y+20)],r[4]); B.p([(x+53,y+20),(x+26,y-1),(x+38,y+20)],r[2])
def awning(x,y,w,h,a,b,seed=0,out=7,st=12):
    A,C=ramp(a),ramp(b); dark(x+4,y+h+4,w+4,20,.36)
    n=max(1,round(w/st))
    for i in range(n):
        x0=x+w*i/n; x1=x+w*(i+1)/n; q=A if i%2==0 else C
        f=lambda v,t: v+(v-(x+w/2))/(w/2)*out*t
        B.p([(x0,y),(x1-1,y),(f(x1,1)-1,y+h),(f(x0,1),y+h)],q[3]); B.p([(x0,y),(x1-1,y),(f(x1,.35)-1,y+h*.35),(f(x0,.35),y+h*.35)],q[4])
        a0,a1=int(f(x0,1)),int(f(x1,1)); B.r(a0,y+h,a1-a0,6,q[2]); B.e(a0,y+h+1,a1-a0,10,q[2]); B.r(a0,y+h,a1-a0,1,q[1]); 
    B.r(x,y,w,1,A[5]); B.l((x-out,y+h,x,y),A[1]); B.l((x+w+out-1,y+h,x+w-1,y),A[1])
def shop_door(x,y,w,h,c,seed,sign='OPEN',on=True):
    q=ramp(c); B.r(x-3,y-3,w+6,h+3,q[0]); B.r(x-2,y-2,w+4,h+2,q[2]); B.r(x,y,w,h,q[3]); B.r(x,y,w,1,q[5]); B.r(x,y,1,h,q[4]); B.r(x+w-2,y,2,h,q[2])
    I=S(w-14,h-34); I.r(0,0,w,h,'#c99a68'); I.r(0,h-52,w,20,'#8a5a40'); I.r(3,8,8,30,'#a87850'); bulb(I,(w-14)//2,8)
    put_glass(x+7,y+7,I,on,seed); dark(x+7,y+7,w-14,2,.4)
    B.r(x+7,y+h-22,w-14,14,q[2]); B.r(x+8,y+h-21,w-16,12,q[3]); B.r(x+8,y+h-10,w-16,1,q[5])
    B.r(x+w-6,y+h//2,3,9,'#f0c860'); B.r(x+w-6,y+h//2,1,9,'#fff3b8')
    if sign:
        for L in(B,E): L.r(x+w//2-13,y+22,26,11,'#fff4d8' if L is B else '#ffe9b0'); L.o(x+w//2-13,y+22,26,11,'#b03a3a'); L.t(x+w//2+1,y+27,sign,'pix',8,'#b03a3a')
    B.r(x-6,y+h,w+12,4,'#b8b0a8'); B.r(x-6,y+h,w+12,1,'#e8e0d4'); B.r(x-6,y+h+3,w+12,1,'#5a5060')
def shopwin(x,y,w,h,fr,draw,seed,div=2,k=.12):
    q=ramp(fr); B.r(x-5,y-5,w+10,h+10,q[1]); B.r(x-4,y-4,w+8,h+8,q[3]); B.r(x-4,y-4,w+8,1,q[5]); B.r(x-1,y-1,w+2,h+2,q[1])
    I=S(w,h); draw(I); put_glass(x,y,I,True,seed,k); dark(x,y,w,5,.35)
    for i in range(1,div): bars(x+w*i//div-1,y,3,h,q[3]); B.r(x+w*i//div+2,y,1,h,q[1])
def over(fn):
    def g(*a,**k):
        b=np.array(B.i); fn(*a,**k); m=(np.array(B.i)!=b).any(2); e=np.array(E.i); e[m]=0; E.i=Image.fromarray(e); E.d=ImageDraw.Draw(E.i); E.d.fontmode='1'
    return g
awning=over(awning); flowerbox=over(flowerbox)
def lampwall(x,y):
    E.d.rectangle((x-5,y,x+7,y+24),fill=(0,0,0,0))
    q=ramp('#3a3444'); B.r(x,y,3,8,q[3]); B.r(x-3,y+7,9,3,q[2]); B.p([(x-5,y+10),(x+7,y+10),(x+4,y+22),(x-2,y+22)],'#e8d8a8'); B.r(x-3,y+22,9,2,q[1]); E.p([(x-5,y+10),(x+7,y+10),(x+4,y+22),(x-2,y+22)],'#fff0b8'); lit(x+1,y+30,95,85,'#ffb45a',.7)
def quoins(x,y,w,h,c):
    q=ramp(c)
    for i,yy in enumerate(range(y,y+h-10,16)):
        ww=16 if i%2 else 11
        for xx in(x,x+w-ww): B.r(xx,yy,ww,15,q[3]); B.r(xx,yy,ww,1,q[5]); B.r(xx,yy+14,ww,1,q[1]); B.r(xx+ww-1,yy,1,15,q[2])
def pipe(x,y,h,c='#6a7078'):
    q=ramp(c); B.r(x,y,5,h,q[0]); B.r(x+1,y,3,h,q[3]); B.r(x+1,y,1,h,q[5])
    for yy in range(y+30,y+h,70): B.r(x-1,yy,7,4,q[1]); B.r(x-1,yy,7,1,q[4])
def signband(x,y,w,h,c,txt,f,sz,tc,ed='#f0d8a0',glow=True):
    q=ramp(c); B.r(x-2,y-2,w+4,h+4,q[0]); B.r(x,y,w,h,q[3]); B.r(x,y,w,2,q[5]); B.r(x,y+h-3,w,3,q[1]); B.o(x+4,y+4,w-8,h-9,ed); B.t(x+w//2,y+h//2,txt,f,sz,tc,shadow=q[1]); dark(x,y+h+2,w,5,.35)
    if glow: E.t(x+w//2,y+h//2,txt,f,sz,mix(tc,'#ffd070',.35))

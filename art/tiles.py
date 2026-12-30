"""Ground tiles (256 px), small scenery and the vehicle views the sample street did not need."""
from lib import *
from ground import tuft
import props
T=256; N,Ea,So,We=1,2,4,8
def per_noise(w,cols,seed,p=None): return noise(w,w,cols,seed,0,p)
def sheet_grass():
    n=T*3; s=S(n,n); a=np.array(noise(n,n,['#6aa656','#6aa656','#6fab59','#66a154'],5)).astype(float)
    R=np.random.RandomState(8); g=R.rand(12,12); g=np.pad(g,((0,1),(0,1)),'wrap'); big=np.array(Image.fromarray((np.tile(g[:12,:12],(3,3))*255).astype('uint8')).resize((n*3,n*3),Image.BICUBIC))[n:2*n,n:2*n]/255.
    a[...,:3]*=(1-.055*((big+R.rand(n,n)*.18)>.68))[...,None]; s.i=Image.fromarray(a.clip(0,255).astype('uint8')); s.d=ImageDraw.Draw(s.i); s.d.fontmode='1'
    R=rng('grass'); [tuft(s,R.randint(6,n-14),R.randint(8,n-6),R) for _ in range(1500)]
    for _ in range(170): x,y=R.randint(4,n-6),R.randint(4,n-6); s.r(x,y,2,2,R.choice(['#fff8f0','#f8d050','#f0a0c0']))
    return s
def _pave(cols,joint,pw,ph,seed):
    R=np.random.RandomState(seed); yy,xx=np.mgrid[0:T,0:T]; r=yy//ph; xo=(xx+(r%2)*(pw//2))%T; c=xo//pw; C=np.array([hx(k) for k in cols],float)
    a=C[R.randint(0,len(cols),(T//ph+1,T//pw+1))[r,c]]+R.randint(-3,4,(T,T))[...,None]; a[(yy%ph==0)|(xo%pw==0)]+=9; a[(yy%ph==ph-1)|(xo%pw==pw-1)]=hx(joint); return a
PAVE=_pave(['#cfc4b4','#c9bdad','#d5cbbb','#c4b8aa','#cbbfb2'],'#a3968e',32,16,83)
def shift(m,dx,dy): o=np.zeros_like(m); H,W=m.shape; o[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=m[max(0,-dy):H+min(0,-dy),max(0,-dx):W+min(0,-dx)]; return o
def road(mask):
    A,B_=36,220; rd=np.zeros((T,T),bool); rd[A:B_,A:B_]=1
    if mask&N: rd[:A+1,A:B_]=1
    if mask&So: rd[B_-1:,A:B_]=1
    if mask&We: rd[A:B_,:A+1]=1
    if mask&Ea: rd[A:B_,B_-1:]=1
    # pad so that edges continue into the next tile
    P=np.pad(rd,16,'edge'); pv=~P; a=PAVE.copy(); asp=np.array(noise(T,T,['#5b5a6c','#5b5a6c','#5f5e70','#575668','#65647a','#525164'],84+mask,0,[.3,.28,.18,.18,.03,.03]))[...,:3].astype(float); a[rd]=asp[rd]
    def near(k): 
        m=np.zeros_like(P)
        for i in range(1,k+1):
            for dx,dy in((i,0),(-i,0),(0,i),(0,-i)): m|=shift(P,dx,dy)
        return (m&pv)[16:-16,16:-16]
    n7,n6,n1=near(7),near(6),near(1); a[n7]=hx('#b8aca2'); a[n6]=hx('#e2dace'); a[n1]=hx('#f8f2e6')
    top=np.zeros_like(P); sh_=np.zeros_like(P)
    for i in range(1,7): top|=shift(pv,0,i)
    for i in range(1,11): sh_|=shift(pv,0,i)
    lf=np.zeros_like(P)
    for i in range(1,6): lf|=shift(pv,i,0)
    f=lambda m:(m&P)[16:-16,16:-16]
    a[f(sh_)|f(lf)]*=.8; a[f(top)]=hx('#8e8490')
    s=S(T,T); s.i=Image.fromarray(np.dstack([a,np.full((T,T),255)]).clip(0,255).astype('uint8')); s.d=ImageDraw.Draw(s.i); R=rng('road',mask); n=bin(mask).count('1')
    def worn(x,y,w,h,c):
        im=np.array(noise(w,h,[c,c,mul(c,.96)],x+y)); im[np.random.RandomState(x+y+mask).rand(h,w)<.05,3]=0; s.a(Image.fromarray(im),x,y)
    for _ in range(2):
        x,y=R.randint(50,190),R.randint(60,200); p=[(x,y)]
        for j in range(4): p.append((p[-1][0]+R.randint(3,8),p[-1][1]+R.randint(-4,4)))
        s.l([(min(212,u),v) for u,v in p],'#48465a')
    Y='#f0c050'
    if n<=2:
        for o in(-4,2):
            if mask in(N|So,N,So): worn(128+o,0 if mask&N else 128,3,T if n==2 else 128,Y)
            elif mask in(Ea|We,Ea,We): worn(0 if mask&We else 128,128+o,T if n==2 else 128,3,Y)
            elif n==2:
                worn(128+o,0 if mask&N else 128,3,128,Y); worn(0 if mask&We else 128,128+o,128,3,Y)
    else:
        for k in range(7):
            q=46+k*24
            if mask&We: worn(5,q,26,13,'#ece8e2')
            if mask&Ea: worn(T-31,q,26,13,'#ece8e2')
            if mask&N: worn(q,5,13,26,'#ece8e2')
            if mask&So: worn(q,T-31,13,26,'#ece8e2')
        x,y=110,118; s.e(x,y,34,20,'#3a384c'); s.e(x+1,y+1,32,17,'#7a7888'); [s.r(x+7+i*5,y+6+j*4,3,2,'#4a485c') for i in range(4) for j in range(2)]
    return s
def smooth(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def water(mask,corner=None):
    yy,xx=np.mgrid[0:T,0:T].astype(float); wv=lambda t:18+5*np.sin(t/T*4*math.pi)+2*np.sin(t/T*10*math.pi); D=np.full((T,T),400.)
    if corner is None:
        for bit,d in((N,yy-wv(xx)),(So,T-1-yy-wv(xx)),(We,xx-wv(yy)),(Ea,T-1-xx-wv(yy))):
            if mask&bit: D=smooth(D,d,70.) if D.min()<399 else d
    else:
        cx,cy=(0 if 'w' in corner else T-1),(0 if 'n' in corner else T-1); D=np.hypot(xx-cx,yy-cy)-19
    a=np.zeros((T,T,4)); w=np.array(noise(T,T,['#3f8fb0','#3f8fb0','#4394b4','#3c8aaa'],mask+3)).astype(float); a[:]=w
    a[D<34,:3]=a[D<34,:3]*.5+np.array(hx('#6ac0cc'))*.5; foam=(D<9)&(D>5); a[foam,:3]=hx('#d8f4f0'); a[D<=5]=(*hx('#e0cba0'),255); a[(D<=1)]=(*hx('#c4ae86'),255); a[(D<-10)]=(0,0,0,0)
    if corner: a[D>34]=0
    s=S(T,T); s.i=Image.fromarray(a.clip(0,255).astype('uint8')); s.d=ImageDraw.Draw(s.i)
    if not corner:
        R=rng('water',mask)
        for _ in range(26): 
            x,y=R.randint(10,220),R.randint(10,246)
            if D[y,min(255,x+20)]>12 and D[y,x]>12: s.r(x,y,R.randint(8,22),2,R.choice(['#6ab4cc','#8accd8','#357f9f']))
    return s
def lot(kind):
    s=S(T,T)
    if kind=='c': a=_pave(['#c8beb2','#c2b7aa','#cec5ba'],'#a3988e',32,32,9)
    elif kind=='i': a=np.array(noise(T,T,['#8a8890','#868490','#8e8c96'],4))[...,:3].astype(float); a[127:129]*=.85; a[:,127:129]*=.85
    s.i=Image.fromarray(np.dstack([a,np.full((T,T),255)]).clip(0,255).astype('uint8')); s.d=ImageDraw.Draw(s.i); return s
def bed(s,x,y,w,h,cols,seed):
    s.e(x,y,w,h,'#6a4438'); s.e(x+2,y,w-4,h-4,'#8a5a44'); R=rng('bed',seed)
    for _ in range(w*h//40): t=R.uniform(0,6.28); d=math.sqrt(R.random())*.9; X=int(x+w/2+d*(w/2-6)*math.cos(t)); Y=int(y+h/2-3+d*(h/2-5)*math.sin(t)); s.l((X,Y+4,X,Y),'#3f7f48',2); s.r(X-1,Y-2,4,4,R.choice(cols)); s.px(X,Y-1,'#ffe890')
def pond_fountain(s,cx,cy,k=1):
    q=ramp('#d8cfc4'); w=ramp('#4fa8c0'); s.e(cx-82,cy-32,164,84,q[0]); s.e(cx-81,cy-31,162,78,q[2]); s.e(cx-81,cy-33,162,72,q[4]); s.e(cx-71,cy-27,142,60,q[1]); s.e(cx-70,cy-23,140,56,w[3]); R=rng('w')
    for _ in range(46): t=R.uniform(0,6.28); d=math.sqrt(R.random())*.86; s.r(int(cx+64*d*math.cos(t))-5,int(cy+5+24*d*math.sin(t)),R.randint(5,12),1,R.choice([w[4],w[5],w[2]]))
    s.r(cx-10,cy-26,20,34,q[2]); s.r(cx-10,cy-26,6,34,q[4]); s.e(cx-37,cy-42,74,30,q[0]); s.e(cx-36,cy-42,72,27,q[4]); s.e(cx-30,cy-39,60,18,w[3]); s.e(cx-20,cy-37,38,8,w[4]); s.r(cx-5,cy-66,10,34,q[2]); s.r(cx-5,cy-66,3,34,q[4]); s.e(cx-9,cy-72,18,11,q[4])
def park(kind):
    s=S(T,T); g=sheet_grass_.i.crop((0,0,T,T)); s.a(g); GR=['#e0cba0','#dac59a','#e6d2aa','#d0ba90']
    if kind=='garden':
        s.a(noise(T,40,GR,3),0,150); s.r(0,149,T,1,'#a8956c'); s.r(0,190,T,2,'#4f8a48'); bed(s,26,204,92,38,['#f0607a','#ffc0c8','#fff'],1); bed(s,140,204,92,38,['#f7c548','#fff0a0','#f08a3c'],2); bed(s,82,98,96,36,['#b070d0','#e0b0f0','#fff'],3)
        for n,x,y in(('bench',56,152),('bench',206,152)): p=props.SP[n]; s.a(p['i'],x-p['ax'],y-p['ay'])
    if kind=='play':
        s.e(20,96,216,136,'#c8a868'); s.e(22,96,212,132,'#e8cf94'); R=rng('sand'); [s.r(R.randint(50,200),R.randint(110,214),3,2,'#d4b878') for _ in range(120)]
        # swings
        for x in(56,140): s.l((x,176,x+10,92),'#8a2f3a',5); s.l((x+20,176,x+10,92),'#d8503c',5)
        s.r(64,90,90,6,'#d8503c'); s.r(64,90,90,2,'#ff9a80')
        for x in(84,114): s.r(x,96,1,52,'#4a4458'); s.r(x+16,96,1,52,'#4a4458'); s.r(x-1,148,19,4,'#3f7a9c')
        # slide
        s.r(178,112,5,72,'#3f7a9c'); s.r(196,112,5,72,'#3f7a9c'); [s.r(178,122+i*12,22,3,'#8ac0d8') for i in range(5)]; s.p([(174,108),(204,108),(168,206),(140,206)],'#8a6a20'); s.p([(177,108),(200,108),(164,203),(144,203)],'#f7c548'); s.p([(177,108),(182,108),(149,203),(144,203)],'#fff0a0')
        # spring horse
        s.r(96,206,4,12,'#4a4458'); s.e(82,192,32,16,'#4fa098'); s.e(106,182,14,16,'#4fa098'); s.r(114,188,2,2,'#1a1028')
    if kind=='plaza':
        P=_pave(['#dcb088','#d4a67e','#e2ba94','#cc9c78'],'#a87a62',32,16,87); s.i=Image.fromarray(np.dstack([P,np.full((T,T),255)]).clip(0,255).astype('uint8')); s.d=ImageDraw.Draw(s.i); s.o(0,0,T,T,'#eadcc8'); pond_fountain(s,128,140)
        for x in(8,200): bed(s,x,206,48,34,['#f0607a','#f7c548','#fff'],x)
    return s
def sign(c,kind):
    s=S(70,84); q=ramp(c); s.r(33,40,6,42,'#4a3038'); s.r(33,40,2,42,'#a87a60'); s.r(6,4,58,42,q[0]); s.r(8,6,54,38,q[3]); s.r(8,6,54,2,q[5]); w='#fff6e0'
    if kind=='r': s.p([(20,25),(35,11),(50,25)],w); s.r(24,25,22,14,w); s.r(32,30,6,9,q[2])
    if kind=='c': s.r(23,20,24,19,w); s.d.arc((27,10,42,28),180,360,fill=hx(w),width=3); s.r(27,25,16,3,q[2])
    if kind=='i': s.p([(18,38),(18,24),(27,16),(27,24),(36,16),(36,24),(45,16),(45,38)],w); s.r(46,12,5,26,w); [s.r(22+i*8,29,4,4,q[2]) for i in range(3)]
    return s
def pole():
    s=S(80,190); q=ramp('#7a5640'); s.r(36,10,9,178,q[0]); s.r(37,10,7,177,q[3]); s.r(37,10,2,177,q[5]); s.r(8,22,64,7,q[0]); s.r(9,23,62,5,q[3]); s.r(9,23,62,1,q[5]); [s.r(x,14,6,9,'#8ad0c8') or s.r(x,14,6,2,'#e0fff8') for x in(10,30,46,64)]; return s
def rail(v):
    c=ramp('#a84a40')
    if v: s=S(10,T+26); s.r(1,0,7,T+26,c[0]); s.r(2,0,5,T+25,c[3]); s.r(2,0,1,T+25,c[5]); [s.r(1,y,7,3,c[1]) for y in range(8,T+20,32)]; return s
    s=S(T,34); [s.r(x,8,5,24,c[1]) or s.r(x,8,2,24,c[4]) for x in range(6,T,25)]; s.r(0,4,T,6,c[0]); s.r(0,5,T,4,c[3]); s.r(0,5,T,1,c[5]); s.r(0,20,T,3,c[2]); return s
def fire(f):
    s=S(110,130); R=rng('fire',f)
    for c,k in(('#c8302e',1.),('#f0702c',.78),('#f8b83c',.54),('#fff0b0',.28)):
        for i in range(5):
            x=55+(i-2)*19*k+math.sin(f*1.6+i*2)*5; h=(108-abs(i-2)*26)*k*(.82+.18*math.sin(f*1.57+i*1.9)); w=17*k+3; tip=x+math.sin(f*1.57+i)*9; s.p([(x-w,126),(x-w*.8,126-h*.4),(tip,126-h),(x+w*.8,126-h*.35),(x+w,126)],c); s.e(int(x-w),int(126-h*.45),int(2*w),int(h*.45+3),c)
    return s
def smoke(i):
    n=(26,38,50)[i]; s=S(n+4,n+4); q=['#b8b4bc','#cac6cc','#dcd8dc'][i]; R=rng('sm',i)
    for _ in range(7): r=R.randint(n//5,n//3); x,y=R.randint(r,n-r),R.randint(r,n-r); s.e(x-r+1,y-r+3,2*r,2*r,mul(q,.86)); s.e(x-r+1,y-r,2*r,2*r-1,q)
    return s
# ---- vehicles seen from the front (D, driving toward us) and from behind (U)
def fbcar(c,back,kind='car',top=None,sk='#c88a60',hair='#3a2430'):
    w=60; h=78 if kind=='car' else 92; s,e=S(w+6,h+4),S(w+6,h+4); q=ramp(c); x=3; cb=h-40
    for X in(x+4,x+w-17): s.r(X,h-14,13,16,'#1c1828')
    s.part(lambda d:(d.rounded_rectangle((x,cb,x+w-1,h-7),6,fill=255),d.polygon([(x+5,cb+4),(x+12,cb-26),(x+w-13,cb-26),(x+w-6,cb+4)],fill=255)),q,1,3)
    s.p([(x+12,cb-26),(x+17,cb-36),(x+w-18,cb-36),(x+w-13,cb-26)],q[0]); s.p([(x+13,cb-27),(x+18,cb-35),(x+w-19,cb-35),(x+w-14,cb-27)],q[4]); s.r(x+18,cb-35,w-36,1,q[5])
    g=[(x+11,cb-2),(x+16,cb-22),(x+w-17,cb-22),(x+w-12,cb-2)]; s.p(g,'#2c3a50')
    if not back: s.e(x+31,cb-18,13,15,sk); s.e(x+30,cb-20,15,8,hair); s.r(x+34,cb-10,2,3,'#1a1020'); s.r(x+39,cb-10,2,3,'#1a1020'); s.r(x+28,cb-4,18,3,'#4a4458')
    s.l([(x+17,cb-4),(x+25,cb-21)],'#8fb8c8',3); s.p([(x+3,cb+8),(x+9,cb-1),(x+w-10,cb-1),(x+w-4,cb+8)],q[4]); s.r(x+9,cb-1,w-18,1,q[5]); s.r(x+2,cb+9,w-4,1,q[1])
    if back:
        for X in(x+3,x+w-15): s.r(X,cb+13,12,8,'#d8303a'); s.r(X,cb+13,12,2,'#ff8a80'); e.r(X,cb+13,12,8,'#ff5048')
        s.r(x+20,cb+14,20,9,'#fff4d8'); s.t(x+36,cb+18,'PLUM','pix',8,'#4a3a48') if 0 else s.r(x+23,cb+17,14,3,'#6a5a68')
    else:
        for X in(x+4,x+w-16): s.r(X,cb+12,12,10,'#fff4c8'); s.o(X-1,cb+11,14,12,q[0]); e.r(X,cb+12,12,10,'#fffbe0')
        s.r(x+20,cb+13,w-40,9,q[0]); [s.r(x+22+i*4,cb+14,2,7,'#8a8e9a') for i in range(5)]
    s.r(x+1,h-13,w-2,6,'#b8bcc8'); s.r(x+1,h-13,w-2,1,'#fff'); s.r(x+1,h-8,w-2,1,'#5a5868')
    if top=='TAXI':
        for L,a in((s,'#fff2c0'),(e,'#ffe890')): L.r(x+w//2-19,cb-45,38,13,'#3a2a20'); L.r(x+w//2-18,cb-44,36,11,a); L.t(x+w//2+1,cb-39,'TAXI','slab',10,'#3a2020')
        [s.r(x+2+i*6,cb+24,6,3,'#1f1c2c' if i%2 else '#fff8e4') for i in range(9)]
    if top=='POL':
        for L in(s,e): L.r(x+w//2-18,cb-42,17,7,'#f0483c'); L.r(x+w//2+1,cb-42,17,7,'#4a8af0')
        s.r(x+2,cb+24,w-4,3,'#28406a')
    return s,e
def fbbig(kind,back):
    w,h=(104,142) if kind=='bus' else (96,136); s,e=S(w+6,h+4),S(w+6,h+4); q=ramp('#2f8f9a' if kind=='bus' else '#d8342e'); x=3
    for X in(x+8,x+w-24): s.r(X,h-14,16,16,'#1c1828')
    s.part(lambda d:d.rounded_rectangle((x,22,x+w-1,h-8),7,fill=255),q,1,4); s.p([(x+2,28),(x+9,4),(x+w-10,4),(x+w-3,28)],q[0]); s.p([(x+3,28),(x+10,5),(x+w-11,5),(x+w-4,28)],'#e8f0ec' if kind=='bus' else '#c4ccd4')
    if kind=='bus':
        s.r(x+14,32,w-28,12,'#1c1828'); [L.t(x+w//2,38,'12 CITY LOOP','pix',8,'#ffb040') for L in(s,e)]; s.r(x+8,48,w-16,40,'#1c2436'); s.r(x+9,49,w-18,38,'#4a7088'); e.r(x+9,49,w-18,38,'#ffe6a8' if back else '#6a8a90')
        if not back: s.e(x+62,58,17,19,'#b97a50'); s.r(x+60,54,21,8,'#28406a'); s.r(x+56,76,28,11,'#38558c')
        s.l((x+16,84,x+32,51),'#a8ccd4',3); s.r(x+1,94,w-2,12,'#f4ecd8')
    else:
        s.r(x+8,32,w-16,34,'#1c2436'); s.r(x+9,33,w-18,32,'#3a566c' if not back else '#c0c6ce'); s.l((x+16,62,x+30,35),'#8fb8c8',3)
        if back: [s.r(x+9,33+i*5,w-18,1,'#8a90a0') for i in range(7)]; s.r(x+30,2,6,100,'#e8eef0'); s.r(x+60,2,6,100,'#e8eef0'); [s.r(x+30,8+i*11,36,3,'#c4ccd4') for i in range(9)]
        else: s.e(x+58,42,14,15,'#b97a50'); s.p([(x+54,46),(x+58,37),(x+72,37),(x+77,47)],'#f4c838'); s.r(x+52,57,26,8,'#d8a850')
        for L in(s,e): L.r(x+16,8,26,9,'#f0483c'); L.r(x+w-42,8,26,9,'#4a8af0')
        s.r(x+1,78,w-2,9,'#f4d048'); [s.p([(x+4+i*14,87),(x+10+i*14,78),(x+15+i*14,78),(x+9+i*14,87)],'#fff8e0') for i in range(6)]
    for X in(x+6,x+w-20): 
        c='#d8303a' if back else '#fff4c8'; s.r(X,h-34,14,11,c); s.o(X-1,h-35,16,13,q[0]); e.r(X,h-34,14,11,'#ff5048' if back else '#fffbe0')
    s.r(x,h-16,w,7,'#b8bcc8'); s.r(x,h-16,w,1,'#fff'); return s,e
def policecar():
    for d in(0,1):
        f=d==1; s,e,q,X,wx,wl,top=props.carbody(150,'#e8ecf0','sedan',f,1); s.r(X(.02),wl+13,int(150*.95),8,'#28406a'); m=lambda v:s.w-1-v if f else v
        for w_ in wx: s.d.pieslice((w_-17,59,w_+17,95),180,360,fill=hx(q[0])); s.r(w_-17,82,34,14,(0,0,0,0)); s.r(w_-17,80,34,2,'#1c1828')
        if f: props.mirror(s,e)
        cx=m(X(.46)); [ (L.r(cx-18,top-8,17,8,'#f0483c'),L.r(cx+1,top-8,17,8,'#4a8af0')) for L in(s,e)]; s.t(m(X(.36)),wl+18,'POLICE','slab',10,'#fff'); props.fin('cop'+'RL'[d],s,e,wx,f)
def allveh():
    "name -> (sprite, glow, ax, ay) with wheels painted on"
    props.lamp(); props.smalls(); props.cars(); policecar(); o={}
    for n,v in props.VEH.items():
        if n[-1]=='P': continue
        p=props.SP[n]; s=S(p['i'].width,p['i'].height); s.a(p['i']); r=v['r']
        for w in v['wheels']: wh=props.SP['w%d_0'%r]['i']; s.a(wh,w-r,p['ay']-2*r)
        o[n]=(s.i,p['e'],p['ax'],p['ay'])
    cols=dict(car0='#3f8fa8',car1='#d8584a',car2='#e8e4dc',car3='#5a7a58',car4='#7a5a9c',taxi='#f5b82e',cop='#e8ecf0',van='#f4e6cc')
    sk=['#c88a60','#f0c39c','#7a4a34']
    for i,(n,c) in enumerate(cols.items()):
        for b,t in((0,'D'),(1,'U')): s,e=fbcar(c,b,'car' if n!='van' else 'van',{'taxi':'TAXI','cop':'POL'}.get(n),sk[i%3],['#3a2430','#d8a850','#20202c'][i%3]); o[n+t]=(s.i,e.i,s.w//2,s.h-3)
    for n in('bus','engine'):
        for b,t in((0,'D'),(1,'U')): s,e=fbbig(n,b); o[n+t]=(s.i,e.i,s.w//2,s.h-3)
    return o
import ground
_t=ground.tuft
def tuft(s,x,y,R,c=('#4f9450','#7ab860','#3a7a48')):
    for i in range(R.randint(2,4)): s.l((x+i*2,y,x+i*2+R.randint(-2,2),y-R.randint(3,6)),R.choice(c))
sheet_grass_=sheet_grass()

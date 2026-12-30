from lib import *
from ground import bush
SP={}   # name -> dict(i=S, e=S|None, ax, ay)
def add(n,s,ax,ay,e=None): SP[n]=dict(i=s.i,e=e.i if e else None,ax=ax,ay=ay)
def box(s,x,y,w,h,c,top=0,tc=None):
    q=ramp(c); s.r(x-1,y-top-1,w+2,h+top+2,q[0]); s.r(x,y,w,h,q[3]); s.r(x,y,2,h,q[4]); s.r(x+w-3,y,3,h,q[2]); s.r(x,y+h-2,w,2,q[2])
    if top: t=ramp(tc or c); s.r(x,y-top,w,top,t[4]); s.r(x,y-top,w,1,t[5])
    s.r(x,y,w,1,q[5])
def tree(n,c,seed,sz=1.,fl=None):
    s=S(200,250); cx=100; b=ramp('#7a5040'); R=rng('t',seed)
    s.p([(cx-9,238),(cx-5,150),(cx+6,150),(cx+9,238),(cx+15,243),(cx-15,243)],b[0]); s.p([(cx-7,238),(cx-4,150),(cx+4,150),(cx+7,238),(cx+11,241),(cx-11,241)],b[3]); s.p([(cx+1,238),(cx+1,150),(cx+4,150),(cx+7,238),(cx+11,241)],b[2]); s.l((cx-5,236,cx-3,160),b[4],2)
    for i in range(14): y=R.randint(160,234); s.r(cx-3+R.randint(0,6),y,1,R.randint(3,7),b[1])
    s.l((cx,172,cx-34,130),b[1],6); s.l((cx,168,cx+34,126),b[1],6); s.l((cx-1,171,cx-34,129),b[3],3)
    k=sz
    for bx,by,bw,bh in((cx-86,84,92,74),(cx-6,88,90,72),(cx-66,36,120,86),(cx-40,8,84,76),(cx-54,84,108,80)): bush(s,cx+(bx-cx)*k,by,bw*k,bh*k,c,(seed,bx),fl)
    add(n,s,cx,240)
def lamp():
    s,e=S(60,200),S(60,200); q=ramp('#3a4a58'); x=30
    s.r(x-8,184,17,10,q[0]); s.r(x-7,185,15,8,q[3]); s.r(x-7,185,15,2,q[5]); s.r(x-5,172,11,13,q[0]); s.r(x-4,173,9,12,q[3]); s.r(x-4,173,3,12,q[5])
    s.r(x-3,46,7,128,q[0]); s.r(x-2,46,5,128,q[3]); s.r(x-2,46,2,128,q[5]); s.r(x-5,120,11,5,q[0]); s.r(x-4,121,9,3,q[4]); s.r(x-6,46,13,4,q[0]); s.r(x-5,47,11,2,q[4])
    s.p([(x-13,16),(x+13,16),(x+7,46),(x-7,46)],q[0])
    for L,c in((s,'#f2e8c4'),(e,'#fff2bc')): L.p([(x-11,18),(x+11,18),(x+6,44),(x-6,44)],c); L.p([(x-7,20),(x-3,20),(x-3,42),(x-4,42)],'#ffffff'); L.r(x,18,1,27,q[1])
    s.p([(x-16,17),(x+16,17),(x+5,5),(x-5,5)],q[0]); s.p([(x-13,15),(x+13,15),(x+4,6),(x-4,6)],q[3]); s.p([(x-13,15),(x-4,15),(x,6),(x-4,6)],q[5]); s.r(x-2,0,5,6,q[0]); s.r(x-1,1,2,4,q[5])
    # banner
    s.r(x+4,62,18,2,q[0]); s.r(x+6,64,16,38,'#c8503f'); s.p([(x+6,102),(x+22,102),(x+22,108),(x+14,102),(x+6,108)],'#c8503f'); s.r(x+6,64,16,1,'#ff9a80'); s.r(x+19,64,3,38,'#94303a'); s.e(x+9,74,10,10,'#ffe0a0'); s.r(x+9,90,10,2,'#ffe0a0')
    add('lamp',s,30,192,e)
def smalls():
    s=S(24,40); q=ramp('#d8403a'); s.r(5,34,15,5,q[0]); s.r(6,35,13,3,q[3]); s.r(7,13,11,23,q[0]); s.r(8,13,9,22,q[3]); s.r(8,13,3,22,q[5]); s.r(14,13,3,22,q[2]); s.e(6,4,13,14,q[0]); s.e(7,5,11,12,q[3]); s.r(9,6,4,3,q[5]); s.r(4,13,17,3,q[0]); s.r(5,13,15,2,q[4]); s.r(10,1,5,5,q[1]); s.e(8,19,9,9,q[0]); s.e(9,20,7,7,'#e8d8b0'); s.r(2,20,5,6,q[0]); s.r(3,21,3,4,q[4]); s.r(18,20,5,6,q[0]); s.r(18,21,3,4,q[2]); add('hydrant',s,12,38)
    s=S(40,58); q=ramp('#3a6aa8'); [s.r(xx,48,5,9,q[0]) for xx in(6,29)]; s.r(3,14,34,36,q[0]); s.e(3,2,34,26,q[0]); s.e(4,3,32,24,q[3]); s.r(4,15,32,34,q[3]); s.r(4,15,3,34,q[4]); s.r(31,14,5,35,q[2]); s.e(8,5,20,8,q[5]); s.r(9,15,22,3,q[0]); s.r(9,18,22,3,q[4]); s.r(10,26,20,14,'#f4f0e4'); s.t(20,33,'MAIL','pix',8,q[2]); add('mail',s,20,56)
    s=S(36,52); q=ramp('#5a6a70'); s.r(4,12,28,38,q[0]); s.r(5,13,26,36,q[3]); [s.r(7+i*5,16,2,32,q[1]) for i in range(5)]; [s.r(5+i*5,16,2,32,q[4]) for i in range(5)]; s.e(2,3,32,14,q[0]); s.e(3,4,30,12,q[4]); s.e(9,6,18,7,q[0]); add('bin',s,18,49)
    # bench front & back facing
    for n in('bench','benchb'):
        s=S(96,54); w=ramp('#b87a48'); m='#2f3444'
        for xx in(8,82): s.r(xx,30,5,22,m); s.r(xx-2,50,9,3,m); s.r(xx,6,4,26,m); s.r(xx,30,1,20,'#6a7488')
        for i in range(3): s.r(3,5+i*8,90,7,w[0]); s.r(3,5+i*8,90,6,w[3]); s.r(3,5+i*8,90,1,w[5]); s.r(3,10+i*8,90,1,w[2]); [s.r(11,7+i*8,2,2,m) or s.r(84,7+i*8,2,2,m)]
        if n=='bench':
            for i in range(3): s.r(2,28+i*4,92,4,w[1]); s.r(2,28+i*4,92,3,w[4])
            s.r(2,39,92,4,w[2]); s.r(2,43,92,1,w[0])
        add(n,s,48,50)
    # planter
    s=S(70,64); bush(s,6,4,58,40,'#4f9a50',5,['#f0607a','#ffd0d8','#fff']); q=ramp('#c8795a'); s.p([(6,34),(63,34),(58,61),(11,61)],q[0]); s.p([(7,35),(62,35),(57,60),(12,60)],q[3]); s.p([(50,35),(62,35),(57,60),(49,60)],q[2]); s.r(4,32,62,7,q[0]); s.r(5,33,60,5,q[4]); s.r(5,33,60,1,q[5]); add('planter',s,35,59)
    # cafe table with umbrella
    s=S(110,130); q=ramp('#e8925a'); C=ramp('#f6ead0')
    for xx in(12,80): # chairs
        s.r(xx,92,18,4,'#2f3444'); s.r(xx+1,96,2,24,'#2f3444'); s.r(xx+15,96,2,24,'#2f3444'); b=xx if xx<50 else xx+15; s.r(b,72,3,22,'#2f3444'); s.r(xx+1,90,16,3,'#d8a060')
    s.r(53,28,4,92,'#e8dcc8'); s.r(53,28,1,92,'#fff'); s.r(56,28,1,92,'#8a7a78'); s.e(41,114,29,9,'#4a4458'); s.e(32,82,46,15,'#2a2438'); s.e(32,80,46,14,'#f4ece0'); s.e(36,82,36,8,'#fff'); s.e(41,82,9,5,'#c8d8dc'); s.r(42,78,6,6,'#d8503c'); s.e(60,82,12,5,'#c8d8dc'); s.e(62,79,8,6,'#d89a48')
    top=(55,6)
    for i in range(6): x0,x1=4+i*17,4+(i+1)*17; c=q if i%2 else C; y=lambda v:46+int(5*(1-((v-55)/51)**2)); s.p([top,(x0,y(x0)),(x1,y(x1))],c[3] if i<4 else c[2]); s.p([(x0,y(x0)),(x1,y(x1)),(x1-1,y(x1)+6),(x0+8,y((x0+x1)/2)+9),(x0+1,y(x0)+6)],c[2] if i<4 else c[1])
    s.l((55,6,4,46),C[5]); s.e(52,2,7,7,'#c8503f'); add('cafe',s,55,119)
    # fruit crates
    s=S(100,56); R=rng('fruit')
    for j,(xx,c) in enumerate(((2,'#e84a3c'),(34,'#f29a30'),(66,'#8ac048'))):
        w=ramp('#c89860'); s.r(xx,30,31,24,w[0]); s.r(xx+1,31,29,22,w[2]); [s.r(xx+1,31+i*7,29,5,w[3]) or s.r(xx+1,31+i*7,29,1,w[5]) for i in range(3)]; s.p([(xx,30),(xx+4,14),(xx+27,14),(xx+30,30)],w[1]); q=ramp(c)
        for yy in range(3):
            for k in range(4): X=xx+2+k*7-(yy%2)*1; Y=13+yy*6; s.e(X,Y,8,8,q[1]); s.e(X,Y,7,7,q[3]); s.r(X+1,Y+1,3,2,q[5]); 
        s.r(xx+8,36,15,10,'#fff6dc'); s.t(xx+16,41,['2','3','2'][j],'pix',8,'#a83a3a')
    add('crates',s,50,53)
    s=S(40,56); q=ramp('#6a4438'); s.p([(6,3),(34,3),(38,54),(2,54)],q[0]); s.p([(8,5),(32,5),(35,50),(5,50)],q[4]); s.p([(10,8),(30,8),(32,44),(8,44)],'#2c3a40'); s.t(20,15,'MENU','pix',8,'#f4e8c0'); s.l((12,24,27,24),'#e88a7a'); s.l((11,30,24,30),'#8ad0c0'); s.l((11,36,28,36),'#f0d070'); add('aboard',s,20,53)
    # book cart
    s=S(70,60); w=ramp('#8a5a40'); s.r(3,14,64,34,w[0]); s.r(4,15,62,32,w[3]); s.r(4,15,62,2,w[5])
    R=rng('cart')
    for y in(18,33):
        s.r(6,y,58,13,'#3a2430'); x=7
        while x<61: ww=R.choice([3,4,4]); hh=R.randint(8,12); c=R.choice(['#c9503f','#3f7a8c','#e0b050','#5f8c50','#e8dcc0','#7a5a9c']); s.r(x,y+13-hh,ww,hh,c); s.r(x,y+13-hh,1,hh,mix(c,'#fff',.4)); x+=ww+1
    [s.e(xx,46,12,12,'#2a2438') or s.e(xx+3,49,6,6,'#a0a0b0') for xx in(8,50)]; s.r(16,2,38,13,'#fff4d8'); s.o(16,2,38,13,w[1]); s.t(36,8,'USED','pix',8,'#a83a3a'); add('bookcart',s,35,56)
    # bikes in rack
    s=S(110,56); 
    for i,c in enumerate(('#e8583f','#3f9a9a')):
        x=6+i*44; q=ramp(c)
        for wx in(x,x+32): s.d.ellipse((wx,26,wx+24,50),outline=hx('#2a2438'),width=3); s.d.ellipse((wx+4,30,wx+20,46),outline=hx('#b8b8c4')); s.r(wx+11,37,3,3,'#e0e0e8')
        s.l((x+12,38,x+20,20,x+38,20,x+27,38,x+12,38),q[1],4); s.l((x+12,37,x+20,19,x+38,19,x+27,37,x+12,37),q[4],2); s.l((x+27,38,x+18,14),q[3],2); s.r(x+12,11,13,4,'#3a2430'); s.l((x+44,38,x+37,12),q[3],2); s.r(x+34,9,11,3,'#3a2430')
    s.r(48,30,3,24,'#8a90a0'); s.r(4,53,100,2,'#8a90a0'); add('bikes',s,55,52)
    # parking meter
    s=S(18,56); s.r(7,20,4,35,'#4a5064'); s.r(7,20,1,35,'#9aa0b4'); q=ramp('#7a8898'); s.e(2,2,14,14,q[0]); s.r(2,8,14,14,q[0]); s.e(3,3,12,12,q[4]); s.r(3,9,12,12,q[3]); s.r(5,6,8,5,'#d8f0c8'); s.r(7,14,4,1,q[0]); add('meter',s,9,54)
    # flower kiosk
    s,e=S(170,190),S(170,190); w=ramp('#4f9a8a'); x=12
    s.r(x-2,60,150,122,w[0]); s.r(x,62,146,118,w[3]); s.r(x+6,66,134,62,'#5a3a40')
    for L,c in((s,'#e8c890'),(e,'#ffdc98')): L.r(x+8,68,130,58,c)
    R=rng('kiosk')
    for L in(s,e):
        R=rng('kiosk')
        for sy in(88,112):
            L.r(x+8,sy+12,130,3,'#8a5a40')
            for i in range(9):
                X=x+12+i*14; c=R.choice([['#f0607a','#ffc0c8'],['#f7c548','#fff4b0'],['#f8f4f0','#f0d0e0'],['#b070d0','#e0b8f0'],['#f08a3c','#ffd098']])
                if sy==88 and 3<=i<=5: continue
                L.r(X,sy+4,9,8,'#a8b4b8'); L.r(X,sy+4,2,8,'#e0e8e8')
                for k in range(9): L.r(X+R.randint(-1,8),sy-8+R.randint(0,10),4,4,R.choice(c)) or L.r(X+R.randint(0,7),sy+R.randint(-3,3),2,2,'#4f8f48')
        # florist
        L.e(x+58,95,30,40,'#d8503c'); L.r(x+62,109,22,20,'#f4e8d0'); L.e(x+63,77,20,24,'#a86a48'); L.e(x+61,73,24,15,'#2a2030'); L.e(x+68,69,11,9,'#2a2030'); L.r(x+68,88,2,3,'#2a1830'); L.r(x+76,88,2,3,'#2a1830'); L.r(x+70,95,6,1,'#7a3030'); L.r(x+71,96,4,1,'#fff')
        L.r(x+8,126,130,10,'#5a3a40')
        L.r(x+8,124,130,2,'#8a5a40')
    s.r(x-4,126,154,8,w[0]); s.r(x-3,127,152,5,'#f4e4c4'); s.r(x-3,127,152,1,'#fff')
    for i in range(6): s.o(x+4+i*24,140,20,34,w[1]); s.r(x+5+i*24,141,18,1,w[5])
    for i in range(12): c=ramp('#f4ecd8') if i%2 else ramp('#e0607a'); X=x-8+i*13.5; s.p([(X+4 if i<6 else X-2,36),(X+15 if i<6 else X+11,36),(X+13,64),(X,64)],c[3]); s.r(int(X),64,14,4,c[2]); s.e(int(X),62,14,11,c[2]); s.r(int(X)+3,36,9,5,c[4])
    s.r(x+18,12,110,26,w[0]); s.r(x+19,13,108,24,'#fff4dc'); s.t(x+73,24,'Fresh Flowers','script',15,'#b83a5a'); e.r(x+19,13,108,24,'#ffeec0'); e.t(x+73,24,'Fresh Flowers','script',15,'#b83a5a')
    for i,c in enumerate((['#f0607a','#ffc0c8'],['#f7c548','#fff4b0'],['#b070d0','#e0b8f0'])):
        X=[2,20,134][i]; s.r(X,166,16,18,'#5a6a78'); s.r(X+1,166,14,17,'#a8b8c0'); s.r(X+2,166,3,17,'#e4ecf0'); [s.r(X+R.randint(-1,13),146+R.randint(0,17),4,4,R.choice(c+['#4f8f48'])) for _ in range(34)]
    add('kiosk',s,85,180,e)
def wheel(r,a,c='#c4c8d0'):
    n=2*r+1; s=S(n+2,n+2); s.e(0,0,n,n,'#1c1828'); s.e(1,1,n-2,n-2,'#343044'); s.e(5,5,n-10,n-10,'#1c1828'); s.e(6,6,n-12,n-12,c); s.e(7,7,n-14,n-14,mix(c,'#fff',.35))
    for i in range(5): t=a+i*1.2566; s.l((r+math.cos(t)*3,r+math.sin(t)*3,r+math.cos(t)*(r-7),r+math.sin(t)*(r-7)),'#5a5868',2)
    s.e(r-2,r-2,5,5,'#e8ecf0'); return s
VEH={}
def veh(n,s,e,wheels,r,base,flip,heads):
    VEH[n]=dict(wheels=[int(w) for w in wheels],r=r,base=base,heads=heads); add(n,s,s.w//2,base,e)
NOBODY=[0]
def carbody(L,c,kind,flip,seed=0):
    "side view, nose to the right; roof and bonnet tops show because of the tilt"
    s,e=S(L+12,96),S(L+12,96); q=ramp(c); g=ramp('#5a8aa4'); x0=6; X=lambda f:int(x0+f*L)
    fr=dict(sedan=(.20,.30,.62,.76),hatch=(.04,.10,.62,.78),van=(.02,.04,.76,.90))[kind]; top=dict(sedan=11,hatch=9,van=4)[kind]; wl=dict(sedan=50,hatch=49,van=42)[kind]
    body=[(X(0)+2,wl+4),(X(.02),wl),(X(.97)-4,wl+3),(X(1)-1,wl+10),(X(1),76),(X(.99),80),(X(.01),80),(X(0),76)]
    cab=[(X(fr[0]),wl+2),(X(fr[1]),top+12),(X(fr[2]),top+12),(X(fr[3]),wl+2)]
    rf=[(X(fr[1])-1,top+13),(X(fr[1])+5,top),(X(fr[2])-8,top),(X(fr[2])+1,top+13)]
    s.part(lambda d:(d.polygon(body,fill=255),d.polygon(cab,fill=255),d.polygon(rf,fill=255)),q,1,4)
    s.p(rf,q[4]); s.l((X(fr[1])+5,top,X(fr[2])-8,top),q[5]); s.l((X(fr[1]),top+13,X(fr[2]),top+13),q[2])
    # bonnet & boot tops
    s.p([(X(fr[3])-3,wl+1),(X(fr[3])+2,wl-7),(X(.95),wl-3),(X(.99),wl+6),(X(fr[3]),wl+5)],q[4]); s.l((X(fr[3])+2,wl-7,X(.95),wl-3),q[5])
    if kind=='sedan': s.p([(X(.015),wl+2),(X(.04),wl-6),(X(fr[0])+4,wl-7),(X(fr[0]),wl+3)],q[4]); s.l((X(.04),wl-6,X(fr[0])+3,wl-7),q[5])
    # windows
    def win(p,seedn,person=None):
        s.p(p,'#2c3a50'); xs=[a for a,_ in p]; a,b=min(xs),max(xs)
        if person and not NOBODY[0]: 
            cx=(a+b)//2+(0 if kind=='van' else -3); sk,hr,cl=person; T=S(s.w,s.h)
            for L_ in(T,): L_.e(cx-8,wl-9,17,14,cl); L_.e(cx-5,wl-24,12,15,sk); L_.e(cx-6,wl-26,13,8,hr); L_.r(cx-6,wl-22,3,7,hr); L_.r(cx+3,wl-18,2,3,'#1a1020')
            m=Image.new('L',(s.w,s.h),0); ImageDraw.Draw(m).polygon(p,fill=255); z=S(s.w,s.h); z.i.paste(T.i,(0,0),m); s.a(z)
        s.l([(a+6,wl-1),(a+18,top+15)],'#8fb8c8',3)
    if kind=='van':
        p=[(X(.70),wl-1),(X(.70),top+15),(X(.765),top+15),(X(.875),wl-1)]
        win(p,1,('#e2a878','#6a3a28','#4f8f80'))
    else:
        mid=X((fr[1]+fr[2])/2+.0); hi_=top+17
        win([(X(fr[0])+7,wl-1),(X(fr[1])+4,hi_),(mid-3,hi_),(mid-3,wl-1)],1)
        win([(mid+2,wl-1),(mid+2,hi_),(X(fr[2])-3,hi_),(X(fr[3])-8,wl-1)],2,[('#b97a50','#20202c','#3f6a8c'),('#f0c39c','#d8a850','#c9503f'),('#7a4a34','#2a2030','#e0b050')][seed%3])
        for dx in(mid,X(fr[0])+12 if kind=='sedan' else X(.14),X(fr[3])-4): s.l((dx,wl+2,dx,74),q[1])
        for dx in(mid-14,X(fr[3])-18): s.r(dx,wl+7,8,3,q[0]); s.r(dx,wl+7,8,1,q[5])
        s.r(X(fr[3])-9,wl-6,8,7,q[0]); s.r(X(fr[3])-8,wl-6,6,5,q[4])
    s.r(X(.02),wl+13,int(L*.95),1,q[5]); s.r(X(.02),wl+14,int(L*.95),1,q[2]); s.r(X(.01),74,int(L*.98),5,'#3a384a'); s.r(X(.01),74,int(L*.98),1,'#6a687a')
    s.r(X(1)-6,wl+9,7,9,'#fff4c8'); s.r(X(1)-6,wl+9,7,1,'#fff'); s.o(X(1)-7,wl+8,8,11,q[0]); s.r(X(0)-0,wl+8,5,10,'#d8303a'); s.r(X(0),wl+8,5,2,'#ff8a80')
    e.r(X(1)-6,wl+9,7,9,'#fffbe0'); e.r(X(0),wl+8,5,10,'#ff5048')
    s.r(X(1)-3,72,6,6,'#b8bcc8'); s.r(X(0)-3,72,6,6,'#b8bcc8')
    wx=[X(.19),X(.81)]
    for w in wx: s.e(w-17,59,34,34,q[0]); s.r(w-17,81,34,14,(0,0,0,0)); 
    for w in wx: s.r(w-17,80,34,2,'#1c1828')
    return s,e,q,X,wx,wl,top
def mirror(s,e): s.i=s.i.transpose(0); s.d=ImageDraw.Draw(s.i); s.d.fontmode='1'; e.i=e.i.transpose(0); e.d=ImageDraw.Draw(e.i); e.d.fontmode='1'
def fin(n,s,e,wx,flip,r=13,base=90,hy=60):
    w=s.w; veh(n,s,e,[w-1-v if flip else v for v in wx],r,base,flip,[2 if flip else w-3,hy])
def cars():
    for d in(0,1,2):
        f=d==1; tag='RLP'[d]; NOBODY[0]=d==2
        def m(v): return s.w-1-v if f else v
        s,e,q,X,wx,wl,top=carbody(150,'#f5b82e','sedan',f,1)
        for i in range(int(150*.94)//6):
            for j in(0,1): s.r(X(.03)+i*6,wl+13+j*4,6,4,'#1f1c2c' if (i+j)%2 else '#fff8e4')
        for w_ in wx: s.d.pieslice((w_-17,59,w_+17,95),180,360,fill=hx(q[0])); s.r(w_-17,82,34,14,(0,0,0,0)); s.r(w_-17,80,34,2,'#1c1828')
        if f: mirror(s,e)
        cx=m(X(.46)); 
        for L,a in((s,'#fff2c0'),(e,'#ffe890')): L.r(cx-19,top-13,38,14,'#3a2a20'); L.r(cx-18,top-12,36,12,a); L.t(cx+1,top-6,'TAXI','slab',10,'#3a2020')
        s.t(m(X(.36)),wl+9,'','pix',8,'#1f1c2c'); fin('taxi'+tag,s,e,wx,f)
        for i,(c,k,L_) in enumerate((('#3f8fa8','sedan',148),('#d8584a','hatch',118),('#e8e4dc','hatch',122),('#5a7a58','sedan',146),('#7a5a9c','hatch',116))):
            s,e,q,X,wx,wl,top=carbody(L_,c,k,f,i)
            if f: mirror(s,e)
            fin('car%d%s'%(i,tag),s,e,wx,f)
        s,e,q,X,wx,wl,top=carbody(158,'#f4e6cc','van',f,2); s.r(X(.03),wl+4,int(158*.62),12,'#e8925a'); s.r(X(.03),wl+4,int(158*.62),1,'#ffd0a0'); s.l((X(.67),16,X(.67),74),q[1])
        if f: mirror(s,e)
        s.t(m(X(.35)),wl-11,'Marigold','script',19,'#8f3a44'); s.t(m(X(.35)),wl+10,'FRESH BREAD DAILY','pix',8,'#5a2030'); fin('van'+tag,s,e,wx,f)
        # bus
        L_=290; s,e=S(L_+12,140),S(L_+12,140); q=ramp('#2f8f9a'); x=6
        s.part(lambda d:(d.rounded_rectangle((x,14,x+L_-1,122),9,fill=255)),q,1,4); s.p([(x+1,24),(x+9,8),(x+L_-10,8),(x+L_-2,24)],q[0]); s.p([(x+2,24),(x+9,9),(x+L_-10,9),(x+L_-3,24)],'#e8f0ec'); s.r(x+9,9,L_-19,1,'#fff'); s.r(x+60,11,50,9,'#b8c4c4'); s.r(x+170,11,50,9,'#b8c4c4'); s.r(x+2,24,L_-4,3,q[5])
        s.r(x+1,84,L_-2,14,'#f4ecd8'); s.r(x+1,84,L_-2,1,'#fff'); s.r(x+1,97,L_-2,1,q[1])
        R=rng('bus'); ppl=[]
        for i in range(6):
            wxx=x+12+i*35+(34 if i>=3 else 0)
            for L,gc in((s,'#4a7088'),(e,'#ffe6a8')):
                L.r(wxx-1,33,33,44,'#1c2436' if L is s else '#7a5a40'); L.r(wxx,34,31,42,gc)
            if R.random()<.75:
                sk=R.choice(['#f0c39c','#b97a50','#7a4a34']); hr=R.choice(['#3a2430','#7a4428','#d8a850','#b0b0b8']); cl=R.choice(['#c9503f','#e0b050','#5f8c50','#7a5a9c'])
                for L in(s,e): L.r(wxx+7,62,19,14,cl); L.e(wxx+10,46,13,16,sk); L.e(wxx+9,44,15,8,hr); L.r(wxx+9,48,3,7,hr); L.r(wxx+19,53,2,3,'#1a1020')
            s.l((wxx+4,74,wxx+16,36),'#a8ccd4',2)
        for dx in(x+118,x+258-14):
            s.r(dx,32,32,82,q[0]); s.r(dx+1,33,14,80,'#4a7088'); s.r(dx+17,33,14,80,'#4a7088'); e.r(dx+1,33,14,64,'#ffe6a8'); e.r(dx+17,33,14,64,'#ffe6a8'); s.l((dx+3,90,dx+12,50),'#a8ccd4',2); s.l((dx+19,90,dx+28,50),'#a8ccd4',2)
        s.r(x+L_-11,32,10,44,'#4a7088'); s.r(x+L_-8,100,8,9,'#fff4c8'); s.r(x,100,5,10,'#d8303a'); e.r(x+L_-8,100,8,9,'#fffbe0'); e.r(x,100,5,10,'#ff5048'); s.r(x,116,L_,6,'#3a384a')
        bw=[x+62,x+226]
        for w in bw: s.e(w-19,99,38,38,q[0]); s.r(w-19,122,38,17,(0,0,0,0)); s.r(w-19,121,38,2,'#1c1828')
        if f: mirror(s,e)
        bx=m(x+196)
        for L in(s,e): L.r(bx-46,20 if 0 else 24,92,9,'#1c1828') if 0 else None
        s.t(m(x+190),91,'CITY LOOP','anton',13,'#2a5a68'); s.t(m(x+45),91,'12','anton',13,'#c8503f'); fin('bus'+tag,s,e,bw,f,15,132,104)
        # fire engine
        L_=270; s,e=S(L_+12,136),S(L_+12,136); q=ramp('#d8342e'); x=6
        s.part(lambda d:(d.rectangle((x,42,x+186,116),fill=255),d.polygon([(x+180,30),(x+250,30),(x+264,64),(x+269,70),(x+269,116),(x+180,116)],fill=255)),q,1,4)
        s.p([(x+182,30),(x+188,18),(x+242,18),(x+250,30)],q[0]); s.p([(x+184,30),(x+189,19),(x+241,19),(x+249,30)],q[4]); s.p([(x+1,42),(x+7,28),(x+180,28),(x+182,42)],q[0]); s.p([(x+2,42),(x+8,29),(x+180,29),(x+181,42)],'#b8bcc4'); [s.r(x+14+i*8,30,4,11,'#8a8e9a') for i in range(20)]
        # ladder
        s.r(x+4,14,178,16,'#2a2438'); s.r(x+5,15,176,3,'#f0f4f4'); s.r(x+5,26,176,3,'#c4ccd4'); [s.r(x+10+i*11,18,3,8,'#d8dee4') for i in range(16)]
        # light bar
        s.r(x+196,9,42,10,'#1c1828'); s.r(x+197,10,18,8,'#f0483c'); s.r(x+219,10,18,8,'#4a8af0'); s.r(x+197,10,18,2,'#ffb0a0'); s.r(x+219,10,18,2,'#b0d0ff'); e.r(x+197,10,18,8,'#ff6a58'); e.r(x+219,10,18,8,'#6aa0ff')
        # shutters
        for i in range(3):
            X0=x+8+i*58; w_=50; h_=36 if i!=1 else 32; s.r(X0-1,47,w_+2,h_+2,q[0]); s.r(X0,48,w_,h_,'#c0c6ce'); [s.r(X0,48+j*4,w_,1,'#8a90a0') or s.r(X0,49+j*4,w_,1,'#eef2f4') for j in range(h_//4)]; s.r(X0+18,46+h_-3,14,3,'#3a384a')
        s.r(x,86,268,8,'#f4d048'); s.r(x,86,268,1,'#fff4b0'); s.r(x,93,268,1,'#8a6a20'); [s.p([(x+4+i*14,94),(x+10+i*14,86),(x+15+i*14,86),(x+9+i*14,94)],'#fff8e0') for i in range(18)]
        # gauges
        for i in range(3): s.e(x+72+i*13,50,11,11,'#1c1828'); s.e(x+73+i*13,51,9,9,'#fff'); s.px(x+77+i*13,54,'#d8303a')
        # cab
        sk='#b97a50'
        for a,b in((190,212),(218,254)):
            p=[(x+a,64),(x+a,36),(x+b-(8 if b>230 else 0),36),(x+b,64)]; s.p([(u-1 if u==x+a else u+1,v-1 if v==36 else v+1) for u,v in p],q[0]); s.p(p,'#3a566c')
        s.e(x+224,42,13,15,sk); s.p([(x+221,46),(x+224,38),(x+236,38),(x+241,47)],'#f4c838'); s.r(x+220,46,22,2,'#8a6a20'); s.r(x+233,49,2,3,'#1a1020'); s.r(x+222,57,20,7,'#d8a850')
        s.l((x+194,62,x+204,38),'#8fb8c8',3); s.l((x+215,32,x+215,112),q[1]); s.r(x+219,70,9,3,q[5]); s.r(x+255,58,6,12,q[0]); s.r(x+256,59,4,10,'#c0c6ce')
        s.r(x+262,98,8,9,'#fff4c8'); e.r(x+262,98,8,9,'#fffbe0'); s.r(x-1,98,5,10,'#ff8a40'); e.r(x-1,98,5,10,'#ff5048'); s.r(x,110,269,6,'#c4c8d0'); s.r(x,110,269,1,'#fff')
        fw=[x+46,x+226]
        for w in fw: s.e(w-19,93,38,38,q[0]); s.r(w-19,116,38,18,(0,0,0,0)); s.r(w-19,115,38,2,'#1c1828')
        if f: mirror(s,e)
        s.t(m(x+136),103,'ENGINE 4','slab',14,'#fff4d8',shadow=q[1]); fin('engine'+tag,s,e,fw,f,15,126,102)
    for r in(13,15): 
        for k in range(4): s=wheel(r,k*1.2566/4); add('w%d_%d'%(r,k),s,r,r)
def allprops():
    tree('tree0','#5a9a4c',1); tree('tree1','#6fa848',2,.94); tree('tree2','#d8783c',3,.9,['#f0b050']); tree('tree3','#d87a9a',4,.88,['#ffd8e4','#fff']); lamp(); smalls(); cars()
if __name__=='__main__':
    allprops(); o=S(1400,900,(120,125,120,255)); x=y=0; rh=0
    for n,p in SP.items():
        if n[-1]=='L' and n!='taxiL': continue
        if x+p['i'].width>1400: x=0;y+=rh+4;rh=0
        o.a(p['i'],x,y); x+=p['i'].width+4; rh=max(rh,p['i'].height)
    o.i.save('out/props.png')

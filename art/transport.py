"""Everything that moves people and goods: wide roads, junctions, track, trains, trucks, ferries, stops and stations."""
from lib import *
from bld import *
import bld, street, props, tiles
from street import OX, shell, roofbits, upper, T, crate, bush
N,Ea,So,We=1,2,4,8
def wide(mask,kind):
    "avenue (2) or highway (3), four lanes on one tile"
    A,B_=(10,246) if kind==2 else (12,244); rd=np.zeros((T,T),bool); rd[A:B_,A:B_]=1
    if mask&N: rd[:A+1,A:B_]=1
    if mask&So: rd[B_-1:,A:B_]=1
    if mask&We: rd[A:B_,:A+1]=1
    if mask&Ea: rd[A:B_,B_-1:]=1
    P=np.pad(rd,16,'edge'); pv=~P; cols=['#5b5a6c','#5b5a6c','#5f5e70','#575668','#65647a','#525164'] if kind==2 else ['#4c4b5c','#4c4b5c','#504f60','#484758','#565568','#444354']
    a=tiles.PAVE.copy(); asp=np.array(noise(T,T,cols,84+mask+kind*40,0,[.3,.28,.18,.18,.03,.03]))[...,:3].astype(float); a[rd]=asp[rd]
    def near(k):
        m=np.zeros_like(P)
        for i in range(1,k+1):
            for dx,dy in((i,0),(-i,0),(0,i),(0,-i)): m|=tiles.shift(P,dx,dy)
        return (m&pv)[16:-16,16:-16]
    if kind==2: a[near(7)]=hx('#b8aca2'); a[near(6)]=hx('#e2dace'); a[near(1)]=hx('#f8f2e6')
    else: a[~rd]=hx('#8f9a94'); a[near(12)]=hx('#9aa0a8'); a[near(9)]=hx('#d4d8dc'); a[near(5)]=hx('#eceef0'); a[near(1)]=hx('#8a90a0')
    f=lambda m:(m&P)[16:-16,16:-16]; sh_=np.zeros_like(P); lf=np.zeros_like(P); top=np.zeros_like(P)
    for i in range(1,11): sh_|=tiles.shift(pv,0,i)
    for i in range(1,6): lf|=tiles.shift(pv,i,0)
    for i in range(1,(6 if kind==2 else 9)): top|=tiles.shift(pv,0,i)
    a[f(sh_)|f(lf)]*=.8; a[f(top)]=hx('#8e8490' if kind==2 else '#a4aab4')
    s=S(T,T); s.i=Image.fromarray(np.dstack([a,np.full((T,T),255)]).clip(0,255).astype('uint8')); s.d=ImageDraw.Draw(s.i); n=bin(mask).count('1'); R=rng('wide',mask,kind); W_='#ece8e2'; Y='#f0c050'
    V=mask in(N|So,N,So); Hh=mask in(Ea|We,Ea,We); a0=0 if mask&(N if V else We) else A; a1=T if mask&(So if V else Ea) else B_
    def bar(p,q,w,c,x0=None): # along the road at offset p
        s.r(p,a0,w,a1-a0,c) if V else s.r(a0,p,a1-a0,w,c)
    if V or Hh:
        for c in(66,187):
            for k in range(a0+(10 if kind==2 else 4),a1-20,64 if kind==2 else 128): s.r(c,k,3,30 if kind==2 else 60,W_) if V else s.r(k,c,30 if kind==2 else 60,3,W_)
        if kind==2:
            bar(119,0,18,'#8e8490'); bar(120,0,15,'#e2dace'); bar(123,0,9,'#5f9a50')
            for k in range(a0+12,a1-12,22):
                x,y=(127,k) if V else (k,128); s.e(x-8,y-8,16,14,'#3f7a44'); s.e(x-7,y-9,13,10,'#6aa656'); s.r(x-3,y-7,3,3,R.choice(['#f0a0c0','#fff','#f7c548']))
        else:
            for o in(114,138): bar(o,0,3,Y)
            bar(122,0,12,'#8a90a0'); bar(122,0,9,'#d4d8dc'); bar(122,0,3,'#f4f6f6'); bar(24,0,3,W_); bar(229,0,3,W_)
    elif n==2:
        for o in(-4,2):
            s.r(128+o,0 if mask&N else 128,3,128,Y); s.r(0 if mask&We else 128,128+o,128,3,Y)
    elif kind==2:
        for k in range(9):
            q=22+k*24
            if mask&We: s.r(3,q,22,13,W_)
            if mask&Ea: s.r(T-26,q,22,13,W_)
            if mask&N: s.r(q,3,13,22,W_)
            if mask&So: s.r(q,T-26,13,22,W_)
    else:
        for k in range(12,T-12,40):
            if mask&N and mask&So: [s.r(x,k,3,16,W_) for x in(66,187)]
            if mask&Ea and mask&We: [s.r(k,y,16,3,W_) for y in(66,187)]
    return s
def island():
    s=S(T,T); cx,cy=128,130
    s.e(cx-58,cy-50,116,104,'#8e8490'); s.e(cx-58,cy-54,116,102,'#e8dcc8'); s.e(cx-52,cy-49,104,92,'#c8b8a4'); s.e(cx-46,cy-45,92,80,'#4f8a48'); s.e(cx-45,cy-46,90,78,'#6aa656'); R=rng('isl')
    for r,cols in((36,['#f0607a','#ffc0c8']),(24,['#f7c548','#fff0a0']),(12,['#b070d0','#fff'])):
        for k in range(int(r*1.1)): t=k/(r*1.1)*6.283; x,y=int(cx+r*math.cos(t)),int(cy-6+r*.84*math.sin(t)); s.r(x,y+2,2,4,'#3f7f48'); s.r(x-2,y-2,5,5,R.choice(cols))
    s.e(cx-6,cy-14,12,14,'#3f7a44'); s.r(cx-20,cy-14,0,0,'#fff'); return s
def signal():
    W0,H0=40,150; s,e=S(W0*2,H0),S(W0*2,H0)
    for k in(0,1):
        x=k*W0+14; s.r(x+4,40,6,108,'#2c2a3a'); s.r(x+4,40,2,108,'#6a6a80'); s.r(x,144,14,5,'#2c2a3a'); s.r(x-3,2,20,48,'#1c1828'); s.r(x-2,3,18,46,'#3a384a'); s.r(x-2,3,18,1,'#7a7a90')
        for j,(on,off) in enumerate((('#ff5a48','#5a2a30'),('#ffc84a','#5a4828'),('#6af08a','#2a5a3c'))):
            lit_=(j==0)==(k==0) and j!=1; s.e(x+1,5+j*15,12,12,on if lit_ else off)
            if lit_: e.e(x+1,5+j*15,12,12,on)
    return s,e
RAILC=('#6a6a78','#c8ccd8','#f4f6fa')
def track(mask,plain=False):
    "two tracks side by side on ballast; trains keep right"
    s=S(T,T); m=mask or 10; yy,xx=np.mgrid[0:T,0:T]; pr=[]
    if m in(1,4): m=5
    if m in(2,8): m=10
    dirs=[d for d in(N,Ea,So,We) if m&d]; legs=[]
    if m==5 or m==10: legs=[m]
    elif len(dirs)==2: legs=[m]
    else:
        if (m&5)==5: legs.append(5)
        if (m&10)==10: legs.append(10)
        for d in dirs:
            if not any(l&d for l in legs): legs+= [d|(Ea if d in(N,So) else N)] if (m&(Ea if d in(N,So) else N)) else [d|(We if d in(N,So) else So)]
    def dist(leg,off):
        if leg==5: return np.abs(xx-(127.5+off)),yy
        if leg==10: return np.abs(yy-(127.5+off)),xx
        cx=T if leg&Ea else 0; cy=0 if leg&N else T; r=np.hypot(xx+.5-cx,yy+.5-cy); return np.abs(r-(128+off)),np.degrees(np.arctan2(np.abs(yy+.5-cy),np.abs(xx+.5-cx)))/90*201
    a=np.zeros((T,T,4)); g=np.array(noise(T,T,['#8f8890','#8a838b','#968f96','#7f7880','#a09aa0'],mask+7)).astype(float)
    if not plain:
        bal=np.zeros((T,T),bool)
        for l in legs: bal|=dist(l,0)[0]<88
        a[bal]=g[bal]; edge=np.zeros((T,T),bool)
        for l in legs: d=dist(l,0)[0]; edge|=(d>=80)&(d<88)&~np.any([dist(k,0)[0]<80 for k in legs],axis=0)
        a[edge,:3]*=.78
        for l in legs:
            for off in(-44,44):
                d,u=dist(l,off); sl=(d<30)&((u%20)<9); a[sl]=(*hx('#6a4a3c'),255); a[(d<30)&((u%20)<2)]=(*hx('#94705a'),255)
    else:
        for l in legs:
            for off in(-44,44): d,u=dist(l,off); w=(d<30); a[w]=(*hx('#8a6a54'),255); a[w&((u%26)<2)]=(*hx('#5a4038'),255)
    for l in legs:
        for off in(-44,44):
            d,u=dist(l,off); a[(d>=15)&(d<21)]=(*hx(RAILC[0]),255); a[(d>=16)&(d<19)]=(*hx(RAILC[1]),255); a[(d>=16)&(d<17)]=(*hx(RAILC[2]),255)
    s.i=Image.fromarray(a.clip(0,255).astype('uint8')); s.d=ImageDraw.Draw(s.i); return s
def gate():
    s,e=S(150,120),S(150,120); s.r(8,20,7,96,'#e8e8ec'); s.r(8,20,2,96,'#fff'); s.r(14,20,1,96,'#8a8e9a'); s.r(2,108,20,9,'#3a384a')
    for L in(s,e): L.e(2,8,12,12,'#ff5a48'); L.e(16,8,12,12,'#ff5a48' if L is s else '#8a2a28')
    s.l((14,70,84,14),'#1c1828',9); s.l((14,70,84,14),'#fff8ec',6); [s.l((20+i*18,65-i*14,28+i*18,59-i*14),'#d8302e',6) for i in range(4)]; return s,e
def shelter():
    s,e=S(170,118),S(170,118); x=8; q=ramp('#2f8f9a'); s.r(x+4,28,150,82,'#28404c'); 
    for L,c in((s,'#9ac8d0'),(e,'#fff0c0')): L.r(x+8,34,142,66,c)
    s.r(x+8,34,142,66,(180,216,220,255)); [s.l((x+20+i*48,98,x+44+i*48,36),'#d8f0f0',4) for i in range(3)]; s.r(x+100,38,40,58,'#e8b84a'); s.r(x+103,41,34,52,'#c8503f'); s.e(x+112,50,16,16,'#ffe8b0'); s.r(x+107,74,26,4,'#ffe8b0'); s.r(x+107,82,20,3,'#ffe8b0')
    s.r(x+10,84,82,6,'#a8683f'); s.r(x+10,84,82,2,'#e0a860'); [s.r(x+16+i*62,90,4,18,'#3a3040') for i in(0,1)]; [s.r(x+i,30,5,82,'#3a4a58') for i in(2,52,150)]
    s.p([(x-4,30),(x+6,12),(x+154,12),(x+162,30)],q[1]); s.p([(x-2,26),(x+7,12),(x+153,12),(x+160,26)],q[4]); s.r(x-2,26,162,5,q[2]); s.r(x+7,12,146,1,q[5]); return s,e
def flag():
    s=S(40,130); s.r(17,24,6,102,'#3a4a58'); s.r(17,24,2,102,'#8aa0ac'); s.r(12,122,16,5,'#2c2a3a'); s.r(2,2,36,34,'#1f5a64'); s.r(4,4,32,30,'#2f8f9a'); s.r(9,10,22,14,'#fff4d8'); s.r(11,12,8,6,'#2f8f9a'); s.r(21,12,8,6,'#2f8f9a'); s.e(10,22,7,7,'#fff4d8'); s.e(23,22,7,7,'#fff4d8'); return s
def bay(v):
    s=S(T,T)
    for y in((44,190) if not v else (44,186)):
        for k in range(28,T-28,24): (s.r(k,y+18 if y<100 else y+18,14,3,'#f0c050') if not v else s.r(y+18,k,3,14,'#f0c050'))
    return s
# ---- vehicles
def wheels(s,xs,y,r=12):
    for x in xs: s.e(x-r,y-2*r,2*r,2*r,'#1c1828'); s.e(x-r+4,y-2*r+4,2*r-8,2*r-8,'#8a8e9a'); s.e(x-3,y-r-3,6,6,'#3a384a')
def pair(o,n,fn,ay,txt=None):
    s,e=fn(); L=S(s.w,s.h); L.i=s.i.transpose(0); L.d=ImageDraw.Draw(L.i); L.d.fontmode='1'
    if txt: s.t(*txt); L.t(s.w-txt[0],*txt[1:]) # lettering reads the right way round on both sides
    o[n+'R']=(s.i,e.i,s.w//2,ay); o[n+'L']=(L.i,e.i.transpose(0),s.w-s.w//2,ay)
def truck():
    L_=262; s,e=S(L_,150),S(L_,150); q=ramp('#d8783c'); b=ramp('#e8e0d0'); s.r(4,104,L_-10,14,'#2c2a3a'); s.part(lambda d:d.rectangle((4,20,176,110),fill=255),b,1,4); s.p([(4,22),(12,8),(172,8),(177,22)],b[4]); s.r(12,8,160,1,'#fff'); [s.r(x,26,2,82,b[2]) for x in range(20,176,20)]; s.r(4,52,173,30,'#2f7a8a')
    s.part(lambda d:d.polygon([(184,110),(184,34),(192,26),(226,26),(246,62),(254,68),(254,110)],fill=255),q,1,4); s.p([(204,62),(204,34),(222,34),(238,62)],'#2c3a50'); s.l((210,60,220,36),'#8fb8c8',3); s.r(190,66,44,2,q[1]); s.r(200,72,8,3,q[0]); s.r(184,96,70,6,'#b8bcc8')
    for L,c in((s,'#fff4c8'),(e,'#fffbe0')): L.r(247,80,8,10,c)
    for L in(s,e): L.r(2,88,5,12,'#ff5048')
    wheels(s,[34,62,150,216],124); return s,e
def truckfb(back):
    w=88; h=150; s,e=S(w+6,h+4),S(w+6,h+4); q=ramp('#d8783c'); b=ramp('#e8e0d0'); x=3; [s.r(X,h-14,14,15,'#1c1828') for X in(x+6,x+w-20)]
    if back: s.p([(x+2,28),(x+4,4),(x+w-5,4),(x+w-3,28)],b[4]); s.r(x,26,w,h-46,b[1]); s.r(x+2,28,w-4,h-50,b[3]); s.r(x+w//2-1,28,2,h-50,b[1]); [s.r(x+w//2+d,60,4,34,'#8a8e9a') for d in(-10,7)]; s.r(x+2,70,w-4,18,'#2f7a8a')
    else: s.p([(x+2,22),(x+4,2),(x+w-5,2),(x+w-3,22)],b[4]); s.r(x+1,20,w-2,40,b[2]); s.part(lambda d:d.rounded_rectangle((x+3,40,x+w-4,h-10),6,fill=255),q,1,4); s.p([(x+10,86),(x+15,50),(x+w-16,50),(x+w-11,86)],'#2c3a50'); s.e(x+50,62,14,16,'#b97a50'); s.r(x+48,58,18,7,'#3f7a5c'); s.l((x+18,84,x+30,52),'#8fb8c8',3); s.r(x+22,96,w-44,20,q[0]); [s.r(x+24+i*6,98,3,16,'#8a8e9a') for i in range(7)]
    for X in(x+6,x+w-20):
        c='#d8303a' if back else '#fff4c8'; s.r(X,h-34,14,11,c); e.r(X,h-34,14,11,'#ff5048' if back else '#fffbe0')
    s.r(x,h-18,w,7,'#b8bcc8'); s.r(x,h-18,w,1,'#fff'); return s,e
TR={'loco':('#c8443a','#f4e4c0'),'coach':('#c8443a','#f4e4c0'),'freight':('#3f6a8c','#f0c050'),'wagon':('#7a5a48','#c8a878')}
def railcar(kind):
    def f():
        L_=248; s,e=S(L_,142),S(L_,142); c,st=TR[kind]; q=ramp(c); s.r(6,112,L_-12,12,'#2c2a3a'); [wheels(s,[x,x+28],134,11) for x in(34,L_-62)]
        if kind=='wagon':
            for i,cc in enumerate(('#d8783c','#3f8f96')):
                k=ramp(cc); X=8+i*117; s.p([(X,42),(X+6,28),(X+108,28),(X+114,42)],k[4]); s.r(X,40,115,72,k[0]); s.r(X+1,41,113,70,k[3]); [s.r(X+j,42,3,68,k[2]) for j in range(6,112,9)]; s.r(X+1,41,113,2,k[5])
            return s,e
        nose=24 if kind in('loco','freight') else 0; bd=[(2,114),(2,34),(10,26),(L_-6-nose,26),(L_-3,70 if nose else 32),(L_-3,114)]; s.part(lambda d:d.polygon(bd,fill=255),q,1,4); s.p([(4,34),(16,14),(L_-20-nose,14),(L_-6-nose,34)],'#b8bcc8'); s.p([(16,14),(L_-20-nose,14),(L_-19-nose,17),(14,17)],'#f0f2f4'); [s.r(x,18,26,8,'#8a8e9a') for x in(50,120)]
        s.r(3,86,L_-7,9,st); s.r(3,86,L_-7,1,'#fff'); R=rng(kind)
        if kind=='freight': [s.r(24+i*20,44,13,34,q[1]) for i in range(7)]
        else:
            for i in range(5 if nose else 6):
                X=16+i*36
                for L,g in((s,'#4a7088'),(e,'#ffe6a8')): L.r(X,44,28,32,g)
                if R.random()<.75: s.e(X+8,56,12,13,['#f0c39c','#b97a50','#7a4a34'][i%3]); s.e(X+7,53,14,8,'#3a2430'); e.e(X+8,56,12,13,'#8a5a40')
                s.l((X+4,75,X+14,45),'#a8ccd4',2); s.o(X-1,43,30,34,q[0])
        if nose:
            s.p([(L_-54,74),(L_-54,40),(L_-30,40),(L_-12,74)],'#2c3a50'); s.l((L_-48,72,L_-38,42),'#8fb8c8',3)
            for L in(s,e): L.r(L_-10,90,8,10,'#fffbe0')
        return s,e
    return f
def railfb(kind,back):
    w=92; h=250; s,e=S(w+6,h+4),S(w+6,h+4); c,st=TR[kind]; q=ramp(c); x=3; fy=h-78; s.r(x+8,h-14,w-16,14,'#1c1828')
    if kind=='wagon':
        for i,cc in enumerate(('#3f8f96','#d8783c')):
            k=ramp(cc); y=2+i*88; s.r(x+2,y,w-4,86,k[1]); s.r(x+4,y+1,w-8,84,k[4]); [s.r(x+4,yy,w-8,3,k[3]) for yy in range(y+6,y+84,9)]
        k=ramp('#d8783c'); s.r(x+2,fy,w-4,62,k[0]); s.r(x+3,fy+1,w-6,60,k[3]); [s.r(xx,fy+3,3,56,k[2]) for xx in range(x+10,x+w-8,10)]; return s,e
    s.part(lambda d:d.rounded_rectangle((x,2,x+w-1,fy+10),10,fill=255),ramp('#b8bcc8'),1,3); s.r(x+8,8,10,fy-10,'#e4e8ec'); [s.r(x+26,24+i*58,40,34,'#8a8e9a') or s.r(x+28,26+i*58,36,28,'#9a9eaa') for i in range(2 if kind!='freight' else 3)]
    s.part(lambda d:d.rounded_rectangle((x,fy,x+w-1,h-10),8,fill=255),q,1,4)
    if kind=='coach' or back: s.r(x+30,fy+12,32,44,q[1]); s.r(x+34,fy+16,24,20,'#4a7088'); e.r(x+34,fy+16,24,20,'#ffe6a8')
    else: s.p([(x+10,fy+36),(x+14,fy+8),(x+w-15,fy+8),(x+w-11,fy+36)],'#2c3a50'); s.e(x+54,fy+16,13,14,'#b97a50'); s.l((x+18,fy+34,x+28,fy+10),'#8fb8c8',3)
    s.r(x+1,fy+42,w-2,8,st)
    for X in(x+8,x+w-20):
        cc='#d8303a' if back or kind=='coach' else '#fff4c8'; s.r(X,fy+52,12,8,cc)
        if kind!='coach' or back: e.r(X,fy+52,12,8,'#ff5048' if back else '#fffbe0')
    return s,e
def boat():
    L_=330; s,e=S(L_,190),S(L_,190); h=ramp('#f4f0e4'); q=ramp('#2f6f8f')
    s.e(4,150,L_-8,34,(216,244,240,150)); s.part(lambda d:d.polygon([(8,112),(L_-6,104),(L_-34,166),(26,166)],fill=255),q,1,4); s.p([(8,112),(L_-6,104),(L_-10,112),(10,120)],'#fff8e8'); s.r(24,152,L_-62,4,'#d8503c')
    s.part(lambda d:d.rectangle((38,66,252,114),fill=255),h,1,4); s.r(34,60,222,8,'#e8784a'); s.r(34,60,222,2,'#ffc0a0'); 
    for i in range(6):
        for L,g in((s,'#4a7088'),(e,'#ffe6a8')): L.r(48+i*34,76,24,22,g)
        s.o(47+i*34,75,26,24,h[1]); s.l((52+i*34,96,60+i*34,78),'#a8ccd4',2)
    s.part(lambda d:d.rectangle((170,26,238,60),fill=255),h,1,4); s.r(164,20,80,8,'#2f6f8f'); s.r(196,32,38,18,'#2c3a50'); s.l((204,48,212,34),'#8fb8c8',3); s.r(84,14,34,48,'#d8503c'); s.r(84,14,34,9,'#2a2434'); s.r(84,30,34,7,'#fff4d8'); [s.r(x,92,2,22,'#c8d0d8') for x in range(256,306,9)]; s.r(254,92,52,2,'#fff')
    [s.e(130+i*14,34,12,14,['#f0c39c','#b97a50'][i%2]) or s.r(130+i*14,46,12,14,['#c9503f','#e8b84a','#3f7a8c'][i%3]) for i in range(2)]; s.e(20,120,18,18,'#ff8a50'); s.e(25,125,8,8,'#fff'); return s,e
def boatfb(back):
    w=150; h=250; s,e=S(w,h),S(w,h); q=ramp('#2f6f8f'); c=ramp('#f4f0e4'); s.e(4,200,w-8,46,(216,244,240,150)); s.part(lambda d:d.polygon([(20,24),(75,4),(130,24),(138,190),(118,232),(32,232),(12,190)],fill=255),q,1,4); s.p([(28,30),(75,12),(122,30),(130,186),(20,186)],'#d8c8a8'); [s.r(24,y,102,1,'#b8a484') for y in range(40,186,12)]
    s.part(lambda d:d.rectangle((34,70,116,176),fill=255),c,1,4); s.r(30,62,90,12,'#e8784a'); s.r(34,74,82,56,'#f8f4ea'); s.r(60,84,30,32,'#d8503c'); s.r(60,84,30,7,'#2a2434'); s.r(40,136,70,24,'#2c3a50' if not back else '#4a7088'); e.r(40,136,70,24,'#ffe6a8'); s.l((48,158,58,138),'#8fb8c8',3); s.r(24,190,102,3,'#fff8e8'); s.r(34,206,82,5,'#d8503c'); return s,e
def vehicles():
    o={}; pair(o,'truck',truck,126,(90,67,'PLUM FREIGHT','slab',17,'#fff4d8'))
    for b,t in((0,'D'),(1,'U')):
        s,e=truckfb(b); o['truck'+t]=(s.i,e.i,s.w//2,s.h-3)
        for k in TR: s,e=railfb(k,b); o[k+t]=(s.i,e.i,s.w//2,s.h-3)
        s,e=boatfb(b); o['boat'+t]=(s.i,e.i,s.w//2,s.h-20)
    for k in TR: pair(o,k,railcar(k),134,(100,104,'PLUM FREIGHT','pix',8,'#f0e4c8') if k=='freight' else None)
    pair(o,'boat',boat,166); return o
# ---- buildings
G=bld.G; B=bld.B; E=bld.E
def busdepot():
    x,w=OX+8,T*2-16; top=G-200; shell(x,w,top,'brick','#5a8a90','#f0e2c4','#7a7884',301,rd=80,dent=False); roofbits(x,top-80,w,'vapav',301); signband(x+60,top+18,w-120,40,'#1f5a64','CITY BUSES','bungee',25,'#fff0c8')
    for k in range(3):
        d=x+16+k*126; B.r(d-4,G-126,120,126,'#f0e2c4'); I=S(112,118); I.r(0,0,112,118,'#5a6470'); I.r(0,98,112,20,'#4a4454'); [I.r(8+i*34,8,24,5,'#ffe8b0') for i in range(3)]
        B.a(times(I.i,(.8,.78,.86)),d,G-118); E.a(glass_night(I),d,G-118); dark(d,G-118,112,12,.4)
        if k!=1: s,e=tiles.fbbig('bus',0); im=s.i.resize((int(s.w*.86),int(s.h*.80)),Image.NEAREST); B.a(im,d+10,G-im.height-1); E.a(e.i.resize(im.size,Image.NEAREST),d+10,G-im.height-1)
    ox=x+w-104; window(ox+4,G-92,40,46,(301,'o'),frame='#f0e2c4',on=True); shop_door(ox+56,G-88,38,88,'#e8784a',301,sign=None); lit(x+180,G+4,240,50,'#ffe0a0',.9)
def station():
    x,w=OX+8,T*2-16; top=G-220; shell(x,w,top,'brick','#b8684a','#f4e6c8','#7a6a78',311,rd=84,quoin=True); q=ramp('#4a6a78')
    B.p([(x-4,top+4),(x+26,top-92),(x+w-26,top-92),(x+w+4,top+4)],q[0]); B.p([(x,top+1),(x+28,top-90),(x+w-28,top-90),(x+w,top+1)],q[3]); [B.r(x+int((top-y)*.31),y,w-2*int((top-y)*.31),2,q[2]) for y in range(top-82,top,10)]; B.r(x+28,top-90,w-56,3,q[5]); [ (B.r(x+70+i*74,top-60,44,30,'#8ab8c4'),E.r(x+70+i*74,top-60,44,30,'#ffe0a0'),B.o(x+69+i*74,top-61,46,32,'#e8ecec'),B.r(x+91+i*74,top-60,2,30,'#e8ecec')) for i in(0,1,3,4)]
    c=x+w//2-52; B.a(brick(104,G-top+120,'#c87a58',9),c,top-120); cornice(c+2,top-126,100,18,'#f4e6c8'); B.p([(c-4,top-124),(c+52,top-196),(c+108,top-124)],q[1]); B.p([(c+2,top-126),(c+52,top-190),(c+52,top-126)],q[4]); B.r(c+51,top-222,3,34,'#5a5868')
    for L in(B,E): L.e(c+22,top-102,60,60,'#fff6e0'); L.l((c+52,top-72,c+52,top-94),'#2a1830',4); L.l((c+52,top-72,c+68,top-64),'#2a1830',4)
    B.d.ellipse((c+21,top-103,c+82,top-42),outline=(74,42,56),width=3)
    upper(x,w,top+30,1,80,8,38,52,'case','#f6eedc',312,lintel='#f4e6c8',skip=(3,4)); signband(x+96,G-126,w-192,34,'#24404c','PLUMTOWN STATION' if 0 else 'TRAIN STATION','slab',24,'#ffe8b0')
    # platform canopy and arches
    for i in range(6):
        if i in(2,3): continue
        X=x+22+i*78; B.r(X-4,G-84,60,84,'#f4e6c8'); I=S(52,78); I.r(0,0,52,78,'#e8c890'); I.r(8,34,36,30,'#8a5a40'); I.e(18,20,14,16,['#7a4a34','#f0c39c'][i%2]); put_glass(X,G-80,I,True,i); bars(X+24,G-80,3,76,'#f4e6c8')
    B.r(c-6,G-88,116,88,'#f4e6c8'); [ (B.r(c+2+i*36,G-80,32,80,'#2f5a68'),put_glass(c+6+i*36,G-74,(lambda I:(I.r(0,0,24,40,'#f4d898'),I)[1])(S(24,40)),True)) for i in range(3)]
    B.p([(x-2,G-86),(x+10,G-100),(x+w-10,G-100),(x+w+2,G-86)],q[4]); B.r(x-2,G-87,w+4,6,q[2]); [B.r(x-2+i*12,G-81,8,5,'#f4e6c8') for i in range(w//12)]; lit(x+w//2,G+4,240,54,'#ffe0a0',1)
def metro():
    x,w=OX+22,T-44; q=ramp('#6a5a9c'); B.r(x-6,G-20,w+12,18,'#b8aca2'); B.r(x-6,G-22,w+12,4,'#e8dfd2')
    B.r(x,G-126,w,106,'#4a4460'); I=S(w-24,92); I.r(0,0,w,92,'#e8dcc0'); [I.r(0,y,w,1,'#c8bca0') for y in range(6,92,10)]; [I.r(16+i*6,28+i*9,w-56-i*10,9,mix('#8a8494','#3a3448',i/7)) for i in range(7)]; I.r(10,20,5,72,'#e8b84a'); I.r(w-42,20,5,72,'#e8b84a'); [I.r(26+i*50,6,34,9,'#fff6d8') for i in range(3)]
    B.a(times(I.i,(.86,.84,.92)),x+12,G-114); E.a(I.i,x+12,G-114); [B.r(x+i,G-130,12,110,q[3]) or B.r(x+i,G-130,3,110,q[5]) for i in(0,w-12)]
    B.p([(x-14,G-126),(x+6,G-166),(x+w-6,G-166),(x+w+14,G-126)],q[1]); B.p([(x-10,G-130),(x+8,G-164),(x+w-8,G-164),(x+w+10,G-130)],q[4]); B.r(x+8,G-164,w-16,2,q[5]); signband(x-6,G-134,w+12,30,'#3a2f58','SUBWAY','bungee',22,'#ffe8b0')
    B.r(x+w//2-3,G-236,6,74,'#5a5868')
    for L in(B,E): L.e(x+w//2-28,G-262,56,56,'#7a5ac0' if L is B else '#a888f0'); L.t(x+w//2,G-234,'S','slab',36,'#fff')
    B.d.ellipse((x+w//2-28,G-262,x+w//2+27,G-207),outline=(255,244,216),width=3); [bush(B,X,G-34,34,24,'#5a9a4c',X,['#f0a0c0','#fff']) for X in(x-20,x+w-14)]; lit(x+w//2,G+2,170,56,'#d8c0ff',1); lit(x+w//2,G-234,80,70,'#a888f0',.7)
def ferry():
    x,w=OX+6,T-12; [ (B.r(x,y,w,14,'#a8764c'),B.r(x,y,w,1,'#d8a878'),B.r(x,y+13,w,1,'#6a4438')) for y in range(G-112,G-4,14)]; R=rng('fer'); [B.r(R.randint(x,x+w-30),y+4,R.randint(10,28),1,'#8a5a3c') for y in range(G-112,G-8,14) for _ in range(4)]
    X,W0=x+26,150; top=G-140; shell(X,W0,top,'clap','#e8e4d4','#2f6f8f','#4f8f9a',331,rd=56,dent=False,corn=16); signband(X+8,top+10,W0-16,32,'#2f6f8f','FERRY','anton',24,'#fff4d8'); window(X+14,top+56,40,40,(331,1),frame='#2f6f8f',on=True,style='grid'); shop_door(X+90,top+50,40,90,'#e8784a',331,sign=None)
    for i,px in enumerate((x+6,x+w-24)): B.r(px,G-84 if i else G-60,16,82 if i else 58,'#6a4438'); B.r(px,G-84 if i else G-60,5,82 if i else 58,'#a8764c'); B.e(px-1,(G-90 if i else G-66),18,11,'#d8a878')
    px=x+w-52; B.e(px-6,G-46,34,34,'#e8784a'); B.e(px+3,G-37,16,16,'#a8764c'); [B.r(px+a,G-46+b,6,6,'#fff') for a,b in((8,0),(8,28),(-6,14),(22,14))]
    B.r(x+w-14,G-210,5,130,'#5a6070')
    for L in(B,E): L.e(x+w-20,G-224,16,18,'#ffe8a0')
    lit(x+w-12,G-214,70,60,'#ffd890',.7); lit(X+110,G,110,44,'#ffe0a0',.9)
def railyard():
    w=T*3; x=OX; B.a(noise(w,430,['#8a868e','#84808a','#908c94','#7c7882'],341),x,G-430); 
    for y in(G-392,G-318):
        [B.r(xx,y,10,40,'#6a4a3c') for xx in range(x,x+w-8,20)]; [ (B.r(x,yy,w,5,'#6a6a78'),B.r(x,yy,w,2,'#e4e8f0')) for yy in(y+6,y+30)]
    s,e=railcar('wagon')(); [B.a(s.i,x+30+i*252,G-318+34-134) for i in range(2)]
    def box(X,Y,c,l=112):
        k=ramp(c); B.p([(X,Y-52),(X+6,Y-70),(X+l-6,Y-70),(X+l,Y-52)],k[4]); B.r(X,Y-54,l,54,k[0]); B.r(X+1,Y-53,l-2,52,k[3]); [B.r(X+j,Y-51,3,48,k[2]) for j in range(6,l-4,9)]; B.r(X+1,Y-53,l-2,2,k[5]); dark(X,Y,l,5,.3)
    C=['#d8783c','#3f8f96','#c8443a','#e0b050','#5a7a9c','#6a9a5c']; R=rng('ry')
    for r,(Y,n) in enumerate(((G-190,4),(G-110,3))):
        for i in range(n):
            for z in range(2 if (i+r)%3 else 1): box(x+250+i*124,Y-z*56,C[(i*2+r+z*3)%6])
    # office
    shell(x+14,206,G-172,'panel','#d8d0c0','#c8503f','#7a7884',342,rd=54,corn=14,dent=False); roofbits(x+14,G-226,206,'av',342); upper(x+14,206,G-150,1,60,4,34,34,'grid','#f0ece0',343); signband(x+22,G-96,190,28,'#2a3a4c','FREIGHT YARD','slab',19,'#ffd070'); window(x+30,G-56,52,36,(344,0),frame='#f0ece0',on=True,style='grid'); shop_door(x+160,G-64,40,64,'#3f6a8c',344,sign=None)
    # gantry crane straddling the tracks
    y='#f0b830'; 
    for X in(x+300,x+560): B.r(X,G-560,14,370,'#8a6a18'); B.r(X+1,G-560,12,370,y); B.r(X+1,G-560,3,370,'#ffe08a'); [B.l((X+2,yy,X+11,yy+24),'#a87c18',2) for yy in range(G-550,G-200,26)]; B.r(X-10,G-196,34,14,'#2c2a3a')
    B.r(x+262,G-590,356,34,'#8a6a18'); B.r(x+262,G-589,356,30,y); B.r(x+262,G-589,356,4,'#ffe08a'); [B.l((x+266+i*22,G-562,x+282+i*22,G-584),'#a87c18',3) for i in range(15)]; B.r(x+420,G-600,54,46,'#c8443a'); B.r(x+426,G-586,42,20,'#3a566c'); E.r(x+426,G-586,42,20,'#ffe6a8'); [B.r(x+430+i*30,G-554,3,86,'#2c2a3a') for i in(0,1)]; box(x+392,G-414,'#5a7a9c')
    for L in(B,E): [L.r(X,G-600,8,8,'#ff5a4a') for X in(x+264,x+606)]
    for xx in range(x+230,x+w-4,10): B.r(xx,G-26,2,24,'#9aa4b0')
    B.r(x+230,G-27,w-236,2,'#d0d8e0'); lit(x+120,G+4,200,50,'#ffe0a0',.9); lit(x+446,G-480,260,190,'#ffe8b0',.7)
def register(r): r('busdepot',busdepot); r('station',station); r('metro',metro); r('ferry',ferry); r('railyard',railyard)
if __name__=='__main__':
    import sys; props.lamp(); props.smalls(); props.cars(); w=2500; o=S(w,2600,(106,166,86,255)); X=0
    for i,t in enumerate([tiles.road(5),wide(10,2),wide(5,2),wide(15,2),wide(10,3),wide(5,3),wide(15,3),wide(6,3),track(10)]): o.a(t.i,X,0); X+=262
    o.a(tiles.road(15).i,0,262); o.a(island().i,0,262); o.a(wide(15,2).i,262,262); o.a(island().i,262,262); o.a(tiles.road(10).i,524,262); o.a(track(5,True).i,524,262); X=786
    for m in(5,6,3,12,9,15): o.a(track(m).i,X,262); X+=262
    s,e=signal(); o.a(s.i,60,240); s,e=gate(); o.a(s.i,560,330); s,e=shelter(); o.a(s.i,20,20)
    x=y=0; y=560; rh=0
    for n,(i,e,ax,ay) in vehicles().items():
        if x+i.width>w: x=0;y+=rh+4;rh=0
        o.a(i,x,y); x+=i.width+6; rh=max(rh,i.height)
    y+=rh+10; x=0; import street as st; 
    for n,f in(('busdepot',busdepot),('station',station),('metro',metro),('ferry',ferry),('railyard',railyard)):
        st.clear(); f(); d=st.take(); o.a(d['i'],x,2560-d['i'].height); x+=d['i'].width+10
    o.i.convert('RGB').save(sys.argv[1])

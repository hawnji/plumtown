"""Neighbourhood art (1 px = 4 street px) and city art (1 px = 16 street px), both redrawn from one plan, not shrunk."""
from lib import *
BW,BH,XR=600,336,60; PX=660; COLS,ROWS=7,9; SC,SR=3,4     # block, cross road, sample block position in the city
WALL=['#b2503f','#c98a55','#8f4a48','#d9b98a','#7a86a0','#4f7f88','#a86a58','#cdb79a','#6a5a78','#c86a4a','#8a9a7a']; TRIM=['#efe2c6','#e4d2ac','#d8d8d4','#f4ecdc']; AWN=['#d8503c','#3f9a68','#e8925a','#3f7a9c','#8a5a9c','#e0b050']
SAMPLE=[dict(x=0,w=82,h=119,wall='#a34a3c',trim='#d8c09a',fl=4,n=5,shop=0,base='#c4a888',tank=1,esc=1),dict(x=82,w=75,h=95,wall='#d99a5a',trim='#f0e2c4',fl=2,n=4,shop=1,sc='#7a2f3c',aw='#e8925a',shut='#4f7f74'),
 dict(x=157,w=120,h=74,wall='#b23a36',trim='#eadcc4',fl=1,n=8,shop=2,sc='#efe2c6',tower=1),dict(x=295,w=57,h=92,wall='#2f6f78',trim='#f0dca8',fl=2,n=3,shop=1,sc='#1f4a58',aw=None,door='#d8503c',chim=1),
 dict(x=352,w=73,h=70,wall='#5a5470',trim='#8a7a98',fl=1,n=4,shop=1,sc='#c8382f',aw=None,neon=1),dict(x=425,w=85,h=98,wall='#e6d6b0',trim='#e6d6b0',fl=2,n=4,shop=1,sc='#2f7a58',aw='#3f9a68',win='#3f8f80'),dict(x=510,w=90,h=109,wall='#cfd8d4',trim='#eef4f0',fl=3,n=5,shop=3,sc='#8fa4a8',aw=None,cross=1)]
def zone(c,r):
    d=abs(c-SC)+abs(r-SR)
    if (c,r)==(SC,SR): return 'sample'
    if r<=2 and c<=3: return 'down'
    if c>=5 and r>=5: return 'ind'
    if d<=1 or r==SR and c<5: return 'main'
    return ['res','res','main','res','park'][(c*7+r*3)%5]
def plan(c,r):
    z=zone(c,r); R=rng('plan',c,r); 
    if z=='sample': return dict(z=z,row=SAMPLE,low='park')
    out=[]; x=0
    if z in('main','down'):
        while x<BW-30:
            w=R.randint(56,96) if z=='main' else R.randint(60,110); w=BW-x if BW-x-w<50 else w; tall=z=='down' and R.random()<.65; fl=R.randint(1,4) if not tall else R.randint(5,11)
            if BW-x>120 and R.random()<.12: out.append(dict(x=x,w=w,kind='gap')); x+=w; continue
            wall=R.choice(WALL) if not tall else R.choice(['#7a94a8','#5f7f98','#c8b89a','#8a7a90','#4f6f88','#b8a090']); out.append(dict(x=x,w=w,h=34+fl*21,wall=wall,trim=R.choice(TRIM),fl=fl,n=max(3,w//17),shop=R.choice([1,1,1,0]),sc=R.choice(['#7a2f3c','#1f4a58','#2f7a58','#c8382f','#4a4258','#3a5a8a']),aw=R.choice(AWN+[None,None]),tank=R.random()<.18,base='#b8a48c',tall=tall)); x+=w
        low=R.choice(['houses','park','houses','lot']) if z=='main' else R.choice(['plaza','lot','park'])
    elif z=='res':
        while x<BW-20: w=min(R.randint(58,76),BW-x); w=BW-x if BW-x-w<50 else w; out.append(dict(x=x,w=w,kind='house',wall=R.choice(['#e8d8b8','#d8a888','#a8c0c0','#e0c078','#c8d0b0','#d8b8b8']),rf=R.choice(['#a84a40','#6a5a70','#4a6a80','#8a5a40','#5a7a5a']),s=R.randint(0,99))); x+=w
        low='houses' if R.random()<.6 else 'park'
    elif z=='ind':
        while x<BW-20: w=min(R.randint(110,170),BW-x); w=BW-x if BW-x-w<100 else w; out.append(dict(x=x,w=w,kind='works',wall=R.choice(['#a86a58','#8a8a90','#c0a070','#7a8a88']),s=R.randint(0,99))); x+=w
        low='lot'
    else: low='park'
    return dict(z=z,row=out,low=low)
M=None;ME=None;ML=[]
def tree_m(x,y,c,R):
    q=ramp(c); M.e(x-3,y-2,16,6,(26,16,56,70)) if 0 else None
    M.i.alpha_composite(Image.new('RGBA',(14,4),(26,16,56,80)),(min(max(0,x),M.w-14),min(max(0,y-2),M.h-4))); M.r(x-1,y-12,3,12,'#5a3a38'); M.r(x-1,y-12,1,12,'#8a5f4c')
    M.e(x-10,y-32,21,23,q[0]); 
    for k in range(120):
        a=R.uniform(0,6.28); d=math.sqrt(R.random())*.95; dx,dy=9.5*d*math.cos(a),10.5*d*math.sin(a); t=.22-(dx*.05+dy*.09)+R.uniform(-.3,.3); M.r(int(x+dx),int(y-21+dy),2,1,q[1] if t<-.55 else q[2] if t<-.1 else q[3] if t<.45 else q[4])
def bush_m(x,y,w,c,R): 
    q=ramp(c); M.r(x,y,w,7,q[1]); 
    for i in range(w*3): M.r(x+R.randint(0,w-2),y+(j:=R.randint(0,5)),2,1,q[4] if j<2 else q[3] if j<4 else q[2])
def roof_m(x,y,w,d,trim,R,b):
    q=ramp(trim); g=R.choice(['#8a8690','#9a9488','#7a7684','#a09a90']); M.r(x,y,w,d,q[1]); M.a(noise(w-2,d-1,[g,g,mul(g,.95)],x+y),x+1,y); M.r(x,y,w,2,q[4]); M.r(x,y,2,d,q[3]); M.r(x+w-2,y,2,d,q[2]); M.r(x+2,y+2,w-4,2,mul(g,.75))
    xx=x+8
    while xx<x+w-18:
        k=R.random()
        if b.get('tank') and xx<x+w-30 and xx>x+w//3: 
            t=ramp('#a8693f'); M.r(xx+1,y+12,1,8,'#3a2838'); M.r(xx+11,y+12,1,8,'#3a2838'); M.r(xx,y+3,13,11,t[0]); M.r(xx+1,y+3,11,10,t[3]); M.r(xx+2,y+3,2,10,t[4]); M.r(xx+9,y+3,3,10,t[1]); M.p([(xx-1,y+3),(xx+6,y-4),(xx+13,y+3)],'#7a8088'); b=dict(b,tank=0)
        elif k<.5: M.r(xx,y+6,11,10,'#4a4858'); M.r(xx+1,y+7,9,3,'#e0e4e0'); M.r(xx+1,y+10,9,5,'#b0b4b4'); M.r(xx+4,y+8,3,1,'#5a5868')
        elif k<.7: M.r(xx,y+7,3,7,'#5a5868'); M.r(xx-1,y+6,5,2,'#d0d4d4')
        elif k<.85: M.r(xx,y+7,13,8,'#e0e8e8'); M.r(xx+1,y+8,11,6,'#5f90a4'); M.r(xx+4,y+8,1,6,'#e0e8e8'); M.r(xx+8,y+8,1,6,'#e0e8e8')
        xx+=R.randint(15,28)
def win_m(x,y,w,h,f,R,p=.6):
    q=ramp(f); M.r(x-1,y-1,w+2,h+2,q[3]); M.r(x-1,y-1,w+2,1,q[5]); M.r(x,y,w,h,'#3a5a74'); M.r(x,y,w,h//2,'#5a88a0'); M.r(x,y,w,1,'#2c3a54'); M.l((x+1,y+h-2,x+w-2,y+1),'#a4d0d8'); M.r(x,y+h//2,w,1,q[3]); M.r(x-2,y+h+1,w+4,1,q[2])
    if R.random()<p: c=R.choice(['#ffd890','#ffc870','#fff0b0','#ffb878']); ME.r(x,y,w,h,c); ME.r(x,y+h//2,w,1,mul(c,.55)); R.random()<.5 and ME.r(x,y,2,h,mul(c,.8))
def building(b,ox,G,R):
    x,w,h=ox+b['x'],b['w'],b['h']; t=G-h; q=ramp(b['trim']); W_=ramp(b['wall']); d=22
    roof_m(x,t-d,w,d,b['trim'],R,b)
    M.r(x,t,w,h,W_[3]); 
    for yy in range(t+1,G,3): 
        for k in range(w//9): xx=x+R.randint(0,w-4); M.r(xx,yy,R.randint(2,4),1,W_[2] if R.random()<.6 else W_[4])
    M.r(x+w-1,t,1,h,W_[1]); M.r(x,t,1,h,W_[4]); M.r(x-1,t-2,w+2,5,q[3]); M.r(x-1,t-2,w+2,1,q[5]); M.r(x-1,t+2,w+2,1,q[1]); [M.r(i,t+3,1,1,q[4]) for i in range(x,x+w,3)]; M.r(x,t+3,w,1,W_[1])
    n=b['n']; ww=9 if w/n>13 else 7; gap=w/n; fh=(h-36)/max(1,b['fl']) if not b.get('tall') else 21
    for f in range(b['fl']):
        y=int(t+8+f*fh)
        if b.get('tall') and b['wall'] in('#7a94a8','#5f7f98','#4f6f88'):
            M.r(x+3,y,w-6,13,'#3f6480'); M.r(x+3,y,w-6,4,'#7ab0c4'); [M.r(i,y,1,13,W_[4]) for i in range(x+3,x+w-3,7)]
            for i in range(x+4,x+w-9,7):
                if R.random()<.5: ME.r(i,y,6,13,R.choice(['#ffe0a0','#e8f0d0','#ffd080']))
            continue
        for i in range(n):
            if b.get('tower') and i>=n-2: continue
            xx=int(x+gap*(i+.5)-ww/2); win_m(xx,y,ww,13,b.get('win',b['trim']),R)
            if b.get('shut'): M.r(xx-4,y-1,2,15,b['shut']); M.r(xx+ww+2,y-1,2,15,b['shut'])
        if b.get('esc'): e=x+int(w*.42); M.r(e,y+14,32,1,'#2c2a3a'); [M.r(e+i,y+9,1,5,'#2c2a3a') for i in range(0,32,2)]; M.r(e,y+8,32,1,'#4a4a60'); f<b['fl']-1 and M.l((e+8,y+15,e+22,y+15+int(fh)-1),'#2c2a3a',2)
    s=b['shop']
    if s==0:
        z=ramp(b['base']); M.r(x,G-28,w,28,z[3]); M.r(x,G-28,w,1,z[5]); [M.r(x,yy,w,1,z[2]) for yy in range(G-24,G,5)]; win_m(x+8,G-22,12,14,b['trim'],R,1); win_m(x+w-20,G-22,12,14,b['trim'],R,1); M.r(x+w//2-7,G-22,14,22,z[4]); M.r(x+w//2-5,G-19,10,19,'#2f6a5a'); M.r(x+w//2,G-19,1,19,'#1a3a38'); ME.r(x+w//2-5,G-19,10,3,'#ffd890'); ML.append((x+w//2,G+2,20,10,'#ffc070',.7))
    elif s==2:
        c=ramp('#c8403a'); M.r(x+9,G-41,68,9,q[4]); [M.r(x+13+i*4,G-38,3,3,'#8a2430') for i in range(15)]
        for i in(0,1):
            xx=x+6+i*45; M.r(xx-2,G-31,42,31,q[3]); M.r(xx-2,G-31,42,1,q[5]); M.r(xx,G-28,38,28,c[3] if i==0 else '#7a6a68'); 
            if i==0: [M.r(xx,yy,38,1,c[1]) for yy in range(G-22,G,7)]; [(M.r(xx+2+j*7,G-20,5,4,'#5a88a0'),ME.r(xx+2+j*7,G-20,5,4,'#ffd890')) for j in range(5)]
            else: ME.r(xx,G-28,38,28,'#d8b888'); [(L.r(xx+3+j*5,G-23,4,3,'#d8382f'),L.r(xx+3+j*5,G-19,4,7,'#d8a850')) for j in range(5) for L in(M,ME)]
        tx=x+w-24; tt=G-118; roof_m(tx,tt-14,24,14,b['trim'],rng('q'),{}); M.a(brick(24,118,'#a83431',5,4,3),tx,tt); M.r(tx-1,tt-1,26,4,q[4]); M.r(tx-1,tt+3,26,1,q[1]); M.r(tx+5,tt+7,14,17,'#4a2a38'); [M.r(tx+5,yy,14,1,'#8a5a58') for yy in range(tt+9,tt+24,3)]
        for L in(M,ME): L.e(tx+6,tt+29,13,13,'#4a2030' if L is M else (0,0,0,0)); L.e(tx+7,tt+30,11,11,'#fff6e0'); L.r(tx+12,tt+32,1,4,'#2a1830'); L.r(tx+12,tt+35,3,1,'#2a1830')
        win_m(tx+8,tt+52,9,13,b['trim'],R,1); M.r(tx+7,G-22,11,22,'#8a2430'); ML.append((x+70,G+4,36,14,'#ffc878',.9))
    else:
        c=ramp(b['sc']); M.r(x,G-24,w,24,c[2] if s==1 else c[3]); M.r(x+1,G-35,w-2,9,c[1]); M.r(x+2,G-34,w-4,7,c[3]); M.r(x+2,G-34,w-4,1,c[5]); k=w//2-min(26,w//2-8); [(M.r(i,G-32,2,3,'#ffe8b0'),ME.r(i,G-32,2,3,'#ffe8a0')) for i in range(x+k,x+w-k,3)]
        door=x+w-17 if b.get('door') or b.get('neon') else x+w//2-5
        for a,z_ in((x+4,door-3),(door+13,x+w-4)):
            if z_-a>8:
                M.r(a-1,G-22,z_-a+2,16,q[3]); M.r(a,G-21,z_-a,14,'#6a7a80'); ME.r(a,G-21,z_-a,14,'#ffdc98' if s==1 else '#e0f4e0'); 
                for i in range(a+1,z_-2,3):
                    g=R.choice(['#d8483f','#e8a030','#4f8f4c','#3f7a9c','#e8dcc0','#c85a8a'])
                    for yy in(G-16,G-10): M.r(i,yy,2,3,mul(g,.8)); ME.r(i,yy,2,3,g)
                M.l((a+2,G-9,a+9,G-19),'#c8e0e0')
        M.r(door-1,G-22,12,22,c[0]); M.r(door,G-21,10,21,b.get('door','#c8683c')); M.r(door+2,G-19,6,9,'#6a7a80'); ME.r(door+2,G-19,6,9,'#ffd080'); ML.append((x+w//2,G+3,int(w*.45),13,'#ffc870',.85))
        if b.get('aw'):
            a=ramp(b['aw']); [M.r(x+i,G-26,4,7 if 1 else 0,(a if (i//4)%2 else ramp('#f6ead0'))[4]) or M.r(x+i,G-20,4,3,(a if (i//4)%2 else ramp('#f6ead0'))[2]) for i in range(1,w-3,4)]; ME.d.rectangle((x,G-26,x+w,G-18),fill=(0,0,0,0)); M.r(x+3,G-17,w-6,2,mul(b['sc'],.4))
    if b.get('neon'):
        for L in(M,ME): L.r(x+16,t-38,41,21,'#241a34'); L.r(x+18,t-27,14,2,'#ff6a5a'); L.r(x+20,t-25,10,2,'#ff6a5a'); L.r(x+22,t-23,6,1,'#ff6a5a'); [L.r(x+21+i*3,t-34+(i%2),1,5,'#ffd060') for i in range(3)]; [L.r(x+36+i*4,t-34,3,3,'#5ae0d0') for i in range(5)]; [L.r(x+38+i*4,t-29,3,3,'#5ae0d0') for i in range(4)]; [L.r(x+36+i*3,t-23,2,2,'#ff6a5a') for i in range(6)]
        M.r(x+20,t-17,1,12,'#241a34'); M.r(x+52,t-17,1,12,'#241a34'); ML.append((x+36,t-28,50,32,'#ff7a90',.8))
    if b.get('cross'):
        M.r(x+w-19,t+5,13,h-40,'#e8784a'); M.r(x+w-19,t+5,1,h-40,'#ffb890')
        for L in(M,ME): L.r(x+w-14,t+8,4,10,'#fff6e4'); L.r(x+w-17,t+11,10,4,'#fff6e4'); [L.r(x+w-14,t+25+i*7,4,4,'#fff6e4') for i in range(6)]
    if b.get('chim'): M.a(brick(9,16,'#a34a3c',3,4,3),x+44,t-30); M.r(x+43,t-32,11,2,'#c87850')
def house(b,ox,G,R,big=True):
    R=rng('house',b['s'],b['x']); x,w=ox+b['x'],b['w']; q=ramp(b['wall']); rf=ramp(b['rf']); hw=w-R.randint(14,20); hx0=x+R.randint(4,8); t=G-32
    M.r(x,G-4,w,1,'#f4f0e4'); 
    M.r(hx0,t,hw,26,q[3]); [M.r(hx0,yy,hw,1,q[2]) for yy in range(t+3,G-7,3)]; M.r(hx0+hw-2,t,2,26,q[2])
    M.p([(hx0-4,t+2),(hx0+4,t-24),(hx0+hw-5,t-24),(hx0+hw+3,t+2)],rf[3]); [M.l((hx0-3+int((t-yy)*.3)+1,yy,hx0+hw+2-int((t-yy)*.3)-1,yy),rf[2]) for yy in range(t-21,t+1,4)]; M.r(hx0+4,t-24,hw-9,1,rf[5]); M.r(hx0-4,t+2,hw+8,2,rf[1])
    M.r(hx0+hw-16,t-30,6,12,'#a35a48'); M.r(hx0+hw-17,t-31,8,2,'#d8a888'); 
    dx=hx0+hw//2-4; win_m(hx0+5,t+8,10,10,'#f4ecdc',R); win_m(hx0+hw-16,t+8,10,10,'#f4ecdc',R); M.r(dx,t+8,8,18,R.choice(['#a8483a','#3f6a7a','#4a7a50'])); M.r(dx-2,t+6,12,2,'#fff4e0'); M.r(dx+1,G-6,6,6,'#d8c8a8')
    bush_m(hx0+2,G-10,12,'#4f8f4c',R); bush_m(hx0+hw-14,G-10,12,'#5a9a50',R); tree_m(x+w-7,G-3,R.choice(['#5a9a4c','#6fa848','#d8783c','#d87a9a']),R); ML.append((dx+4,G-4,12,8,'#ffc070',.5))
    for i in range(x+1,x+w,4): 
        if not dx-1<i<dx+8: M.r(i,G-7,2,6,'#f8f4e8'); M.r(i+1,G-7,1,6,'#c8c0b8')
def works(b,ox,G,R):
    R=rng('w',b['s'],b['x']); x,w=ox+b['x']+4,b['w']-10; q=ramp(b['wall']); t=G-52
    n=w//30
    for i in range(n): xx=x+i*w//n; x1=x+(i+1)*w//n; M.p([(xx,t),(xx,t-20),(x1-1,t)],'#8a94a0'); M.p([(xx,t-20),(xx+6,t-34),(x1+4,t-14),(x1-1,t)],'#b8c0c4'); M.l((xx,t-20,x1-1,t),'#e4e8e8')
    M.r(x,t,w,52,q[3]); [M.r(x,yy,w,1,q[2]) for yy in range(t+3,G,4)]; M.r(x,t,w,2,q[5]); M.r(x+w-3,t,3,52,q[1])
    for i in range(x+6,x+w-16,18): win_m(i,t+8,12,11,'#8a94a0',R,.5)
    for i in range(x+12,x+w-30,42): M.r(i-1,G-25,26,25,q[0]); M.r(i,G-24,24,24,'#9aa4a8'); [M.r(i,yy,24,1,'#6a7480') for yy in range(G-24,G,4)]
    for i in range(1+(w>120)): xx=x+20+i*34; M.a(brick(10,70,'#a8564a',7,4,3),xx,t-78); M.r(xx-1,t-80,12,4,'#d8c0a0'); M.r(xx,t-66,10,4,'#f0ece0')
    ML.append((x+w//2,G+2,w//2,12,'#ffd8a0',.6))
def low(kind,ox,oy,R,sample):
    y=oy+266
    M.a(noise(BW,BH-266,['#6aa656','#6aa656','#6fab59','#66a154'],ox+oy,24),ox,y)
    if kind=='park':
        for i in range(400): M.r(ox+R.randint(0,BW-2),y+R.randint(0,68),1,2,R.choice(['#4f9450','#7ab860','#f8f0e0']))
        M.a(noise(BW,11,['#e0cba0','#dac59a'],1),ox,oy+304); M.r(ox,oy+315,BW,1,'#4f8a48')
        px,pw=(225,130) if sample else (R.randint(100,360),120)
        M.a(noise(pw,70,['#dcb088','#d4a67e','#e2ba94'],2),ox+px,y); [M.r(ox+px,yy,pw,1,'#c0926e') for yy in range(y+2,y+70,4)]; M.r(ox+px-1,y,1,70,'#eadcc8'); M.r(ox+px+pw,y,1,70,'#eadcc8')
        for a,z in((3,px-20),(px+pw+6,BW-4)): bush_m(ox+a,y+1,z-a,'#3f7f4c',R) if z-a>10 else 0
        for a in ((15,140,390,515) if sample else [v for v in range(20,540,130) if v+55<px or v>px+pw]):
            c=R.choice(['#f0607a','#f7c548','#b070d0','#fff']); M.e(ox+a,oy+282,55,14,'#7a5040'); [M.r(ox+a+27+int(24*(d:=math.sqrt(R.random()))*math.cos(t:=R.uniform(0,6.3))),oy+288+int(5*d*math.sin(t)),2,2,R.choice([c,c,'#fff0d0','#3f7f48'])) for _ in range(90)]
        fx,fy=(ox+302,oy+302) if sample else (ox+px+pw//2,oy+302)
        M.e(fx-30,fy-11,60,29,'#5a5068'); M.e(fx-30,fy-12,60,27,'#d8cfc4'); M.e(fx-26,fy-9,52,20,'#4fa8c0'); [M.r(fx-20+R.randint(0,38),fy-5+R.randint(0,12),3,1,'#a8e0e8') for _ in range(16)]; M.r(fx-3,fy-10,7,10,'#a8a0a0'); M.e(fx-13,fy-14,27,10,'#e8e0d4'); M.e(fx-10,fy-13,21,6,'#6ac0d4'); M.r(fx-1,fy-22,3,10,'#d8cfc4'); ML.append((fx,fy,38,18,'#70d0e8',.8))
        if sample:
            kx=ox+247; ky=oy+296
            for L in(M,ME): L.r(kx-17,ky-28,34,16,'#e8c890' if L is M else '#ffdc98'); [L.r(kx-15+i*4,yy,3,3,R.choice(['#f0607a','#f7c548','#b070d0','#fff'])) for i in range(8) for yy in(ky-24,ky-17)]; L.r(kx-3,ky-21,6,8,'#d8503c'); L.r(kx-2,ky-25,4,4,'#a86a48'); L.r(kx-3,ky-27,6,2,'#2a2030'); L.r(kx-13,ky-44,26,6,'#fff4dc'); [L.r(kx-10+i*3,ky-42,2,2,'#b83a5a') for i in range(7)]
            M.r(kx-18,ky-13,37,13,'#3a7a6c'); M.r(kx-19,ky-14,39,2,'#f4e4c4'); [M.r(kx-19+i*4,ky-38,4,9,'#e0607a' if i%2 else '#f4ecd8') for i in range(10)]; ML.append((kx,ky+2,30,12,'#ffd088',.9))
        spots=[(17,329,'#5a9a4c'),(112,332,'#6fa848'),(200,333,'#d8783c'),(385,332,'#d8783c'),(447,330,'#5a9a4c'),(515,333,'#d87a9a'),(582,331,'#6fa848')] if sample else [(v+R.randint(-10,10),R.randint(326,333),R.choice(['#5a9a4c','#6fa848','#5a9a4c','#d8783c','#d87a9a'])) for v in range(24,590,44)]
        return spots
    if kind=='houses':
        x=0
        while x<BW: w=min(R.randint(60,74),BW-x); w=BW-x if BW-x-w<56 else w; house(dict(x=x,w=w,wall=R.choice(['#e8d8b8','#d8a888','#a8c0c0','#e0c078','#c8d0b0','#d8b8b8']),rf=R.choice(['#a84a40','#6a5a70','#4a6a80','#8a5a40','#5a7a5a']),s=R.randint(0,99)),ox,oy+330,R); x+=w
    elif kind=='lot':
        M.a(noise(BW-16,60,['#6a6878','#6e6c7c','#666474'],3),ox+8,y+4); 
        for x in range(ox+16,ox+BW-24,24): 
            M.r(x,y+6,1,20,'#e4e0dc'); M.r(x,y+42,1,20,'#e4e0dc')
            for yy in(y+8,y+44):
                if R.random()<.6: car_top(x+4,yy,R.choice(['#3f8fa8','#d8584a','#e8e4dc','#5a7a58','#7a5a9c','#f5b82e']))
    elif kind=='plaza':
        M.a(noise(BW,70,['#d8ccb8','#d2c6b2','#ded2be'],4),ox,y); [M.r(ox,yy,BW,1,'#c0b4a2') for yy in range(y+5,y+70,6)]; return [(v,R.randint(300,330),R.choice(['#5a9a4c','#6fa848'])) for v in range(20,590,38)]
    return []
def car_top(x,y,c): q=ramp(c); M.r(x-1,y-1,16,19,q[0]); M.r(x,y,14,17,q[3]); M.r(x+1,y+3,12,4,'#3a566c'); M.r(x+1,y+7,12,5,q[4]); M.r(x+1,y+12,12,2,'#3a566c'); M.r(x,y+14,2,2,'#fff4c8'); M.r(x+12,y+14,2,2,'#fff4c8')
def lamp_m(x,y,L): L.append((x,y)); ML.append((x,y-1,42,18,'#ffc874',1.05)); ML.append((x,y-40,14,14,'#ffd890',.5))
def block_mid(c,r,ox,oy):
    p=plan(c,r); R=rng('mid',c,r); G=oy+175; smp=p['z']=='sample'
    M.a(noise(PX,BH,['#6aa656','#6aa656','#6fab59','#66a154'],c*9+r,24),ox,oy)
    M.a(noise(BW,10,['#c9b48c','#c4ae86'],5),ox,oy+15); M.r(ox,oy+25,BW,5,'#a8754c'); M.r(ox,oy+25,BW,1,'#d8a878')
    # streets: main and cross
    def road(x,y,w,h): M.a(noise(w,h,['#5b5a6c','#5b5a6c','#5f5e70','#575668'],x+y,30),x,y)
    M.a(noise(BW,21,['#cfc4b4','#c9bdad','#d5cbbb'],6),ox,G); [M.r(ox+i,G,1,21,'#b4a89c') for i in range(0,BW,8)]; [M.r(ox,G+j,BW,1,'#b4a89c') for j in(7,14)]; M.r(ox,G,BW,1,'#8a8088')
    road(ox,G+21,PX,54); M.a(noise(BW,14,['#cfc4b4','#c9bdad','#d5cbbb'],7),ox,G+77); [M.r(ox+i,G+77,1,14,'#b4a89c') for i in range(0,BW,8)]; M.r(ox,G+84,BW,1,'#b4a89c')
    road(ox+BW+6,oy,XR-12,BH)
    for x in(ox+BW,ox+PX-6): M.a(noise(6,BH,['#cfc4b4','#c9bdad'],8),x,oy)
    road(ox+BW,G+21,XR,56)
    for yy in range(oy,oy+BH,12): 
        if not G+14<yy<G+84: M.r(ox+BW+XR//2,yy,1,6,'#f0c050')
    M.r(ox,G+21,BW,2,'#e2dace'); M.r(ox,G+23,BW,1,'#8e8490'); M.r(ox,G+75,BW,2,'#e2dace'); M.r(ox,G+55,BW,1,'#f0c050'); M.r(ox,G+57,BW,1,'#f0c050')
    cw=273 if smp else 580
    [M.r(ox+cw,G+27+i*6,28 if smp else 16,3,'#ece8e2') for i in range(8)]
    if not smp: [M.r(ox+3,G+27+i*6,14,3,'#ece8e2') for i in range(8)]
    for i in range(5,BW,42): 
        if not cw-10<i<cw+30: M.r(ox+i,G+27,1,10,'#c8c4c8')
    # rear gardens, then buildings, back to front
    for i in range(12): tree_m(ox+R.randint(12,BW-12),oy+R.randint(34,46),R.choice(['#4f8f50','#5f9a50','#4a8650']),R)
    if smp: 
        M.r(ox+295-18,G-75,18,75,'#4a3440'); M.r(ox+277,G-75,18,1,'#a08a88'); M.r(ox+279,G-15,7,12,'#4f7f5a'); M.r(ox+279,G-15,7,2,'#8ac098'); M.r(ox+287,G-14,7,12,'#4a6a8c'); M.r(ox+287,G-14,7,2,'#8ab0d0'); M.r(ox+282,G-81,4,6,'#e08a3c'); M.r(ox+282,G-84,4,4,'#e08a3c')
        for i in range(8): tree_m(ox+R.randint(165,420),oy+R.randint(50,66),R.choice(['#4f8f50','#5f9a50']),R)
    if p['z']=='res' and p['row']:
        for b in p['row']: 
            b2=dict(b,s=b['s']+7,rf=R.choice(['#a84a40','#6a5a70','#4a6a80','#8a5a40','#5a7a5a']),wall=R.choice(['#e8d8b8','#d8a888','#a8c0c0','#e0c078'])); house(b2,ox,oy+98,R)
            if R.random()<.35: M.r(ox+b['x']+14,oy+104,26,11,'#e8e0d0'); M.r(ox+b['x']+16,oy+105,22,9,'#4fb0c8'); M.r(ox+b['x']+18,oy+107,8,1,'#b0e8f0')
    for b in p['row']:
        k=b.get('kind')
        if k=='house': house(b,ox,G-4,R)
        elif k=='works': works(b,ox,G-2,R)
        elif k=='gap':
            for i in range(b['x']+14,b['x']+b['w']-8,20): tree_m(ox+i,G-R.randint(4,40),'#5a9a4c',R)
        else: building(b,ox,G,R)
    if not p['row']:
        for i in range(46): tree_m(ox+R.randint(14,BW-14),oy+60+i*2+R.randint(0,18),R.choice(['#5a9a4c','#6fa848','#d8783c','#d87a9a','#4f8f50']),R)
    M.i.alpha_composite(Image.new('RGBA',(BW,2),(26,16,56,80)),(ox,G))
    tr=low(p['low'],ox,oy,R,smp)
    lamps=[]
    for x in((42,154,259,348,423,501,584) if smp else range(30,BW,95)): lamp_m(ox+x,G+19,lamps)
    for x in((60,190,370,482,580) if smp else range(70,BW,110)): lamp_m(ox+x,G+90,lamps)
    if smp: lamp_m(ox+232,oy+322,lamps); lamp_m(ox+349,oy+322,lamps); [ (M.p([(ox+x-13,G+3),(ox+x,G-7),(ox+x+13,G+3)],'#e8925a'),M.p([(ox+x-6,G+3),(ox+x,G-7),(ox+x+5,G+3)],'#f6ead0'),M.r(ox+x,G+3,1,12,'#e8dcc8'),M.r(ox+x-5,G+9,11,3,'#fff')) for x in(95,145)]; [ (M.r(ox+x,G+1,22,6,'#c89860'),[M.r(ox+x+1+i*2,G-1,2,3,['#e84a3c','#f29a30','#8ac048'][i//4]) for i in range(10)]) for x in(433,480)]; [M.r(ox+x,oy+298,20,4,'#b87a48') or M.r(ox+x,oy+298,20,1,'#e0b080') for x in(65,150,395,520)]; [bush_m(ox+x,G+1,14,'#4f9a50',R) or M.r(ox+x+1,G+7,12,5,'#c8795a') for x in(24,51,542,564)]
    return lamps,[(ox+x,oy+y,col) for x,y,col in tr]
def mid():
    global M,ME
    M,ME=S(PX*3,BH*3),S(PX*3,BH*3); LP,T=[],[]
    for r in range(3):
        for c in range(3): l,t=block_mid(SC-1+c,SR-1+r,c*PX,r*BH); LP+=l; T+=t
    return M,ME,ML,LP,T
def sprites():
    "small figures, cars, lamp and tree for the neighbourhood view"
    from people import OUT,SK
    o={}
    for k,p in OUT.items():
        s=S(12*6,20); kid=p.get('kid')
        for f in range(6):
            x=f*12+3; w=f<4; b=[0,-1,0,-1,0,0][f]; h=4 if kid else 5; y0=18; ink=ramp(p['bot'])[0]
            hatc={'fire':'#e8b82e','chef':'#fbf6ea','hard':'#f4c838','sun':'#ecd08c'}.get(p.get('hat'),p.get('hatc',p['hair'])); 
            lg=p['bot'] if p.get('legs','t')=='t' else SK[p['sk']]; dx=[(0,3),(1,2),(3,0),(1,2),(0,3),(0,3)][f]; ly=y0-(3 if kid else 5)
            for i,d in enumerate(dx): s.r(x+d,ly,2,y0-ly-1,mul(lg,.75) if i else lg); s.r(x+d,y0-1,2+(1 if w else 0),1,p.get('shoe','#4a3a48'))
            ty=ly-h+b; tc=p.get('skirt') and p['top'] or p['top']; s.r(x-1,ty,7,h+1,ramp(tc)[1]); s.r(x,ty,5,h+(1 if p.get('kind') in('coat','dress') else 0),tc); s.r(x+4,ty,1,h,ramp(tc)[2])
            if p.get('kind')=='turnout': s.r(x,ty+2,5,1,'#e8f060')
            if p.get('kind')=='hivis': s.r(x+1,ty,1,h,'#fff'); s.r(x,ty+3,5,1,'#fff')
            if p.get('kind')=='apron': s.r(x+1,ty+1,4,h+2,'#fffaf0')
            if p.get('kind')=='stripe': s.r(x,ty+2,5,1,p['stripe']); s.r(x,ty+4,5,1,p['stripe'])
            if p.get('pack'): s.r(x-2,ty+1,2,4,p['pack'])
            if p.get('bag') in('case','shop','satchel'): s.r(x-1,ty+h,4,3,dict(case='#7a4a34',shop='#e0b880',satchel='#3a6aa8')[p['bag']])
            hy=ty-5; s.r(x-1,hy,7,5,ramp(p['hair'])[0]); s.r(x,hy+1,5,4,SK[p['sk']]); s.r(x,hy,5,1,p['hair']); s.r(x-1,hy,2,3 if p.get('style')!='long' else 7,p['hair']); s.r(x+2,hy+2,1,1,'#2a1830'); s.r(x+4,hy+2,1,1,'#2a1830')
            if p.get('hat'): s.r(x-1,hy-1,7,2,hatc); s.r(x,hy-2,5,1,hatc); p['hat'] in('fire','cap','sun','hard') and s.r(x+5,hy+0,2,1,hatc); p['hat']=='chef' and s.r(x-1,hy-4,7,3,hatc)
            if p.get('style')=='afro': s.r(x-2,hy-1,9,2,p['hair']); s.r(x-2,hy,2,4,p['hair'])
            if p.get('style') in('bun','pony'): s.r(x-2,hy+(0 if p['style']=='bun' else 2),2,3,p['hair'])
        o['p_'+k]=(s,None,3+3,18)
    def car(n,L,H,c,kind):
        for tag in'RLP':
            s,e=S(L+2,H+2),S(L+2,H+2); q=ramp(c); g='#3a566c'
            if kind=='car':
                s.p([(1,H//2),(L//4-2,H//2-1),(L//4+2,3),(L*3//5,3),(L*3//4,H//2-1),(L-1,H//2+2),(L,H-4),(1,H-4)],q[0]); s.r(1,H//2+1,L-1,H-H//2-5,q[3]); s.r(1,H//2,L//4,2,q[4]); s.r(L*3//4-1,H//2,L//4,2,q[4]); s.p([(L//4,H//2),(L//4+3,3),(L*3//5-1,3),(L*3//4-1,H//2)],q[3]); s.r(L//4+3,2,L*3//5-L//4-4,3,q[5]); s.r(L//4+2,6,L//7+1,H//2-6,g); s.r(L//4+L//7+4,6,L//7+2,H//2-6,g); tag!='P' and s.r(L//4+L//7+6,7,3,3,'#c88a60')
            else:
                s.r(1,3,L,H-6,q[0]); s.r(2,7,L-2,H-11,q[3]); s.r(3,3,L-5,4,'#e8f0ec' if kind=='bus' else q[5]); s.r(2,7,L-2,1,q[5])
                if kind=='bus':
                    for i in range(6): X=4+i*9+(8 if i>2 else 0); s.r(X,9,8,9,g); e.r(X,9,8,9,'#ffe6a8'); [z.r(X+3,12,3,3,['#c88a60','#f0c39c','#7a4a34'][i%3]) or z.r(X+2,15,5,3,AWN[i]) for z in(s,e) if i!=3]
                    s.r(2,H-13,L-2,4,'#f4ecd8'); s.r(31,9,7,H-14,'#4a7088'); s.r(62,9,8,H-14,'#4a7088'); e.r(31,9,7,H-18,'#ffe6a8')
                if kind=='van': s.r(L*3//4,8,7,7,g); s.r(3,H-12,L//2+4,3,'#e8925a'); [s.r(6+i*3,10,2,3,'#8f3a44') for i in range(7)]
                if kind=='engine': s.r(3,2,44,4,'#e4e8ec'); [s.r(4+i*3,3,1,2,'#3a3848') for i in range(14)]; [s.r(4+i*14,9,12,9,'#c0c6ce') for i in range(3)]; [s.r(4+i*14,yy,12,1,'#8a90a0') for i in range(3) for yy in(11,14,17)]; s.r(2,H-11,L-2,2,'#f4d048'); s.r(49,9,6,8,g); s.r(57,9,8,8,g); s.r(51,1,5,2,'#f0483c'); s.r(56,1,5,2,'#4a8af0'); e.r(51,1,5,2,'#ff6a58'); e.r(56,1,5,2,'#6aa0ff')
            for X in(L//5-2,L*4//5-4): s.e(X,H-9,9,9,'#1c1828'); s.e(X+3,H-6,3,3,'#c4c8d0')
            s.r(L-1,H-10,2,3,'#fff4c8'); s.r(1,H-10,1,3,'#d8303a'); e.r(L-1,H-10,2,3,'#fffbe0'); e.r(1,H-10,1,3,'#ff5048')
            if n=='taxi': [s.r(2+i*2,H//2+3+(i%2),2,1,'#1f1c2c') for i in range(L//2-1)]; [z.r(L//2-7,0,11,3,'#fff2c0') or z.r(L//2-5,1,7,1,'#3a2020') for z in(s,e)]
            if tag=='L': s.i=s.i.transpose(0); e.i=e.i.transpose(0)
            if tag=='P': e=S(L+2,H+2)
            o['m_'+n+tag]=(s,e,(L+2)//2,H)
    car('taxi',37,22,'#f5b82e','car'); car('car0',37,21,'#3f8fa8','car'); car('car1',30,21,'#d8584a','car'); car('car2',31,21,'#e8e4dc','car'); car('car3',37,21,'#5a7a58','car'); car('car4',30,21,'#7a5a9c','car'); car('van',40,24,'#f4e6cc','van'); car('bus',73,33,'#2f8f9a','bus'); car('engine',68,31,'#d8342e','engine')
    s,e=S(9,48),S(9,48); s.r(3,10,2,37,'#3a4a58'); s.r(3,10,1,37,'#8a9aa8'); s.r(2,44,5,4,'#3a4a58'); s.p([(0,4),(8,4),(6,11),(2,11)],'#2a3440'); [z.r(2,5,5,5,'#fff2bc') for z in(s,e)]; s.r(0,3,9,1,'#3a4a58'); s.r(2,1,5,2,'#4a5a68'); s.r(6,15,4,9,'#c8503f'); o['m_lamp']=(s,e,4,47)
    for i,c in enumerate(('#5a9a4c','#6fa848','#d8783c','#d87a9a')):
        t=S(54,62); q=ramp(c); R=rng('tm',i); t.r(25,40,5,20,'#3a2430'); t.r(26,40,3,20,'#7a5040'); t.r(26,40,1,20,'#a87a60')
        bl=((15,28,11),(38,29,11),(27,31,12),(27,20,14),(28,11,10))
        for x,y,r in bl: t.e(x-r-1,y-r-1,2*r+3,2*r+3,q[0])
        for x,y,r in bl:
            t.e(x-r,y-r,2*r+1,2*r+1,q[1])
            for k in range(r*r*2):
                a=R.uniform(0,6.28); d=r*math.sqrt(R.random())*.95; dx,dy=d*math.cos(a),d*math.sin(a); v=(-dx*.5-dy*.95)/r+R.uniform(-.3,.3); t.r(int(x+dx),int(y+dy),2,1,q[1] if v<-.62 else q[2] if v<-.12 else q[3] if v<.45 else q[4] if v<.9 else q[5])
        o['m_tree%d'%i]=(t,None,27,60)
    return o
if __name__=='__main__':
    m,e,L,LP,T=mid(); sp=sprites(); o=S(m.w,m.h); o.a(m)
    for n,x,y in [('m_lamp',x,y) for x,y in LP]+[('m_tree%d'%['#5a9a4c','#6fa848','#d8783c','#d87a9a'].index(c),x,y) for x,y,c in T]+[('m_engineP',PX+191,BH+213),('m_taxiR',PX+300,BH+248),('m_busR',PX+400,BH+248)]: s,_,ax,ay=sp[n]; o.a(s,x-ax,y-ay)
    for i,k in enumerate([k for k in sp if k[0]=='p']): o.a(sp[k][0].i.crop((12*(i%5),0,12*(i%5)+12,20)),PX+30+i*27,BH+178)
    o.i.save('/root/art/out/mid.png'); o.i.crop((PX-100,BH-60,PX+700,BH+400)).resize((1600,920),0).save('/root/art/out/m1.png')

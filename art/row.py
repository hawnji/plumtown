from bld import *
def goods_bakery(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#e8c490'); 
    for i in range(0,w,10): I.r(i,0,5,h,'#efd2a4')
    for sy in(26,48):
        I.r(0,sy+12,w,3,'#8a5636'); I.r(0,sy+12,w,1,'#c08a58')
        R=rng('bk',sy)
        for x in range(5,w-12,17):
            k=R.randint(0,3)
            if k==0: I.e(x,sy+2,15,10,'#8a4a24'); I.e(x,sy+1,14,9,'#d08a42'); [I.r(x+3+j*4,sy+3,1,4,'#f4cf8a') for j in range(3)]
            elif k==1: I.e(x+1,sy,12,12,'#a85a2c'); I.e(x+2,sy,10,9,'#e2a050'); I.r(x+5,sy+2,3,2,'#f8dca0')
            elif k==2: 
                for j in range(3): I.l((x+2+j*4,sy+11,x+5+j*4,sy-6),'#c07a3a',3); I.px(x+4+j*4,sy-2,'#f4cf8a')
            else: I.r(x+1,sy+4,13,8,'#f4e2d8'); I.r(x+1,sy+3,13,3,'#e87a90'); I.e(x+5,sy-1,5,5,'#c82a40')
    x=w//2-14; I.r(x-4,h-8,36,3,'#cfd8dc'); I.r(x+12,h-5,4,5,'#9aa8b0')
    for i,(ww,c) in enumerate([(28,'#fff2e4'),(20,'#ffd9dc'),(12,'#fff2e4')]): I.r(x+14-ww//2,h-17-i*9,ww,9,c); I.r(x+14-ww//2,h-17-i*9,ww,2,'#f0899c'); [I.r(x+14-ww//2+j,h-15-i*9,2,2+(j%3),'#f0899c') for j in range(0,ww,4)]
    I.e(x+12,h-40,5,5,'#c82a40')
    bulb(I,w//5,6); bulb(I,w*4//5,6)
def goods_books(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#7a4c38'); R=rng('books')
    for sy in range(6,h-24,17):
        x=2
        while x<w-3:
            ww=R.choice([2,3,3,4]); hh=R.randint(9,14); c=R.choice(['#c9503f','#3f7a8c','#e0b050','#5f8c50','#e8dcc0','#7a5a9c','#d87a4a','#2f4a6a']); I.r(x,sy+15-hh,ww,hh,c); I.r(x,sy+15-hh,1,hh,mix(c,'#fff',.3)); I.r(x+1,sy+18-hh,ww-1,1,'#f4e4b0'); x+=ww+(R.random()<.1)*4
        I.r(0,sy+15,w,2,'#4a2a28')
    I.r(0,h-14,w,14,'#a8683f'); I.r(0,h-14,w,2,'#d8985a')
    for x in range(6,w-14,24):
        c=R.choice(['#d8483f','#2f7f8c','#f0b840','#6a9a50']); I.p([(x,h-13),(x+2,h-32),(x+16,h-32),(x+18,h-13)],mul(c,.6)); I.r(x+2,h-31,14,17,c); I.r(x+4,h-28,10,2,'#fff0d0'); I.e(x+5,h-24,8,7,mix(c,'#fff',.5))
def goods_noodle(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#a8483a'); I.r(0,h-30,w,30,'#7a4a30'); 
    for x in range(0,w,8): I.r(x,h-30,1,30,'#5a3024')
    I.r(0,h-32,w,5,'#e0a860'); I.r(0,h-32,w,1,'#ffe0a0')
    for x in range(10,w,30):
        c='#e8483a' if (x//30)%2 else '#f4d8a0'; I.l((x+6,0,x+6,8),'#2a1a28'); I.e(x,7,13,14,mul(c,.7)); I.e(x+1,7,11,13,c); I.r(x+3,6,7,2,'#2a1a28'); I.r(x+3,20,7,2,'#2a1a28'); I.r(x+3,10,2,6,mix(c,'#fff',.5))
    # cook & diners
    cx=w//2; I.e(cx-10,h-50,21,30,'#f4f0e4'); I.e(cx-7,h-64,15,16,'#e2a878'); I.r(cx-8,h-66,17,5,'#f4f0e4'); I.r(cx-8,h-62,17,2,'#c83a3a'); I.r(cx-4,h-57,2,3,'#2a1830'); I.r(cx+3,h-57,2,3,'#2a1830'); I.r(cx-1,h-52,4,1,'#9a4a3a')
    I.r(0,h-32,w,32,'#7a4a30'); [I.r(x,h-30,1,30,'#5a3024') for x in range(0,w,8)]; I.r(0,h-32,w,5,'#e0a860'); I.r(0,h-32,w,1,'#ffe0a0')
    for x in(12,w-34): I.e(x,h-43,24,14,'#fff4e0'); I.r(x,h-43,24,5,'#e8c060'); I.e(x,h-46,24,8,'#fff4e0'); I.e(x+2,h-45,20,5,'#e8b050'); I.r(x+4,h-44,6,2,'#6aa04a'); I.e(x+13,h-45,6,4,'#fff'); I.r(x+15,h-44,2,2,'#f0a030'); I.r(x+2,h-37,20,1,'#c83a3a')
def goods_market(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#dfe6c8'); R=rng('mk')
    for sy in range(8,h-10,19):
        for x in range(3,w-7,8):
            c=R.choice(['#d8483f','#e8a030','#4f8f4c','#3f7a9c','#e8dcc0','#c85a8a']); k=R.random()
            if k<.5: I.r(x,sy+3,6,11,c); I.r(x,sy+6,6,4,mix(c,'#fff',.6)); I.r(x,sy+3,6,1,'#f0f0f0')
            elif k<.8: I.r(x+1,sy+5,4,9,c); I.r(x+2,sy+2,2,3,'#f4e8c0'); I.r(x+1,sy+5,1,9,mix(c,'#fff',.5))
            else: I.r(x,sy+6,7,8,c); I.r(x+1,sy+8,5,2,'#fff4d0')
        I.r(0,sy+14,w,3,'#a8a890'); I.r(0,sy+14,w,1,'#f4f4e0')
    bulb(I,w//2,2)
def goods_clinic(I):
    w,h=I.w,I.h; I.r(0,0,w,h,'#cfe6e0'); I.r(0,h-16,w,16,'#8fb8b4'); I.r(8,14,26,18,'#fff'); I.r(18,17,6,12,'#3fa88c'); I.r(15,20,12,6,'#3fa88c')
    for x in range(w//2,w-14,20): I.r(x,h-32,14,10,'#e8784a'); I.r(x,h-22,16,5,'#c85a38'); I.r(x+1,h-17,2,8,'#5a5060'); I.r(x+12,h-17,2,8,'#5a5060')
    I.r(10,h-30,30,22,'#f4f4ec'); I.r(10,h-30,30,3,'#3fa88c'); I.r(18,h-42,14,12,'#3a4454'); I.r(19,h-41,12,9,'#8fd0e0')
def facade(x,top,w,col,seed,**k): B.a(brick(w,G-top,col,seed,**k),x,top); dark(x+w-3,top,3,G-top,.3)

@over
def fire_escape(x,top):
    # fire escape
    m='#2c2a3a'; hi_='#6a6a80'
    for f in range(4):
        y=top+38+f*86+56; X=x+140; WW=128
        dark(X+6,y+6,WW,14,.3); B.r(X,y,WW,3,m); B.r(X,y,WW,1,hi_)
        for i in range(0,WW,6): B.r(X+i,y-22,1,22,m)
        B.r(X,y-23,WW,2,m); B.r(X,y-23,WW,1,hi_)
        if f<3:
            for i in range(0,14): B.l((X+30+i*5,y+4+i*5,X+44+i*5,y+4+i*5),m); B.px(X+30+i*5,y+4+i*5,hi_)
            B.l((X+28,y+2,X+96,y+70),m,2); B.l((X+44,y+2,X+112,y+70),m,2)
def apartments(x=0,w=330):
    top=222; roof(x,top-96,w,96,'#8a8078','#c9a888',1); facade(x,top,w,'#a34a3c',2)
    # roof terrace
    B.r(x+20,top-74,120,60,'#a8764c'); [B.r(x+20,top-74+i,120,1,'#7a4f38') for i in range(0,60,7)]
    B.r(x+34,top-60,38,22,'#e8dcc0'); B.r(x+34,top-60,38,6,'#5aa0a8'); B.r(x+34,top-39,38,3,'#9a8a78'); B.r(x+84,top-60,38,22,'#e8dcc0'); B.r(x+84,top-60,38,6,'#5aa0a8'); B.r(x+84,top-39,38,3,'#9a8a78')
    flowerbox(x+22,top-20,52,3); flowerbox(x+84,top-20,52,4); tank(x+170,top-92); ac(x+254,top-70); vent(x+236,top-34)
    cornice(x,top-6,w,22,'#d8c09a'); quoins(x,top+20,w,G-top-20,'#cdb190')
    for f in range(4):
        y=top+38+f*86
        for i in range(5):
            if i==2: continue
            window(x+30+i*58,y,36,52,(x,f,i),lintel='#d8c09a',box=(f*5+i)%4==1)
        window(x+146,y,36,52,(x,f,'m'),lintel='#d8c09a')
        if f<3: B.r(x+16,y+72,w-32,3,'#d8c09a'); B.r(x+16,y+75,w-32,1,'#5a2a30')
    fire_escape(x,top)
    # ground floor: stoop
    y=top+38+4*86-8; q=ramp('#d8c09a'); B.r(x,y-6,w,8,q[3]); B.r(x,y-6,w,2,q[5]); B.r(x,y+2,w,1,q[1])
    base=y+3; B.a(brick(w,G-base,'#c4a888',9,24,14,mortar='#8a6a60'),x,base)
    window(x+28,base+20,50,58,'ga',lintel='#e6d2ae',on=True); window(x+254,base+20,50,58,'gb',lintel='#e6d2ae',box=True)
    dx=x+140; B.r(dx-14,base+4,78,G-base-4,q[1]); B.r(dx-12,base+6,74,G-base-6,q[4]); B.r(dx-12,base+6,74,2,q[5]); B.r(dx,base+18,50,G-base-18,q[0])
    D=ramp('#2f6a5a'); B.r(dx+2,base+34,46,G-base-34-12,D[3]); I=S(46,14); I.r(0,0,46,14,'#f4c878'); put_glass(dx+2,base+19,I,True); 
    for i in(0,24): B.o(dx+5+i,base+38,18,26,D[1]); B.r(dx+6+i,base+39,16,24,D[4]); B.r(dx+8+i,base+41,14,22,D[3]); B.o(dx+5+i,base+68,18,10,D[1])
    B.r(dx+24,base+34,2,60,D[0]); B.r(dx+20,base+62,3,4,'#f0c860'); B.r(dx+27,base+62,3,4,'#f0c860')
    B.t(dx+25,base+12,'41','slab',11,'#5a3a30'); lampwall(dx-24,base+22); lampwall(dx+72,base+22)
def bakery(x=330,w=300):
    top=318; roof(x,top-88,w,88,'#a49a88','#e8d8b8',11); facade(x,top,w,'#d99a5a',12,var=.08)
    ac(x+30,top-66); vent(x+100,top-46); vent(x+124,top-52); B.r(x+180,top-68,72,42,'#4a5a68'); B.p([(x+180,top-68),(x+252,top-68),(x+252,top-26),(x+180,top-26)],'#6a90a0'); [B.r(x+180+i*18,top-68,2,42,'#e4ece8') for i in range(5)]; B.o(x+179,top-69,74,44,'#e4ece8'); B.l((x+184,top-34,x+208,top-62),'#b8e0e4',3)
    cornice(x,top-6,w,24,'#f0e2c4')
    for f in range(2):
        y=top+44+f*88
        for i in range(4):
            window(x+30+i*68,y,38,54,(x,f,i),frame='#f6eedc',lintel='#b85a3c',box=f==1)
            for s_ in(-13,43): q=ramp('#4f7f74'); xx=x+30+i*68+s_; B.r(xx,y-4,9,63,q[0]); B.r(xx+1,y-3,7,61,q[3]); [B.r(xx+1,yy,7,1,q[1]) for yy in range(y,y+56,3)]; B.r(xx+1,y-3,1,61,q[5])
    sy=G-142; signband(x+8,sy,w-16,34,'#7a2f3c','Marigold Bakery','script',23,'#ffe2a0')
    B.r(x,sy+38,w,G-sy-38,'#6a2a38'); B.r(x+2,sy+38,w-4,G-sy-38,'#8f3a44')
    for i in range(x+8,x+w-20,46): B.o(i,G-24,40,18,'#5a2030'); B.r(i+1,G-23,38,1,'#c8686a')
    shopwin(x+18,sy+48,104,64,'#f0dcb8',goods_bakery,3); shopwin(x+186,sy+48,96,64,'#f0dcb8',goods_bakery,4)
    shop_door(x+134,sy+46,42,G-sy-46,'#c8683c',5); awning(x+10,sy+36,w-20,26,'#f6ead0','#e8925a'); 
    lampwall(x+126,sy+66); lit(x+70,G+20,120,50,'#ffc060',.8); lit(x+235,G+20,120,50,'#ffc060',.8); lit(x+150,sy+20,190,40,'#ffb050',.5)
def firehouse(x=630,w=480):
    top=G-296; tx=x+w-96
    roof(x,top-100,w,100,'#8c8890','#d8c8b0',21); facade(x,top,w,'#b23a36',22); ac(x+40,top-78,52); ac(x+110,top-78,52); vent(x+190,top-52); vent(x+214,top-60)
    B.p([(x+262,top-64),(x+330,top-64),(x+330,top-24),(x+262,top-24)],'#5f8494'); B.o(x+261,top-65,71,42,'#e0e4e0'); [B.r(x+262+i*23,top-64,2,40,'#e0e4e0') for i in(1,2)]
    cornice(x,top-6,w,24,'#eadcc4'); 
    # hose tower
    tt=G-472; roof(tx,tt-56,96,56,'#7a767e','#eadcc4',23); B.a(brick(96,G-tt,'#a83431',24),tx,tt); cornice(tx,tt-4,96,20,'#eadcc4'); dark(tx-10,tt+40,0,0,0)
    q=ramp('#eadcc4'); B.r(tx+18,tt+30,60,70,q[1]); B.e(tx+18,tt+14,60,40,q[1]); 
    for i in range(3): B.r(tx+22+i*19,tt+32,14,64,'#3a2436'); [B.r(tx+22+i*19,yy,14,3,'#8a5a58') for yy in range(tt+34,tt+94,8)]
    B.r(tx+12,tt+100,72,5,q[4]); 
    B.e(tx+24,tt+116,48,48,q[0]); B.e(tx+26,tt+118,44,44,'#fff6e0'); E.e(tx+26,tt+118,44,44,'#ffe9b4')
    for L in(B,E):
        for a in range(12): L.r(int(tx+47+17*math.sin(a*math.pi/6)),int(tt+139-17*math.cos(a*math.pi/6)),2,3 if a%3 else 4,'#4a2a30')
        L.l((tx+48,tt+140,tx+48,tt+127),'#2a1830',2); L.l((tx+48,tt+140,tx+58,tt+144),'#2a1830',2)
    B.r(tx,tt+176,96,6,q[3]); B.r(tx,tt+176,96,2,q[5]); quoins(tx,tt+18,96,G-tt-20,'#eadcc4')
    window(tx+30,tt+204,36,56,'tw',lintel='#eadcc4',on=True)
    for i in range(6): window(x+26+i*59,top+40,36,52,(x,i),lintel='#eadcc4',frame='#f4ecdc')
    sy=top+122; B.r(x,sy-6,w-96,8,q[3]); B.r(x,sy-6,w-96,2,q[5]); B.r(x+34,sy+8,w-164,34,q[1]); B.r(x+36,sy+9,w-168,31,q[4]); B.t(x+(w-96)//2,sy+25,'FIRE STATION 4','slab',22,'#8a2430',shadow='#fff8e4'); E.t(x+(w-96)//2,sy+25,'FIRE STATION 4','slab',22,'#ffb090'); lit(x+190,sy+26,220,36,'#ffc080',.55)
    by=sy+50; bw=150
    for n,bx in enumerate((x+28,x+206)):
        B.r(bx-10,by-6,bw+20,G-by+6,q[1]); B.r(bx-8,by-4,bw+16,G-by+4,q[3]); B.r(bx-8,by-4,3,G-by+4,q[5]); B.r(bx-8,by-4,bw+16,3,q[5]); B.r(bx,by+4,bw,G-by-4,'#2a1828')
        h=G-by-4
        if n==0:  # closed sectional door
            d=ramp('#c8403a'); 
            for j in range(4):
                yy=by+4+j*h//4; hh=h//4; B.r(bx,yy,bw,hh-1,d[3]); B.r(bx,yy,bw,1,d[5]); B.r(bx,yy+hh-2,bw,1,d[1])
                for i in range(5):
                    xx=bx+6+i*29
                    if j==1:
                        I=S(23,hh-9); I.r(0,0,23,hh,'#e8c078'); I.r(4,6,8,12,'#a83a3a'); put_glass(xx,yy+4,I,True,i); B.o(xx-1,yy+3,25,hh-7,d[1])
                    else: B.o(xx,yy+4,23,hh-9,d[2]); B.r(xx+1,yy+5,21,1,d[4])
        else:     # open bay: gear room
            I=S(bw,h); I.r(0,0,bw,h,'#9a8a80'); I.r(0,h-14,bw,14,'#6a6470')
            for i in range(0,bw,18): I.r(i,0,1,h-14,'#7a6c68')
            for i in range(5):
                xx=8+i*19; I.r(xx+5,14,4,3,'#4a4450'); I.e(xx,12,14,9,'#d8382f'); I.r(xx-1,18,16,2,'#8a1f28'); I.r(xx+5,13,3,4,'#f8d040'); I.r(xx,24,14,24,'#d8a850'); I.r(xx,34,14,3,'#f4f4c0'); I.r(xx,44,14,2,'#f4f4c0'); I.r(xx+6,24,1,24,'#8a6030'); I.r(xx+1,h-24,5,9,'#2a2430'); I.r(xx+8,h-24,5,9,'#2a2430')
            I.e(112,22,30,30,'#5a2028'); I.e(114,24,26,26,'#c83a34'); I.e(121,31,12,12,'#5a2028'); I.e(123,33,8,8,'#d8d0c0'); [I.l((127+13*math.cos(a),37+13*math.sin(a),127+7*math.cos(a),37+7*math.sin(a)),'#e88a70') for a in np.arange(0,6.3,.5)]
            I.r(108,h-26,34,12,'#c83a34'); I.r(108,h-26,34,2,'#f08a70'); I.r(120,h-22,9,3,'#f0c860'); bulb(I,60,2); bulb(I,130,2)
            B.a(times(I.i,(.80,.76,.84)),bx,by+4); E.a(glass_night(I),bx,by+4); dark(bx,by+4,bw,14,.45); dark(bx,by+4,8,h,.3)
    lampwall(x+16,by+8); lampwall(x+190,by+8); lampwall(x+370,by+8); lit(x+280,G+24,130,56,'#ffc878',.9)
    # tower door + sign
    D=ramp('#8a2430'); B.r(tx+26,G-92,44,92,q[1]); B.r(tx+28,G-90,40,90,D[3]); I=S(28,30); I.r(0,0,28,30,'#f0c880'); put_glass(tx+34,G-82,I,True); B.o(tx+33,G-44,30,34,D[1]); B.r(tx+60,G-46,3,6,'#f0c860')
def alley(x=1110,w=70):
    B.a(brick(w,240,'#6a4a50',31),x,G-300); B.r(x,G-300,w,5,'#a08a88'); B.a(noise(w,60,['#5a5668','#524e60','#625e70'],32),x,G-60); dark(x,G-300,w,300,.38); dark(x,G-300,22,300,.25)
    for n,(xx,c) in enumerate([(x+8,'#4f7f5a'),(x+36,'#4a6a8c')]):
        q=ramp(c); y=G-62+n*6; dark(xx+3,y+42,28,6,.35); B.r(xx,y,26,44,q[0]); B.r(xx+1,y+8,24,35,q[3]); B.r(xx+1,y+8,3,35,q[4]); B.r(xx+21,y+8,4,35,q[2]); B.r(xx-1,y,28,8,q[4]); B.r(xx-1,y,28,1,q[5]); B.r(xx-1,y+7,28,1,q[1]); B.r(xx+6,y+18,14,9,q[5]); B.t(xx+13,y+22,'41','pix',8,q[1])
    pipe(x+50,G-300,240); 
    y=G-300; c='#e08a3c'; o='#5a2a28'
    B.e(x+17,y-20,18,22,o); B.e(x+18,y-19,16,20,c); B.e(x+16,y-33,18,16,o); B.p([(x+16,y-24),(x+17,y-37),(x+23,y-31)],o); B.p([(x+33,y-24),(x+33,y-37),(x+26,y-31)],o); B.e(x+17,y-32,16,14,c); B.p([(x+18,y-26),(x+18,y-35),(x+23,y-30)],c); B.p([(x+32,y-26),(x+32,y-35),(x+27,y-30)],c)
    B.r(x+20,y-27,2,3,'#2a1830'); B.r(x+28,y-27,2,3,'#2a1830'); B.r(x+24,y-24,2,1,'#c0506a'); B.e(x+21,y-14,10,14,'#f8d8a8'); B.l((x+33,y-3,x+41,y+2,x+41,y+14,x+38,y+17),o,5); B.l((x+33,y-3,x+41,y+2,x+41,y+14,x+38,y+17),c,3); [B.r(x+18,y-15+i*5,3,2,'#b8602a') for i in range(3)]
def books(x=1180,w=230):
    top=330; roof(x,top-80,w,80,'#7a8488','#3f7f84',41); B.r(x,top,w,G-top,'#2f6f78')
    for i in range(0,w,9): B.r(x+i,top,1,G-top,'#22525e'); B.r(x+i+1,top,1,G-top,'#4a8f94')
    # gable dormers + chimney
    q=ramp('#a34a3c'); B.a(brick(34,62,'#a34a3c',42),x+178,top-116); B.r(x+174,top-122,42,8,q[4]); B.r(x+174,top-122,42,1,q[5]); B.r(x+182,top-134,9,13,'#c87850'); B.r(x+198,top-134,9,13,'#c87850'); dark(x+206,top-114,6,60,.3)
    vent(x+40,top-50); flowerbox(x+80,top-30,64,43)
    cornice(x,top-6,w,24,'#f0dca8')
    for f in range(2):
        y=top+40+f*84
        # triple bay window
        c=ramp('#f0dca8'); B.r(x+50,y-10,130,74,c[1]); B.r(x+52,y-8,126,70,c[3]); B.r(x+48,y-14,134,6,c[4]); B.r(x+48,y-14,134,1,c[5]); B.r(x+48,y+62,134,6,c[4]); B.r(x+48,y+67,134,1,c[1]); dark(x+50,y+68,134,8,.35)
        for i,ww in enumerate((26,44,26)): window(x+60+[0,34,86][i],y,ww,52,(x,f,i),frame='#f0dca8',sill=False)
        for s_ in(x+16,x+192): B.r(s_,y-6,22,66,'#22525e'); B.r(s_+1,y-5,20,64,'#3f8088'); B.o(s_+4,y,14,54,'#22525e'); B.o(s_+5,y+1,14,54,'#6ab0b0')
    sy=G-138; signband(x+8,sy,w-16,32,'#1f4a58','JUNIPER BOOKS','fat',22,'#ffe6a8'); B.r(x,sy+36,w,G-sy-36,'#28606a'); B.r(x,G-20,w,20,'#1f4a58'); B.r(x,G-20,w,1,'#6ab0b0')
    shopwin(x+14,sy+44,126,72,'#f0dca8',goods_books,7,3,k=.05); shop_door(x+160,sy+42,46,G-sy-42,'#d8503c',8); lampwall(x+148,sy+50); lit(x+76,G+20,130,50,'#ffc068',.85)
def noodles(x=1410,w=290):
    top=420; roof(x,top-104,w,104,'#6a6070','#4a4258',51); facade(x,top,w,'#5a5470',52,var=.10)
    # rooftop neon bowl sign
    bx,by=x+66,top-150; B.r(bx+20,by+74,4,44,'#2c2438'); B.r(bx+134,by+74,4,44,'#2c2438'); B.l((bx+22,by+80,bx+136,by+116),'#2c2438',2); B.l((bx+136,by+80,bx+22,by+116),'#2c2438',2)
    B.r(bx-2,by-2,164,84,'#1c1428'); B.r(bx,by,160,80,'#3a2a4c'); B.r(bx,by,160,2,'#7a5a8c'); [B.r(bx+4+i*8,by+4,3,2,'#ffe0a0') for i in range(19)]; [E.r(bx+4+i*8,by+4,3,2,'#fff0b8') for i in range(19)]; [B.r(bx+4+i*8,by+74,3,2,'#ffe0a0') for i in range(19)]; [E.r(bx+4+i*8,by+74,3,2,'#fff0b8') for i in range(19)]
    for L,k in((B,.0),(E,.25)):
        c1=mix('#ff6a5a','#fff',k*.6); c2=mix('#5ae0d0','#fff',k*.6); c3=mix('#ffd060','#fff',k*.6)
        L.d.arc((bx+12,by+14,bx+64,by+66),0,180,fill=c1,width=4); L.r(bx+10,by+38,57,4,c1); L.r(bx+28,by+66,22,4,c1)
        for i in range(3): L.l((bx+24+i*12,by+34,bx+28+i*12,by+28,bx+24+i*12,by+22,bx+28+i*12,by+16),c3,2)
        L.l((bx+50,by+36,bx+70,by+12),c2,3); L.l((bx+57,by+36,bx+75,by+16),c2,3)
        L.t(bx+116,by+24,'NIGHT','right',21,c2); L.t(bx+116,by+44,'OWL','right',21,c2); L.t(bx+116,by+63,'NOODLES','right',14,c1)
    lit(bx+80,by+40,190,130,'#ff7a90',.9); lit(bx+110,by+30,120,90,'#50d0d0',.5)
    ac(x+20,top-66,40); vent(x+252,top-56); cornice(x,top-6,w,18,'#8a7a98',False)
    for i in range(4): window(x+26+i*66,top+34,42,54,(x,i),frame='#c8b8d0',style='grid')
    # string lanterns
    sy=G-156; B.r(x+6,sy,w-12,40,'#1c1428'); B.r(x+8,sy+2,w-16,36,'#c8382f'); B.r(x+8,sy+2,w-16,2,'#ff8a70'); B.r(x+8,sy+34,w-16,4,'#7a1f2c'); B.t(x+w//2,sy+20,'NIGHT OWL NOODLES','bungee',20,'#fff0c8',shadow='#7a1f2c'); E.r(x+8,sy+2,w-16,36,'#e84a38'); E.t(x+w//2,sy+20,'NIGHT OWL NOODLES','bungee',20,'#fff4cc'); lit(x+w//2,sy+20,240,90,'#ff5a48',.8)
    B.r(x,sy+42,w,G-sy-42,'#4a3038'); [B.r(x+i,sy+42,1,G-sy-42,'#33202c') for i in range(0,w,7)]
    shopwin(x+16,sy+52,182,76,'#8a5a3c',goods_noodle,9,3,k=.06); shop_door(x+220,sy+48,46,G-sy-48,'#a85a34',10)
    # noren
    for i in range(3): q=ramp('#28507a'); xx=x+220+i*16; B.r(xx,sy+48,14,24,q[3]); B.r(xx,sy+48,14,2,q[5]); B.r(xx+12,sy+48,2,24,q[2]); B.e(xx+4,sy+56,6,6,'#fff0d8')
    for i in range(2):
        xx=x+204+i*70; 
        for L in(B,E): L.l((xx+7,sy+42,xx+7,sy+48),'#2a1a28'); L.e(xx,sy+48,15,22,'#a82a2c' if L is B else '#d8402c'); L.e(xx+1,sy+48,12,21,'#e8483a' if L is B else '#ff8a50'); L.r(xx+3,sy+52,2,12,'#ff9a7a' if L is B else '#ffe0a0'); L.r(xx+3,sy+47,9,3,'#2a1a28'); L.r(xx+3,sy+68,9,3,'#2a1a28')
        lit(xx+7,sy+60,70,70,'#ff6a40',.7)
    lit(x+110,G+18,170,54,'#ff9a50',.9)
def market(x=1700,w=340):
    top=306; roof(x,top-92,w,92,'#a8a498','#e4ddc8',61); P=ramp('#e6d6b0'); B.r(x,top,w,G-top,P[3]); B.a(noise(w,G-top,['#e6d6b0','#e6d6b0','#e9dab6','#e1d0a8'],62),x,top)
    ac(x+230,top-72,56); ac(x+160,top-64,44); vent(x+130,top-44)
    # rooftop greenhouse
    B.r(x+20,top-78,92,56,'#dfe8e0'); [B.r(x+23+i*18,top-75,15,24,'#8fc8b8') for i in range(5)]; [B.r(x+23+i*18,top-48,15,23,'#6aa890') for i in range(5)]; R=rng('gh'); [B.r(x+23+R.randint(0,84),top-46+R.randint(6,18),4,4,R.choice(['#3f7a48','#5fa050','#d8483f'])) for i in range(44)]; [B.r(x+20+i*18,top-78,3,56,'#f4f8f0') for i in range(6)]; dark(x+112,top-66,12,46,.28)
    # deco parapet
    T=ramp('#3f8f80'); 
    for i,(o,hh) in enumerate(((60,14),(90,28),(120,40))): B.r(x+o,top-hh,w-2*o,hh+4,P[4]); B.r(x+o,top-hh,w-2*o,2,P[5]); B.r(x+o,top-hh+4,w-2*o,3,T[3]); B.r(x+w-o-2,top-hh,2,hh,P[1])
    cornice(x,top-4,w,16,'#e6d6b0',False); B.r(x,top+5,w,4,T[3]); B.t(x+w//2,top-19,'1932','slab',17,T[2])
    for i in range(5):
        xx=x+12+i*76; B.r(xx,top+16,12,G-top-150,P[4]); B.r(xx,top+16,1,G-top-150,P[5]); B.r(xx+5,top+16,1,G-top-150,P[2]); B.r(xx+11,top+16,1,G-top-150,P[1]); B.r(xx-2,top+16,16,18,T[3]); B.r(xx-2,top+16,16,2,T[5]); B.r(xx+3,top+22,6,8,'#f0c860')
    for f in range(2):
        for i in range(4):
            xx=x+36+i*76; y=top+38+f*88; window(xx,y,42,56,(x,f,i),frame='#3f8f80',style='grid',sill=False); B.r(xx-6,y+62,54,8,T[3]); B.r(xx-6,y+62,54,1,T[5]); [B.p([(xx-4+j*9,y+69),(xx+j*9,y+63),(xx+4+j*9,y+69)],'#f0c860') for j in range(6)]
    sy=G-140; signband(x+10,sy,w-20,34,'#2f7a58','PLUM STREET MARKET','anton',23,'#fff2c8'); B.r(x,sy+38,w,G-sy-38,P[2]); B.r(x,G-18,w,18,T[2])
    shopwin(x+18,sy+48,118,68,'#3f8f80',goods_market,11,2); shopwin(x+204,sy+48,118,68,'#3f8f80',goods_market,12,2); shop_door(x+148,sy+46,46,G-sy-46,'#2f7a58',13); awning(x+10,sy+36,w-20,26,'#3f9a68','#f8f0d8'); lit(x+80,G+22,130,50,'#fff0a8',.8); lit(x+262,G+22,130,50,'#fff0a8',.8); lit(x+w//2,sy+18,200,40,'#ffe0a0',.45)
def clinic(x=2040,w=360):
    top=G-438; roof(x,top-90,w,90,'#a8b4b0','#dfe6e2',71); B.r(x,top,w,G-top,'#cfd8d4'); 
    for yy in range(top,G,18): B.r(x,yy,w,1,'#a4b0b0')
    for i in range(0,w,36):
        for j,yy in enumerate(range(top,G,18)): B.r(x+i+(j%2)*18,yy,1,min(18,G-yy),'#a4b0b0'); B.r(x+i+(j%2)*18+1,yy+1,12,1,'#eef4f0')
    # solar panels + helipadless roof garden
    for r_ in range(2):
        for i in range(4): xx=x+30+i*46; yy=top-74+r_*30; dark(xx+4,yy+22,40,5,.3); B.r(xx-1,yy-1,42,24,'#e8f0f0'); B.r(xx,yy,40,22,'#28487a'); [B.r(xx+j*8,yy,1,22,'#5a80b0') for j in range(5)]; B.r(xx,yy+10,40,1,'#5a80b0'); B.l((xx+4,yy+18,xx+16,yy+3),'#7aa8d0',2)
    ac(x+236,top-74,50); ac(x+294,top-74,50)
    cornice(x,top-4,w,14,'#eef4f0',False)
    A=ramp('#e8784a')
    for f in range(3):
        y=top+30+f*88; B.r(x+18,y-8,w-104,72,'#7a8c94'); B.r(x+18,y-8,w-104,2,'#5a6a74')
        for i in range(5): window(x+26+i*50,y,40,54,(x,f,i),frame='#f0f4f0',style='case',sill=False)
        B.r(x+14,y+62,w-96,6,'#f0f4f0'); B.r(x+14,y+67,w-96,1,'#5a6a74'); dark(x+16,y+68,w-96,6,.3)
    # vertical accent with sign
    B.r(x+w-74,top+18,54,G-top-160,A[1]); B.r(x+w-72,top+20,50,G-top-164,A[3]); B.r(x+w-72,top+20,2,G-top-164,A[5])
    for L in(B,E):
        c='#fff6e4'; L.r(x+w-56,top+32,18,42,c); L.r(x+w-68,top+44,42,18,c)
        for i,ch in enumerate('CLINIC'): L.t(x+w-46,top+98+i*28,ch,'slab',24,c)
    lit(x+w-47,top+130,120,190,'#ff9a60',.6)
    sy=G-128; B.r(x,sy,w,G-sy,'#8fa4a8'); B.r(x-0,sy-4,w,10,'#f4f8f4'); B.r(x,sy+5,w,1,'#5a6a74'); dark(x,sy+6,w,9,.35)
    shopwin(x+16,sy+22,136,88,'#f0f4f0',goods_clinic,14,3,k=.16); shopwin(x+238,sy+22,104,88,'#f0f4f0',goods_clinic,15,2,k=.16)
    I=S(56,96); I.r(0,0,56,96,'#cfe6e0'); I.r(0,78,56,18,'#8fb8b4'); I.r(18,40,22,30,'#f4f4ec'); I.r(18,40,22,3,'#3fa88c'); B.r(x+164,sy+14,64,G-sy-14,'#5a6a74'); put_glass(x+168,G-96-2,I,True,5,.3); bars(x+195,G-98,3,96,'#f0f4f0'); [B.r(xx,G-60,3,20,'#f0f4f0') for xx in(x+188,x+201)]
    lit(x+84,G+22,140,50,'#c8fff0',.7); lit(x+290,G+22,120,50,'#c8fff0',.7)
def buildings():
    apartments(); bakery(); alley(); firehouse(); books(); noodles(); market(); clinic()

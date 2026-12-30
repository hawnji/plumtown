from bld import *
def sh(p,a=70): SH.d.polygon(p,fill=(26,16,56,a))
def pave(x,y,w,h,pw,ph,cols,seed,joint):
    R=np.random.RandomState(seed); yy,xx=np.mgrid[0:h,0:w]; r=yy//ph; xo=xx+(r%2)*(pw//2); c=xo//pw
    C=np.array([hx(k) for k in cols],float); a=C[R.randint(0,len(cols),(h//ph+2,w//pw+3))[r,c]]
    a+=R.randint(-3,4,(h,w))[...,None]; a[(yy%ph==0)|(xo%pw==0)]+=9; a[(yy%ph==ph-1)|(xo%pw==pw-1)]=hx(joint); a*=(1-.05*((blot(w,h,seed,60)+R.rand(h,w)*.16)>.68))[...,None]
    B.a(Image.fromarray(np.dstack([a,np.full((h,w),255)]).clip(0,255).astype('uint8')),x,y)
def tuft(x,y,R,c=('#4f9450','#7ab860','#3a7a48')):
    for i in range(R.randint(2,4)): B.l((x+i*2,y,x+i*2+R.randint(-2,2),y-R.randint(3,6)),R.choice(c))
def grass(x,y,w,h,seed,dens=.004):
    B.a(noise(w,h,['#6aa656','#6aa656','#6fab59','#66a154'],seed,46),x,y); R=rng('g',seed)
    for i in range(int(w*h*dens)): tuft(x+R.randint(0,w-8),y+R.randint(6,h-1),R)
    for i in range(int(w*h*dens*.12)): xx,yy=x+R.randint(2,w-4),y+R.randint(3,h-3); c=R.choice(['#fff8f0','#f8d050','#f0a0c0']); B.r(xx,yy,2,2,c)
def bush(L,x,y,w,h,c,seed,fl=None):
    "leafy mass, drawn as many shaded leaf dabs clipped to a blobby silhouette"
    q=ramp(c); R=rng('bush',seed,x); n=max(3,int(w/ (h*.45)))
    bl=[(x+w*(i+.5)/n+R.uniform(-3,3),y+h*.5+R.uniform(-.12,.12)*h,h*R.uniform(.40,.52)) for i in range(n)]
    for cx,cy,r in bl: L.e(int(cx-r-1),int(cy-r-1),int(2*r+3),int(2*r+3),q[0])
    for cx,cy,r in bl: L.e(int(cx-r),int(cy-r),int(2*r),int(2*r),q[1])
    for cx,cy,r in bl:
        for k in range(int(r*r*.42)):
            a=R.uniform(0,6.28); d=r*math.sqrt(R.random())*.96; px,py=cx+d*math.cos(a),cy+d*math.sin(a)
            t=(-(px-cx)*.5-(py-cy)*.95)/r+R.uniform(-.35,.35); s=q[1] if t<-.62 else q[2] if t<-.12 else q[3] if t<.42 else q[4] if t<.85 else q[5]
            L.r(int(px),int(py),R.choice([2,3,4]),2,s)
        if fl:
            for k in range(int(r*.5)): a=R.uniform(0,6.28); d=r*R.random()*.85; L.r(int(cx+d*math.cos(a)),int(cy+d*math.sin(a)),3,3,R.choice(fl))
def yard():
    grass(0,0,W,460,81); R=rng('yard')
    # rear lane and garden fences
    B.a(noise(W,40,['#c9b48c','#c4ae86','#cfba94'],82,40),0,58); B.r(0,58,W,2,'#a08a68'); B.r(0,97,W,2,'#8f7a5c')
    for x in(620,860,1170,1405): 
        for i in range(100,420,12): B.r(x,i,7,11,'#8a5f44'); B.r(x,i,7,2,'#c89868'); B.r(x+7,i+2,3,9,'#4f8244')
    for x in range(0,W,12): B.r(x,100,11,22,'#a8754c'); B.r(x,100,11,2,'#d8a878'); B.r(x+10,100,1,22,'#5f4034')
    B.r(0,108,W,2,'#7a5038')
    # shed
    B.r(690,150,84,30,'#7a4a44'); [B.r(690+i,150,1,30,'#5a3438') for i in range(0,84,6)]; B.r(690,180,84,36,'#c8a070'); [B.r(690+i,180,1,36,'#8a6448') for i in range(0,84,7)]; B.r(720,186,24,30,'#7a5038'); dark(774,170,14,46,.28)
    # pond + laundry
    B.e(900,190,100,50,'#5a7a58'); B.e(904,193,92,42,'#4f9ab0'); B.e(912,196,60,18,'#8accd0'); 
    for xx,yy in((922,216),(956,206),(970,222)): B.e(xx,yy,12,7,'#4f8f4c'); B.r(xx+4,yy,3,3,'#f8b0c8')
    for x0,x1 in((640,850),(1190,1395)): 
        B.r(x0,132,4,60,'#6a4a40'); B.r(x1,132,4,60,'#6a4a40'); B.l((x0,136,x1,136),'#f4f0e0')
        x=x0+14
        while x<x1-26: c=R.choice(['#f4f0e8','#e8785a','#5a9ab0','#f0c860','#c88ab0']); ww=R.randint(14,24); hh=R.randint(18,30); B.r(x,137,ww,hh,c); B.r(x+ww-3,137,3,hh,mul(c,.8)); B.r(x,137,ww,1,mix(c,'#fff',.6)); x+=ww+R.randint(5,12)
    for x,y,w_,h_,c in((15,8,180,70,'#4f8f50'),(300,60,150,80,'#5f9a50'),(470,130,150,74,'#3f8050'),(230,4,90,56,'#6aa050'),(560,10,110,60,'#4a8a50'),(780,14,120,66,'#5a9650'),(800,240,60,44,'#c86a8a'),(1010,20,150,76,'#4a8650'),(1125,130,60,60,'#5f9a50'),(1240,14,140,70,'#5a9650'),(1420,30,110,70,'#4f8f50'),(1560,150,120,90,'#4a8a50'),(1610,20,130,70,'#5f9a50'),(1800,10,160,74,'#4f8f50'),(2010,40,130,86,'#5a9650'),(2210,14,170,70,'#4a8650')):
        dark(x+14,y+h_-6,w_,12,.22); bush(B,x,y,w_,h_,c,x,['#ffd0e0','#fff'] if c=='#c86a8a' else None)
def street():
    pave(0,G,W,84,30,14,['#cfc4b4','#c9bdad','#d5cbbb','#c4b8aa','#cbbfb2'],83,'#a3968e'); dark(0,G,W,5,.36); dark(0,G+5,W,6,.16)
    # kerb
    def curb(y,face):
        B.r(0,y,W,7,'#e2dace'); B.r(0,y,W,1,'#f8f2e6'); [B.r(i,y,1,7,'#a89c94') for i in range(0,W,48)]
        if face: B.r(0,y+7,W,6,'#8e8490'); [B.r(i,y+7,1,6,'#6a6274') for i in range(0,W,48)]; dark(0,y+13,W,4,.3)
    B.a(noise(W,216,['#5b5a6c','#5b5a6c','#5f5e70','#575668','#65647a','#525164'],84,70,[.3,.28,.18,.18,.03,.03]),0,784); curb(784,True); curb(1000,False); B.r(0,998,W,2,'#45435a')
    R=rng('road')
    for i in range(26): # cracks and patches
        x,y=R.randint(0,W-60),R.randint(805,990); p=[(x,y)]
        for j in range(R.randint(3,7)): p.append((p[-1][0]+R.randint(4,12),p[-1][1]+R.randint(-4,4)))
        B.l(p,'#48465a')
    for x,y,w_,h_ in((420,858,90,26),(1500,930,120,34),(2060,870,70,30)): B.a(noise(w_,h_,['#504e62','#4d4b5f','#545266'],x),x,y); B.o(x,y,w_,h_,'#45435a')
    def worn(x,y,w,h,c):
        im=np.array(noise(w,h,[c,c,mul(c,.96)],x+y)); im[np.random.RandomState(x+y).rand(h,w)<.05,3]=0; B.a(Image.fromarray(im),x,y)
    for y in(922,928): worn(0,y,1080,3,'#f0c050'); worn(1216,y,W-1216,3,'#f0c050')
    for x in range(20,W,170):
        if not 1000<x<1290: worn(x,806,3,40,'#e4e0dc'); worn(x-8,846,19,3,'#e4e0dc')
    for i in range(8): worn(1092+i*0,808+i*24,112,13,'#ece8e2')
    for x,y in((700,888),(1790,962)):
        B.e(x,y,34,18,'#3a384c'); B.e(x+1,y+1,32,15,'#7a7888'); [B.r(x+7+i*5,y+5+j*4,3,2,'#4a485c') for i in range(4) for j in range(2)]
    for x in(560,1650): B.r(x,794,34,8,'#2a2838'); [B.r(x+2+i*4,795,2,6,'#7a7888') for i in range(8)]
    pave(0,1007,W,57,30,14,['#cfc4b4','#c9bdad','#d5cbbb','#c4b8aa'],85,'#a3968e')
    # tactile strip at crossing
    for y0 in(772,1008): B.r(1092,y0,112,11,'#e8b848'); [B.r(1095+i*6,y0+2+j*4,3,2,'#c08a30') for i in range(18) for j in range(2)]
def park():
    y=1064; grass(0,y,W,H-y,86,.0035)
    # plaza
    pave(900,y,520,H-y,22,11,['#dcb088','#d4a67e','#e2ba94','#cc9c78'],87,'#a87a62'); B.r(896,y,5,H-y,'#eadcc8'); B.r(1420,y,5,H-y,'#eadcc8'); B.r(901,y,2,H-y,'#8a6458'); B.r(1425,y,2,H-y,'#4a7a48')
    # gravel path
    B.a(noise(900,46,['#e0cba0','#dac59a','#e6d2aa','#d0ba90'],88,40),0,1214); B.a(noise(W-1425,46,['#e0cba0','#dac59a','#e6d2aa','#d0ba90'],89,40),1427,1214)
    for a,w_ in((0,896),(1427,W-1427)): B.r(a,1213,w_,1,'#a8956c'); B.r(a,1260,w_,2,'#4f8a48')
    # low hedge along pavement with gaps, flower beds
    for a,b in((10,430),(500,880),(1440,1800),(1880,2390)):
        dark(a+4,1094,b-a,8,.25)
        for x in range(a,b-20,38): bush(B,x,1066,44,30,'#3f7f4c',x)
    for a,c in((60,['#f0607a','#ffc0c8','#fff']),(560,['#f7c548','#fff0a0','#f08a3c']),(1560,['#b070d0','#e0b0f0','#fff']),(2060,['#f0607a','#f7c548','#fff'])):
        B.e(a,1130,220,56,'#6a4438'); B.e(a+2,1130,216,52,'#8a5a44'); R=rng('bed',a)
        for i in range(300):
            t=R.uniform(0,6.28); d=math.sqrt(R.random())*.92; X=int(a+108+d*102*math.cos(t)); Y=int(1154+d*22*math.sin(t)); B.l((X,Y+5,X,Y),'#3f7f48',2); B.r(X-1,Y-2,4,4,R.choice(c)); B.px(X,Y-1,'#ffe890')
    # fountain
    cx,cy=1210,1206; q=ramp('#d8cfc4'); w_=ramp('#4fa8c0')
    B.e(cx-116,cy-44,232,112,(0,0,0,0)) if 0 else None
    dark(cx-100,cy+62,240,8,.12)
    B.e(cx-120,cy-46,240,120,q[0]); B.e(cx-119,cy-45,238,112,q[2]); B.r(cx-119,cy+10,238,10,q[2]); B.e(cx-119,cy-46,238,106,q[4]); B.e(cx-106,cy-39,212,90,q[1]); B.e(cx-105,cy-34,210,85,w_[3])
    R=rng('w')
    for i in range(70): t=R.uniform(0,6.28); d=math.sqrt(R.random())*.9; B.r(int(cx+98*d*math.cos(t))-5,int(cy+9+38*d*math.sin(t)),R.randint(5,14),1,R.choice([w_[4],w_[5],w_[2]]))
    B.r(cx-15,cy-34,30,48,q[2]); B.r(cx-15,cy-34,8,48,q[4]); B.r(cx+9,cy-34,6,48,q[1]); B.e(cx-20,cy+6,40,14,q[2])
    B.e(cx-54,cy-56,108,44,q[0]); B.e(cx-53,cy-55,106,42,q[2]); B.e(cx-53,cy-57,106,36,q[4]); B.e(cx-46,cy-53,92,27,w_[3]); B.e(cx-34,cy-50,60,12,w_[4])
    B.r(cx-7,cy-88,14,46,q[2]); B.r(cx-7,cy-88,4,46,q[4]); B.e(cx-13,cy-98,26,16,q[1]); B.e(cx-12,cy-98,24,13,q[4]); B.e(cx-7,cy-95,14,7,w_[4])
def ground(): yard(); street(); park()

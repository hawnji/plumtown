from lib import *
CW,CH,FX,FY=56,84,26,78
SK=dict(a='#f3c9a4',b='#dfa274',c='#b9774c',d='#7c4c38',e='#f0b890')
class P(S): pass
def limb(s,pts,w,rp,dark=0):
    def f(d):
        for a,b in zip(pts,pts[1:]):
            d.line((*a,*b),fill=255,width=w)
        for a in pts: d.ellipse((a[0]-w/2+.5,a[1]-w/2+.5,a[0]+w/2-.5,a[1]+w/2-.5),fill=255)
    s.part(f,rp,1 if w>4 else 0,2 if w>4 else 1,True,dark)
def ik(h,f,l,sg):
    "two-bone leg, knee forward"
    dx,dy=f[0]-h[0],f[1]-h[1]; d=min(math.hypot(dx,dy),2*l-.01); a=math.atan2(dy,dx); b=math.acos(d/(2*l)); return (h[0]+l*math.cos(a-b*sg),h[1]+l*math.sin(a-b*sg))
def draw(o,pose,ph=0):
    fph=ph; fb=pose in('front','back'); back=pose=='back'
    if fb: ph=0
    if back: o=dict(o); o['hold']=None; o['glasses']=0; o['beard']=0; o['kind']=o.get('kind') if o.get('kind') in('coat','hivis','turnout','dress','stripe') else 'shirt'
    """o outfit; pose walk|run|stand|sit|lean ; faces right (walk) or 3/4 front"""
    s=S(CW,CH); kid=o.get('kid'); sk=ramp(SK[o['sk']]); hair=ramp(o['hair']); top=ramp(o['top']); bot=ramp(o['bot']); shoe=ramp(o.get('shoe','#4a3a48'))
    leg=11.5 if not kid else 7; tor=20 if not kid else 13; t=ph*2*math.pi
    walk=pose in('walk','run'); A=9 if pose=='walk' else 13
    if kid: A*=.7
    bobv=[0,-1,-1,0,0,-1,-1,0][int(ph*8)%8] if walk else 0
    hipy=FY-3-leg*2+1+(1 if walk else 0)+bobv
    if pose=='sit': hipy=FY-18
    hx_=FX; sy=hipy-tor+ (0); br=1 if pose!='walk' and ph>.4 and pose!='run' else 0
    lean=3 if pose=='run' else 1 if walk else 0
    def foot(p):
        if walk:
            c=math.cos(p); sn=math.sin(p); return (hx_+A*c+ (1), FY-3-max(0,-sn)*(5 if pose=='walk' else 9))
        return None
    # --- far arm
    armw=5 if not kid else 4; sleeve=o.get('sleeve','long'); ac=top if sleeve!='none' else sk; W2=8 if not kid else 6
    shl=(hx_+lean-1,sy+4+br)
    def arm(p,dark,near):
        up=8 if not kid else 5
        a=math.sin(p)*.62 if pose=='walk' else math.sin(p)*.95 if pose=='run' else 0
        x0=shl[0]+(0 if walk else (-W2-1 if near else W2+1)); y0=shl[1]+1
        hold=o.get('hold') if near else None
        if pose=='sit': el=(x0+(-1 if near else 1),y0+up); hd=(x0+(5 if near else -4),y0+up+4)
        elif hold=='front': el=(x0+(3 if walk else -2),y0+up); hd=(x0+(10 if walk else 6),y0+up-2)
        elif hold=='phone': el=(x0+(3 if walk else -2),y0+up); hd=(x0+(10 if walk else 6),y0+up-6)
        elif pose=='run': el=(x0+math.sin(a)*up,y0+math.cos(a)*up); hd=(el[0]+7,el[1]-3)
        elif walk: el=(x0+math.sin(a)*up,y0+math.cos(a)*up); hd=(el[0]+math.sin(a+.35)*up,el[1]+math.cos(a+.35)*up)
        else:
            sw_=math.sin(2*math.pi*fph+(math.pi if near else 0))*3 if fb else 0; el=(x0+(-1 if near else 1),y0+up); hd=(x0,y0+up*2-sw_)
        limb(s,[(x0,y0),el,((el[0]+hd[0])/2,(el[1]+hd[1])/2)] if sleeve=='short' else [(x0,y0),el,hd],armw,ac if sleeve!='short' else sk,dark)
        if sleeve=='short': limb(s,[(x0,y0),(x0+(el[0]-x0)*.5,y0+(el[1]-y0)*.5)],armw+1,ac,dark); limb(s,[el,hd],armw-1,sk,dark)
        if o.get('cuff') and sleeve=='long': 
            m=((el[0]*.4+hd[0]*.6),(el[1]*.4+hd[1]*.6)); s.r(int(m[0]-2),int(m[1]),5,2,o['cuff'])
        g=ramp(o['glove']) if o.get('glove') else sk
        s.part(lambda d:d.ellipse((hd[0]-2,hd[1]-1,hd[0]+2,hd[1]+3),fill=255),g,0,1,True,dark); return hd
    def legd(p,dark,side):
        lw=6 if not kid else 5; hp=(hx_+(side*1 if walk else side*4),hipy)
        if walk: f=foot(p); k=ik(hp,f,leg,1)
        elif pose=='sit': k=(hp[0]+side*1,hipy+6); f=(hp[0]+side*2,FY-3)
        else:
            f=(hp[0]+side*1,FY-3-(max(0,math.sin(2*math.pi*fph+(math.pi if side>0 else 0)))*5 if fb else 0)); k=((hp[0]+f[0])/2,(hp[1]+f[1])/2)
        c=bot if o.get('legs','trousers')=='trousers' else sk
        if o.get('legs')=='tights': c=ramp(o['tights'])
        limb(s,[hp,k,f],lw if c is bot else lw-1,c,dark)
        if o.get('legs')=='shorts': limb(s,[hp,((hp[0]+k[0]*2)/3,(hp[1]+k[1]*2)/3)],lw+2,bot,dark)
        if o.get('band'): s.r(int((k[0]+f[0])/2-3),int((k[1]*.35+f[1]*.65)),7,3,o['band'])
        # shoe
        lift=0
        if walk: 
            sn=math.sin(p); c_=math.cos(p); 
            fx,fy=f; heel=2 if (c_<-.5) else 0
            s.part(lambda d:d.polygon([(fx-3,fy-1-heel),(fx+2,fy-1-heel//2),(fx+6,fy+2),(fx+6,fy+4),(fx-3,fy+3-heel)],fill=255),shoe,1,1,True,dark)
        else:
            s.part(lambda d:d.polygon([(f[0]-3,f[1]-1),(f[0]+3,f[1]-1),(f[0]+3+(side>0)*2,f[1]+3),(f[0]-3-(side<0)*2,f[1]+3)],fill=255),shoe,1,1,True,dark)
    # back items
    if o.get('pack') : 
        c=ramp(o['pack']); s.part(lambda d:d.rounded_rectangle((hx_-15 if walk else hx_-12,sy+4,hx_-4 if walk else hx_+12,sy+20),3,fill=255),c)
    if walk: arm(t+math.pi*0,1,False)
    else: arm(0,0,False)
    if walk: legd(t+math.pi,1,0); legd(t,0,0)
    else: legd(0,1 if pose=='stand' else 0,1); legd(0,0,-1)
    if o.get('style')=='long':
        X=int(hx_+lean+(2 if walk else 0)-7); Y=int(sy-15+br+(1 if kid else 0)); hs='long'
        s.part(lambda d:d.rounded_rectangle((X-3,Y,X+12 if walk else X+17,Y+23),6,fill=255),hair,1,2)
    # --- torso
    w0=W2 if walk else W2+2; hem=hipy+3
    kind=o.get('kind','shirt'); tx=hx_+lean
    if kind=='dress' or o.get('legs')=='tights' or o.get('skirt'): 
        sw=math.sin(t)*2 if walk else 0; dl=hipy+ (12 if not kid else 8); c=ramp(o['skirt']) if o.get('skirt') else top
        s.part(lambda d:d.polygon([(tx-w0+2,hipy-4),(tx+w0-2,hipy-4),(tx+w0+3+sw,dl),(tx-w0-3+sw,dl)],fill=255),c,1,3)
        for i in(-4,1,5): s.l((tx+i,hipy+1,tx+i+sw*.7,dl-2),c[2])
    if kind=='coat': hem=hipy+(10 if not kid else 6)
    s.part(lambda d:d.polygon([(tx-w0+2,sy+1+br),(tx+w0-2,sy+1+br),(tx+w0,sy+5+br),(hx_+w0-1,hem),(hx_-w0+1,hem),(tx-w0,sy+5+br)],fill=255),top,1,3)
    f0=tx+(3 if walk else 0)
    if kind=='coat': s.l((f0,sy+4,hx_+(4 if walk else 0),hem-1),top[1]); s.r(int(f0)-3,sy+9,1,2,top[5]); s.r(int(f0)-3,sy+15,1,2,top[5])
    if kind=='turnout':
        for yy in(sy+10,hem-4): s.r(int(tx-w0+1),yy,2*w0-1,4,'#e8e8c0'); s.r(int(tx-w0+1),yy+1,2*w0-1,2,'#d8f040')
        s.l((f0,sy+3,f0,hem-1),top[1])
    if kind=='hivis':
        s.r(int(tx-w0+1),sy+13,2*w0-1,3,'#f4f4e8'); s.r(int(tx-5),sy+2,3,hem-sy-2,'#f4f4e8'); s.r(int(tx+4),sy+2,3,hem-sy-2,'#f4f4e8')
    if kind=='uniform':
        s.r(int(f0),sy+3,1,14,top[1]); s.r(int(f0)+(1 if walk else 3),sy+7,4,4,'#f8d860'); s.px(int(f0)+3,sy+8,'#fff'); s.r(int(tx-w0+1),hipy-1,2*w0-1,3,'#2a2434'); s.r(int(f0),hipy-1,3,3,'#e8c860')
    if kind=='apron':
        a=ramp('#f8f2e4'); s.r(int(f0)-5,sy+6,9 if walk else 11,8,a[3]); s.r(int(f0)-7 if not walk else int(f0)-4,sy+13,13 if walk else 15,hipy+9-sy-13,a[3]); s.r(int(f0)-7 if not walk else int(f0)-4,hipy+7,13 if walk else 15,2,a[2]); s.r(int(f0)-3,sy+16,7,1,a[2]); s.px(int(f0)-4,sy+5,a[3])
    if kind=='overall':
        q=bot; s.r(int(f0)-5,sy+8,9 if walk else 11,int(hem)-sy-8,q[3]); s.r(int(f0)-5,sy+2,2,8,q[2]); s.r(int(f0)+(2 if walk else 4),sy+2,2,8,q[2]); s.r(int(f0)-3,sy+11,6,4,q[4])
    if kind=='suit':
        s.p([(f0-3,sy+1),(f0+3,sy+1),(f0,sy+12)],'#fff'); s.l((f0,sy+3,f0,sy+11),o.get('tie','#c8403a'),2); s.l((f0,sy+12,f0,hem-1),top[1]); s.l((f0-4,sy+2,f0,sy+12),top[4])
    if kind=='vest':
        s.r(int(f0)-2,sy+2,5,14,'#fff8ec'); s.r(int(f0),sy+5,1,10,'#b8b0b8')
    if kind=='stripe': [s.r(int(tx-w0+2),yy,2*w0-3,2,o['stripe']) for yy in range(int(sy)+6,int(hem)-1,5)]
    if kind=='scrubs': s.p([(f0-3,sy+1),(f0+3,sy+1),(f0,sy+6)],sk[3]); s.r(int(f0)+2,sy+9,5,5,top[4]); s.r(int(f0)+3,sy+8,2,3,'#d8403a')
    if o.get('scarf'): c=ramp(o['scarf']); s.part(lambda d:d.rounded_rectangle((tx-6,sy-2+br,tx+7,sy+3+br),2,fill=255),c,1,1); s.r(int(tx-5),sy+3,4,9,c[3]); s.r(int(tx-2),sy+3,1,9,c[1])
    if o.get('pack'): s.r(int(tx-4),sy+2,3,12,ramp(o['pack'])[2]); (None if walk else s.r(int(tx+4),sy+2,3,12,ramp(o['pack'])[2]))
    # --- neck + head
    hyy=sy-15+br+(0 if not kid else 1); hxx=tx+(2 if walk else 0)
    s.r(int(hxx-2),sy-2+br,5,4,sk[2])
    hs=o.get('style','short')
    X=int(hxx-7); Y=int(hyy)
    if hs=='pony': sw=int(math.sin(t*2)*2) if walk else 0; s.part(lambda d:(d.ellipse((X-7,Y+2,X,Y+9),fill=255),d.polygon([(X-6,Y+5),(X-1,Y+6),(X-4-sw,Y+18),(X-8-sw,Y+15)],fill=255)),hair,1,1)
    if hs=='afro': s.part(lambda d:d.ellipse((X-5,Y-7,X+18,Y+14),fill=255),hair,1,3)
    if hs=='bun': s.part(lambda d:d.ellipse((X-1 if walk else X+3,Y-8,X+7 if walk else X+11,Y),fill=255),hair,1,1)
    s.part(lambda d:d.rounded_rectangle((X,Y,X+14,Y+16),5,fill=255),sk,1,2)
    # ear, hair cap
    if walk: s.r(X+2,Y+8,3,4,sk[2]); s.r(X+2,Y+8,2,2,sk[4])
    else: 
        for xx in(X-1,X+14): s.r(xx,Y+8,2,4,sk[2])
    def cap(d):
        if walk: d.pieslice((X-1,Y-3,X+15,Y+15),180,360,fill=255); d.rectangle((X-1,Y+5,X+3,Y+(8 if hs in('short','bald','pony','bun') else 13)),fill=255); d.rectangle((X+3,Y+5,X+6,Y+6),fill=255)
        else: d.pieslice((X-1,Y-3,X+15,Y+13),180,360,fill=255); d.rectangle((X-1,Y+4,X+1,Y+(8 if hs in('short','pony','bun') else 13)),fill=255); d.rectangle((X+13,Y+4,X+15,Y+(8 if hs in('short','pony','bun') else 13)),fill=255); d.polygon([(X+2,Y+4),(X+9,Y+4),(X+3,Y+6)],fill=255)
    if hs!='bald': s.part(cap,hair,0 if hs=='afro' else 1,0 if hs=='afro' else 2,hs!='afro')
    else: s.r(X,Y+6,3,5,hair[3])
    if back:
        if hs!='bald': s.part(lambda d:d.rounded_rectangle((X,Y+1,X+14,Y+(17 if hs=='long' else 12)),4,fill=255),hair,0,2,False)
    else:
        # face
        ey=Y+8; ink='#2a1830'; blink=(pose!='walk' and pose!='run' and ph>.7)
        ex=(X+7,X+12) if walk else (X+3,X+10)
        for i,x in enumerate(ex):
            if blink: s.r(x,ey+2,2,1,ink)
            else: s.r(x,ey,2,3,ink); s.px(x,ey,'#fff')
            s.r(x-(0 if i else 1),ey-2,3,1,hair[1] if hs!='bald' else sk[1])
        ch=mix(sk[3],'#e8604a',.38); 
        if walk: s.r(X+7,ey+4,2,2,ch); s.r(X+14,ey+2,2,3,sk[3]); s.px(X+15,ey+4,sk[2]); s.r(X+10,ey+5,4,1,'#8a3038'); s.px(X+9,ey+4,'#8a3038')
        else: s.r(X+2,ey+4,2,2,ch); s.r(X+11,ey+4,2,2,ch); s.r(X+7,ey+2,1,2,sk[2]); s.r(X+5,ey+5,5,1,'#8a3038'); s.px(X+4,ey+4,'#8a3038'); s.px(X+10,ey+4,'#8a3038')
        if o.get('beard'):
            b=hair; s.r(X+(5 if walk else 1),ey+6,10 if walk else 13,3,b[3]); s.r(X+(7 if walk else 3),ey+8,7 if walk else 9,2,b[2]); s.r(X+(9 if walk else 5),ey+4,5,1,b[3])
        if o.get('glasses'): [s.o(x-1,ey-1,5,5,'#3a3040') for x in ex]; s.r(ex[0]+4,ey,ex[1]-ex[0]-4,1,'#3a3040')
    # hats
    h=o.get('hat')
    if h=='fire':
        Y-=2; q=ramp('#e8b82e'); s.part(lambda d:(d.pieslice((X-2,Y-7,X+16,Y+13),180,360,fill=255),d.polygon([(X-6,Y+5),(X+18,Y+3),(X+20,Y+5),(X-5,Y+8)],fill=255)),q,1,2); s.r(X+(9 if walk else 4),Y-4,6,8,'#c8302e'); s.t(X+(12 if walk else 7)+1,Y,'4','pix',8,'#fff'); s.l((X+7,Y-7,X+7,Y-3),q[1])
    if h in('cap','police','bakercap'):
        q=ramp(o['hatc']); s.part(lambda d:(d.pieslice((X-2,Y-5,X+16,Y+13),180,360,fill=255),d.rectangle((X+9 if walk else X+1,Y+3,X+19 if walk else X+13,Y+5),fill=255)),q,1,2)
        if h=='police': s.r(X-1,Y+1,17,2,'#1c1828'); s.r(X+(10 if walk else 6),Y-2,3,3,'#f8d860')
    if h=='hard': q=ramp('#f4c838'); s.part(lambda d:(d.pieslice((X-2,Y-6,X+16,Y+12),180,360,fill=255),d.rectangle((X-3,Y+2,X+19,Y+4),fill=255)),q,1,2); s.r(X+6,Y-6,3,7,q[5])
    if h=='chef': q=ramp('#fbf6ea'); s.part(lambda d:(d.ellipse((X-3,Y-13,X+7,Y-2),fill=255),d.ellipse((X+3,Y-15,X+12,Y-3),fill=255),d.ellipse((X+8,Y-13,X+18,Y-2),fill=255),d.rectangle((X,Y-6,X+14,Y+3),fill=255)),q,1,2); s.r(X+1,Y+1,13,1,q[2])
    if h=='beanie': q=ramp(o['hatc']); s.part(lambda d:(d.pieslice((X-2,Y-5,X+16,Y+13),180,360,fill=255),d.rectangle((X-2,Y+2,X+16,Y+5),fill=255)),q,1,2); [s.r(X-1+i*3,Y+3,1,3,q[2]) for i in range(6)]; s.e(X+4,Y-9,6,6,q[5])
    if h=='sun': q=ramp('#ecd08c'); s.part(lambda d:(d.pieslice((X-1,Y-6,X+15,Y+12),180,360,fill=255),d.ellipse((X-7,Y,X+21,Y+6),fill=255)),q,1,1); s.r(X,Y-1,15,2,'#c8503f')
    # --- near arm + held things
    H=arm(t+math.pi,0,True); H=(int(H[0]),int(H[1])); b=o.get('bag')
    if b=='case': s.part(lambda d:d.rectangle((H[0]-8,H[1]+5,H[0]+7,H[1]+15),fill=255),ramp('#7a4a34'),1,2); s.r(H[0]-3,H[1]+3,6,2,'#3a2430'); s.r(H[0]-1,H[1]+7,3,2,'#f0c860')
    if b=='shop':
        q=ramp('#d8b07c'); s.part(lambda d:d.rectangle((H[0]-6,H[1]+4,H[0]+6,H[1]+18),fill=255),q,1,2); s.l((H[0]-3,H[1]+4,H[0],H[1]+1,H[0]+3,H[1]+4),'#6a4438'); s.r(H[0]-3,H[1]-1,3,5,'#6aa84c'); s.r(H[0]+1,H[1],3,4,'#d8a058'); s.r(H[0]-3,H[1]+9,6,5,'#3f9a68')
    if b=='satchel': s.l((tx-6,sy+2,tx+5,hipy-2),'#5a3a30',2); s.part(lambda d:d.rounded_rectangle((hx_-8,hipy-3,hx_+7,hipy+8),2,fill=255),ramp('#3a6aa8'),1,2); s.r(int(hx_-3),hipy-1,6,5,'#f4f0e4')
    if o.get('hold')=='front':
        s.r(H[0]+1,H[1]-5,5,7,'#fff8ec'); s.r(H[0]+1,H[1]-5,5,1,'#6a4438'); s.r(H[0]+1,H[1]-2,5,2,'#c8683c')
    if o.get('hold')=='phone': s.r(H[0]+1,H[1]-6,4,7,'#2a2434'); s.r(H[0]+2,H[1]-5,2,5,'#a8e0f0')
    if b=='cane': s.l((H[0]+2,H[1],H[0]+4,FY),'#6a4438',2); s.r(H[0]-1,H[1]-1,5,2,'#8a5a40')
    return s
OUT=dict(
 fire=dict(sk='c',hair='#2a2030',top='#d8a24a',bot='#c8923f',kind='turnout',hat='fire',band='#d8f040',cuff='#d8f040',shoe='#2a2434',glove='#3a3a48',job=1),
 fire2=dict(sk='a',hair='#a85a30',style='pony',top='#d8a24a',bot='#c8923f',kind='turnout',hat='fire',band='#d8f040',cuff='#d8f040',shoe='#2a2434',glove='#3a3a48'),
 cabbie=dict(sk='b',hair='#4a3440',top='#5f7f58',bot='#4a4a68',kind='vest',hat='cap',hatc='#6a5a50',beard=1,hold='front'),
 baker=dict(sk='e',hair='#c87a3c',top='#e8e0d0',bot='#5a6a8a',kind='apron',hat='chef',sleeve='short'),
 cop=dict(sk='d',hair='#20202c',top='#38558c',bot='#2c3a64',kind='uniform',hat='police',hatc='#2c3a64',shoe='#20202c'),
 nurse=dict(sk='c',hair='#3a2430',style='bun',top='#4fb0a8',bot='#4fb0a8',kind='scrubs',sleeve='short',shoe='#f0f0f0',hold='front'),
 builder=dict(sk='a',hair='#6a4030',top='#f07a30',bot='#4a5a88',kind='hivis',hat='hard',shoe='#a8703c',beard=1),
 post=dict(sk='b',hair='#2a2030',top='#7ab0d8',bot='#34487a',legs='shorts',sleeve='short',bag='satchel',hat='cap',hatc='#34487a'),
 office=dict(sk='a',hair='#3a2a34',top='#4a5068',bot='#4a5068',kind='suit',bag='case',glasses=1,shoe='#2a2030'),
 exec=dict(sk='d',hair='#2a1c24',style='afro',top='#d84a5a',bot='#2f3450',kind='coat',hold='phone',shoe='#2a2030'),
 student=dict(sk='b',hair='#2a2030',style='long',top='#f0b840',bot='#4a6a9c',kind='stripe',stripe='#fff4d8',pack='#7a5a9c',shoe='#e8e8f0'),
 shopper=dict(sk='e',hair='#d89a48',style='long',top='#4f8f80',bot='#4f8f80',kind='dress',legs='bare',sleeve='short',bag='shop',shoe='#c8503f'),
 elder=dict(sk='a',hair='#d8d8e0',top='#a86a7a',bot='#6a6070',kind='coat',bag='cane',glasses=1,scarf='#e8c860'),
 jogger=dict(sk='c',hair='#4a2a24',style='pony',top='#f05a7a',bot='#2f3450',legs='shorts',sleeve='none',shoe='#58e0d0'),
 kid=dict(sk='d',hair='#2a1c24',style='afro',top='#5aa0e0',bot='#c86a3c',kid=1,kind='stripe',stripe='#fff',shoe='#e84a3c',legs='shorts',sleeve='short'),
 kid2=dict(sk='a',hair='#e0884a',style='pony',top='#f0c040',bot='#d85a7a',kid=1,skirt='#d85a7a',legs='bare',shoe='#7a4aa0'),
 parent=dict(sk='d',hair='#2a1c24',style='bun',top='#8a6ac0',bot='#4a4a68',kind='coat',scarf='#f4e8d0',shoe='#5a3a34'),
 artist=dict(sk='a',hair='#3f8a9a',top='#e8e0d4',bot='#4a4458',kind='stripe',stripe='#38405c',hat='beanie',hatc='#d8584a',glasses=1,shoe='#c84a3a'),
 gent=dict(sk='c',hair='#a8a4a8',style='bald',top='#d8b890',bot='#7a6a58',kind='vest',beard=1,shoe='#4a3430'),
 gardener=dict(sk='b',hair='#6a3a28',style='long',top='#e07a4a',bot='#5a7a9c',hat='sun',sleeve='short',shoe='#4a7a50',glove='#8ab060'),
)
_R=rng('residents',4)
for _i in range(14):
    _c=_R.choice(['#d8584a','#3f7a9c','#e8b84a','#5f8f58','#8a5a9c','#e8885a','#4fa098','#c86a8a','#e8e0d0','#4a5a80'])
    _o=dict(sk=_R.choice('abcde'),hair=_R.choice(['#2a2030','#3a2430','#6a4030','#a85a30','#d8a048','#8a8a94','#2a1c24']),style=['short','long','pony','bun','afro','short','bald'][_i%7],top=_c,bot=_R.choice(['#3f4a70','#4a4458','#6a5a50','#38405c','#7a6a58']),shoe=_R.choice(['#2a2434','#e8e8f0','#c8503f','#7a4a34']),kind=['shirt','coat','stripe','vest','dress','coat','shirt'][(_i*3)%7],sleeve=_R.choice(['long','long','short']))
    if _o['kind']=='stripe': _o['stripe']=mix(_c,'#fff8e8',.75)
    if _o['kind']=='dress': _o['legs']='bare'; _o['style']=_R.choice(['long','bun','pony'])
    if _R.random()<.3: _o['glasses']=1
    if _R.random()<.3 and _o['kind']!='stripe': _o['scarf']=_R.choice(['#e8c860','#d8584a','#f4e8d0'])
    if _o['style'] in('short','bald') and _R.random()<.5: _o['beard']=1
    if _o['style']=='short' and _R.random()<.5: _o['hat'],_o['hatc']=_R.choice(['cap','beanie']),_R.choice(['#d8584a','#3f7a9c','#5f8f58','#4a4458'])
    _k=_R.choice(['bag','hold','pack','none'])
    if _k=='bag': _o['bag']=_R.choice(['shop','satchel','case'])
    if _k=='hold': _o['hold']=_R.choice(['front','phone'])
    if _k=='pack': _o['pack']=_R.choice(['#7a5a9c','#d8783c','#3f8f80'])
    OUT['r%d'%_i]=_o
OUT.update(
 worker=dict(sk='b',hair='#4a3440',top='#d8a04a',bot='#3f6288',kind='overall',hat='cap',hatc='#3f6288',shoe='#6a4a34',glove='#c8a070'),
 worker2=dict(sk='d',hair='#2a1c24',style='bun',top='#5f8f8a',bot='#6a5a50',kind='overall',shoe='#4a3430',glove='#c8a070'),
 clerk=dict(sk='c',hair='#3a2430',style='pony',top='#7a4a6a',bot='#3f4a60',kind='apron',shoe='#e8e8f0'),
 clerk2=dict(sk='a',hair='#a85a30',top='#3f7a9c',bot='#4a4458',kind='apron',sleeve='short',glasses=1),
 teacher=dict(sk='d',hair='#4a3a40',style='bun',top='#c8683c',bot='#4a5a50',kind='vest',bag='satchel',glasses=1),
 mayor=dict(sk='b',hair='#c8c8d0',top='#6a3a5a',bot='#6a3a5a',kind='suit',scarf='#f0c848',shoe='#2a2030'),
 kid3=dict(sk='b',hair='#2a2030',top='#5fae70',bot='#4a5a88',kid=1,legs='shorts',sleeve='short',hat='cap',hatc='#d8584a',shoe='#f0c040'),
 kid4=dict(sk='e',hair='#6a4030',style='long',top='#c86aa0',bot='#5a5a88',kid=1,kind='stripe',stripe='#ffe0f0',shoe='#5ae0d0'),
 drifter=dict(sk='a',hair='#8a7a70',style='long',top='#6a7058',bot='#5a5464',kind='coat',beard=1,hat='beanie',hatc='#8a5a50',scarf='#a88a60',shoe='#4a4048'),
 drifter2=dict(sk='c',hair='#3a2c30',style='long',top='#7a6478',bot='#4a4858',kind='coat',pack='#6a7a60',shoe='#4a4048'))
NF=21
def sheet(k):
    "0-7 side walk, 8-11 toward viewer, 12-15 away, 16-18 stand (18 blinks), 19-20 sit"
    o=OUT[k]; fr=[draw(o,'run' if k=='jogger' else 'walk',i/8) for i in range(8)]+[draw(o,'front',i/4) for i in range(4)]+[draw(o,'back',i/4) for i in range(4)]+[draw(o,'stand',0),draw(o,'stand',.5),draw(o,'stand',.8),draw(o,'sit',0),draw(o,'sit',.8)]
    s=S(CW*NF,CH); [s.a(f,i*CW,0) for i,f in enumerate(fr)]; return s
def dog(c,c2):
    s=S(48*5,36); q=ramp(c)
    for f in range(5):
        F=S(48,36); t=f/4*6.28 if f<4 else 1.57; st=f==4
        for bx,ph,dk in((14,3.1,1),(29,0,1),(16,0,0),(31,3.1,0)):
            dx=0 if st else math.sin(t+ph)*4; limb(F,[(bx,21),(bx+dx*.5,26),(bx+dx,31)],3,q,dk)
        w=math.sin(t*2)*2; limb(F,[(10,17),(6,13+w*.3),(5,8+w)],3,q)
        F.part(lambda d:d.rounded_rectangle((9,14,33,24),4,fill=255),q,1,2); F.part(lambda d:(d.ellipse((28,4,40,17),fill=255),d.rectangle((36,10,44,15),fill=255)),q,1,2); F.p([(29,6),(26,14),(30,16),(33,8)],q[1]); F.r(43,9,3,3,'#2a1830'); F.r(36,8,2,3,'#2a1830'); F.px(36,8,'#fff'); F.r(28,16,4,4,'#d8403a'); F.r(13,19,14,5,c2); F.r(39,14,4,2,c2)
        s.a(F,f*48,0)
    return s
def umb(c):
    s=S(64,50); q=ramp(c); s.r(31,10,2,38,'#4a4458'); 
    s.part(lambda d:d.pieslice((3,3,60,55),180,360,fill=255),q,1,3)
    for i,x in enumerate((3,17,31,46)): s.e(x,25,15,8,(0,0,0,0))
    s.l((31,3,18,27),q[2]); s.l((32,3,46,27),q[1]); s.r(31,0,2,4,q[0]); s.l((14,14,24,7),q[5],2); s.r(31,26,2,22,'#4a4458'); return s
def pigeon():
    s=S(20*4,16)
    for f in range(2):
        x=f*20; s.part(lambda d:(d.ellipse((x+3,5,x+13,12),fill=255),d.polygon([(x+1,6),(x+5,7),(x+5,10)],fill=255),d.ellipse((x+10,(2 if f==0 else 7),x+15,(7 if f==0 else 12)),fill=255)),ramp('#8a90a8'),1,1); s.r(x+11,6,3,2,'#5fa08c'); s.px(x+13,4 if f==0 else 9,'#f08030'); s.r(x+15,(5 if f==0 else 10),2,1,'#3a3040'); s.r(x+7,13,1,2,'#e0705a'); s.r(x+10,13,1,2,'#e0705a')
    for f in range(2):
        x=40+f*20; s.part(lambda d:(d.ellipse((x+5,6,x+14,11),fill=255),d.polygon([(x+7,8),(x+12,8),(x+6,1 if f==0 else 15)],fill=255),d.ellipse((x+12,4,x+17,8),fill=255)),ramp('#8a90a8'),1,1)
    return s
if __name__=='__main__':
    o=S(CW*13,CH*len(OUT),(150,140,132,255)); [o.a(sheet(k),0,i*CH) for i,k in enumerate(OUT)]
    o.i.crop((0,0,CW*13,CH*10)).resize((CW*26,CH*20),0).save('out/p1.png'); o.i.crop((0,CH*20,CW*13,CH*34)).resize((CW*26,CH*28),0).save('out/p2.png')

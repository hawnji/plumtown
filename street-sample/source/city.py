import mid
from mid import *
P0=165; Q0=84
def city():
    C,E=S(P0*COLS,Q0*ROWS),S(P0*COLS,Q0*ROWS); L=[]
    C.a(noise(C.w,C.h,['#68a455','#68a455','#6caa58','#64a052'],1,20))
    rx=lambda y:P0*5+62+int(22*math.sin(y/95)+9*math.sin(y/31))
    def tree(x,y,c): q=ramp(c); C.r(x+1,y+3,5,1,'#4a7a48'); C.r(x,y,4,3,q[2]); C.r(x,y-1,4,3,q[3]); C.r(x,y-2,3,2,q[4])
    TC=['#4f8f48','#5a9a4c','#6fa848','#4f8f48','#d8783c','#d87a9a']
    def house(x,g,R):
        w=R.randint(9,11); q=ramp(R.choice(['#a84a40','#6a5a70','#4a6a80','#8a5a40','#5a7a5a'])); C.r(x,g-6,w,6,'#eadcc0'); C.r(x+w-1,g-6,1,6,'#b8a48c'); C.r(x-1,g-11,w+2,6,q[3]); C.r(x-1,g-11,w+2,1,q[5]); C.r(x-1,g-6,w+2,1,q[1]); C.r(x+2,g-4,2,2,'#4a7088'); C.r(x+w-4,g-4,2,2,'#4a7088'); C.r(x+w//2,g-4,1,4,'#8a4a3a'); C.r(x+w-3,g-13,2,3,'#a35a48')
        if R.random()<.7: E.r(x+2,g-4,2,2,'#ffd890')
        if R.random()<.7: E.r(x+w-4,g-4,2,2,'#ffd890')
        tree(x+w+1,g-3,R.choice(TC))
    for r in range(ROWS):
        for c in range(COLS):
            ox,oy=c*P0,r*Q0; p=plan(c,r); R=rng('city',c,r); G=oy+44; road='#5b5a6c'
            C.r(ox,G,150,5,'#cfc4b4'); C.r(ox,G+19,150,3,'#cfc4b4'); C.r(ox,G+5,P0,14,road); C.r(ox+150,oy,15,Q0,'#cfc4b4'); C.r(ox+152,oy,11,Q0,road); C.r(ox+150,G+5,15,14,road); C.r(ox,G+5,150,1,'#8e8490')
            for i in range(ox,ox+150,6): C.r(i,G+12,3,1,'#f0c050')
            for i in range(oy,oy+Q0,6): 
                if not G<i<G+20: C.r(ox+157,i,1,3,'#f0c050')
            for i in range(4): C.r(ox+146,G+7+i*3,3,2,'#ece8e2'); C.r(ox+1,G+7+i*3,3,2,'#ece8e2')
            for i in range(12,150,26): C.r(ox+i,G+2,1,3,'#3a4a58'); C.r(ox+i,G+1,1,1,'#fff2bc'); E.r(ox+i,G+1,1,1,'#fff2bc'); L.append((ox+i,G+5,13,7,'#ffc874',1.)); C.r(ox+i+10,G+18,1,4,'#3a4a58'); E.r(ox+i+10,G+18,1,1,'#fff2bc'); L.append((ox+i+10,G+20,12,6,'#ffc874',.9))
            for i in range(26 if p['row'] else 70): tree(ox+R.randint(1,143),oy+R.randint(3,16 if p['row'] else 38),R.choice(TC[:4] if p['row'] else TC))
            if p['z']=='res': [house(ox+b['x']//4+2,oy+25,R) for b in p['row']]
            for b in p['row']:
                x,w=ox+b['x']//4,(b['x']+b['w'])//4-b['x']//4; k=b.get('kind')
                if k=='house': house(x+2,G-1,R); continue
                if k=='gap': [tree(x+R.randint(1,max(2,w-6)),G-R.randint(3,16),'#5a9a4c') for _ in range(8)]; continue
                if k=='works':
                    q=ramp(b['wall']); C.r(x+1,G-13,w-2,13,q[3]); C.r(x+w-3,G-13,2,13,q[2])
                    for i in range(x+1,x+w-7,7): C.p([(i,G-13),(i,G-19),(i+6,G-13)],'#b8c0c4'); C.r(i,G-19,1,6,'#6a7480')
                    C.r(x+3,G-10,w-8,2,'#4a7088'); R.random()<.6 and E.r(x+3,G-10,w-8,2,'#ffe0a0'); C.r(x+5,G-6,6,6,'#9aa4a8'); C.r(x+8,G-34,4,18,'#a8564a'); C.r(x+8,G-34,1,18,'#d08a78'); C.r(x+8,G-31,4,1,'#f0ece0'); C.r(x+7,G-35,6,2,'#d8c0a0'); [C.e(x+9+i*3,G-41-i*3,5+i,5+i,'#e8e4e4') for i in range(3)]; continue
                h=round(b['h']/4); t=G-h; q=ramp(b['wall']); tr=ramp(b['trim']); 
                C.r(x+w,t+3,2,h-3,(26,16,56,255)) if 0 else None
                C.r(x,t-6,w,6,'#8a8690'); C.r(x,t-6,w,1,tr[4]); C.r(x,t-6,1,6,tr[3]); C.r(x+w-1,t-6,1,6,tr[1]); C.r(x+4,t-4,3,2,'#e0e4e0'); w>18 and C.r(x+w-8,t-4,3,2,'#5f90a4'); C.r(x,t,w,h,q[3]); C.r(x+w-1,t,1,h,q[1]); C.r(x,t,w,1,tr[4])
                if b.get('tank'): C.r(x+w//2,t-8,3,4,'#a8693f'); C.r(x+w//2,t-9,3,1,'#7a8088')
                for f in range(b['fl']):
                    y=int(t+2+f*(5.25 if b.get('tall') else (h-9)/max(1,b['fl'])))
                    for i in range(x+2,x+w-3,4): C.r(i,y,2,3,'#3f6480'); C.r(i,y,2,1,'#8ac0d0'); R.random()<.55 and E.r(i,y,2,3,R.choice(['#ffd890','#ffc870','#fff0b0']))
                if b['shop']: 
                    C.r(x,G-8,w,2,b['sc']); C.r(x+1,G-5,w-2,4,'#8fb0b8'); E.r(x+1,G-5,w-2,4,'#ffdc98'); C.r(x+w//2,G-5,2,5,'#6a3a34'); L.append((x+w//2,G+2,w//2+3,6,'#ffc870',.7))
                    if b.get('aw'): [C.r(i,G-6,2,2,b['aw'] if (i//2)%2 else '#f6ead0') for i in range(x,x+w-1,2)]
                else: C.r(x,G-6,w,6,'#c4a888'); C.r(x+w//2-1,G-5,3,5,'#2f6a5a'); C.r(x+3,G-4,2,2,'#3f6480'); C.r(x+w-5,G-4,2,2,'#3f6480')
                if b.get('tower'): 
                    C.r(x+3,G-7,9,7,'#d84a40'); C.r(x+14,G-7,9,7,'#7a6a68'); E.r(x+14,G-7,9,7,'#e8c890'); C.r(x+3,G-10,20,2,'#efe2c6'); X=x+w-6; C.r(X,G-30,6,30,'#a83431'); C.r(X+5,G-30,1,30,'#6a2030'); C.r(X,G-33,6,3,'#7a767e'); C.r(X,G-30,6,1,'#efe2c6'); [z.r(X+2,G-24,3,3,'#fff6e0') for z in(C,E)]
                if b.get('neon'): [(z.r(x+3,t-9,11,6,'#241a34'),z.r(x+4,t-6,4,1,'#ff6a5a'),z.r(x+9,t-8,4,1,'#5ae0d0'),z.r(x+9,t-6,4,1,'#5ae0d0')) for z in(C,E)]
                if b.get('cross'): C.r(x+w-6,t+2,4,h-11,'#e8784a'); [(z.r(x+w-5,t+3,2,4,'#fff6e4'),z.r(x+w-6,t+4,4,2,'#fff6e4')) for z in(C,E)]
            if p['z']=='sample': C.r(ox+69,G-18,5,18,'#4a3440')
            y=oy+66
            if p['low']=='houses':
                for i in range(2,138,16): house(ox+i,oy+83,R)
            elif p['low']=='lot':
                C.r(ox+3,y+1,144,15,'#6a6878')
                for i in range(6,142,6):
                    for yy in(y+2,y+11): C.r(ox+i-1,yy,1,4,'#c8c4c8'); R.random()<.55 and (C.r(ox+i+1,yy,3,4,c_:=R.choice(['#3f8fa8','#d8584a','#e8e4dc','#5a7a58','#7a5a9c'])),C.r(ox+i+1,yy+1,3,1,'#3a566c'))
            else:
                px=56 if p['z']=='sample' else R.randint(30,90); C.r(ox,y+9,150,3,'#e0cba0'); C.r(ox+px,y,33,18,'#d8ab84'); C.r(ox,y,px-4,2,'#3f7f4c'); C.r(ox+px+36,y,112-px,2,'#3f7f4c'); C.e(ox+px+12,y+4,14,9,'#d8cfc4'); C.e(ox+px+13,y+5,12,6,'#4fa8c0'); C.r(ox+px+18,y+4,2,3,'#f4f4f4')
                if p['z']=='sample': C.r(ox+58,y+2,8,6,'#3a7a6c'); [C.r(ox+58+i*2,y,2,3,'#e0607a' if i%2 else '#f4ecd8') for i in range(4)]
                for i in(4,16,28,48,97,111,128,142):
                    if not px-3<i<px+32: tree(ox+i,y+R.randint(10,14),R.choice(TC)); tree(ox+i+3,y+R.randint(6,9),R.choice(TC))
    # river, banks, bridges
    q=ramp('#3f8fb0'); R=rng('riv')
    for y in range(C.h):
        x=rx(y); g=(y-44)%Q0; W_=46
        if g<22: 
            continue
        C.r(x-3,y,W_+6,1,'#d8c89a'); C.r(x-1,y,W_+2,1,q[1]); C.r(x,y,W_,1,q[3]); C.r(x,y,5,1,q[2]); E.d.rectangle((x-3,y,x+W_+3,y),fill=(0,0,0,0))
        for _ in range(2): C.r(x+R.randint(6,W_-8),y,R.randint(2,6),1,R.choice([q[4],q[4],q[5],q[2]]))
    for r in range(ROWS):
        G=r*Q0+44; x=rx(G+10); C.r(x-5,G,57,5,'#d8cfc4'); C.r(x-5,G+19,57,3,'#d8cfc4'); C.r(x-5,G,57,1,'#8e8490'); C.r(x-5,G+21,57,3,'#6a6274'); [C.r(x-3+i*9,G+22,2,5,'#4a4458') for i in range(7)]; [C.r(x-3+i*6,G-2,1,3,'#a84a40') for i in range(9)]; C.r(x-4,G-2,54,1,'#d86a58')
    return C,E,L
def ccars():
    o={}
    for i,(c,l) in enumerate((('#f5b82e',9),('#3f8fa8',9),('#d8584a',8),('#e8e4dc',8),('#7a5a9c',8),('#2f8f9a',17))):
        for tag in'RL':
            s,e=S(l,6),S(l,6); q=ramp(c); s.r(0,2,l,3,q[3]); s.r(0,5,l,1,'#2a2438'); s.r(2 if l<12 else 0,0,l-4 if l<12 else l,2,q[5]); s.r(3 if l<12 else 1,2,l-5 if l<12 else l-3,1,'#3a566c'); s.r(l-1,3,1,1,'#fff4c8'); e.r(l-1,3,1,1,'#fff8d8'); e.r(0,3,1,1,'#ff5048')
            if l>12: e.r(1,2,l-3,1,'#ffe6a8')
            if tag=='L': s.i=s.i.transpose(0); e.i=e.i.transpose(0)
            o['c%d%s'%(i,tag)]=(s,e,l//2,6)
    return o
if __name__=='__main__':
    c,e,L=city(); c.i.save('out/city.png'); c.i.crop((330,250,900,600)).resize((1710,1050),0).save('out/ci.png')

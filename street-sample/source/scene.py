from ground import *; import row, props, people, bld
from props import SP
P=[] # name,x,y statics
def put(n,*pts): [P.append((n,x,y)) for x,y in pts]
put('lamp',(168,778),(618,778),(1036,778),(1392,778),(1694,778),(2006,778),(2336,778),(240,1060),(760,1060),(1480,1060),(1930,1060),(2320,1060),(930,1290),(1396,1290))
put('planter',(120,728),(232,728),(2196,728),(2286,728)); put('cafe',(382,764),(580,764)); put('aboard',(438,738),(1622,736)); put('hydrant',(1076,774)); put('bin',(1226,772),(1450,1058),(700,1206)); put('bookcart',(1262,736))
put('bikes',(1530,774)); put('mail',(1352,770)); put('crates',(1777,726),(1964,726)); put('meter',(256,780),(1475,780),(1816,780),(2156,780)); put('bench',(2110,752),(300,1206),(640,1206),(1620,1206),(2120,1206),(1372,1130)); put('kiosk',(990,1184))
put('tree0',(70,1316),(1790,1322)); put('tree1',(450,1330),(2330,1326)); put('tree2',(800,1334),(1540,1330)); put('tree3',(2060,1332)); 
PARK=[('van',478,850),('engine',764,852),('car3',1560,850),('car4',1900,850),('taxi',2130,850),('car1',250,850)]
def shadow(im,ax,ay,x,y,a=88):
    al=im.getchannel('A'); kx,ky=.52,.20; h=ay; W_=int(im.width+kx*h)+2; H_=int(ky*h)+2
    # out(u,v): v/ky = height, src=(u-kx*h, ay-h)
    m=al.transform((W_,H_),Image.AFFINE,(1,-kx/ky,0,0,-1/ky,ay-.5),0).point(lambda v:a if v>0 else 0)
    c=Image.new('RGBA',m.size,(26,16,56,0)); c.putalpha(m)
    X,Y=x-ax,y; base=SH.i.crop((X,Y,X+W_,Y+H_)); b=np.array(base); n=np.array(c); k=n[...,3]>b[...,3]; b[k]=n[k]; SH.i.paste(Image.fromarray(b),(X,Y))
def build():
    ground(); row.buildings(); props.allprops()
    for n,x,y in P:
        p=SP[n]; shadow(p['i'],p['ax'],p['ay'],x,y); w=dict(lamp=9,meter=4,hydrant=8).get(n,p['i'].width//3 if 'tree' not in n else 16); dark(x-w,y-2,2*w,5,.22)
        if n=='lamp': bld.lit(x,y-6,185,78,'#ffc874',1.15); bld.lit(x,y-160,60,60,'#ffd890',.6)
        if n=='kiosk': bld.lit(x,y+8,130,50,'#ffd088',.9)
    bld.lit(1210,1206,150,70,'#70d0e8',.8)
    for n,x,y in PARK: w=SP[n+'P']['i'].width; dark(x-w//2+4,y-8,w,14,.38)
    people_=dict((k,people.sheet(k)) for k in people.OUT)
    return people_
def lightmap(L,w,h,k,q=4):
    "additive light, quantised into soft steps"
    a=np.zeros((h//q,w//q,3)); 
    for x,y,rx,ry,c,s in L:
        x,y,rx,ry=x*k/q,y*k/q,max(1.5,rx*k/q),max(1.5,ry*k/q); x0,x1,y0,y1=int(max(0,x-rx)),int(min(w//q,x+rx+1)),int(max(0,y-ry)),int(min(h//q,y+ry+1))
        if x1<=x0 or y1<=y0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.sqrt(((xx-x)/rx)**2+((yy-y)/ry)**2).clip(0,1); f=(1-d)**1.5
        a[y0:y1,x0:x1]+=(f*s)[...,None]*np.array(hx(c))*.95
    a=255*(1-np.exp(-a/255)); return Image.fromarray(a.clip(0,255).astype('uint8'))

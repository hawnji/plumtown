import street,props
from lib import *
props.cars(); C=street.build()
def shrink(im,k,sharp=.6):
    w,h=im.size; W=(w+k-1)//k*k; H=(h+k-1)//k*k; c=Image.new('RGBA',(W,H),(0,0,0,0)); c.paste(im,(0,H-h)); a=np.array(c).astype(float); al=a[...,3:]/255; p=a[...,:3]*al
    f=lambda z:z.reshape(H//k,k,W//k,k,-1).mean((1,3)); A=f(al); P=f(p)/np.maximum(A,1e-6)
    b=np.pad(P,((1,1),(1,1),(0,0)),'edge'); bl=(b[:-2,1:-1]+b[2:,1:-1]+b[1:-1,:-2]+b[1:-1,2:])/4; P=P+(P-bl)*sharp
    P=(P-128)*1.06+130; return Image.fromarray(np.dstack([P,np.where(A>.5,255,0)]).clip(0,255).astype('uint8'))
if __name__=='__main__':
    o=S(1000,420,(106,166,86,255)); x=4;y=200
    for n in ['r1a','r1c','r2a','r3a','r4a','c1a','c1b','c1c','c1d','c2c','c3a','c4b','i1a','i2a','i3a','fire','police','clinic','school','depot','hall','coal']:
        i=shrink(C[n]['i'],4)
        if x+i.width>1000: x=4;y+=200
        o.a(i,x,y-i.height); x+=i.width+4
    o.i.resize((2000,840),0).save('../out/mt.png')
    o=S(420,60,(106,166,86,255)); x=4
    for n in ['r1a','r1c','r2a','r3a','r4a','c1a','c1b','c1c','c1d','c2c','c3a','c4b','i1a','i2a','i3a','fire','police','clinic','school','depot','hall','coal']:
        i=shrink(C[n]['i'],16,.9); 
        if x+i.width>420: break
        o.a(i,x,56-i.height); x+=i.width+1
    o.i.resize((1680,240),0).save('../out/ct.png')

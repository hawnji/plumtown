import numpy as np, random, math
from PIL import Image, ImageDraw, ImageFont
FD=''+__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/fonts/'
FN=dict(script='Pacifico-Regular',slab='AlfaSlabOne-Regular',bungee='Bungee-Regular',fat='AbrilFatface-Regular',right='Righteous-Regular',anton='Anton-Regular',pix='Silkscreen-Regular')
_f={}
def font(n,s):
    if (n,s) not in _f:_f[(n,s)]=ImageFont.truetype(FD+FN[n]+'.ttf',s)
    return _f[(n,s)]
def hx(s):
    if not isinstance(s,str): return tuple(s)
    s=s.lstrip('#'); s=s if len(s)>3 else ''.join(c*2 for c in s); return tuple(int(s[i:i+2],16) for i in range(0,len(s),2))
def mix(a,b,t):
    a,b=hx(a)[:3],hx(b)[:3]; return tuple(int(round(a[i]+(b[i]-a[i])*t)) for i in range(3))
def mul(a,k): return tuple(max(0,min(255,int(v*k))) for v in hx(a)[:3])
def ramp(c):
    "0 outline,1 dark,2 shade,3 base,4 light,5 highlight: shadows drift violet, lights drift warm"
    c=hx(c); return [mix(mul(c,.30),'#1c1230',.45),mix(mul(c,.55),'#35205a',.28),mix(mul(c,.78),'#4a3570',.15),c,mix(c,'#fff0c4',.28),mix(c,'#fffbe6',.58)]
class S:
    def __init__(s,w,h,bg=(0,0,0,0)):
        s.w,s.h=w,h; s.i=Image.new('RGBA',(w,h),bg); s.d=ImageDraw.Draw(s.i); s.d.fontmode='1'
    def r(s,x,y,w,h,c):
        if w>0 and h>0: s.d.rectangle((x,y,x+w-1,y+h-1),fill=hx(c))
    def o(s,x,y,w,h,c): s.d.rectangle((x,y,x+w-1,y+h-1),outline=hx(c))
    def e(s,x,y,w,h,c): s.d.ellipse((x,y,x+w-1,y+h-1),fill=hx(c))
    def l(s,p,c,w=1): s.d.line(p,fill=hx(c),width=w)
    def p(s,p,c): s.d.polygon(p,fill=hx(c))
    def px(s,x,y,c): s.d.point((x,y),fill=hx(c))
    def a(s,im,x=0,y=0):
        im=im.i if isinstance(im,S) else im
        x,y=int(x),int(y); s.i.alpha_composite(im.crop((max(0,-x),max(0,-y),im.width,im.height)),(max(0,x),max(0,y)))
    def t(s,x,y,str_,f,sz,c,anchor='mm',shadow=None,out=None):
        F=font(f,sz)
        if out:
            for dx in(-1,0,1):
                for dy in(-1,0,1): s.d.text((x+dx,y+dy),str_,font=F,fill=hx(out),anchor=anchor)
        if shadow: s.d.text((x+1,y+2),str_,font=F,fill=hx(shadow),anchor=anchor)
        s.d.text((x,y),str_,font=F,fill=hx(c),anchor=anchor)
    def part(s,fn,rp,hl=1,sh=2,out=True,dark=0):
        "draw a mask with fn(draw), then cel shade it, light from upper left"
        m=Image.new('L',(s.w,s.h),0); fn(ImageDraw.Draw(m)); m=np.array(m)>0
        a=np.array(s.i)
        def sft(m,dx,dy):
            o=np.zeros_like(m); H,W=m.shape
            o[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=m[max(0,-dy):H+min(0,-dy),max(0,-dx):W+min(0,-dx)]; return o
        if out:
            g=sft(m,1,0)|sft(m,-1,0)|sft(m,0,1)|sft(m,0,-1); a[g&~m]=(*rp[0],255)
        a[m]=(*rp[3-dark],255)
        if sh: a[m&~sft(m,-sh,-max(1,sh//2))]=(*rp[2-dark],255)
        if sh>3: a[m&~sft(m,-(sh//2),-max(1,sh//4))]=(*rp[max(0,1-dark)],255)
        if hl: a[m&~sft(m,hl,hl)]=(*rp[4-dark],255)
        s.i=Image.fromarray(a); s.d=ImageDraw.Draw(s.i); s.d.fontmode='1'; return m
def rng(*k): return random.Random(repr(k))
def brick(w,h,col,seed=1,bw=8,bh=4,mortar=None,var=.12):
    R=np.random.RandomState(seed); rp=ramp(col); m=hx(mortar) if mortar else mix(rp[2],rp[1],.35)
    yy,xx=np.mgrid[0:h,0:w]; row=yy//bh; xo=xx+(row%2)*(bw//2); c=xo//bw
    v=R.rand(h//bh+2,w//bw+3)[row,c]
    pal=np.array([rp[2],mix(rp[2],rp[3],.5),rp[3],rp[3],mix(rp[3],rp[4],var*3),mix(rp[3],rp[2],.3)],float)
    a=pal[(v*6).astype(int)]
    lum=(yy%bh==0)[...,None]*10.; a=a+lum
    a[(yy%bh==bh-1)|(xo%bw==bw-1)]=m
    # weathering: large soft blotches, quantised
    b=blot(w,h,seed+7,40); a=a*(1-.09*((b+R.rand(h,w)*.16)>.70)[...,None])
    return Image.fromarray(np.dstack([a.clip(0,255),np.full((h,w),255)]).astype('uint8'))
def blot(w,h,seed,sz):
    R=np.random.RandomState(seed); im=Image.fromarray((R.rand(h//sz+3,w//sz+3)*255).astype('uint8')).resize((w,h),Image.BICUBIC)
    return np.array(im)/255.
def noise(w,h,cols,seed=1,sz=0,p=None):
    R=np.random.RandomState(seed); C=np.array([hx(c) for c in cols],float)
    k=R.choice(len(cols),(h,w),p=p); a=C[k]
    if sz: a=a*(1-.06*((blot(w,h,seed+3,sz)+R.rand(h,w)*.18)>.64)[...,None])
    return Image.fromarray(np.dstack([a,np.full((h,w),255)]).astype('uint8'))
def tint(im,c,k):
    a=np.array(im).astype(float); a[...,:3]=a[...,:3]*(1-k)+np.array(hx(c)[:3])*k; return Image.fromarray(a.clip(0,255).astype('uint8'))
def times(im,c):
    a=np.array(im).astype(float); a[...,:3]*=np.array(c); return Image.fromarray(a.clip(0,255).astype('uint8'))

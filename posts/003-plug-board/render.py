from PIL import Image, ImageDraw, ImageFont
K=2; S=1080*K
img=Image.new("RGB",(S,S)); d=ImageDraw.Draw(img)
for y in range(S):
    t=y/S; d.line([(0,y),(S,y)],fill=(int(18+14*t),int(32+22*t),int(56+34*t)))
Y=(255,200,0); W=(255,255,255); NAVY=(18,32,56)
import re
N="/usr/share/fonts/truetype/noto/"
TR=N+"NotoSansTamil-Regular.ttf"; TB=N+"NotoSansTamil-Bold.ttf"; LR=N+"NotoSans-Regular.ttf"; LB=N+"NotoSans-Bold.ttf"
class MF:
    def __init__(s,sz,bold=False):
        s.t=ImageFont.truetype(TB if bold else TR,sz*K,layout_engine=ImageFont.Layout.RAQM)
        s.l=ImageFont.truetype(LB if bold else LR,sz*K,layout_engine=ImageFont.Layout.RAQM)
    def runs(s,t):
        out=[]
        for m in re.finditer(r'[\u0B80-\u0BFF\u200c\u200d]+(?:[ \u2014!?,.\-]+[\u0B80-\u0BFF\u200c\u200d]+)*|[^\u0B80-\u0BFF]+',t):
            seg=m.group(0); out.append((seg,s.t if re.search(r'[\u0B80-\u0BFF]',seg) else s.l))
        return out
def F(sz,bold=False): return MF(sz,bold)
def tw(t,f): return sum(d.textlength(seg,font=ft) for seg,ft in f.runs(t))
def dtext(xy,t,f,fill,stroke=0):
    x,y=xy
    for seg,ft in f.runs(t):
        d.text((x,y),seg,font=ft,fill=fill,stroke_width=stroke,stroke_fill=fill); x+=d.textlength(seg,font=ft)
def ctext(t,y,sz,fill,bold=False,maxw=1000):
    while sz>24 and tw(t,F(sz,bold))>maxw*K: sz-=2
    f=F(sz,bold); w=tw(t,f); dtext(((S-w)/2,y*K),t,f,fill)
def wrap(t,f,maxw):
    lines=[];cur=""
    for w in t.split(" "):
        c=(cur+" "+w).strip()
        if tw(c,f)<=maxw: cur=c
        else: lines.append(cur);cur=w
    lines.append(cur); return lines



import random, math
import numpy as np
from PIL import ImageFilter
random.seed(5)
HY0,HY1=16,300
H=(HY1-HY0)*K
a=np.zeros((H,S,3),float)
for y in range(H):
    t=y/H; a[y,:,:]=np.array([92,78,70])*(1-t)+np.array([62,52,48])*t
rng=np.random.default_rng(3)
a+=rng.normal(0,3,(H,S,1))
hero=Image.fromarray(np.clip(a,0,255).astype("uint8"),"RGB"); hd=ImageDraw.Draw(hero)
def soft(r,color,amax=255,power=2.0):
    yy,xx=np.mgrid[-r:r,-r:r]; d=np.sqrt(xx**2+yy**2)/r
    arr=np.zeros((2*r,2*r,4),dtype=np.uint8); arr[...,0],arr[...,1],arr[...,2]=color
    arr[...,3]=(np.clip(1-d,0,1)**power*amax).astype("uint8"); return Image.fromarray(arr,"RGBA")
def put(layer,sp,cx,cy,k=1.0):
    s=sp
    if k<0.98:
        s=sp.copy(); s.putalpha(sp.getchannel("A").point(lambda v:int(v*k)))
    layer.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
# floor line
hd.rectangle([0,(262-HY0)*K,S,H],fill=(48,40,36))
# power strip
sx0,sy0,sx1,sy1=300*K,(195-HY0)*K,780*K,(262-HY0)*K
sh=Image.new("RGBA",(S,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([sx0+6*K,sy0+10*K,sx1+8*K,sy1+14*K],14*K,fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(8*K)); hero.paste(sh,(0,0),sh); hd=ImageDraw.Draw(hero)
pa=np.zeros((sy1-sy0,sx1-sx0,3),float)
for y in range(sy1-sy0): pa[y,:,:]=244-30*y/(sy1-sy0)
pimg=Image.fromarray(pa.astype("uint8"),"RGB"); pm=Image.new("L",pimg.size,0); ImageDraw.Draw(pm).rounded_rectangle([0,0,pimg.width-1,pimg.height-1],14*K,fill=255)
hero.paste(pimg,(sx0,sy0),pm); hd=ImageDraw.Draw(hero)
hd.rounded_rectangle([sx0,sy0,sx1,sy1],14*K,outline=(150,154,162),width=3*K)
cols=[(40,40,46),(210,60,50),(40,90,200),(30,140,70),(235,185,30)]
n=5; gap=(sx1-sx0)//n
glow=Image.new("RGBA",(S,H),(0,0,0,0))
for i in range(n):
    cx=sx0+gap*i+gap//2; cy=(sy0+sy1)//2
    hd.rounded_rectangle([cx-30*K,cy-20*K,cx+30*K,cy+20*K],7*K,fill=(70,74,82),outline=(40,42,48),width=2*K)
    # plug body above socket + cable running up
    px0,py0,px1,py1=cx-26*K,sy0-52*K,cx+26*K,sy0+6*K
    hd.rounded_rectangle([px0,py0,px1,py1],8*K,fill=(236,236,240),outline=(150,154,162),width=2*K)
    hd.line([(cx,py0),(cx+(i-2)*22*K,py0-40*K)],fill=cols[i],width=9*K)
    for dx in (-10,10): hd.rectangle([cx+dx*K-2*K,py1,cx+dx*K+2*K,py1+10*K],fill=(190,194,200))
put(glow,soft(150*K,(255,120,30),210,2.0),sx0+gap*2+gap//2,(sy0+sy1)//2,0.9)
hero.paste(glow,(0,0),glow)
for j,(x,y,r) in enumerate([(560,150,22),(575,120,30),(560,92,36)]):
    sp=soft(r*K,(190,190,196),150,1.5); hero.paste(sp,(int(x*K-r*K),int((y-HY0)*K-r*K)),sp)
ov=Image.new("RGBA",(S,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
for y in range(H):
    t=y/H; al=int(215*max(0,1-t/0.6)**1.3+25*t); od.line([(0,y),(S,y)],fill=(10,18,34,min(255,al)))
hero=Image.alpha_composite(hero.convert("RGBA"),ov).convert("RGB")
img.paste(hero,(0,HY0*K))
d=ImageDraw.Draw(img)
d.rectangle([0,0,S,16*K],fill=Y)
ctext("ஒரே பிளக் போர்டில் அதிக சாதனங்களா?",30,52,Y,True)
ctext("வயர் சூடாகி, மின் தீ ஆபத்து ஏற்படலாம்!",100,27,W)
dos=["பிளக் போர்டில் உள்ள அளவு (rating) குறிப்பைப் பார்த்து, அதற்கு ஏற்ற சாதனங்களை மட்டும் இணைக்கவும்",
     "பிரிட்ஜ், ஏசி, கீசர், இஸ்திரி பெட்டிக்குத் தனிச் சாக்கெட் பயன்படுத்தவும்",
     "பிளக் போர்டு சூடாக இருந்தால், உடனே பயன்பாட்டை நிறுத்தவும்"]
donts=["ஒரு பிளக் போர்டில் இன்னொரு பிளக் போர்டை இணைக்காதீர்கள்",
       "உடைந்த, உருகிய அல்லது கருகிய பிளக் போர்டைப் பயன்படுத்தாதீர்கள்",
       "பிளக் போர்டை நீங்களே பிரித்துச் சரிசெய்யாதீர்கள்"]
def card(x0,title,items,col,icon):
    x1=x0+500; y0=325; y1=868
    d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],22*K,fill=(245,247,250))
    d.rounded_rectangle([x0*K,y0*K,x1*K,(y0+70)*K],22*K,fill=col)
    d.rectangle([x0*K,(y0+40)*K,x1*K,(y0+70)*K],fill=col)
    f=F(34,True); w=tw(title,f)
    dtext((x0*K+(500*K-w)/2,(y0+14)*K),title,f,W)
    y=y0+92; f=F(26)
    for it in items:
        cx2,cy2=(x0+36)*K,(y+17)*K
        d.ellipse([cx2-17*K,cy2-17*K,cx2+17*K,cy2+17*K],fill=col)
        if icon=="ok": d.line([(cx2-8*K,cy2),(cx2-2*K,cy2+7*K),(cx2+9*K,cy2-7*K)],fill=W,width=4*K)
        else:
            d.line([(cx2-7*K,cy2-7*K),(cx2+7*K,cy2+7*K)],fill=W,width=4*K);d.line([(cx2-7*K,cy2+7*K),(cx2+7*K,cy2-7*K)],fill=W,width=4*K)
        ls=wrap(it,f,415*K)
        for j,l in enumerate(ls): dtext(((x0+66)*K,(y+j*36)*K),l,f,(30,40,60))
        y+=len(ls)*36+30
card(30,"செய்யுங்கள்",dos,(30,150,80),"ok")
card(550,"செய்யாதீர்கள்",donts,(210,50,50),"no")
d.rounded_rectangle([30*K,885*K,1050*K,1005*K],18*K,fill=Y)
f=F(27,True)
for i,t in enumerate(["கருகிய வாசனை அல்லது சூடு தெரிந்தால்,","உரிமம் பெற்ற எலக்ட்ரீஷியனை அழைக்கவும்"]):
    w=tw(t,f); dtext(((S-w)/2,(893+i*34)*K),t,f,NAVY)
t="வயரிங் வேலைகளை நீங்களே செய்ய வேண்டாம்"; f=F(23); w=tw(t,f); dtext(((S-w)/2,965*K),t,f,NAVY)
ctext("Hire Helper  •  வீட்டுப் பாதுகாப்பு குறிப்புகள்",1024,26,W)
img.resize((1080,1080),Image.LANCZOS).save("post_plug_board.png")

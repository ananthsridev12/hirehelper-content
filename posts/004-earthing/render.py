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
# wall plate with 3-pin socket
px0,py0,px1,py1=460*K,(148-HY0)*K,620*K,(262-HY0)*K
sh=Image.new("RGBA",(S,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([px0+6*K,py0+10*K,px1+8*K,py1+14*K],18*K,fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(8*K)); hero.paste(sh,(0,0),sh); hd=ImageDraw.Draw(hero)
pa=np.zeros((py1-py0,px1-px0,3),float)
for y in range(py1-py0): pa[y,:,:]=244-28*y/(py1-py0)
pimg=Image.fromarray(pa.astype("uint8"),"RGB"); pm=Image.new("L",pimg.size,0); ImageDraw.Draw(pm).rounded_rectangle([0,0,pimg.width-1,pimg.height-1],18*K,fill=255)
hero.paste(pimg,(px0,py0),pm); hd=ImageDraw.Draw(hero)
hd.rounded_rectangle([px0,py0,px1,py1],18*K,outline=(150,154,162),width=3*K)
cx=(px0+px1)//2; cy=(py0+py1)//2
glow=Image.new("RGBA",(S,H),(0,0,0,0))
put(glow,soft(80*K,(60,220,120),200,2.0),cx,cy-22*K,0.9)
hero.paste(glow,(0,0),glow); hd=ImageDraw.Draw(hero)
# earth hole (top, bigger, green ring), two live/neutral holes below
hd.ellipse([cx-11*K,cy-40*K,cx+11*K,cy-18*K],fill=(30,32,38),outline=(40,200,100),width=4*K)
for dx in (-28,28): hd.rounded_rectangle([cx+dx*K-6*K,cy+2*K,cx+dx*K+6*K,cy+34*K],4*K,fill=(30,32,38),outline=(120,124,132),width=2*K)
f=F(15,True); w=tw("EARTH",f); dtext((cx+22*K+4*K,cy-38*K),"EARTH",f,(60,220,120))
ov=Image.new("RGBA",(S,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
for y in range(H):
    t=y/H; al=int(215*max(0,1-t/0.6)**1.3+25*t); od.line([(0,y),(S,y)],fill=(10,18,34,min(255,al)))
hero=Image.alpha_composite(hero.convert("RGBA"),ov).convert("RGB")
img.paste(hero,(0,HY0*K))
d=ImageDraw.Draw(img)
d.rectangle([0,0,S,16*K],fill=Y)
ctext("வீட்டில் எர்த்திங் சரியாக உள்ளதா?",30,52,Y,True)
ctext("மின்சாரக் கசிவு ஏற்பட்டால் உங்களைக் காக்கும் வழி!",100,27,W)
dos=["பிரிட்ஜ், வாஷிங் மெஷின், கீசருக்கு 3-பின் சாக்கெட் மட்டும் பயன்படுத்தவும்",
     "வருடம் ஒருமுறை எலக்ட்ரீஷியனிடம் எர்த்திங் சோதனை செய்யவும்",
     "லேசாக ஷாக் உணர்ந்தால், உடனே பயன்படுத்துவதை நிறுத்தவும்"]
donts=["3-பின் பிளக்கில் எர்த் பின்னை உடைக்காதீர்கள், வெட்டாதீர்கள்",
       "எர்த் இல்லாத சாக்கெட்டில் அடாப்டர் போட்டு இணைக்காதீர்கள்",
       "எர்த் வயரை நீங்களே மாற்றவோ இணைக்கவோ முயற்சிக்காதீர்கள்"]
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
for i,t in enumerate(["எர்த்திங் பற்றி சந்தேகம் இருந்தால்,","உரிமம் பெற்ற எலக்ட்ரீஷியனை அழைக்கவும்"]):
    w=tw(t,f); dtext(((S-w)/2,(893+i*34)*K),t,f,NAVY)
t="வயரிங் வேலைகளை நீங்களே செய்ய வேண்டாம்"; f=F(23); w=tw(t,f); dtext(((S-w)/2,965*K),t,f,NAVY)
ctext("Hire Helper  •  வீட்டுப் பாதுகாப்பு குறிப்புகள்",1024,26,W)
img.resize((1080,1080),Image.LANCZOS).save("post_earthing.png")

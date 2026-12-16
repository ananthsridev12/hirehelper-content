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
random.seed(11)
HY0,HY1=16,300
H=(HY1-HY0)*K
# bathroom wall: blue-grey tiles with grout lines
a=np.zeros((H,S,3),float)
for y in range(H):
    t=y/H; a[y,:,:]=np.array([112,148,176])*(1-t)+np.array([84,118,148])*t
hero=Image.fromarray(a.astype("uint8"),"RGB"); hd=ImageDraw.Draw(hero)
tile=70*K
for x in range(0,S,tile): hd.line([(x,0),(x,H)],fill=(150,178,200),width=2*K)
for y in range(0,H,tile): hd.line([(0,y),(S,y)],fill=(150,178,200),width=2*K)
for _ in range(1200):
    x=random.randint(0,S); y=random.randint(0,H); hd.point((x,y),fill=(95,128,156))
# switch plate with shading
cx,cy=540*K,(215-HY0)*K; pw,ph=130*K,150*K
box=[cx-pw//2,cy-ph//2,cx+pw//2,cy+ph//2]
sh=Image.new("RGBA",(S,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([box[0]+8*K,box[1]+12*K,box[2]+10*K,box[3]+14*K],16*K,fill=(0,0,0,140)); sh=sh.filter(ImageFilter.GaussianBlur(9*K)); hero.paste(sh,(0,0),sh); hd=ImageDraw.Draw(hero)
plate=Image.new("RGB",(pw,ph))
pa=np.zeros((ph,pw,3),float)
for x in range(pw):
    t=x/pw; pa[:,x,:]=250-26*t
plate=Image.fromarray(pa.astype("uint8"),"RGB")
m=Image.new("L",(pw,ph),0); ImageDraw.Draw(m).rounded_rectangle([0,0,pw-1,ph-1],16*K,fill=255)
hero.paste(plate,(box[0],box[1]),m); hd=ImageDraw.Draw(hero)
hd.rounded_rectangle(box,16*K,outline=(160,166,176),width=3*K)
hd.rounded_rectangle([cx-30*K,cy-48*K,cx+30*K,cy+48*K],8*K,fill=(58,62,70),outline=(30,32,38),width=2*K)
hd.rounded_rectangle([cx-24*K,cy-42*K,cx+24*K,cy-2*K],6*K,fill=(246,246,248))
# water on the plate and falling drops
def drop(layer,x,y,s,alpha=235):
    dd=ImageDraw.Draw(layer)
    dd.polygon([(x,y-1.1*s),(x-0.62*s,y+0.15*s),(x+0.62*s,y+0.15*s)],fill=(70,150,232,alpha))
    dd.ellipse([x-0.64*s,y-0.5*s,x+0.64*s,y+0.78*s],fill=(70,150,232,alpha))
    dd.ellipse([x-0.32*s,y-0.1*s,x-0.08*s,y+0.28*s],fill=(255,255,255,200))
dl=Image.new("RGBA",(S,H),(0,0,0,0))
for (x,y,s) in [(480,120,13),(610,95,11),(430,205,10),(650,190,14),(520,85,9),(700,250,9),(380,260,8),(580,140,10),(470,265,10),(615,270,9)]:
    drop(dl,x*K,(y-HY0)*K,s*K)
for (x,y,s) in [(520,185,6),(556,210,7),(535,245,5),(560,170,5)]:
    drop(dl,x*K,(y-HY0)*K,s*K,alpha=210)
dl=dl.filter(ImageFilter.GaussianBlur(0.8))
hero.paste(dl,(0,0),dl)
# darken top for headline legibility
ov=Image.new("RGBA",(S,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
for y in range(H):
    t=y/H; al=int(215*max(0,1-t/0.6)**1.3+25*t); od.line([(0,y),(S,y)],fill=(10,18,34,min(255,al)))
hero=Image.alpha_composite(hero.convert("RGBA"),ov).convert("RGB")
img.paste(hero,(0,HY0*K))
d=ImageDraw.Draw(img)
d.rectangle([0,0,S,16*K],fill=Y)
ctext("ஈரக் கையுடன் ஸ்விட்ச் தொடுகிறீர்களா?",30,52,Y,True)
ctext("இது ஆபத்தானது — நீர் மின்சாரத்தை எளிதாகக் கடத்தும்!",100,27,W)
dos=["கைகளை நன்றாகத் துடைத்து, காய வைத்த பிறகே ஸ்விட்சைத் தொடுங்கள்",
     "சமையலறை, குளியலறை சாக்கெட்டுகளில் நீர் படாமல் பார்த்துக்கொள்ளுங்கள்",
     "பிளக்கை எடுக்கும்போது, வயரை இழுக்காமல் பிளக்கைப் பிடியுங்கள்"]
donts=["ஈரக் கை, ஈரக் காலுடன் மின்சாதனங்களைத் தொடாதீர்கள்",
       "உடைந்த அல்லது சூடாகும் ஸ்விட்ச், பிளக்கைப் பயன்படுத்தாதீர்கள்"]
def card(x0,title,items,col,icon):
    x1=x0+500; y0=325; y1=868
    d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],22*K,fill=(245,247,250))
    d.rounded_rectangle([x0*K,y0*K,x1*K,(y0+70)*K],22*K,fill=col)
    d.rectangle([x0*K,(y0+40)*K,x1*K,(y0+70)*K],fill=col)
    f=F(34,True); w=tw(title,f)
    dtext((x0*K+(500*K-w)/2,(y0+14)*K),title,f,W)
    y=y0+92; f=F(27)
    for it in items:
        cx2,cy2=(x0+36)*K,(y+17)*K
        d.ellipse([cx2-17*K,cy2-17*K,cx2+17*K,cy2+17*K],fill=col)
        if icon=="ok": d.line([(cx2-8*K,cy2),(cx2-2*K,cy2+7*K),(cx2+9*K,cy2-7*K)],fill=W,width=4*K)
        else:
            d.line([(cx2-7*K,cy2-7*K),(cx2+7*K,cy2+7*K)],fill=W,width=4*K);d.line([(cx2-7*K,cy2+7*K),(cx2+7*K,cy2-7*K)],fill=W,width=4*K)
        ls=wrap(it,f,415*K)
        for j,l in enumerate(ls): dtext(((x0+66)*K,(y+j*38)*K),l,f,(30,40,60))
        y+=len(ls)*38+32
card(30,"செய்யுங்கள்",dos,(30,150,80),"ok")
card(550,"செய்யாதீர்கள்",donts,(210,50,50),"no")
d.rounded_rectangle([30*K,885*K,1050*K,1005*K],18*K,fill=Y)
f=F(27,True)
for i,t in enumerate(["சாக்கெட் அல்லது ஸ்விட்சில் உடைவு, கருகல் இருந்தால்,","உரிமம் பெற்ற எலக்ட்ரீஷியனை அழைக்கவும்"]):
    w=tw(t,f); dtext(((S-w)/2,(893+i*34)*K),t,f,NAVY)
t="வயரிங் வேலைகளை நீங்களே செய்ய வேண்டாம்"; f=F(23); w=tw(t,f); dtext(((S-w)/2,965*K),t,f,NAVY)
ctext("Hire Helper  •  வீட்டுப் பாதுகாப்பு குறிப்புகள்",1024,26,W)
img.resize((1080,1080),Image.LANCZOS).save("post002_wet_hands.png")

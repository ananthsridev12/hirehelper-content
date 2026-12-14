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
def ctext(t,y,sz,fill,bold=False):
    f=F(sz,bold); w=tw(t,f); dtext(((S-w)/2,y*K),t,f,fill)
def wrap(t,f,maxw):
    lines=[];cur=""
    for w in t.split(" "):
        c=(cur+" "+w).strip()
        if tw(c,f)<=maxw: cur=c
        else: lines.append(cur);cur=w
    lines.append(cur); return lines

import random, math
from PIL import ImageFilter
random.seed(7)
HY0,HY1=16,300
hero=Image.new("RGB",(S,(HY1-HY0)*K),(40,44,52)); hd=ImageDraw.Draw(hero)
H=(HY1-HY0)*K
# metal enclosure back panel gradient
for y in range(H):
    t=y/H; c=int(150-45*t); hd.line([(0,y),(S,y)],fill=(c,c+3,c+8))
# subtle brushed texture
for _ in range(1800):
    x=random.randint(0,S); y=random.randint(0,H); l=random.randint(40,160); g=random.randint(-10,10)
    hd.line([(x,y),(x+l,y)],fill=(max(0,min(255,130+g)),)*3,width=1)
# DIN rail
ry0,ry1=(140-HY0)*K,(158-HY0)*K
hd.rectangle([0,ry0,S,ry1+8*K],fill=(90,94,100)); hd.rectangle([0,ry0+3*K,S,ry0+8*K],fill=(170,174,180))
wires=[(200,40,30),(240,190,30),(40,90,200),(30,140,70),(210,60,50),(235,190,40),(45,95,205),(30,140,75)]
n=8; x0=70; bw=((1080-2*x0)-(n-1)*8)/n
wire_layer=Image.new("RGBA",(S,H),(0,0,0,0)); wd=ImageDraw.Draw(wire_layer)
for i in range(n):
    bx=(x0+i*(bw+8))*K; cx=bx+bw*K/2
    col=wires[i]
    # wire from top terminal curving up
    pts=[]
    for t in range(0,41):
        u=t/40; yy=(140-HY0)*K*(1-u)+ -6*K*u
        xx=cx+math.sin(u*math.pi*1.2+i)*18*K*u
        pts.append((xx,yy))
    wd.line(pts,fill=col+(255,),width=11*K,joint="curve")
    wd.line([(p[0]-2*K,p[1]) for p in pts],fill=tuple(min(255,c+60) for c in col)+(150,),width=3*K,joint="curve")
    # bottom wire
    pts2=[(cx+math.sin(u*3+i)*8*K*u, (275-HY0)*K+u*40*K) for u in [t/20 for t in range(21)]]
    wd.line(pts2,fill=col+(255,),width=11*K)
wire_layer=wire_layer.filter(ImageFilter.GaussianBlur(1.2*K))
hero.paste(wire_layer,(0,0),wire_layer)
hd=ImageDraw.Draw(hero)
# breakers with shading
for i in range(n):
    bx=(x0+i*(bw+8))*K; X0=bx; X1=bx+bw*K; Y0=(140-HY0)*K; Y1=(292-HY0)*K
    trip=(i==4)
    # shadow
    sh=Image.new("RGBA",(S,H),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle([X0+6*K,Y0+8*K,X1+10*K,Y1+12*K],10*K,fill=(0,0,0,120)); sh=sh.filter(ImageFilter.GaussianBlur(7*K)); hero.paste(sh,(0,0),sh); hd=ImageDraw.Draw(hero)
    # body vertical + horizontal gradient
    body=Image.new("RGB",(int(X1-X0),int(Y1-Y0)))
    bd=ImageDraw.Draw(body)
    for x in range(body.width):
        t=x/body.width; c=int(236-26*abs(t-0.35)*2-8*t); bd.line([(x,0),(x,body.height)],fill=(c,c,c+2))
    m=Image.new("L",body.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,body.width-1,body.height-1],10*K,fill=255)
    hero.paste(body,(int(X0),int(Y0)),m); hd=ImageDraw.Draw(hero)
    hd.rounded_rectangle([X0,Y0,X1,Y1],10*K,outline=(110,115,122),width=2*K)
    # terminal screws
    for yy in (Y0+14*K, Y1-14*K):
        hd.ellipse([X0+bw*K/2-9*K,yy-9*K,X0+bw*K/2+9*K,yy+9*K],fill=(150,155,160),outline=(80,84,90),width=2*K)
        hd.line([(X0+bw*K/2-6*K,yy),(X0+bw*K/2+6*K,yy)],fill=(70,74,80),width=2*K)
    # lever housing
    lx0=X0+14*K; lx1=X1-14*K; ly0=Y0+38*K; ly1=Y1-38*K
    hd.rounded_rectangle([lx0,ly0,lx1,ly1],6*K,fill=(45,49,56),outline=(25,28,33),width=2*K)
    mid=(ly0+ly1)/2
    if trip: ty0,ty1,lc=mid+3*K,ly1-6*K,(235,60,50)
    else: ty0,ty1,lc=ly0+6*K,mid-3*K,(238,240,242)
    hd.rounded_rectangle([lx0+5*K,ty0,lx1-5*K,ty1],5*K,fill=lc)
    hd.line([(lx0+9*K,ty0+4*K),(lx1-9*K,ty0+4*K)],fill=(255,255,255) if not trip else (255,150,140),width=2*K)
    # label strip
    hd.rectangle([X0+14*K,Y0+(ly0-Y0)/2-5*K,X1-14*K,Y0+(ly0-Y0)/2+5*K],fill=(215,218,222))
# darken for text legibility (top gradient) + slight vignette
ov=Image.new("RGBA",(S,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
for y in range(H):
    t=y/H; a=int(210*max(0,1-t/0.62)**1.3+30*t); od.line([(0,y),(S,y)],fill=(10,18,34,min(255,a)))
hero=Image.alpha_composite(hero.convert("RGBA"),ov).convert("RGB")
img.paste(hero,(0,HY0*K))
d=ImageDraw.Draw(img)
d.rectangle([0,0,S,16*K],fill=Y)
ctext("MCB அடிக்கடி டிரிப் ஆகிறதா?",32,58,Y,True)
ctext("பயப்பட வேண்டாம் — இது உங்கள் பாதுகாப்புக்கான எச்சரிக்கை!",104,27,W)
# cards
dos=["சமீபத்தில் இயக்கிய சாதனங்களை அணைத்து, பிளக்கை எடுக்கவும்",
     "கைகள் காய்ந்திருக்கும்போது, ஸ்விட்சை ஒருமுறை மட்டும் மேலே தள்ளவும்",
     "மீண்டும் டிரிப் ஆனால், தொடர்ந்து முயற்சிக்க வேண்டாம்"]
donts=["MCB-ஐ கையால் பிடித்துக்கொண்டு இயக்காதீர்கள்",
       "பெரிய MCB பொருத்தவோ, வயரை நேரடியாக இணைக்கவோ வேண்டாம்",
       "ஸ்விட்ச் போர்டை நீங்களே திறக்காதீர்கள்"]
def card(x0,title,items,col,icon):
    x1=x0+500; y0=325; y1=868
    d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],22*K,fill=(245,247,250))
    d.rounded_rectangle([x0*K,y0*K,x1*K,(y0+70)*K],22*K,fill=col)
    d.rectangle([x0*K,(y0+40)*K,x1*K,(y0+70)*K],fill=col)
    f=F(34,True); w=tw(title,f)
    dtext((x0*K+(500*K-w)/2,(y0+14)*K),title,f,W)
    y=y0+92; f=F(27)
    for it in items:
        cx,cy=(x0+36)*K,(y+17)*K
        d.ellipse([cx-17*K,cy-17*K,cx+17*K,cy+17*K],fill=col)
        if icon=="ok": d.line([(cx-8*K,cy),(cx-2*K,cy+7*K),(cx+9*K,cy-7*K)],fill=W,width=4*K)
        else:
            d.line([(cx-7*K,cy-7*K),(cx+7*K,cy+7*K)],fill=W,width=4*K);d.line([(cx-7*K,cy+7*K),(cx+7*K,cy-7*K)],fill=W,width=4*K)
        ls=wrap(it,f,415*K)
        for j,l in enumerate(ls): dtext(((x0+66)*K,(y+j*38)*K),l,f,(30,40,60))
        y+=len(ls)*38+32
card(30,"செய்யுங்கள்",dos,(30,150,80),"ok")
card(550,"செய்யாதீர்கள்",donts,(210,50,50),"no")
# bottom band
d.rounded_rectangle([30*K,885*K,1050*K,1005*K],18*K,fill=Y)
f=F(27,True)
for i,t in enumerate(["மீண்டும் மீண்டும் டிரிப் ஆனால்,","உரிமம் பெற்ற எலக்ட்ரீஷியனை அழைக்கவும்"]):
    w=tw(t,f); dtext(((S-w)/2,(893+i*34)*K),t,f,NAVY)
t="வயரிங் வேலைகளை நீங்களே செய்ய வேண்டாம்"; f=F(23); w=tw(t,f); dtext(((S-w)/2,965*K),t,f,NAVY)
ctext("Hire Helper  •  வீட்டுப் பாதுகாப்பு குறிப்புகள்",1024,26,W)
img.resize((1080,1080),Image.LANCZOS).save("post01_mcb_v7.png")

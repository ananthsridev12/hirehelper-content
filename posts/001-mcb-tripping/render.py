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
d.rectangle([0,0,S,16*K],fill=Y)
ctext("MCB அடிக்கடி டிரிப் ஆகிறதா?",36,58,Y,True)
ctext("பயப்பட வேண்டாம் — இது உங்கள் பாதுகாப்புக்கான எச்சரிக்கை!",120,27,W)
# mini board
bx0,by0,bx1,by1=300*K,185*K,780*K,290*K
d.rounded_rectangle([bx0,by0,bx1,by1],14*K,fill=(226,229,233),outline=(150,158,168),width=4*K)
n=6;pad=22*K;gap=8*K;mw=((bx1-bx0)-2*pad-(n-1)*gap)//n
for i in range(n):
    x0=bx0+pad+i*(mw+gap);x1=x0+mw;y0=by0+14*K;y1=by1-14*K
    d.rounded_rectangle([x0,y0,x1,y1],6*K,fill=(248,249,250),outline=(120,128,138),width=2*K)
    cx=(x0+x1)//2;sw=mw-22*K;trip=i==3
    d.rounded_rectangle([cx-sw//2,y0+14*K,cx+sw//2,y1-14*K],5*K,fill=(70,76,86))
    mid=(y0+y1)//2
    if trip: d.rounded_rectangle([cx-sw//2+4*K,mid+2*K,cx+sw//2-4*K,y1-18*K],4*K,fill=(255,70,60))
    else: d.rounded_rectangle([cx-sw//2+4*K,y0+18*K,cx+sw//2-4*K,mid-2*K],4*K,fill=(245,245,245))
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
img.resize((1080,1080),Image.LANCZOS).save("post01_mcb_v6.png")

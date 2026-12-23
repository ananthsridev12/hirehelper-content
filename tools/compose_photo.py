"""Compose a realistic photo post: photo + short Tamil headline band + brand tag.
usage: python3 compose_photo.py photo.jpg out.png "headline" ["small line"] [ok|warn]"""
import sys,re
from PIL import Image, ImageDraw, ImageFont
import numpy as np
photo,out,head=sys.argv[1],sys.argv[2],sys.argv[3]
sub=sys.argv[4] if len(sys.argv)>4 else ""
badge=sys.argv[5] if len(sys.argv)>5 else "ok"
K=2;S=1080*K
N="/usr/share/fonts/truetype/noto/"
TB=N+"NotoSansTamil-Bold.ttf";TR=N+"NotoSansTamil-Regular.ttf";LB=N+"NotoSans-Bold.ttf";LR=N+"NotoSans-Regular.ttf"
img=Image.open(photo).convert("RGB")
w,h=img.size;m=min(w,h);img=img.crop(((w-m)//2,(h-m)//2,(w-m)//2+m,(h-m)//2+m)).resize((S,S),Image.LANCZOS)  # centre-crop to square, no distortion
a=np.asarray(img).astype(float)
H=int(S*0.40); y0=S-H
for i in range(H):
    t=i/H; al=min(1,t*1.5)**1.2*0.93
    a[y0+i]=a[y0+i]*(1-al)+np.array([14,24,44])*al
img=Image.fromarray(a.astype("uint8"));d=ImageDraw.Draw(img)
def runs(t,bold):
    for m in re.finditer(r'[\u0B80-\u0BFF\u200c\u200d]+(?:[ \u2014!?,.\-]+[\u0B80-\u0BFF\u200c\u200d]+)*|[^\u0B80-\u0BFF]+',t):
        seg=m.group(0);yield seg,(TB if bold else TR) if re.search(r'[\u0B80-\u0BFF]',seg) else (LB if bold else LR)
def width(t,sz,bold):
    return sum(d.textlength(s,font=ImageFont.truetype(f,sz*K,layout_engine=ImageFont.Layout.RAQM)) for s,f in runs(t,bold))
def draw(t,y,sz,col,bold=False,maxw=960):
    while sz>22 and width(t,sz,bold)>maxw*K: sz-=2
    x=(S-width(t,sz,bold))/2
    for s,f in runs(t,bold):
        ft=ImageFont.truetype(f,sz*K,layout_engine=ImageFont.Layout.RAQM);d.text((x,y*K),s,font=ft,fill=col);x+=d.textlength(s,font=ft)
draw(head,800,62,(255,200,0),True)
if sub: draw(sub,890,32,(255,255,255))
draw("Hire Helper  •  வீட்டுப் பாதுகாப்பு",1010,26,(220,226,236))
# badge
cx,cy,r=(1080-95)*K,95*K,52*K
col=(30,150,80) if badge=="ok" else (210,50,50)
d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=col,outline=(255,255,255),width=5*K)
if badge=="ok": d.line([(cx-24*K,cy+2*K),(cx-6*K,cy+20*K),(cx+26*K,cy-18*K)],fill=(255,255,255),width=9*K)
else:
    d.line([(cx-20*K,cy-20*K),(cx+20*K,cy+20*K)],fill=(255,255,255),width=9*K);d.line([(cx-20*K,cy+20*K),(cx+20*K,cy-20*K)],fill=(255,255,255),width=9*K)
img.resize((1080,1080),Image.LANCZOS).save(out)

#!/usr/bin/env python3
"""Generate an original story-style YouTube thumbnail using Pillow only."""
import argparse, json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 720

def font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def hexrgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i+2], 16) for i in (0,2,4))

def gradient():
    im = Image.new("RGB", (W,H))
    px = im.load()
    top, bottom = (17,25,47), (112,54,39)
    for y in range(H):
        t=y/(H-1)
        c=tuple(int(top[i]*(1-t)+bottom[i]*t) for i in range(3))
        for x in range(W): px[x,y]=c
    return im

def glow_layer(im, xy, radius, color, blur=75):
    layer=Image.new("RGBA", (W,H), (0,0,0,0))
    d=ImageDraw.Draw(layer)
    x,y=xy
    d.ellipse((x-radius,y-radius,x+radius,y+radius), fill=(*color,110))
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))

def draw_character(im, cx=940, cy=390, scale=1.0, accent=(246,183,60)):
    d=ImageDraw.Draw(im)
    # Ground shadow
    d.ellipse((cx-170*scale,cy+205*scale,cx+180*scale,cy+255*scale), fill=(5,8,18,150))
    # Body / jacket
    d.rounded_rectangle((cx-112*scale,cy+80*scale,cx+112*scale,cy+270*scale),
                        radius=int(55*scale), fill=(28,54,83,255), outline=(8,15,29,255), width=8)
    d.polygon([(cx-45*scale,cy+88*scale),(cx,cy+190*scale),(cx+45*scale,cy+88*scale)],
              fill=(235,225,199,255))
    # Neck
    d.rounded_rectangle((cx-38*scale,cy+45*scale,cx+38*scale,cy+125*scale),
                        radius=int(18*scale), fill=(190,125,83,255))
    # Head
    d.ellipse((cx-118*scale,cy-145*scale,cx+118*scale,cy+100*scale),
              fill=(224,166,119,255), outline=(44,27,26,255), width=9)
    # Hair cap
    d.pieslice((cx-125*scale,cy-160*scale,cx+125*scale,cy+55*scale),180,355,
               fill=(38,27,25,255), outline=(38,27,25,255))
    # Ears
    d.ellipse((cx-135*scale,cy-35*scale,cx-95*scale,cy+28*scale),fill=(205,145,103,255))
    d.ellipse((cx+95*scale,cy-35*scale,cx+135*scale,cy+28*scale),fill=(205,145,103,255))
    # Eyes and brows: curious expression
    d.line((cx-67*scale,cy-38*scale,cx-25*scale,cy-48*scale),fill=(48,29,26,255),width=max(3,int(8*scale)))
    d.line((cx+25*scale,cy-48*scale,cx+67*scale,cy-38*scale),fill=(48,29,26,255),width=max(3,int(8*scale)))
    for ex in (-47,47):
        d.ellipse((cx+(ex-9)*scale,cy-25*scale,cx+(ex+9)*scale,cy+2*scale),fill=(25,25,28,255))
    d.arc((cx-38*scale,cy+8*scale,cx+38*scale,cy+66*scale),10,170,fill=(93,38,35,255),width=max(3,int(7*scale)))
    # Highlight rim
    d.arc((cx-118*scale,cy-145*scale,cx+118*scale,cy+100*scale),205,300,
          fill=(*accent,255),width=max(3,int(7*scale)))
    # Pointing arm
    d.line((cx-80*scale,cy+135*scale,cx-195*scale,cy+40*scale),fill=(224,166,119,255),width=max(16,int(42*scale)))
    d.ellipse((cx-218*scale,cy+17*scale,cx-170*scale,cy+65*scale),fill=(224,166,119,255))

def fit_text(text, max_width, start=100, minimum=42):
    for size in range(start, minimum-1, -2):
        f=font(size)
        box=f.getbbox(text)
        if box[2]-box[0] <= max_width:
            return f
    return font(minimum)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",default="thumbnail_generator/input.json")
    ap.add_argument("--output",default="thumbnail.png")
    args=ap.parse_args()
    cfg=json.loads(Path(args.input).read_text(encoding="utf-8"))
    title=str(cfg.get("title","A GREAT STORY")).upper().strip()[:48]
    subtitle=str(cfg.get("subtitle","")).strip()[:70]
    topic=str(cfg.get("topic","history")).lower()
    accent=hexrgb(cfg.get("accent","#F6B73C"))
    random.seed(topic)
    im=gradient().convert("RGBA")
    # Atmospheric light and distant layered silhouettes
    glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse((700,80,1280,650),fill=(*accent,95))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(105)))
    d=ImageDraw.Draw(im)
    # Distant skyline / mountains
    d.polygon([(0,470),(130,330),(260,440),(390,290),(560,450),(720,315),(900,470),(1080,330),(1280,450),(1280,720),(0,720)],
              fill=(20,35,54,230))
    # Ancient-column silhouettes
    for x in (760,850,1110,1200):
        d.rectangle((x,300,x+24,590),fill=(13,22,38,220))
        d.polygon([(x-16,300),(x+12,270),(x+40,300)],fill=(13,22,38,230))
        d.rectangle((x-12,575,x+36,600),fill=(13,22,38,230))
    # Foreground scene panel
    d.rounded_rectangle((42,48,750,665),radius=30,fill=(8,13,25,170),outline=(255,255,255,38),width=3)
    # Accent marker and typography
    d.rounded_rectangle((78,92,94,222),radius=8,fill=(*accent,255))
    words=title.split()
    lines=[]
    line=""
    for word in words:
        trial=(line+" "+word).strip()
        if d.textbbox((0,0),trial,font=font(105))[2] > 610 and line:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    if len(lines)>3:
        lines=lines[:2]+[" ".join(lines[2:])]
    y=235 if len(lines)==1 else 185
    for i,ln in enumerate(lines):
        f=fit_text(ln,610,108 if len(lines)<=2 else 88,48)
        # shadow + warm outline
        d.text((82,y+8),ln,font=f,fill=(0,0,0,210),stroke_width=7,stroke_fill=(0,0,0,210))
        d.text((78,y),ln,font=f,fill=(255,248,231,255),stroke_width=2,stroke_fill=(*accent,255))
        y += f.size*1.08
    if subtitle:
        sf=fit_text(subtitle,610,34,24)
        d.rounded_rectangle((78,565,700,625),radius=15,fill=(*accent,245))
        d.text((98,574),subtitle,font=sf,fill=(22,24,30,255))
    # Character overlaps the scene for depth
    draw_character(im, 1000, 390, 1.12, accent)
    # Vignette
    vign=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vign)
    vd.ellipse((-160,-130,W+160,H+130),fill=220)
    vign=vign.filter(ImageFilter.GaussianBlur(95))
    dark=Image.new("RGBA",(W,H),(0,0,0,0))
    dark.putalpha(Image.eval(vign,lambda p: 255-p))
    im.alpha_composite(dark)
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True)
    im.convert("RGB").save(out,quality=95)
    print(f"PASS: wrote {out} ({W}x{H}, RGB)")
if __name__=="__main__": main()

"""Render the animated histology atlas with ModernGL and encode in FFmpeg."""

import json
import os
import subprocess
import sys
import time
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from skin import gl,render
from PIL import Image, ImageDraw, ImageFont, ImageOps


os.chdir(Path(__file__).parent)
sc = json.loads(Path("cache/scenes.json").read_text())
W, H = 1920, 1080
gl.init(W, H)
fps = 24
book=json.load(open("lesson.json"))
labels={l.split("|")[0]:l.split("|")[1:] for l in Path("labels.txt").read_text(encoding="utf8").splitlines()}
refs=['Skin section model','Epidermal layers','Skin surface','Hairs at the surface','Cutaneous structures','Thick and thin skin','Skin histology','Skin tone and texture','Developing fingernail','Nail root and matrix']

blue = "#003768"
red = "#b30838"
sea = "#09665f"


@lru_cache(None)
def font(n, b=True):
    return ImageFont.truetype(
        "C:/Windows/Fonts/" + ("segoeuib" if b else "segoeui") + ".ttf", n
    )


@lru_cache(1)
def card(k, j):
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)

    def text(x, y, s, size, col=blue, b=True, anchor="lm", limit=1810):
        while font(size, b).getlength(s) > limit:
            size -= 1
        d.text((x, y), s, col, font(size, b), anchor=anchor)

    if k == len(sc):
        im.paste("#fafcfb", (0, 0, W, H))
        logo = ImageOps.contain(
            Image.open("../app/assets/lsc-north-harris.png").convert("RGBA"), (370, 230)
        )
        im.alpha_composite(logo, (960 - logo.width // 2, 118))
        portrait = ImageOps.fit(
            Image.open("../app/assets/author-victor-garcia.png"), (161, 161)
        )
        mask = Image.new("L", (161, 161))
        ImageDraw.Draw(mask).ellipse((0, 0, 160, 160), 255)
        d.ellipse((290, 475, 465, 650), "#c7eafb")
        im.paste(portrait, (297, 482), mask)
        text(525, 432, "CREATED BY", 30, red)
        text(525, 509, "Dr. Victor Garcia Martinez, MSN-FNP, RN", 54, limit=1240)
        text(525, 587, "Associate Professor", 44, blue, False)
        text(525, 653, "Lone Star College-North Harris", 44, blue, False)
        text(
            960,
            884,
            "BIOL 2401     /     Chapter 6     /     Narrated with Kokoro af_heart",
            33,
            sea,
            True,
            "mm",
        )
        gl.overlay.write(im.tobytes())
        return
    im.paste('#fcfcf9',(0,0,W,H))
    d.rounded_rectangle((62,203,1216,853),24,(0,0,0,0))
    key=book['keys'][k]
    pic=book['pics'][k]
    text(86,65,f"BIOL 2401    /    CHAPTER 6     •     {book['title'].upper()}",29,red)
    text(82,141,sc[k]['title'],64,limit=1160)
    text(1832,73,f"{k+1:02}   /   {len(sc):02}",32,blue,True,"rm")
    d.rounded_rectangle((1260,220,1856,857),34,"#ffffff",outline="#ccdce0",width=3)
    text(1300,272,"ANATOMY REFERENCE",26,sea)
    a=Image.open('references/'+str(pic)+'.jpg')
    a=ImageOps.contain(a,(550,448),Image.Resampling.LANCZOS)
    im.paste(a,(1558-a.width//2,534-a.height//2))
    text(1558,796,refs[pic],33,blue,True,"mm",545)
    if pic>=8:text(1558,832,"Image © Marius Loots",21,sea,False,"mm")
    if key=="area":
        text(437,235,"FRONT",25,sea,True,"mm")
        text(842,235,"BACK",25,sea,True,"mm")
    for n in range(4):d.rounded_rectangle((84+n*69,878,140+n*69,886),4,red if n<=j else '#95b7c6')
    label=labels[key][j]
    if key=='sweat' and book['slug']=='skin-glands':label=['Gland with a coiled tube','Direct opening at the surface','Evaporation removes heat','Reduced sweating limits cooling'][j]
    text(82,939,label,47,limit=1752)
    gl.overlay.write(im.tobytes())

def frame(t,raw=False):
    k=next((i for i,ch in enumerate(sc) if t<ch["end"]),len(sc))
    gl.begin()
    if k==len(sc):
        card(k,0)
        return gl.end(fade=min(1,(t-sc[-1]['end'])*4))
    ch=sc[k]
    sec=t-ch['start']
    span=ch['end']-ch['start']
    j=sum(a<=t for a,_,_ in ch["lines"][1:])
    a,b,_=ch['lines'][j]
    p=j+max(0,min(.999,(t-a)/(b-a)))
    if raw:gl.overlay.write(bytes(W*H*4))
    else:card(k,j)
    render(book['keys'][k],sec,sec/span,p)
    return gl.end(focus=.13,aperture=.93,fade=min(1,sec*4 if k else 1,(span-sec)*4))

def still(t,raw=False):
    return Image.frombytes("RGBA",(W,H),frame(t,raw)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB')

if __name__ == "__main__":
    start = time.time()
    if "render" in sys.argv:
        total = round((sc[-1]["end"] + 4) * fps)
        pipe = subprocess.Popen(
            [
                imageio_ffmpeg.get_ffmpeg_exe(),
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgba",
                "-s",
                "1920x1080",
                "-r",
                str(fps),
                "-i",
                "-",
                "-vf",
                "vflip,format=yuv420p",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "17",
                "-threads",
                "5",
                "cache/clean.mp4",
            ],
            stdin=subprocess.PIPE,
        )
        for i in range(total):
            pipe.stdin.write(frame(i / fps))
            if i % 240 == 0:
                print(i, total, round(time.time() - start, 1), flush=True)
        pipe.stdin.close()
        assert pipe.wait() == 0
    else:
        sheet=Image.new("RGB",(1440,270*((len(sc)+3)//3)),"white")
        for i,ch in enumerate(sc+[{"end":sc[-1]["end"]+4}]):
            t=ch['end']-2
            im=still(t)
            if 'quick' in sys.argv and i<len(sc):
                im=still(ch['start']+.53*(ch['end']-ch['start']))
            im.save(f"cache/view{i}.jpg",quality=94)
            sheet.paste(im.resize((480,270)),(480*(i%3),270*(i//3)))
        sheet.save("cache/sample.jpg",quality=93)
        if 'quick' in sys.argv: sys.exit()
        for i,ch in enumerate(sc):
            key=book["keys"][i]
            frac=dict(vapor=.28,shiver=.26,cycle=.49,exchange=.66,balance=.85,close=.34,immune=.42,cut=.75,groove=.64,graft=.61).get(key,.81)
            t=ch['start']+frac*(ch['end']-ch['start'])
            still(t,True).crop((62,203,1216,853)).save(f"../app/slides/{i+1}.jpg",quality=94)

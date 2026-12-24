#!/bin/bash
# lays the moving part over the still frame, adds a little contrast, and makes the hero loop, its first frame and the share picture
cd "$(dirname "$0")"; C="curves=master='0/0 0.6/0.58 0.9/0.865 0.97/0.955 1/1'"
python3 - <<'P'
# lays each moving part over the still frame with a soft edge; the redone frames win; stops if any track is flat black
import os;from PIL import Image,ImageDraw,ImageFilter;from concurrent.futures import ThreadPoolExecutor
os.makedirs('render/final',exist_ok=True);base=Image.open('render/w2/0000.png').convert('RGB');X,E=336,56
def one(i):
    n='%04d.png'%i;f='render/part2/'+n if os.path.exists('render/part2/'+n) else 'render/part/'+n;m=Image.open(f).convert('RGB')
    assert m.getpixel((150,660))[0]>20,f
    o=base.copy();o.paste(m,(X,base.height-m.height),mask);o.save('render/final/'+n,compress_level=1)
w,h=Image.open('render/part/0000.png').size;mask=Image.new('L',(w,h+200),0);ImageDraw.Draw(mask).rectangle((E,E,w-E,h+200),fill=255);mask=mask.filter(ImageFilter.GaussianBlur(E/3)).crop((0,0,w,h))
with ThreadPoolExecutor(6) as p:list(p.map(one,range(144)))
P
[ $? = 0 ] || exit 1
ffmpeg -y -v error -framerate 24 -i render/final/%04d.png -vf "format=gbrp,$C,format=yuv420p" -frames:v 144 -c:v libx264 -preset slow -crf 18 -tune animation -movflags +faststart img/hero.mp4
ffmpeg -y -v error -i render/w2/0000.png -vf "$C" -q:v 2 img/hero.jpg
ffmpeg -y -v error -i render/w2/0000.png -vf "$C,scale=1200:-1,crop=1200:630:0:45" -q:v 2 img/share.jpg; ls -la img/hero* img/share.jpg

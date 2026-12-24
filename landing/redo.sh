#!/bin/bash
# renders the frames whose track came out flat black again, a few at a time, into render/part2
cd "$(dirname "$0")"; mkdir -p render/part2; export PART=1 FONT="$PWD/render/label.ttf"
bad(){ python3 - <<'P'
from PIL import Image;import os
g=lambda f:os.path.exists(f) and Image.open(f).convert('RGB').getpixel((150,660))[0]>20
b=[i for i in range(144) if not g('render/part/%04d.png'%i) and not g('render/part2/%04d.png'%i)];print(b[0] if b else -1,len(b))
P
}
for n in 1 2 3 4 5 6 7 8 9 10; do read a c <<< "$(bad)"; echo "first bad $a, left $c"; [ "$a" = -1 ] && break; [ -f render/part2/$(printf %04d $a).png ] && mv render/part2/$(printf %04d $a).png render/t/bad-$a-$n.png
/Applications/Blender.app/Contents/MacOS/Blender -b -P hero.py -- 2240 1260 14 "$PWD/render/part2" $a $((a+16<144?a+16:144)) 2>&1 | grep -c Saved; done; bad

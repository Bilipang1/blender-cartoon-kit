"""ref crop | our render, same height.  python side.py <ref.jpg> x0,y0,x1,y1 <ours.png> <out.jpg>"""
import sys
from PIL import Image
ref, box, ours, out = sys.argv[1], tuple(map(int, sys.argv[2].split(","))), sys.argv[3], sys.argv[4]
a = Image.open(ref).convert("RGB").crop(box); b = Image.open(ours).convert("RGB")
h = 1080; a = a.resize((round(a.width * h / a.height), h)); b = b.resize((round(b.width * h / b.height), h))
im = Image.new("RGB", (a.width + b.width + 12, h), "white"); im.paste(a, (0, 0)); im.paste(b, (a.width + 12, 0)); im.save(out, quality=90)

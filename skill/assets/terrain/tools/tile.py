"""python tile.py out.jpg height img1 img2 ... : side by side at one height"""
import sys
from PIL import Image
out, h = sys.argv[1], int(sys.argv[2]); ims = [Image.open(p).convert("RGB") for p in sys.argv[3:]]
ims = [im.resize((int(im.width * h / im.height), h)) for im in ims]
s = Image.new("RGB", (sum(i.width for i in ims), h))
x = 0
for im in ims: s.paste(im, (x, 0)); x += im.width
s.save(out, quality=82)

"""median colour of the darkest 15 % / middle / brightest 30 % (by luma) inside a box: python tones.py img x0,y0,x1,y1 [...] (fractions)"""
import sys, numpy as np
from PIL import Image
a = sys.argv[1:]
hx = lambda c: "#%02x%02x%02x" % tuple(int(v) for v in c)
for img, box in zip(a[::2], a[1::2]):
    im = np.asarray(Image.open(img).convert("RGB")).astype(float); H, W, _ = im.shape
    x0, y0, x1, y1 = map(float, box.split(",")); p = im[int(y0*H):int(y1*H), int(x0*W):int(x1*W)].reshape(-1, 3)
    p = p[np.argsort(p @ [0.2126, 0.7152, 0.0722])]; n = len(p)
    print(img.split("/")[-1].split("\\")[-1], box, "shade", hx(np.median(p[: n * 15 // 100], 0)), "mid", hx(np.median(p[n * 40 // 100: n * 60 // 100], 0)), "lit", hx(np.median(p[n * 70 // 100:], 0)))

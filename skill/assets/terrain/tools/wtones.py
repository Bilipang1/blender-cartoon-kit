"""water tones: python wtones.py img x0,y0,x1,y1 [...]: shade / mid / lit medians (darkest 15 %, middle, top 30 %) of the BLUE-dominant pixels (b > r + 12, b >= g - 6) in the box (fractions) + their share"""
import sys, numpy as np
from PIL import Image
a = sys.argv[1:]; hx = lambda c: "#%02x%02x%02x" % tuple(int(v) for v in c)
for img, box in zip(a[::2], a[1::2]):
    im = np.asarray(Image.open(img).convert("RGB")).astype(float); H, W, _ = im.shape
    x0, y0, x1, y1 = map(float, box.split(",")); p = im[int(y0*H):int(y1*H), int(x0*W):int(x1*W)].reshape(-1, 3)
    m = (p[:, 2] > p[:, 0] + 12) & (p[:, 2] >= p[:, 1] - 6); q = p[m]
    if len(q) < 20: print(img, box, "few blue px", len(q)); continue
    q = q[np.argsort(q @ [0.2126, 0.7152, 0.0722])]; n = len(q)
    print(img.replace("\\", "/").split("/")[-1], box, "share %.2f" % m.mean(), "shade", hx(np.median(q[: n * 15 // 100], 0)), "mid", hx(np.median(q[n * 40 // 100: n * 60 // 100], 0)), "lit", hx(np.median(q[n * 70 // 100:], 0)))

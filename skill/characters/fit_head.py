"""Measure a head outline in a frame and fit the bean (blob) to it, so the head shape is measured, not eyeballed.
python fit_head.py <image> <x,y inside the head fill> [skip angles a0,a1 covered by a hat, degrees, 90 = up]
Prints the bean numbers (in head-fill widths) and how far off the fit is."""
import math, sys
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

img, (sx, sy) = sys.argv[1], map(int, sys.argv[2].split(","))
skip = tuple(map(float, sys.argv[3].split(","))) if len(sys.argv) > 3 else None
im = np.asarray(Image.open(img).convert("RGB")).astype(int)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
fill = (r > 165) & (g > 165) & (b > 205) & (abs(r - g) < 30)          # white-to-lavender head colour
# keep only the fill connected to the seed (flood fill, 4-neighbours)
seen = np.zeros(fill.shape, bool); stack = [(sy, sx)]
while stack:
    y, x = stack.pop()
    if y < 0 or x < 0 or y >= fill.shape[0] or x >= fill.shape[1] or seen[y, x] or not fill[y, x]: continue
    seen[y, x] = True; stack += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
ys, xs = np.nonzero(seen); W = xs.max() - xs.min() + 1
cx = (xs.max() + xs.min()) / 2; cy = ys[(xs == xs.max()) | (xs == xs.min())].mean()   # centre: mid width, at the widest rows
angs = np.arange(0, 360, 4.0); rad = []
for a in angs:                                                         # radius of the fill along each ray (z up)
    dx, dy = math.cos(math.radians(a)), -math.sin(math.radians(a)); last = 0
    for t in range(1, int(W)):
        x, y = int(round(cx + dx * t)), int(round(cy + dy * t))
        if 0 <= y < seen.shape[0] and 0 <= x < seen.shape[1] and seen[y, x]: last = t
    rad.append(last / W)
rad = np.array(rad)
ok = np.ones(len(angs), bool) if not skip else ~((angs >= skip[0]) & (angs <= skip[1]))

def blob(a, b, n_top, n_bot, egg, asym, rot, cx0, cz0, n=180):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); e = 2 / (n_top if s < 0 else n_bot)
        X = math.copysign(abs(c) ** e, c); Y = math.copysign(abs(s) ** e, s)
        X *= (1 + egg * Y) * (1 + asym * math.copysign(1, X)); x, y = a * X, b * Y
        out.append((cx0 + x * math.cos(rot) - y * math.sin(rot), cz0 - (x * math.sin(rot) + y * math.cos(rot))))
    return out

def model(p):
    pts = blob(*p); th = np.array([math.atan2(z, x) for x, z in pts]); rr = np.array([math.hypot(x, z) for x, z in pts])
    o = np.argsort(th); return np.interp(np.radians(angs), th[o], rr[o], period=2 * math.pi)

p0 = [0.5, 0.42, 2.2, 2.3, 0.0, 0.0, 0.0, 0.0, 0.0]
lo = [0.4, 0.3, 1.5, 1.5, -0.3, -0.2, -0.3, -0.1, -0.15]; hi = [0.6, 0.6, 4.0, 4.0, 0.3, 0.2, 0.3, 0.1, 0.15]
fit = least_squares(lambda p: (model(p) - rad)[ok], p0, bounds=(lo, hi))
names = ["a", "b", "n_top", "n_bot", "egg", "asym", "rot", "cx", "cz"]
print("fill width px:", W, " centre px:", (round(cx), round(cy)))
print("bean:", ", ".join(f"{n}={v:.3f}" for n, v in zip(names, fit.x)), f"  (rot = {math.degrees(fit.x[6]):.1f} deg)")
err = (model(fit.x) - rad)[ok]; print(f"fit error: mean {abs(err).mean() * 100:.2f} %, worst {abs(err).max() * 100:.2f} % of the head width")
print("height / width of the fitted bean:", round(fit.x[1] / fit.x[0], 3))
print("radius every 30 deg (0 = right, 90 = up), measured vs fitted:")
for a in range(0, 360, 30):
    i = int(a / 4); print(f"  {a:3d}  {rad[i]:.3f}  {model(fit.x)[i]:.3f}{'   (hat, skipped)' if not ok[i] else ''}")

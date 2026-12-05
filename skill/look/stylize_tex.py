# Photo texture -> cartoon-look surface colour (blender-cartoon-look §2). Run once per texture, keep the result.
# usage: python stylize_tex.py <photo_diffuse> <out.png> [--base #hex] [--hue 0.25] [--sat 1.2] [--smooth 1.0]
#   - fine photo grain is smoothed away while edges (cracks, joints, stone outlines) stay crisp
#     (edge-preserving filter, run on a wrap-padded copy so the result still tiles);
#   - --base: recolour onto a painted base colour = photo brightness x base, keeping --hue of the photo's own colour
#     (LESSONS rule for photo ground textures: "photo luminance x base colour, ~25 % photo hue");
#   - --light / --dark: share of bright speckle / dark crack contrast kept (0.4 / 0.9);
#   - --sat: saturation push (the refs' surfaces are cleaner and more saturated than photos).
# Normal / roughness maps are not touched: pass them through as they are (crevices stay dark in the light).
import sys, argparse
import numpy as np
import cv2

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--base", default=None); ap.add_argument("--hue", type=float, default=0.25)
ap.add_argument("--sat", type=float, default=1.2); ap.add_argument("--smooth", type=float, default=1.0)
ap.add_argument("--light", type=float, default=0.4)  # bright speckle (aggregate, dust) kept at this share of its contrast
ap.add_argument("--dark", type=float, default=0.9)   # dark detail (cracks, joints, crevices) kept at this share
a = ap.parse_args()

img = cv2.imread(a.src, cv2.IMREAD_COLOR)
if img is None: sys.exit(f"cannot read {a.src}")
H, W = img.shape[:2]
k = max(H, W) / 2048  # filter sizes are tuned at 2048 px
m = int(64 * k)
pad = np.pad(img, ((m, m), (m, m), (0, 0)), mode="wrap")
sm = pad
for _ in range(2):  # grain out, edges kept
    sm = cv2.edgePreservingFilter(sm, flags=cv2.RECURS_FILTER, sigma_s=30 * k * a.smooth, sigma_r=0.25)
sm = sm[m:m + H, m:m + W].astype(np.float32) / 255

# colour work in float, BGR order from OpenCV. Detail split around a broad local mean: bright specks flattened
# (they read as photo grain), dark cracks / crevices mostly kept (CORE §6: things sit on the ground).
lum = sm @ np.array([0.0722, 0.7152, 0.2126], np.float32)
big = cv2.GaussianBlur(np.pad(lum, m, mode="wrap"), (0, 0), 24 * k)[m:m + H, m:m + W]
dev = lum - big
lum2 = big + np.where(dev > 0, dev * a.light, dev * a.dark)
sm = sm * (lum2 / np.maximum(lum, 1e-4))[..., None]
lum = lum2
Lm = max(float(lum.mean()), 1e-4)
if a.base:
    h = a.base.lstrip("#"); base = np.array([int(h[4:6], 16), int(h[2:4], 16), int(h[0:2], 16)], np.float32) / 255
    bl = float(base @ np.array([0.0722, 0.7152, 0.2126], np.float32))
    painted = base[None, None, :] * (lum / Lm)[..., None]
    photo = sm * (bl / Lm)
    out = (1 - a.hue) * painted + a.hue * photo
else:
    out = sm
hsv = cv2.cvtColor(np.clip(out, 0, 1), cv2.COLOR_BGR2HSV)
hsv[..., 1] = np.clip(hsv[..., 1] * a.sat, 0, 1)
out = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
cv2.imwrite(a.dst, (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))

# report: fine-grain energy (3 px high-pass) before / after; the refs' surfaces are far below raw photos
def grain(x):
    g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    return float(np.abs(g - cv2.GaussianBlur(g, (0, 0), 1.5 * k)).mean())
print(f"{a.dst}: grain {grain(img):.4f} -> {grain(cv2.imread(a.dst)):.4f}")

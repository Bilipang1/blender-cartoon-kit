"""Step 4: how much the people stand out, measured on a wide grab with its people mask (chars_show.py):
value gap people vs the ring of place round them, colour distance (RGB) people vs ring, people saturation."""
import sys, numpy as np
from PIL import Image, ImageFilter
def m(wide, mask):
    a = np.asarray(Image.open(wide).convert("RGB"), np.float32) / 255
    mk = Image.open(mask).convert("L"); M = np.asarray(mk, np.float32) / 255 > 0.5
    ring = (np.asarray(mk.filter(ImageFilter.MaxFilter(41)), np.float32) / 255 > 0.5) & ~M
    L = a @ np.array([0.2126, 0.7152, 0.0722], np.float32); s = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1e-4)
    return dict(value_gap=round(float(abs(L[M].mean() - L[ring].mean())), 3), colour_dist=round(float(np.linalg.norm(a[M].mean(0) - a[ring].mean(0))), 3),
                people_L=round(float(L[M].mean()), 3), ring_L=round(float(L[ring].mean()), 3), people_sat=round(float(s[M].mean()), 3))
if __name__ == "__main__":
    for o in sys.argv[1:]: print(o, m(f"ours/{o}_clear_wide.png", f"ours/{o}_clear_mask.png"))

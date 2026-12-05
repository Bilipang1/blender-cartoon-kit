"""Measure a turn_sweep.py folder: per screen column band (one person each), the mean change from degree to degree;
a step over POP x the median is a pop. python turn_sweep_measure.py <folder> <n people> [top fraction of frame] [x0,x1 px: the span the people stand in]"""
import sys
import numpy as np
from PIL import Image
POP = 1.6      # x its NEIGHBOURS' median (3 steps each side): a pop is one step far over the steps round it; a fast but
               # smooth part of the turn (the arm through side-on) raises its neighbours too. The old 90-deg flip: 2.5 x.
folder, n = sys.argv[1], int(sys.argv[2]); top = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
fr = [np.asarray(Image.open(f"{folder}/t{d:03d}.png").convert("RGB")).astype(np.float32) for d in range(361)]
H, W, _ = fr[0].shape; bad = 0
X0, X1 = map(int, sys.argv[4].split(",")) if len(sys.argv) > 4 else (0, W)      # turn_all: 6 people stand in 110-850 of 960
for k in range(n):
    x0, x1 = X0 + (X1 - X0) * k // n, X0 + (X1 - X0) * (k + 1) // n
    d = np.array([np.abs(fr[i + 1][: int(H * top), x0:x1] - fr[i][: int(H * top), x0:x1]).mean() for i in range(360)])
    med = float(np.median(d))
    loc = np.array([d[i] / max(1e-6, float(np.median(np.r_[d[max(0, i - 3):i], d[i + 1:i + 4]]))) for i in range(360)])
    pops = [(int(i), round(float(loc[i]), 2)) for i in np.argsort(loc)[::-1][:5]]
    worst = pops[0][1]; bad += worst > POP
    print(f"person {k}: median {med:.2f}, worst steps (deg, x neighbours) {pops}  {'POP' if worst > POP else 'smooth'}")
print("SWEEP", "FAIL" if bad else "PASS")

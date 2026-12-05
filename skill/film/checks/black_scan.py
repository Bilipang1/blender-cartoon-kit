"""GPU-ink glitch finder (cannon 2026-11-28): with persistent data ON the ink pass sometimes painted a whole object PURE
black (0,0,0) for 1-2 frames. A normal render never has big exact-black clumps. Scans raw PNG frame folders.
    python black_scan.py <frames_dir> [<frames_dir> ...]     -> the frames to render again (with persistent data off)"""
import cv2, numpy as np, sys, os
for d in sys.argv[1:]:
    hits = []
    for f in sorted(x for x in os.listdir(d) if x.endswith(".png")):
        a = cv2.imread(os.path.join(d, f), cv2.IMREAD_REDUCED_COLOR_2)
        m = cv2.morphologyEx((a.max(2) <= 2).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        if m.mean() * 100 > 0.05: hits.append((f, round(m.mean() * 100, 2)))
    print(d, len(hits), hits)

# Collect every shot's rendered frames (newest source first), run finish.py on each, encode out/final/sNN.mp4 at 30 fps.
# Then: python skill/film/join.py cannon --final --nocaps  -> out/FINAL_nocaps.mp4
#   python compile.py [sNN ...]   (default: all 21; refuses a shot with a missing frame)
import os, sys, subprocess, cv2
from concurrent.futures import ThreadPoolExecutor
C = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "films", "cannon")
R = os.path.join(C, "out", "farm", "renders"); sys.path.insert(0, C); from finish import finish
LAST = {1: 101, 2: 84, 3: 94, 4: 83, 5: 85, 6: 45, 7: 62, 8: 59, 9: 104, 10: 68, 11: 103, 12: 108, 13: 73, 14: 104,
        15: 93, 16: 82, 17: 51, 18: 50, 19: 63, 20: 111, 21: 212}
CHANGED = {14, 15, 16, 18, 19, 20}      # r21p fixes + see-through ink fix: only the new renders count
def sources(n):
    s = f"s{n:02d}"
    if n in (1, 2): return [f"look/{s}"]      # contrast pass (user 2026-11-28): whole shots re-rendered
    if n in CHANGED: return [f"fix/{s}", f"r21p/{s}"]      # fix/ = frames re-rendered with the fixed focus curve
    return [f"fix/{s}", f"local/{s}", f"farm3/{s}", f"acct2_rest/{s}", "acct2_s08" if n == 8 else "", f"all/{s}", s]
def frame(n, f):
    for d in sources(n):
        p = os.path.join(R, d, f"frame_{f:06d}.png")
        if d and os.path.exists(p): return p
for n in [int(a[1:]) for a in sys.argv[1:]] or list(LAST):
    got = [frame(n, f) for f in range(LAST[n] + 1)]
    miss = [f for f, p in enumerate(got) if not p]
    if miss: print(f"s{n:02d} MISSING {len(miss)} frames: {miss[:10]}"); continue
    tmp = os.path.join(C, "out", "final", f"_s{n:02d}"); os.makedirs(tmp, exist_ok=True)
    def one(fp): cv2.imwrite(os.path.join(tmp, f"{fp[0]:06d}.png"), finish(cv2.imread(fp[1])))
    with ThreadPoolExecutor(6) as ex: list(ex.map(one, enumerate(got)))
    out = os.path.join(C, "out", "final", f"s{n:02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "%06d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "16", out], check=True)
    print(f"s{n:02d} OK {len(got)} frames", flush=True)

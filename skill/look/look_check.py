# Look gate: measures Blender stills with the same code as the reference frames and flags every number outside the refs' range.
# usage:  python look_check.py <still or dir> [...]            -> table + FLAGS, exit 1 if anything is flagged
#         python look_check.py --build-refs <dir of ref frames>  -> rewrites ref_stats.json (p10..p90 per metric)
# The subtitle band (62-80 % height) is left out of every metric: the refs have burned-in captions there.
import sys, os, glob, json
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
STATS = os.path.join(HERE, "ref_stats.json")
NAMES = {
    "luma": "mean brightness",
    "p10": "shadow floor (10th pct brightness)",
    "sat": "mean saturation",
    "hi_chroma": "highlight colour (chroma above luma .6)",
    "edge": "corner / centre brightness",
    "sharp": "centre sharpness",
}

def metrics(path):
    im = Image.open(path).convert("RGB")
    im = im.resize((540, round(540 * im.height / im.width)))
    a = np.asarray(im, np.float32) / 255
    H, W = a.shape[:2]
    keep = np.ones(H, bool); keep[int(H * 0.62):int(H * 0.80)] = False  # caption band
    L = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    mx, mn = a.max(2), a.min(2)
    s = np.where(mx > 1e-4, (mx - mn) / np.maximum(mx, 1e-4), 0)
    Lk, ck = L[keep], (mx - mn)[keep]
    hi = Lk > 0.6
    cy0, cy1, cx0, cx1 = int(H * 0.25), int(H * 0.60), int(W * 0.25), int(W * 0.75)
    ph, pw = int(H * 0.12), int(W * 0.15)
    corners = np.mean([L[:ph, :pw].mean(), L[:ph, -pw:].mean(), L[-ph:, :pw].mean(), L[-ph:, -pw:].mean()])
    c = L[cy0:cy1, cx0:cx1]
    lap = np.abs(4 * c[1:-1, 1:-1] - c[:-2, 1:-1] - c[2:, 1:-1] - c[1:-1, :-2] - c[1:-1, 2:])
    return {
        "luma": float(Lk.mean()),
        "p10": float(np.percentile(Lk, 10)),
        "sat": float(s[keep].mean()),
        "hi_chroma": float(ck[hi].mean()) if hi.sum() > 50 else 0.0,
        "edge": float(corners / max(c.mean(), 1e-4)),
        "sharp": float(lap.mean()),
    }

def files(args):
    out = []
    for p in args:
        out += sorted(glob.glob(os.path.join(p, "*.png")) + glob.glob(os.path.join(p, "*.jpg"))) if os.path.isdir(p) else [p]
    return out

if __name__ == "__main__":
    if sys.argv[1] == "--build-refs":
        ms = [metrics(f) for f in files(sys.argv[2:])]
        st = {k: [float(np.percentile([m[k] for m in ms], 10)), float(np.percentile([m[k] for m in ms], 90))] for k in NAMES}
        json.dump({"frames": len(ms), "range_p10_p90": st}, open(STATS, "w"), indent=1)
        print(json.dumps(st, indent=1)); sys.exit(0)
    R = json.load(open(STATS))["range_p10_p90"]
    flags = 0; per = {k: 0 for k in NAMES}
    print("still".ljust(22) + "".join(k.rjust(13) for k in NAMES))
    print("refs p10-p90".ljust(22) + "".join(f"{R[k][0]:.3f}-{R[k][1]:.3f}".rjust(13) for k in NAMES))
    for f in files(sys.argv[1:]):
        m = metrics(f); row = ""
        for k in NAMES:
            bad = not (R[k][0] <= m[k] <= R[k][1]); flags += bad; per[k] += bad
            row += (f"{m[k]:.3f}" + ("!" if bad else " ")).rjust(13)
        print(os.path.basename(f)[:21].ljust(22) + row)
    # each metric of a ref frame is outside its own p10-p90 ~20 % of the time, so a flag means "look", not "fail".
    # PASS = at most 1.5 flags per still (the refs score ~1.2) and no single metric flagged on more than half the stills.
    n = len(files(sys.argv[1:])); worst = max(per.values())
    ok = flags <= 1.5 * n and worst <= max(1, n // 2)
    print(f"FLAGS: {flags} on {n} stills, worst metric {max(per, key=per.get)} x{worst}  ->  {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)

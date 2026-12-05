# Subject check (blender-cartoon-look §7): the hero prop / subject measured against the SAME subject in the ref frame.
# look_check.py measures whole frames, so it can't see the subject (sniper r8/r9: the round changed a lot, the frame
# numbers didn't move). Mark the subject once per short in a spec, then run on every still:
#   python subject_check.py <spec.json> <our still.png> [sheet.jpg]      -> table + PASS/FAIL (exit 1) + 4x sheet
# spec.json (one entry per subject; boxes in each image's own pixels, x0,y0,x1,y1, tight around the subject; rows =
# horizontal slices by fraction of the box height, e.g. a round's tip / shoulder / case):
#   [{"name": "round", "ref": "ref_t0.png", "ref_box": [495,460,588,990], "ours_box": [460,515,555,1058],
#     "rows": [["tip", 0, 0.33], ["shoulder", 0.33, 0.5], ["case", 0.5, 0.95]], "core": 0.6}]
# HOUSE MODE (no ref from the user, e.g. a new video): the user's APPROVED props are the reference, stored per material
# in house/house.json (numbers + feature list + recipe) with a crop in house/<material>.png:
#   python subject_check.py house <material> <still> x0,y0,x1,y1 [f0,f1] [sheet.jpg]   -> new prop vs the house numbers
#   python subject_check.py house-add <material> <approved still> x0,y0,x1,y1 f0,f1 "<recipe>" "<feature; feature; ...>"
#   python subject_check.py house-list
# Per row, on the central `core` width (keeps background out of thin subjects): colour of the mid-luma pixels
# (hue / saturation / value), contrast (luma p90-p10: the bands) and crispness (|Laplacian|, both at the same scale).
import sys, os, json, colorsys
import numpy as np
from PIL import Image, ImageDraw

TOL = {"hue": 10.0, "sat": 0.12, "val": 0.10}     # absolute differences allowed
RATIO = {"contrast": (0.7, 1.45), "crisp": (0.6, 1.8)}  # ours / ref allowed
H_STD = 900                                        # both crops scaled to this height before measuring

def crop(path, box):
    im = Image.open(path).convert("RGB").crop(tuple(box))
    return im.resize((max(1, round(im.width * H_STD / im.height)), H_STD), Image.LANCZOS)

def row_stats(im, f0, f1, core):
    a = np.asarray(im, np.float32) / 255; h, w = a.shape[:2]
    c0, c1 = int(w * (1 - core) / 2), int(w * (1 + core) / 2)
    r = a[int(h * f0):int(h * f1), c0:c1]
    L = r @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    lo, hi = np.percentile(L, 20), np.percentile(L, 90)
    m = r[(L >= lo) & (L <= hi)].mean(0); hh, s, v = colorsys.rgb_to_hsv(*m)
    lap = np.abs(4 * L[1:-1, 1:-1] - L[:-2, 1:-1] - L[2:, 1:-1] - L[1:-1, :-2] - L[1:-1, 2:])
    return {"hex": "#%02x%02x%02x" % tuple((m * 255).astype(int)), "hue": float(hh * 360), "sat": float(s), "val": float(v),
            "contrast": float(np.percentile(L, 90) - np.percentile(L, 10)), "crisp": float(lap.mean())}

def check(spec_path, ours, sheet=None):
    spec = json.load(open(spec_path)); base = os.path.dirname(os.path.abspath(spec_path)); flags = 0; tiles = []
    for s in spec:
        ref = crop(os.path.join(base, s["ref"]), s["ref_box"]); our = crop(ours, s["ours_box"]); core = s.get("core", 0.6)
        print("\n%s   (ref | ours)" % s["name"])
        print("%-10s %-24s %-24s %s" % ("row", "ref hex  hue  sat  val", "ours hex  hue  sat  val", "contrast / crisp (ours/ref)"))
        for name, f0, f1 in s["rows"]:
            R, O = row_stats(ref, f0, f1, core), row_stats(our, f0, f1, core); bad = []
            dh = min(abs(R["hue"] - O["hue"]), 360 - abs(R["hue"] - O["hue"]))
            if dh > TOL["hue"]: bad.append("hue %+.0f" % (O["hue"] - R["hue"]))
            for k in ("sat", "val"):
                if abs(O[k] - R[k]) > TOL[k]: bad.append("%s %+.2f" % (k, O[k] - R[k]))
            for k, (a, b) in RATIO.items():
                q = O[k] / max(R[k], 1e-6)
                if not a <= q <= b: bad.append("%s x%.2f" % (k, q))
            flags += len(bad)
            print("%-10s %s %3.0f %.2f %.2f   %s %3.0f %.2f %.2f   x%.2f / x%.2f   %s" % (
                name, R["hex"], R["hue"], R["sat"], R["val"], O["hex"], O["hue"], O["sat"], O["val"],
                O["contrast"] / max(R["contrast"], 1e-6), O["crisp"] / max(R["crisp"], 1e-6), ("FLAG " + ", ".join(bad)) if bad else "ok"))
        tiles.append((s["name"], ref, our, s["rows"]))
    if sheet:
        W = sum(r.width + o.width + 60 for _, r, o, _ in tiles); im = Image.new("RGB", (W, H_STD + 30), (18, 18, 24)); d = ImageDraw.Draw(im); x = 0
        for n, r, o, rows in tiles:
            for t, part in (("ref " + n, r), ("ours " + n, o)):
                im.paste(part, (x, 30)); d.text((x + 4, 8), t, fill=(230, 230, 230))
                for _, f0, _ in rows[1:]: d.line((x, 30 + int(H_STD * f0), x + part.width, 30 + int(H_STD * f0)), fill=(90, 200, 255))
                x += part.width + 20
            x += 20
        im.save(sheet, quality=92)
    print("\nsubject_check %s (%d flag%s)" % ("PASS" if not flags else "FAIL", flags, "" if flags == 1 else "s"))
    return flags

HOUSE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "house")
HJSON = os.path.join(HOUSE, "house.json")

def box_arg(t): return [int(v) for v in t.split(",")]

def compare(R, O):
    bad = []; dh = min(abs(R["hue"] - O["hue"]), 360 - abs(R["hue"] - O["hue"]))
    if dh > TOL["hue"]: bad.append("hue %+.0f" % (O["hue"] - R["hue"]))
    for k in ("sat", "val"):
        if abs(O[k] - R[k]) > TOL[k]: bad.append("%s %+.2f" % (k, O[k] - R[k]))
    for k, (a, b) in RATIO.items():
        q = O[k] / max(R[k], 1e-6)
        if not a <= q <= b: bad.append("%s x%.2f" % (k, q))
    return bad

def house_add(mat, still, box, frac, recipe, features):
    os.makedirs(HOUSE, exist_ok=True); db = json.load(open(HJSON)) if os.path.exists(HJSON) else {}
    f0, f1 = (float(v) for v in frac.split(",")); im = crop(still, box_arg(box))
    h = im.height; im.crop((0, int(h * f0), im.width, int(h * f1))).save(os.path.join(HOUSE, mat + ".png"))
    db[mat] = {"stats": row_stats(im, f0, f1, 0.6), "recipe": recipe, "features": [x.strip() for x in features.split(";") if x.strip()],
               "source": "%s box %s rows %s" % (os.path.abspath(still), box, frac)}
    txt = json.dumps(db, indent=1); open(HJSON, "w").write(txt); print("house: saved", mat, db[mat]["stats"]["hex"])

def house_check(mat, still, box, frac="0.05,0.95", sheet=None):
    db = json.load(open(HJSON)); e = db.get(mat)
    if not e: sys.exit("no house entry '%s' (have: %s)" % (mat, ", ".join(db)))
    f0, f1 = (float(v) for v in frac.split(",")); im = crop(still, box_arg(box)); R, O = e["stats"], row_stats(im, f0, f1, 0.6); bad = compare(R, O)
    print("house %s: %s   (house | ours)\n  %s %3.0f %.2f %.2f   %s %3.0f %.2f %.2f   x%.2f / x%.2f   %s" % (
        mat, e["recipe"], R["hex"], R["hue"], R["sat"], R["val"], O["hex"], O["hue"], O["sat"], O["val"],
        O["contrast"] / max(R["contrast"], 1e-6), O["crisp"] / max(R["crisp"], 1e-6), ("FLAG " + ", ".join(bad)) if bad else "ok"))
    print("  feature list to tick off:", "; ".join(e["features"]))
    if sheet:
        hi = Image.open(os.path.join(HOUSE, mat + ".png")); ours = im.crop((0, int(im.height * f0), im.width, int(im.height * f1)))
        hi = hi.resize((round(hi.width * 700 / hi.height), 700)); ours = ours.resize((round(ours.width * 700 / ours.height), 700))
        o = Image.new("RGB", (hi.width + ours.width + 20, 730), (18, 18, 24)); d = ImageDraw.Draw(o)
        o.paste(hi, (0, 30)); o.paste(ours, (hi.width + 20, 30)); d.text((4, 8), "house " + mat, fill=(230, 230, 230)); d.text((hi.width + 24, 8), "ours", fill=(230, 230, 230)); o.save(sheet, quality=92)
    print("subject_check (house) %s" % ("PASS" if not bad else "FAIL"))
    return len(bad)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["house-list"]:
        db = json.load(open(HJSON)) if os.path.exists(HJSON) else {}
        for k, e in db.items(): print("%-10s %s  %s" % (k, e["stats"]["hex"], e["recipe"]))
        sys.exit(0)
    if a[:1] == ["house-add"] and len(a) == 7: house_add(*a[1:]); sys.exit(0)
    if a[:1] == ["house"] and len(a) >= 4:
        rest = a[4:]; frac = next((x for x in rest if "," in x), "0.05,0.95"); sheet = next((x for x in rest if x.endswith((".jpg", ".png"))), None)
        sys.exit(1 if house_check(a[1], a[2], a[3], frac, sheet) else 0)
    if len(a) < 2: sys.exit("usage: python subject_check.py <spec.json> <our still> [sheet.jpg]  |  house ... | house-add ... | house-list")
    sys.exit(1 if check(*a[:3]) else 0)

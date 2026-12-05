"""Step 3 sheet: per preset our viewport still beside 2 of its ref frames, with the measured numbers (ref_targets.m).
python sheet.py [out.jpg] [extra.png ...]  (extras = more of our stills in one last row, e.g. the 4 fixed step-2 objects)"""
import os, sys, json
from PIL import Image, ImageDraw
import ref_targets as RT
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(os.path.join(HERE, "REF_TARGETS.json")))
KEYS = ("luma", "p10", "sat", "edge", "cell_spread", "shade_hue")
W, H = 300, 533
def tile(path, label):
    im = Image.open(path).convert("RGB").resize((W, H)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 18), fill="#000"); d.text((4, 3), label, fill="white"); return im
def main(out, extras):
    rows = []
    for name in ("clear", "broken", "overcast", "golden", "evening", "night"):
        ours = os.path.join(HERE, "ours", name + ".png")
        if not os.path.exists(ours): continue
        refs = T[name]["frames"][:2]; mo = RT.m(ours)
        txt = "ours " + " ".join(f"{k}={mo[k]}" for k in KEYS) + "\nrefs " + " ".join(f"{k}={T[name][k]}" for k in KEYS)
        rows.append(([tile(ours, "OURS " + name)] + [tile(os.path.join(RT.REF, r + ".jpg"), "ref " + r) for r in refs], txt))
    if extras: rows.append(([tile(e, os.path.basename(os.path.dirname(os.path.dirname(e))) + " " + os.path.basename(e)) for e in extras[:6]], "step-2 offs fixed"))
    pre, ext = [r for r in rows if r[1] != "step-2 offs fixed"], [r for r in rows if r[1] == "step-2 offs fixed"]
    half = (len(pre) + 1) // 2; bw = 3 * W + 20; RH = H + 40
    sheet = Image.new("RGB", (max(bw * 2, 5 * W), half * RH + len(ext) * RH), "#141414"); d = ImageDraw.Draw(sheet)
    for i, (ims, txt) in enumerate(pre):
        x0, y0 = (i // half) * bw, (i % half) * RH
        for j, im in enumerate(ims): sheet.paste(im, (x0 + j * W, y0))
        d.text((x0 + 4, y0 + H + 2), txt, fill="#dddddd")
    for k, (ims, txt) in enumerate(ext):
        for j, im in enumerate(ims): sheet.paste(im, (j * W, half * RH + k * RH))
        d.text((4, half * RH + k * RH + H + 2), txt, fill="#dddddd")
    sheet.save(out, quality=88); print("SHEET", out, sheet.size)
if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "STEP3_presets.jpg"), sys.argv[2:])

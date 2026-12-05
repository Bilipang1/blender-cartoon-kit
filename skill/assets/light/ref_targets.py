"""Step 3: the ref frames per light preset and what they measure (look_check's metrics + the hue of the shade and of
the lit parts). python ref_targets.py -> REF_TARGETS.json + a table. Our preset stills are measured with the same m()."""
import sys, os, json, glob, numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")); import look_check as LC
HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, "..", "..", "board", "frames", "2_light_colour")
GROUPS = dict(      # picked by eye from the 66 frames (outdoor only)
    clear=["cart_003.0", "roller_047.7", "spear_019.6"],
    broken=["roller_062.2", "cart_003.0", "spear_019.6"],
    overcast=["train_021.5", "train_029.3", "train_036.5", "sniper_004.7"],
    golden=["draw_027.1", "rails_052.1", "cart_037.7", "cart_027.7"],
    evening=["cannon_035.8", "jar_031.0", "horse_053.7", "bell_054.4", "drivers_020.4"],
    night=["spear_027.0", "roller_017.1", "sniper_037.7", "jar_044.6", "samurai_003.0"])
def hue_of(a, sel):
    if sel.sum() < 50: return None
    r, g, b = [a[..., i][sel].mean() for i in range(3)]; mx, mn = max(r, g, b), min(r, g, b)
    if mx - mn < 1e-3: return 0
    h = (g - b) / (mx - mn) % 6 if mx == r else (b - r) / (mx - mn) + 2 if mx == g else (r - g) / (mx - mn) + 4
    return round(h * 60)
def m(path):
    d = LC.metrics(path); a = np.asarray(Image.open(path).convert("RGB").resize((270, 480)), np.float32) / 255
    L = a @ np.array([0.2126, 0.7152, 0.0722], np.float32); keep = np.ones_like(L, bool); keep[int(480 * .62):int(480 * .8)] = False
    s = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1e-4)
    d["shade_hue"] = hue_of(a, keep & (L < np.percentile(L[keep], 25)) & (s > 0.12))
    d["lit_hue"] = hue_of(a, keep & (L > np.percentile(L[keep], 75)) & (s > 0.12))
    cells = [L[i * 120:(i + 1) * 120, j * 90:(j + 1) * 90].mean() for i in range(4) for j in range(3)]
    d["cell_spread"] = float(np.std(cells))
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}
if __name__ == "__main__":
    out = {}
    for g, names in GROUPS.items():
        rows = [m(os.path.join(REF, n + ".jpg")) for n in names]
        out[g] = {k: round(float(np.mean([r[k] for r in rows if r[k] is not None])), 3) for k in rows[0]}
        out[g]["frames"] = names; print(g.ljust(9), {k: v for k, v in out[g].items() if k != "frames"})
    json.dump(out, open(os.path.join(HERE, "REF_TARGETS.json"), "w"), indent=1)

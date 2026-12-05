"""Step 3b sheet: the 20 skies (5 x 4) on the test corner, each labelled with its light preset, detail/plain and the
measured numbers; a last row = one ref frame per light group to judge against. python sky_sheet.py [out.jpg]"""
import os, sys, json
from PIL import Image, ImageDraw
import types
if "bpy" not in sys.modules:      # outside Blender: only the SKIES table is read
    sys.modules["bpy"] = types.ModuleType("bpy"); mu = types.ModuleType("mathutils")
    class _V(tuple):
        def __new__(c, v): return tuple.__new__(c, v)
        def normalized(self): return self
    mu.Vector = _V; mu.Matrix = object; sys.modules["mathutils"] = mu
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import ref_targets as RT, skies as SK
HERE = os.path.dirname(os.path.abspath(__file__)); T = json.load(open(os.path.join(HERE, "REF_TARGETS.json")))
W, H, CAP = 300, 533, 30
def main(out):
    names = list(SK.SKIES); cols = 5; rows = (len(names) + cols - 1) // cols + 1
    sheet = Image.new("RGB", (cols * W + 30, rows * (H + CAP)), "#141414"); d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        p = os.path.join(HERE, "skies", n + ".png")
        if not os.path.exists(p): continue
        s = SK.SKIES[n]; m = RT.m(p); x, y = (i % cols) * W, (i // cols) * (H + CAP)
        sheet.paste(Image.open(p).convert("RGB").resize((W, H)), (x, y))
        d.rectangle((x, y, x + W, y + 16), fill="#000"); d.text((x + 4, y + 2), f"{i + 1}. {n}  ({s['light']}, {'detail' if s.get('detail') else 'plain'})", fill="white")
        d.text((x + 4, y + H + 2), f"luma {m['luma']} p10 {m['p10']} sat {m['sat']}\nedge {m['edge']} sharp {m['sharp']}", fill="#cccccc")
    y = (rows - 1) * (H + CAP)
    for j, g in enumerate(("clear", "broken", "overcast", "golden", "evening")):
        r = T[g]["frames"][0]; sheet.paste(Image.open(os.path.join(RT.REF, r + ".jpg")).convert("RGB").resize((W, H)), (j * W, y))
        d.rectangle((j * W, y, j * W + W, y + 16), fill="#000"); d.text((j * W + 4, y + 2), f"REF {g}: {r}", fill="#ffd060")
    sheet.save(out, quality=86); print("SHEET", out, sheet.size)
if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "STEP3b_skies.jpg"))

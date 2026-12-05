"""Step 2 final sheet: every pack object, its close + in-use previews side by side, labelled. python step2_sheet.py"""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OBJ = os.path.dirname(HERE)
ORDER = ["sandbag", "trench", "duckboard", "crate", "barbed_wire", "fence", "drum", "signboard", "petrol_tin", "dugout",
         "bucket", "shell", "vickers", "rifle", "helmet", "lantern", "telephone", "tent", "table", "bunk", "fieldgun",
         "stretcher", "rocks", "stump", "haystack", "cart", "well"]
PICK = {"sandbag": ("close", "wall"), "trench": ("close", "inside"), "lantern": ("lit", "in_use")}
H, PER_ROW = 300, 6
TW = round(H * 1080 / 1920)


def views(name):
    d = os.path.join(OBJ, name, "ours")
    if not os.path.isdir(d): return []
    have = sorted(f[:-4] for f in os.listdir(d) if f.endswith(".png"))
    want = [v for v in PICK.get(name, ("close", "in_use")) if v in have]
    want += [v for v in have if v not in want]
    return [os.path.join(d, v + ".png") for v in want[:2]]


cells = [(n, views(n)) for n in ORDER]
cells = [c for c in cells if c[1]]
rows = (len(cells) + PER_ROW - 1) // PER_ROW
W = PER_ROW * (2 * TW + 18) + 10
sheet = Image.new("RGB", (W, rows * (H + 34) + 10), (24, 22, 20)); d = ImageDraw.Draw(sheet)
f = ImageFont.truetype("arial.ttf", 18)
for i, (n, vs) in enumerate(cells):
    x = 10 + (i % PER_ROW) * (2 * TW + 18); y = 30 + (i // PER_ROW) * (H + 34)
    d.text((x, y - 24), f"{i + 1}. {n}", fill=(240, 230, 210), font=f)
    for k, p in enumerate(vs):
        sheet.paste(Image.open(p).convert("RGB").resize((TW, H)), (x + k * TW, y))
sheet.save(os.path.join(HERE, "STEP2_all.jpg"), quality=86)
print(len(cells), "objects", sheet.size, "missing:", [n for n in ORDER if not views(n)])

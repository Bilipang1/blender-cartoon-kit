"""STEP 4b sheet: ours20/<row>_<angle>.png (people20_show.py GRAB) -> one 360 sheet per row: a person per line, the 8
angles across.  python people20_sheet.py men [out.jpg]"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "ours20")
row = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, f"STEP4b_{row}.jpg")
spec = json.load(open(os.path.join(OUT, f"{row}.json")))
ims = {a: Image.open(os.path.join(OUT, f"{row}_{a}.png")).convert("RGB") for a in spec["angles"]}
W, H = next(iter(ims.values())).size
tw = int((spec["people"][0][2] - spec["people"][0][1]) * W); th = H; lab = 150
font = ImageFont.load_default(size=18)
sheet = Image.new("RGB", (lab + tw * len(spec["angles"]), 30 + th * len(spec["people"])), "#1a1a1a"); d = ImageDraw.Draw(sheet)
for j, a in enumerate(spec["angles"]): d.text((lab + j * tw + 6, 6), f"{a} deg", fill="#f0e0a0", font=font)
for i, (name, u0, u1) in enumerate(spec["people"]):
    y = 30 + i * th; d.text((6, y + th // 2), name.replace("p20_", ""), fill="#f0e0a0", font=font)
    for j, a in enumerate(spec["angles"]):
        sheet.paste(ims[a].crop((int(u0 * W), 0, int(u0 * W) + tw, H)), (lab + j * tw, y))
sheet.save(dst, quality=88); print("SHEET", dst, sheet.size)

import glob, os, sys
from PIL import Image, ImageDraw
NEW = ["dirtHD","mudHD","sandHD","gravelHD","rockHD","snowHD","meadowHD","brickHD","brickOldHD","sandbagHD","logsHD","barkHD","boardsHD","boardsHD_grey","crateHD","duckboardHD","rivetHD","rustHD","corrugHD","brassHD","canvasHD","leatherHD","strawHD","thatchHD","logEndHD"]
names = [os.path.basename(p)[:-4] for p in sorted(glob.glob("png/*.png"))]
order = [n for n in NEW if n in names] + [n for n in names if n not in NEW]
T, C = 240, 7; rows = (len(order) + C - 1) // C
s = Image.new("RGB", (C * T, rows * (T + 20)), (24, 24, 28)); d = ImageDraw.Draw(s)
for i, n in enumerate(order):
    im = Image.open(f"png/{n}.png").convert("RGB"); w, h = im.size; k = min(w, h); im = im.crop((0, 0, k, k)).resize((T, T), Image.LANCZOS)
    x, y = (i % C) * T, (i // C) * (T + 20); s.paste(im, (x, y + 20)); d.text((x + 4, y + 4), ("NEW " if n in NEW else "") + n, fill=(255, 220, 120) if n in NEW else (170, 200, 255))
s.save(sys.argv[1], quality=88); print(len(order))

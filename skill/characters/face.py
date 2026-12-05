"""zoomed face: ref | ours.  python face.py <ours.png> <height units> <centre z> <out.jpg>"""
import sys
from PIL import Image
ours, H, cz, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
a = Image.open('ref/horse_07.5_full.jpg').crop((420, 380, 850, 750))
b = Image.open(ours).convert('RGB'); ppu = b.height / H; cy = (cz + H / 2) / H * b.height; hw = 0.62 * ppu
b = b.crop((int(b.width / 2 - hw), int(cy - 0.53 * ppu), int(b.width / 2 + hw), int(cy + 0.53 * ppu)))
h = 640; a = a.resize((round(a.width * h / a.height), h)); b = b.resize((round(b.width * h / b.height), h))
im = Image.new('RGB', (a.width + b.width + 10, h), 'white'); im.paste(a, (0, 0)); im.paste(b, (a.width + 10, 0)); im.save(out, quality=92)

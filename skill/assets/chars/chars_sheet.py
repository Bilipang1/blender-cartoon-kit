"""Step 4 sheet: per option A/B/C a row: the trio wide, G's face close, the silhouette test (people black on white),
the stand-out numbers; last row = the Czech-hedgehog ref frames (how theirs stand out). python chars_sheet.py"""
import os
from PIL import Image, ImageDraw, ImageOps
import standout as SO
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 300, 533
NOTE = {"A": "A  kit only: rim, contact, puttees, webbing+pouches, boot mud; P stubble",
        "B": "B  + HERO COLOUR red scarf on G only (L's red tabs go khaki); blush G+L, P stubble+sweat",
        "C": "C  + DARK SERGE all three (value step), teal scarf on G, blush G, P stubble"}
def main(out=os.path.join(HERE, "STEP4_chars.jpg")):
    sheet = Image.new("RGB", (4 * W, 4 * (H + 34)), "#141414"); d = ImageDraw.Draw(sheet)
    for i, o in enumerate("ABC"):
        y = i * (H + 34); p = lambda k: os.path.join(HERE, "ours", f"{o}_clear_{k}.png")
        sil = ImageOps.invert(Image.open(p("mask")).convert("L")).convert("RGB")
        for j, im in enumerate((Image.open(p("wide")), Image.open(p("close")), sil)): sheet.paste(im.convert("RGB").resize((W, H)), (j * W, y))
        m = SO.m(p("wide"), p("mask"))
        d.text((3 * W + 8, y + 10), "\n".join(f"{k}: {v}" for k, v in m.items()), fill="#dddddd")
        d.text((4, y + H + 4), NOTE[o], fill="#ffd060")
    y = 3 * (H + 34)
    for j, t in enumerate(("12.5", "30", "50", "62")):
        sheet.paste(Image.open(os.path.join(HERE, "ref", f"czech_{t}.jpg")).convert("RGB").resize((W, H)), (j * W, y))
    d.text((4, y + H + 4), "REF (Czech hedgehog): dark uniforms on a sunlit road, white faces against the dark hull, one flag accent, lit rims", fill="#ffd060")
    sheet.save(out, quality=88); print("SHEET", out, sheet.size)
if __name__ == "__main__": main()

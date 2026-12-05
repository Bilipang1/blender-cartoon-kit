"""The references' HANDS, measured (user 2026-11-22: "hands do not pass").
    python hand_refs.py            prints, for each reference frame: the hand knob's radius, the arm line's width (both in
                                   % of that character's head width) and their colour; saves ref/hands/<n>.jpg (close-ups)
    python hand_refs.py sheet      reference close-ups | ours -> out/HANDS_vs_REF.jpg  (ours = out/hand_tiles/*.png, made by cast.py)
A row of REFS: (a word of the video's name, the frame, a point on the hand, a point on that character's head).
"""
import os, sys
import cv2, numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "board"))
from acting_measure import video, head_fill

REFS = [("tickets", 760, (533, 1078), (300, 560)), ("horse", 225, (327, 1022), (677, 470)), ("railroads", 490, (631, 980), (470, 780))]


def measure(i):
    word, f, pt, headpt = REFS[i]
    cap = cv2.VideoCapture(video(word)); cap.set(cv2.CAP_PROP_POS_FRAMES, f); ok, im = cap.read()
    m = head_fill(im, headpt, tol=30); W = 0
    if m is not None: xs = np.nonzero(m)[1]; W = xs.max() - xs.min() + 1
    dark = im.astype(int).sum(2) < 200; lab, n = ndimage.label(dark); best = 0
    for r in range(0, 48, 4):                               # the dark shape nearest the point = the arm and its hand
        for a in range(0, 360, 45):
            x, y = int(pt[0] + r * np.cos(np.radians(a))), int(pt[1] + r * np.sin(np.radians(a)))
            if 0 <= y < dark.shape[0] and 0 <= x < dark.shape[1] and dark[y, x]: best = lab[y, x]; break
        if best: break
    y0, x0 = max(0, pt[1] - 110), max(0, pt[0] - 110); box = (slice(y0, pt[1] + 110), slice(x0, pt[0] + 110))
    os.makedirs(os.path.join(HERE, "ref", "hands"), exist_ok=True)
    cv2.imwrite(os.path.join(HERE, "ref", "hands", f"{i}.jpg"), cv2.resize(im[box], (330, 330), interpolation=cv2.INTER_CUBIC))
    if not best or not W: print(f"{word} f{f}: not found"); return
    c = (lab == best)[box]; dt = ndimage.distance_transform_edt(c)
    ridge = dt[(dt == ndimage.maximum_filter(dt, 5)) & (dt > 2)]; col = np.median(im[box][c], axis=0)
    print(f"{word} f{f}: head {W} px wide. Hand radius {100 * dt.max() / W:.1f} % of the head, arm line {200 * np.median(ridge) / W:.1f} % wide, "
          + "colour #%02x%02x%02x" % (int(col[2]), int(col[1]), int(col[0])))


def sheet():
    from PIL import Image, ImageDraw
    refs = [Image.open(os.path.join(HERE, "ref", "hands", f"{i}.jpg")).convert("RGB") for i in range(len(REFS))]
    d0 = os.path.join(HERE, "out", "hand_tiles"); ours = [Image.open(os.path.join(d0, f)).convert("RGB").resize((330, 330)) for f in sorted(os.listdir(d0))]
    n = max(len(refs), len(ours)); out = Image.new("RGB", (n * 336 + 6, 2 * 336 + 66), "white"); d = ImageDraw.Draw(out)
    d.text((8, 6), "HANDS  top row: the references (a small dark knob the colour of the arm, no skin, no fingers at rest)   bottom row: ours", fill="black", font_size=20)
    for i, im in enumerate(refs): out.paste(im, (6 + i * 336, 34)); d.text((10 + i * 336, 38), f"{REFS[i][0]} f{REFS[i][1]}", fill="yellow", font_size=16)
    for i, im in enumerate(ours): out.paste(im, (6 + i * 336, 34 + 336 + 26))
    p = os.path.join(HERE, "out", "HANDS_vs_REF.jpg"); out.save(p, quality=92); print("saved", p)


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]: sheet()
    else:
        for i in range(len(REFS)): measure(i)

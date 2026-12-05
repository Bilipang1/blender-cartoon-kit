"""OURS BESIDE THE REFERENCE FRAME, one pair per reference person, both scaled so the heads are the same width.
    python ref_sheet.py      -> out/REFPEOPLE_vs_REF.jpg     (run after `cast.py -- build people.py`: it reads out/CAST.jpg)
A row of REFS: person -> (a word of the video's name, the frame, a point on that head's white fill).
"""
import os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "..", "board"))
from acting_measure import video, head_fill

REFS = {"ref_boss": ("railroads", 495, (540, 830)), "ref_mirror": ("horse", 225, (633, 560)), "ref_tickets": ("tickets", 450, (519, 997))}
HEAD = 238      # the head's width on the sheet, px (ours is drawn 250 px a head width, the head 0.954 wide)

row = cv2.imread(os.path.join(HERE, "out", "CAST.jpg"))[46:1196]      # the row of people on the cast sheet, without its title and names
cols = np.nonzero((np.abs(row.astype(int) - row[2, 2].astype(int)).sum(2) > 60).any(0))[0]      # columns with a person in them (not the sheet's flat background)
gaps = sorted(np.argsort(np.diff(cols))[-(len(REFS) - 1):]); cuts = [0] + [(cols[g] + cols[g + 1]) // 2 for g in gaps] + [row.shape[1]]      # cut in the widest empty gaps
tiles = [row[:, a:b] for a, b in zip(cuts, cuts[1:])]; pairs = []
for (name, (word, f, pt)), ours in zip(REFS.items(), tiles):
    cap = cv2.VideoCapture(video(word)); cap.set(cv2.CAP_PROP_POS_FRAMES, f); ok, im = cap.read(); m = head_fill(im, pt)
    if m is None: sys.exit(f"{name}: no head at {pt} in {word} f{f}")
    ys, xs = np.nonzero(m); w = xs.max() - xs.min() + 1; cx = (xs.max() + xs.min()) // 2; k = HEAD / w
    x0, x1, y0, y1 = int(cx - 1.5 * w), int(cx + 1.5 * w), int(ys.min() - 0.55 * w), int(ys.min() + 4.0 * w)
    pad = cv2.copyMakeBorder(im, 2000, 2000, 2000, 2000, cv2.BORDER_CONSTANT, value=(255, 255, 255))[y0 + 2000:y1 + 2000, x0 + 2000:x1 + 2000]
    ref = cv2.resize(pad, (int(pad.shape[1] * k), int(pad.shape[0] * k)), interpolation=cv2.INTER_AREA)
    fg = np.abs(ours.astype(int) - row[2, 2].astype(int)).sum(2) > 60; oy = np.nonzero(fg.any(1))[0]; ox = np.nonzero(fg.any(0))[0]      # ours, cut to the drawing, the top of the hat level with the reference's crop
    o = ours[max(0, oy.min() - 20):oy.max() + 20, max(0, ox.min() - 20):ox.max() + 20]
    h = max(ref.shape[0], o.shape[0]) + 40
    canvas = np.full((h, ref.shape[1] + o.shape[1] + 30, 3), 255, np.uint8); canvas[40:40 + ref.shape[0], :ref.shape[1]] = ref; canvas[40:40 + o.shape[0], ref.shape[1] + 30:] = o
    cv2.putText(canvas, f"{name}: reference ({word} f{f}, head {w} px)  |  ours", (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2, cv2.LINE_AA)
    pairs.append(canvas)
H = max(p.shape[0] for p in pairs)
out = np.hstack([cv2.copyMakeBorder(p, 0, H - p.shape[0], 0, 20, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for p in pairs])
os.makedirs(os.path.join(HERE, "out"), exist_ok=True); cv2.imwrite(os.path.join(HERE, "out", "REFPEOPLE_vs_REF.jpg"), out, [cv2.IMWRITE_JPEG_QUALITY, 90]); print("saved", out.shape)

"""The reference frame each face of the library was read from, cut out and MEASURED (tutorial step 4: "put its version
next to the reference frame and compare them side by side").

    python face_refs.py            cuts every face's head out of its reference frame -> ref/faces/<face>.jpg and prints
                                   what is on it, in % of the head's width (0,0 = middle of the head's white fill,
                                   x to screen right, z up): each dark shape's middle and its width x height
    python face_refs.py ours       the same measurement on OUR drawing of each face, to compare number by number
    python face_refs.py sheet      reference | ours, one pair per face -> out/FACES_vs_REF.jpg
                                   (ours = out/face_tiles/<face>.png, made by library.py)

A row of REFS: face -> (a word of the video's name, the frame, a point on that head). All from the fixed reference set.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if sys.argv[1:2] != ["label"]:      # `label` (the cast sheets) needs only Pillow; the rest measures reference videos
    import cv2, numpy as np
    from scipy import ndimage
    sys.path.append(os.path.join(HERE, "..", "board"))
    from acting_measure import video, head_fill

REFS = {
    "calm":     ("horse", 225, (677, 560)),
    "bored":    ("tickets", 450, (549, 984)),
    "smug":     ("horse", 315, (638, 800)),
    "laugh":    ("horse", 140, (250, 870)),
    "grin":     ("railroads", 1665, (539, 564)),
    "angry":    ("railroads", 495, (534, 791)),
    "rage":     ("railroads", 540, (559, 1048)),
    "clenched": ("tickets", 780, (680, 560)),
    "shock":    ("jar", 135, (405, 920)),
    "nervous":  ("horse", 1170, (600, 840)),
    "dazed":    ("second draw", 900, (494, 989)),
    "mocking":  ("second draw", 990, (351, 850)),
    "sad":      ("jar", 765, (440, 870)),
    "asleep":   ("samurai", 515, (450, 1080)),
}
TILE = 420


def find_head(im, pt):
    """the head's fill near a rough point: try the point, then rings round it, until a head-sized patch of one colour is hit"""
    h, w = im.shape[:2]; best = None
    for r in range(0, 200, 14):
        for a in range(0, 360, 45 if r else 360):
            x, y = int(pt[0] + r * np.cos(np.radians(a))), int(pt[1] + r * np.sin(np.radians(a)))
            if not (0 <= x < w and 0 <= y < h): continue
            m = head_fill(im, (x, y), tol=30)
            if m is None: continue
            ys, xs = np.nonzero(m); bw, bh = xs.max() - xs.min(), ys.max() - ys.min()
            if 120 < bw < 900 and 0.5 < bw / max(bh, 1) < 2.2 and m.sum() > 0.45 * bw * bh and (best is None or m.sum() > best.sum()): best = m      # the biggest such patch near the point is the head (a tooth or a mouth is smaller)
        if best is not None and r >= 56: break
    return best


def cut(face):
    word, f, pt = REFS[face]
    cap = cv2.VideoCapture(video(word)); cap.set(cv2.CAP_PROP_POS_FRAMES, f); ok, im = cap.read()
    m = find_head(im, pt)
    if m is None: print(f"{face:9s} no head found near {pt} in {word} f{f}"); return
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); W = x1 - x0 + 1
    cx, cy, side = (x0 + x1) / 2, (y0 + y1) / 2, int(1.5 * max(W, y1 - y0 + 1))
    bx, by = int(cx - side / 2), int(cy - side / 2)
    pad = cv2.copyMakeBorder(im, side, side, side, side, cv2.BORDER_REPLICATE)
    os.makedirs(os.path.join(HERE, "ref", "faces"), exist_ok=True)
    cv2.imwrite(os.path.join(HERE, "ref", "faces", face + ".jpg"), cv2.resize(pad[by + side:by + 2 * side, bx + side:bx + 2 * side], (TILE, TILE), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 93])
    full = ndimage.binary_fill_holes(m); lab, n = ndimage.label(full & ~m); parts = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if (lab[sl] == i).sum() > 0.0006 * W * W:
            parts.append((100 * ((sl[1].start + sl[1].stop) / 2 - cx) / W, 100 * (cy - (sl[0].start + sl[0].stop) / 2) / W, 100 * (sl[1].stop - sl[1].start) / W, 100 * (sl[0].stop - sl[0].start) / W))
    parts.sort(key=lambda p: -p[1])
    print(f"{face:9s} {word} f{f}  head fill {W} px wide, w/h {W / (y1 - y0 + 1):.2f}")
    for x, z, w, h in parts: print(f"            at ({x:+5.1f}, {z:+5.1f})  {w:4.1f} x {h:4.1f}")


def ours(face):
    """the same measurement on OUR drawing of the face (out/face_tiles/<face>.png), to hold beside the reference's numbers"""
    im = cv2.imread(os.path.join(HERE, "out", "face_tiles", face + ".png")); m = find_head(im, (210, 335))
    if m is None: print(f"{face:9s} ours: no head found"); return
    ys, xs = np.nonzero(m); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); W = x1 - x0 + 1; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    lab, n = ndimage.label(ndimage.binary_fill_holes(m) & ~m); parts = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if (lab[sl] == i).sum() > 0.0006 * W * W:
            parts.append((100 * ((sl[1].start + sl[1].stop) / 2 - cx) / W, 100 * (cy - (sl[0].start + sl[0].stop) / 2) / W, 100 * (sl[1].stop - sl[1].start) / W, 100 * (sl[0].stop - sl[0].start) / W))
    print(f"{face:9s} OURS  head fill {W} px wide, w/h {W / (y1 - y0 + 1):.2f}")
    for x, z, w, h in sorted(parts, key=lambda q: -q[1]): print(f"            at ({x:+5.1f}, {z:+5.1f})  {w:4.1f} x {h:4.1f}")


def sheet(cols=4):
    from PIL import Image, ImageDraw
    faces = [f for f in REFS if os.path.exists(os.path.join(HERE, "out", "face_tiles", f + ".png")) and os.path.exists(os.path.join(HERE, "ref", "faces", f + ".jpg"))]
    pw, ph = 2 * TILE + 26, TILE + 44; rows = -(-len(faces) // cols)
    out = Image.new("RGB", (cols * pw + 14, rows * ph + 14), "white"); d = ImageDraw.Draw(out)
    for i, f in enumerate(faces):
        x, y = 14 + (i % cols) * pw, 14 + (i // cols) * ph
        out.paste(Image.open(os.path.join(HERE, "ref", "faces", f + ".jpg")).convert("RGB"), (x, y + 30))
        out.paste(Image.open(os.path.join(HERE, "out", "face_tiles", f + ".png")).convert("RGB").resize((TILE, TILE)), (x + TILE + 6, y + 30))
        word, fr, _ = REFS[f]; d.text((x, y + 6), f"{f.upper()}    reference: {word} f{fr}   |   ours", fill="black", font_size=20)
    p = os.path.join(HERE, "out", "FACES_vs_REF.jpg"); out.save(p, quality=92); print("saved", p)


def label(spec):
    """paste rendered tiles into one labelled sheet (called by cast.py: Blender's Python has no picture library)"""
    import json
    from PIL import Image, ImageDraw
    j = json.load(open(spec)); rows = []
    for tiles, tags in j["rows"]:
        ims = [Image.open(t).convert("RGB") for t in tiles]; row = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)), "white"); x = 0
        for im in ims: row.paste(im, (x, 0)); x += im.width
        rows.append((row, tags)); [os.remove(t) for t in tiles]
    out = Image.new("RGB", (max(r.width for r, _ in rows), sum(r.height + 34 for r, _ in rows) + 46), "white"); d = ImageDraw.Draw(out); d.text((14, 10), j["title"], fill="black", font_size=24); y = 46
    for row, tags in rows:
        out.paste(row, (0, y)); y += row.height
        for text, share in tags: d.text((int(share * row.width) - 5 * len(text), y + 6), text, fill="black", font_size=18)
        y += 34
    out.save(j["out"], quality=92); os.remove(spec); print("saved", j["out"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["label"]: label(sys.argv[2])
    elif sys.argv[1:] == ["sheet"]: sheet()
    elif sys.argv[1:2] == ["ours"]:
        for f in (sys.argv[2:] or REFS): ours(f)
    else:
        for f in (sys.argv[1:] or REFS): cut(f)

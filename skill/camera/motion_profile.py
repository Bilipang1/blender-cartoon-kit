"""How much the picture moves on every frame of a clip (the camera's speed curve as the eye gets it), so a move can be
compared with the reference IN MOTION, not on stills.
    python motion_profile.py <video> [first frame] [last frame] [label]
Prints one line per frame: the typical shift of the picture in pixels (at 270 x 480) from the frame before. A good camera
move is one smooth hill; lurches show as a saw."""
import sys, cv2, numpy as np
path = sys.argv[1]; a = int(sys.argv[2]) if len(sys.argv) > 2 else 0; b = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9; label = sys.argv[4] if len(sys.argv) > 4 else ""
cap = cv2.VideoCapture(path); cap.set(cv2.CAP_PROP_POS_FRAMES, a); prev = None; f = a; out = []
while f <= b:
    ok, im = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(im, (270, 480)), cv2.COLOR_BGR2GRAY)
    if prev is not None:
        fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 4, 25, 3, 7, 1.5, 0)
        out.append((f, float(np.median(np.hypot(fl[..., 0], fl[..., 1])))))
    prev = g; f += 1
for f, v in out: print(f"{label}{f:4d} {v:6.1f} " + "#" * int(min(60, v)))

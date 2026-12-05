# frame-by-frame scan: a "flash" = frame i unlike both neighbours while the neighbours are alike; also hard jumps
import cv2, numpy as np, sys
cap = cv2.VideoCapture(sys.argv[1]); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(cv2.resize(f, (270, 480)).astype(np.float32))
d = lambda a, b: float(np.abs(F[a] - F[b]).mean())
print("frames", len(F))
for i in range(1, len(F) - 1):
    a, b, c = d(i - 1, i), d(i, i + 1), d(i - 1, i + 1)
    if min(a, b) > float(sys.argv[2] if len(sys.argv) > 2 else 4) and c < 0.6 * min(a, b): print(f"FLASH {i} t={i/30:.2f}s  prev {a:.1f} next {b:.1f} skip {c:.1f}")

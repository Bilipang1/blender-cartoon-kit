# one-frame focus pops: frame i sharper (or softer) than BOTH neighbours by > 30 % while they agree
import cv2, numpy as np, sys
for p in sys.argv[1:]:
    cap = cv2.VideoCapture(p); S = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (540, 960)), cv2.COLOR_BGR2GRAY); S.append(cv2.Laplacian(g, cv2.CV_32F).var())
    pops = [(i, round(S[i] / S[i-1], 2), round(S[i] / S[i+1], 2)) for i in range(1, len(S) - 1)
            if (S[i] > 1.3 * max(S[i-1], S[i+1]) or S[i] < min(S[i-1], S[i+1]) / 1.3) and max(S[i-1], S[i+1]) < 1.15 * min(S[i-1], S[i+1])]
    print(p.split("/")[-1], len(S), "POPS", pops[:10])

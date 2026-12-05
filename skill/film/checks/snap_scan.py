# snaps: frames where the picture's motion jumps (a pop/teleport) vs the frames around it. Flow at 180x320.
import cv2, numpy as np, sys
cap = cv2.VideoCapture(sys.argv[1]); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); G = []
while True:
    ok, f = cap.read()
    if not ok: break
    G.append(cv2.cvtColor(cv2.resize(f, (180, 320)), cv2.COLOR_BGR2GRAY))
M = [0.0] + [float(np.percentile(np.linalg.norm(dis.calc(G[i-1], G[i], None), axis=2), 90)) for i in range(1, len(G))]
for i in range(2, len(M) - 2):
    around = sorted([M[i-2], M[i-1], M[i+1], M[i+2]])[1:3]
    if M[i] > 3 and M[i] > 3 * max(around): print(f"SNAP frame {i} t={i/30:.2f}s move {M[i]:.1f}px vs {max(around):.1f}")

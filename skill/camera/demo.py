"""the camera library on the stage: five takes on stand-ins, with the checks.
blender -b --factory-startup --python demo.py        (writes out/demo_camera.mp4 and out/demo_camera.blend; about a minute)
blender -b --factory-startup --python demo.py -- nopreview        (keys and checks only: a few seconds)"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path += [HERE, os.path.join(HERE, "..", "stage")]
from stage import *
from camera import *
import camera

t0 = time.time()
new_stage(frames=339)
stand_in("saloon front", (9, 0.4, 6), (0.5, 9))
stand_in("boardwalk", (9, 2, 0.3), (0.5, 7.8))
stand_in("crate", (0.7, 0.7, 0.7), (-1.3, 0.4), colour="#b98f5e")
stand_in("bottle", (0.12, 0.12, 0.3), (-1.3, 0.4, 0.7), colour="#6fa58a", label=False)
stand_in("water trough", (1.8, 0.6, 0.6), (3.6, 4.2), colour="#8fa9b5")
cam = film_cam(); rigcheck()

a = actor(T.study(), (0, 0), cam)
b = actor(M.dummy(), (1.3, 3.4), cam)                # he walks 3 m and stops beside the first man
camera.RIG.rig.location = (1.3, -8, 1.6)      # a walk goes toward where the lens is when it is called: stand the lens in front of him first
M.idle(a, 0, 339); M.play(a, "face_shock", 62, face="shock"); M.play(a, "hat_pop", 63); M.play(a, "face_change", 120, face="calm")
M.play(a, "face_shock", 256, face="shock"); M.play(a, "face_change", 300, face="calm")
M.idle(b, 0, 90); M.walk(b, 90, 150, "walk", toward=0, travel=True); M.idle(b, 154, 339)
for c in (a, b): M.blinks(c, 0, 339)

A, bf = subj(a), feet(b)
take(0, 90, aerial_drop(A, 20, 6, 46), (50, orbit_move(A, 20, -25, 6, 50, 90)))                       # from high above down onto him, then round him
take(90, 170, back_out(bf, 90, 150), push_face(bf(150), 150, 170))                                    # backing out ahead of the walker, then onto his face
take(170, 230, macro_pull(Box((-1.3, 0.4, 0.85), (0.12, 0.12, 0.3)), head(A), 170, 230), blur=10)     # the bottle big, focus pulled to the man behind it
take(230, 290, whip_out(kicks(two_shot(A, subj(b, 230), 230), [(255, 1.4)]), 290))                    # the two of them, a hit on 255, whip away
take(290, 339, whip_in(pull_back(A, -20, 8, 296, 332), 290))                                          # whip in, pull back to show where he is
fails = framecheck()
print("KEYS_SECONDS %.1f" % (time.time() - t0))
if "nopreview" not in sys.argv:
    preview(os.path.join(HERE, "out", "demo_camera.mp4"))
    print("DEMO_SECONDS %.0f" % (time.time() - t0))

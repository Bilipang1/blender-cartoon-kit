"""a demo shot on the stage: stand-ins only, real characters, real acting, a real camera move.
blender -b --factory-startup --python demo.py        (writes out/demo.mp4 and out/demo.blend; under a minute)"""
import os, sys, time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from stage import *

t0 = time.time()
new_stage(frames=90)
stand_in("saloon front", (8, 0.4, 6), (0, 6))
stand_in("boardwalk", (8, 2, 0.3), (0, 4.8))
stand_in("crate", (0.7, 0.7, 0.7), (-1.3, 0.4), colour="#b98f5e")
stand_in("water trough", (1.8, 0.6, 0.6), (2.6, 3.2), colour="#8fa9b5")
cam = shot_cam([(0, (0.9, -8.0, 1.6), (0.3, 0, 1.2), 35), (90, (0.4, -5.6, 1.5), (0.3, 0, 1.3), 35)])      # a slow push in

a = actor(T.study(), (0, 0), cam)
b = actor(M.dummy(), (3.4, 0.9), cam)
M.idle(a, 0, 90); M.play(a, "face_shock", 30, face="shock"); M.play(a, "hat_pop", 31); M.play(a, "face_change", 70, face="calm")
M.face_to(b, 0, -80); M.walk(b, 0, 50, "walk", toward=-80, travel=True); M.face_to(b, 50, -80); M.face_to(b, 60, 0); M.idle(b, 54, 90)   # walks in from the right, stops, turns to the lens
for c in (a, b): M.blinks(c, 0, 90)

preview(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "demo.mp4"))
print("DEMO_SECONDS %.0f" % (time.time() - t0))

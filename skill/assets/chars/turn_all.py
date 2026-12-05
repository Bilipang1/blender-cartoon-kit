"""THE FULL-TURN CHECK ON THE WHOLE CAST (user 2026-12-04: "need to do the same for other characters as well"): draws a
batch of the approved 37 (people20.py) side by side in the scene "terrain" (its own people are swapped; its ground stays;
no other scene is touched), then turns them all through 361 degrees, one viewport grab per degree (turn_sweep.py), from a
slightly high chest lens, landscape frame so each person gets ~160 px. Measure: turn_sweep_measure.py <OUT> <len(BATCH)>.
exec in the open Blender with the globals: BATCH = ["p20_tommy", ...] (<= 6), OUT = folder."""
import importlib, math, os, sys
import bpy, mathutils
CHD = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "chars")
SK = os.path.join(CHD, "..", "..")
for p_ in (CHD, os.path.join(SK, "characters"), os.path.join(SK, "stage"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import motions; importlib.reload(motions)
import cast as C; importlib.reload(C); import stage as S; importlib.reload(S); import charkit as K; importlib.reload(K)
sc = bpy.data.scenes["terrain"]; bpy.context.window.scene = sc
DRAW = globals().get("DRAW", True); SWEEP = globals().get("SWEEP", True)      # two calls per batch keep each under ~2 min
for c in ([c for c in sc.collection.children if c.get("outfit")] if DRAW else []):      # this scene's people only
    for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for ch in list(c.children_recursive) + [c]:
        if ch.name in bpy.data.collections: bpy.data.collections.remove(ch)
for o in ([o for o in sc.objects if o.name.startswith("tr_")] if DRAW else []): bpy.data.objects.remove(o, do_unlink=True)
if DRAW: bpy.data.orphans_purge(do_recursive=True)
P20 = os.path.join(CHD, "people20.py"); G = {"OUTFITS": C.OUTFITS}; exec(open(P20, encoding="utf-8").read(), G)
BATCH = globals()["BATCH"]; GAP = 1.45; cam = sc.camera
x0 = -GAP * (len(BATCH) - 1) / 2
cam.location = (0.0, -9.5, 2.1); cam.rotation_euler = (mathutils.Vector((0.0, 0.0, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 30
for i, who in enumerate(BATCH if DRAW else []):
    c = K.get(who, G["KITS"][who], outfits=P20, tag="tr_" + who)
    r = c.root; k = S.HEAD_M * getattr(c, "k", 1.0); r.scale = (k,) * 3; r.location = (x0 + i * GAP, 0.0, -c.sole * k)
    t = r.constraints.new("LOCKED_TRACK"); t.target, t.track_axis, t.lock_axis = cam, "TRACK_NEGATIVE_Y", "LOCK_Z"
    S.M.set_face(c, "calm"); S.flat_head(c); S.flat_body(c)
    for o in c.coll.all_objects:      # their own drawn colours (stage.actor's rule)
        for sl in getattr(o, "material_slots", []):
            n = sl.material.node_tree.nodes.get("FLOOR") if sl.material and sl.material.node_tree else None
            if n:
                n.inputs[0].default_value = 1.0
                for e in sl.material.node_tree.nodes:
                    if e.type == "EMISSION": e.inputs["Strength"].default_value = 1.0
rx, ry = sc.render.resolution_x, sc.render.resolution_y
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
try:
    if SWEEP: exec(open(os.path.join(CHD, "turn_sweep.py"), encoding="utf-8").read(), {"OUT": globals()["OUT"], "LENS": (tuple(cam.location), (0.0, 0.0, 0.95), 30), "PCT": 40})      # 768 px wide: the six stand in ~90-680
finally:
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
print("TURN_ALL_OK", BATCH)

"""RESOURCE PACK step 2: the materials test stand. Run inside the user's open Blender (exec this file).
The materials come from SURFACES.json beside this file (parts.use(): painted, inked look, blender-cartoon-look 2/2d).
Shows every pack material on a real thing: the Rodman cannon from the cannon film (already in the scene, collection
prop_cannon) + a crate, tarp, rope coil, leather strap, sandbag row, the pee-gun tin bucket, and ground strips.
Preview only (user 2026-12-04: no renders): EEVEE viewport through the camera, grabbed with render.opengl."""
import math, os, sys
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "mat_pack")
SK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SK, "world"))
import importlib, parts as P
importlib.reload(P)

for o in [o for o in bpy.data.objects if o.name.startswith(("drawn_line", "blade", "ground_far"))]: bpy.data.objects.remove(o, do_unlink=True)
for c in [c for c in bpy.data.collections if c.name.startswith(("stand", "ink"))]:
    for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
for o in [o for o in bpy.data.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o, do_unlink=True)      # every old light first: v2 ran twice = 2 suns + the default lamp, washed out
M = P.use(HERE)
import json
D = {}; DL = {}
for k, v in json.load(open(os.path.join(HERE, "DRAWN.json"), encoding="utf-8")).items():
    if k.startswith("_"): continue
    D[k] = P.toon("drawn_" + k, v["lit"], v["shade"], mid=v.get("mid"), streak=v.get("streak")); DL[k] = v["line"]
st = bpy.data.collections.new("stand"); bpy.context.scene.collection.children.link(st)
def put(objs):
    if objs is None: return None
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]):
        for c in list(o.users_collection): c.objects.unlink(o)
        st.objects.link(o)
    return objs

# ground: five strips side by side under the stand (x runs left -> right in the picture)
strips = [("grass_ground", -5.0, -2.6), ("dirt", -2.6, 1.6), ("mud", 1.6, 3.2), ("stone", 3.2, 4.4), ("planks_old", 4.4, 6.0)]
for name, x0, x1 in strips:
    if name == "planks_old":
        put(P.planks("deck", M[name], x0, x1, -3.0, 3.0, 0.03, along="y"))
    else:
        put(P.rbox("ground_" + name, (x1 - x0, 6.0, 0.06), ((x0 + x1) / 2, 0, -0.03), M[name], bevel=0.0))

put(P.rbox("ground_far", (120, 120, 0.05), (0, 0, -0.09), M["grass_ground"], bevel=0.0))

# the cannon: wood + iron from the pack (the film's own drawn materials swapped out)
for o in bpy.data.collections["prop_cannon"].objects:
    want = D["wood"] if "wood" in o.name else D["iron"]
    for s in o.material_slots:
        if s.material and "bore" in s.material.name: continue
        s.material = want
bpy.data.collections["prop_cannon"].objects["drawn_gun_body"].location.x = 0.0

# crate (painted wood) with a canvas tarp half over it, a leather strap round it, a rope coil on top
cr = put(P.rbox("crate", (0.9, 0.6, 0.55), (-2.0, 0.6, 0.275), M["wood_painted"], bevel=0.02))
tarp = put(P.rbox("tarp", (0.95, 0.4, 0.04), (-2.0, 0.42, 0.57), M["canvas"], bevel=0.015))
strap = put(P.rbox("strap", (0.06, 0.64, 0.57), (-1.75, 0.6, 0.28), D["leather"], bevel=0.004))
buckle = put(P.rbox("buckle", (0.08, 0.02, 0.07), (-1.75, 0.29, 0.3), D["brass"], bevel=0.005))
pts = [(-2.2 + 0.16 * math.cos(t * 0.5), 0.75 + 0.16 * math.sin(t * 0.5), 0.6 + 0.022 * t / 6.28) for t in range(0, 38)]
rope = put(P.tube("rope_coil", pts, 0.022, M["rope"]))

# sandbags: a short wall behind, two rows
for row in range(2):
    for i in range(4):
        x = -3.9 + i * 0.52 + row * 0.26
        put(P.rbox("sandbag_%d_%d" % (row, i), (0.5, 0.3, 0.2), (x, 1.9, 0.1 + row * 0.19), M["sandbag"], bevel=0.07))

# brass shells by the wheel, a stone block, the pee-gun bucket on the mud
for i in range(3):
    sh_ = put(P.cyl("shell_%d" % i, 0.035, 0.22, (1.0 + i * 0.1, -0.9, 0.11), D["brass"], seg=20)); put(P.shell([sh_], DL["brass"]))
put(P.rbox("stone_block", (0.6, 0.5, 0.4), (3.8, 0.4, 0.2), M["stone"], bevel=0.04))
sys.path.insert(0, os.path.join(SK, "..", "films", "peegun"))
import props as PR; importlib.reload(PR)
b = PR.bucket("tin_bucket"); b.location = (2.4, -0.4, 0.42); put(b)
tin_can = put(P.cyl("tin_can", 0.12, 0.3, (2.9, 0.1, 0.15), D["tin"], seg=32))

# the line round the drawn things (a shell in a dark shade of each part's own colour, blender-cartoon-look 2d)
for o, col in [(cr, "#2a2f18"), (tarp, "#4a3f28"), (strap, DL["leather"]), (rope, "#4a3a22"), (tin_can, DL["tin"]), (buckle, DL["brass"])]:
    put(P.shell([o], col))
for o in list(bpy.data.collections["prop_cannon"].objects):
    if o.type == "MESH": put_line = P.shell([o], DL["wood"] if "wood" in o.name else DL["iron"]); [bpy.data.collections["prop_cannon"].objects.link(l) for l in put_line]
# a patch of drawn grass on the grass strip (parts.meadow, approved 2026-11-29)
import random as _r; _r.seed(3)
put(P.meadow([(_r.uniform(-4.9, -2.7), _r.uniform(-2.8, 1.5), 1.0) for _ in range(420)]))

for o in P.NEW:
    if o.name in bpy.data.objects and st not in o.users_collection: put(o)

# light: one sun + the sky (the pack's light presets come in step 3)
P.daylight()
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.look = "AgX - Medium High Contrast"
cam = bpy.data.objects.get("Camera"); cam.location = (1.2, -7.6, 3.1); cam.rotation_euler = (math.radians(73), 0, math.radians(6))
cam.data.lens = 30; sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350; sc.render.resolution_percentage = 60
print("STAND_OK")

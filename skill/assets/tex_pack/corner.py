"""RESOURCE PACK step 2 test: a dressed gun-nest corner to judge the pack textures in (user 2026-12-04: v2's empty test
lot was "washed out ... not good looking"). Run in the user's open Blender (exec). Preview only: EEVEE viewport through
the camera (render.opengl). ONE warm low sun behind the subject (step 1: one source, falloff), a painted gradient sky,
AgX Medium High Contrast. Uses the Rodman cannon already in the scene (collection prop_cannon)."""
import math, os, sys, random
import bpy
HERE = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "tex_pack")
SK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(SK, "world"))
import importlib, texmat as TM, parts as P
importlib.reload(TM); importlib.reload(P)
from cl_lib import hx, hx4
random.seed(11)

# clear the old stand + every light (v2 fault: lights stacked up)
for c in [c for c in bpy.data.collections if c.name.startswith(("stand", "ink", "corner"))]:
    for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
for o in [o for o in bpy.data.objects if o.type == "LIGHT" or o.name.startswith(("drawn_line", "blade", "ground_far"))]: bpy.data.objects.remove(o, do_unlink=True)
for m_ in [m_ for m_ in bpy.data.materials if m_.name.startswith("t_")]: bpy.data.materials.remove(m_)      # hand() reuses by name: settings must be fresh
col = bpy.data.collections.new("corner"); bpy.context.scene.collection.children.link(col)
P.FILM = HERE; P.NEW.clear()
def mine(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o); return o
def box(name, size, loc, m, bevel=0.01, rot=(0, 0, 0)): return mine(P.rbox(name, size, loc, m, bevel=bevel, rot=rot))

H = TM.hand
dirt, mud, meadow, duck = H("t_dirt", "dirtHD", 1.4), H("t_mud", "mudHD", 1.2, ao=0.75), H("t_meadow", "meadowHD", 3.0), H("t_duck", "duckboardHD", 1.0)
logs, bag, crate, corr = H("t_logs", "logsHD", 1.0), H("t_bag", "canvasHD", 0.6), H("t_crate", "crateHD", 0.62), H("t_corr", "corrugHD", 1.2, rough=0.6, spec=0.4)
rock, rust, brickold, gravel = H("t_rock", "rockHD", 1.2), H("t_rust", "rustHD", 1.0, rough=0.7), H("t_brick", "brickOldHD", 1.6), H("t_gravel", "gravelHD", 1.0)

# ground: mud in the nest, dirt round it, meadow beyond, a gravel strip
box("g_meadow", (80, 80, 0.05), (0, 20, -0.12), meadow, 0)
box("g_dirt", (12, 10, 0.05), (0, 1.5, -0.07), dirt, 0)
box("g_mud", (2.2, 1.6, 0.04), (0.6, -0.9, -0.04), mud, 0)
box("g_gravel", (1.2, 6, 0.04), (3.4, 1.0, -0.045), gravel, 0)
box("duckboard", (1.3, 3.8, 0.05), (-1.45, 0.4, 0.0), duck, 0.005)

# back wall: three rows of real sandbags (pillows, each its own turn), the muzzle looks over it
BAGS = [P.toon(f"drawn_bag{k}", lit, shade, mid=mid, streak=None) for k, (lit, mid, shade) in enumerate([
    ("#cfb27a", "#a98a56", "#6f5836"), ("#c4a46c", "#9c7e4c", "#665032"), ("#d6bc88", "#b0935e", "#76603c")])]
for row in range(3):
    for i in range(10):
        x = -2.6 + i * 0.55 + (row % 2) * 0.27; z = 0.1 + row * 0.19
        if row == 2 and -0.7 < x < 0.7: continue          # the gun's embrasure
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(x, 2.75 + random.uniform(-0.03, 0.03), z))
        b = mine(bpy.context.active_object); b.name = f"bag_{row}_{i}"; b.scale = (0.29, 0.18, 0.11); b.rotation_euler.z = math.radians(random.uniform(-6, 6))
        for v in b.data.vertices:
            v.co.z *= 1.0 - 0.35 * abs(v.co.x) ** 3                      # pinched, tied ends
            v.co.x *= 1.0 + 0.08 * (1 - abs(v.co.z))                       # a slightly flat, sat-on body
        b.data.materials.append(random.choice(BAGS))
        for f in b.data.polygons: f.use_smooth = True
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for l in P.shell([b], "#3a2c18", thick=0.014): mine(l)
# left wall: a log revetment held by posts
box("logwall", (0.25, 4.6, 1.15), (-2.85, 0.5, 0.57), logs, 0.02)
for y in (-1.6, 0.4, 2.4): box(f"post_{y}", (0.16, 0.16, 1.45), (-2.66, y, 0.72), H("t_bark", "barkHD", 0.8), 0.02)
# corrugated tin leaning on the log wall, rusty iron sheet + old brick rubble at the right
box("tin_sheet", (0.04, 1.3, 1.1), (-2.55, -0.8, 0.5), corr, 0.005, (0, math.radians(-14), 0))
box("rust_plate", (0.9, 0.05, 0.7), (2.35, 2.2, 0.3), rust, 0.005, (math.radians(-12), 0, math.radians(-20)))
for i in range(7): box(f"brick_{i}", (0.24, 0.12, 0.07), (2.0 + random.uniform(-0.4, 0.5), 1.3 + random.uniform(-0.4, 0.4), 0.035), brickold, 0.01, (0, 0, random.uniform(0, 3)))
# rocks beyond the wall
for i in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=random.uniform(0.35, 0.7), location=(random.uniform(1.5, 4.5), random.uniform(4.0, 6.5), 0.1))
    o = mine(bpy.context.active_object); o.name = f"rock_{i}"; o.scale = (1.3, 1.0, 0.7); o.data.materials.append(rock)
    for f in o.data.polygons: f.use_smooth = False
# ammo crates: two stacked + one open, each face the crate painter
crate = H("t_crate_face", "crateHD", face=(1.0, 1.0))
for n_, sz, at, rz in [("crate_a", (0.9, 0.55, 0.5), (-1.55, -1.2, 0.27), 8), ("crate_b", (0.9, 0.55, 0.5), (-1.5, -1.15, 0.78), -4), ("crate_c", (0.9, 0.55, 0.5), (1.6, 0.3, 0.25), -30)]:
    cb = box(n_, sz, at, crate, 0.015, (0, 0, math.radians(rz))); TM.face_uv(cb)
    for l in P.shell([cb], "#1e2410"): mine(l)
# a few drawn props from the pack (DRAWN tones + line): brass shells, the tin bucket
import json
DJ = json.load(open(os.path.join(SK, "assets", "mat_pack", "DRAWN.json"), encoding="utf-8"))
from cl_lib import toon_metal, BANDS_SOFT
iron_m = bpy.data.materials.get("drawn_iron_metal") or bpy.data.materials.new("drawn_iron_metal")
toon_metal(iron_m, "#93a3ba", bands=BANDS_SOFT, rough=0.3, rim_hex="#e4ecf6", floor=0.5, axis="Y", rim_cos=(0.1, 0.15), dark_cos=(0.18, 0.26))      # first try (base #6f7f96, rims 0.26/0.40) read near-black with a thick white halo
for o in bpy.data.collections["prop_cannon"].objects:
    if ("iron" in o.name or "gun_body" in o.name) and not o.name.startswith("drawn_line"):
        for sl_ in o.material_slots:
            if sl_.material and "bore" not in sl_.material.name: sl_.material = iron_m
wood_t = TM.hand("t_timber", "timberHD", 0.9, rough=0.8, ao=0.6, rot=math.radians(90))      # user 2026-12-04: the flat-toned carriage "looking flat no texture": real drawn grain now
for o in bpy.data.collections["prop_cannon"].objects:
    if "wood" in o.name and not o.name.startswith("drawn_line"):
        for sl_ in o.material_slots: sl_.material = wood_t
brass = P.toon("drawn_brass_c", DJ["brass"]["lit"], DJ["brass"]["shade"], mid=DJ["brass"]["mid"], streak=DJ["brass"]["streak"])
for i in range(5):
    s_ = mine(P.cyl(f"shell_{i}", 0.04, 0.24, (1.35 + i * 0.11, -0.2 + (i % 2) * 0.08, 0.12), brass, seg=20))
    for l in P.shell([s_], DJ["brass"]["line"]): mine(l)
sys.path.insert(0, os.path.join(SK, "..", "films", "peegun"))
import props as PR; importlib.reload(PR)
bk = PR.bucket("tin_bucket_c"); bk.location = (0.9, -1.4, 0.42); mine(bk)
# drawn grass on top of the wall and in the meadow edge (approved meadow)
mine(P.meadow([(random.uniform(-3, 3), random.uniform(3.1, 6.5), 1.0) for _ in range(320)])) if hasattr(P, "meadow") else None
for o in list(P.NEW):
    if o.name in bpy.data.objects and col not in o.users_collection: mine(o)

# LIGHT (step 1): one warm low sun from behind-left of the subject, a painted gradient sky, matte cool fill
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 3.4; sd.color = hx("#ffd6a0"); sd.angle = math.radians(3)
so = bpy.data.objects.new("Sun", sd); col.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(-38))      # from the camera's left-front, ~42 deg up: lit faces toward the lens, long shadows to the back-right
w = bpy.data.worlds.get("pack_sky") or bpy.data.worlds.new("pack_sky"); sc.world = w; w.use_nodes = True
N, L = w.node_tree.nodes, w.node_tree.links
for n in list(N): N.remove(n)
out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ")
ramp = N.new("ShaderNodeValToRGB"); er = ramp.color_ramp
er.elements[0].position = 0.0; er.elements[0].color = hx4("#ffd9b0"); er.elements[1].position = 0.55; er.elements[1].color = hx4("#3f78d0")
e2 = er.elements.new(0.16); e2.color = hx4("#f4b9a8"); e3 = er.elements.new(0.3); e3.color = hx4("#9fb6ea")
L.new(tc.outputs["Generated"], sep.inputs[0]); L.new(sep.outputs["Z"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.9; L.new(bg.outputs[0], out.inputs["Surface"])
for l_ in list(L):
    if l_.to_node == bg and l_.to_socket.name == "Color": L.remove(l_)
bg.inputs["Color"].default_value = hx4("#a9c3ee")                    # the fill the place gets: cool sky blue
# the sky: Blender's sky node (the viewport preview ignored both a coordinate gradient and an emission dome: flat grey).
# Not yet the refs' painted sky: that is step 3.
for l_ in list(L):
    if l_.to_node == bg and l_.to_socket.name == "Color": L.remove(l_)
sky = N.new("ShaderNodeTexSky"); sky.sun_disc = False; sky.sun_elevation = math.radians(30); sky.sun_rotation = math.radians(142)
hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.8; hs.inputs["Value"].default_value = 0.8      # the sky node alone came out near white
L.new(sky.outputs[0], hs.inputs["Color"]); L.new(hs.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.22
sc.view_settings.exposure = -0.2

cam = sc.camera or bpy.data.objects.get("Camera")
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
print("CORNER_OK", len(col.objects))

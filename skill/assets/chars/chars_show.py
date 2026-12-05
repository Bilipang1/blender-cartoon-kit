"""Step 4 test: G, P, L (the pee-gun outfits, read only) with one kit OPTION, standing in the step-3 test scene "light"
(built by light/show_light.py), lit by a step-3 preset, viewport grabs (no renders): wide, G's face close, and a
people-only mask (silhouette test + stand-out numbers). exec with OPTION = "A" (and PRESET = "clear") in the globals."""
import importlib, math, os, sys
import bpy, mathutils
CHD = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "chars")
SK = os.path.join(CHD, "..", "..")
for p_ in (CHD, os.path.join(SK, "assets", "light"), os.path.join(SK, "characters"), os.path.join(SK, "stage"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import charkit as K; importlib.reload(K)
import presets as PR; importlib.reload(PR)
import cast as C; import stage as S
PEOPLE = os.path.join(SK, "..", "films", "peegun", "people.py")      # read only: pee-gun is paused

RED, TEAL = "#b8402e", "#2f8fb4"
BASE = dict(rim=1, contact=1, puttees=1, webbing=1)
OPTIONS = {      # per option: (G, P, L) kits; the hero colour is G's alone
    "A": (dict(BASE), dict(BASE, face=("stubble",)), dict(rim=1, contact=1, puttees=1)),
    "B": (dict(BASE, scarf=RED, face=("blush",)), dict(BASE, face=("stubble", "sweat")), dict(rim=1, contact=1, puttees=1, face=("blush",), outfit=dict(tabs="#6a5a38"))),      # red = the hero's alone: L's red tabs go khaki
    "C": (dict(BASE, scarf=TEAL, face=("blush",), dark_serge=1), dict(BASE, face=("stubble",), dark_serge=1), dict(rim=1, contact=1, puttees=1, dark_serge=1)),
}
WHO = (("gunner", (-0.6, -0.75)), ("partner", (0.25, -0.5)), ("lieutenant", (1.05, -0.8)))      # in front of the drum + ammo box
FOCUS = (0.2, -0.65, 0.0)

sc = bpy.data.scenes["light"]; bpy.context.window.scene = sc; cam = sc.camera
for c_ in [c_ for c_ in list(sc.collection.children) if c_.get("outfit")]:      # the last people out
    for o in list(c_.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for ch in list(c_.children_recursive) + [c_]: bpy.data.collections.remove(ch)
for o in [o for o in sc.objects if o.name.endswith("_contact") or o.name.startswith(("soldier", "farmer"))]: bpy.data.objects.remove(o, do_unlink=True)
for c_ in [c_ for c_ in list(bpy.data.collections) if c_.get("outfit") and not any(c_ in s_.collection.children_recursive for s_ in bpy.data.scenes)]:      # orphaned card collections (and their objects)
    for o in list(c_.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c_)
for c_ in [c_ for c_ in list(bpy.data.collections) if c_.name.startswith(("gunner_", "partner_", "lieutenant_"))]:      # a draw that crashed half way leaves a card without "outfit" (its names then get .001 and the kit misses them)
    for o in list(c_.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c_)
exec(open(PEOPLE, encoding="utf-8").read(), {"OUTFITS": C.OUTFITS})
opt = globals().get("OPTION", "A"); cards = []
for (who, at), kk in zip(WHO, OPTIONS[opt]):
    o_ = dict(C.OUTFITS[who])
    if kk.get("dark_serge"):      # the VALUE step the refs use: dark uniform on a sunlit place, the white face kept (Czech ref 27-40 s)
        o_.update(jacket=C.shade(o_["jacket"], 0.72), pants=C.shade(o_["pants"], 0.72), cap=C.shade(o_.get("cap", o_["jacket"]), 0.8))
    o_.update(kk.get("outfit", {})); base = f"{who}_{opt}_o"; C.OUTFITS[base] = o_
    c = K.get(who, kk, base=base, tag=f"{who}_{opt}")
    r = c.root; k = S.HEAD_M * getattr(c, "k", 1.0); r.scale = (k,) * 3; r.location = (at[0], at[1], -c.sole * k)
    t = r.constraints.new("LOCKED_TRACK"); t.target, t.track_axis, t.lock_axis = cam, "TRACK_NEGATIVE_Y", "LOCK_Z"
    S.shadow_body(c); S.M.set_face(c, "calm")
    for o in c.coll.all_objects:      # their own drawn colours whatever the light (stage.actor's rule, the people only)
        for sl in getattr(o, "material_slots", []):
            n = sl.material.node_tree.nodes.get("FLOOR") if sl.material and sl.material.node_tree else None
            if n:
                n.inputs[0].default_value = 1.0
                for e in sl.material.node_tree.nodes:
                    if e.type == "EMISSION": e.inputs["Strength"].default_value = 1.0
    cards.append(c)
for o in sc.objects:
    if o.name.startswith("llit"): o.hide_viewport = o.hide_render = True
    elif o.name.startswith("llantern"): o.hide_viewport = o.hide_render = False
OPT_LIGHT = {}      # tried: C = people x1.3 + the place behind darker -> value gap 0.058 -> 0.022 (they are DARKER than the sunlit place: lifting them closes the gap)
preset = globals().get("PRESET", "clear"); keep_p = dict(PR.PRESETS[preset]); PR.PRESETS[preset].update(OPT_LIGHT.get(opt, {}))
try: PR.apply(preset, FOCUS, [])
finally: PR.PRESETS[preset].clear(); PR.PRESETS[preset].update(keep_p)

area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(r for r in area.regions if r.type == "WINDOW")
sp = area.spaces.active; sp.shading.type = "RENDERED"; sp.region_3d.view_perspective = "CAMERA"; sp.overlay.show_overlays = False
OUT = os.path.join(CHD, "ours"); os.makedirs(OUT, exist_ok=True)
def grab(path):
    sc.render.filepath = path
    with bpy.context.temp_override(area=area, region=region): bpy.ops.render.opengl(write_still=True, view_context=True)
keep = (tuple(cam.location), tuple(cam.rotation_euler), cam.data.lens)
cam.location = (0.25, -4.9, 1.15); cam.rotation_euler = (mathutils.Vector((0.22, 0.2, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 24
grab(os.path.join(OUT, f"{opt}_{preset}_wide.png"))
# the people mask: everything else hidden, people pure white on black (silhouette test + stand-out numbers)
people = {o for c in cards for o in c.coll.all_objects}
hidden = [o for o in sc.objects if o not in people and not o.hide_viewport]
wm = bpy.data.materials.get("kit_mask") or bpy.data.materials.new("kit_mask"); N = wm.node_tree.nodes; N.clear()
e = N.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = 3.0; wm.node_tree.links.new(e.outputs[0], N.new("ShaderNodeOutputMaterial").inputs["Surface"])
for o in hidden: o.hide_viewport = True
vl = sc.view_layers[0]; vl.material_override = wm; w0 = sc.world; sc.world = None; cg = sc.compositing_node_group; sc.compositing_node_group = None
grab(os.path.join(OUT, f"{opt}_{preset}_mask.png"))
vl.material_override = None; sc.world = w0; sc.compositing_node_group = cg
for o in hidden: o.hide_viewport = False
g = cards[0].root.location
cam.location = (g.x + 0.35, g.y - 2.3, 1.55); cam.rotation_euler = (mathutils.Vector((g.x + 0.05, g.y, 1.45)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 42
grab(os.path.join(OUT, f"{opt}_{preset}_close.png"))
cam.location, cam.rotation_euler, cam.data.lens = keep[0], keep[1], keep[2]
print("CHARS_OK", opt, preset, [c.name for c in cards])

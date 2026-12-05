"""Step 4 soft body test: two G's in the "light" scene, LEFT = today's rigid body, RIGHT = the kit's soft body, the same
motions on both (motions.py, unchanged): bend, sit, crouch, lean, walk side-on, a spin, a jump. Viewport grabs of the
key frames (no renders) -> ours/soft_<frame>.png and a viewport clip ours/soft_test.mp4 (OpenGL, low size)."""
import importlib, os, sys
import bpy, mathutils
CHD = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "chars")
SK = os.path.join(CHD, "..", "..")
for p_ in (CHD, os.path.join(SK, "assets", "light"), os.path.join(SK, "characters"), os.path.join(SK, "stage"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import charkit as K; importlib.reload(K)
import presets as PR
import cast as C; import stage as S; import motions as M
PEOPLE = os.path.join(SK, "..", "films", "peegun", "people.py")
SEG = [("bend", 1, 40, 70), ("sit", 41, 80, 0), ("crouch", 81, 120, 60), ("lean_right", 121, 150, 0), ("walk", 151, 210, 90), ("spin", 211, 270, 0), ("jump", 271, 300, 0)]
KEYS = [25, 62, 102, 138, 165, 172, 180, 226, 240, 255, 288]

sc = bpy.data.scenes["light"]; bpy.context.window.scene = sc; cam = sc.camera
in_other = lambda c_: any(c_ in s_.collection.children_recursive for s_ in bpy.data.scenes if s_ != sc)      # never touch another scene's people (the user's "Scene")
for c_ in [c_ for c_ in list(bpy.data.collections) if (c_.get("outfit") or c_.name.startswith(("gunner_", "partner_", "lieutenant_", "soft_", "rigid_"))) and not in_other(c_)]:
    for o in list(c_.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c_)
for o in [o for o in sc.objects if o.name.endswith("_contact")]: bpy.data.objects.remove(o, do_unlink=True)
exec(open(PEOPLE, encoding="utf-8").read(), {"OUTFITS": C.OUTFITS})
kitd = dict(rim=1, contact=1, puttees=1, webbing=1, scarf="#b8402e")
cards = []
for tag, soft, x in (("rigid_g", False, -0.75), ("soft_g", True, 0.75)):
    c = K.get("gunner", dict(kitd, soft=soft), base="gunner", tag=tag)
    r = c.root; k = S.HEAD_M * getattr(c, "k", 1.0); r.scale = (k,) * 3; r.location = (x, -0.6, -c.sole * k)
    t = r.constraints.new("LOCKED_TRACK"); t.target, t.track_axis, t.lock_axis = cam, "TRACK_NEGATIVE_Y", "LOCK_Z"
    S.shadow_body(c); M.set_face(c, "calm")
    for o in c.coll.all_objects:
        for sl in getattr(o, "material_slots", []):
            n = sl.material.node_tree.nodes.get("FLOOR") if sl.material and sl.material.node_tree else None
            if n:
                n.inputs[0].default_value = 1.0
                for e in sl.material.node_tree.nodes:
                    if e.type == "EMISSION": e.inputs["Strength"].default_value = 1.0
    for name, f0, f1, tw in SEG:
        if name == "walk": M.face_to(c, f0, tw); M.walk(c, f0 + 2, f1 - 2, toward=tw); M.face_to(c, f1, 0)
        elif name == "spin": M.spin(c, f0, f1)
        else: M.pose(c, name, f0, f1, toward=tw)
    cards.append(c)
sc.frame_start, sc.frame_end = 1, 300
PR.apply("clear", (0.0, -0.6, 0.0), [])
cam.location = (0.0, -5.2, 1.1); cam.rotation_euler = (mathutils.Vector((0.0, -0.6, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 26
area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(r for r in area.regions if r.type == "WINDOW")
sp = area.spaces.active; sp.shading.type = "RENDERED"; sp.region_3d.view_perspective = "CAMERA"; sp.overlay.show_overlays = False
OUT = os.path.join(CHD, "ours"); os.makedirs(OUT, exist_ok=True)
for f in globals().get("FRAMES", KEYS):
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"soft_{f:03d}.png")
    with bpy.context.temp_override(area=area, region=region): bpy.ops.render.opengl(write_still=True, view_context=True)
print("SOFT_OK", [c.name for c in cards])

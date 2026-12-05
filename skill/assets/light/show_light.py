"""Step 3 test scene "light" in the user's open Blender (scenes "objects" and "Scene" untouched): a small WW1 field corner
of approved pack objects + 2 people, then each preset applied and grabbed from the viewport (no renders).
exec with BUILD = True (wipe + build the corner) and PRESET_LIST = ["clear", ...] in the globals."""
import importlib, math, os, sys
import bpy, mathutils
LIGHT = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "light")
OBJ = os.path.join(LIGHT, "..", "objects"); SK = os.path.join(LIGHT, "..", "..")
for p_ in (LIGHT, OBJ, os.path.join(SK, "assets", "tex_pack"), os.path.join(SK, "world"), os.path.join(SK, "characters"), os.path.join(SK, "stage"),
           os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import presets as PR; importlib.reload(PR)
FOCUS = (0.05, 0.15, 0.0)
CAM = ((0.35, -4.6, 1.15), (0.05, 1.0, 1.15), 30)      # chest height, a little to the right: the pair ~1/3 of the frame, the wall + the field behind
LAMPS = [(1.05, -0.2, 0.86)]                          # the lantern on the crate (lit at night only)

sc = bpy.data.scenes.get("light") or bpy.data.scenes.new("light")
bpy.context.window.scene = sc
if globals().get("BUILD", False):
    for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
    PR.unwire_all()      # no field left in any shared material (the objects scene's look stays as its files make it)
    for m in [m for m in bpy.data.materials if m.name.endswith("@L")]: bpy.data.materials.remove(m)
    for c in list(sc.collection.children): sc.collection.children.unlink(c)
    bpy.data.orphans_purge(do_recursive=True)
    sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.2
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
    import texmat as TM; importlib.reload(TM)
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.active_object; g.name = "ground"; g.data.materials.append(TM.hand("t_obj_dirt", "dirtHD", 1.4))
    cd = bpy.data.cameras.new("lightCam"); cam = bpy.data.objects.new("lightCam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 400
    cam.location = CAM[0]; cam.rotation_euler = (mathutils.Vector(CAM[1]) - mathutils.Vector(CAM[0])).to_track_quat("-Z", "Y").to_euler(); cd.lens = CAM[2]
    def mod(n): m = importlib.import_module(n); importlib.reload(m); return m
    def moved(fn, dx=(0, 0, 0), rz=0.0):      # build, then shift everything new (builders that only build at the origin)
        before = set(sc.objects.keys()); fn(); new = [sc.objects[k] for k in set(sc.objects.keys()) - before]
        for o in new:
            if o.parent is None:
                o.location = mathutils.Matrix.Rotation(rz, 4, "Z") @ o.location + mathutils.Vector(dx); o.rotation_euler.z += rz
    SB = mod("sandbag"); moved(lambda: SB.wall("lw", -3.2, 3.4, 2.4, courses=4, seed=3, torn=1))
    CR = mod("crate"); CR.crate("lcrate", (1.05, -0.2, 0.0), yaw=math.radians(-18))
    DR = mod("drum"); DR.drum("ldrum", (-0.95, -0.15, 0.0), yaw=0.4, wear=0.4)
    bpy.context.view_layer.update(); top = max((o.matrix_world @ mathutils.Vector(c)).z for o in sc.objects if o.name.startswith("lcrate") and o.type == "MESH" for c in o.bound_box)
    LN = mod("lantern"); LN.lantern("llantern", (1.05, -0.23, top), math.radians(20), lit=False); LN.lantern("llit", (1.05, -0.23, top), math.radians(20), lit=True)
    LAMPS[0] = (1.05, -0.23, top + 0.24)      # the flame
    TE = mod("tent"); TE.tent("ltent", (5.5, 13.0, 0.0), rot=math.radians(200))
    FG = mod("fieldgun"); FG.fieldgun("lgun", (-6.5, 17.0, 0.0), yaw=math.radians(150))
    FE = mod("fence"); moved(lambda: FE.fence("lfence", x0=-9.0, bays=6), dx=(0.0, 26.0, 0.0))
    ST = mod("stump"); ST.stump(height=1.8, seed=2, at=(3.6, 8.0, 0.0), name="lstump")
    import cast as C; importlib.reload(C); import stage as S; importlib.reload(S)
    for who, at in (("soldier", (-0.55, 0.0)), ("farmer", (0.65, 0.3))):
        c = C.get(who); S.M.rig(c) if not getattr(c, "arm", None) else None
        r = c.root; k = S.HEAD_M * getattr(c, "k", 1.0); r.scale = (k,) * 3; r.location = (at[0], at[1], -c.sole * k)
        t = r.constraints.new("LOCKED_TRACK"); t.target, t.track_axis, t.lock_axis = cam, "TRACK_NEGATIVE_Y", "LOCK_Z"
        S.shadow_body(c); S.M.set_face(c, "calm")
        for o in c.coll.all_objects:      # their own drawn colours whatever the light (stage.actor's rule, on the people only: the props keep their gain)
            for sl in getattr(o, "material_slots", []):
                n = sl.material.node_tree.nodes.get("FLOOR") if sl.material and sl.material.node_tree else None
                if n:
                    n.inputs[0].default_value = 1.0
                    for e in sl.material.node_tree.nodes:
                        if e.type == "EMISSION": e.inputs["Strength"].default_value = 1.0
    print("BUILT", len(sc.objects), "own materials", PR.localize(sc))

crate_parts = [o for o in sc.objects if o.name.startswith("lcrate") and o.type == "MESH"]
if crate_parts:
    bpy.context.view_layer.update(); LAMPS[0] = (1.05, -0.23, max((o.matrix_world @ mathutils.Vector(c)).z for o in crate_parts for c in o.bound_box) + 0.24)
area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(r for r in area.regions if r.type == "WINDOW")
sp = area.spaces.active; sp.shading.type = "RENDERED"; sp.region_3d.view_perspective = "CAMERA"; sp.overlay.show_overlays = False
OUT = os.path.join(LIGHT, "ours"); os.makedirs(OUT, exist_ok=True)
for name in globals().get("PRESET_LIST", []):
    PR.apply(name, FOCUS, LAMPS)
    for o in sc.objects:      # the lantern burns at night only
        if o.name.startswith("llit"): o.hide_viewport = o.hide_render = name != "night"
        elif o.name.startswith("llantern"): o.hide_viewport = o.hide_render = name == "night"
    sc.render.filepath = os.path.join(OUT, name + ".png")
    with bpy.context.temp_override(area=area, region=region):
        bpy.ops.render.opengl(write_still=True, view_context=True)
if globals().get("SKY_LIST"):
    import skies as SKM; importlib.reload(SKM)
    os.makedirs(os.path.join(LIGHT, "skies"), exist_ok=True)
for name in globals().get("SKY_LIST", []):
    PR.apply(None, FOCUS, LAMPS, sky=name)
    night = SKM.SKIES[name]["light"] == "night"
    for o in sc.objects:
        if o.name.startswith("llit"): o.hide_viewport = o.hide_render = not night
        elif o.name.startswith("llantern"): o.hide_viewport = o.hide_render = night
    sc.render.filepath = os.path.join(LIGHT, "skies", name + ".png")
    with bpy.context.temp_override(area=area, region=region):
        bpy.ops.render.opengl(write_still=True, view_context=True)
print("LIGHT_OK", globals().get("PRESET_LIST", []), globals().get("SKY_LIST", []))

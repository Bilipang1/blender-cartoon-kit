"""Step 5 test scene "terrain" in the user's open Blender (scenes light / objects / cast20 / Scene untouched): one terrain
piece built round a stage at (0, 0) with two of the approved 37 standing on it, a step-3 preset, viewport grabs (no renders).
exec with the globals: PIECE = "field_ground" (a module in terrain/ with demo() and VIEWS), PRESETS = ["clear", ...],
SEASON = a key of seasons.SEASONS, PEOPLE = [("p20_tommy", (-0.6, 0.0), turn deg), ...] (a real heading each: user
2026-12-04, never all at turn 0 to the lens).
The light field here is its OWN ("terrain_light": node group + world), so applying a preset never re-aims the light scene's."""
import importlib, math, os, sys
import bpy, mathutils
TER = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
AS = os.path.join(TER, ".."); SK = os.path.join(AS, "..")
for p_ in (TER, os.path.join(AS, "light"), os.path.join(AS, "objects"), os.path.join(AS, "chars"), os.path.join(AS, "tex_pack"), os.path.join(SK, "world"),
           os.path.join(SK, "characters"), os.path.join(SK, "stage"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import presets as PR; importlib.reload(PR)
PR.TAG = "terrain_light"      # this scene's own field + world (skies.build reads PR.TAG too)
SUF = "@T"
PIECE = globals().get("PIECE", "field_ground"); SEASON = globals().get("SEASON", "summer")
PEOPLE = globals().get("PEOPLE", [("p20_tommy", (-0.6, 0.0), 50.0), ("p20_landgirl", (0.7, 0.3), -40.0)])      # turned to each other
FOCUS = (0.05, 0.15, 0.0)

sc = bpy.data.scenes.get("terrain") or bpy.data.scenes.new("terrain")
bpy.context.window.scene = sc
# cleanup: THIS scene only (its objects, its people's collections, its own material copies)
for c in list(sc.collection.children):
    for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for ch in list(c.children_recursive) + [c]:
        if ch.name in bpy.data.collections: bpy.data.collections.remove(ch)
for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.endswith(SUF) or m.name.startswith("tg_")]: bpy.data.materials.remove(m)
bpy.data.orphans_purge(do_recursive=True)
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 34      # ~1/3 size checks
cd = bpy.data.cameras.new("terrainCam"); cam = bpy.data.objects.new("terrainCam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 900

M = importlib.import_module(PIECE); importlib.reload(M)
M.demo(season=SEASON)

import cast as C; importlib.reload(C); import stage as S; importlib.reload(S); import charkit as K; importlib.reload(K)
P20 = os.path.join(AS, "chars", "people20.py"); G = {"OUTFITS": C.OUTFITS}; exec(open(P20, encoding="utf-8").read(), G)
CARDS = []
for who, at, turn in PEOPLE:
    c = K.get(who, G["KITS"][who], outfits=P20, tag="tr_" + who)      # own names: cast20's "p20_tommy.head" made ours ".001" and charkit lost the head
    c.arm["turn"] = float(turn); c.arm.update_tag()      # their 360 drawing at a real heading
    r = c.root; k = S.HEAD_M * getattr(c, "k", 1.0); r.scale = (k,) * 3; r.location = (at[0], at[1], -c.sole * k)
    t = r.constraints.new("LOCKED_TRACK"); t.target, t.track_axis, t.lock_axis = cam, "TRACK_NEGATIVE_Y", "LOCK_Z"
    S.shadow_body(c); S.M.set_face(c, "calm")
    S.flat_head(c); S.flat_body(c); CARDS.append(c)      # user 2026-12-04 "Characters are broken in the closeup": the low lens slid the face + uniform layers off
    for o in c.coll.all_objects:      # their own drawn colours (stage.actor's rule, the people only)
        for sl in getattr(o, "material_slots", []):
            n = sl.material.node_tree.nodes.get("FLOOR") if sl.material and sl.material.node_tree else None
            if n:
                n.inputs[0].default_value = 1.0
                for e in sl.material.node_tree.nodes:
                    if e.type == "EMISSION": e.inputs["Strength"].default_value = 1.0
print("BUILT", len(sc.objects), "own materials", PR.localize(sc, SUF))

area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(r for r in area.regions if r.type == "WINDOW")
sp = area.spaces.active; sp.shading.type = "RENDERED"; sp.region_3d.view_perspective = "CAMERA"; sp.overlay.show_overlays = False
OUT = os.path.join(TER, PIECE + "_ours"); os.makedirs(OUT, exist_ok=True)
for pre in globals().get("PRESETS", ["clear"]):
    for vname, loc, aim, lens in M.VIEWS:
        cam.location = loc; cam.rotation_euler = (mathutils.Vector(aim) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
        bpy.context.view_layer.update()
        S.stand_tall(CARDS, sc.frame_current, sc.frame_current)      # user 2026-12-04 (high angle 'changing perspectives'): the refs keep people facing the lens, round heads, full height
        PR.apply(pre, FOCUS)
        sc.render.filepath = os.path.join(OUT, f"{SEASON}_{pre}_{vname}.png")
        with bpy.context.temp_override(area=area, region=region):
            bpy.ops.render.opengl(write_still=True, view_context=True)
print("TERRAIN_OK", PIECE, SEASON)

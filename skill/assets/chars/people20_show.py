"""STEP 4b: draw the 20 (+ second outfits) of people20.py into their own scene "cast20" (made here; scenes light /
objects / Scene untouched), and grab them turned (viewport grabs, no renders) for the 360 sheets.
exec with the globals:
  DRAW = ["p20_tommy", ...]   draw these (each redrawn fresh: its old card in cast20 goes first)
  GRAB = "men" | "women"       grab that row at the 8 angles -> ours20/<row>_<angle>.png + ours20/<row>.json (crop boxes)
Men stand on z = 0, women on z = -20 (two rows, one camera per row). The sheet itself: people20_sheet.py (system Python)."""
import json, math, os, sys
import bpy
CHD = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "chars")
SK = os.path.join(CHD, "..", "..")
for p_ in (CHD, os.path.join(SK, "characters"), os.path.join(SK, "stage"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import importlib
import charkit as K; importlib.reload(K)
import cast as C
from cl_lib import hx4
P20 = os.path.join(CHD, "people20.py"); G = {"OUTFITS": C.OUTFITS}; exec(open(P20, encoding="utf-8").read(), G)
KITS, ROWS = G["KITS"], {"men": G["MEN"], "women": G["WOMEN"]}
ANGLES = (0, 45, 90, 135, 180, -135, -90, -45)
GAP = 0.35      # air between two people (card units)
OUT = os.path.join(CHD, "ours20"); os.makedirs(OUT, exist_ok=True)

home = bpy.context.window.scene
sc = bpy.data.scenes.get("cast20")
if sc is None:      # a plain sheet scene: flat light-blue world, the drawn colours as drawn (Standard view: a design sheet, not a place's look)
    sc = bpy.data.scenes.new("cast20"); sc.render.engine = "BLENDER_EEVEE"
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0
    w = bpy.data.worlds.new("cast20_world"); sc.world = w; nt = w.node_tree; nt.nodes["Background"].inputs[0].default_value = hx4("#9cc8ec"); nt.nodes["Background"].inputs[1].default_value = 1.0
    cd = bpy.data.cameras.new("cast20_cam"); cd.type = "ORTHO"; cam = bpy.data.objects.new("cast20_cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.rotation_euler = (math.radians(90), 0, 0)      # looks along +y: the cards' front (toon_bl: more negative y = nearer the lens)
bpy.context.window.scene = sc
row_of = lambda n: "men" if n in ROWS["men"] else "women"
ZROW = {"men": 0.0, "women": -20.0}


def cards():
    return [c for c in sc.collection.children if c.get("outfit")]


def drop(name):      # cast20's own card of this name only
    for c in [c for c in cards() if c.get("outfit") == name]:
        for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
        for ch in list(c.children_recursive) + [c]: bpy.data.collections.remove(ch)
    for o in [o for o in sc.objects if o.name.startswith(name + "_contact") or o.name.startswith(name + ".")]: bpy.data.objects.remove(o, do_unlink=True)


try:
    for name in globals().get("DRAW", []):
        drop(name)
        c = K.get(name, KITS[name], outfits=P20)
        r = c.root; k = getattr(c, "k", 1.0); r.scale = (k,) * 3
        row = ROWS[row_of(name)]; i = row.index(name)
        half = max(0.85, C.BUILD[C.OUTFITS[name].get("build", "adult")][3] / 2 / 1.06 + 0.5) * k
        r.location = (i * (2.1 + GAP), 0.0, -c.sole * k + ZROW[row_of(name)])      # fixed slots: a redraw never shifts the others
        r["half"] = half
        for o in c.coll.all_objects:      # their own drawn colours (stage.actor's rule, the people only)
            for sl in getattr(o, "material_slots", []):
                nt = sl.material.node_tree if sl.material else None
                n = nt.nodes.get("FLOOR") if nt else None
                if n:
                    n.inputs[0].default_value = 1.0
                    for e in nt.nodes:
                        if e.type == "EMISSION": e.inputs["Strength"].default_value = 1.0
        print("DRAWN", name)
    row = globals().get("GRAB")
    if row:
        mine = [c for c in cards() if row_of(c["outfit"]) == row]
        mine.sort(key=lambda c: ROWS[row].index(c["outfit"]))
        roots = [next(o for o in c.objects if o.type == "EMPTY") for c in mine]
        arms = [next(o for o in c.all_objects if o.type == "ARMATURE") for c in mine]
        slot = 2.1 + GAP; z0 = ZROW[row]; top = z0 + 3.8; bot = z0 - 0.15
        x0 = min(r.location.x for r in roots) - slot / 2; x1 = max(r.location.x for r in roots) + slot / 2
        W, H = x1 - x0, top - bot; cam = sc.camera
        cam.location = ((x0 + x1) / 2, -30.0, (top + bot) / 2); cam.data.ortho_scale = max(W, H); cam.data.clip_end = 100
        px_m = 200      # ~1/3 size (low-quality checks)
        sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(W * px_m), int(H * px_m), 100
        area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(rg for rg in area.regions if rg.type == "WINDOW")
        sp = area.spaces.active; sp.shading.type = "RENDERED"; sp.region_3d.view_perspective = "CAMERA"; sp.overlay.show_overlays = False
        for a in ANGLES:
            for ar in arms: ar["turn"] = float(a); ar.update_tag()
            bpy.context.view_layer.update()
            sc.render.filepath = os.path.join(OUT, f"{row}_{a}.png")
            with bpy.context.temp_override(area=area, region=region): bpy.ops.render.opengl(write_still=True, view_context=True)
        for ar in arms: ar["turn"] = 0.0
        json.dump({"angles": ANGLES, "people": [(c["outfit"], (r.location.x - slot / 2 - x0) / W, (r.location.x + slot / 2 - x0) / W) for c, r in zip(mine, roots)]},
                  open(os.path.join(OUT, f"{row}.json"), "w"))
        print("GRABBED", row, len(mine))
finally:
    bpy.context.window.scene = home

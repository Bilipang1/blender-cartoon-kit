"""WORLD (step 5, the world kit, last step; 2026-12-05): THE THREE LAYOUTS put together from the 12 pieces. No new
terrain feature lives here: the pieces build, this file only picks the place, the lens, the people and the preset.
    import world as W
    views = W.layout("road", "summer")              # A: the country road over hills, fields, far mountains
    views = W.layout("trench", "winter", "night")   # B: the trench LINE in no-man's-land
    views = W.layout("wood", "autumn")              # C: the wood edge on a slope with the stream
    -> [(name, cam xyz, aim xyz, lens mm)]; W.grab(season, ["road", "wood"]) = viewport grabs (no renders)
In the open Blender a whole layout takes 95-220 s: split it, one part a call: W.layout(name, season, part=k) for k in
range(W.PARTS[place]) (the last part draws the people). A and C share one place ("country" = the pieces' demo chain 1-11).

COMPOSITION (refs terrain/ref/layouts/, FEATURES_layouts.md):
  A road  (Cart 3.5 / Czech 7): a high lens (~7 m) behind the people on the road; the road = the LEADING LINE from the
          bottom up to the people and on into the fields / valley; layered forested hills, far ridges, verges, fences,
          poles, trees; the village lane joins from the left. People on the road, small, backs / 3/4 to the lens.
  B trench (Czech 22.6): a high oblique (~20 m) down the trench LINE: 4 copies of the approved bay (trench.demo(),
          linked copies, trench.py untouched) on a zig-zag, joined by nml's ground (nml.BAYS); the line runs as the
          diagonal from the bottom-left into the far ground, the wire belt + craters beside it, far wood + ridges;
          the people anchor the bottom-right corner behind the line (~4 % of the frame).
  C wood  (Czech 22.6 / 24.25, Sniper 30): a high-ish lens over the meadow, the stream across the middle with its
          birches, the wood edge + cliff A on the slope behind as a dark band, ridges over it; people on the near bank.
LIGHT: each layout's FITTING preset from the approved six AS IS (presets.py untouched), WHY in LAYOUTS[...]["why"];
grab(diag=True) = the world-haze DIAGNOSTIC (haze 60-700 m 0.6, edge_k 0.9, in memory only, as the pieces did).
PEOPLE (RESOURCE_PACK row 5 rules): charkit.get(name, KITS[name], outfits=people20.py, tag="tr_"+name), flat_head +
flat_body, LOCKED_TRACK to the lens, stand_tall after the camera, a REAL heading each (c.arm["turn"], + = toward the
frame's right, 180 = back to the lens), never cast.turn() / build(); winter = coats / cape."""
import importlib, math, os, sys
import bpy, mathutils
import numpy as np

TER = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
AS = os.path.join(TER, ".."); SK = os.path.join(AS, "..")
for p_ in (TER, os.path.join(AS, "light"), os.path.join(AS, "objects"), os.path.join(AS, "chars"), os.path.join(AS, "tex_pack"), os.path.join(SK, "world"),
           os.path.join(SK, "characters"), os.path.join(SK, "stage"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)

SUF = "@T"; OUT = os.path.join(TER, "world_ours"); REF = os.path.join(TER, "ref", "layouts")
DIAG = dict(haze_d=(60, 700, 0.6), edge_k=0.9)      # the world-haze diagnostic (memory only)
BAYS = [(-24.0, -9.0), (-8.0, -10.2), (8.0, -9.0), (24.0, -10.2)]      # the trench line: bay (0, 0)s 16 m apart (footprints +-7.6 m), zig-zag 1.2 m

# views: (name, cam (x, y, metres over the ground), aim (x, y, metres over the ground), lens mm)
LAYOUTS = dict(
    road=dict(place="country", preset="broken", ref="cart_3.5.jpg",
              why="Cart 3.5 (the composition ref): big white cumulus on a deep blue sky, a hard high sun = broken cloud",
              views=[("road", (0.0, 15.0, 8.0), (-80.0, 56.0, 8.0), 28)], focus=(-13.5, 26.8, 0.0),      # over the road where it turns west into the valley
              people=[("p20_tommy", (-12.6, 27.1), -155.0), ("p20_landgirl", (-13.9, 26.6), -165.0), ("p20_farmer", (-17.2, 26.3), 25.0)],
              winter=[("p20_tommy_coat", (-12.6, 27.1), -155.0), ("p20_munitions_coat", (-13.9, 26.6), -165.0), ("p20_poilu_coat", (-17.2, 26.3), 25.0)]),
    trench=dict(place="trench", preset="clear", ref="czech_22.6.jpg",
                why="Czech 22.6 (the defence-line ref): a clear high sun, crisp shadows, blue sky; nml was measured under it",
                views=[("trench", (-44.0, -34.0, 20.0), (4.0, -4.0, 0.0), 26)], focus=(-27.0, -23.0, 0.0),
                people=[("p20_tommy", (-27.6, -23.0), 60.0), ("p20_sepoy", (-26.3, -23.5), -115.0)],
                winter=[("p20_tommy_coat", (-27.6, -23.0), 60.0), ("p20_sepoy_coat", (-26.3, -23.5), -115.0)]),
    wood=dict(place="country", preset="clear", ref="czech_24.25.jpg",
              why="Czech 22.6 / 24.25 + train 16 (the wood-edge refs): clear sun, a blue sky, crisp shade at the wood foot",
              views=[("wood", (29.5, 11.0, 8.0), (22.0, 55.0, 0.0), 24)], focus=(28.5, 27.9, 0.0),
              people=[("p20_nurse", (27.8, 27.6), 115.0), ("p20_poilu", (29.2, 28.1), -70.0)],
              winter=[("p20_nurse_cape", (27.8, 27.6), 115.0), ("p20_poilu_coat", (29.2, 28.1), -70.0)]),
)
LANE = False
PARTS = dict(country=5, trench=3)      # build steps per place (each under ~2 min in the open Blender); the last = the people
CARDS = globals().get("CARDS", {})      # survives importlib.reload(world): the drawn people (python card objects) of each layout


def _m(name):
    m = importlib.import_module(name); importlib.reload(m); return m


def clear():
    """the "terrain" scene only (its objects, its people's collections, its own material copies), a fresh lens"""
    sc = bpy.data.scenes.get("terrain") or bpy.data.scenes.new("terrain")
    bpy.context.window.scene = sc
    for c in list(sc.collection.children):
        for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
        for ch in list(c.children_recursive) + [c]:
            if ch.name in bpy.data.collections: bpy.data.collections.remove(ch)
    for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in [m for m in bpy.data.materials if m.name.endswith(SUF) or m.name.startswith("tg_")]: bpy.data.materials.remove(m)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 34      # ~1/3 size checks
    cd = bpy.data.cameras.new("terrainCam"); cam = bpy.data.objects.new("terrainCam", cd); sc.collection.objects.link(cam); sc.camera = cam; cd.clip_end = 7000.0
    CARDS.clear()
    return sc


def _g():
    return bpy.context.scene.objects["tg_field"]


def ground_z(x, y):
    """the place's ground under (x, y): nml's torn mesh inside its zone, else the field (roads / water beds included)"""
    g = _g()
    if g["terrain"].get("nml_bays"):
        NML = sys.modules["nml"]; x0, y0, x1, y1 = NML.ZONE
        if x0 < x < x1 and y0 < y < y1: return float(NML.z_at(x, y)[0])
    FG = sys.modules["field_ground"]; return float(FG.z_at(g, x, y))


def views(name):
    """the layout's lenses with real heights: [(name, cam xyz, aim xyz, lens)]"""
    out = []
    for vn, (cx, cy, ch), (ax, ay, ah), lens in LAYOUTS[name]["views"]:
        out.append((vn, (cx, cy, ground_z(cx, cy) + ch), (ax, ay, ground_z(ax, ay) + ah), lens))
    return out


# ---------------------------------------------------------------- the places
def country(season, part):
    """the pieces' demo place (pieces 1-11) in 4 calls + the layouts' lens meadows"""
    if part == 0: clear(); return _m("trees").demo(season)      # 1-7: field, relief + forest, ridges, road, grass, fields, trees
    g = _g()
    if part == 1:                                                  # 8-9: water, rocks
        made = _m("water").build(g, season); return made + _m("rocks_place").build(g, season)
    if part == 2: return _m("bounds").build_demo(g, season)        # 10: hedges, walls, fences, poles
    if part == 3:                                                  # 11: the village lane (LANE: off, neither lens sees it: it runs west at y -15) + each lens's near meadow (piece 5 by water.py's helper)
        made = _m("lane").build_demo(g, season) if LANE else []; WA = sys.modules["water"]
        for nm, L in LAYOUTS.items():
            if L["place"] != "country": continue
            for vn, (cx, cy, ch), (ax, ay, ah), lens in L["views"]:
                d = math.hypot(ax - cx, ay - cy); k = min(1.0, ch * 1.4 / d)      # a high lens: the meadow round the frame's near ground
                c = (cx + (ax - cx) * k, cy + (ay - cy) * k); made += WA._bank_meadow(g, season, c, (ax, ay), f"tg_meadow_w_{vn}")
        return made
    raise ValueError(part)


def trench(season, part):
    """the trench line: the approved bay + linked copies along BAYS, nml's field / forest / ridges, then nml's torn ground
    joined to every bay (nml.BAYS), water, wire belt, debris, tufts, clods"""
    NML = importlib.import_module("nml")
    if part == 0:
        clear(); importlib.reload(NML)
        for mod in ("field_ground", "roads", "grass", "seasons"): _m(mod)
        FG, RL, RG = sys.modules["field_ground"], _m("relief"), _m("ridges")
        made, T = NML.place_trench(at=BAYS[0])
        for bx, by in BAYS[1:]:      # linked copies of the approved bay (one build: same meshes, same materials)
            cp = {}
            for o in made:
                c = o.copy(); cp[o] = c
                for col in o.users_collection: col.objects.link(c)
            for o, c in cp.items():
                if o.parent in cp: c.parent = cp[o.parent]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
                else: c.location.x += bx - BAYS[0][0]; c.location.y += by - BAYS[0][1]
            made += list(cp.values())
        L = LAYOUTS["trench"]; px, py = np.mean([p[1] for p in L["people"]], 0)
        g = FG.ground("tg_field", season=season, amp=NML.AMP, flat=[(px, py, 3.0)] + [(bx, by, 9.5) for bx, by in BAYS], relief=NML.NML_RELIEF, **NML.FIELD)
        g["terrain"]["nml_bays"] = 1
        return made + [g, RL.forest(g, near=175.0)] + RG.ridges(RG.DEMO_LAYERS, season, g=g)
    g = _g(); L = LAYOUTS["trench"]
    if part == 1:      # nml's placement params for the line (module state, set where they are used)
        px, py = np.mean([p[1] for p in L["people"]], 0)
        NML.BAYS = list(BAYS); NML.STAGE = (float(px), float(py)); NML.FEET = [(x, y, 0.45) for _, (x, y), _ in L["people"]]
        NML.LENSES = [(float(px), float(py)), (BAYS[0][0], BAYS[0][1] + 6.0), (BAYS[1][0], BAYS[1][1] + 6.0)]
        NML.DENSE = ((-34.0, 34.0), (-28.0, 12.0))      # the 0.12 m grid round the whole line (was the one bay's +-16 m)
        o, info = NML.torn(g, season, sys.modules["trench"])
        return [o] + NML.water(info, season) + NML.belt() + NML.debris(season) + NML.tufts(info, season) + NML.clods(info, season) + NML.wall_bits(info, season)
    raise ValueError(part)


# ---------------------------------------------------------------- the people
def people(name, season):
    """2-4 of the 37 where the layout puts them, a real heading each (winter: coats)"""
    C, S, K = _m("cast"), _m("stage"), _m("charkit")
    P20 = os.path.join(AS, "chars", "people20.py"); G = {"OUTFITS": C.OUTFITS}; exec(open(P20, encoding="utf-8").read(), G)
    L = LAYOUTS[name]; cam = bpy.context.scene.camera; out = []
    for cn in [c.name for c in bpy.data.collections if c.name.startswith(f"tr_{name}_")]:      # a redraw replaces the layout's people
        col = bpy.data.collections.get(cn)
        if col:
            for o in list(col.all_objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(col)
    for who, (x, y), turn in (L["winter"] if season == "winter" else L["people"]):
        c = K.get(who, G["KITS"][who], outfits=P20, tag=f"tr_{name}_{who}")      # own names per layout (cast20's cards clash)
        c.arm["turn"] = float(turn); c.arm.update_tag()
        r = c.root; k = S.HEAD_M * getattr(c, "k", 1.0); r.scale = (k,) * 3; r.location = (x, y, ground_z(x, y) - c.sole * k)
        t = r.constraints.new("LOCKED_TRACK"); t.target, t.track_axis, t.lock_axis = cam, "TRACK_NEGATIVE_Y", "LOCK_Z"
        S.shadow_body(c); S.M.set_face(c, "calm"); S.flat_head(c); S.flat_body(c)
        for o in c.coll.all_objects:      # their own drawn colours (stage.actor's rule, the people only)
            for sl in getattr(o, "material_slots", []):
                n = sl.material.node_tree.nodes.get("FLOOR") if sl.material and sl.material.node_tree else None
                if n:
                    n.inputs[0].default_value = 1.0
                    for e in sl.material.node_tree.nodes:
                        if e.type == "EMISSION": e.inputs["Strength"].default_value = 1.0
        out.append(c)
    CARDS[name] = out
    return out


def layout(name, season, preset=None, part=None):
    """build layout `name` in `season` (part=None: all of it; part=k: one step, see PARTS) -> its lenses"""
    L = LAYOUTS[name]; place = L["place"]; n = PARTS[place]
    for k in (range(n) if part is None else [part]):
        if k < n - 1: (country if place == "country" else trench)(season, k)
        else:
            people(name, season); PR = _m("presets"); PR.TAG = "terrain_light"
            print("WORLD own materials", PR.localize(bpy.context.scene, SUF))
    if preset: L["preset_now"] = preset
    return views(name)


def grab(season, names, diag=False, out=OUT, presets=None):
    """viewport grabs (render.opengl of the viewport, no renders) of each layout's lenses under its preset as-is, or the
    world-haze diagnostic; the other layouts' people hidden"""
    PR = _m("presets"); PR.TAG = "terrain_light"; S = sys.modules["stage"]
    sc = bpy.context.scene; cam = sc.camera; cd = cam.data
    area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(r for r in area.regions if r.type == "WINDOW")
    sp = area.spaces.active; sp.shading.type = "RENDERED"; sp.region_3d.view_perspective = "CAMERA"; sp.overlay.show_overlays = False
    files = []
    for name in names:
        L = LAYOUTS[name]; pre = (presets or {}).get(name) or L.get("preset_now") or L["preset"]
        for other, cards in CARDS.items():
            for c in cards: c.coll.hide_viewport = other != name
        os.makedirs(os.path.join(out, name), exist_ok=True)
        for vn, loc, aim, lens in views(name):
            cam.location = loc; cam.rotation_euler = (mathutils.Vector(aim) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
            bpy.context.view_layer.update()
            S.stand_tall(CARDS.get(name, []), sc.frame_current, sc.frame_current)
            keep = PR.PRESETS[pre]
            if diag: PR.PRESETS[pre] = dict(keep, **DIAG)
            try: PR.apply(pre, L["focus"])
            finally: PR.PRESETS[pre] = keep
            f = os.path.join(out, name, f"{season}_{pre}_{vn}{'_diag' if diag else ''}.png"); sc.render.filepath = f
            with bpy.context.temp_override(area=area, region=region):
                bpy.ops.render.opengl(write_still=True, view_context=True)
            files.append(f)
    return files

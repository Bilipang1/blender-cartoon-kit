"""STEP 3: SKIES + DAYLIGHT PRESETS for the pack (clear, broken, overcast, golden, evening, night), built on step 1's
causes (study/FLAT_FINDINGS.md). They sit BESIDE the approved outdoor_time() presets of world/parts.py (untouched).
User 2026-12-04 ("yes to all"): the new presets may darken the frame edges, add falloff from the one source and tint
the whole frame with the hour.

WHY A LIGHT FIELD. The pack's drawn props and the people are self-lit (FLOOR = emission: their tones are drawn by N.L
toward a fixed direction), so a lamp cannot give them falloff or an hour. Every material in the scene therefore reads
ONE shared node group, "pack_light" (rebuilt by each preset, so one call changes the whole place):
  Field  = the light pool round the subject (1 at the subject, edge_k far off: cause 1) x cloud shade (broken cloud)
  Tint   = the hour's colour on drawn things: lit_tint on their lit side, shade_tint (blue-violet) on their shade side
  Haze   = the far air in the hour's colour (cause 5: far things in big simple shapes), by distance from the lens
Drawn materials: colour x Tint x Field, then haze; their N.L is re-aimed at the preset's sun (drawn tones and real
shadows agree). Lit (Principled) materials: base colour x Field, then haze (the real sun + sky fill tint them).
People: their own colours x the hour's person tint x LIFT (they stay a step brighter: approved rule), no field.
Plus: one sun (or moon) placed against the LENS, a painted sky (gradient in 4 steps, clouds by cover), the people's
spot pools at golden/evening/night (approved SPOT rule), warm lamp pools at night.
    import presets as PR; PR.apply("golden", focus=(0, 0.3, 0), lamps=[(1.8, 0.8, 0.9)])"""
import math, os, sys
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "light")
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
from cl_lib import hx, hx4

OLD_TO_LIGHT = Vector((-0.46, -0.59, 0.67)).normalized()      # drawn.py / show.py's sun: the drawn tones are re-aimed from it

# az = the sun's direction round the subject seen from the lens: 0 = straight behind the subject (backlight), 90 = from
# the frame's right side, 180 = behind the lens. elev = degrees above the horizon.
PRESETS = dict(
    clear=dict(az=115, elev=48, sun=3.6, sun_c="#ffe6c0", soft=2.0, fill=0.22, fill_c="#8cb0ff", shade=("#5e6cc8", 0.5),
               sky=("#2e5fae", "#5890d0", "#98c0e6", "#d4e6f4"), glow="#fff4dc", glow_amt=0.15, cover=0.2, cl="#ffffff", belly="#c4d0ea", seen=1.25,
               lit_tint="#fff6ea", shade_tint="#c4d0ff", edge_k=0.48, r=(2.0, 7.5), cloud_k=1.0, near=0.6,
               haze="#b8d4f0", haze_d=(14, 70, 0.45), person=("#ffffff", 1.12), spot=None),
    broken=dict(az=100, elev=44, sun=3.8, sun_c="#ffe8c8", soft=2.0, fill=0.27, fill_c="#88aaf4", shade=("#5a6ad0", 0.55),
                sky=("#2460c0", "#4a8ade", "#94c0ec", "#d4e8f4"), glow="#fff4e0", glow_amt=0.12, cover=0.5, cl="#ffffff", belly="#97a7c6", seen=1.25,
                lit_tint="#fff4e6", shade_tint="#c2ccf8", edge_k=0.55, r=(2.0, 8.0), cloud_k=0.45, cloud=(0.09, 0.6), near=0.66,
                haze="#b4c8e4", haze_d=(14, 70, 0.45), person=("#ffffff", 1.12), spot=None),
    overcast=dict(az=150, elev=62, sun=0.8, sun_c="#f8eedc", soft=25.0, fill=0.5, fill_c="#a2b6e4", shade=("#7a86b8", 0.3),
                  sky=("#6a7ea0", "#8696b2", "#a4b0c2", "#bcc4ce"), glow="#e4e4e2", glow_amt=0.1, cover=0.88, cl="#d0d4da", belly="#8c94a2", seen=0.9,
                  lit_tint="#f8f0e2", shade_tint="#ccd6ee", edge_k=0.75, r=(4.0, 14.0), cloud_k=1.0, near=0.85,
                  haze="#b8c2d0", haze_d=(14, 70, 0.35), person=("#f6f6f6", 1.12), spot=None),
    golden=dict(az=62, elev=13, sun=3.2, sun_c="#ffc888", soft=2.0, fill=0.5, fill_c="#7c80f4", shade=("#6a68b4", 0.4),
                sky=("#3c6cc0", "#86a8d8", "#f0c898", "#ffb070"), glow="#ffcc80", glow_amt=0.35, cover=0.3, cl="#fff0d8", belly="#c09aa8", seen=1.25,
                lit_tint="#ffdcae", shade_tint="#b8b2ec", edge_k=0.6, r=(2.5, 10.0), cloud_k=1.0, near=0.7,
                haze="#f0c8a0", haze_d=(12, 60, 0.5), person=("#fff0e0", 1.15), spot=("#ffe6c8", 1700)),
    evening=dict(az=24, elev=8, sun=2.8, sun_c="#ffb060", soft=2.0, fill=1.0, fill_c="#6c78f4", shade=("#6a5cc0", 0.3),
                 sky=("#3a44b0", "#7048a8", "#d0607e", "#f48a5a"), glow="#ffb060", glow_amt=0.5, cover=0.35, cl="#ffb894", belly="#7a5898", seen=1.25,
                 lit_tint="#ffbe90", shade_tint="#a296e6", edge_k=0.6, r=(2.5, 9.0), cloud_k=1.0, near=0.8,
                 haze="#d898a8", haze_d=(10, 55, 0.55), person=("#ffe8dc", 1.18), spot=("#ffd0a0", 1700)),
    night=dict(az=30, elev=32, sun=1.3, sun_c="#9eacff", soft=1.0, fill=0.45, fill_c="#6f84f0", shade=("#36449c", 0.3),
               sky=("#101a58", "#2a3586", "#5c62a6", "#9a80a6"), glow="#8c9ce8", glow_amt=0.3, cover=0.3, cl="#6a76b4", belly="#2a3270", seen=1.25, stars=True,
               lit_tint="#aebcff", shade_tint="#7f8ad8", edge_k=0.5, r=(2.5, 8.0), cloud_k=1.0,
               haze="#39468f", haze_d=(10, 50, 0.55), person=("#e2e6ff", 1.2), spot=("#ffd9a8", 1300),
               lamp_c="#ffa24a", lamp_k=1.7, lamp_r=2.4),
)
# BRIGHTNESS (user 2026-12-04: "the images are still looking a bit dark", picked "lift the presets"): the scene's
# exposure per preset, measured against REF_TARGETS luma (was -0.2 on all: every preset 0.03-0.09 under the refs).
# Brightness only: hues, skies, tints and the finish stay as approved. Skies inherit it through light_of().
EXPO = dict(clear=0.42, broken=0.6, overcast=0.2, golden=0.3, evening=0.7, night=0.33)
for _k, _v in EXPO.items(): PRESETS[_k]["expo"] = _v
TAG = "pack_light"


def _sun_dir(cam, focus, az, elev):
    """the direction TO the sun: az round the subject measured from the lens (0 = behind the subject)"""
    f = Vector(focus) - cam.matrix_world.translation; f.z = 0; f.normalize()      # lens -> subject on the ground
    h = Matrix.Rotation(math.radians(az), 3, "Z") @ f                                # az 0 = along f (behind the subject)
    e = math.radians(elev); return (h * math.cos(e) + Vector((0, 0, math.sin(e)))).normalized()


def _math(N, L, op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L.new(v, n.inputs[i])
    return n.outputs[0]


def _ramp(N, L, v, lo, hi, a=0.0, b=1.0):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi
    r.inputs["To Min"].default_value = a; r.inputs["To Max"].default_value = b; L.new(v, r.inputs["Value"]); return r.outputs[0]


def _mixc(N, L, f, a, b, blend="MIX"):
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = blend
    for k, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, str): x.inputs[k].default_value = hx4(v)
        elif isinstance(v, (int, float)): x.inputs[k].default_value = v
        elif isinstance(v, tuple): x.inputs[k].default_value = v
        else: L.new(v, x.inputs[k])
    return x.outputs[2]


def _group(p, focus, lamps, pools=()):
    """(re)build the shared light field for preset p"""
    g = bpy.data.node_groups.get(TAG) or bpy.data.node_groups.new(TAG, "ShaderNodeTree")
    have = {i.name for i in g.interface.items_tree}
    if "NL" not in have: g.interface.new_socket("NL", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 1.0
    for n_, t_ in (("Field", "NodeSocketFloat"), ("Tint", "NodeSocketColor"), ("Haze", "NodeSocketFloat"), ("HazeCol", "NodeSocketColor"), ("ShadeF", "NodeSocketFloat"), ("ShadeCol", "NodeSocketColor")):
        if n_ not in have: g.interface.new_socket(n_, in_out="OUTPUT", socket_type=t_)
    N, L = g.nodes, g.links
    for n in list(N): N.remove(n)
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    pos = N.new("ShaderNodeNewGeometry").outputs["Position"]
    dist = N.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"; L.new(pos, dist.inputs[0]); dist.inputs[1].default_value = (focus[0], focus[1], 0.0)
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(pos, sx.inputs[0])
    flat = N.new("ShaderNodeCombineXYZ"); L.new(sx.outputs["X"], flat.inputs["X"]); L.new(sx.outputs["Y"], flat.inputs["Y"])      # ground distance (height does not leave the pool)
    d2 = N.new("ShaderNodeVectorMath"); d2.operation = "DISTANCE"; L.new(flat.outputs[0], d2.inputs[0]); d2.inputs[1].default_value = (focus[0], focus[1], 0.0)
    d = d2.outputs["Value"]
    field = _ramp(N, L, d, p["r"][0], p["r"][1], 1.0, p["edge_k"])                  # cause 1: falloff away from the subject
    if p.get("cloud"):                                                               # broken cloud: soft shade patches, the subject kept in sun
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = p["cloud"][0]; nz.inputs["Detail"].default_value = 1.0; L.new(flat.outputs[0], nz.inputs["Vector"])
        lo = 0.5 + (0.5 - p["cloud"][1]) * 0.35
        sh = _math(N, L, "MULTIPLY", _ramp(N, L, nz.outputs["Fac"], lo - 0.03, lo + 0.03), _ramp(N, L, d, p["r"][0] * 0.6, p["r"][0] * 1.3))
        field = _math(N, L, "MULTIPLY", field, _ramp(N, L, sh, 0.0, 1.0, 1.0, p["cloud_k"]))
    tint = _mixc(N, L, _ramp(N, L, gi.outputs["NL"], -0.05, 0.25), p["shade_tint"], p["lit_tint"])
    for lp in lamps:                                                                  # night: warm pools round the lamps
        ld = N.new("ShaderNodeVectorMath"); ld.operation = "DISTANCE"; L.new(pos, ld.inputs[0]); ld.inputs[1].default_value = tuple(lp)
        pool = _ramp(N, L, ld.outputs["Value"], 0.2, p.get("lamp_r", 3.0), p.get("lamp_k", 1.0), 0.0)
        field = _math(N, L, "ADD", field, pool)
        tint = _mixc(N, L, _math(N, L, "MINIMUM", pool, 0.85), tint, p.get("lamp_c", "#ffa24a"))
    cam = N.new("ShaderNodeCameraData")
    if p.get("near", 1.0) < 1.0:      # the ground between the lens and the subject a step darker (refs: dark near, lit subject, paler far)
        dz = (Vector(focus) - bpy.context.scene.camera.matrix_world.translation).length
        field = _math(N, L, "MULTIPLY", field, _ramp(N, L, cam.outputs["View Z Depth"], dz - 3.2, dz - 1.2, p["near"], 1.0))
    c0 = bpy.context.scene.camera.matrix_world.translation; fh = Vector((focus[0], focus[1], 1.45)); df = (fh - c0).normalized(); dzf = (fh - c0).length
    vd = N.new("ShaderNodeVectorMath"); vd.operation = "SUBTRACT"; L.new(pos, vd.inputs[0]); vd.inputs[1].default_value = tuple(c0)
    vn = N.new("ShaderNodeVectorMath"); vn.operation = "NORMALIZE"; L.new(vd.outputs[0], vn.inputs[0])
    vc = N.new("ShaderNodeVectorMath"); vc.operation = "DOT_PRODUCT"; L.new(vn.outputs[0], vc.inputs[0]); vc.inputs[1].default_value = tuple(df)
    behind = _math(N, L, "MULTIPLY", _ramp(N, L, vc.outputs["Value"], math.cos(math.radians(20)), math.cos(math.radians(9))), _ramp(N, L, cam.outputs["View Z Depth"], dzf + 0.5, dzf + 1.5))
    field = _math(N, L, "MULTIPLY", field, _ramp(N, L, behind, 0.0, 1.0, 1.0, p.get("bg_k", 0.84)))      # finding 2 (user's "why don't they stand out"): the place right behind the heads a step darker
    haze = _ramp(N, L, cam.outputs["View Distance"], p["haze_d"][0], p["haze_d"][1], 0.0, p["haze_d"][2])
    rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = hx4(p["haze"])
    # PAINTED SHADE on lit surfaces (the refs' shade is blue-violet even on warm ground; red dirt x blue fill came out
    # maroon): how much light a white surface gets here (sun + its shadow + sky), and where that is the shade level the
    # surface colour turns toward the preset's shade colour before it is lit.
    sh_hex, sh_k = p.get("shade", ("#5a6ad0", 0.0))
    fl_lum = sum(w * c for w, c in zip((0.2126, 0.7152, 0.0722), hx(p["fill_c"]))) * p["fill"]
    lit_lum = p["sun"] * math.sin(math.radians(p["elev"])) / math.pi + fl_lum
    wd = N.new("ShaderNodeBsdfDiffuse"); wd.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = N.new("ShaderNodeShaderToRGB"); L.new(wd.outputs[0], s2r.inputs[0])
    bw = N.new("ShaderNodeRGBToBW"); L.new(s2r.outputs["Color"], bw.inputs[0])
    shf = _ramp(N, L, bw.outputs[0], fl_lum * 1.25, fl_lum + (lit_lum - fl_lum) * 0.45, sh_k, 0.0)
    for q in pools:      # the people's warm pools are lit ground: no painted shade in them (evening: the warm spot on blue-shaded dirt read as a lavender puddle)
        pd = N.new("ShaderNodeVectorMath"); pd.operation = "DISTANCE"; L.new(flat.outputs[0], pd.inputs[0]); pd.inputs[1].default_value = (q[0], q[1], 0.0)
        shf = _math(N, L, "MULTIPLY", shf, _ramp(N, L, pd.outputs["Value"], 0.45, 1.3))
    src = N.new("ShaderNodeRGB"); src.outputs[0].default_value = hx4(sh_hex)
    L.new(shf, go.inputs["ShadeF"]); L.new(src.outputs[0], go.inputs["ShadeCol"])
    L.new(field, go.inputs["Field"]); L.new(tint, go.inputs["Tint"]); L.new(haze, go.inputs["Haze"]); L.new(rgb.outputs[0], go.inputs["HazeCol"])
    return g


def _people_mats():
    out = set()
    for c in bpy.data.collections:
        if c.get("outfit"):
            for o in c.all_objects:
                for s in getattr(o, "material_slots", []):
                    if s.material: out.add(s.material)
    return out


def _scene_mats(sc):
    return {sl.material for o in sc.objects for sl in getattr(o, "material_slots", []) if sl.material}


def unwire(m):
    """take the light field back out of a material (its look as the object file made it): the pack mixes and the
    group go, the original colour goes back to where it went, the drawn N.L back to the drawn light"""
    if not m.node_tree: return
    N, L = m.node_tree.nodes, m.node_tree.links
    for n in N:
        if n.get("pack_aim"): n.inputs[1].default_value = OLD_TO_LIGHT; del n["pack_aim"]
    for n in [n for n in N if n.name.startswith("PACK_PERSON")]:
        src = n.inputs[6].links[0].from_socket if n.inputs[6].links else None
        for l in list(n.outputs[2].links):
            to = l.to_socket; L.remove(l)
            if src: L.new(src, to)
            else: to.default_value = n.inputs[6].default_value[:]
        N.remove(n)
    for gn in [n for n in N if n.name.startswith("PACK_FIELD")]:
        pack, todo = set(), [gn]
        while todo:      # every mix fed (directly or down the chain) by the group is the field's
            x = todo.pop()
            for o in x.outputs:
                for l in o.links:
                    if l.to_node.type == "MIX" and l.to_node not in pack: pack.add(l.to_node); todo.append(l.to_node)
        def carried(x):      # the colour the mix carries (the linked input that is not the group's)
            for i in (6, 7):
                if x.inputs[i].links and x.inputs[i].links[0].from_node != gn: return x.inputs[i]
            return x.inputs[6]
        for last in [x for x in pack if any(l.to_node not in pack for l in x.outputs[2].links)]:
            sk = carried(last)
            while sk.links and sk.links[0].from_node in pack: sk = carried(sk.links[0].from_node)
            src = sk.links[0].from_socket if sk.links else None
            for l in [l for l in last.outputs[2].links if l.to_node not in pack]:
                to = l.to_socket; L.remove(l)
                if src: L.new(src, to)
                else: to.default_value = sk.default_value[:]
        for x in pack: N.remove(x)
        N.remove(gn)
    if TAG in m: del m[TAG]


def unwire_all():
    for m in bpy.data.materials:
        if m.get(TAG) or (m.node_tree and any(n.name.startswith(("PACK_FIELD", "PACK_PERSON")) for n in m.node_tree.nodes)): unwire(m)


def localize(sc, suffix="@L"):
    """the test scene's own copies of every material (the objects scene and the pack files share the originals)"""
    copies = {}
    for o in sc.objects:
        for i, sl in enumerate(getattr(o, "material_slots", [])):
            m = sl.material
            if not m or m.name.endswith(suffix): continue
            if m.name not in copies:
                c = bpy.data.materials.get(m.name + suffix) or m.copy(); c.name = m.name + suffix; copies[m.name] = c
            if sl.link == "OBJECT": sl.material = copies[m.name]
            else: o.data.materials[i] = copies[m.name]
    return len(copies)


def _wire(g, to_sun):
    """every material OF THIS SCENE reads the field once (idempotent); drawn N.L re-aimed at the sun every call"""
    people = _people_mats()
    for m in _scene_mats(bpy.context.scene):
        if not m.node_tree or m.name.startswith(("air", "shadow_body", "pack_")) or any(k in m.name for k in ("_lit", "flame", "glow")): continue      # a lamp's own light keeps its colour (the night lantern came out blue-dim)
        N, L = m.node_tree.nodes, m.node_tree.links
        for n in N:      # re-aim drawn tones: a Normal . (fixed vector) node whose vector is the old drawn light
            if n.type == "VECTOR_MATH" and n.operation == "DOT_PRODUCT" and n.inputs[0].links and n.inputs[0].links[0].from_node.type == "NEW_GEOMETRY" \
                    and not n.inputs[1].links:
                v = Vector(n.inputs[1].default_value)
                if v.length > 0.5 and (v.normalized() - OLD_TO_LIGHT).length < 0.05 or n.get("pack_aim"):
                    n["pack_aim"] = 1; n.inputs[1].default_value = to_sun
        if m.get(TAG): continue
        fl = N.get("FLOOR")
        if m in people:
            for e in [n for n in N if n.type == "EMISSION"]:
                src = e.inputs["Color"].links[0].from_socket if e.inputs["Color"].links else None
                x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.name = "PACK_PERSON"; x.inputs[0].default_value = 1.0
                if src: L.new(src, x.inputs[6])
                else: x.inputs[6].default_value = e.inputs["Color"].default_value[:]
                L.new(x.outputs[2], e.inputs["Color"])
            m[TAG] = 1; continue
        gn = N.new("ShaderNodeGroup"); gn.node_tree = g; gn.name = "PACK_FIELD"
        if fl:      # drawn: the colour that feeds both the emission and the diffuse
            ems = [n for n in N if n.type == "EMISSION" and n.inputs["Color"].links]
            if not ems: continue
            src = ems[0].inputs["Color"].links[0].from_socket
            aim = next((n for n in N if n.get("pack_aim")), None)
            if aim: L.new(aim.outputs["Value"], gn.inputs["NL"])
            c = _mixc(N, L, 1.0, src, gn.outputs["Tint"], "MULTIPLY")
            c = _mixc(N, L, gn.outputs["Field"], (0, 0, 0, 1), c)      # x Field (factor 1 = the colour itself)
            c = _mixc(N, L, gn.outputs["Haze"], c, gn.outputs["HazeCol"])
            for l in [l for l in L if l.from_socket == src and l.to_node.type in ("EMISSION", "BSDF_DIFFUSE")]:
                to = l.to_socket; L.remove(l); L.new(c, to)
        else:
            bs = next((n for n in N if n.type == "BSDF_PRINCIPLED"), None)
            if not bs: continue
            bc = bs.inputs["Base Color"]
            src = bc.links[0].from_socket if bc.links else tuple(bc.default_value)
            src = _mixc(N, L, gn.outputs["ShadeF"], src, gn.outputs["ShadeCol"])      # the painted shade colour
            c = _mixc(N, L, gn.outputs["Field"], (0, 0, 0, 1), src)
            c = _mixc(N, L, gn.outputs["Haze"], c, gn.outputs["HazeCol"])
            L.new(c, bc)
        m[TAG] = 1


def _person_tint(p):
    col, lift = p["person"]
    for m in _people_mats():
        for n in m.node_tree.nodes:
            if n.name.startswith("PACK_PERSON"): n.inputs[7].default_value = tuple(v * lift for v in hx4(col)[:3]) + (1.0,)


def _sky(p, to_sun):
    """the painted sky: 4 steps horizon -> top, a glow toward the sun, cartoon clouds by cover, stars at night; light
    rays get the fill colour (shade = clean blue-violet), the lens gets the sky."""
    w = bpy.data.worlds.get(TAG) or bpy.data.worlds.new(TAG); w.use_nodes = True; bpy.context.scene.world = w
    N, L = w.node_tree.nodes, w.node_tree.links
    for n in list(N): N.remove(n)
    D = N.new("ShaderNodeTexCoord").outputs["Generated"]; sep = N.new("ShaderNodeSeparateXYZ"); L.new(D, sep.inputs[0]); z = sep.outputs["Z"]
    grad = N.new("ShaderNodeValToRGB"); el = grad.color_ramp.elements; top, mid, low, hor = p["sky"]
    el[0].position, el[0].color = 0.0, hx4(hor); el[1].position, el[1].color = 1.0, hx4(top); el.new(0.14).color = hx4(low); el.new(0.40).color = hx4(mid)
    L.new(_math(N, L, "POWER", _math(N, L, "MAXIMUM", z, 0.0), 0.5), grad.inputs["Fac"])
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"; dv.inputs[1].default_value = to_sun; L.new(D, dv.inputs[0])
    glow = _math(N, L, "MULTIPLY", _math(N, L, "POWER", _math(N, L, "MAXIMUM", dv.outputs["Value"], 0.0), 4.0), p["glow_amt"])
    sky = _mixc(N, L, glow, grad.outputs["Color"], p["glow"])
    k = _math(N, L, "ADD", _math(N, L, "MAXIMUM", z, 0.0), 0.12)
    cu = N.new("ShaderNodeCombineXYZ"); L.new(_math(N, L, "DIVIDE", sep.outputs["X"], k), cu.inputs["X"]); L.new(_math(N, L, "DIVIDE", sep.outputs["Y"], k), cu.inputs["Y"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.55; nz.inputs["Detail"].default_value = 5.0; nz.inputs["Roughness"].default_value = 0.55; L.new(cu.outputs[0], nz.inputs["Vector"])
    lo = 0.5 + (0.5 - p["cover"]) * 0.45
    cut = _ramp(N, L, nz.outputs["Fac"], lo - 0.03, lo + 0.03)
    belly = _ramp(N, L, nz.outputs["Fac"], lo, lo + 0.15)
    fade = _ramp(N, L, z, 0.02, 0.2)
    cloud = _mixc(N, L, _math(N, L, "MINIMUM", _math(N, L, "MULTIPLY", glow, 2.0), 1.0), _mixc(N, L, belly, p["belly"], p["cl"]), p["glow"])
    sky = _mixc(N, L, _math(N, L, "MULTIPLY", cut, fade), sky, cloud)
    if p.get("stars"):
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260.0; L.new(D, vo.inputs["Vector"])
        star = _math(N, L, "MULTIPLY", _math(N, L, "LESS_THAN", vo.outputs["Distance"], 0.05), _math(N, L, "MULTIPLY", _math(N, L, "GREATER_THAN", vo.outputs["Color"], 0.7), fade))
        sky = _mixc(N, L, _math(N, L, "MULTIPLY", star, _math(N, L, "SUBTRACT", 1.0, cut)), sky, "#e8eeff")
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader"); out = N.new("ShaderNodeOutputWorld")
    lit = N.new("ShaderNodeBackground"); L.new(_mixc(N, L, 0.85, sky, p["fill_c"]), lit.inputs["Color"]); lit.inputs["Strength"].default_value = p["fill"]
    seen = N.new("ShaderNodeBackground"); L.new(sky, seen.inputs["Color"]); seen.inputs["Strength"].default_value = p["seen"]
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(lit.outputs[0], mx.inputs[1]); L.new(seen.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return w


def finish(sc, sat=1.0, sharp=0.45, vig=0.2):      # sat 1.16 before AgX doubled the frame's saturation (clear 0.57 -> 0.84): AgX MHC already carries the grade
    """the look skill's finish (6) + grade saturation (4) as the scene's compositor, so the viewport grabs carry it:
    saturation, unsharp on the frame, a soft vignette (darker corners)."""
    g = bpy.data.node_groups.get("pack_finish") or bpy.data.node_groups.new("pack_finish", "CompositorNodeTree")
    N, L = g.nodes, g.links
    for n in list(N): N.remove(n)
    if not g.interface.items_tree:
        g.interface.new_socket("Image", in_out="INPUT", socket_type="NodeSocketColor"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    hs = N.new("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = sat; L.new(gi.outputs[0], hs.inputs["Image"])
    fl = N.new("CompositorNodeFilter"); fl.inputs["Factor"].default_value = sharp; fl.inputs["Type"].default_value = "Diamond Sharpen"; L.new(hs.outputs[0], fl.inputs["Image"])
    el = N.new("CompositorNodeEllipseMask"); el.inputs["Size"].default_value = (0.95, 0.75)
    bl = N.new("CompositorNodeBlur"); bl.inputs["Size"].default_value = (300, 300); L.new(el.outputs[0], bl.inputs["Image"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = vig
    L.new(fl.outputs[0], mx.inputs[6]); L.new(bl.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], go.inputs[0])
    sc.compositing_node_group = g


def apply(name, focus=(0.0, 0.0, 0.0), lamps=(), sky=None):
    """set preset `name` on the current scene (re-runnable: the last preset's lights go first). sky = one of
    skies.SKIES: its world, lit by the light preset that sky names (name is then ignored)"""
    if sky:
        import skies as SK; p = SK.light_of(sky)
    else: p = PRESETS[name]
    sc = bpy.context.scene; cam = sc.camera
    for o in [o for o in sc.objects if o.get(TAG) or (o.type == "LIGHT" and o.data.type == "SUN")]: bpy.data.objects.remove(o, do_unlink=True)
    to_sun = _sun_dir(cam, focus, p["az"], p["elev"])
    d = bpy.data.lights.new("pack_sun", "SUN"); d.energy = p["sun"]; d.color = hx(p["sun_c"]); d.angle = math.radians(p["soft"])
    s = bpy.data.objects.new("pack_sun", d); sc.collection.objects.link(s); s[TAG] = 1; s.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    (SK.build(sky, p, to_sun) if sky else _sky(p, to_sun)); finish(sc); sc.view_settings.exposure = p.get("expo", -0.2)
    pools = [o.matrix_world.translation.copy() for o in sc.objects if o.name.endswith(".head") and o.matrix_world.translation.length > 0.01] if p.get("spot") else []
    _wire(_group(p, focus, lamps if p.get("lamp_c") else (), pools), to_sun); _person_tint(p)
    if p.get("spot"):
        sys.path.insert(0, os.path.join(HERE, "..", "..", "world")); import parts as P
        n0 = set(sc.objects.keys()); P._hero_spots(sc, cam, *p["spot"])
        for k in set(sc.objects.keys()) - n0:
            sc.objects[k][TAG] = 1
            if sc.objects[k].type == "LIGHT": sc.objects[k].data.use_shadow = False      # the overhead pool's shadow of the shadow body was a black blob at the feet; the sun gives the floor shadow
    if p.get("lamp_c"):
        for i, lp in enumerate(lamps):
            ld = bpy.data.lights.new(f"pack_lamp{i}", "POINT"); ld.energy = 420; ld.color = hx(p["lamp_c"]); ld.shadow_soft_size = 0.05
            lo = bpy.data.objects.new(f"pack_lamp{i}", ld); sc.collection.objects.link(lo); lo.location = lp; lo[TAG] = 1
    try:
        sys.path.insert(0, os.path.join(HERE, "..", "..", "characters")); import cast as C; C.match_light(sc, cam)      # the people's drawn shade away from the sun
    except Exception as e: print("NOTE match_light", e)
    print("PRESET", name, "sun", [round(v, 2) for v in to_sun])
    return to_sun

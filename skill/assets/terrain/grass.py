"""TERRAIN 5: GRASS + FLOWERS + TUFTS (step 5, the world kit; user 2026-12-05 "Do better. But will do" = piece 4 passes,
piece 5 GO, the bar raised: the first sheet at the refs' level). The living cover on field_ground's ground (pieces 1-4):
blades, leafy rosettes, flowers and tufts as GEOMETRY near the lenses, the same meadow as PAINT on the ground past them.
    import field_ground as FG, roads as RD, grass as GR
    g = FG.ground(...); RD.road(g, ..., verges=0)        # verges=0: the road verge is grass's (piece 4's own verge tufts off)
    GR.lush(g)                                           # wet low ground / bank crests from the relief (attributes)
    GR.meadow(g, centre=(1, 14), radius=55, density=1.0, season=None, seed=5, keep_off=[(x, y, r)],
              lenses=[(x, y, aim_x, aim_y, half_angle_deg), ...], fall=10.0, flowers=True)
              # blades + rosettes + verge carpet + flowers in drifts (+ autumn leaves on the grass; winter: dry stalks +
              # twig bushes only); lenses = the film's camera ground spots (+ their view wedges: geometry only where seen)
The ground's own material calls GR.paint() (field_ground.ground_mat): the far meadow. demo(season) = roads.demo + this.

FEATURE LIST (refs zoomed 4x: Czech 0.5 / 3 / 5 / 20 / 21.5 / 22.5 summer, 26 / 33 / 38 / 57 autumn, Sniper 32 / 44 winter,
Cart 4.5 verge; crops in terrain/ref/grass/, measured with tones.py shade / mid / lit):
  [1] TUFTS (Czech 3 shoulder, 20 near, 0.5): separate clumps of 8-18 thin tapered blades fanning out of one root, 15-35
      cm (a third to a half of a head), ~1.2 cm wide, straight-ish, tips curving out; root dark green, body mid, tips lit
      lime; on the gravel shoulder each tuft stands alone 0.3-0.6 m apart, into the field they close up.
  [2] VERGE (Czech 5 left, 33 / 38 both sides, 57): a 1-1.5 m strip beside the road of DENSE long thin blades (30-45 cm)
      COMBED over toward the road, the floor hidden, pale lime-yellow lit tops (Czech 33 #5d7529 / #96a43c / #a4b045),
      a dark band at the root line along the gravel, blades hanging over the gravel edge; ragged, never a ruled hedge.
  [3] FIELD (Czech 20 / 3): a LEAFY CARPET: low rosettes of rounded leaves (clover / plantain, 10-20 cm across) packed
      with tufts between, lit lime tops and DARK gaps (Czech 20 mid field #2a2a24 / #84a240 / #a3c252: high local
      contrast); the floor shows only as the dark gaps.
  [4] FLOWERS (Czech 3 / 20 / 21.5 / 22.5): round heads 3-6 cm on thin stalks 20-40 cm (daisy white with a yellow eye,
      poppy red, cornflower blue, buttercup yellow), in DRIFTS of one colour a few metres across, densest along a field's
      edge (Czech 20: a band at the far edge; Czech 3: beside the verge), none in most of the field.
  [5] FAR (Czech 22.5 / 21.5 from above, 3 far fields): the same bright green with a fine DARK SPECKLE at every distance
      (each plant's shade side, ~3-5 px dots on screen) + lit lime specks + flower dots in drifts; patches a step
      lighter / deeper KEEP the speckle (Czech 22.5 far field #4c7226 / #7eaa47 / #8bb64d); never a smooth flat area,
      never a line where the blades stop.
  [6] SLOPE + WET (knowledge, the refs are flat): steep faces shorter + sparser blades; bank crests rough tussocks;
      wet low ground (ditch, stream bed) lusher, taller, a step deeper green.
  [7] AUTUMN (Czech 26 / 33 / 38 / 57): the verge stays LUSH GREEN (lit tops a warmer lime), fallen orange / red /
      yellow leaves lying ON the grass, a few yellow + white flowers, some yellowed clumps in the field.
  [8] WINTER (Sniper 32 / 44): clean snow; only a few dry stalks and small bare twig bushes (0.3-0.6 m, dark brown-grey,
      ~1 per 20-100 m2) poking through, a few more at the road's edge.
  [9] SPRING (ref found 2026-12-05: "Russia Guarded an Empty Lawn" 5.2 s = terrain/ref/trees/lawn_5.jpg, the lawn strip
      bottom right: a DULL early-spring olive, shade #50601c / mid #60712a-#677730 / lit #798945, pale melt patches):
      the grass + its paint take that olive (seasons `lawn` tint); flowers (white daisies, yellow dandelions, blue
      speedwell, many) and shorter grass stay knowledge (lawn_5 shows none).
BUILT AS: geometry = 20 drawn prototypes (4 tufts, 3 combed carpet patches of 70 fine blades, 2 short fill, 2 rosettes,
2 dry stalks, a twig bush, 3 flowers + a daisy on stalks taller than the tufts, 2 LOD tufts past 12 m; blades =
parts.meadow's blade: tapered, curving over, dark root, pale tip) instanced by Geometry Nodes (Instance on Points) on
points scattered in Python by the masks above: density x min(1, fall / d) from the nearest LENS (upright clumps then
cover a constant share of the frame; r1's (fall/d)^2 left the mid field bare), only inside each lens's view wedge past
8 m, clumps up to 1.9x bigger far off; the ROAD's bed (bare) / shoulder (single tufts) / verge (combed carpet toward the
road) from roads' centre lines; slope / wet / crest from the ground grid (lush()); keep_off + the worn spots. The clumps'
cover goes back on the ground as attribute "mead": the paint darkens the floor there (`floor`) = the dark gaps.
The blades are LIT like the ground (Principled + field_ground.light_out: the presets' field, painted shade, haze, real sun
shadows), each face doubled with a custom normal leaning UP (backface culling: the light field's painted shade measures
with the surface normal: sideways blade normals went shade-blue), and cast NO shadow (the prototypes' flag: a dense carpet
shadowing itself went shade-blue too); their body colour IS the ground's own patch colour at the spot (field_ground.
patches) x `blade` body: blades and paint are one field. Flowers = drawn heads (FLOOR, own colour per instance) on lit
stalks. PAINT (paint(), in the ground's material): one ragged tuft mark per voronoi cell (warped by a noise) in 3 distance
layers (0.45 / 1.4 / 4.5 m cells, a few px each on screen; r5 a cut noise clustered into camouflage, r1 round dots read
as polka dots), a few lit specks, flower dots in drifts, wet ground deeper (`lush`), spring olive (`lawn`), off the forest
canopy and the worn dirt.
MEASURED (show_terrain clear; grabs grass_ours/, world-haze diagnostic grass_ours/diag_world/; richness = LC (mean |luma -
3x3 blur| x 1000) / ED (% Sobel > 0.1) at our grab's pixel scale, refs resized to it): summer feet LC 48 / ED 16 vs Czech 5
40 / 19, verge 63 / 28 vs Czech 3 43 / 28, mid-field 85 / 45 vs Czech 20 32 / 15 (theirs soft: DOF) and Czech 3 far field
58 / 42, far valley floor 34 / 19 vs Czech 22.5 29 / 19 (piece 4: 13.5 / 4.9 = "plain from above"); mid-field tones
#2f5716 / #87ae4b / #9bb962 vs Czech 20 #252227 / #839e3d / #a5bf4c, valley #407522 / #85b04e / #9cbf6a vs Czech 22.5
#182e2f / #78a343 / #8ab54d. Autumn verge 48 / 22 vs Czech 33 / 38 20-26 / 2-7 (busier), field (wide) 47 / 25 vs Czech 26
19 / 8 (busier), #768339 vs #5d7933. Winter mid-field 15 / 6 vs Sniper 44 18 / 9. Spring verge (as-is) mid #656f26 vs
lawn_5 #687731, LC 56 / 26 vs 46 / 30. Regressions: roads, forest band, ridges, hill crowns identical to piece 4; the
grass beside the road (stage 0.85-1, 0.52-0.57) summer #6a923a -> #618a2d, autumn #6d7a3b -> #677638 (the new verge
carpet + its dark floor where piece 4 had paint / dry blades), winter #b6c1d3 unchanged. look_check 52 flags on 14 stills
(piece 4: 52), same kinds; the wide lens's p10 / luma now inside the refs' range.
FIX ROUND (coordinator, 3 offs at 4x): (1) blades in the people's shadow measured navy #14296b (the light field's
painted shade mixes a fixed blue into the base; on the dark roots a navy): SHADE_HUE keep after the light -> the verge in
shade a dark green (shadow tone #436837; Czech 57 grass in the tank's shadow #3b540e / #49660c). (2) mid distance calmed
past ~5 m (CALM: shallower floor gaps, roots only a step under the body, less value jitter; rosettes fade past 5 m;
autumn's nearest paint layer x0.35): summer mid-field LC 85 / ED 45 -> 48 / 26 (Czech 20 44 / 25; same box 51 / 25),
autumn field 47 / 25 -> 26 / 7 (Czech 26 19 / 8), autumn verge (pure verge box) 19 / 2 (Czech 33 20 / 2); feet + verge
near unchanged in look (summer feet 50 / 17 vs Czech 5 40 / 19, verge 54 / 23 vs Czech 3 43 / 28). (3) far marks =
upright dashes (one per world cell, the shape along the lens's ground direction, dark base + light top third): valley
37 / 20 vs Czech 22.5 29 / 19. Flower heads = 5-petal cups, daisies flat stars (_cup)."""
import json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise, kdtree

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons
import field_ground as FG

OLD_TO_LIGHT = tuple(Vector((-0.46, -0.59, 0.67)).normalized())      # = presets.OLD_TO_LIGHT (drawn heads)
_m, _step, _noise = FG._m, FG._step, FG._noise
VERGE_W = dict(road=1.3, track=1.1, path=0.45, trail=0.0)      # the uncut strip beside each kind of way (m)
# paint layers: (cells a metre, (in from, in full, out from, out gone) by view distance in m): each cell a few px on screen
LAYERS = ((2.2, (10.0, 18.0, 45.0, 70.0)), (0.7, (40.0, 60.0, 120.0, 170.0)), (0.22, (110.0, 160.0, 1e5, 2e5)))      # lint:ok  (fix round: each window nearer, so a dash is >= 2 px wide in the valley lens)
CALM = (0.55, 0.45, 0.5)      # fix round, past ~15 m from the lens: how much shallower the floor's dark gaps / the blades' dark roots / the clumps' value jitter get (Czech 20's soft mid field)
SHADE_HUE = 0.75      # fix round: share of the blade's OWN (hazed) hue at the lit brightness after the light (in shade the light field's painted shade turned the dark roots navy #14296b; Czech 57 grass in shade #3b540e / #49660c)


# ---------------------------------------------------------------- node helpers
def _mix(N, L, f, a, b):
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"
    for s_, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
        if isinstance(v, (int, float)): s_.default_value = v
        elif isinstance(v, str): s_.default_value = hx4(v)
        elif isinstance(v, tuple): s_.default_value = v      # lint:ok (a linear colour)
        else: L.new(v, s_)
    return x.outputs[2]


def _ss(N, L, v, lo, hi):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi
    L.new(v, r.inputs["Value"]); return r.outputs[0]


def _vec(N, L, op, a, b):
    v = N.new("ShaderNodeVectorMath"); v.operation = op
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): v.inputs["Scale"].default_value = x
        elif isinstance(x, tuple): v.inputs[i].default_value = x      # lint:ok
        else: L.new(x, v.inputs["Scale"] if op == "SCALE" and i == 1 else v.inputs[i])
    return v.outputs[0]


def _att(N, name, kind="GEOMETRY"):
    a = N.new("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = kind; return a.outputs


def _vor(N, L, vec, scale):
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale; L.new(vec, vo.inputs["Vector"])
    cs = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cs.inputs[0]); return vo.outputs["Distance"], cs.outputs


# ---------------------------------------------------------------- PAINT (the far meadow, inside field_ground's material)
def paint(N, L, pos, s, col, worn=None):
    """field_ground.ground_mat's last colour step: wet low ground deeper (attribute "lush" from lush()), then the meadow
    speckle in 3 distance layers (dark plant shades + lit specks + flower dots in drifts), off the forest canopy and the
    worn dirt. Winter (paint None): the ground as it was."""
    if s.get("lawn"):      # spring (lawn_5 ref): the whole grass a duller early-spring olive; the worn dirt keeps its own colour
        lw_ = _vec(N, L, "MULTIPLY", col, tuple(s["lawn"]))
        col = _mix(N, L, worn, lw_, col) if worn is not None else lw_
    if s.get("lush"):
        mult, k = s["lush"]
        col = _mix(N, L, _m(N, L, "MULTIPLY", _att(N, "lush")["Fac"], k), col, _vec(N, L, "MULTIPLY", col, tuple(mult)))
    if not s.get("paint"): return col
    dk, lite, lk, amt = s["paint"]
    d = N.new("ShaderNodeCameraData").outputs["View Distance"]
    calm = _ss(N, L, d, 5.0, 15.0)      # fix round: 0 at the feet -> 1 past ~15 m (mid-field LC 85 vs Czech 20 44: dark gaps too dark + too many)
    if s.get("floor"):      # the FLOOR under the near blades (attribute "mead" = their cover, written by meadow()): the dark gaps between plants, shallower from ~5 m out
        fk_ = _m(N, L, "MULTIPLY", _m(N, L, "MINIMUM", _m(N, L, "MULTIPLY", _att(N, "mead")["Fac"], 1.3), 1.0), _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", calm, CALM[0])))
        col = _mix(N, L, fk_, col, _vec(N, L, "MULTIPLY", col, tuple(s["floor"])))
    geo = N.new("ShaderNodeNewGeometry"); ic = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Incoming"], ic.inputs[0])
    fw = N.new("ShaderNodeCombineXYZ"); L.new(_m(N, L, "MULTIPLY", ic.outputs["X"], -1.0), fw.inputs["X"]); L.new(_m(N, L, "MULTIPLY", ic.outputs["Y"], -1.0), fw.inputs["Y"])
    fwd = _vec(N, L, "NORMALIZE", fw.outputs[0], None)      # along the ground away from the lens (= up on screen)
    sd = N.new("ShaderNodeCombineXYZ"); fs = N.new("ShaderNodeSeparateXYZ"); L.new(fwd, fs.inputs[0])
    L.new(_m(N, L, "MULTIPLY", fs.outputs["Y"], -1.0), sd.inputs["X"]); L.new(fs.outputs["X"], sd.inputs["Y"]); side = sd.outputs[0]
    amt = amt if isinstance(amt, (tuple, list)) else (amt,) * len(LAYERS)      # one amount, or one per layer (autumn: the nearest calmer, Czech 26)
    keep = _m(N, L, "SUBTRACT", 1.0, _step(N, L, _att(N, "forest")["Fac"], 0.45, 0.65))      # never on the painted forest canopy
    if worn is not None: keep = _m(N, L, "MULTIPLY", keep, _m(N, L, "SUBTRACT", 1.0, worn))
    fl, fk = s.get("flowers") or (), s.get("fl", 0.0)
    if fl and fk:      # DRIFTS: patches ~8-15 m, one colour each (a slower noise picks it)
        drift = _ss(N, L, _noise(N, L, pos, 0.07, 2.0), 0.55, 0.63)
        pick = _noise(N, L, _vec(N, L, "ADD", pos, (31.7, 11.3, 0.0)), 0.035, 1.0)      # lint:ok
        fcol = fl[0]
        for i, c in enumerate(fl[1:], 1): fcol = _mix(N, L, _m(N, L, "GREATER_THAN", pick, 0.38 + 0.24 * i / len(fl)), fcol, c)
        fden = min(0.5, 0.3 * fk)
    for (sc_, (a, b, c, e)), ak in zip(LAYERS, amt):
        w = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _step(N, L, d, a, b), _m(N, L, "SUBTRACT", 1.0, _step(N, L, d, c, e))), _m(N, L, "MULTIPLY", keep, ak))
        # ONE TUFT MARK PER CELL, evenly scattered like Czech 22.5's field (r1: round voronoi dots = polka dots; r5: a cut
        # noise = camouflage blotches; fix round: round blobs -> UPRIGHT DASHES): the cells stay in world space (no swim
        # when the lens moves), only each mark's shape is laid along the lens's ground direction: a thin ellipse ~0.25 x
        # 0.85 cell, foreshortened it stands taller than wide on screen; its far half (up on screen) a light stroke,
        # its near half the darker base. Most cells carry one.
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc_ * 2.5; nz.inputs["Detail"].default_value = 1.0; L.new(pos, nz.inputs["Vector"])
        wp = _vec(N, L, "ADD", pos, _vec(N, L, "SCALE", _vec(N, L, "SUBTRACT", nz.outputs["Color"], (0.5, 0.5, 0.5)), 0.25 / sc_))      # lint:ok
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = sc_; L.new(wp, vo.inputs["Vector"])
        vd = vo.outputs["Distance"]; vc = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], vc.inputs[0]); vc = vc.outputs
        o = _vec(N, L, "SUBTRACT", wp, vo.outputs["Position"])      # metres from the cell's point (Position is in the input's space)
        u, v = P._dot(N, L, o, side), P._dot(N, L, o, fwd)
        e = _m(N, L, "ADD", _m(N, L, "POWER", _m(N, L, "DIVIDE", u, 0.1 / sc_), 2.0), _m(N, L, "POWER", _m(N, L, "DIVIDE", v, 0.5 / sc_), 2.0))
        mk = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", e, 1.0), _m(N, L, "LESS_THAN", vc[0], 0.8)), w)
        top = _m(N, L, "GREATER_THAN", v, 0.15 / sc_)      # the top ~third a light stroke, the rest the dark base (Czech 22.5: mostly dark dashes)
        col = _mix(N, L, _m(N, L, "MULTIPLY", mk, _m(N, L, "SUBTRACT", 1.0, top)), col, _vec(N, L, "MULTIPLY", col, tuple(dk)))
        col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", mk, top), lk), col, lite)
        if fl and fk:
            fm = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "GREATER_THAN", vc[1], 1.0 - fden), _m(N, L, "LESS_THAN", vd, 0.24)), _m(N, L, "MULTIPLY", w, drift))
            col = _mix(N, L, fm, col, fcol)
    return col


# ---------------------------------------------------------------- materials
def blade_mat(name, s, fixed=None):
    """the blades' / leaves' / stalks' material: LIT like the ground (Principled + field_ground.light_out, the ground's
    normal from the instance + a little of the blade's own), body = the ground's patch colour at the spot (fixed = (lit,
    shade) for dry stalks instead), dark root -> body -> pale tip by the prototype's "h", per-clump value "tv", "dry" clumps"""
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; m.use_backface_culling = True      # two-sided by geometry (_two_sided)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.9; b.inputs["Specular IOR Level"].default_value = 0.2      # matte (look 2)
    geo = N.new("ShaderNodeNewGeometry"); h = _att(N, "h")["Fac"]
    if fixed:
        c = _mix(N, L, _ss(N, L, h, 0.0, 0.75), fixed[1], fixed[0])
        s = dict(s, cool=None, gain=1.0)      # dry stalks in snow: never re-hued blue, never the snow's gain
        tvk = _att(N, "tv", "INSTANCER")["Fac"]
    else:
        root, tip, tk, bk = s["blade"]
        body = _vec(N, L, "MULTIPLY", FG.patches(N, L, geo.outputs["Position"], s), tuple(bk))      # the ground's patch colour a step deeper + more saturated (Czech 20 mid field #839e3d vs our ground #92b35c)
        if s.get("lawn"): body = _vec(N, L, "MULTIPLY", body, tuple(s["lawn"]))      # the paint's spring lawn tint, the same on the blades
        calm = _ss(N, L, N.new("ShaderNodeCameraData").outputs["View Distance"], 5.0, 15.0)
        rt = _mix(N, L, _m(N, L, "MULTIPLY", calm, CALM[1]), root, _vec(N, L, "SCALE", body, 0.8))      # past ~15 m the root only a step under the body: soft clumps, not dark holes
        c = _mix(N, L, _ss(N, L, h, 0.05, 0.6), rt, body)
        c = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, h, 0.55, 1.0), tk), c, tip)
        if s.get("dry_blade"):      # yellowed clumps: their own dry colour, a darker root
            dr = s["dry_blade"][0]; dc = _mix(N, L, _ss(N, L, h, 0.0, 0.6), _hexv(dr, 0.5) + (1.0,), dr)
            c = _mix(N, L, _att(N, "dry", "INSTANCER")["Fac"], c, dc)
        tvk = _m(N, L, "MULTIPLY", _att(N, "tv", "INSTANCER")["Fac"], _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", calm, CALM[2])))
    c = _vec(N, L, "SCALE", c, _m(N, L, "ADD", tvk, 1.0))
    nrm = _vec(N, L, "NORMALIZE", _vec(N, L, "ADD", _att(N, "gn", "INSTANCER")["Vector"], _vec(N, L, "SCALE", geo.outputs["Normal"], 0.45)), None)
    L.new(nrm, b.inputs["Normal"]); L.new(c, b.inputs["Base Color"])
    em = FG.light_out(N, L, b, s, normal=nrm)
    # SHADE HUE KEEP: after the light, the blade keeps SHADE_HUE of its own colour's hue (hazed like the ground) at the lit
    # brightness: in shade it darkens and cools a little, never turns navy (the light field's painted shade mixes a fixed
    # blue into the base colour: on the light ground a lavender, on the dark roots a navy)
    import ridges as RG
    fg = N.new("ShaderNodeGroup"); fg.node_tree = RG._field(); fg.name = "BLADE_FIELD"      # NOT "PACK_FIELD": presets' unwire never takes it apart
    own = _mix(N, L, fg.outputs["Haze"], c, fg.outputs["HazeCol"])
    lit = em.inputs["Color"].links[0].from_socket
    l1, l0 = N.new("ShaderNodeRGBToBW"), N.new("ShaderNodeRGBToBW"); L.new(lit, l1.inputs[0]); L.new(own, l0.inputs[0])
    rh = _vec(N, L, "SCALE", own, _m(N, L, "DIVIDE", l1.outputs[0], _m(N, L, "MAXIMUM", l0.outputs[0], 1e-3)))
    L.new(_mix(N, L, SHADE_HUE, lit, rh), em.inputs["Color"])
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(em.outputs[0], out.inputs["Surface"])
    return m


def _hexv(hexc, k):
    """a screen hex x k as a linear colour tuple (a darker shade of it)"""
    c = hx4(hexc); return (c[0] * k, c[1] * k, c[2] * k)      # linear


def head_mat(name, fixed=None):
    """flower heads: DRAWN like the props (FLOOR switch: the light field tints them), 2 tones by N.L toward the house's
    drawn light, the colour per instance ("fc") or fixed (the daisy's eye)"""
    import relief as RL
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry"); nl = P._dot(N, L, geo.outputs["Normal"], OLD_TO_LIGHT)
    if fixed: fc, sh = fixed, "#%02x%02x%02x" % tuple(int(v * 0.7) for v in bytes.fromhex(fixed[1:]))
    else: fc = _att(N, "fc", "INSTANCER")["Color"]; sh = _vec(N, L, "SCALE", fc, 0.62)
    c, _ = RL._tone(N, L, nl, sh, fc, -0.1, 0.4)
    d, e, mx, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(c, d.inputs["Color"]); L.new(c, e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- the prototypes (metres, root at the origin)
class _B:
    def __init__(self): self.V, self.F, self.H, self.M = [], [], [], []


def _blade(B, ox, oy, a, h, w, lean, mi=0, h0=0.0, oz=0.0, seg=4):
    """parts.meadow's blade: tapers to a point, curves over more toward the tip (lean = tip reach / height)"""
    ca, sa = math.cos(a), math.sin(a); k = len(B.V)
    for i in range(seg + 1):
        t = i / seg; ww = w * (1 - t) ** 0.8; bend = lean * h * t * t
        cx, cy, cz = ox + ca * bend, oy + sa * bend, oz + h * t * (1 - 0.25 * lean * t)
        if i < seg: B.V += [(cx - sa * ww, cy + ca * ww, cz), (cx + sa * ww, cy - ca * ww, cz)]; B.H += [h0 + (1 - h0) * t] * 2
        else: B.V.append((cx, cy, cz)); B.H.append(1.0)
    for i in range(seg - 1): q = k + 2 * i; B.F.append((q, q + 1, q + 3, q + 2)); B.M.append(mi)
    q = k + 2 * (seg - 1); B.F.append((q, q + 1, q + 2)); B.M.append(mi)
    return (ox + ca * lean * h, oy + sa * lean * h, oz + h * (1 - 0.25 * lean))      # the tip


def _leaf(B, a, l, w, tilt, ox=0.0, oy=0.0, mi=0, n=4):
    """a rounded leaf (clover / plantain) rising from the rosette's heart at `tilt`, drooping at the tip"""
    ca, sa = math.cos(a), math.sin(a); st, ct = math.sin(tilt), math.cos(tilt); k = len(B.V)
    for i in range(n + 1):
        s_ = i / n; r = l * s_; z = r * st * (1 - 0.6 * s_); al = r * ct; cx, cy = ox + al * ca, oy + al * sa; hh = 0.3 + 0.6 * s_
        if 0 < i < n:
            hw = w * math.sin(math.pi * s_) ** 0.6; B.V += [(cx - sa * hw, cy + ca * hw, z), (cx + sa * hw, cy - ca * hw, z)]; B.H += [hh, hh]
        else: B.V.append((cx, cy, z)); B.H.append(hh)
    B.F.append((k, k + 2, k + 1)); B.M.append(mi)
    for i in range(1, n - 1): q = k + 1 + 2 * (i - 1); B.F.append((q, q + 1, q + 3, q + 2)); B.M.append(mi)
    q = k + 1 + 2 * (n - 2); B.F.append((q, q + 1, q + 2)); B.M.append(mi)


def _two_sided(B, mis=(0, 3)):
    """each blade / leaf face doubled with its own verts, the copy facing the other way: with backface culling on, every
    side the lens sees is a front face, so its custom normal (leaning up, _proto_coll) is never flipped to point down"""
    for f, mi in list(zip(B.F, B.M)):
        if mi not in mis: continue
        k = len(B.V); B.V += [B.V[i] for i in f]; B.H += [B.H[i] for i in f]
        B.F.append(tuple(k + j for j in reversed(range(len(f))))); B.M.append(mi)


def _cup(B, c, r, mi, rise=0.55, n=10):
    """a flower head: a 5-petal cup (rise 0.55: poppy / buttercup) or a flat star (rise ~0.1: daisy), opening upward:
    from the side a cup, from above a star (fix round: plain balls read as beads)"""
    k = len(B.V); B.V.append((c[0], c[1], c[2] - r * 0.2)); B.H.append(1.0)
    for i in range(n):
        a = i * 2 * math.pi / n; rr = r if i % 2 == 0 else r * 0.55
        B.V.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + r * rise * (1.0 if i % 2 == 0 else 0.7))); B.H.append(1.0)
    for i in range(n): B.F.append((k, k + 1 + i, k + 1 + (i + 1) % n)); B.M.append(mi)


def _ball(B, c, r, sz, mi):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); k = len(B.V)
    for v in bm.verts: B.V.append((c[0] + v.co.x * r, c[1] + v.co.y * r, c[2] + v.co.z * r * sz)); B.H.append(1.0)
    for f in bm.faces: B.F.append(tuple(k + v.index for v in f.verts)); B.M.append(mi)
    bm.free()


def _protos(rnd):
    """-> [(name, builder)] in KIND order (Pick Instance index)"""
    out = []
    def tuft(nb, tall, spread=0.03):
        B = _B()
        for _ in range(nb):
            _blade(B, rnd.gauss(0, spread), rnd.gauss(0, spread), rnd.uniform(0, 6.283), tall * rnd.uniform(0.55, 1.0), rnd.uniform(0.011, 0.016), rnd.uniform(0.18, 0.75))
        return B
    def carpet(nb, tall, half=0.19):
        B = _B()
        for _ in range(nb):      # combed: every blade leans toward +x (the instance turns it toward the road), +-30 deg
            _blade(B, rnd.uniform(-half, half), rnd.uniform(-half, half), rnd.gauss(0.0, 0.5), tall * rnd.uniform(0.6, 1.0), rnd.uniform(0.007, 0.011), rnd.uniform(0.45, 1.05), h0=0.3)      # r1 44 x 1-1.4 cm from the root: busier + darker than Czech 33 / 38 verges (a soft fine fur)
        return B
    def rosette(nl):
        B = _B(); a0 = rnd.uniform(0, 6.283)
        for i in range(nl):
            _leaf(B, a0 + i * 6.283 / nl + rnd.uniform(-0.3, 0.3), rnd.uniform(0.055, 0.1), rnd.uniform(0.022, 0.034), rnd.uniform(0.25, 0.75))
        for i in range(3): _leaf(B, rnd.uniform(0, 6.283), 0.05, 0.022, 1.0, mi=0)      # a few younger leaves standing up in the heart
        return B
    def stalk(ns):
        B = _B()
        for _ in range(ns):
            a = rnd.uniform(0, 6.283); hh = rnd.uniform(0.25, 0.5); ln = rnd.uniform(0.08, 0.35); ox, oy = rnd.gauss(0, 0.03), rnd.gauss(0, 0.03)
            tp = _blade(B, ox, oy, a, hh, 0.004, ln, mi=3); _blade(B, ox, oy, a + 1.5708, hh, 0.004, ln, mi=3)
            _ball(B, tp, 0.009, 2.4, 3)      # a dry seed head
        return B
    def twig():
        B = _B()
        for i in range(8):
            a = i * 0.785 + rnd.uniform(-0.3, 0.3); hh = rnd.uniform(0.3, 0.55); ln = rnd.uniform(0.25, 0.6)
            for da in (0.0, 1.5708): _blade(B, 0.0, 0.0, a + da, hh, 0.007, ln, mi=3, seg=3)
            t = rnd.uniform(0.4, 0.7); bx, by, bz = math.cos(a) * ln * hh * t * t, math.sin(a) * ln * hh * t * t, hh * t * (1 - 0.25 * ln * t)
            for da in (0.0, 1.5708): _blade(B, bx, by, a + rnd.choice((-0.7, 0.7)) + da, hh * 0.4, 0.004, 0.7, mi=3, oz=bz, seg=3)
        return B
    def flower(hh, r, sz=0.8, daisy=False):
        B = _B(); a = rnd.uniform(0, 6.283)
        tp = _blade(B, 0.0, 0.0, a, hh, 0.0045, 0.08, h0=0.25); _blade(B, 0.0, 0.0, a + 1.5708, hh, 0.0045, 0.08, h0=0.25)
        for i in range(2): _leaf(B, a + 1.2 + i * 3.14, 0.06, 0.016, 0.5)      # two small leaves at the foot
        _cup(B, tp, r * 1.2, 1, 0.12 if daisy else 0.55)
        if daisy: _ball(B, (tp[0], tp[1], tp[2] + r * 0.1), r * 0.36, 0.6, 2)      # the yellow eye in the middle
        return B
    for i, (nb, tl) in enumerate(((13, 0.3), (16, 0.34), (18, 0.26), (11, 0.22))): out.append((f"tuft{i}", tuft(nb, tl)))      # 0-3
    for i in range(3): out.append((f"carpet{i}", carpet(70, 0.44)))                                                         # 4-6
    for i in range(2): out.append((f"short{i}", tuft(11, 0.14, 0.02)))                                                       # 7-8
    out += [("rosette0", rosette(7)), ("rosette1", rosette(9))]                                                              # 9-10
    out += [("stalk0", stalk(5)), ("stalk1", stalk(7)), ("twig0", twig())]                                                   # 11-13
    out += [(f"flower{i}", flower(hh, r)) for i, (hh, r) in enumerate(((0.38, 0.034), (0.48, 0.04), (0.58, 0.046)))]           # 14-16: heads stand ABOVE the 0.3 m tufts (r1 0.22-0.4 m hid in them), 7-9 cm (Czech 3: 3-5 px at our grab size)
    out.append(("daisy0", flower(0.46, 0.048, 0.55, True)))                                                                   # 17
    def far(nb):      # LOD past ~12 m: fewer, chunkier, more upright 3-segment blades (a spiky clump read at 3-8 px: Czech 20's mid field)
        B = _B()
        for _ in range(nb): _blade(B, rnd.gauss(0, 0.04), rnd.gauss(0, 0.04), rnd.uniform(0, 6.283), 0.32 * rnd.uniform(0.6, 1.0), rnd.uniform(0.028, 0.038), rnd.uniform(0.1, 0.45), seg=3)
        return B
    out += [("far0", far(6)), ("far1", far(8))]                                                                              # 18-19
    return out


KIND = dict(tuft=(0, 1, 2, 3), carpet=(4, 5, 6), short=(7, 8), rosette=(9, 10), stalk=(11, 12), twig=(13,), flower=(14, 15, 16), daisy=(17,), far=(18, 19))
AREA = np.array([0.05] * 4 + [0.06] * 3 + [0.02] * 2 + [0.035] * 2 + [0.0] * 7 + [0.05] * 2)      # lint:ok  (m2 of floor a clump covers, per kind: the floor's dark gaps)


# ---------------------------------------------------------------- the ground grid: z, normal, wet low ground, crests
def _grid(g):
    me = g.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    ny = int(np.argmax(co[:, 0] != co[0, 0])); nx = n // ny
    if ny < 2 or nx * ny != n: raise ValueError("grass: the ground is not field_ground's grid")
    return co[::ny, 0].copy(), co[:ny, 1].copy(), co[:, 2].reshape(nx, ny).copy()


def _bilin(xs, ys, A, X, Y):
    i = np.clip(np.searchsorted(xs, X) - 1, 0, len(xs) - 2); j = np.clip(np.searchsorted(ys, Y) - 1, 0, len(ys) - 2)
    tx = np.clip((X - xs[i]) / (xs[i + 1] - xs[i]), 0, 1); ty = np.clip((Y - ys[j]) / (ys[j + 1] - ys[j]), 0, 1)
    return A[i, j] * (1 - tx) * (1 - ty) + A[i + 1, j] * tx * (1 - ty) + A[i, j + 1] * (1 - tx) * ty + A[i + 1, j + 1] * tx * ty


def _box(A, k):
    for ax in (0, 1):
        p = np.pad(A, [(k, k) if a == ax else (0, 0) for a in (0, 1)], mode="edge"); c = np.cumsum(p, axis=ax); c = np.insert(c, 0, 0.0, axis=ax); n = A.shape[ax]
        A = (np.take(c, np.arange(2 * k + 1, 2 * k + 1 + n), axis=ax) - np.take(c, np.arange(n), axis=ax)) / (2 * k + 1)
    return A


def lush(g, k=6, wet=(0.04, 0.3), crest=(0.06, 0.3)):
    """WET LOW GROUND + BANK CRESTS from the ground as it is now (after roads levelled it): the height under the mean of
    the +-k cells round it (0.5 m cells near: +-3 m = a ditch; 6 m far: +-36 m = the stream bed) -> attributes "lush"
    (0..1, the paint + the blades: deeper, taller) and "crest" (0..1, tussocks). -> (lush, crest) grids"""
    xs, ys, Z = _grid(g); c = _box(Z, k) - Z
    lu = np.clip((c - wet[0]) / wet[1], 0, 1); cr = np.clip((-c - crest[0]) / crest[1], 0, 1)
    me = g.data
    for nm, a in (("lush", lu), ("crest", cr)):
        at = me.attributes.get(nm) or me.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", a.astype(np.float32).ravel())
    me.update(); return lu, cr


def _roadside(t, X, Y):
    """per point: e = metres outside the nearest way's edge (< 0 = on it), (ux, uy) = toward its centre line, its verge width"""
    E = np.full(len(X), 1e9); UX, UY, VW = np.zeros(len(X)), np.zeros(len(X)), np.zeros(len(X))
    for r in json.loads(t.get("roads") or "[]"):
        P_ = np.array([r["x"], r["y"]]).T; H = np.array(r["h"]); n = len(P_)
        sel = np.nonzero((X > P_[:, 0].min() - 12) & (X < P_[:, 0].max() + 12) & (Y > P_[:, 1].min() - 12) & (Y < P_[:, 1].max() + 12))[0]
        if not len(sel) or n < 2: continue
        kd = kdtree.KDTree(n)
        for i, p in enumerate(P_): kd.insert((p[0], p[1], 0.0), i)
        kd.balance()
        I = np.array([kd.find((X[q], Y[q], 0.0))[1] for q in sel]); px, py = X[sel], Y[sel]
        best = np.full(len(sel), 1e9); bh, bx, by = np.zeros(len(sel)), np.zeros(len(sel)), np.zeros(len(sel))
        for a, b in ((I - 1, I), (I, I + 1)):
            a, b = np.clip(a, 0, n - 1), np.clip(b, 0, n - 1); d = P_[b] - P_[a]; ln2 = np.maximum((d ** 2).sum(1), 1e-9)
            tt = np.clip(((px - P_[a, 0]) * d[:, 0] + (py - P_[a, 1]) * d[:, 1]) / ln2, 0, 1)
            qx, qy = P_[a, 0] + d[:, 0] * tt, P_[a, 1] + d[:, 1] * tt; dist = np.hypot(px - qx, py - qy); hh = H[a] * (1 - tt) + H[b] * tt
            w = dist < best; best[w], bh[w], bx[w], by[w] = dist[w], hh[w], qx[w], qy[w]
        e = best - bh; w = e < E[sel]; q = sel[w]; inv = 1.0 / np.maximum(best[w], 1e-6)
        E[q] = e[w]; UX[q] = (bx[w] - px[w]) * inv; UY[q] = (by[w] - py[w]) * inv; VW[q] = VERGE_W.get(r.get("kind", "road"), 1.0)
    return E, UX, UY, VW


def _smooth(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- MEADOW (geometry near the lenses)
def meadow(g, centre=(0.0, 0.0), radius=30.0, density=1.0, season=None, seed=5, keep_off=(), lenses=None, fall=6.0, name="tg_meadow", flowers=True):
    """blades, rosettes, carpets, flowers (or winter stalks + twig bushes) round `centre` out to `radius`, instanced.
    density = x every rate below; lenses = [(x, y)] or [(x, y, aim_x, aim_y, half angle deg)] the cameras' ground spots
    (+ view wedges): the density falls as fall / d away from the nearest one (a constant share of the frame, the paint
    carries past), the clumps up to 1.9x bigger far off. keep_off = [(x, y,
    r)] (feet, props). The road bed stays bare, its shoulder gets single tufts, its verge (VERGE_W) a combed carpet; the
    worn spots bare. -> [the instancing object (+ the autumn leaves lying on it)]"""
    t = g["terrain"]; season = season or t["season"]; s = seasons.SEASONS[season]; mead = s.get("mead", (1.0, 1.0, 1.0, 1.0))
    rnd = random.Random(seed); rng = np.random.default_rng(seed); lenses = lenses or [centre]
    xs, ys, Z = _grid(g); GX, GY = np.gradient(Z, xs, ys)
    LU = g.data.attributes.get("lush"); CR = g.data.attributes.get("crest")
    if LU is None: lush(g); LU, CR = g.data.attributes["lush"], g.data.attributes["crest"]
    lu_ = np.empty(len(g.data.vertices), np.float32); LU.data.foreach_get("value", lu_); lu_ = lu_.reshape(Z.shape)
    cr_ = np.empty(len(g.data.vertices), np.float32); CR.data.foreach_get("value", cr_); cr_ = cr_.reshape(Z.shape)
    # candidates: a jittered grid (0.15 m: ~44 a m2) over the disc
    sp = 0.15; n = int(2 * radius / sp)
    ii, jj = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    X = (centre[0] - radius + (ii + rng.random(ii.shape)) * sp).ravel(); Y = (centre[1] - radius + (jj + rng.random(jj.shape)) * sp).ravel()
    w = np.hypot(X - centre[0], Y - centre[1]) < radius; X, Y = X[w], Y[w]
    D = np.full(len(X), np.inf)
    for l in lenses:      # (x, y) all round, or (x, y, aim_x, aim_y, half angle deg): only what that lens can see past 8 m
        dl = np.hypot(X - l[0], Y - l[1])
        if len(l) >= 5:
            c = ((X - l[0]) * l[2] + (Y - l[1]) * l[3]) / np.maximum(dl, 1e-6) / math.hypot(l[2], l[3])
            dl = np.where((c < math.cos(math.radians(l[4]))) & (dl > 8.0), np.inf, dl)
        D = np.minimum(D, dl)
    w = np.isfinite(D); X, Y, D = X[w], Y[w], D[w]
    f = np.minimum(1.0, fall / np.maximum(D, 0.1))      # r1 (fall/d)^2 left the mid field bare: upright clumps cover a CONSTANT share of the frame at 1/d (their screen size ~1/d^2, the ground per pixel ~d^3)
    E, UX, UY, VW = _roadside(t, X, Y)
    nz = 1.0 / np.sqrt(1.0 + _bilin(xs, ys, GX, X, Y) ** 2 + _bilin(xs, ys, GY, X, Y) ** 2)
    k_sl = _smooth((nz - 0.8) / 0.15)      # 1 under ~18 deg, 0 past ~37 deg (steep: shorter, sparser)
    lu, cr = _bilin(xs, ys, lu_, X, Y), _bilin(xs, ys, cr_, X, Y)
    A = sp * sp * density; winter = not s.get("blade")
    kind = np.full(len(X), -1)
    r_ = rng.random(len(X))
    if winter:      # Sniper 32 / 44: clean snow, a few dry stalks + twig bushes, more along the road's edge
        p = np.where((E > -0.2) & (E < 1.2), 6.0, 1.0) * s["stalks"][2] * A
        pick = r_ < p; kind[pick & (rng.random(len(X)) < 0.75)] = 11; kind[pick & (kind < 0)] = 13
    else:
        field = E >= VW; verge = (E >= 0.05) & (E < VW); shoulder = (E >= -0.45) & (E < 0.05)
        tu, ro, sh, cp = 15.0 * mead[0] * f, 8.0 * mead[1] * f * np.minimum(1.0, 5.0 / np.maximum(D, 0.1)), 6.0 * mead[0] * f, 13.0 * mead[2] * np.maximum(f, 0.3)
        tu = tu * (1 + 0.6 * cr)      # bank crests: more tussocks
        dens = np.where(field, (tu + ro + sh) * (0.4 + 0.6 * k_sl) * (1 + 0.4 * lu), 0.0)
        dens = np.where(verge, cp, dens); dens = np.where(shoulder, 6.0 * mead[0] * np.maximum(f, 0.35), dens)
        pick = r_ < dens * A
        u = rng.random(len(X)) * np.maximum(tu + ro + sh, 1e-6)
        kind[pick & field & (u < tu)] = 0; kind[pick & field & (u >= tu) & (u < tu + ro)] = 9; kind[pick & field & (u >= tu + ro)] = 7
        kind[pick & verge] = 4; kind[pick & shoulder] = 0
    for kx, ky, kr in list(keep_off) + [tuple(w_) for w_ in t["worn"]]:
        dd = np.hypot(X - kx, Y - ky); kind[dd < kr] = -1; kind[(dd < kr * 1.3) & (rng.random(len(X)) < 0.6)] = -1      # a ragged trodden rim
    kind[(kind == 9) & (D > 20.0)] = 0      # rosettes are low: past ~20 m a tuft reads, a rosette does not
    q = np.nonzero(kind >= 0)[0]
    base = kind[q]; var = rng.integers(0, 6, len(q))
    kk = np.where(base == 0, var % 4, np.where(base == 4, 4 + var % 3, np.where(base == 7, 7 + var % 2, np.where(base == 9, 9 + var % 2, np.where(base == 11, 11 + var % 2, base)))))
    kk = np.where((base == 0) & (D[q] > 12.0), 18 + var % 2, kk)      # LOD
    out = _place(g, s, season, X[q], Y[q], kk, D[q], k_sl[q], lu[q], cr[q], UX[q], UY[q], base == 4, xs, ys, Z, GX, GY, rng, radius, mead[3], name)
    # the clumps' COVER on the ground grid (attribute "mead"): the paint darkens the floor there = the dark gaps between plants
    def near(a, v):
        i = np.clip(np.searchsorted(a, v), 1, len(a) - 1); return np.where(np.abs(a[i - 1] - v) < np.abs(a[i] - v), i - 1, i)
    cov = np.zeros(Z.shape); np.add.at(cov, (near(xs, X[q]), near(ys, Y[q])), AREA[kk])
    cell = np.outer(np.gradient(xs), np.gradient(ys)); cov = _box(np.clip(cov / cell, 0, 2), 1)
    at = g.data.attributes.get("mead") or g.data.attributes.new("mead", "FLOAT", "POINT"); at.data.foreach_set("value", np.clip(cov, 0, 1).astype(np.float32).ravel()); g.data.update()
    made = [out]
    if flowers and not winter and s.get("fl"): made.append(_flowers(g, s, X, Y, E, VW, D, f, k_sl, xs, ys, Z, GX, GY, rng, keep_off, name, A))
    if s.get("leaf_k") and s.get("leaves"):      # autumn: fallen leaves lying ON the grass (Czech 33 / 38), thick in the verge
        import roads as RD
        lw = (rng.random(len(X)) < A * s["leaf_k"] * np.where((E > 0.0) & (E < VW + 0.5), 5.0, 0.9) * np.maximum(f, 0.15)) & (E > 0.0)
        lx, ly = X[lw], Y[lw]; top = np.where(E[lw] < VW[lw], rng.uniform(0.12, 0.26, len(lx)), rng.uniform(0.03, 0.12, len(lx)))
        lo = RD._leaves(name + "_leaves", list(zip(lx, ly, _bilin(xs, ys, Z, lx, ly) + top)), s["leaves"], rnd)
        co = np.empty(len(lo.data.vertices) * 3); lo.data.vertices.foreach_get("co", co); co = co.reshape(-1, 6, 3)      # roads' leaves are 6-11 cm: on the grass Czech 26's read 15-25 cm -> x2.6 round each leaf's middle
        mid_ = co.mean(1, keepdims=True); co = mid_ + (co - mid_) * 2.6; lo.data.vertices.foreach_set("co", co.ravel()); lo.data.update()
        made.append(lo)
    print("MEADOW", season, "points", len(q), "by kind", np.bincount(kk, minlength=18).tolist())
    return made


def _place(g, s, season, X, Y, kk, D, ksl, lu, cr, UX, UY, combed, xs, ys, Z, GX, GY, rng, radius, tall, name):
    """the instancing object for the chosen points: z on the ground, its normal, size (far bigger, steep shorter, wet
    taller, crests rough), turn (carpets combed toward the road), value jitter, dry clumps"""
    zz = _bilin(xs, ys, Z, X, Y) - 0.015
    gx, gy = _bilin(xs, ys, GX, X, Y), _bilin(xs, ys, GY, X, Y); nn = np.sqrt(1 + gx * gx + gy * gy)
    GN = np.stack([-gx / nn, -gy / nn, 1 / nn], 1)
    sz = tall * (1 + 0.9 * _smooth(D / radius)) * (0.65 + 0.35 * ksl) * (1 + 0.3 * lu) * (1 + 0.3 * cr * (kk < 4)) * rng.uniform(0.8, 1.2, len(X))
    rot = np.where(combed, np.arctan2(UY, UX) + rng.normal(0, 0.45, len(X)), rng.uniform(0, 6.283, len(X)))
    tv = rng.normal(0.0, 0.08, len(X)) - 0.1 * lu - 0.05 * cr
    dry = np.zeros(len(X))
    if s.get("dry_blade"): dry = ((kk <= 3) | (kk == 7) | (kk == 8)) & (rng.random(len(X)) < s["dry_blade"][1])
    return _instancer(name, season, s, np.stack([X, Y, zz], 1), dict(kind=kk.astype(np.int32), sv=np.stack([sz, sz, sz], 1), rot=rot, gn=GN, tv=tv, dry=dry.astype(float)))


def _flowers(g, s, X, Y, E, VW, D, f, ksl, xs, ys, Z, GX, GY, rng, keep_off, name, A):
    """flowers in DRIFTS of one colour (noise ~8-15 m), densest along a field's edge (just outside the verge), fading out
    with the lens distance more slowly than the blades (the paint's flower dots take over past ~20 m); white = daisies"""
    o = float(g["terrain"].get("seed", 1)) * 3.1; fl = s["flowers"]
    drift = np.array([noise.noise(Vector((x * 0.09 + o, y * 0.09, 4.4))) for x, y in zip(X, Y)])
    pick = np.array([noise.noise(Vector((x * 0.035, y * 0.035 + o, 7.7))) for x, y in zip(X, Y)])
    edge = 1.0 + 1.2 * ((E > VW) & (E < VW + 2.5))
    p = 6.0 * s["fl"] * _smooth((drift - 0.12) / 0.25) * np.minimum(1.0, 9.0 / np.maximum(D, 0.1)) * edge * (0.5 + 0.5 * ksl) * A
    w = (rng.random(len(X)) < p) & (E > np.minimum(VW * 0.6, 0.6))
    for kx, ky, kr in list(keep_off) + [tuple(w_) for w_ in g["terrain"]["worn"]]: w &= np.hypot(X - kx, Y - ky) > kr * 1.2
    q = np.nonzero(w)[0]
    ci = np.clip(((pick[q] + 0.6) / 1.2 * len(fl)).astype(int), 0, len(fl) - 1)
    ci = np.where(rng.random(len(q)) < 0.15, rng.integers(0, len(fl), len(q)), ci)      # a few strays of the other colours
    lum = [sum(hx4(c)[:3]) for c in fl]; white = int(np.argmax(lum)) if max(lum) > 2.2 else -1
    kk = np.where(ci == white, 17, 14 + rng.integers(0, 3, len(q)))
    FC = np.array([hx4(fl[i]) for i in ci]).reshape(-1, 4)
    zz = _bilin(xs, ys, Z, X[q], Y[q]) - 0.01
    gx, gy = _bilin(xs, ys, GX, X[q], Y[q]), _bilin(xs, ys, GY, X[q], Y[q]); nn = np.sqrt(1 + gx * gx + gy * gy)
    sz = rng.uniform(0.8, 1.2, len(q)) * (1 + 0.9 * _smooth(D[q] / 55.0))
    return _instancer(name + "_flowers", g["terrain"]["season"], s, np.stack([X[q], Y[q], zz], 1),
                      dict(kind=kk.astype(np.int32), sv=np.stack([sz, sz, sz], 1), rot=rng.uniform(0, 6.283, len(q)), gn=np.stack([-gx / nn, -gy / nn, 1 / nn], 1),
                           tv=rng.normal(0, 0.04, len(q)), dry=np.zeros(len(q)), fc=FC))


_PROTO = {}


def _proto_coll(season, s):
    """the 18 prototypes for this season (built once per scene + season), under the ground, in a collection"""
    key = f"tg_meadow_protos_{season}"; c = bpy.data.collections.get(key)
    if c and c.name in bpy.context.scene.collection.children and len(c.objects) == len(AREA): return c
    if c: bpy.data.collections.remove(c)
    c = bpy.data.collections.new(key); bpy.context.scene.collection.children.link(c)
    blade = blade_mat(f"tg_grass_blade_{season}", s) if s.get("blade") else None
    st = s.get("stalks") or ("#7a6248", "#3e3026", 0.0)
    mats = [blade or blade_mat(f"tg_grass_stalk0_{season}", s, st[:2]), head_mat(f"tg_grass_head_{season}"), head_mat(f"tg_grass_eye_{season}", "#f2c43a"),
            blade_mat(f"tg_grass_stalk_{season}", s, st[:2])]
    for i, (nm, B) in enumerate(_protos(random.Random(23))):
        _two_sided(B)
        me = bpy.data.meshes.new(f"tg_mp{i:02d}_{nm}"); me.from_pydata(B.V, [], B.F)
        me.polygons.foreach_set("material_index", B.M); me.attributes.new("h", "FLOAT", "POINT").data.foreach_set("value", B.H)
        for p in me.polygons: p.use_smooth = True
        me.update(); up = Vector((0.0, 0.0, 1.0)); ln = []
        for p in me.polygons:      # blades / leaves: the normal leans UP (lit like the ground under them; the light field's painted shade measures with it: sideways normals turned half the blades shade-blue); heads: round
            if p.material_index in (0, 3): v = (up + 0.35 * p.normal).normalized(); ln += [v] * p.loop_total
            else: ln += [me.vertices[me.loops[li].vertex_index].normal.copy() for li in p.loop_indices]
        me.normals_split_custom_set(ln)
        for m in mats: me.materials.append(m)
        o = bpy.data.objects.new(f"tg_mp{i:02d}_{nm}", me); c.objects.link(o); o.location.z = -300.0      # under the ground: the instances reset it
        o.visible_shadow = False      # instances cast by the PROTOTYPE's flag: a dense carpet shadowing itself went shade-blue under the light field's painted shade (parts.meadow casts none either)
    return c


def _instancer(name, season, s, V, A):
    coll = _proto_coll(season, s)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [])
    spec = dict(kind=("INT", "value"), sv=("FLOAT_VECTOR", "vector"), rot=("FLOAT", "value"), gn=("FLOAT_VECTOR", "vector"), tv=("FLOAT", "value"), dry=("FLOAT", "value"), fc=("FLOAT_COLOR", "color"))
    for nm, vals in A.items():
        typ, dom = spec[nm]; at = me.attributes.new(nm, typ, "POINT")
        at.data.foreach_set(dom, np.ascontiguousarray(vals, dtype=np.int32 if typ == "INT" else np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links; gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    io = N.new("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
    def nat(nm, typ):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = nm; return a.outputs["Attribute"]
    rz = N.new("ShaderNodeCombineXYZ"); L.new(nat("rot", "FLOAT"), rz.inputs["Z"]); er = N.new("FunctionNodeEulerToRotation"); L.new(rz.outputs[0], er.inputs[0])
    L.new(gi.outputs[0], io.inputs["Points"]); L.new(ci.outputs[0], io.inputs["Instance"]); L.new(nat("kind", "INT"), io.inputs["Instance Index"])
    L.new(er.outputs[0], io.inputs["Rotation"]); L.new(nat("sv", "FLOAT_VECTOR"), io.inputs["Scale"]); L.new(io.outputs[0], go.inputs[0])
    o.modifiers.new("meadow", "NODES").node_group = ng
    o.visible_shadow = False      # (the prototypes' flag is the one that counts); the blades still TAKE the people's shadows
    return o


# ---------------------------------------------------------------- the demo (on pieces 1-4)
FEET = [(-0.6, 0.0, 0.35), (0.7, 0.3, 0.35)]
LENSES = [(0.4, -4.5, 0.0, 1.0, 30.0), (10.0, -24.0, -0.155, 0.988, 32.0)]      # the stage / low lenses and the wide lens, their view wedges (the valley lens: paint only)
try:
    import roads as _RD
    VIEWS = list(_RD.VIEWS)
except ImportError: VIEWS = None


def demo(season="summer"):
    """for show_terrain.py: piece 4's demo place (field, relief, forest, far ridges, road + path) with the near grass
    redone by this piece: piece 1's tufts / flowers and the road's verge tufts (autumn: dry blades) give way to the meadow"""
    import importlib, roads as RD; importlib.reload(RD)
    objs = RD.demo(season); g = objs[0]
    gone = {g.name + "_tufts", g.name + "_flowers", "tg_road_verge", "tg_path_verge"}
    keep = [o for o in objs if o.name not in gone]
    for o in [o for o in objs if o.name in gone]: bpy.data.objects.remove(o, do_unlink=True)
    lush(g)
    return keep + meadow(g, centre=(1.0, 14.0), radius=55.0, keep_off=FEET, lenses=LENSES, fall=10.0)

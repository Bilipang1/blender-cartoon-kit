"""TERRAIN 1: FIELD GROUND (step 5, user 2026-12-04 "Yes" to the 10-piece list). The base ground every outdoor place
stands on: a grass field that rolls a little, in big lighter / deeper patches, a leafy speckle, worn bare spots, tufts of
real blades near the lens and a few wildflowers. Season = any key of seasons.SEASONS (spring / summer / autumn /
winter: user 2026-12-04 "need different season presets as well"), the one table every terrain piece reads.
NEAR RELIEF (user 2026-12-04: "the worlds are not flat"): the long roll (amp) + BANKS and DITCHES along lines
(banks=[(x0, y0, x1, y1, h, w)]: h > 0 a bank, h < 0 a ditch, w = half width; the crest wanders +-25 % along it, like
earth thrown up by hand). The mid hills and the far ridges are pieces 2 and 3; water in a ditch is piece 8.

WHAT THE REF FIELD IS (Czech hedgehog 0-10 s, 20-22 s; crops in terrain/ref/, measured on the frames):
  - one bright yellow-green in BIG flat areas (refs: shade #689032 / mid #7ba23d / lit #8db344), never noisy
  - big soft patches a step lighter / deeper (tens of metres) and smaller deeper ones (a few metres)
  - a LEAFY SPECKLE: small darker clover-like flecks ~5-15 cm, darker green, all over (the "texture" of the field)
  - worn ground where feet and wheels go: trampled tan-brown (#8a733f) in ragged patches, grass flecks into it (piece 4:
    drawn by roads.dirt() = the road's own pale dust, gravel and pebble specks: the old brown read as stains from afar)
  - real blades only near the lens (the far field is paint); wildflowers as sparse coloured dots (blue, red, yellow, white)
  - people and props throw long crisp shadows on it: it is a LIT surface (Principled), so the step-3 light field,
    the painted shade and the real sun shadows all land on it
DRAWN LOOK: flat colour areas with hard-ish borders, matte (rough 0.9, spec 0.2), a faint grassHD value grain (NO
PLASTIC rule 1), the colour by world position so two ground pieces side by side continue the same pattern.
    import field_ground as FG; g = FG.ground("tg_field", size=(80, 80), season="summer", flat=[(0, 0, 4)])
    (worn=[(x, y, r)] = bare trampled spots; flat=[(x, y, r)] = level stages; banks=[(x0, y0, x1, y1, h, w)])
    FG.tufts(g, centre=(0, -2), radius=6); FG.flowers(g, centre=(0, 4), radius=14)"""
import importlib, json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
SK = os.path.abspath(os.path.join(HERE, "..", ".."))
for p_ in (HERE, os.path.join(SK, "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons; importlib.reload(seasons)
import relief as RL; importlib.reload(RL)      # piece 2: the mid hills / valleys, one more height term
SEASONS = seasons.SEASONS      # the one table (seasons.py), read by every terrain piece

TEX = os.path.join(HERE, "..", "tex_pack", "png")
HUE_K = 0.5      # how much of its own hue the ground keeps under the hour's light (0 = physical: golden went olive-grey)
NOON = 0.95      # the light a flat white face gets in the clear preset's sun (3.6 x sin 48 / pi + fill): the self-lit share's level
HILL_SAT = (1.0, 0.97)      # piece 2: a hill = the ground's own colour (patches kept) x saturation, x value. r3 (hill refs Train / Czech / Sniper): the hills are forest, the open floor + slopes are the field (1.15 was the rejected Cart lime: the valley floor went a blue-less olive #5d8e00)
HILL_DEEP = ((0.5, 0.58, 1.6), 0.8)      # linear: its far side mixed (k) toward the season's deep x this (AgX MHC crushed its blue: #649706 at x0.55 / k 0.6; ref #4b8c37); measured summer / clear
HILL_R = (0.7, 0.97)        # the light ratio over which a hillside turns to its far side (0.72-0.9: a hard line on gentle slopes)


def _m(N, L, op, a, b=None):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]


def _step(N, L, v, lo, hi):
    r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; L.new(v, r.inputs["Value"]); return r.outputs[0]


def _mix(N, L, f, a, b):
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(f, x.inputs[0])
    for s, v in ((x.inputs[6], a), (x.inputs[7], b)):
        if isinstance(v, str): s.default_value = hx4(v)
        else: L.new(v, s)
    return x.outputs[2]


def _noise(N, L, vec, scale, detail=2.0):
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; L.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]


def patches(N, L, pos, s):
    """the field's area colour at pos (world): big areas, lighter sweeps, smaller deeper patches (piece 5: grass.py's
    blades take their body colour from here, so the near blades and the paint under / past them are one field)"""
    col = _mix(N, L, _step(N, L, _noise(N, L, pos, 0.035, 1.0), 0.47, 0.53), s["big"], s["grass"])      # big areas ~25 m, a small step (deep read as black stains far off)
    col = _mix(N, L, _step(N, L, _noise(N, L, pos, 0.05, 1.5), 0.6, 0.64), col, s["pale"])               # lighter sweeps
    return _mix(N, L, _m(N, L, "MULTIPLY", _step(N, L, _noise(N, L, pos, 0.32, 2.0), 0.62, 0.66), 0.45), col, s["deep"])      # smaller deeper patches ~3 m, HALF a step (full read as dark stains)


def ground_mat(name, season="summer", worn=()):
    """the field's material: patches big + small, leafy speckle, worn bare ground at the placed spots `worn` =
    [(x, y, r)] with a ragged edge (v1 scattered it by noise: dirt under the lens and stains all over the field), grain"""
    s = SEASONS[season]; m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.9; b.inputs["Specular IOR Level"].default_value = 0.2
    pos = N.new("ShaderNodeNewGeometry").outputs["Position"]      # world: two pieces side by side continue one pattern
    col = patches(N, L, pos, s)
    # leafy speckle: small clover flecks (two sizes), a darker green, never on bare ground
    sp = 0.0
    for sc_, r_, cut in ((7.0, 0.17, 0.5), (15.0, 0.15, 0.6)):      # v1 0.3/0.26 read as black polka dots
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = sc_; L.new(pos, vo.inputs["Vector"])
        cs = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cs.inputs[0])
        f = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vo.outputs["Distance"], r_ * s["speck_k"]), _m(N, L, "GREATER_THAN", cs.outputs["Red"], cut))
        sp = f if isinstance(sp, float) else _m(N, L, "MAXIMUM", sp, f)
    # worn bare ground: ragged patches, the edge broken by the speckle (grass creeping in)
    rag = _m(N, L, "ADD", _m(N, L, "ADD", _m(N, L, "MULTIPLY", _noise(N, L, pos, 1.4, 4.0), 0.6), _m(N, L, "MULTIPLY", _noise(N, L, pos, 4.0, 2.0), 0.25)), _m(N, L, "MULTIPLY", _noise(N, L, pos, 10.0, 2.0), 0.15))      # 0..1 ragged edge (piece 4: + a fine wobble, like the road's edge)
    wn = 0.0
    sx = N.new("ShaderNodeSeparateXYZ"); L.new(pos, sx.inputs[0])
    for (wx, wy, wr) in worn:      # 1 inside the spot, falling to 0 at its ragged rim
        d = _m(N, L, "SQRT", _m(N, L, "ADD", _m(N, L, "POWER", _m(N, L, "SUBTRACT", sx.outputs["X"], wx), 2.0), _m(N, L, "POWER", _m(N, L, "SUBTRACT", sx.outputs["Y"], wy), 2.0)))
        f = _m(N, L, "SUBTRACT", 1.0, _m(N, L, "DIVIDE", _m(N, L, "ADD", d, _m(N, L, "MULTIPLY", rag, wr * 1.5)), wr * 1.9))      # r3: 0.55 left smooth ovals (puddles from afar); piece 4: 0.9 / 1.45 still a smooth pale pad -> ragged
        wn = f if isinstance(wn, float) else _m(N, L, "MAXIMUM", wn, f)
    if isinstance(wn, float): wn = _m(N, L, "ADD", 0.0, -1.0)
    lo = 0.0
    worn = _step(N, L, wn, lo, lo + 0.015)
    edge = _m(N, L, "MULTIPLY", _step(N, L, wn, lo, lo + 0.08), _m(N, L, "SUBTRACT", 1.0, _step(N, L, wn, lo + 0.08, lo + 0.09)))      # the rim: tufts left in the dirt
    worn = _m(N, L, "MULTIPLY", worn, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", edge, sp)))
    col = _mix(N, L, _m(N, L, "MULTIPLY", sp, _m(N, L, "SUBTRACT", 1.0, worn)), col, s["speck"])
    import roads as RD      # piece 4: worn ground = the road's own drawing (pale dust, gravel grain, pebble specks, its tones); the two-tone brown (dirt / dirt_dk) read as stains / puddles from afar
    dirt, _ = RD.dirt(N, L, pos, s)      # its gravel as value only: a bump masked to the spots tripled the mask in the shader (EEVEE bump = 3 evaluations)
    col = _mix(N, L, worn, col, dirt)
    # RELIEF READS (v1: a 0.8 m bank and a ditch were invisible under the real sun's small Lambert change): the light this
    # face gets against the light FLAT ground gets at the same spot (same sun, same shadows: they cancel), banded like a
    # drawn tone: sun-facing slopes a step paler, the far side a step deeper (snow: bluer). Any preset, any sun.
    def _light(normal=None):
        d_ = N.new("ShaderNodeBsdfDiffuse"); d_.inputs["Color"].default_value = (1, 1, 1, 1)
        if normal: L.new(normal, d_.inputs["Normal"])
        s2 = N.new("ShaderNodeShaderToRGB"); L.new(d_.outputs[0], s2.inputs[0]); bw_ = N.new("ShaderNodeRGBToBW"); L.new(s2.outputs["Color"], bw_.inputs[0]); return bw_.outputs[0]
    up = N.new("ShaderNodeCombineXYZ"); up.inputs["Z"].default_value = 1.0
    bn_ = None
    if s.get("bump"):      # snow (user 2026-12-04 "Theirs still look better (snow)"; Sniper 32 / 44 / 50 s): a fine granular crust that catches the sun everywhere, never a smooth sheet
        h_ = _m(N, L, "ADD", _m(N, L, "MULTIPLY", _noise(N, L, pos, 6.0, 6.0), 0.6), _m(N, L, "MULTIPLY", _noise(N, L, pos, 28.0, 2.0), 0.4))
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = s["bump"]; bp.inputs["Distance"].default_value = 0.02; L.new(h_, bp.inputs["Height"])
        bn_ = bp.outputs["Normal"]; L.new(bn_, b.inputs["Normal"])
    r = _m(N, L, "DIVIDE", _light(bn_), _m(N, L, "MAXIMUM", _light(up.outputs[0]), 1e-4))
    r0, r1, d0, d1 = s.get("rel", (1.06, 1.14, 0.8, 0.9))      # snow: wide soft ramps = a gradient over the drifts, not a band
    lit, dk = _step(N, L, r, r0, r1), _m(N, L, "SUBTRACT", 1.0, _step(N, L, r, d0, d1))
    col = _mix(N, L, _m(N, L, "MULTIPLY", lit, 0.8), col, s["pale"]); col = _mix(N, L, _m(N, L, "MULTIPLY", dk, 0.8), col, s["deep"])
    # MID HILLS (piece 2, relief.py): where the mesh is a hill or valley (attribute "relief" 0..1 from ground(); 0 on
    # the field, banks, rolls: piece 1 unchanged) the hill is its own colour a step more saturated (the pale step on a whole lit
    # hillside read whitish #aec885; a lime on the lit band only drew a stripe across the hill; Cart 3.0 lit hills
    # #86cc51-#8ed855) and its far side goes a deep green (ours #7ba545, Cart 44.2 shaded dips #4b8c37, 3.0 #437d46)
    hm = N.new("ShaderNodeAttribute"); hm.attribute_name = "relief"; hm = hm.outputs["Fac"]
    hl = N.new("ShaderNodeHueSaturation"); hl.inputs["Saturation"].default_value, hl.inputs["Value"].default_value = HILL_SAT; L.new(col, hl.inputs["Color"])
    col = _mix(N, L, hm, col, hl.outputs["Color"])
    hd = N.new("ShaderNodeRGB"); hd.outputs[0].default_value = tuple(v * k for v, k in zip(hx4(s["deep"])[:3], HILL_DEEP[0])) + (1.0,)      # linear
    col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", hm, HILL_DEEP[1]), _m(N, L, "SUBTRACT", 1.0, _step(N, L, r, HILL_R[0], HILL_R[1]))), col, hd.outputs[0])
    if s.get("canopy"):      # piece 2 FOREST: where relief.forest() made it dense (attribute "forest") the ground is a PAINTED CANOPY: near the lens a dark forest floor (the instanced crowns carry the forest; round blobs there read as polka dots), past ~150 m crown-coloured lumps ~5 m with dark gaps (the trees thin out there: far off the paint IS the forest), the far side of a hill darker
        fm = N.new("ShaderNodeAttribute"); fm.attribute_name = "forest"
        wp = N.new("ShaderNodeTexNoise"); wp.inputs["Scale"].default_value = 0.08; wp.inputs["Detail"].default_value = 2.0; L.new(pos, wp.inputs["Vector"])
        wv = N.new("ShaderNodeVectorMath"); wv.operation = "MULTIPLY_ADD"; L.new(wp.outputs["Color"], wv.inputs[0]); wv.inputs[1].default_value = (5.0, 5.0, 5.0); L.new(pos, wv.inputs[2])      # lint:ok  (cells warped: lumps, never circles)
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.2; L.new(wv.outputs[0], vo.inputs["Vector"])
        cr = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cr.inputs[0]); rr = cr.outputs["Red"]
        gap, *cc = s["canopy"]; cn = cc[0]
        for i_, c_ in enumerate(cc[1:], 1): cn = _mix(N, L, _step(N, L, rr, i_ / len(cc) - 0.02, i_ / len(cc) + 0.02), cn, c_)
        cd_ = N.new("ShaderNodeCameraData"); fk = N.new("ShaderNodeMapRange"); fk.inputs["From Min"].default_value, fk.inputs["From Max"].default_value = 120.0, 420.0
        fk.inputs["To Min"].default_value, fk.inputs["To Max"].default_value = 0.0, 0.62; L.new(cd_.outputs["View Distance"], fk.inputs["Value"])      # how much of a cell is crown: none near, most far
        cn = _mix(N, L, _m(N, L, "GREATER_THAN", vo.outputs["Distance"], fk.outputs[0]), cn, gap)
        cn = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, _step(N, L, r, HILL_R[0], HILL_R[1])), 0.55), cn, gap)
        col = _mix(N, L, _step(N, L, fm.outputs["Fac"], 0.45, 0.65), col, cn)
    ao =N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.6; ao.samples = 8      # the ditch's crease, the bank's foot
    tone = _m(N, L, "ADD", _m(N, L, "ADD", _m(N, L, "MULTIPLY", lit, 0.05), 1.0), _m(N, L, "MULTIPLY", dk, -0.08))      # x1.05 lit slope, x0.92 far slope
    rel = _m(N, L, "MULTIPLY", tone, _m(N, L, "ADD", _m(N, L, "MULTIPLY", ao.outputs["AO"], 0.15), 0.85))
    rs = N.new("ShaderNodeVectorMath"); rs.operation = "SCALE"; L.new(col, rs.inputs[0]); L.new(rel, rs.inputs["Scale"]); col = rs.outputs[0]
    # NO PLASTIC: the painted grass texture as a faint value grain (1.5 m a tile)
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 1.5, 1 / 1.5, 1 / 1.5); L.new(pos, mp.inputs["Vector"])      # lint:ok
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(TEX, "grassHD.png"), check_existing=True); L.new(mp.outputs[0], ti.inputs["Vector"])
    bw = N.new("ShaderNodeRGBToBW"); L.new(ti.outputs["Color"], bw.inputs[0])
    g_ = N.new("ShaderNodeMapRange"); g_.inputs["To Min"].default_value, g_.inputs["To Max"].default_value = s["grain"]; L.new(bw.outputs[0], g_.inputs["Value"])
    gk = _m(N, L, "ADD", _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", g_.outputs[0], 1.0), _m(N, L, "SUBTRACT", 1.0, worn)), 1.0)      # piece 4: no grass print on the bare ground
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(col, sc.inputs[0]); L.new(gk, sc.inputs["Scale"])
    import grass as GR      # piece 5: the meadow PAINT past the blades (speckle at every distance, flower drifts, lush low ground)
    L.new(GR.paint(N, L, pos, s, sc.outputs[0], worn), b.inputs["Base Color"])
    em = light_out(N, L, b, s)
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(em.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"      # the ground glows its own lit colour: never one of the place's lamps
    m["season"] = season
    return m


def light_out(N, L, b, s, normal=None):
    """the ground's light (moved out of ground_mat for piece 4: the road strip is lit the same way) -> the emission node.
    normal = the shading normal b uses, if not the surface's (piece 5: grass blades lit by their ground's normal)"""
    # GROUND LIGHT (v1: physical only. Golden's orange sun x violet fill turned the autumn grass olive-grey #515135, ref
    # green #68852c; the shade on snow went navy #313955, ref pale blue-grey #a8a8ac): the real lit colour (sun, shadows,
    # the presets' field / painted shade / haze in the base) keeps HUE_K of the ground's own hue at the same brightness,
    # and a SELF-LIT share like the approved drawn props / trench (trench 0.8): base x NOON (= a flat face in the clear
    # preset's sun, so summer at noon stays as measured), its share = the season's `self` (grass 0.35: golden kept only
    # a third of noon's light and read dark olive; snow 0.8: its shade stays pale). base = lit / the light a white face gets.
    lit = N.new("ShaderNodeShaderToRGB"); L.new(b.outputs[0], lit.inputs[0])
    lw_ = N.new("ShaderNodeBsdfDiffuse"); lw_.inputs["Color"].default_value = (1, 1, 1, 1)      # linear
    if normal is not None: L.new(normal, lw_.inputs["Normal"])
    lw = N.new("ShaderNodeShaderToRGB"); L.new(lw_.outputs[0], lw.inputs[0])
    mx_ = N.new("ShaderNodeVectorMath"); mx_.operation = "MAXIMUM"; L.new(lw.outputs["Color"], mx_.inputs[0]); mx_.inputs[1].default_value = (0.02, 0.02, 0.02)      # lint:ok
    base = N.new("ShaderNodeVectorMath"); base.operation = "DIVIDE"; L.new(lit.outputs["Color"], base.inputs[0]); L.new(mx_.outputs[0], base.inputs[1])
    lum = N.new("ShaderNodeRGBToBW"); L.new(lw.outputs["Color"], lum.inputs[0])
    keep = N.new("ShaderNodeVectorMath"); keep.operation = "SCALE"; L.new(base.outputs[0], keep.inputs[0]); L.new(lum.outputs[0], keep.inputs["Scale"])
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.inputs[0].default_value = HUE_K; L.new(lit.outputs["Color"], x.inputs[6]); L.new(keep.outputs[0], x.inputs[7])
    bn = N.new("ShaderNodeVectorMath"); bn.operation = "SCALE"; L.new(base.outputs[0], bn.inputs[0]); bn.inputs["Scale"].default_value = NOON
    sl = N.new("ShaderNodeMix"); sl.data_type = "RGBA"; sl.inputs[0].default_value = s["self"]; L.new(x.outputs[2], sl.inputs[6]); L.new(bn.outputs[0], sl.inputs[7])
    c_ = sl.outputs[2]
    if s.get("cool"):      # snow: where it darkens (falloff far off, shadows, far sides of drifts) it goes BLUE at the same brightness, never warm grey (ours #a09a92; Sniper 44 s far snow pale blue)
        hx_, k_ = s["cool"]; lc = N.new("ShaderNodeRGBToBW"); L.new(c_, lc.inputs[0])
        cr = hx4(hx_); cl = 0.2126 * cr[0] + 0.7152 * cr[1] + 0.0722 * cr[2]
        bl = N.new("ShaderNodeVectorMath"); bl.operation = "SCALE"; bl.inputs[0].default_value = tuple(v / cl for v in cr[:3]); L.new(_m(N, L, "POWER", lc.outputs[0], 0.75), bl.inputs["Scale"])      # and a step lighter: far snow #8e9fb9 vs Sniper 44 s #c2c3c1
        t_ = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, _step(N, L, lc.outputs[0], 0.3, 0.8)), k_)
        c_ = _mix(N, L, t_, c_, bl.outputs[0])
    em = N.new("ShaderNodeEmission"); L.new(c_, em.inputs["Color"]); em.inputs["Strength"].default_value = s.get("gain", 1.0)      # snow: an input can't pass white
    return em


def _bank(x, y, x0, y0, x1, y1, h, w):
    """a bank (h > 0) or ditch (h < 0) along the segment: a smooth cross-section, the crest wandering +-25 % along it,
    the ends sloping out (no cut-off block)"""
    dx, dy = x1 - x0, y1 - y0; ln = math.hypot(dx, dy) or 1.0
    t = ((x - x0) * dx + (y - y0) * dy) / ln; d = abs((x - x0) * dy - (y - y0) * dx) / ln
    end = min(1.0, max(0.0, min(t, ln - t) / (w * 2.0) + 0.5))      # the bank runs out at each end over 2 w
    if d >= w * 1.6 or end <= 0.0: return 0.0
    u = d / (w * 1.6); prof = (1 - u * u) ** 2      # round crest, soft foot
    return h * prof * end * end * (3 - 2 * end) * (1 + 0.25 * noise.noise(Vector((t * 0.15, h * 3.1, 2.7))))


def height(x, y, amp=0.25, seed=1, flat=(), banks=(), drift=0.0, relief=None):
    """z of the field at (x, y): a long slow roll + a smaller one + the banks / ditches + snow drifts (soft rounded crests
    ~6-10 m apart, winter) + the mid relief (relief.z: hills, valleys, rolls); `flat` = [(x, y, r)] stages held at z 0"""
    o = seed * 17.3
    z = amp * noise.noise(Vector((x * 0.035 + o, y * 0.035, 0.3))) + amp * 0.3 * noise.noise(Vector((x * 0.14, y * 0.14 + o, 0.7)))
    z += sum(_bank(x, y, *b) for b in banks)
    if drift: z += drift * (noise.noise(Vector((x * 0.11, y * 0.16 + o, 5.1))) + 0.35 * noise.noise(Vector((x * 0.3 + o, y * 0.3, 6.3))))
    if relief: z += RL.z(x, y, **relief)
    for fx, fy, r in flat:
        d = math.hypot(x - fx, y - fy); t = min(1.0, max(0.0, (d - r) / (r * 0.8 + 1.0)))
        z *= t * t * (3 - 2 * t)
    return z


def _axis(a, b, lo, hi, step):
    """dense (`step`) between lo and hi, growing out to a, b (far ground stays a few hundred faces)"""
    out = [a]; v = a
    while v < b:
        d = 0.0 if lo <= v <= hi else min(abs(v - lo), abs(v - hi))
        v = min(b, v + min(6.0, step + d * 0.025)); out.append(v)      # piece 2: 40 m / 0.12 faceted the hill crests; ~290k verts at far 800
    return out


def ground(name="tg_field", size=(80.0, 80.0), at=(0.0, 0.0), season="summer", worn=(), amp=0.25, seed=1, flat=(), banks=(), step=0.5, far=800.0, relief=None):
    """the field as one heightfield mesh: dense over `size` round `at`, out to `far` (past the horizon: no edge in frame).
    Every argument stays open for a film script; the object keeps them (o["terrain"]) so tufts/flowers/trees stand on it.
    banks = [(x0, y0, x1, y1, h, w)] inside `size` (the mesh is dense only there); relief = relief.z's keywords (hills, valleys)."""
    hx_, hy_ = size[0] / 2, size[1] / 2
    xs = _axis(at[0] - far, at[0] + far, at[0] - hx_, at[0] + hx_, step); ys = _axis(at[1] - far, at[1] + far, at[1] - hy_, at[1] + hy_, step)
    drift = SEASONS[season].get("drift", 0.0)
    bm = bmesh.new(); rows = [[bm.verts.new((x, y, height(x, y, amp, seed, flat, banks, drift, relief))) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1): bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    if relief:      # piece 2: the material's hill tones on hills + valleys (0 on the field, banks, rolls; full past 3 m); ridge_h = how far up a valley side (relief.forest reads it)
        me.attributes.new("relief", "FLOAT", "POINT").data.foreach_set("value", [RL.mask(v.co.x, v.co.y, **relief) for v in me.vertices])
        me.attributes.new("ridge_h", "FLOAT", "POINT").data.foreach_set("value", [RL.ridge_h(v.co.x, v.co.y, **relief) for v in me.vertices])
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(ground_mat(f"{name}_{season}", season, worn))
    o["terrain"] = dict(kind="field", season=season, amp=amp, seed=seed, flat=[list(f) for f in flat], worn=[list(w) for w in worn], banks=[list(b) for b in banks], drift=drift, relief=json.dumps(relief or {}))
    return o


def z_at(g, x, y):
    t = g["terrain"]; z = height(x, y, t["amp"], t["seed"], [tuple(f) for f in t["flat"]], [tuple(b) for b in t.get("banks", [])], t.get("drift", 0.0), json.loads(t.get("relief") or "{}"))
    if t.get("roads"):      # piece 4: a road bed levels the ground across (roads.road() wrote it)
        import roads as RD; z = RD.bed_z(t["roads"], x, y, z)
    if t.get("water"):      # piece 8: the stream / pond cut into the ground (water.py wrote it): later pieces stand on the true bed / bank
        import water as WA; z = WA.bed_z(t["water"], x, y, z)
    return z




def tufts(g, centre=(0.0, 0.0), radius=6.0, density=90, tall=(0.1, 0.28), seed=5, keep_off=()):
    """real blades only where the lens is near: clumps on the field round `centre` (`density` a square metre),
    thinning to the radius; keep_off = [(x, y, r)] (feet, props, a road). parts.meadow draws them (no ink, no shadow)."""
    rnd = random.Random(seed); t = g["terrain"]; pts = []
    n = int(math.pi * radius * radius * density * SEASONS[t["season"]]["tuft_k"] / 10)      # winter: a few dry stalks through the snow
    for _ in range(n):
        a = rnd.uniform(0, 2 * math.pi); r = radius * math.sqrt(rnd.random()); x, y = centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)
        if rnd.random() < (r / radius) ** 2 * 0.7: continue      # thins toward the edge: no hard ring
        if any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in list(keep_off) + [tuple(w) for w in t["worn"]]): continue      # no blades on the bare spots
        pts.append((x, y, rnd.uniform(0.6, 1.1)))
    gr = P.meadow(pts, kind=SEASONS[t["season"]]["blades"], tall=tall, sway=0, name=g.name + "_tufts")
    for v in gr.data.vertices: v.co.z += z_at(g, v.co.x, v.co.y) - 0.01
    return gr


def flowers(g, centre=(0.0, 0.0), radius=14.0, count=220, seed=9, keep_off=()):
    """wildflowers: small flat 5-point stars a hand above the ground, one colour each from the season's set, drawn
    (own colours, FLOOR switch like the props: the light field wires them)"""
    t = g["terrain"]; s = SEASONS[t["season"]]; rnd = random.Random(seed); V, F, C = [], [], []
    if not s["fl"]: return None      # winter: none
    for _ in range(int(count * s["fl"])):
        a = rnd.uniform(0, 2 * math.pi); r = radius * math.sqrt(rnd.random()); x, y = centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)
        if any(math.hypot(x - kx, y - ky) < kr for kx, ky, kr in keep_off): continue
        z = z_at(g, x, y) + rnd.uniform(0.08, 0.16); sz = rnd.uniform(0.035, 0.055); col = hx4(rnd.choice(s["flowers"])); rot = rnd.uniform(0, 6.3)
        k = len(V); V.append((x, y, z)); C.append(col)
        for i in range(10):
            rr = sz if i % 2 == 0 else sz * 0.45; aa = rot + i * math.pi / 5
            V.append((x + rr * math.cos(aa), y + rr * math.sin(aa), z)); C.append(col)
        F += [(k, k + 1 + i, k + 1 + (i + 1) % 10) for i in range(10)]
    me = bpy.data.meshes.new(g.name + "_flowers"); me.from_pydata(V, [], F)
    ca = me.color_attributes.new("fc", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(C): ca.data[i].color = c
    m = bpy.data.materials.new(g.name + "_flowers"); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "fc"
    e, d, mx, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    e.inputs["Strength"].default_value = 1.0; mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(at.outputs["Color"], e.inputs["Color"]); L.new(at.outputs["Color"], d.inputs["Color"])
    L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    me.materials.append(m); o = bpy.data.objects.new(g.name + "_flowers", me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    return o


VIEWS = [  # (name, camera, aim, lens)
    ("stage", (0.35, -4.6, 1.15), (0.05, 1.0, 1.15), 30),       # the people at chest height, the field behind (= the light scene's lens)
    ("wide", (6.0, -16.0, 4.5), (0.0, 8.0, 0.0), 24),          # the big patches and the roll
    ("low", (0.9, -2.8, 0.32), (0.0, 0.2, 0.12), 28)]          # the tufts, the speckle, a worn edge at the feet


def _bent(pts, h, w):      # a bank along a bent line: one segment per leg (each leg's ends run out, the joints overlap)
    return [(x0, y0, x1, y1, h, w) for (x0, y0), (x1, y1) in zip(pts, pts[1:])]


# lead review (piece 2): full-width straight banks read as ruled pale stripes from the wide lens -> shorter, bent
BANKS = (_bent([(-13.0, 11.5), (-4.0, 8.6), (6.0, 7.6), (11.0, 10.0)], -0.6, 1.0)       # a field ditch behind the stage (water in it = piece 8)
         + _bent([(-15.0, 20.5), (-7.0, 17.5), (6.0, 17.8), (13.0, 21.5)], 1.2, 2.4)    # a field bank further back: the rise behind the heads (a hedge = piece 10)
         + _bent([(-15.0, -2.5), (-8.0, 2.5), (-2.5, 4.0)], 0.6, 1.5))                  # a low bank coming in from the left (in the stage + wide lenses)


def demo(season="summer"):
    """for show_terrain.py: a field round the stage (0, 0) with a ditch, a bank behind and a low bank at the left, tufts
    near the lens, flowers across the middle"""
    g = ground("tg_field", season=season, worn=[(3.2, 4.5, 1.6), (-5.0, 11.5, 2.4)], flat=[(0.0, 0.0, 3.0)], banks=BANKS)
    keep = [(-0.6, 0.0, 0.35), (0.7, 0.3, 0.35)]      # the people's feet
    return [o for o in (g, tufts(g, centre=(0.2, -1.2), radius=4.5, keep_off=keep), flowers(g, centre=(0.0, 4.0), radius=12.0, keep_off=keep)) if o]

"""OBJECT 2: TRENCH GROUND + DIRT WALL (user 2026-12-04 "Start object 2"). One WW1 fire bay, built from real-world
knowledge (British manuals 1916-17) in the house style; the earth colour + drawing from the refs (Grave Bell 0.3 / 2.5 /
41.5 s: the open grave and the dug garden bed, crops in trench/ref/).

WHAT A REAL WW1 FIRE BAY IS (the feature list this file builds):
  - a straight cut ~8 m long, closed at both ends by TRAVERSES (blocks of uncut earth the trench zig-zags round: a
    shell or an enfilading gun only reaches one bay)
  - ~2 m from parapet top to floor: floor 1.65 m under the ground, a PARAPET of thrown-up spoil ~0.4 m on the enemy side
    (+y), a lower PARADOS mound behind (-y)
  - the FIRE STEP: a ledge ~0.6 m up the front wall, ~0.45 m deep, so a man steps up to fire over the parapet
  - walls cut with a slight batter (lean back ~1 in 8), never plumb; the floor ~1 m wide with a DRAIN down the middle
    (the bed the duckboards lie on: object 3)
  - the cut face shows the ground's LAYERS: dark topsoil with grass roots hanging out (~0.3 m), then the red-brown clay
    subsoil with stones in it, wet and darker in the bottom ~0.3 m; spade marks run down the face in strokes
  - the parapet is SUBSOIL thrown up (clay colour, lumpy, bare, clods on it); behind the parados grass grows to the lip
    and hangs over it
  - damage a bay that has stood a while has: one stretch of wall COLLAPSED (a bite out of the lip, a scar face, the
    earth in a fan across the floor, clods), rain RUNNELS cut down the face from the lip, a muddy PUDDLE in the drain
DRAWN LOOK (blender-cartoon-look 2d + the Grave Bell earth): 3 flat tones per layer with hard borders turning a little
(soft), own colours (emission, AgX pre-compensated like the sandbag), measured ref earth #8c4913 mid / #a84b1b lit /
#613216 shade; darker blotches (#613216 on #8c4913) and pale grit flecks drawn on it; the trench gets darker with depth
(one light falls in from above: FLAT_FINDINGS cause 1); a dark line at the lips (parts.shell); stones and clods are
real geometry in two tones, roots are thin dark curves.
NOT this object (later steps): the far ground / no-man's-land (terrain, step 5), the sky and the shade colour (step 3)."""
import math, os, random, sys, importlib
import bpy, bmesh
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
SK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SK, "world")); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
from cl_lib import hx4

TO_LIGHT = (-0.46, -0.59, 0.67)        # = show.py's sun (48 deg, 0, -38 deg): the drawn tones and the real shadows agree
AGX_SAT, AGX_GAIN = 0.95, 1.12         # earth, measured: 1.15 -> #a04003, 1.0 -> #a54407 (sat 0.87), 0.85 -> #a55e47 (greyed); ref lit wall #a84b1b
FLOOR_D, STEP_D = -1.65, -1.05         # floor and fire-step heights (ground = 0)
LINE = "#2e1a0e"
# (lit, mid, shade) per layer; clay = the Grave Bell earth measured
CLAY = ("#a6502e", "#8a4c26", "#80452a")      # lit + mid carry more blue: AgX MHC crushed #a84b1b to #a34102      # shade lifted: #613216 came out #3f1800 vs the ref shade wall #642a16
TOPSOIL = ("#6e4428", "#5e3a24", "#5a3824")      # #3a2416 came out #1d0a00 (black)
MUD = ("#7a4524", "#633a1e", "#5a3420")      # v1 #6a3a1c floor read near-black
STEPMUD = ("#8a5530", "#714526", "#4e2e1a")
TURF = ("#7d8a4a", "#626e3a", "#434c28")      # trampled grass-earth on top (the far ground is step 5)
GRIT = "#d9c6aa"


def _m(N, L, op, a, b=None, c=None):
    m = N.new("ShaderNodeMath"); m.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: L.new(x, m.inputs[i])
    return m.outputs[0]


def _ramp(N, L, f, tones):
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, hx4(tones[2]); e[1].position, e[1].color = 0.62, hx4(tones[0]); e.new(0.34).color = hx4(tones[1])
    L.new(f, r.inputs["Fac"]); return r.outputs["Color"]


def _mix(N, L, fac, a, b):
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(fac, mx.inputs[0])
    for sock, v in ((mx.inputs[6], a), (mx.inputs[7], b)):
        if isinstance(v, str): sock.default_value = hx4(v)
        else: L.new(v, sock)
    return mx.outputs[2]


def _scale(N, L, col, k):
    s = N.new("ShaderNodeVectorMath"); s.operation = "SCALE"; L.new(col, s.inputs[0])
    if isinstance(k, (int, float)): s.inputs["Scale"].default_value = k
    else: L.new(k, s.inputs["Scale"])
    return s.outputs[0]


def earth_mat(name="trench_earth"):
    """the one material of the dug ground: picks its layer from height + facing, 3 hard tones by the light, blotches,
    grit, spade strokes on the faces, darker with depth and in the creases"""
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links; m.cycles.emission_sampling = "NONE"
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry"); tc = N.new("ShaderNodeTexCoord")
    ob = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], ob.inputs[0]); X, Y, Z = ob.outputs["X"], ob.outputs["Y"], ob.outputs["Z"]
    nrm = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nrm.inputs[0]); up = nrm.outputs["Z"]
    dl = N.new("ShaderNodeVectorMath"); dl.operation = "DOT_PRODUCT"; L.new(geo.outputs["Normal"], dl.inputs[0]); dl.inputs[1].default_value = Vector(TO_LIGHT).normalized()
    f = N.new("ShaderNodeMapRange"); f.inputs["From Min"].default_value = -0.5; f.inputs["From Max"].default_value = 1.0; L.new(dl.outputs["Value"], f.inputs["Value"]); fl = f.outputs["Result"]
    wob = N.new("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 1.6; wob.inputs["Detail"].default_value = 2.0; L.new(tc.outputs["Object"], wob.inputs["Vector"])
    wz = _m(N, L, "MULTIPLY_ADD", wob.outputs["Fac"], 0.14, -0.07)                  # layer borders wander +-7 cm
    flat = _m(N, L, "GREATER_THAN", up, 0.72)
    col = _ramp(N, L, fl, CLAY)
    topsoil = _m(N, L, "MULTIPLY", _m(N, L, "GREATER_THAN", _m(N, L, "ADD", Z, wz), -0.32), _m(N, L, "LESS_THAN", _m(N, L, "ADD", Z, wz), 0.03))   # the old ground's top layer; above it is spoil
    col = _mix(N, L, topsoil, col, _ramp(N, L, fl, TOPSOIL))
    # flat tops: turf where it was not dug; the parapet (y > 1.1, above ground) is thrown-up clay: keep CLAY there
    parapet = _m(N, L, "MULTIPLY", _m(N, L, "GREATER_THAN", _m(N, L, "ADD", Y, wz), 1.12), _m(N, L, "GREATER_THAN", Z, -0.05))
    parapet = _m(N, L, "MULTIPLY", parapet, _m(N, L, "LESS_THAN", _m(N, L, "SUBTRACT", Y, _m(N, L, "MULTIPLY", wz, 4.0)), 3.5))   # spoil only as far as it was thrown (v1: clay to the horizon)
    turf = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", flat, _m(N, L, "GREATER_THAN", Z, -0.12)), _m(N, L, "SUBTRACT", 1.0, parapet))
    sod = _m(N, L, "MULTIPLY", _m(N, L, "GREATER_THAN", up, 0.4), _m(N, L, "GREATER_THAN", _m(N, L, "ADD", Z, _m(N, L, "MULTIPLY", wz, 0.5)), -0.08))
    turf = _m(N, L, "MAXIMUM", turf, _m(N, L, "MULTIPLY", sod, _m(N, L, "SUBTRACT", 1.0, parapet)))      # the sod runs to the break on a tilted rim (the bite read as a bare oval)
    col = _mix(N, L, turf, col, _ramp(N, L, fl, TURF))
    col = _mix(N, L, parapet, col, _ramp(N, L, fl, ("#a4643c", "#875232", "#7a4a30")))    # the whole spoil heap, face and top: a lighter, drier clay (v1: its face showed as topsoil)   # spoil tops: a lighter, drier clay
    step = _m(N, L, "MULTIPLY", flat, _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", Z, -0.8), _m(N, L, "GREATER_THAN", Z, -1.3)))
    step = _m(N, L, "MULTIPLY", step, _m(N, L, "GREATER_THAN", Y, 0.35))       # the step is on the front wall only (v3: the heap's top took its mud)
    col = _mix(N, L, step, col, _ramp(N, L, fl, STEPMUD))
    fr = N.new("ShaderNodeAttribute"); fr.attribute_name = "fresh"      # the collapse scar: fresh-cut clay, lighter and wetter-looking
    col = _mix(N, L, fr.outputs["Fac"], col, _ramp(N, L, fl, ("#bc6c3c", "#9e5a32", "#86502e")))
    floor = _m(N, L, "MULTIPLY", flat, _m(N, L, "LESS_THAN", Z, -1.4))
    col = _mix(N, L, floor, col, _ramp(N, L, fl, MUD))
    wet = _m(N, L, "LESS_THAN", _m(N, L, "ADD", Z, _m(N, L, "MULTIPLY", wz, 0.1)), FLOOR_D - 0.012)      # a dark wet rim where the floor dips to the water
    col = _scale(N, L, col, _m(N, L, "MULTIPLY_ADD", wet, -0.25, 1.0))
    # blotches: darker spots like the ref's (#613216 on #8c4913 = x0.7)
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 11.0; L.new(tc.outputs["Object"], vo.inputs["Vector"])
    vr = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], vr.inputs[0])
    spot = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vo.outputs["Distance"], 0.27), _m(N, L, "GREATER_THAN", vr.outputs["Red"], 0.3))      # ref bed ~25 % spotted; v4 ~6 % read plain
    vo2 = N.new("ShaderNodeTexVoronoi"); vo2.inputs["Scale"].default_value = 26.0; L.new(tc.outputs["Object"], vo2.inputs["Vector"])
    vr2 = N.new("ShaderNodeSeparateColor"); L.new(vo2.outputs["Color"], vr2.inputs[0])
    spot = _m(N, L, "MAXIMUM", spot, _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vo2.outputs["Distance"], 0.22), _m(N, L, "GREATER_THAN", vr2.outputs["Red"], 0.55)))      # a second, smaller size
    spot = _m(N, L, "MULTIPLY", spot, _m(N, L, "SUBTRACT", 1.0, turf))
    k = _m(N, L, "MULTIPLY_ADD", spot, -0.28, 1.0)
    # spade strokes: thin wandering lines running DOWN every face (contours of a noise stretched tall)
    sp = N.new("ShaderNodeCombineXYZ"); L.new(_m(N, L, "MULTIPLY", _m(N, L, "ADD", X, Y), 7.0), sp.inputs["X"]); L.new(_m(N, L, "MULTIPLY", Z, 0.9), sp.inputs["Y"])
    sn = N.new("ShaderNodeTexNoise"); sn.inputs["Scale"].default_value = 1.0; sn.inputs["Detail"].default_value = 1.0; L.new(sp.outputs[0], sn.inputs["Vector"])
    stroke = _m(N, L, "LESS_THAN", _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", _m(N, L, "FRACT", _m(N, L, "MULTIPLY", sn.outputs["Fac"], 9.0)), 0.5)), 0.05)
    stroke = _m(N, L, "MULTIPLY", stroke, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, flat), _m(N, L, "LESS_THAN", Z, -0.1)))
    k = _m(N, L, "MULTIPLY", k, _m(N, L, "MULTIPLY_ADD", stroke, -0.22, 1.0))
    # depth: the light falls in from above, the trench darkens toward the floor; creases (AO) darker still
    dep = N.new("ShaderNodeMapRange"); dep.inputs["From Min"].default_value = 0.0; dep.inputs["From Max"].default_value = FLOOR_D
    dep.inputs["To Min"].default_value = 1.0; dep.inputs["To Max"].default_value = 0.84      # 0.74: the shade wall went near black; L.new(Z, dep.inputs["Value"])
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.18; ao.samples = 8
    k = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", k, dep.outputs["Result"]), _m(N, L, "MULTIPLY_ADD", ao.outputs["AO"], 0.2, 0.8))
    k = _m(N, L, "MULTIPLY", k, _m(N, L, "MULTIPLY_ADD", dl.outputs["Value"], 0.1, 0.95))     # each tone still turns a little
    col = _scale(N, L, col, k)
    # grit: pale elongated flecks (the ref's grey-white grains), not on turf
    gv = N.new("ShaderNodeMapping"); gv.inputs["Scale"].default_value = (1.0, 1.0, 0.55); L.new(tc.outputs["Object"], gv.inputs["Vector"])   # lint:ok
    vg = N.new("ShaderNodeTexVoronoi"); vg.inputs["Scale"].default_value = 34.0; L.new(gv.outputs[0], vg.inputs["Vector"])
    gs = N.new("ShaderNodeSeparateColor"); L.new(vg.outputs["Color"], gs.inputs[0])
    grit = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vg.outputs["Distance"], 0.13), _m(N, L, "GREATER_THAN", gs.outputs["Green"], 0.5))      # denser, like the ref bed
    grit = _m(N, L, "MULTIPLY", grit, _m(N, L, "SUBTRACT", 1.0, turf))
    gc = N.new("ShaderNodeRGB"); gc.outputs[0].default_value = hx4(GRIT)
    col = _mix(N, L, _m(N, L, "MULTIPLY", grit, 0.8), col, _scale(N, L, gc.outputs[0], dep.outputs["Result"]))
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = AGX_SAT; L.new(col, hs.inputs["Color"])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = AGX_GAIN; L.new(hs.outputs["Color"], em.inputs["Color"])
    dif = N.new("ShaderNodeBsdfDiffuse"); L.new(hs.outputs["Color"], dif.inputs["Color"])
    mix = N.new("ShaderNodeMixShader"); mix.name = "FLOOR"; mix.inputs[0].default_value = 0.8     # 20 % real light: the wall's shadow falls on the floor
    L.new(dif.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def water_mat(name="trench_water"):
    """muddy rain water: brown where you look down into it, the sky's pale blue-grey toward the far edge (grazing)"""
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links; m.cycles.emission_sampling = "NONE"
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    st = _m(N, L, "GREATER_THAN", lw.outputs["Facing"], 0.45)
    col = _mix(N, L, st, "#5e4a34", "#665a48")      # #8a8676 / #776f60 / #6e6352 read as a paper strip at the far end      # v1 sky-pale water read as a hole in the floor; v2 grey-blue still did
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = AGX_GAIN; L.new(col, em.inputs["Color"]); L.new(em.outputs[0], out.inputs["Surface"])
    return m


def _knots(x, rnd_n, collapse):
    """the cross-section (y, z) at x; each knot wanders with its own noise along the trench"""
    def n(i, f=0.7, a=1.0): return a * noise.noise(Vector((x * f, i * 7.31, 0.5)))
    yR = -0.75 + 0.05 * n(1) + 0.015 * n(2, 4.0)                    # rear lip
    yRb = yR + 0.21 + 0.03 * n(3)                                  # rear wall foot (batter)
    yF = 0.45 + 0.03 * n(4); yS = 0.53 + 0.02 * n(5); yS1 = 1.0 + 0.03 * n(6); yT = 1.35 + 0.04 * n(7) + 0.01 * n(8, 5.0)
    rear = [(yR - 0.12, 0.03), (yR, 0.0), (yR + 0.035, -0.09 + 0.02 * n(11, 3.0)), (yRb - 0.03, FLOOR_D + 0.08), (yRb + 0.07, FLOOR_D + 0.01), (yRb + 0.2, FLOOR_D)]
    if collapse:      # a stretch of rear wall come down: the lip bitten back, a raw scarp, the scar slope, a heap on the floor
        xc, half = collapse; u = (x - xc) / half; w = max(0.0, 1 - u * u) ** 1.5
        if w > 0:
            fall = [(yR - 0.55, 0.03), (yR - 0.42, -0.04 + 0.03 * n(16, 4.0)), (yR - 0.34, -0.24), (yR - 0.05, -0.85 + 0.06 * n(17, 3.0)),
                    (yRb + 0.14, -1.2 + 0.05 * n(18, 3.0)), (min(yRb + 0.38, -0.16), FLOOR_D)]      # v3 heap (-1.3) hardly rose off the floor
            rear = [(a0 + (a1 - a0) * w, b0 + (b1 - b0) * w) for (a0, b0), (a1, b1) in zip(rear, fall)]
    k = [(-40.0, 0.0), (-3.0, 0.0), (-2.4, 0.17 + 0.03 * n(9)), (-1.9, 0.3 + 0.04 * n(10)), (-1.3, 0.18)] + rear + [
         (-0.14, FLOOR_D), (-0.09, FLOOR_D - 0.07), (0.04, FLOOR_D - 0.07), (0.09, FLOOR_D),
         (yF - 0.05, FLOOR_D + 0.01), (yF + 0.02, FLOOR_D + 0.07), (yS - 0.01, STEP_D - 0.02), (yS + 0.03, STEP_D + 0.01 * n(12, 3.0)),
         (yS1 - 0.03, STEP_D + 0.01), (yS1 + 0.04, STEP_D + 0.08),
         (yT - 0.03, 0.34 + 0.03 * n(13, 2.0)), (yT + 0.12, 0.42 + 0.04 * n(14, 2.0)), (2.1, 0.38 + 0.05 * n(15, 1.5)), (2.7, 0.18), (3.6, 0.0), (40.0, 0.0)]
    return k, yR, yRb


def _interp(k, y):
    for (y0, z0), (y1, z1) in zip(k, k[1:]):
        if y <= y1: t = (y - y0) / max(y1 - y0, 1e-6); return z0 + (z1 - z0) * max(0.0, min(1.0, t))
    return k[-1][1]


def _smax(a, b, k=0.08):
    h = max(k - abs(a - b), 0.0) / k; return max(a, b) + h * h * k * 0.25


PUDDLE = (-1.6, 0.0)      # away from the collapse fan (v2: the water showed through the fan as a dark hole)                     # the low spot of the floor where the rain water stands


def height(x, y, x0, x1, col, kk=None):
    """z of the dug ground at (x, y): the section, the traverses at the bay ends, the collapse, runnels, bumps"""
    k, yR, yRb = kk or _knots(x, None, col)
    if col and abs(x - col[0]) < col[1] and -1.0 < y < 0.0: c_extra = 0.03 * noise.noise(Vector((x * 6, y * 6, 2.0)))   # the heap and scar are lumpy
    else: c_extra = 0.0
    c = sum(_interp(k, y + d) for d in (-0.02, -0.01, 0.0, 0.01, 0.02)) / 5 + c_extra      # rounds every corner a little
    for xr, a in ((x0 + 1.7, 1.0), (x0 + 4.9, 0.7), (x1 - 1.2, 0.85)):   # rain runnels down the front face from the parapet
        if 1.0 < y < 1.45: c -= 0.05 * a * math.exp(-((x - xr + 0.05 * (y - 1.2)) / 0.035) ** 2) * min(1.0, (y - 1.0) / 0.1)
    # the traverses: the bay is closed at each end by a battered wall of uncut earth
    s = min(x - (x0 + 0.04 * noise.noise(Vector((y * 2, 3.0, 0.0)))), (x1 + 0.04 * noise.noise(Vector((y * 2, 4.0, 0.0)))) - x)
    if c < 0.0:
        c = _smax(c, min(0.0, -s * 7.0))                            # smooth: no knife corner where wall meets wall
    if c < -1.3:
        c += 0.012 * noise.noise(Vector((x * 3, y * 3, 1.0)))       # trodden floor
        c -= 0.05 * math.exp(-((x - PUDDLE[0]) / 0.9) ** 2 - ((y - PUDDLE[1]) / 0.35) ** 2)   # the low spot
    elif c > 0.2: c += 0.035 * noise.noise(Vector((x * 2.5, y * 2.5, 4.0)))   # lumpy spoil on the parapet
    else: c += 0.01 * noise.noise(Vector((x * 1.5, y * 1.5, 6.0)))
    return c


def _axis(a, b, dense):
    """grid lines from a to b: 2.5 cm in the dense spans, 5 cm near, growing far out"""
    out = [a]; v = a
    while v < b:
        d = min(abs(v - c) for c in dense) if dense else 99
        step = 0.025 if d < 0.25 else (0.05 if d < 1.5 else min(6.0, 0.05 + (d - 1.5) * 0.25))
        v = min(b, v + step); out.append(v)
    return out


def ground(name, x0, x1, col=None, far=800.0):      # past the horizon: a 150 m edge showed the sky's dark underside as a sea
    """the dug ground as one heightfield mesh (walls are battered, so a dense grid holds them)"""
    k, yR, yRb = _knots(0.0, None, None)
    ys = _axis(-far, far, [yR, yRb, -0.05, 0.45, 0.53, 1.0, 1.2, 1.35, -1.9])
    xs = _axis(x0 - far * 0.6, x1 + far * 0.6, [x0, x1, x0 + 1.7, x0 + 4.9, x1 - 1.2])
    bm = bmesh.new(); rows = []
    fresh = []
    for x in xs:
        kk = _knots(x, None, col); rows.append([bm.verts.new((x, y, height(x, y, x0, x1, col, kk))) for y in ys])
        w = max(0.0, 1 - ((x - col[0]) / col[1]) ** 2) if col else 0.0
        fresh += [min(1.0, w * 2.5) if (w > 0 and kk[1] - 0.45 < y < kk[2] + 0.12 and -1.15 < v.co.z < -0.06) else 0.0 for y, v in zip(ys, rows[-1])]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1): bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.attributes.new("fresh", "FLOAT", "POINT").data.foreach_set("value", fresh)      # verts are made x-row by y in this order
    for f in me.polygons: f.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(earth_mat())
    o.data.set_sharp_from_angle(angle=math.radians(50))           # the lips and the step edge break hard
    return o


def _cast(dg, frm, d):
    ok, hp, hn, _, ho, _ = bpy.context.scene.ray_cast(dg, Vector(frm), Vector(d).normalized())
    return (hp, hn) if ok and ho.name.startswith("trench_ground") else (None, None)


def _blob(name, at, r, m, rnd, squash=(1.0, 1.0, 0.7), sub=2, lumpy=0.22, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=at)
    o = bpy.context.active_object; o.name = name; o.scale = tuple(s * rnd.uniform(0.85, 1.15) for s in squash)
    ph = rnd.random() * 6
    for v in o.data.vertices: v.co *= 1 + lumpy * math.sin(13 * v.co.x / r * 0.1 + 9 * v.co.y / r * 0.1 + 7 * v.co.z / r * 0.1 + ph)
    for f in o.data.polygons: f.use_smooth = smooth
    o.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6.28)); o.data.materials.append(m); return o     # lying flat side down (any tilt read as balls in the air)


def dress(prefix, g, x0, x1, col, seed=3):
    """stones in the faces, roots out of the topsoil, clods on the floor / the fan / the parapet, the puddle"""
    rnd = random.Random(seed); out = []; dg = bpy.context.evaluated_depsgraph_get()
    stone = P.toon("trench_stone", "#c9bba4", "#7d6f5e", mid="#a29380", to_light=TO_LIGHT, soft=0.15)
    clodm = P.toon("trench_clod", "#94491c", "#5a2e16", mid="#7a3d18", to_light=TO_LIGHT, soft=0.15)      # the wall's own clay (#a8521f lit read as orange fruit)
    clodd = P.toon("trench_clod_top", "#6e4428", "#3a2416", mid="#553420", to_light=TO_LIGHT, soft=0.15)
    # stones half sunk in the walls (the clay layer: most of them; the topsoil: few)
    for i in range(int((x1 - x0) * 9)):
        x = rnd.uniform(x0 + 0.2, x1 - 0.2); z = rnd.uniform(FLOOR_D + 0.1, -0.25)
        front = rnd.random() < 0.55
        hp, hn = _cast(dg, (x, 0.2 if front else -0.1, z), (0, 1 if front else -1, 0))
        if hp is None or abs(hn.z) > 0.6: continue
        r = rnd.choice((0.012, 0.016, 0.02, 0.028, 0.04)); s = _blob(f"{prefix}_stone", hp - hn * r * 0.45, r, stone, rnd, (1.3, 1.0, 0.8), 2, 0.12)
        out.append(s)
    # roots: thin dark curves out of the topsoil, drooping
    cu = bpy.data.curves.new(prefix + "_roots", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.003; cu.bevel_resolution = 1
    for i in range(int((x1 - x0) * 14)):
        x = rnd.uniform(x0 + 0.1, x1 - 0.1); z = rnd.uniform(-0.3, -0.04); front = rnd.random() < 0.5
        hp, hn = _cast(dg, (x, 0.2 if front else -0.1, z), (0, 1 if front else -1, 0))
        if hp is None or abs(hn.z) > 0.7: continue
        ln = rnd.uniform(0.04, 0.12); sp = cu.splines.new("POLY"); n_ = 6; sp.points.add(n_ - 1)
        side = Vector((rnd.uniform(-0.4, 0.4), 0, 0))
        for j in range(n_):
            t = j / (n_ - 1); p = hp - hn * 0.01 + (hn + side) * ln * t + Vector((0, 0, -ln * 0.9 * t * t)) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.008 * t      # a kinked root, never a straight stick
            sp.points[j].co = (*p, 1.0); sp.points[j].radius = 1.0 - 0.7 * t
    ro = bpy.data.objects.new(prefix + "_roots", cu); bpy.context.scene.collection.objects.link(ro)
    ro.data.materials.append(P.toon("trench_root", "#9a7048", "#6a4a2e", to_light=TO_LIGHT, soft=0.1))      # mid brown: dark ones vanished on the topsoil, pale ones read as sticks; out.append(ro)
    # clods: along both wall feet, on the fire step, on the parapet; a fan of them on the collapse
    def drop(x, y, r, m):
        hp, hn = _cast(dg, (x, y, 2.0), (0, 0, -1))
        if hp is None: return None
        o = _blob(f"{prefix}_clod", hp + Vector((0, 0, r * 0.2)), r, m, rnd, (1.2, 1.0, 0.6), 1, 0.3, False); out.append(o)
        if r >= 0.035: out.extend(P.shell([o], LINE, thick=0.0025))       # the ref's big clods carry a line; small ones none (rings read as holes)
        return o      # faceted chunks with a lit top facet like the ref's (smooth round ones read as balls)
    for i in range(int((x1 - x0) * 6)):
        x = rnd.uniform(x0 + 0.2, x1 - 0.2)
        drop(x, rnd.choice((-0.5, -0.45, 0.38, 0.42)) + rnd.uniform(-0.04, 0.04), rnd.uniform(0.015, 0.035), clodm)
        if rnd.random() < 0.5: drop(x, rnd.uniform(0.6, 0.95), rnd.uniform(0.015, 0.03), clodm)
        drop(x, rnd.uniform(1.3, 2.4), rnd.uniform(0.03, 0.07), clodm)
    if col:
        xc, half = col
        for i in range(40):
            a = rnd.uniform(-1, 1); x = xc + a * half * 0.8; y = rnd.uniform(-0.7, 0.3)
            drop(x, y, rnd.uniform(0.018, 0.045) * (1.2 - abs(a) * 0.6), clodd if y < -0.55 and rnd.random() < 0.5 else clodm)
        for i in range(8):                                          # dark topsoil lumps that came down with the lip
            drop(xc + rnd.uniform(-0.5, 0.5) * half, rnd.uniform(-0.5, 0.0), rnd.uniform(0.035, 0.055), clodd)
    # the puddle in the drain: one water sheet at a level, only where the floor is under it
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(PUDDLE[0], -0.04, FLOOR_D - 0.03))
    w = bpy.context.active_object; w.name = prefix + "_puddle"; w.scale = (2.4, 0.9, 1); w.data.materials.append(water_mat()); out.append(w)
    out += P.shell([g], LINE, thick=0.012)
    return out


VIEWS = [  # (name, camera, aim, lens)  bay from x -4 to 4, collapse at x 1.6 on the rear wall
    ("close", (0.05, -0.38, -0.85), (0.55, 1.05, -0.55), 32),          # the front face at arm's length: layers, roots, stones, strokes
    ("bay", (-5.0, -3.2, 2.7), (0.8, 0.4, -1.2), 24),                   # in use: the whole bay from behind the parados
    ("inside", (-3.4, 0.05, -0.12), (3.0, 0.25, -1.0), 22),             # a man's eye down the trench
    ("collapse", (1.3, 0.95, 0.35), (1.6, -0.7, -0.9), 24),          # from the fire step across: the bite in the lip, the scar, the heap          # the damaged part, from the fire-step side
    ("lip", (0.6, -0.15, -0.2), (0.3, -1.3, 0.05), 30)]                 # up at the rear lip: grass over, roots, line on the sky
OWN_GROUND = True       # show.py drops its flat test plane: the trench IS the ground


def demo(x0=-4.0, x1=4.0):
    """for show.py: one fire bay with its traverses, a collapsed stretch, two courses of the approved sandbags on the parapet"""
    col = (1.6, 0.95)
    g = ground("trench_ground", x0, x1, col)
    bpy.context.view_layer.update()
    built = [g] + dress("trench", g, x0, x1, col)
    rnd = random.Random(21)
    pts = [(rnd.uniform(x0 - 3, x1 + 3), rnd.uniform(-3.2, -0.82), rnd.uniform(0.6, 1.0)) for _ in range(int((x1 - x0 + 6) * 30))]      # v1 9 a metre: tufts on bare ground
    pts = [p for p in pts if not (abs(p[0] - col[0]) < col[1] * 0.9 and p[1] > -1.2)]       # the bite has no grass left
    pts += [(rnd.uniform(x0 - 1, x1 + 1), rnd.uniform(-0.98, -0.87), rnd.uniform(0.8, 1.1)) for _ in range(int((x1 - x0) * 14))]   # a fringe right at the lip: it hangs over
    pts = [p for p in pts if not (abs(p[0] - col[0]) < col[1] * 0.9 and p[1] > -1.35 and rnd.random() < 0.8)]      # a ragged edge: a clean cut-out read as an oval blob
    for _ in range(40):                                              # grass along the bite's break, hanging over the scar (the bite read as a bare dip)
        x = col[0] + rnd.uniform(-0.75, 0.75) * col[1]; w = max(0.0, 1 - ((x - col[0]) / col[1]) ** 2) ** 1.5
        pts.append((x, _knots(x, None, None)[1] - 0.42 * w - rnd.uniform(0.04, 0.12), rnd.uniform(0.9, 1.2)))
    dry = [(rnd.uniform(x0 - 2, x1 + 2), rnd.uniform(2.0, 3.4), rnd.uniform(0.4, 0.7)) for _ in range(int((x1 - x0) * 3))]
    for p_, kind, nm, tall in ((pts, "green", "blade", (0.1, 0.26)), (dry, "dry", "blade_dry", (0.06, 0.16))):
        gr = P.meadow(p_, kind=kind, tall=tall, sway=0, name=nm)
        for v in gr.data.vertices:                                 # stand the blades on the real ground; over the lip they hang down
            v.co.z += max(height(v.co.x, v.co.y, x0, x1, col), -0.15)
        built.append(gr)
    SB = importlib.import_module("sandbag"); importlib.reload(SB)                  # the approved object, used as it is
    built += SB.wall("tpb", -2.6, 0.4, 1.36, courses=2, z0=0.33, seed=11, earth=False, torn=0, grass=False, marked=0.15)
    return built

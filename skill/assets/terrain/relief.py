"""TERRAIN 2: RELIEF + FOREST COVER (step 5, the world kit; round 3 = REBUILT on the hill refs the user picked 2026-12-04:
"you took wrong reference for the hill" -> Train 23.5 / 25 / 29 s, Samurai 19.5 s, Czech 3 s, Sniper 44 s; Cart is NOT
the hill ref). The MID relief: long low ridges, valley sides and a valley floor 50-800 m out, as ONE height term that
field_ground adds to its own (height() / ground() / z_at() take relief=dict(...)), so there stays ONE ground mesh and ONE
material, and every later piece stands on z_at(). The stage round (0, 0) stays level (field_ground's `flat` stages).
It also owns the MID / FAR FOREST on the hills (forest()); near hero trees stay piece 7.
    import field_ground as FG, relief as R
    g = FG.ground("tg_field", flat=[(0, 0, 3)], relief=dict(ridges=[([(x, y), ...], height, half_width), ...],
                  hills=[(x, y, radius, height)], valleys=[([(x, y), ...], depth, width)], roll=2.5, seed=3, calm=20.0))
    R.forest(g, density_k=1.0, edge=2.5, seed=11)      # season = the ground's

FEATURE LIST (the user's refs, frames in terrain/ref/hills/, zoomed + measured with tones.py and per-hue medians):
  - SHAPE: LOW and BROAD. Long ridgelines and valley sides ~10-20 deg (Train 23.5: both valley sides rise ~15 deg to a
    soft crest; 29: one long hillside ~12 deg along the track), crests ROUNDED and rising / falling a little along the
    line (saddles, knobs), outlines with lobes and spurs; never domes, lone bumps, peaks or lime bubbles.
  - A VALLEY THE EYE FOLLOWS: a near-flat open floor ~50-100 m wide between forested sides, running away into the haze
    and climbing in steps (Train 23.5: the line runs up the floor, "hill 1, 2, 3"); the far end closed by a paler ridge.
  - FOREST COVER: many SEPARATE small trees, crowns touching on the slopes and tops: round broadleaf crowns (lumpy, 3-6
    lobes, a leafy painted grain, a lit sun side and a darker side) mixed with narrow dark conifers (~1/4-1/3, tall thin
    spikes, a little tiered) standing above them; trees ~8-14 m against the people's ~1.7 m.
  - FOREST EDGE: irregular and LOW on the slope; the canopy breaks into single trees with their trunks showing, then
    scattered single trees on the open floor, then meadow / dry grass (23.5 floor #7e724a); clearings on the slopes.
  - DEPTH LAYERS: near = a smooth grassy MOUND, no trees, soft gradient, drawn blades (Samurai 19.5); mid = forested
    hills where each crown reads; far = the forest a lumpy painted texture, then a flat silhouette, paler and bluer
    (Train 23.5 far valley #888e9c-#96949c, near white; Czech 3 far pine wall #81949d with dark spikes #304a3e on its
    top edge; Sniper 44 far forest #8496ae, a sawtooth of tips on the skyline). Far mountains = piece 3 (Train 29 #4c6689).
  - SEASON = the forest colour (per-hue lit / mid / shade medians): autumn (Train 23.5 near) red #a4534a / #914445 /
    #7d3735, orange #bf753f / #aa5f3c / #7c472b, yellow #bb913b / #887145 / #61543b, a little olive #6f8052 / #455130,
    conifers dark blue-grey #2b3641-#384b55; summer (Czech 3) greens lit #88ae58-#89b150, mid #678c4b, shade
    #3f5f3a-#213c2b; winter (Sniper 44) pines heavy with snow lit #b6c1cc-#d6e3ef, shade #60728c-#7889a2, deep #45556c,
    the field white, scattered single pines in front, the forest denser up the slope, a few bare saplings; spring =
    no ref (knowledge): fresh light yellow-greens + a little blossom white. Night (Samurai) = the end light pass.
  - NOT RELIEF'S: blue far mountains (piece 3), the railway / road on the floor (4), grass blades (5), fields (6), near
    hero trees (7), the stream on the floor (8), hedges (10).
DRAWN LOOK: the ground keeps field_ground's material: open hill slopes = the field's own colour + a deep far side
(attribute "relief"; HILL_SAT neutral since r3), and a PAINTED CANOPY where the forest is dense (attribute "forest", written by forest(): crown-coloured
cells, dark gaps) so the gaps between instanced crowns read as forest and the far forest is paint. The trees are
instances of 4 drawn prototypes (Geometry Nodes Instance on Points, never one merged mesh): drawn tones by N.L toward the
house's drawn light like every approved prop, per-tree crown colours as instance attributes, FLOOR switch like the props
(the light field wires them: tint, falloff, haze), and an own-colour edge line that fades out past ~45-75 m (there it would
be thinner than ~2 px). The ground under a dense forest is a dark forest floor near the lens and a painted canopy far off.
MEASURED r3 (show_terrain clear; colours on the WORLD-HAZE diagnostic grabs = haze 60-700 m 0.6, falloff edge 0.9, in memory
only; relief_ours/diag_world): summer crowns lit #93b45b / mid #6f9d3b / shade #2c552c vs Czech #88ae58 / #678c4b /
#40603b; autumn red #bc4635, orange #cb7634, yellow #c49840 vs Train #a4534a / #bf753f / #bb903a (a step brighter: their
light is overcast); winter forest mid #9ba4bc / lit #c5c6c8 vs Sniper #8496ae / #bcc5d1; far valley end summer #8aa09c,
autumn #98989e, winter #b8c2cf vs Train 23.5 #888e9c-#96949c; stage frame: forest band 18-19 % (skyline median 0.22, forest
foot 0.40-0.42), the whole hill incl. its meadow slope ~28 %; forested slopes (area-weighted) p50 16.3 / p90 23.2 / p99
27.3 deg, max 30.5 off-frame; piece 1's stage box stays #88ae55 / #90b65d.
Under the approved presets as they are (haze 14-70 m 0.45, falloff x0.48 past 7.5 m) every hill + tree washes to a pale
grey ghost: the world-scale haze / per-view focus belongs to the end light pass."""
import json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons
OLD_TO_LIGHT = tuple(Vector((-0.46, -0.59, 0.67)).normalized())      # = presets.OLD_TO_LIGHT: the light field re-aims a drawn N.L built on it to the preset's sun


def _smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def _path(x, y, pts):
    """distance from (x, y) to the polyline, the arc length at the nearest point, the whole length"""
    best, along, run = 1e18, 0.0, 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0; ln = math.hypot(dx, dy) or 1e-6
        t = min(ln, max(0.0, ((x - x0) * dx + (y - y0) * dy) / ln))
        d = math.hypot(x - x0 - dx * t / ln, y - y0 - dy * t / ln)
        if d < best: best, along = d, run + t
        run += ln
    return best, along, run


def _smax(a, b, k):
    k = min(k, 2.0 * max(0.0, min(a, b)))      # the blend narrows to 0 at a foot (a fixed k stepped where a 2nd footprint began: cliffs)
    if k <= 1e-6: return max(a, b)
    h = max(k - abs(a - b), 0.0) / k; return max(a, b) + h * h * k * 0.25


def _ridge(x, y, pts, h, w, o):
    """a long LOW ridge along the polyline: round crest, a long soft foot (profile (1-u^2)^2: max slope ~1.54 h / w),
    the crest rising and falling +-15 % along the line (saddles, knobs), lobes + spurs (the point warped), the ends
    running out over ~w"""
    wx = x + 0.15 * w * noise.noise(Vector((x / w + o, y / w, 1.3)))
    wy = y + 0.15 * w * noise.noise(Vector((x / w, y / w + o, 2.9)))
    d, along, run = _path(wx, wy, pts)
    if d >= w: return 0.0
    u = d / w; pr = (1.0 - u * u) ** 2
    end = _smooth(min(along, run - along) / (w * 0.8) + 0.35)
    crest = 1.0 + 0.15 * noise.noise(Vector((x / (w * 1.4) + o, y / (w * 1.4), 3.7)))      # by position: keyed to arc length it jumped on the inside of a bend (47-deg cliffs)
    det = 0.035 * math.sqrt(pr) * noise.noise(Vector((x / (w * 0.3) + o, y / (w * 0.3), 4.4)))      # gentle knobs (0.12 of the old hills: 46-deg walls; 0.05 put p90 at 24 deg)
    return h * (pr * crest + det) * end


def _hill(x, y, hx_, hy_, r, h, o):
    """a round soft MOUND (the near grassy mound, Samurai 19.5): outline warped, no hill is a circle"""
    if abs(x - hx_) > r * 1.3 or abs(y - hy_) > r * 1.3: return 0.0
    wx = x - hx_ + r * 0.18 * noise.noise(Vector((x / r + o, y / r, 5.1))); wy = y - hy_ + r * 0.18 * noise.noise(Vector((x / r, y / r + o, 6.2)))
    u2 = (wx * wx + wy * wy) / (r * r)
    return h * (1.0 - u2) ** 2 if u2 < 1.0 else 0.0


def _cut(x, y, valleys):
    cut = 0.0
    for pts, depth, width in valleys:
        d, along, run = _path(x, y, pts)
        if d < width: cut = max(cut, depth * (1.0 - _smooth(d / width)) * _smooth(min(along, run - along) / (width * 1.5)))
    return cut


_MEMO, _MID = {}, [None]


def _parts(x, y, ridges, hills, valleys, seed):
    """(ridges height, mounds height, valley cut) at (x, y), memoised for one relief (ground(): z, mask and ridge_h of a vertex = one evaluation)"""
    mid = (id(ridges), len(ridges), id(hills), seed)
    if _MID[0] != mid: _MEMO.clear(); _MID[0] = mid
    key = (round(x, 2), round(y, 2)); v = _MEMO.get(key)
    if v is None:
        o = seed * 7.13; hr = 0.0
        for pts, h, w in ridges:
            xs_, ys_ = [p[0] for p in pts], [p[1] for p in pts]
            if min(xs_) - w * 1.25 < x < max(xs_) + w * 1.25 and min(ys_) - w * 1.25 < y < max(ys_) + w * 1.25:
                hr = _smax(hr, _ridge(x, y, pts, h, w, o + h * 0.37), 12.0)      # overlapping ridges join with a saddle, never summed into a dome
        hh = 0.0
        for hx_, hy_, r, h in hills: hh = _smax(hh, _hill(x, y, hx_, hy_, r, h, o), 3.0)
        v = _MEMO[key] = (hr, hh, _cut(x, y, valleys))
    return v


def z(x, y, ridges=(), hills=(), valleys=(), roll=0.0, seed=3, calm=45.0, **_):
    """the mid relief at (x, y): ridges = [([(x, y), ...], height, half width)] (long low ridges: valley sides, the closing
    ridge), hills = [(x, y, radius, height)] (round mounds), valleys = [([(x, y), ...], depth, width)] (a rounded U carved
    along the path), roll = the rolling floor between (m; ~70 m and ~25 m waves), full from 2.5 x `calm` m from (0, 0)"""
    hr, hh, cut = _parts(x, y, ridges, hills, valleys, seed)
    h = _smax(hr, hh, 3.0) - cut
    if roll:
        w = _smooth((math.hypot(x, y) - calm) / (calm * 1.5)); o = seed * 7.13
        if w > 0.0: h += roll * w * (noise.noise(Vector((x / 70.0 + o, y / 70.0, 7.7))) + 0.3 * noise.noise(Vector((x / 25.0, y / 25.0 + o, 8.8))))
    return h


def mask(x, y, ridges=(), hills=(), valleys=(), seed=3, **_):
    """0..1 = how much of a hill or valley this is (full past its first 3 m; the rolls stay out): field_ground's hill tones"""
    hr, hh, cut = _parts(x, y, ridges, hills, valleys, seed)
    return min(1.0, (max(hr, hh) + cut) / 3.0)


def ridge_h(x, y, ridges=(), hills=(), valleys=(), seed=3, **_):
    """the ridges' height alone (m): how far up a valley side this is (the forest's edge reads it)"""
    return _parts(x, y, ridges, hills, valleys, seed)[0]


# ---------------------------------------------------------------- FOREST (mid + far; near hero trees = piece 7)

def density(x, y, hr, edge=2.5, seed=11, near=40.0, edge_w=5.0):
    """0..1 forest at (x, y) from hr = ridge_h: starts `edge` m up a valley side (never on the floor), its edge in lobes
    (+-5 m up / down the slope over ~90 m) and ragged (+-2 m over ~28 m), clearings on the slopes, none inside `near` of the stage"""
    if hr < edge - 8.0: return 0.0
    o = seed * 3.7
    n = 5.0 * noise.noise(Vector((x / 90.0 + o, y / 90.0, 11.1))) + 2.0 * noise.noise(Vector((x / 28.0, y / 28.0 + o, 12.2)))
    f = _smooth((hr - edge + n) / edge_w)
    if f <= 0.0: return 0.0
    f *= 1.0 - _smooth((noise.noise(Vector((x / 140.0 + o, y / 140.0, 13.3))) - 0.4) / 0.1)      # a few clearings (Train 23.5 right: a dry-grass patch up the slope)
    return f * _smooth((math.hypot(x, y) - near - 15.0 * noise.noise(Vector((x / 60.0, y / 60.0 + o, 14.4)))) / 45.0)      # toward the stage the forest thins over 45 m into single trees down the slope (25 m: a bare slope under a hard edge), the edge wandering +-15 m (a plain distance drew a ruled arc)


def _tone(N, L, nl, cs, cl, lo=-0.05, hi=0.4):
    """drawn 3 tones by N.L (shade / mid / lit, hard borders) + each tone turning a little toward the light (soft 0.1)"""
    def mix(f, a, b):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"
        for s_, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, (int, float)): s_.default_value = v
            elif isinstance(v, str): s_.default_value = hx4(v)
            else: L.new(v, s_)
        return x.outputs[2]
    mid = mix(0.5, cs, cl)
    c = mix(P._step(N, L, nl, lo), cs, mid); c = mix(P._step(N, L, nl, hi), c, cl)
    k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; L.new(nl, k.inputs[0]); k.inputs[1].default_value = 0.1; k.inputs[2].default_value = 1.0
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(c, sc.inputs[0]); L.new(k.outputs[0], sc.inputs["Scale"])
    return sc.outputs[0], mix


def tree_mat(name, snow=None):
    """the crowns' / needles' drawn material: lit + shade colours per tree from the instance attributes "cl" / "cs",
    a leafy grain (NO PLASTIC), snow on the tiers' upper faces (snow = (lit, shade) or None), an own-colour edge line
    near the lens only, emission + diffuse under the FLOOR switch (the light field wires it like the props)"""
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry")
    # drawn N.L toward the house's drawn light, like every approved prop (presets._wire is meant to re-aim it to the
    # preset's sun, but its test n.type == "VECTOR_MATH" never matches Blender's "VECT_MATH": no drawn thing is re-aimed
    # today = the light owner's fix; these trees follow it then). A real-sun ratio (light(N) / light(up)) was tried:
    # in self-shadow both drop to sky light, the ratio goes back to ~1 and the crowns drew stair-step stripes.
    nl = P._dot(N, L, geo.outputs["Normal"], OLD_TO_LIGHT)
    at = []
    for a in ("cl", "cs"):
        n = N.new("ShaderNodeAttribute"); n.attribute_type = "INSTANCER"; n.attribute_name = a; at.append(n.outputs["Color"])
    c, mix = _tone(N, L, nl, at[1], at[0], -0.05, 0.42)
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.6; L.new(geo.outputs["Position"], vo.inputs["Vector"])      # leaf clusters ~0.6 m (the refs' crowns carry a painted leafy grain), world space: no two trees alike
    sp = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sp.inputs[0])
    fl = N.new("ShaderNodeMath"); fl.operation = "MULTIPLY"; L.new(P._step(N, L, vo.outputs["Distance"], 0.32, more=False), fl.inputs[0]); L.new(P._step(N, L, sp.outputs["Red"], 0.55), fl.inputs[1])
    g = N.new("ShaderNodeMapRange"); g.inputs["To Min"].default_value = 1.0; g.inputs["To Max"].default_value = 0.86; L.new(fl.outputs[0], g.inputs["Value"])
    s1 = N.new("ShaderNodeVectorMath"); s1.operation = "SCALE"; L.new(c, s1.inputs[0]); L.new(g.outputs[0], s1.inputs["Scale"]); c = s1.outputs[0]
    if snow:      # Sniper 44: the tiers white with a blue shade side, the dark needles only under each tier
        nz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nz.inputs[0])
        sn, _ = _tone(N, L, nl, snow[1], snow[0], 0.42, 0.7)      # most of a tier in its blue shade / mid, the lit band only toward the sun (Sniper 44 forest mid #8496ae)
        c = mix(P._step(N, L, nz.outputs["Z"], 0.12), c, sn)
    # own-colour edge line (look skill 2d): |N.I| small = the silhouette, a dark shade of the tree's own colour; gone
    # past ~70 m (thinner than ~2 px there: no line)
    ni = N.new("ShaderNodeMath"); ni.operation = "ABSOLUTE"; L.new(P._dot(N, L, geo.outputs["Normal"], geo.outputs["Incoming"]), ni.inputs[0])
    cam = N.new("ShaderNodeCameraData"); fd = N.new("ShaderNodeMapRange"); fd.inputs["From Min"].default_value = 45.0; fd.inputs["From Max"].default_value = 75.0
    fd.inputs["To Min"].default_value = 0.55; fd.inputs["To Max"].default_value = 0.0; L.new(cam.outputs["View Distance"], fd.inputs["Value"])
    ln = N.new("ShaderNodeMath"); ln.operation = "MULTIPLY"; L.new(P._step(N, L, ni.outputs[0], 0.2, more=False), ln.inputs[0]); L.new(fd.outputs[0], ln.inputs[1])
    dk = N.new("ShaderNodeVectorMath"); dk.operation = "SCALE"; L.new(c, dk.inputs[0]); dk.inputs["Scale"].default_value = 0.45
    c = mix(ln.outputs[0], c, dk.outputs[0])
    d, e, mx, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(c, d.inputs["Color"]); L.new(c, e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


# the 4 tree prototypes (metres; trunk base at the origin). Round broadleaf + oval broadleaf + conifer + bare (winter)
_ROUND = [(0.0, 0.0, 5.2, 2.6), (1.7, 0.3, 4.5, 1.9), (-1.5, 0.9, 4.7, 2.0), (0.3, -1.6, 4.4, 1.8), (-0.4, -0.2, 6.8, 1.9), (0.9, 1.3, 6.1, 1.6)]
_OVAL = [(0.0, 0.0, 4.4, 1.7), (0.2, 0.1, 6.2, 1.8), (0.0, -0.1, 8.0, 1.4), (0.6, 0.5, 5.4, 1.2), (-0.5, -0.4, 6.8, 1.1)]
_TIERS = [(1.4, 1.9, 4.0), (3.7, 1.5, 3.6), (5.9, 1.15, 3.2), (7.9, 0.75, 3.0)]      # (base z, radius, height): narrow tiered spike ~11 m


def _proto(name, kind, mats, coll):
    bm = bmesh.new()
    def faces_new(f, i):
        for x in f: x.material_index = i
    def blob(x, y, z_, r, i):
        v = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation((x, y, z_)))["verts"]
        for q in v: q.co += (q.co - Vector((x, y, z_))).normalized() * r * 0.08 * noise.noise(q.co * 0.9)      # lumpy, never a ball
        faces_new({f for q in v for f in q.link_faces}, i)
    def cone(z0, r0, r1, h, i, seg=8, tilt=None):
        mt = Matrix.Translation((0, 0, z0 + h / 2))
        if tilt: mt = tilt @ mt
        v = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r0, radius2=r1, depth=h, matrix=mt)["verts"]
        faces_new({f for q in v for f in q.link_faces}, i)
    if kind == "round":
        cone(0.0, 0.3, 0.2, 4.0, 1, 6)
        for b in _ROUND: blob(*b, 0)
    elif kind == "oval":
        cone(0.0, 0.24, 0.16, 3.6, 1, 6)
        for b in _OVAL: blob(*b, 0)
    elif kind == "conifer":
        cone(0.0, 0.22, 0.14, 2.0, 1, 6)
        for z0, r, h in _TIERS: cone(z0, r, 0.0, h, 0)
    else:      # bare sapling (winter, Sniper 44): a thin trunk + 5 branches up and out
        cone(0.0, 0.16, 0.02, 7.0, 1, 6)
        for i in range(5):
            a = i * 2.4; zb = 2.4 + i * 0.7
            cone(0.0, 0.07, 0.01, 2.6 - i * 0.25, 1, 4, Matrix.Translation((0, 0, zb)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(0.75, 4, "X"))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = kind != "bare"
    me.set_sharp_from_angle(angle=math.radians(50))      # a tier's side never blends with its underside (winter: the snow read as white tips only)
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location.z = -300.0      # under the ground: the instances reset it
    return o


def forest(g, density_k=1.0, edge=2.5, spacing=4.5, scatter=None, near=40.0, far=800.0, back=-120.0, seed=11, season=None, size=1.2):
    """trees on the relief: a jittered grid every `spacing` m (thinned with distance past 150 m: the painted canopy fills
    between far off), each kept by density() (x density_k), the edge zone giving smaller, scattered single trees, plus a
    few lone trees (`scatter` of the candidates) on the open floor. Kind + colours from seasons ("kinds", "crowns",
    "conifer", "snow"). Stands on z_at, sunk 0.4 m (never floats on a slope). Writes the ground's "forest" attribute
    (the painted canopy). back = no trees nearer the lens side than y = back (shortcut: every view looks +y; widen for a
    film whose lens turns round). size = tree scale (1.2: round ~10 m, conifers 13-19 m: Train's trees ~3-4 wagon
    heights). -> the instancing object"""
    import field_ground as FG
    t = g["terrain"]; rl = json.loads(t.get("relief") or "{}"); s = seasons.SEASONS[season or t["season"]]
    rnd = random.Random(seed); sc = bpy.context.scene
    coll = bpy.data.collections.new("tg_trees"); sc.collection.children.link(coll)
    trunk = P.toon("tg_tree_trunk", *s["trunk"], to_light=OLD_TO_LIGHT, soft=0.1)
    leaf, needle = tree_mat("tg_tree_crown"), tree_mat("tg_tree_needle", s.get("snow") if s.get("snow_on") else None)
    for i, k in enumerate(("round", "oval", "conifer", "bare")): _proto(f"tg_tree_{i}_{k}", k, (needle if k == "conifer" else leaf, trunk), coll)
    kinds, crowns = s["kinds"], s["crowns"]; ew = s.get("edge_w", 5.0)
    scatter = s.get("lone", 0.004) if scatter is None else scatter
    V, A = [], dict(kind=[], sv=[], rot=[], cl=[], cs=[])
    def jit(hexc, k):
        c = hx4(hexc); return (c[0] * k, c[1] * k, c[2] * k, 1.0)      # linear
    n = int((2 * far) / spacing)
    for i in range(n + 1):
        for j in range(n + 1):
            x = -far + i * spacing + rnd.uniform(-0.45, 0.45) * spacing; y = -far + j * spacing + rnd.uniform(-0.45, 0.45) * spacing
            d = math.hypot(x, y)
            if d > far or y < back: continue
            thin = (1.0 + max(0.0, d - 250.0) / 300.0) ** -2      # far: fewer trees, the canopy paint between
            f = density(x, y, ridge_h(x, y, **rl), edge, seed, near, ew) * density_k
            lone = f < 0.05 and d > near + 15.0 and rnd.random() < scatter
            if not lone and rnd.random() > f * thin: continue
            # kind: conifer stands in patches (Train 23.5: dark spikes in groups), the rest broadleaf
            wk = list(kinds); wk[2] *= 1.0 + 0.9 * noise.noise(Vector((x / 70.0, y / 70.0, 21.0)))
            r_ = rnd.random() * sum(wk); k = 0
            while k < 3 and r_ > wk[k]: r_ -= wk[k]; k += 1
            young = 0.7 + 0.3 * min(1.0, f * 2.0) if not lone else rnd.uniform(0.6, 1.0)      # the edge's trees smaller (young growth)
            w_ = rnd.uniform(0.72, 1.3) * young * size; h_ = w_ * rnd.uniform(0.9, 1.2) * (rnd.uniform(0.9, 1.35) if k == 2 else 1.0)
            if k == 2:
                lit, sh = s["conifer"]
            else:      # colours in patches (groups of one colour) + a random mix
                pi = 0.5 + 0.5 * noise.noise(Vector((x / 45.0, y / 45.0, 22.0 + seed)))
                lit, sh = crowns[min(len(crowns) - 1, int((0.55 * rnd.random() + 0.45 * pi) * len(crowns)))]
            vk = rnd.uniform(0.9, 1.08)
            V.append((x, y, FG.z_at(g, x, y) - 0.4)); A["kind"].append(k); A["sv"].append((w_, w_, h_)); A["rot"].append(rnd.uniform(0, 6.283))
            A["cl"].append(jit(lit, vk)); A["cs"].append(jit(sh, vk))
    me = bpy.data.meshes.new("tg_forest"); me.from_pydata(V, [], [])
    for nm, typ, dom in (("kind", "INT", "value"), ("sv", "FLOAT_VECTOR", "vector"), ("rot", "FLOAT", "value"), ("cl", "FLOAT_COLOR", "color"), ("cs", "FLOAT_COLOR", "color")):
        at = me.attributes.new(nm, typ, "POINT"); flat = [c for v in A[nm] for c in v] if typ in ("FLOAT_VECTOR", "FLOAT_COLOR") else A[nm]
        at.data.foreach_set(dom, flat)
    o = bpy.data.objects.new("tg_forest", me); sc.collection.objects.link(o)
    ng = bpy.data.node_groups.new("tg_forest", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links; gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    io = N.new("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
    def nat(nm, typ):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = nm; return a.outputs["Attribute"]
    rz = N.new("ShaderNodeCombineXYZ"); L.new(nat("rot", "FLOAT"), rz.inputs["Z"]); er = N.new("FunctionNodeEulerToRotation"); L.new(rz.outputs[0], er.inputs[0])
    L.new(gi.outputs[0], io.inputs["Points"]); L.new(ci.outputs[0], io.inputs["Instance"]); L.new(nat("kind", "INT"), io.inputs["Instance Index"])
    L.new(er.outputs[0], io.inputs["Rotation"]); L.new(nat("sv", "FLOAT_VECTOR"), io.inputs["Scale"]); L.new(io.outputs[0], go.inputs[0])
    o.modifiers.new("forest", "NODES").node_group = ng
    # the painted canopy on the ground (field_ground reads "forest"): the same density, per ground vertex
    gm = g.data; rh = gm.attributes.get("ridge_h")
    if rh:
        vals = [0.0] * len(gm.vertices); hv = [0.0] * len(gm.vertices); rh.data.foreach_get("value", hv)
        co = [0.0] * (3 * len(gm.vertices)); gm.vertices.foreach_get("co", co)
        for q, h in enumerate(hv):
            if h > edge - 8.0: vals[q] = density(co[3 * q], co[3 * q + 1], h, edge, seed, near, ew) * density_k
        fa = gm.attributes.get("forest") or gm.attributes.new("forest", "FLOAT", "POINT"); fa.data.foreach_set("value", vals)
    print("FOREST", season or t["season"], "trees", len(V), "by kind", [A["kind"].count(k) for k in range(4)])
    return o


# ---------------------------------------------------------------- the demo place
# The stage (0, 0) sits on the near edge of a valley floor. The floor runs across in front of the people, then turns
# away to the left-back and climbs up into the haze between two forested ridges (the valley the eye follows: Train
# 23.5). The right ridge faces the stage lens straight on: the band of forested hills behind the heads (refs 20-30 % of
# the frame); a paler closing ridge ends the valley; a soft grassy mound at the right (Samurai 19.5).
RIDGES = [([(700.0, 240.0), (300.0, 210.0), (60.0, 215.0), (-27.0, 268.0), (-62.0, 432.0), (-47.0, 812.0)], 56.0, 215.0),     # W 235 reached the stage: the flat stage pinched 4 m of foot into a 45-deg wall behind the people     # the facing ridge: the band behind the heads, then the away-valley's right side
          ([(-772.0, 60.0), (-492.0, 150.0), (-442.0, 400.0), (-412.0, 800.0)], 52.0, 225.0),                                   # the away-valley's left side
          ([(-760.0, 760.0), (-300.0, 765.0), (100.0, 740.0), (700.0, 700.0)], 80.0, 300.0)]      # its long foot = the valley floor climbing to it (Train 23.5)                                     # the closing ridge, far and pale
HILLS = [(13.0, 26.0, 12.0, 2.2)]                                                                                                 # the near grassy mound
VALLEYS = [([(650.0, 32.0), (250.0, 30.0), (0.0, 36.0), (-150.0, 60.0), (-245.0, 200.0), (-250.0, 450.0), (-232.0, 800.0)], 2.5, 32.0)]      # the floor's stream bed (water = piece 8)
RELIEF = dict(ridges=RIDGES, hills=HILLS, valleys=VALLEYS, roll=2.5, seed=3, calm=20.0)

VIEWS = [  # (name, camera, aim, lens)
    ("stage", (0.35, -4.6, 1.15), (0.05, 1.0, 1.15), 30),        # field_ground's stage lens: the forested ridge behind the heads
    ("wide", (10.0, -24.0, 5.0), (0.0, 40.0, 3.0), 24),          # the people small, the valley floor and the ridges across
    ("valley", (-250.0, 230.0, 45.0), (-252.0, 430.0, -40.0), 20)]  # Train 23.5: 45 m up, ~23 deg down along the valley: the forested sides fill the frame's sides (26 m up: the open floor filled the lower half)


def demo(season="summer"):
    """for show_terrain.py: piece 1's demo field (banks, worn spots, tufts, flowers) on the relief, and the forest"""
    import importlib, field_ground as FG; importlib.reload(FG)
    g = FG.ground("tg_field", season=season, worn=[(3.2, 4.5, 1.6), (-5.0, 11.5, 2.4)], flat=[(0.0, 0.0, 3.0)], banks=FG.BANKS, relief=RELIEF)
    keep = [(-0.6, 0.0, 0.35), (0.7, 0.3, 0.35)]      # the people's feet
    return [o for o in (g, FG.tufts(g, centre=(0.2, -1.2), radius=4.5, keep_off=keep), FG.flowers(g, centre=(0.0, 4.0), radius=12.0, keep_off=keep), forest(g, near=55.0)) if o]      # single trees from ~55 m, full forest past ~100 m up the slope (from 40 m full its nearest trees made the skyline and hid the hill)

"""TERRAIN 3: FAR RIDGES (step 5, the world kit; user 2026-12-04 "Yes, piece 3"). The FAR relief: 2-4 layered hill /
mountain silhouettes round the place, behind piece 2's hills, each a step paler and bluer (painted aerial perspective),
so a lens sees layered depth instead of one ridge then sky, and no high lens sees the ground mesh's edge
(field_ground far = 800 m: the nearest layer starts AT that edge and climbs out of it, same height, no step, no gap).
    import field_ground as FG, ridges as RG
    g = FG.ground(...)                                  # piece 1 + 2
    RG.ridges(layers=[dict(dist=1300, height=230, span=700, rough=0.4, peak=0.0, bumps=16, tex=1.0, step=0.6), ...],
              season="summer", seed=7, g=g)             # g: the nearest layer meets its edge; season = g's by default
Per layer (all open): dist = crest radius (m) round `centre`, height = mean crest height (m), span = one hill's width
along the crest (m), rough = how much the crest rises / falls (0-1: saddles + knobs), peak = 0 rounded forested hills ..
1 a mountain range with peaks, depth = the front slope's length (m), bumps = forest tips on the crest (m tall, 0 = off),
tex = the painted pine streaks (0 = a flat silhouette), step = 0-1 toward the hour's air colour, relief = sun / shade
sides (painted), skirt = this layer climbs out of the ground's edge (default: the first layer when g is given).

FEATURE LIST (the user's refs, zoomed + measured with tones.py; boxes in the report):
  - HOW MANY: 2-3 far layers behind the last near hill (Czech 0.5 / 5: a pine-forest wall, then a paler low rounded hill
    behind it; Train 29: the hazy far valley forest, then a big mountain range, its nearer left mountain a step darker;
    Samurai 19.5: two long ranges; Sniper 44: the snowy far ridge, then a paler snow hill).
  - HEIGHT IN FRAME: each layer peeks 1-6 % of the frame over the one in front (Czech 5 pine wall 6 %, the hill behind
    it under 1 %; Czech 0.5 4 %); a big mountain 13 % (Train 29, 0.29-0.42 of the frame); the valley lens (Train 23.5)
    closes on pale layers low in the frame with sky above.
  - SILHOUETTE: near far-layer = low ROUNDED forested hills, a long gentle crest line with a SAWTOOTH OF PINE TIPS on top
    (Czech 3 / 5, Sniper 44); behind = smooth rounded hills, flat paint; the last = a MOUNTAIN RANGE: broad slopes
    ~15-25 deg in frame, soft peaks + saddles, never spires (Train 29, Samurai); no two layers the same outline.
  - TEXTURE LEFT: the nearest layer keeps the forest as faint vertical pine streaks and dark spikes on its top edge
    (Czech 3: dark #7c8d98 vs lit #93a1aa = +-8 % value); everything behind is a FLAT silhouette (Train 29 #4e6688 top to
    foot, shade = lit; Sniper far #7e9bc2 dark/lit within 3 %).
  - COLOUR STEP (measured): each layer goes about a third of the way from the one in front to the sky/air colour:
    Czech pine wall #8898a1 -> hill behind #a0acb2 -> sky #dfd2c1 (luma 0.59 -> 0.67 -> 0.83, less saturated each);
    Train 29 left range #485f7f -> right range #4e6688 -> foot haze #586178; Sniper 44 snow ridge #7e9bc2 -> #85a2c8
    under a sky #789ac7 (far snow = the sky's value, bluer than the near snow forest #b9c6d4); Samurai night #5b6e96 /
    #596c94 under #576483; Train 23.5 far ranges #7c8999 / #8393a3, the valley end haze #8c919e-#979b9f.
  - HAZE LIES LOW: a layer's foot a step paler than its crest where it meets the layer in front (Czech 5: the pale band
    under the pine wall; Train 29: the foot haze #586178 under the #4e6688 range): no hard seam between layers.
  - WINTER (Sniper 44): the far ridges are snow, pale blue, the pines on them only a faint darker-blue texture; snow
    never greys: it goes blue with distance. Mountains carry snow caps in spring (knowledge; no spring ref).
  - WHERE THEY MEET PIECE 2: the far layers rise right behind the last forested hill (the closing ridge at ~760 m), the
    nearest one starts at the ground's edge with the edge's own height and colour (the field's haze), climbing out of it.
LIGHT: the layers are self-lit paint (emission), named "air_ridge_*" so the light field's _wire skips them (its falloff
edge_k + 14-70 m haze are ground-scale: they would turn 3 km mountains into a dark wash, the step-2 lesson) and they keep
their own painted steps. They still READ THE FIELD: the hour's lit Tint and the hour's air colour (HazeCol) come from
the scene's light-field group (presets.TAG), so every preset / sky retints them at apply(); the end light pass tunes the
step values + haze colours in one place. No shadows cast (a 6 km thing in the sun's shadow map).
MEASURED (clear, WORLD-HAZE diagnostic grabs = haze 60-700 m 0.6, falloff edge 0.9 in memory only; per layer by hiding it:
ridges_ours/masks): summer L0 #718ea8 (pine streaks #5c7ea4 / #819aac) -> L1 #7e9ab4 -> L2 #839ebb (luma 0.54 / 0.59 /
0.61) vs Czech pine wall #8898a1 -> hill #a0acb2 (warm sky: ours bluer under a blue one) and Sniper far #7e9bc2 -> #85a2c8;
autumn #7a8ba8 -> #8b97b3 -> #8b9cba (Train 23.5 far ranges #7c8999 / #8393a3, Train 29 foot haze #586178: mauve-grey);
winter #8298b8 (snow streaks #9cabc0) -> #859dbd -> #879fc0 vs Sniper 44 #7e9bc2 -> #85a2c8. The range sits at the sky's
value over the stage lens's forest (#859fbc vs sky #79a1ca), 5 % of the stage frame, 7 % of the wide; the valley lens:
L0 9 %, L1 4 %, L2 8 %. GEOMETRY LIMIT of the demo place: the valley lens's top edge (+19 deg, 45 m up) = the stage lens's
forest skyline (15-21 deg), so a range the stage lens sees over its forest fills the valley lens's top (sky 4.8 %, was
~20 %); the big range is peaked with deep saddles so both lenses keep some sky. L3 (4600 m) shows only from high lenses."""
import math, os, random, sys
try:
    import bpy, bmesh
except ImportError:      # the crest maths also runs outside Blender (offline layout preview)
    bpy = bmesh = None

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "light"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
from cl_lib import hx4
import seasons


# ---------------------------------------------------------------- crest maths (pure python)
_GR = {}


def _grads(n, seed):
    k = (n, seed)
    if k not in _GR:
        r = random.Random(seed * 7919 + n); _GR[k] = [r.uniform(-1.0, 1.0) for _ in range(n)]
    return _GR[k]


def _n1(x, n, seed):
    """1D gradient noise, PERIODIC over n cells (a ring closes without a seam behind the lens), about -1..1"""
    g = _grads(n, seed); i = math.floor(x); t = x - i; f = t * t * t * (t * (t * 6 - 15) + 10)
    a, b = g[i % n] * t, g[(i + 1) % n] * (t - 1.0)
    return 2.0 * (a + f * (b - a))


def _fbm(x, n, seed, octaves=3):
    s, amp, tot = 0.0, 1.0, 0.0
    for o in range(octaves):
        s += amp * _n1(x * 2 ** o, n * 2 ** o, seed + o * 31); tot += amp; amp *= 0.5
    return s / tot * 1.6      # ~ -1..1


def _lay(lay, i, seed):
    """a layer's parameters with the defaults filled in"""
    d = dict(dist=1500.0, height=300.0, span=None, rough=0.35, peak=0.0, depth=None, bumps=0.0, tex=0.0, step=0.7, relief=0.0, skirt=None, foot=0.08)
    d.update(lay); d["span"] = d["span"] or d["dist"] * 0.45; d["depth"] = d["depth"] or d["dist"] * 0.3
    d["_s"] = seed * 101 + i * 13; d["_n"] = max(3, round(2 * math.pi * d["dist"] / d["span"]))
    return d


def crest(az, L):
    """crest height (m) at azimuth az (deg, 0 = +y, + = toward +x) of a filled layer L: rounded hills (peak 0) rise and
    fall smoothly; a range (peak 1) = ridged noise: soft pointed tops, wide rounded saddles; plus small knobs"""
    x = math.radians(az) * L["dist"] / L["span"]
    a = _fbm(x, L["_n"], L["_s"])
    f = (1.0 - L["peak"]) * (0.5 + 0.5 * max(-1.0, min(1.0, a))) + L["peak"] * max(0.0, 1.0 - math.sqrt(a * a + 0.08)) / 0.717      # soft-topped peaks (|a| drew spires)
    det = 0.045 * _fbm(x * 5.0, L["_n"] * 5, L["_s"] + 7, 2)      # knobs + spurs: no two layers the same smooth line
    return L["height"] * max(0.08, 1.0 - L["rough"] + 2.0 * L["rough"] * f + det)


def rc(az, L):
    """crest radius at az: the line wanders +-7 % (never a ring drawn with a compass from an off-centre lens)"""
    return L["dist"] * (1.0 + 0.07 * _fbm(math.radians(az) * L["dist"] / (L["span"] * 2.3), max(3, L["_n"] // 2), L["_s"] + 3, 2))


def _prof(t):
    """cross-section: t = -1 front foot .. 0 crest .. +1 back foot; rounded crest, soft feet"""
    return (1.0 - t * t) ** 2 if -1.0 < t < 1.0 else 0.0


def _smax(a, b, k):
    h = max(k - abs(a - b), 0.0) / k; return max(a, b) + h * h * k * 0.25


def _smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- Blender: the light field link + material
AIR = (0.53, 1.5, 0.74)      # (hue, saturation, value) on the hour's haze colour = the far AIR the layers step toward: the
#                              field's haze is the pale air lying on the ground; a far layer stands against the sky at about
#                              the sky's value (refs never paler than the sky behind: Sniper 44 far #85a2c8 under #789ac7).
#                              Measured summer / clear: AIR (1.0, 1.0) -> the range #b0bec8, a pale ghost over a #79a1ca
#                              sky; sat 1.8 -> teal #72a2bc; hue 0.53 = a step toward blue-violet like the refs.
def _field(tag=None):
    """the scene's light-field group (presets.TAG), made with its sockets if no preset ran yet (presets._group keeps the
    datablock and rebuilds its nodes at every apply(): the ridges follow every preset / sky)"""
    if tag is None:
        PRm = sys.modules.get("presets"); tag = getattr(PRm, "TAG", "pack_light")
    g = bpy.data.node_groups.get(tag)
    if g: return g
    g = bpy.data.node_groups.new(tag, "ShaderNodeTree")
    g.interface.new_socket("NL", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 1.0
    for n_, t_ in (("Field", "NodeSocketFloat"), ("Tint", "NodeSocketColor"), ("Haze", "NodeSocketFloat"), ("HazeCol", "NodeSocketColor"), ("ShadeF", "NodeSocketFloat"), ("ShadeCol", "NodeSocketColor")):
        g.interface.new_socket(n_, in_out="OUTPUT", socket_type=t_)
    N = g.nodes; go = N.new("NodeGroupOutput")      # until a preset runs: white tint, clear's air
    go.inputs["Field"].default_value = 1.0; go.inputs["Tint"].default_value = hx4("#ffffff"); go.inputs["HazeCol"].default_value = hx4("#b8d4f0")
    return g


def _m(N, L, op, a, b=None, clamp=False):
    n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]


def _mix(N, L, f, a, b, blend="MIX"):
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = blend
    for s_, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b)):
        if isinstance(v, str): s_.default_value = hx4(v)
        elif isinstance(v, (int, float)): s_.default_value = v
        else: L.new(v, s_)
    return x.outputs[2]


def _rng(N, L, v, lo, hi, a=0.0, b=1.0):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi
    r.inputs["To Min"].default_value = a; r.inputs["To Max"].default_value = b; L.new(v, r.inputs["Value"]); return r.outputs[0]


def ridge_mat(name, s, L_, field):
    """one layer's paint: the far land's colour (season "ridge" lit / dark, pine streaks + tips "ridge_pine", snow
    "ridge_snow" by height), painted sun / shade sides from the real sun (light(N) / light(up): any preset, shadows
    cancel), x the hour's Tint, then toward the hour's air colour by the layer's step (+ more at its foot: haze lies
    low); the skirt (attribute "skirt") blends to the ground's own far look (x Field, + Haze) where it meets the edge"""
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"      # never one of the place's lamps
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    def att(a):
        n = N.new("ShaderNodeAttribute"); n.attribute_name = a; return n.outputs["Fac"]
    hz, tip, sk = att("hz"), att("tip"), att("skirt")
    lit, dark = s["ridge"]
    c = lit
    if L_["tex"] > 0.0:      # pine streaks: noise stretched up (world space, ~6 m across, ~45 m tall), hard-ish steps
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 6.0, 1 / 6.0, 1 / 45.0); L.new(pos, mp.inputs["Vector"])      # lint:ok
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 2.0; L.new(mp.outputs[0], nz.inputs["Vector"])
        c = _mix(N, L, _m(N, L, "MULTIPLY", _rng(N, L, nz.outputs["Fac"], 0.47, 0.56), L_["tex"]), lit, dark)
        c = _mix(N, L, _m(N, L, "MULTIPLY", _rng(N, L, nz.outputs["Fac"], 0.6, 0.66), L_["tex"] * 0.7), c, s["ridge_pine"])
    c = _mix(N, L, tip, c, s["ridge_pine"])      # the tips on the crest: the pines' own dark
    sn = s.get("ridge_snow")
    if sn:      # snow above a height share of the crest, its edge broken by noise (winter: cap 0 = all snow)
        col, cap = sn      # (winter needs none: its "ridge" colours ARE snow)
        nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.004; nz2.inputs["Detail"].default_value = 4.0; L.new(pos, nz2.inputs["Vector"])
        e = _m(N, L, "ADD", hz, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", nz2.outputs["Fac"], 0.5), 0.5))
        c = _mix(N, L, _m(N, L, "MULTIPLY", _rng(N, L, e, cap - 0.02, cap + 0.02), _m(N, L, "SUBTRACT", 1.0, tip)), c, col)
    if L_["relief"] > 0.0:      # painted sun / shade sides (field_ground's ratio): sun-facing a step paler, far side deeper (snow: bluer)
        def _light(normal=None):
            d_ = N.new("ShaderNodeBsdfDiffuse"); d_.inputs["Color"].default_value = hx4("#ffffff")
            if normal: L.new(normal, d_.inputs["Normal"])
            s2 = N.new("ShaderNodeShaderToRGB"); L.new(d_.outputs[0], s2.inputs[0]); bw = N.new("ShaderNodeRGBToBW"); L.new(s2.outputs["Color"], bw.inputs[0]); return bw.outputs[0]
        up = N.new("ShaderNodeCombineXYZ"); up.inputs["Z"].default_value = 1.0
        r = _m(N, L, "DIVIDE", _light(), _m(N, L, "MAXIMUM", _light(up.outputs[0]), 1e-4))
        k = L_["relief"]
        c = _mix(N, L, _m(N, L, "MULTIPLY", _rng(N, L, r, 1.02, 1.25), 0.35 * k), c, "#ffffff")
        c = _mix(N, L, _m(N, L, "MULTIPLY", _rng(N, L, r, 0.95, 0.6), 0.45 * k), c, s["ridge_deep"])
    gn = N.new("ShaderNodeGroup"); gn.node_tree = field; gn.name = "RIDGE_FIELD"      # NOT "PACK_FIELD": presets.unwire never takes it apart
    c = _mix(N, L, 1.0, c, gn.outputs["Tint"], "MULTIPLY")
    k = _m(N, L, "ADD", L_["step"], _m(N, L, "MULTIPLY", _rng(N, L, hz, 0.45, 0.0), L_["foot"]))
    air = N.new("ShaderNodeHueSaturation"); air.name = "AIR"; L.new(gn.outputs["HazeCol"], air.inputs["Color"])
    air.inputs["Hue"].default_value, air.inputs["Saturation"].default_value, air.inputs["Value"].default_value = AIR
    own = _mix(N, L, _m(N, L, "MINIMUM", k, 0.97), c, air.outputs["Color"])
    # the skirt: the ground's own far look where it meets the edge = field_ground's PAINTED CANOPY (crown-coloured lumps
    # ~5 m with dark gaps, the season's "canopy"), x Tint x Field, then the field's haze, as the ground gets it (a flat
    # skirt drew a straight line along the edge from the high lens)
    cc = s.get("canopy") or (s["ridge_pine"], lit)
    wp = N.new("ShaderNodeTexNoise"); wp.inputs["Scale"].default_value = 0.08; wp.inputs["Detail"].default_value = 2.0; L.new(pos, wp.inputs["Vector"])
    wv = N.new("ShaderNodeVectorMath"); wv.operation = "MULTIPLY_ADD"; L.new(wp.outputs["Color"], wv.inputs[0]); wv.inputs[1].default_value = (5.0, 5.0, 5.0); L.new(pos, wv.inputs[2])      # lint:ok
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.2; L.new(wv.outputs[0], vo.inputs["Vector"])
    cr = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cr.inputs[0]); gap, *cw = cc; cn = cw[0]
    for i_, c_ in enumerate(cw[1:], 1): cn = _mix(N, L, _m(N, L, "GREATER_THAN", cr.outputs["Red"], i_ / len(cw)), cn, c_)
    cn = _mix(N, L, _m(N, L, "GREATER_THAN", vo.outputs["Distance"], 0.62), cn, gap)      # field_ground's crown share past 420 m
    cn = _mix(N, L, att("gf"), s["grass"], cn)      # the ground's forest attribute at its edge: canopy where piece 2's forest reaches it, grass where it doesn't
    cn = _mix(N, L, tip, cn, s["ridge_pine"])
    gc = _mix(N, L, gn.outputs["Field"], "#000000", _mix(N, L, 1.0, cn, gn.outputs["Tint"], "MULTIPLY"))
    gc = _mix(N, L, gn.outputs["Haze"], gc, gn.outputs["HazeCol"])
    c = _mix(N, L, sk, own, gc)
    e, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")
    L.new(c, e.inputs["Color"]); e.inputs["Strength"].default_value = 1.0; L.new(e.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- Blender: the meshes
def _edge(g, centre):
    """the ground mesh's square edge round `centre`: (x0, x1, y0, y1) from its bounds"""
    xs = [v[0] for v in g.bound_box]; ys = [v[1] for v in g.bound_box]; mw = g.matrix_world.translation
    return (min(xs) + mw.x, max(xs) + mw.x, min(ys) + mw.y, max(ys) + mw.y)


def _edge_r(az, ed, centre):
    """distance from centre to the square edge along az"""
    sx, sy = math.sin(math.radians(az)), math.cos(math.radians(az)); best = 1e9
    for lim, comp, c0 in ((ed[1], sx, centre[0]), (ed[0], sx, centre[0]), (ed[3], sy, centre[1]), (ed[2], sy, centre[1])):
        if abs(comp) > 1e-9:
            t = (lim - c0) / comp
            if t > 0: best = min(best, t)
    return best


FRONT = (-1.0, -0.8, -0.62, -0.46, -0.33, -0.22, -0.13, -0.06, 0.0)
BACK = (0.08, 0.2, 0.38, 0.62, 1.0)


_GF = None      # set by ridges(): the ground's "forest" attribute (piece 2's painted canopy share) at its nearest edge vertex


def _ground_forest(g):
    """a lookup (x, y) -> the ground's "forest" value at its nearest edge vertex (0 without a forest)"""
    from mathutils import kdtree
    me = g.data; fa = me.attributes.get("forest")
    if not fa: return None
    vals = [0.0] * len(me.vertices); fa.data.foreach_get("value", vals); x0, x1, y0, y1 = _edge(g, (0.0, 0.0))
    edge = [(i, v.co) for i, v in enumerate(me.vertices) if min(abs(v.co.x - x0), abs(v.co.x - x1), abs(v.co.y - y0), abs(v.co.y - y1)) < 0.5]
    kd = kdtree.KDTree(len(edge))
    for k, (i, co) in enumerate(edge): kd.insert((co.x, co.y, 0.0), k)
    kd.balance()
    return lambda x, y: vals[edge[kd.find((x, y, 0.0))[1]][0]]


def _col(az, L, centre, ed=None, g=None, prev_back=None):
    """one column of a layer: crest radius + height, front depth, and (skirt) where the ground's edge is + its height"""
    import field_ground as FG
    sx, sy = math.sin(math.radians(az)), math.cos(math.radians(az))
    c = dict(az=az, sx=sx, sy=sy, r0=rc(az, L), H=crest(az, L), dep=L["depth"], re=None)
    if prev_back is not None: c["dep"] = max(c["dep"], c["r0"] - prev_back(az) + 40.0)
    if ed is not None:
        re_ = _edge_r(az, ed, centre); ex, ey = centre[0] + re_ * sx, centre[1] + re_ * sy
        c.update(re=re_, ze=FG.z_at(g, ex, ey), skw=max(150.0, (c["r0"] - re_) * 1.3), gf=_GF(ex, ey) if _GF else 0.0)
    return c


def _zr(r, c):
    """(z, skirt share) of a layer's surface at radius r in column c: the ridge profile; with a skirt, the ground edge's
    own height easing down outward, joined to the ridge by a smooth max (one surface, no step)"""
    t = (r - c["r0"]) / (c["dep"] if r < c["r0"] else c["dep"] * 0.8); z = c["H"] * _prof(t)
    if c["re"] is None: return z, 0.0
    w = 1.0 - _smooth((r - c["re"]) / c["skw"])      # held long: a quick dip behind the edge made the square edge the skyline from a high lens (a ruled line)
    return _smax(z, c["ze"] * w, 25.0), 1.0 - _smooth((r - c["re"]) / 260.0)


def _layer_mesh(L, centre, da, ed=None, g=None, prev_back=None):
    """a ring band round centre: rows across (front foot -> crest -> back foot), a column every da degrees, closed.
    skirt: two rows tucked under the ground's edge, then the edge's own height easing down while the ridge rises.
    prev_back: the layer in front's back foot (this layer's foot reaches under it: no hole between layers from a high
    lens). -> V, F, A, columns"""
    ncol = int(round(360.0 / da)); V, A, cols = [], dict(hz=[], tip=[], skirt=[]), []
    for j in range(ncol):
        c = _col(-180.0 + j * da, L, centre, ed, g, prev_back); cols.append(c); r0, dep = c["r0"], c["dep"]
        rows = [r0 + t * dep for t in FRONT] + [r0 + t * dep * 0.8 for t in BACK]
        if c["re"] is not None:
            re_ = c["re"]; rows = [re_ - 4.0, re_] + [re_ + (r0 - re_) * (1.0 - (1.0 - u) ** 1.7) for u in (0.04, 0.1, 0.18, 0.28, 0.4, 0.53, 0.66, 0.78, 0.88, 0.95)] + [r0] + rows[len(FRONT):]
        for q, r in enumerate(rows):
            z, skv = _zr(r, c)
            if c["re"] is not None and q < 2: z, skv = c["ze"] - (3.0 if q == 0 else 0.3), 1.0      # tucked under the ground's edge
            V.append((centre[0] + r * c["sx"], centre[1] + r * c["sy"], z))
            A["hz"].append(max(0.0, z) / c["H"]); A["tip"].append(0.0); A["skirt"].append(skv); A.setdefault("gf", []).append(c.get("gf", 0.0))
    nrow = len(V) // ncol
    F = [(j * nrow + i, ((j + 1) % ncol) * nrow + i, ((j + 1) % ncol) * nrow + i + 1, j * nrow + i + 1) for j in range(ncol) for i in range(nrow - 1)]
    return V, F, A, cols


def _tips(L, centre, seed, cols, da, face=80.0, rows=(0.0, -0.05, -0.11, -0.18)):
    """FOREST BUMPS (Czech 3 / Sniper 44: a sawtooth of pine tips on the far ridge's crest): 4-sided spikes on the crest
    + the upper front slope (full ring), every ~0.42 x their height, 0.6-1.35 x bumps tall, sunk a little; and on the
    whole front face down to the ground's edge within +-`face` deg of +y (the ground's forest carries on into the layer:
    no bare band where the trees of piece 2 stop; shortcut: front arc only, every view looks +y: widen for a film whose
    lens turns round)"""
    from mathutils import Vector, noise
    rnd = random.Random(seed); V, F, A = [], [], dict(hz=[], tip=[], skirt=[])
    hb = L["bumps"]; ncol = len(cols)
    def spike(az, r_of, h):
        c = cols[int(round((az + 180.0) / da)) % ncol]; r = r_of(c); z, skv = _zr(r, c)
        w = h * rnd.uniform(0.17, 0.24); x, y = centre[0] + r * c["sx"], centre[1] + r * c["sy"]; b = len(V); rot = rnd.uniform(0, 1.57)
        for i in range(4):
            a_ = rot + i * math.pi / 2; V.append((x + w * math.cos(a_), y + w * math.sin(a_), z - 0.15 * h))
        V.append((x, y, z + h * 0.85)); F.extend((b + i, b + (i + 1) % 4, b + 4) for i in range(4))
        for _ in range(5): A["hz"].append(max(0.0, z) / c["H"]); A["tip"].append(1.0); A["skirt"].append(skv); A.setdefault("gf", []).append(c.get("gf", 0.0))
    n = int(2 * math.pi * L["dist"] / (hb * 0.42))
    for t in rows:
        for k in range(n):
            spike(-180.0 + (k + rnd.uniform(-0.4, 0.4)) * 360.0 / n, lambda c, t=t: c["r0"] + t * c["dep"], hb * rnd.uniform(0.6, 1.35) * (0.8 if t < 0 else 1.0))
    if face > 0.0:      # the face: a jittered grid ~0.55 x bumps apart, thinned in patches (clearings), from the edge (or foot) up to the crest band
        step_m = hb * 0.55
        stride = max(1, int(round(step_m / (L["dist"] * math.radians(da)))))
        for c in cols[::stride]:
            if abs(c["az"]) > face: continue
            r = (c["re"] + 6.0) if c["re"] is not None else c["r0"] - c["dep"] * 0.7
            while r < c["r0"] + c["dep"] * -0.2:
                rr = r + rnd.uniform(-0.5, 0.5) * step_m; z_, skv = _zr(rr, c)
                x_, y_ = centre[0] + rr * c["sx"], centre[1] + rr * c["sy"]
                if noise.noise(Vector((x_ / 130.0, y_ / 130.0, seed * 0.37))) > -0.3 and rnd.random() > skv ** 0.7:      # clearings in patches (2D: a 1D noise of r + az drew diagonal stripes); none on the skirt (the canopy paint carries the ground's forest there)
                    spike(c["az"] + rnd.uniform(-0.5, 0.5) * stride * da, lambda c_, rr=rr: rr, hb * rnd.uniform(0.55, 1.25))
                r += step_m
    return V, F, A


def _obj(name, V, F, A, mat, coll):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for f in me.polygons: f.use_smooth = True
    for k, vals in A.items(): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", vals)
    me.materials.append(mat); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    o.visible_shadow = False      # a 6 km thing in the sun's shadow map: never
    return o


def ridges(layers=None, season=None, seed=7, g=None, centre=(0.0, 0.0), da=0.2, field=None, name="tg_ridges"):
    """build the far layers (nearest first). g = the ground (field_ground.ground): the first layer climbs out of its
    edge (skirt) and season defaults to its own. Raises the scene camera's clip end to see the last layer.
    -> the layer objects (+ tip objects)"""
    layers = layers if layers is not None else DEMO_LAYERS
    season = season or (g["terrain"]["season"] if g is not None else "summer"); s = seasons.SEASONS[season]
    sc = bpy.context.scene; fl = _field(field)
    coll = bpy.data.collections.new(name); sc.collection.children.link(coll)
    Ls = [_lay(l, i, seed) for i, l in enumerate(layers)]; objs = []; prev = None
    global _GF; _GF = _ground_forest(g) if g is not None else None
    for i, L in enumerate(Ls):
        mat = ridge_mat(f"air_ridge_{i}_{season}", s, L, fl)
        sk = L["skirt"] if L["skirt"] is not None else (i == 0 and g is not None)
        V, F, A, cols = _layer_mesh(L, centre, da, _edge(g, centre) if sk else None, g, prev)
        objs.append(_obj(f"{name}_{i}", V, F, A, mat, coll))
        if L["bumps"] > 0.0:
            V, F, A = _tips(L, centre, seed + i, cols, da, face=L.get("face", 80.0))
            objs.append(_obj(f"{name}_{i}_tips", V, F, A, mat, coll))
        prev = (lambda az, L=L: rc(az, L) + L["depth"] * 0.8)
    far = max(L["dist"] + L["depth"] for L in Ls) * 1.15
    if sc.camera and sc.camera.data.clip_end < far: sc.camera.data.clip_end = far
    print("RIDGES", season, [(round(L["dist"]), round(L["height"])) for L in Ls], "verts", sum(len(o.data.vertices) for o in objs))
    return objs


# ---------------------------------------------------------------- the demo (on piece 2's place)
DEMO_LAYERS = [
    dict(dist=1300.0, height=230.0, span=750.0, rough=0.3, peak=0.0, bumps=16.0, tex=1.0, step=0.5, relief=0.5),      # forested hills: pine tips + streaks (Czech 3 / 5)
    dict(dist=1900.0, height=400.0, span=1100.0, rough=0.35, peak=0.1, step=0.68),                                     # rounded hills, flat paint (Czech 0.5 / 5: the hill behind the pine wall)
    dict(dist=3000.0, height=920.0, span=2300.0, rough=0.42, peak=0.8, step=0.8),                                      # the big blue range (Train 29): its peaks over the stage lens's forest, its saddles let the valley lens see sky
    dict(dist=4600.0, height=1200.0, span=3200.0, rough=0.38, peak=0.6, step=0.9),                                     # the far range, nearly the air (Samurai / Sniper)
]

try:
    import relief as _R; VIEWS = _R.VIEWS      # the same three lenses as piece 2
except ImportError: VIEWS = None


def demo(season="summer"):
    """for show_terrain.py: piece 2's demo place (field, relief, forest) + the far ridges"""
    import importlib, relief as R; importlib.reload(R)
    objs = R.demo(season)
    return objs + ridges(DEMO_LAYERS, season, g=objs[0])

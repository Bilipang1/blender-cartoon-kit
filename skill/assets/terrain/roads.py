"""TERRAIN 4: ROAD + PATHS (step 5, the world kit; user 2026-12-04 "Yes pass" to piece 3 = piece 4 GO). A road, a farm
track, a trodden field path or a winter trail along ANY path over the relief, on field_ground's ground (pieces 1-3).
    import field_ground as FG, roads as RD
    g = FG.ground(...)                                   # piece 1 (+ relief, piece 2)
    RD.road(g, pts=[(x, y), ...], width=None, kind="road", season=None, ruts=None, crown=None, verges=None,
            puddles=None, pebbles=None, seed=1)          # kind: road | track | path | trail; None = the kind's / season's default
    FG.tufts(g, ..., keep_off=feet + RD.keep_off(g))     # build tufts / flowers AFTER the roads (no blades on the dirt)
road() levels the road bed across (cuts / fills like a real bed, the ground mesh edited in place, z_at() then returns
the bed), lays a strip mesh on it, draws the road in the strip's material, adds verge + crown tufts and pebbles near the
lens, and takes piece 2's trees off the road. field_ground's worn spots (worn=[(x, y, r)]) now draw with dirt() = the
road's own drawing (RESOURCE_PACK row 5: they read as brown stains / puddles from afar).

FEATURE LIST (refs pulled + zoomed + measured with tones.py: Czech 0.5 / 3 / 20 / 21 / 26 / 28 / 30 / 33 / 38, Sniper 32):
  - ROAD (Czech 0.5 near, 3 far): a country gravel road ~3.4 m (a 2.9 m Panzer fits), PALE tan dust, LIGHTER than the
    grass (lit #dabb95 / mid #c2a27f / shade #a38463: the spread is the gravel grain), a fine SANDY gravel (granules
    ~1.5-2 cm, ~1.6 % of the frame at the feet, low contrast between them: a light / dark speckle, no crevice web), big soft lighter / deeper areas; TWO WHEEL RUTS (~0.4 m lanes ~1.5 m apart):
    smoother and a touch darker near (Czech 0.5 right), two paler lanes far off (Czech 3); a GRASS CROWN down the middle
    in PATCHES (flat soft-edged green #93a651 / #99ab55, 0.5-1 m wide, 1-3 m long, gaps between; small tufts in it far
    off), a few moss patches off the crown (Czech 38); SMALL DARK PEBBLES, sparse (~1 a square metre near, 3-8 cm half
    domes lit #807357, dark #594d35, never polka dots: sizes and tones vary), dark specks far off; long crisp shadows on
    it (Czech #1e2442 navy: the light pass's). EDGES ragged, a step darker, the verge's drawn grass tufts (taller, flowers)
    over the edge (Czech 3 / 28): no ruler line, no pasted strip. It follows the land: dips, rises, bends, levelled across.
  - AUTUMN (Czech 26 / 28 / 30 / 33 / 38): greyer and damp (mid #a0907a, lit #b1a289, shade #776a5f), the crown + moss a
    dull green (#5b742d / #5a6754), darker damp patches, darker pebbles, fallen leaves at the edges and a few on it,
    blue-grey shadows #545664.
  - TRACK: a narrower farm track (2.6 m; Czech 20 behind the sawhorses: pale #d0b28b, ragged soft edges).
  - PATH (Czech 21: a narrow trodden line #77634a through the field far off, a wavy ragged edge with grass flecks near):
    ~0.8 m, browner, no ruts, no crown, few pebbles.
  - TRAIL (Sniper 32): in snow two lines of footprints as blue-grey dents (a pace ~0.35 m) and a sledge / ski track = two
    thin crisp light blue-grey lines (#7d8b96-#848c9f, ~2 cm, ~0.5 m apart); snow lit #dfd6cb / mid #d6cdc2, shadows #7891b3.
  - WINTER road: the field's snow on it, a trodden middle a step bluer, each wheel rut a bluer floor between two thin
    dark-blue lines (Sniper's track lines), footprints down the middle.
  - SPRING (NO REF: real-world knowledge): wet dark mud, PUDDLES in the ruts (long, the hour's pale sky colour in them,
    a darker wet rim: never a dark hole), a fresh green crown.
  - NOT ROAD'S: hedges / fences / poles along it (10), the stream it runs beside (8), village lanes (11), near trees (7).
BUILT AS: a strip mesh (columns across: edge margin, edge, ruts, crown; rows every 0.25 m near the stage growing to 4 m
far; attributes ru / rv = metres across / along, rw half width, rr rut centre, rc crown patches), its verts ray-cast onto
the levelled ground (+ camber, rut dips; 0 inside flat stages: feet on the road at z 0; + 0.05 % of the distance past
30 m), the ground under it sunk 3 cm so the strip always wins (r1 sank more far off: a trough drew a dark line beside it);
a binary ragged alpha edge (DITHERED) + drawn verge flecks just outside it so the field's own grass shows round it; lit
like the ground (field_ground.light_out: the presets' field, painted shade, haze, self-lit share). Pebbles (toon, split
0.3) + autumn leaves = geometry near the lens, paint specks far off. SHADER COST: a Bump's Height subtree is evaluated 3x
by EEVEE: only the gravel cells go in it, every mask (crown, verge, water) goes to its Strength; no relief / AO pair
(the road material with them compiled ~4 min). After a build, PR.apply() + leave the viewport RENDERED: it compiles idle.
MEASURED (show_terrain clear, grabs in roads_ours/, world-haze diagnostic in roads_ours/diag_world/; tones.py shade / mid /
lit; r5 after the coordinator's fix round: granules 2.5x finer, no crevice web, crown = separate soft patches, winter
lines 2 cm + lighter, prints small ragged dents): summer near (low lens, the preset's dark near zone) #9e7d57 / #bd9d78 /
#caac8a, at the feet #d2b89b / #dac2a7 vs Czech 0.5 #a38463 / #c2a27f / #dabb95 (feet #c3a380 / #dcbd98), crown patches at
the feet #9eb15c vs #93a651, field path (wide, diag) #b28b6a vs Czech 21 far #77634a (ours nearer, in sun), valley road far
#ccab87 vs Czech 3 #cfb990; autumn near #817365 / #a39684 / #b2a694 vs Czech 38 #776a5f / #a0907a / #b1a289; winter snow lit
#d6d2cf vs Sniper 32 #dfd6cb, rut / sledge lines (darkest 2 %) #8aa0c0 vs #7d8b96-#848c9f (bluer: the approved snow "cool"
re-hue). Grass beside the road unchanged (stage box 0.85-1, 0.52-0.57: summer #6a923a, autumn #6d7a3b, winter #b6c1d3 =
piece 3's); piece 1's box 0.82-1, 0.6-0.68 now takes the road's verge + the redrawn worn spot. The teal blob right of the
land girl's feet = her shadow on the grass (there in piece 3 too): the light pass's, not water.
r6 AUTUMN WET PATCHES in the ruts (Czech 28 / 38; seasons autumn wet): patch pixels #4f4a54 (low) / #4d4951 (stage) vs Czech 38
#4e4f5a, Czech 28 #4d4d5a; darkest 15 % of box 0.1,0.75,0.9,0.98: ours stage #6f685c vs Czech 38 #6e6159 (Czech 28 #4a4653: its road in the tank's shadow).
Spring (no ref) checked on the low / wide grabs only."""
import json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise, kdtree
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons
import field_ground as FG

OLD_TO_LIGHT = tuple(Vector((-0.46, -0.59, 0.67)).normalized())      # = presets.OLD_TO_LIGHT (drawn pebbles)
GRAIN_BUMP = 0.45      # r5 (cells 2.5x finer = steeper): 0.8 lit each grain like a cobble; the gravel cells' bump (fades out 6-30 m from the lens: far it would be noise). Its height is the cells ONLY: EEVEE
#                       evaluates a Bump's Height subtree 3x, and the rut / crown / verge masks in it made the road shader compile ~4 min
# per kind: width (m), ruts = rut centre from the middle (m, 0 = none), crown = crown half width (m, 0 = none), rag =
# the ragged edge's reach (m), pebbles a square metre near the lens, verge = verge tuft density, level = levels the bed
# across (a path / trail follows the ground), tone = the season key of its dirt
KINDS = dict(
    road=dict(width=3.4, ruts=0.74, crown=0.26, rag=0.3, pebbles=1.0, verge=1.0, level=True, tone="road", camber=0.03),
    track=dict(width=2.6, ruts=0.62, crown=0.2, rag=0.24, pebbles=0.6, verge=1.0, level=True, tone="road", camber=0.015),
    path=dict(width=0.8, ruts=0.0, crown=0.0, rag=0.16, pebbles=0.3, verge=0.5, level=False, tone="path", camber=0.0),
    trail=dict(width=1.4, ruts=0.0, crown=0.0, rag=0.0, pebbles=0.0, verge=0.0, level=False, tone="path", camber=0.0))
_m, _step, _noise = FG._m, FG._step, FG._noise


def _mix(N, L, f, a, b):      # field_ground._mix + a number for the factor
    if isinstance(f, (int, float)):
        x = N.new("ShaderNodeMath"); x.operation = "ADD"; x.inputs[0].default_value = f; x.inputs[1].default_value = 0.0; f = x.outputs[0]
    return FG._mix(N, L, f, a, b)


def _smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the path, the bed, z_at
def _sample(pts, near=40.0):
    """Catmull-Rom through pts, resampled by arc length: 0.25 m near (0, 0), growing 1.5 % of the distance past `near`
    (max 4 m) -> X, Y, S (arc length), TX, TY (unit tangent)"""
    V = [Vector((x, y)) for x, y in pts]; V = [V[0] * 2 - V[1]] + V + [V[-1] * 2 - V[-2]]
    dense = []
    for i in range(1, len(V) - 2):
        p0, p1, p2, p3 = V[i - 1:i + 3]; n = max(4, int((p2 - p1).length / 0.08))
        for k in range(n):
            t = k / n
            dense.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    dense.append(V[-2])
    out, S = [dense[0]], [0.0]; run = last = 0.0
    for a, b in zip(dense, dense[1:]):
        run += (b - a).length
        if run - last >= min(4.0, 0.25 + 0.015 * max(0.0, b.length - near)): out.append(b); S.append(run); last = run
    if run - last > 0.05: out.append(dense[-1]); S.append(run)
    T = [(out[min(i + 1, len(out) - 1)] - out[max(i - 1, 0)]).normalized() for i in range(len(out))]
    return [p.x for p in out], [p.y for p in out], S, [t.x for t in T], [t.y for t in T]


def _flat_k(t, x, y):
    """1 off the flat stages, 0 on them (field_ground.height's own easing)"""
    k = 1.0
    for fx, fy, r in t["flat"]:
        d = math.hypot(x - fx, y - fy); tt = min(1.0, max(0.0, (d - r) / (r * 0.8 + 1.0))); k *= tt * tt * (3 - 2 * tt)
    return k


def _lev(au, h, dz):
    """how much of the bed a point gets at |u| = au: 1 on the road + 0.35 m, then a shoulder 1-5 m (wider where the
    cut / fill is deeper: ~1:2 batter)"""
    a = au - h - 0.35
    if a <= 0.0: return 1.0
    return 1.0 - _smooth(a / min(5.0, 1.0 + 2.0 * dz))


_CACHE = {}


def _roads(js):
    r = _CACHE.get(js)
    if r is None:
        r = _CACHE[js] = [dict(xy=np.array([d["x"], d["y"]]).T, z=np.array(d["z"]), h=np.array(d["h"]), lv=d["level"]) for d in json.loads(js)]
    return r


def _proj(xy, i, x, y):
    """nearest point on the two segments round sample i -> (t along from sample a to b, a, b, signed u)"""
    best = None
    for a, b in ((i - 1, i), (i, i + 1)):
        if a < 0 or b >= len(xy): continue
        d = xy[b] - xy[a]; ln2 = float(d @ d) or 1e-9; t = min(1.0, max(0.0, ((x - xy[a][0]) * d[0] + (y - xy[a][1]) * d[1]) / ln2))
        px, py = xy[a][0] + d[0] * t, xy[a][1] + d[1] * t; dd = (x - px) ** 2 + (y - py) ** 2
        if best is None or dd < best[0]:
            ln = math.sqrt(ln2); best = (dd, t, a, b, ((x - xy[a][0]) * -d[1] + (y - xy[a][1]) * d[0]) / ln)      # + = left of the way
    return best[1:]


def bed_z(js, x, y, z):
    """field_ground.z_at's road term: the ground at (x, y) (z) eased toward every levelled road bed nearby"""
    for r in _roads(js):
        if not r["lv"]: continue
        xy = r["xy"]; d2 = ((xy[:, 0] - x) ** 2 + (xy[:, 1] - y) ** 2); i = int(d2.argmin())
        if d2[i] > (r["h"][i] + 9.0) ** 2: continue
        t, a, b, u = _proj(xy, i, x, y)
        zb, h = r["z"][a] * (1 - t) + r["z"][b] * t, r["h"][a] * (1 - t) + r["h"][b] * t
        w = _lev(abs(u), h, abs(z - zb)); z = z * (1 - w) + zb * w
    return z


def keep_off(g, near=60.0, inner=0.0):
    """circles (x, y, r) along every road of g within `near` m of (0, 0): keep_off for field_ground.tufts / flowers"""
    out = []
    for r in _roads(g["terrain"].get("roads") or "[]"):
        last = None
        for (x, y), h in zip(r["xy"], r["h"]):
            if math.hypot(x, y) > near or (last and math.hypot(x - last[0], y - last[1]) < 0.4): continue
            out.append((float(x), float(y), float(h) - inner)); last = (x, y)
    return out


# ---------------------------------------------------------------- the drawing (shared with field_ground's worn spots)
def _ss(N, L, v, lo, hi, a=0.0, b=1.0):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi
    r.inputs["To Min"].default_value = a; r.inputs["To Max"].default_value = b; L.new(v, r.inputs["Value"]); return r.outputs[0]


def _vor(N, L, vec, scale):
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale; L.new(vec, vo.inputs["Vector"])
    cs = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cs.inputs[0]); return vo.outputs["Distance"], cs.outputs


def _vmul(N, L, vec, k):
    v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; L.new(vec, v.inputs[0]); v.inputs[1].default_value = k; return v.outputs[0]


def _scale(N, L, col, k):
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L.new(col, v.inputs[0])
    if isinstance(k, (int, float)): v.inputs["Scale"].default_value = k
    else: L.new(k, v.inputs["Scale"])
    return v.outputs[0]


def dirt(N, L, c2, s, tone=None, leaf_more=None, far=None):
    """the road's drawing at c2 (a vector in metres: (along, across, seed) on a road, the world position on a worn spot)
    -> (colour, gravel height 0..1). Season keys: s[tone] = (lit, mid, shade) (None: "road", snow: "path" = trodden), grit, damp, leaves."""
    lit, mid, sh = s[tone or ("path" if s.get("snow_road") else "road")]
    col = _mix(N, L, _step(N, L, _noise(N, L, c2, 0.16, 2.0), 0.44, 0.6), mid, lit)      # big soft areas ~6 m
    col = _mix(N, L, _m(N, L, "MULTIPLY", _step(N, L, _noise(N, L, c2, 0.5, 2.0), 0.58, 0.66), 0.6), col, sh)      # smaller deeper patches ~2 m
    d_, cs = _vor(N, L, c2, 55.0)      # the gravel: fine sandy granules ~1.8 cm (Czech 0.5 at the feet: ~1.6 % of the frame; r4 22 = 4.5 cm read as cobbles), each a step lighter / deeper
    lo, hi = (0.97, 1.03) if s.get("snow_road") else (0.78, 1.24)      # r1 0.9-1.08 + bump 0.35: lit-shade 16 levels, r2 0.84-1.1: 26, r3 0.76-1.14: 34 (lit #c2a787), Czech 0.5: 55 (lit #dabb95)
    col = _scale(N, L, col, _m(N, L, "ADD", _m(N, L, "MULTIPLY", cs[0], hi - lo), lo))
    if not s.get("snow_road"):      # the dark gaps between the stones (Czech 0.5: each cell's far rim in shade)
        col = _scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", _step(N, L, d_, 0.5, 0.8), 0.06)))      # r4 0.2 drew a dark crevice web (cobbles); Czech: low contrast between grains
    hgt = _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MINIMUM", _m(N, L, "MULTIPLY", _m(N, L, "POWER", d_, 2.0), 1.8), 1.0))      # a round dome per cell (r1 cones drew faceted scales): the bump lights its sun side
    if s.get("damp"):      # autumn / spring: wet patches a step darker
        dc, dk = s["damp"]
        col = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, _noise(N, L, c2, 0.22, 2.0), 0.56, 0.62), dk), col, dc)
    if s.get("grit"):      # far pebbles: dark specks, sizes vary, a few cells only (never a dot grid)
        dd, c3 = _vor(N, L, _vmul(N, L, c2, (1.0, 1.5, 1.0)), 2.2)      # lint:ok
        f = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", dd, _m(N, L, "ADD", _m(N, L, "MULTIPLY", c3[1], 0.07), 0.04)), _m(N, L, "GREATER_THAN", c3[0], 0.86))
        if far is not None: f = _m(N, L, "MULTIPLY", f, far)      # near the lens the real pebbles carry it (painted ones read as flat coins)
        col = _mix(N, L, f, col, s["grit"])
    if s.get("leaves"):      # autumn: fallen leaves, sparse (more at a road's edge: leaf_more)
        dl, cl = _vor(N, L, _vmul(N, L, c2, (1.0, 1.4, 1.0)), 9.0)      # lint:ok
        thr = 0.95 if leaf_more is None else _m(N, L, "SUBTRACT", 0.95, _m(N, L, "MULTIPLY", leaf_more, 0.16))
        f = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", dl, 0.3), _m(N, L, "GREATER_THAN", cl[0], thr))
        if far is not None: f = _m(N, L, "MULTIPLY", f, far)      # near the lens real leaves lie there (painted ones read as confetti dots)
        lc = s["leaves"][0]
        for i, c in enumerate(s["leaves"][1:], 1): lc = _mix(N, L, _m(N, L, "GREATER_THAN", cl[1], i / len(s["leaves"])), lc, c)
        col = _mix(N, L, f, col, lc)
    return col, hgt


def _prints(N, L, u, v, line_u, step, seed):
    """a line of footprints (left, right, left ...) along v at u = line_u: ragged dents ~5 x 12 cm (sizes, paces and sides jittered), a few missing -> 0/1"""
    k = _m(N, L, "FLOOR", _m(N, L, "DIVIDE", v, step))
    f = _m(N, L, "SUBTRACT", _m(N, L, "DIVIDE", v, step), _m(N, L, "ADD", k, 0.5))      # -0.5..0.5 inside the pace
    wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; L.new(_m(N, L, "ADD", k, seed * 13.1), wn.inputs["W"])
    sd = _m(N, L, "SUBTRACT", _m(N, L, "MULTIPLY", _m(N, L, "FLOORED_MODULO", k, 2.0), 2.0), 1.0)
    du = _m(N, L, "SUBTRACT", u, _m(N, L, "ADD", _m(N, L, "ADD", line_u, _m(N, L, "MULTIPLY", sd, 0.09)), _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", wn.outputs["Value"], 0.5), 0.07)))
    dv = _m(N, L, "MULTIPLY", f, step)
    sc_ = N.new("ShaderNodeSeparateColor"); L.new(wn.outputs["Color"], sc_.inputs[0]); sz = _m(N, L, "ADD", 0.7, _m(N, L, "MULTIPLY", sc_.outputs[1], 0.6))      # each its own size
    dv = _m(N, L, "ADD", dv, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", sc_.outputs[2], 0.5), 0.12))      # uneven paces
    e = _m(N, L, "ADD", _m(N, L, "POWER", _m(N, L, "DIVIDE", du, _m(N, L, "MULTIPLY", sz, 0.026)), 2.0), _m(N, L, "POWER", _m(N, L, "DIVIDE", dv, _m(N, L, "MULTIPLY", sz, 0.06)), 2.0))      # ~5 x 12 cm (r4 9 x 22: a grid of big pale ovals)
    cz = N.new("ShaderNodeCombineXYZ"); L.new(u, cz.inputs[0]); L.new(v, cz.inputs[1]); cz.inputs[2].default_value = seed * 2.9
    e = _m(N, L, "ADD", e, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, cz.outputs[0], 1 / 0.03, 2.0), 0.5), 2.5))      # a ragged dent, never a clean oval
    wn2 = N.new("ShaderNodeTexWhiteNoise"); wn2.noise_dimensions = "1D"; L.new(_m(N, L, "ADD", k, seed * 7.7 + 3.0), wn2.inputs["W"])
    return _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", e, 1.0), _m(N, L, "LESS_THAN", wn2.outputs["Value"], 0.85))


def road_mat(name, s, K, seed=1, ruts=0.0, crown=0.0, puddles=0.0):
    """the strip's material: dirt() + ruts + crown + edge + puddles (or the winter road / trail), the ragged alpha edge,
    the gravel bump, lit by field_ground.light_out"""
    m = bpy.data.materials.new(name); m.surface_render_method = "DITHERED"; m.cycles.emission_sampling = "NONE"
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.2
    def att(a):
        n = N.new("ShaderNodeAttribute"); n.attribute_name = a; return n.outputs["Fac"]
    u, v, hw, rr, rc = att("ru"), att("rv"), att("rw"), att("rr"), att("rc")
    au = _m(N, L, "ABSOLUTE", u); side = _m(N, L, "SIGN", u)
    def vec(x, y, z):
        c = N.new("ShaderNodeCombineXYZ")
        for i, q in enumerate((x, y, z)):
            if isinstance(q, (int, float)): c.inputs[i].default_value = q
            else: L.new(q, c.inputs[i])
        return c.outputs[0]
    c2 = vec(v, u, seed * 3.7)      # metres along / across
    nv = vec(v, _m(N, L, "ADD", _m(N, L, "MULTIPLY", side, 7.0), seed * 1.3), 0.5)      # along one edge (each edge its own)
    def n1(sc, det=2.0, vv=None): return _m(N, L, "SUBTRACT", _noise(N, L, nv if vv is None else vv, sc, det), 0.5)      # about -0.2..0.2
    snow = s.get("snow_road"); trail = K["kind"] == "trail"
    # the RAGGED EDGE: three sizes of wobble along each edge (3 m, 0.9 m, 0.3 m) -> the edge, alpha inside it
    rag = _m(N, L, "MULTIPLY", _m(N, L, "ADD", _m(N, L, "ADD", n1(1 / 3.2), _m(N, L, "MULTIPLY", n1(1 / 0.9), 0.55)), _m(N, L, "MULTIPLY", n1(1 / 0.28), 0.3)), K["rag"] * 2.6)
    ein = _m(N, L, "SUBTRACT", _m(N, L, "ADD", hw, rag), au)      # metres inside the edge
    alpha = _m(N, L, "GREATER_THAN", ein, 0.0)
    edge_z = _m(N, L, "SUBTRACT", 1.0, _step(N, L, ein, 0.05, 0.45))      # 1 at the edge -> 0 0.45 m in
    cam = N.new("ShaderNodeCameraData")
    fade = _step(N, L, cam.outputs["View Distance"], 30.0, 6.0)      # 1 near the lens -> 0 past 30 m
    col, hgt = dirt(N, L, c2, s, K["tone"], edge_z, _step(N, L, cam.outputs["View Distance"], 7.0, 14.0))
    rutc = None; flat_ = 1.0      # flat_: where the gravel bump is off (crown, verge, water), fed to the bump's Strength (evaluated once, unlike its Height)
    if ruts:      # WHEEL RUTS: each side its own wobble + width, broken in places (never two ruled lanes)
        rd = _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", au, _m(N, L, "ADD", rr, _m(N, L, "MULTIPLY", n1(1 / 7.0, 1.0, vec(v, _m(N, L, "ADD", side, 11.0), 1.5)), 0.12))))
        rw_ = _m(N, L, "ADD", 0.2, _m(N, L, "MULTIPLY", n1(1 / 4.0, 1.0, vec(v, _m(N, L, "ADD", side, 21.0), 2.5)), 0.2))
        rutc = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, _m(N, L, "DIVIDE", rd, rw_), 0.55, 1.0))
        if snow:
            trod, floor_, line_, _p = snow
            col = _mix(N, L, _m(N, L, "MULTIPLY", rutc, 0.6), col, floor_)
            ln = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", rd, _m(N, L, "MULTIPLY", rw_, 0.8))), 0.01), _step(N, L, _noise(N, L, vec(v, side, 4.5), 0.4, 1.0), 0.3, 0.36))
            col = _mix(N, L, ln, col, line_)
        else:
            brk = _ss(N, L, _noise(N, L, vec(v, _m(N, L, "ADD", side, 31.0), 3.5), 1 / 6.0, 1.0), 0.36, 0.5)      # the rut fades out here and there
            k_ = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", rutc, brk), s["rut"][1])
            rcol = _mix(N, L, fade, s[K["tone"]][0], s["rut"][0])      # near a step darker (packed, Czech 0.5); far the smooth lanes read PALER than the gritty rest (Czech 3; r1 drew two dark lines)
            col = _mix(N, L, k_, col, rcol)
    if snow and not trail:      # the trodden middle + footprints down it
        trod = snow[0]
        tm = _m(N, L, "LESS_THAN", au, _m(N, L, "ADD", 0.55, _m(N, L, "MULTIPLY", n1(1 / 2.0, 2.0, vec(v, 0.0, 6.5)), 0.6)))
        col = _mix(N, L, _m(N, L, "MULTIPLY", tm, 0.7), col, trod)
        pr = _m(N, L, "MAXIMUM", _prints(N, L, u, v, -0.15, 0.36, seed), _prints(N, L, u, v, 0.3, 0.4, seed + 1))
        col = _mix(N, L, pr, col, snow[3])
    if trail:      # Sniper 32: two lines of footprints + a sledge track (two thin crisp lines), the snow round them = the field's own
        pr = _m(N, L, "MAXIMUM", _prints(N, L, u, v, -0.5, 0.35, seed), _prints(N, L, u, v, -0.08, 0.39, seed + 1))
        wob = _m(N, L, "MULTIPLY", n1(1 / 9.0, 1.0, vec(v, 0.0, 8.5)), 0.25)
        sl = _m(N, L, "MAXIMUM", *[_m(N, L, "LESS_THAN", _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", u, _m(N, L, "ADD", wob, c_))), 0.01) for c_ in (0.2, 0.62)])      # 2 cm (r4 4 cm: heavy navy ski tracks; Sniper 32 thin)
        tr = (snow or ("#e2e4ee", "#c6cee2", "#5c6884", "#b2bccf"))
        col = _mix(N, L, pr, col, tr[3]); col = _mix(N, L, sl, col, tr[2])
        alpha = _m(N, L, "MAXIMUM", pr, sl)
    if crown and s.get("crown"):      # the GRASS CROWN in patches (rc = patches along the way, made by road()) + a few moss patches off it
        cl_, cd_ = s["crown"]
        # r5 (coordinator, Czech 0.5 / 38): a ROW OF SEPARATE PATCHES, bare gravel between, ~4 per 5 m, each ~a quarter of the
        # road wide, soft 5-10 cm edges, smaller + fewer far off (r4: one long hard-edged level set = a green paint stain).
        # One patch per 1.25 m cell along the way, its presence / place / size from white noise of the cell (exact per pixel)
        P_ = 1.25; dist = cam.outputs["View Distance"]
        k = _m(N, L, "FLOOR", _m(N, L, "DIVIDE", v, P_)); f = _m(N, L, "SUBTRACT", _m(N, L, "DIVIDE", v, P_), k)
        def wn(off):
            w = N.new("ShaderNodeTexWhiteNoise"); w.noise_dimensions = "1D"; L.new(_m(N, L, "ADD", k, seed * 5.3 + off), w.inputs["W"])
            sc_ = N.new("ShaderNodeSeparateColor"); L.new(w.outputs["Color"], sc_.inputs[0]); return w.outputs["Value"], sc_.outputs
        w0, wa = wn(0.0); _, wb = wn(17.0)
        szk = _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", _ss(N, L, dist, 20.0, 120.0), 0.35))
        present = _m(N, L, "LESS_THAN", w0, _m(N, L, "SUBTRACT", 0.85, _m(N, L, "MULTIPLY", _ss(N, L, dist, 40.0, 160.0), 0.45)))
        hl = _m(N, L, "MULTIPLY", _m(N, L, "ADD", 0.24, _m(N, L, "MULTIPLY", wa[1], 0.16)), szk)
        hw_ = _m(N, L, "MULTIPLY", _m(N, L, "ADD", crown * 1.1, _m(N, L, "MULTIPLY", wa[2], crown * 0.5)), szk)
        dv = _m(N, L, "SUBTRACT", _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", f, 0.5), P_), _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", wa[0], 0.5), 0.24))
        du = _m(N, L, "SUBTRACT", u, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", wb[0], 0.5), 0.3))
        blob = _m(N, L, "SUBTRACT", 1.0, _m(N, L, "ADD", _m(N, L, "POWER", _m(N, L, "DIVIDE", du, hw_), 2.0), _m(N, L, "POWER", _m(N, L, "DIVIDE", dv, hl), 2.0)))
        blob = _m(N, L, "ADD", blob, _m(N, L, "MULTIPLY", n1(1 / 0.12, 2.0, c2), 1.5))      # a ragged, never oval, outline
        cm = _m(N, L, "MULTIPLY", present, _ss(N, L, blob, 0.0, 0.35))      # feathered ~6 cm
        if s.get("damp"):      # autumn / spring: a few moss patches off the crown too (Czech 38); none in summer (Czech 0.5: a pale square sticker)
            cm = _m(N, L, "MAXIMUM", cm, _step(N, L, _m(N, L, "ADD", _noise(N, L, _vmul(N, L, c2, (1 / 1.3, 1 / 0.7, 1.0)), 1.0, 2.0), _m(N, L, "MULTIPLY", n1(1 / 0.22, 2.0, c2), 0.4)), 0.72, 0.73))      # lint:ok
        dv_, cv_ = _vor(N, L, c2, 30.0); cc = _mix(N, L, _m(N, L, "GREATER_THAN", cv_[0], 0.5), cl_, cd_)      # a grassy speckle of two greens (~3 cm)
        cc = _scale(N, L, cc, _m(N, L, "ADD", _m(N, L, "MULTIPLY", cv_[1], 0.1), 0.95))
        col = _mix(N, L, cm, col, cc); flat_ = _m(N, L, "SUBTRACT", 1.0, cm)
    if not snow:      # the EDGE: a step darker, grass flecks creeping in (the field's leafy speck)
        col = _scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", edge_z, 0.1)))
        df, cf = _vor(N, L, c2, 14.0)
        fl = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", df, 0.22), _m(N, L, "GREATER_THAN", cf[0], 0.45)), _m(N, L, "SUBTRACT", 1.0, _step(N, L, ein, 0.04, 0.32)))
        col = _mix(N, L, fl, col, s["speck"] if K["tone"] == "path" else (s.get("crown") or (s["speck"],))[0])
    if not snow and not trail:      # VERGE: drawn tuft flecks just outside the edge (~0.45 m), thinning outward: the road sits in its grass at every distance (r1 far: a pale ribbon pasted on the field)
        out_ = _m(N, L, "SUBTRACT", 0.0, ein)
        vd, vc = _vor(N, L, c2, 7.0)
        vm = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vd, 0.42), _m(N, L, "GREATER_THAN", vc[0], _m(N, L, "ADD", 0.25, _m(N, L, "MULTIPLY", _step(N, L, out_, 0.0, 0.45), 0.75)))), _m(N, L, "GREATER_THAN", out_, 0.0))
        vcol = _mix(N, L, _m(N, L, "GREATER_THAN", vc[1], 0.5), s["speck"], (s.get("crown") or (s["speck"], s["speck"]))[1])
        col = _mix(N, L, vm, col, vcol); alpha = _m(N, L, "MAXIMUM", alpha, vm); flat_ = _m(N, L, "MULTIPLY", flat_, _m(N, L, "SUBTRACT", 1.0, vm))
    if s.get("wet") and rutc is not None and not puddles:      # AUTUMN (Czech 28 / 38): dark wet patches lying in the ruts, irregular, feathered, longest along the road, a few per 5 m (0.3-1.2 m), fewer + smaller far off
        wc_, wk_ = s["wet"]; dist_ = cam.outputs["View Distance"]
        wb = _m(N, L, "ADD", _m(N, L, "ADD", _noise(N, L, vec(v, _m(N, L, "ADD", side, 61.0), 7.5), 1 / 0.55, 2.0), _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", rutc, 0.6), 0.6)), _m(N, L, "MULTIPLY", n1(1 / 0.22, 2.0, c2), 0.7))      # r6a along 0.9 m: a 2.5 m stripe
        wb = _m(N, L, "SUBTRACT", wb, _m(N, L, "ADD", 0.74, _m(N, L, "MULTIPLY", _ss(N, L, dist_, 20.0, 120.0), 0.08)))
        col = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, wb, -0.03, 0.05), wk_), col, wc_)
    rough = 0.92
    if puddles and rutc is not None:      # SPRING (knowledge): long puddles in the ruts, the hour's sky colour in them, a darker wet rim
        import ridges as RG
        fg = N.new("ShaderNodeGroup"); fg.node_tree = RG._field(); fg.name = "ROAD_FIELD"      # NOT "PACK_FIELD": presets.unwire never takes it apart
        # one 2D level set: long along the rut (noise along it) x the rut's cross profile x a small wobble = rounded long pools
        # (r1: rut band x along-noise cut = pale rectangles with dark frames, read as tiles / holes)
        pb = _m(N, L, "ADD", _m(N, L, "ADD", _noise(N, L, vec(v, _m(N, L, "ADD", side, 41.0), 5.5), 1 / 1.3, 2.0), _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", rutc, 0.6), 0.5)), _m(N, L, "MULTIPLY", n1(1 / 0.3, 2.0, c2), 0.5))
        thr = 0.74 - 0.06 * puddles      # r2 0.62 - 0.08 (along 2.4 m): the ruts full of water for metres = two blue stripes -> pools 0.5-3 m with dry gaps
        pz = _step(N, L, pb, thr, thr + 0.01)
        rim = _step(N, L, pb, thr - 0.045, thr - 0.035)
        col = _mix(N, L, rim, col, (s.get("damp") or (s[K["tone"]][2],))[0])
        pc = _mix(N, L, 0.25, fg.outputs["HazeCol"], "#5a6878")
        col = _mix(N, L, pz, col, pc); flat_ = _m(N, L, "MULTIPLY", flat_, _m(N, L, "SUBTRACT", 1.0, pz))      # water is smooth (r2: the gravel showed through it)
        rough = _m(N, L, "SUBTRACT", 0.92, _m(N, L, "MULTIPLY", pz, 0.82)); L.new(rough, b.inputs["Roughness"])
        sp_ = _m(N, L, "ADD", 0.2, _m(N, L, "MULTIPLY", pz, 0.5)); L.new(sp_, b.inputs["Specular IOR Level"])
    # the gravel's light: a bump that fades out 6-30 m from the lens (snow: the field's crust, smoother: trodden)
    bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.01
    if snow:
        geo = N.new("ShaderNodeNewGeometry").outputs["Position"]
        hgt = _m(N, L, "ADD", _m(N, L, "MULTIPLY", _noise(N, L, geo, 6.0, 6.0), 0.6), _m(N, L, "MULTIPLY", _noise(N, L, geo, 28.0, 2.0), 0.4))
        bp.inputs["Strength"].default_value = s.get("bump", 0.4) * 0.6; bp.inputs["Distance"].default_value = 0.02; L.new(hgt, bp.inputs["Height"])
    else:
        L.new(_m(N, L, "MULTIPLY", hgt, _step(N, L, cam.outputs["View Distance"], 12.0, 4.0)), bp.inputs["Height"])      # the granules pass 1 px at ~11 m: off by 12 m
        if isinstance(flat_, float): bp.inputs["Strength"].default_value = GRAIN_BUMP
        else: L.new(_m(N, L, "MULTIPLY", flat_, GRAIN_BUMP), bp.inputs["Strength"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    # (no relief tone / AO here: 2 more Shader-to-RGB + AO cost ~1 min of shader compile; the bed is levelled across)
    L.new(col, b.inputs["Base Color"])
    em = FG.light_out(N, L, b, s)
    tr_, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    L.new(alpha, mx.inputs[0]); L.new(tr_.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(mx.outputs[0], out.inputs["Surface"])
    m["season"] = s.get("_name", "")
    return m


# ---------------------------------------------------------------- build
def _bvh(g):
    g.data.update(); bpy.context.view_layer.update()
    return BVHTree.FromObject(g, bpy.context.evaluated_depsgraph_get())


def _hit(bvh, x, y, z0):
    h = bvh.ray_cast(Vector((x, y, z0 + 60.0)), Vector((0.0, 0.0, -1.0)))
    return h[0].z if h[0] is not None else z0


def road(g, pts, width=None, kind="road", season=None, ruts=None, crown=None, verges=None, puddles=None, pebbles=None, seed=1, name=None, near=55.0):
    """a road / track / path / trail along pts (x, y) over the ground g (field_ground.ground). None = the kind's default
    (KINDS) or the season's (seasons.py: puddles). near = how far from (0, 0) the verge tufts and pebbles reach (m).
    -> [strip, verge tufts, crown tufts, pebbles] (the ones made)"""
    K = dict(KINDS[kind], kind=kind); t = g["terrain"]; season = season or t["season"]; s = dict(seasons.SEASONS[season], _name=season)
    if kind == "trail" and not s.get("snow_road"): K = dict(KINDS["path"], kind="path")      # a trail is snow's: in other seasons it is a path
    h0 = (width or K["width"]) / 2; ruts = K["ruts"] if ruts is None else ruts; crown = K["crown"] if crown is None else crown
    puddles = s.get("puddles", 0.0) if puddles is None else float(puddles); pebbles = K["pebbles"] if pebbles is None else pebbles
    verges = K["verge"] if verges is None else float(verges)
    name = name or f"tg_{kind}"; rnd = random.Random(seed)
    X, Y, S, TX, TY = _sample(pts)
    n = len(X); NX, NY = [-ty for ty in TY], TX      # left normal
    H = [h0 * (1.0 + 0.07 * noise.noise(Vector((S[i] / 23.0, seed * 1.7, 0.3)))) for i in range(n)]      # the width breathes a little along the way
    RR = [ruts * (1.0 + 0.06 * noise.noise(Vector((S[i] / 11.0, seed * 2.3, 1.1)))) for i in range(n)]
    RC = [0.5 + 0.5 * noise.noise(Vector((S[i] / 1.2, seed * 3.1, 2.2))) + 0.3 * noise.noise(Vector((S[i] / 0.45, seed * 3.1, 3.3))) for i in range(n)]      # r3 2.1 m: one 5 m green stripe near the lens -> patches 0.5-2 m with gaps
    # 1. THE BED: the ground along the way, smoothed along it (a road does not follow every bump), flat stages kept flat
    Z0 = np.array([FG.z_at(g, X[i], Y[i]) for i in range(n)]); Sa = np.array(S); ds = np.gradient(Sa) if n > 1 else np.ones(1)
    if K["level"]:
        ZB = np.array([float((np.exp(-0.5 * ((Sa - Sa[i]) / 2.5) ** 2) * ds * Z0).sum() / (np.exp(-0.5 * ((Sa - Sa[i]) / 2.5) ** 2) * ds).sum()) for i in range(n)])
        ZB = np.array([ZB[i] * _flat_k(t, X[i], Y[i]) for i in range(n)])
    else: ZB = Z0
    me = g.data; nv = len(me.vertices); co = np.empty(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    pad = max(H) + K["rag"] + 7.0
    cand = np.nonzero((co[:, 0] > min(X) - pad) & (co[:, 0] < max(X) + pad) & (co[:, 1] > min(Y) - pad) & (co[:, 1] < max(Y) + pad))[0]
    kd = kdtree.KDTree(n)
    for i in range(n): kd.insert((X[i], Y[i], 0.0), i)
    kd.balance()
    xy = np.array([X, Y]).T; HA = np.array(H); info = []
    for q in cand:
        x, y = co[q, 0], co[q, 1]; _, i, dist = kd.find((x, y, 0.0))
        if dist > HA[i] + K["rag"] + 7.0: continue
        tt, a, b_, u = _proj(xy, i, x, y)
        zb, h = ZB[a] * (1 - tt) + ZB[b_] * tt, HA[a] * (1 - tt) + HA[b_] * tt
        if K["level"]: co[q, 2] = co[q, 2] * (1 - (w := _lev(abs(u), h, abs(co[q, 2] - zb)))) + zb * w
        info.append((q, abs(u), h))
    me.vertices.foreach_set("co", co.ravel()); bvh = _bvh(g)      # the levelled ground: the strip lies on it
    # 2. THE STRIP: columns across, rows along; verts on the levelled ground + camber + rut dips (none on flat stages) + a lift far off
    mg = K["rag"] + 0.5      # the edge margin: the ragged edge + the verge flecks
    def cols(i):
        h, r_ = H[i], RR[i]; us = [-h - mg, -h - mg / 2, -h, -h + 0.22, h - 0.22, h, h + mg / 2, h + mg, 0.0]
        if r_: us += [sd * (r_ + o) for sd in (-1, 1) for o in (-0.22, 0.0, 0.22)]
        if crown: us += [-crown, crown]
        return sorted(us)
    def zs(i, u, x, y):
        fk = _flat_k(t, x, y); h = H[i]; au = abs(u); z = _hit(bvh, x, y, ZB[i])
        if au < h: z += K["camber"] * (1 - (au / h) ** 2) * fk
        if RR[i]: z -= 0.025 * (1 - _smooth(abs(au - RR[i]) / 0.22)) * fk
        return z + 0.0005 * max(0.0, math.hypot(x, y) - 30.0)
    ncol = len(cols(0)); V, A = [], dict(ru=[], rv=[], rw=[], rr=[], rc=[])
    for i in range(n):
        for u in cols(i):
            x, y = X[i] + NX[i] * u, Y[i] + NY[i] * u; V.append((x, y, zs(i, u, x, y)))
            A["ru"].append(u); A["rv"].append(S[i]); A["rw"].append(H[i]); A["rr"].append(RR[i]); A["rc"].append(RC[i])
    F = [(i * ncol + j, (i + 1) * ncol + j, (i + 1) * ncol + j + 1, i * ncol + j + 1) for i in range(n - 1) for j in range(ncol - 1)]
    sm = bpy.data.meshes.new(name); sm.from_pydata(V, [], F)
    for f in sm.polygons: f.use_smooth = True
    for k_, vals in A.items(): sm.attributes.new(k_, "FLOAT", "POINT").data.foreach_set("value", vals)
    mat = road_mat(f"{name}_{season}", s, K, seed, ruts, crown, puddles)
    sm.materials.append(mat); so = bpy.data.objects.new(name, sm); bpy.context.scene.collection.objects.link(so); so.visible_shadow = False
    made = [so]
    # 3. SINK the ground under the strip (the strip always wins the depth test; more far off where the ground is coarse)
    for q, au, h in info:
        a = au - h - mg
        ws = 1.0 if a <= 0 else 1.0 - _smooth(a / 0.6)
        if ws > 0: co[q, 2] -= ws * 0.03      # r1 0.03 + 0.04 % of the distance: a 0.15 m trough over a 6 m far cell drew a dark line beside the road
    me.vertices.foreach_set("co", co.ravel()); me.update()
    rl = json.loads(t.get("roads") or "[]")
    rl.append(dict(x=X, y=Y, z=[float(z) for z in ZB], h=H, level=K["level"], kind=kind)); t["roads"] = json.dumps(rl)
    bvh2 = _bvh(g)      # the sunk ground: tuft roots
    # 4. trees off the road (piece 2's forest points)
    fo = bpy.context.scene.objects.get("tg_forest")      # shortcut: only relief.forest()'s object by name; pass the tree objects in when a film scatters its own
    if fo:
        bm = bmesh.new(); bm.from_mesh(fo.data)
        dead = [p for p in bm.verts if kd.find((p.co.x, p.co.y, 0.0))[2] < h0 + 4.5]
        bmesh.ops.delete(bm, geom=dead, context="VERTS"); bm.to_mesh(fo.data); bm.free(); fo.data.update()
    # 5. VERGES: drawn tufts straddling both edges near the lens; small tufts in the crown patches; pebbles on the dirt
    vp, cp, pp, lp = [], [], [], []
    for i in range(n):
        x0, y0 = X[i], Y[i]; d = math.hypot(x0, y0)      # shortcut: "near" is measured from (0, 0) (the stage); a film whose lens travels the road needs it from its lens path
        if d > near: continue
        keep = 1.0 - _smooth((d - near * 0.45) / (near * 0.55))
        step_ = (S[min(i + 1, n - 1)] - S[max(i - 1, 0)]) / 2 or 0.25
        for sd in (-1, 1):
            for _ in range(int(verges * step_ / 0.18 + rnd.random())):
                if rnd.random() > keep: continue
                u = sd * (H[i] + rnd.uniform(-0.2, 0.32) * (1 + K["rag"])); a_ = rnd.uniform(-0.5, 0.5) * step_
                vp.append((x0 + NX[i] * u + TX[i] * a_, y0 + NY[i] * u + TY[i] * a_, rnd.uniform(0.6, 1.25)))
        if crown and RC[i] > 0.62 and d < near * 0.6 and rnd.random() < 0.25 and s.get("crown"):      # a few small tufts down the middle (Czech 3; the shader places the green patches)
            u = rnd.uniform(-0.6, 0.6) * crown; cp.append((x0 + NX[i] * u, y0 + NY[i] * u, rnd.uniform(0.5, 0.9)))
        if pebbles and s.get("pebble") and d < near * 0.55:
            for _ in range(int(pebbles * 2 * H[i] * step_ + rnd.random())):
                u = rnd.uniform(-H[i] + 0.12, H[i] - 0.12); a_ = rnd.uniform(-0.5, 0.5) * step_
                if crown and abs(u) < crown * 1.2 and rnd.random() < 0.6: continue      # fewer down the middle (a pale coin on a green patch)
                x, y = x0 + NX[i] * u + TX[i] * a_, y0 + NY[i] * u + TY[i] * a_; pp.append((x, y, zs(i, u, x, y)))
        if s.get("leaves") and d < near * 0.55:      # autumn: fallen leaves, thick along both edges, a few on the road
            for _ in range(int(step_ * 6 + rnd.random())):
                sd = rnd.choice((-1, 1)); u = sd * (H[i] + rnd.gauss(0.0, 0.3)) if rnd.random() < 0.8 else rnd.uniform(-H[i], H[i])
                a_ = rnd.uniform(-0.5, 0.5) * step_; x, y = x0 + NX[i] * u + TX[i] * a_, y0 + NY[i] * u + TY[i] * a_
                lp.append((x, y, (zs(i, u, x, y) if abs(u) < H[i] else _hit(bvh2, x, y, 0.0)) + 0.006))
    for pts_, tall, per, nm in ((vp, (0.14, 0.4), (9, 15), "_verge"), (cp, (0.05, 0.14), (5, 9), "_crown")):
        if not pts_ or s.get("tuft_k", 1.0) <= 0.0: continue
        pts_ = pts_[::max(1, int(round(1.0 / max(s.get("tuft_k", 1.0), 0.05))))]      # winter: a few dry stalks only
        gr = P.meadow(pts_, kind=s["blades"], tall=tall, per=per, sway=0, name=name + nm)
        for vv in gr.data.vertices: vv.co.z += _hit(bvh2, vv.co.x, vv.co.y, 0.0) - 0.01
        made.append(gr)
    if pp:
        made.append(_pebbles(name + "_pebbles", pp, s["pebble"], rnd))
    if lp:
        made.append(_leaves(name + "_leaves", lp, s["leaves"], rnd))
    print("ROAD", kind, season, "samples", n, "strip verts", len(V), "ground verts levelled", len(info), "verge clumps", len(vp), "crown", len(cp), "pebbles", len(pp))
    return made


def _pebbles(name, pts, tones, rnd):
    """small flattened domes (3-8 cm, a few up to 11), each turned and squashed its own way, drawn in 2 tones (toon),
    one of the season's tone pairs each; sunk a third (never sitting on top like beads)"""
    mats = [P.toon(f"{name}_{i}", lit, sh, to_light=OLD_TO_LIGHT, split=0.3, soft=0.1) for i, (lit, sh) in enumerate(tones)]      # split 0.3: a lit cap on the sun side, the rest its shade (split -0.15 lit the whole top: coins)
    bm = bmesh.new()
    for x, y, z in pts:
        r = rnd.uniform(0.022, 0.05) * (1.5 if rnd.random() < 0.1 else 1.0)      # r3 0.018-0.042 x 0.45-0.65 high: flat coins
        mt = Matrix.Translation((x, y, z - r * 0.25)) @ Matrix.Rotation(rnd.uniform(0, 6.3), 4, "Z") @ Matrix.Diagonal((r * rnd.uniform(0.9, 1.4), r, r * rnd.uniform(0.75, 1.0), 1.0))
        vs = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=mt)["verts"]; mi = rnd.randrange(len(mats))
        for f in {f for q in vs for f in q.link_faces}: f.material_index = mi
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


def _leaves(name, pts, colours, rnd):
    """fallen leaves: flat pointed ovals 6-11 cm, any turn, a little tilt, one season colour each (drawn: own colour, FLOOR
    switch like field_ground.flowers: the light field wires them)"""
    V, F, C = [], [], []
    for x, y, z in pts:
        L_ = rnd.uniform(0.06, 0.11); W_ = L_ * rnd.uniform(0.38, 0.5); a = rnd.uniform(0, 6.283); ca, sa = math.cos(a), math.sin(a)
        tz = rnd.uniform(-0.25, 0.25); col = hx4(rnd.choice(colours)); k = len(V)
        for px, py in ((-0.5, 0.0), (-0.25, 0.42), (0.15, 0.5), (0.5, 0.0), (0.15, -0.5), (-0.25, -0.42)):      # a leaf outline (stem end round, tip pointed)
            lx, ly = px * L_, py * W_; V.append((x + lx * ca - ly * sa, y + lx * sa + ly * ca, z + px * L_ * tz)); C.append(col)
        F.append(tuple(range(k, k + 6)))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    ca_ = me.color_attributes.new("lc", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(C): ca_.data[i].color = c
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "lc"
    e, d, mx, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(at.outputs["Color"], e.inputs["Color"]); L.new(at.outputs["Color"], d.inputs["Color"])
    L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    return o


# ---------------------------------------------------------------- the demo (on pieces 1-3)
# The road comes from behind the lens through the stage (the people stand on it, Czech 0.5), runs away over the field
# bank behind the heads (the rise), turns left along the valley floor ~15 m from the stream bed (water = piece 8), round
# the stream's bend on its outer side and away up the valley between the forested sides (the valley lens). A field path
# leaves it at the worn spot on its right (piece 1's worn spot = the path's trodden start), over the ditch, the bank and
# the grassy mound to the stream.
ROAD = [(1.2, -70.0), (0.2, -25.0), (-0.45, 0.0), (-0.9, 12.0), (-2.6, 22.0), (-9.0, 27.0), (-30.0, 26.5), (-70.0, 28.5), (-120.0, 40.0),
        (-165.0, 62.0), (-210.0, 100.0), (-262.0, 170.0), (-281.0, 250.0), (-267.0, 330.0), (-286.0, 420.0), (-270.0, 515.0), (-283.0, 615.0), (-262.0, 720.0)]      # r1: a ruler-straight ribbon up the valley -> it winds
PATH = [(1.0, 5.0), (3.2, 5.6), (6.0, 8.5), (9.0, 13.0), (11.5, 18.5), (13.5, 25.0), (16.0, 33.0)]
FEET = [(-0.6, 0.0, 0.35), (0.7, 0.3, 0.35)]
try:
    import relief as _R
    VIEWS = list(_R.VIEWS) + [("low", (0.55, -4.4, 1.75), (-0.1, 1.0, 0.45), 26)]      # Czech 0.5: looking down the road at the people's feet
except ImportError: VIEWS = None


def demo(season="summer"):
    """for show_terrain.py: piece 3's demo place (field, relief, forest, far ridges) + the road through the stage + a
    field path (winter: a trail of footprints + a sledge track); piece 1's tufts / flowers rebuilt off the dirt"""
    import importlib, ridges as RG; importlib.reload(RG)
    objs = RG.demo(season); g = objs[0]
    for o in [o for o in objs if o.name in (g.name + "_tufts", g.name + "_flowers")]: bpy.data.objects.remove(o, do_unlink=True)
    made = road(g, ROAD, kind="road", season=season, seed=3)
    made += road(g, PATH, kind="trail" if season == "winter" else "path", season=season, seed=5)
    keep = FEET + keep_off(g)
    tf = FG.tufts(g, centre=(0.2, -1.2), radius=4.5, keep_off=keep); fl = FG.flowers(g, centre=(0.0, 4.0), radius=12.0, keep_off=keep)
    return [g] + made + [o for o in (tf, fl) if o]

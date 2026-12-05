"""TERRAIN 11: VILLAGE LANE (step 5, the world kit; overnight run 2026-12-05, the raised bar; LANE ONLY: no houses / barn /
church = the default for the user's open question). A narrow village street that leaves the country road (piece 4) in a
T, with its verges, a kerb, an open ditch on one side, a dry-stone wall + field gate over a slab bridge on that side and a
post-and-rail fence with a garden gap on the other, on the ground of pieces 1-10.
    import lane as LN
    g = ...                                                   # pieces 1-10 first (bounds.demo)
    made, info = LN.lane(g, pts=[(x, y), ...], kind="cobble" | "earth", width=None, season=None, ditch=+1 | -1 | None,
                         lenses=[(x, y), ...], near=26.0, seed=11)
    LN.demo(season)                                           -> piece 10's demo place (bounds.demo) + this piece
lane() = roads.road() with a lane kind registered at run time (roads.py untouched: it levels the bed in the ground mesh,
lays the strip, registers the bed so z_at() / grass / the keep-offs of every piece know it), then for "cobble" the strip
gets the lane's own material (joints near, the painted engine cobbleHD far) and the setts as GEOMETRY near the lenses
(Geometry Nodes: 5 sett prototypes, one instancer), the ditch is carved beside it; bounds.build() (piece 10) puts the wall,
the gate and the fence; grass.meadow() (piece 5) the verges; water.water_mat() (piece 8) the ditch's water / ice.

FEATURE LIST (refs: terrain/ref/FEATURES_village_lane.md, frames ref/village_lane/; NO ref for cobbles, an open ditch, a
spring lane, a house-look winter lane: knowledge in the house style, said plainly):
  [1] COBBLE LANE (knowledge; tones from cart_50's stone + the engine's cobbleHD): ~3.6 m wide (two carts pass slowly),
      setts ~0.13-0.19 x 0.14 m laid in ROWS ACROSS the lane in running bond, each its own size / turn / tone (grey-beige,
      a few warmer and bluer ones), rounded tops (bevelled, domed), sunk in, dark JOINTS ~1 cm between them; a CENTRAL
      GUTTER (the lane dishes 3.5 cm to its middle, a line of long stones laid lengthwise); two WHEEL TRACKS ~1.5 m apart
      worn smoother + paler (flatter domes); a KERB of long edge stones each side; MOSS / grass in the joints near the
      edges; the lane a pale warm grey, lighter than the meadow (czech_3: the house lane is the palest thing on the ground).
  [2] EARTH LANE (jar_28 / czech_3): packed brown earth (jar_28 mid #c09962), two wheel ruts ~1.5 m apart, a grass strip
      in the middle, stones, soft edges = roads.py's drawing in the lane's own earth tone (kind "earth").
  [3] T JUNCTION (czech_3's lane mouths): the lane leaves the country road square, its strip lies over the road's edge
      and fades into the road's gravel (no seam, no verge flecks across the mouth); the setts start ragged ~0.5 m in; the
      road fence and its verge tufts stop at the mouth.
  [4] VERGES: 1-1.2 m of combed grass + flowers (grass.meadow, piece 5) both sides, tufts creeping over the kerb, never
      on the setts; a DRY-STONE WALL (bounds.py, piece 10) beyond the ditch side, a FIELD GATE in it, a post-and-rail FENCE
      on the other side with a GARDEN GAP.
  [5] OPEN DITCH (knowledge; czech_3 shows only its culvert): ~1.5 m wide, 0.45 m deep U in the verge on one side, grassy
      slopes (the ground's own paint + lush blades rooted on the slopes), a narrow WET DARK BOTTOM, a TRICKLE of water
      (water.py's look) in autumn / spring, dry dark mud in summer, ice in winter; a STONE SLAB BRIDGE where the gate
      crosses it (4 slabs of the approved rocks.py stone, the dark slot under them).
  [6] SEASONS: summer dry (dust-pale setts, dark dry joints, the ditch dry); autumn WET (setts darker + a little sheen,
      leaves in the gutter + along the kerbs, water in the ditch); winter SNOW on the setts + in the joints, the trodden
      wheel lines showing the stones, an icy ditch; spring MUD in the joints, puddles in the gutter, the ditch full.
  [7] NEAR = GEOMETRY, FAR = PAINT: setts as geometry within `near` m of a lens, thinning out over +-4 m at random; the
      strip under them draws the joints there and the painted cobbleHD rows (same size, same tones) past it, fading to
      one tone far off; with distance the lane is one pale ribbon over the ground (czech_3 far).
MEASURED 2026-12-05 (show_terrain.py's build half with PIECE=bounds + lane.build_demo + own grab loop, preset "clear"
as-is, focus per view; grabs lane_ours/, WORLD-HAZE DIAGNOSTIC lane_ours/diag_world/ = haze 60-700 m 0.6, edge 0.9 in
memory only; new lenses: "lane" (eye height down the lane), "lanestage" (the stage people on the lane, looking back at
the T), "ditch" (from the kerb into the ditch, bridge + gate); no earlier lens sees the lane; sheet lane_check.jpg).
Richness LC / ED (grass.py's method, refs at our pixel scale): feet 38/30 vs cart_50's flagstones 7/5 (no cobble ref),
verge + kerb 59/38 vs czech_3 51/50, ditch 49/36 vs czech_3's culvert 55/50, mid lane 46/25 vs czech_3 22/15 (r1 52/32:
the joints now fill toward the stone's tone with distance). Tones (shade / mid / lit): feet #4d4133 / #bca58f / #c8b5a6
vs cart_50 #b38c64 / #debc86 / #efce95; mid lane #6a6f46 / #a08c73 / #b39f8c vs czech_3 #7c8c53 / #caaa87 / #d6b894
(ours a step darker + greyer). r1 offs fixed: the ground showed green through the dish (sunk 6 cm more), joints too dark
and wide, the ditch in shade read as blue water (own material with water.py's hue keep), winter setts all snow-blue (no
re-hue on the stones: the trodden lines show the stones). Regressions (changed px > 12 levels vs bounds_ours): stage
0.02-0.10 %, high 0.08-0.20 %, wide 0.3-0.4 % and low 0.9 % (piece 10's wide / low are its round-1 grabs: its own fix
round moved a pole and the wall after them). 5179 setts from 5 prototypes on one instancer; lane build ~28 s on top of
the bounds chain (~75-90 s); memory peak 11.8 GB; no crash. Earth kind: built by roads.road's drawing, not grabbed.
FIX ROUND (lead, 4 offs): (1) EARTH kind built + grabbed (lane_ours_earth/: summer + winter, lane + lanestage, as-is + diag;
roads.road_mat in the ln_earth tone + a ragged mouth feather on its alpha): mid lane LC/ED 24/11 vs czech_3 22/15, tones
#5e8332 / #ab8963 / #ba9b75 as-is (diag #c6a785 / #ccaf91) vs #7c8c53 / #caaa87 / #d6b894; its verge 24/9 vs czech_3's
flower verge 51/50. (2) cobble past ~6 m: joints fill 60 % toward the stone by 18 m, setts + far paint dustier (the road's
mid tone) and ~10 % lighter, grime off the sides: mid lane 46/25 -> 32/13, mid #a08c73 -> #a89178 as-is (diag #c3ae97);
the feet unchanged (38/30, #bca58f). (3) bridge = slab(): 2 thick broken stone slabs of our own geometry at true size in the
approved rocks.py chalk material + line (r1: rocks squashed 7x stretched their print into planks). (4) autumn puddles
amount 0.8, 7 mm over the gutter stones: visible in the lane view. Regressions stage 0.04-0.10 %, high 0.08-0.20 %, wide
0.30-0.42 %; memory peak 12.4 GB; no crash. NB rebuild(kind=) sets the module's KIND: a reload keeps it (set KIND back)."""
import json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as MN
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "objects"), os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import seasons
import field_ground as FG
import roads as RD
from cl_lib import hx4

TAG = "tg_ln11"
COBBLE_TEX = os.path.join(HERE, "..", "tex_pack", "png", "cobbleHD.png")      # the engine's painted setts (rows, ~39 a tile)
TEX_M = 6.2           # m a cobbleHD tile spans (39 setts x ~0.16 m)
SETT_TOP = 0.022      # m a sett proto rises over its origin (the joint fill = the strip)
TRACK = 0.75          # m: the wheel tracks' centres from the middle (cart gauge ~1.5 m)
# the lane kinds, registered in roads.KINDS at run time (roads.py stays as it is): camber < 0 = the dish to a central gutter
LANE_KINDS = dict(
    cobble=dict(width=3.6, ruts=0.0, crown=0.0, rag=0.12, pebbles=0.0, verge=0.0, level=True, tone="road", camber=-0.035),
    earth=dict(width=3.2, ruts=0.72, crown=0.3, rag=0.3, pebbles=1.6, verge=0.0, level=True, tone="ln_earth", camber=0.02))
def _register():      # a reload of roads.py (the demo chain reloads it) resets its KINDS: lane() registers again
    for _k, _v in LANE_KINDS.items(): RD.KINDS["lane_" + _k] = _v
_register()
DITCH = dict(off=1.15, half=0.75, bottom=0.2, depth=0.45)      # from the lane's edge: verge width, the U's half width at the top / bottom, depth (m)


def _smooth(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)


def _tag(objs):
    for o in objs: o[TAG] = 1
    return objs


# ---------------------------------------------------------------- the way (roads.py's own sampling: identical samples)
class Way:
    """the lane's centre line: X, Y, S (arc length), T (unit tangent), N (left normal) + at(s) / frame(x, y)"""
    def __init__(s, pts):
        X, Y, S, TX, TY = RD._sample(pts)
        s.X, s.Y, s.S, s.TX, s.TY = map(np.array, (X, Y, S, TX, TY)); s.NX, s.NY = -s.TY, s.TX
        s.kd = KDTree(len(X))
        for i in range(len(X)): s.kd.insert((X[i], Y[i], 0.0), i)
        s.kd.balance()

    def at(s, v, u=0.0):
        """(x, y, tx, ty) at arc length v, u m to the left"""
        x, y = np.interp(v, s.S, s.X), np.interp(v, s.S, s.Y); tx, ty = np.interp(v, s.S, s.TX), np.interp(v, s.S, s.TY)
        k = math.hypot(tx, ty) or 1.0; tx, ty = tx / k, ty / k
        return x - ty * u, y + tx * u, tx, ty

    def frame(s, P):
        """P (n, 2) -> (v along, u left of the way, |offset along the nearest sample|)"""
        P = np.asarray(P, float).reshape(-1, 2); I = np.array([s.kd.find((p[0], p[1], 0.0))[1] for p in P], int)
        dx, dy = P[:, 0] - s.X[I], P[:, 1] - s.Y[I]; a = dx * s.TX[I] + dy * s.TY[I]
        return s.S[I] + a, dx * s.NX[I] + dy * s.NY[I], np.abs(a)


# ---------------------------------------------------------------- clearing what earlier pieces put on the lane
CLEAR_PREFIX = ("tg_meadow", "tg_field_tufts", "tg_field_flowers", "tg_fields", "tg_forest", "tg_trees", "tg_rocks9", "tg_cliff9",
                "tg_bounds10", "tg_road_", "tg_path_", "tg_trail_")


def clear(way, v0, v1, left, right, keep=()):
    """take every earlier piece's points / faces / small objects off the band v0..v1 along the way, `left` m to its left and
    `right` m to its right (instancer points, field + shade faces, tufts, leaves, pebbles, gates); the strips (tg_road,
    tg_path) and the ground stay -> {object: removed}"""
    sc = bpy.context.scene; out = {}
    def inside(P):
        v, u, a = way.frame(P); return (v > v0) & (v < v1) & (u < left) & (u > -right) & (a < 2.0)
    for o in list(sc.objects):
        if o.type != "MESH" or o.get(TAG) or o.name in keep or not o.name.startswith(CLEAR_PREFIX) or o.location.z < -200: continue
        me = o.data; n = len(me.vertices)
        if not n: continue
        if "_gate" in o.name:      # piece 10's gates: whole objects
            c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
            if inside([(c.x, c.y)])[0]: out[o.name] = "object"; bpy.data.objects.remove(o, do_unlink=True)
            continue
        Mw = np.array(o.matrix_world); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3]
        if len(me.polygons):
            fc = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", fc); fc = fc.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3]
            dead = np.nonzero(inside(fc[:, :2]))[0]
            if not len(dead): continue
            bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context="FACES"); bm.to_mesh(me); bm.free(); me.update()
        else:
            m = inside(co[:, :2])
            if o.name.endswith("_rails") and me.attributes.get("rot") is not None:      # a rail whose far end lies in the band goes too (no rail into the gap)
                rot = np.empty(n * 3); me.attributes["rot"].data.foreach_get("vector", rot); sv = np.empty(n * 3); me.attributes["sv"].data.foreach_get("vector", sv)
                end = np.array([co[i] + np.array(Euler(rot[3 * i:3 * i + 3]).to_matrix() @ Vector((0.0, 0.0, 2.4 * sv[3 * i + 2]))) for i in range(n)])
                m |= inside(end[:, :2])
            dead = np.nonzero(m)[0]
            if not len(dead): continue
            bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[i] for i in dead], context="VERTS"); bm.to_mesh(me); bm.free(); me.update()
        out[o.name] = int(len(dead))
    return out


# ---------------------------------------------------------------- materials
def _m(N, L, op, a, b=None): return FG._m(N, L, op, a, b)
def _mix(N, L, f, a, b): return RD._mix(N, L, f, a, b)
def _ss(N, L, v, lo, hi, a=0.0, b=1.0): return RD._ss(N, L, v, lo, hi, a, b)
def _noise(N, L, vec, sc, det=2.0): return FG._noise(N, L, vec, sc, det)


def _att(N, name, kind="GEOMETRY"):
    a = N.new("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = kind; return a


def _xyz(N, L, x, y, z=0.0):
    c = N.new("ShaderNodeCombineXYZ")
    for i, q in enumerate((x, y, z)):
        if isinstance(q, (int, float)): c.inputs[i].default_value = q
        else: L.new(q, c.inputs[i])
    return c.outputs[0]


def _finish(m, N, L, b, col, s, alpha=None, rough=None):
    b.inputs["Roughness"].default_value = 0.9; b.inputs["Specular IOR Level"].default_value = 0.2
    if rough is not None:
        if isinstance(rough, (int, float)): b.inputs["Roughness"].default_value = rough
        else: L.new(rough, b.inputs["Roughness"])
    L.new(col, b.inputs["Base Color"]); em = FG.light_out(N, L, b, s); sh = em.outputs[0]
    if alpha is not None:
        m.surface_render_method = "DITHERED"; tr, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
        L.new(alpha, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(sh, mx.inputs[2]); sh = mx.outputs[0]
    L.new(sh, next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"]); m.cycles.emission_sampling = "NONE"
    return m


def _tint(s):
    """the linear multiplier taking cobbleHD's mean to the season's sett mean (the paint = the geometry's tones)"""
    img = bpy.data.images.load(COBBLE_TEX, check_existing=True)
    a = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); mean = a.reshape(-1, 4)[:, :3].mean(0)      # linear (sRGB image -> linear floats)
    want = np.mean([hx4(c)[:3] for c, _w in s["ln_sett"]], 0)
    return img, tuple(float(v) for v in want / np.maximum(mean, 1e-4))


def strip_mat(name, s, h):
    """the cobble strip: JOINTS where the setts stand (attribute lg = 1: dark earth, moss toward the kerbs, mud / snow by
    season), the PAINTED setts past them (cobbleHD rows, tinted to the season's sett tones, a darker gutter + kerb line,
    winter snow with trodden lines, spring puddles), fading to one tone far off; crisp edge just past the kerb"""
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    u, v, lg = _att(N, "ru").outputs["Fac"], _att(N, "rv").outputs["Fac"], _att(N, "lg").outputs["Fac"]
    au = _m(N, L, "ABSOLUTE", u); c2 = _xyz(N, L, v, u, 0.7)
    img, tint = _tint(s); it = N.new("ShaderNodeTexImage"); it.image = img; it.interpolation = "Linear"
    L.new(_xyz(N, L, _m(N, L, "DIVIDE", v, TEX_M), _m(N, L, "DIVIDE", u, TEX_M)), it.inputs["Vector"])
    tm = N.new("ShaderNodeVectorMath"); tm.operation = "MULTIPLY"; L.new(it.outputs["Color"], tm.inputs[0]); tm.inputs[1].default_value = tint; paint = tm.outputs[0]
    dist = N.new("ShaderNodeCameraData").outputs["View Distance"]
    avg = s["ln_sett"][0][0]
    paint = _mix(N, L, _ss(N, L, dist, 45.0, 110.0), paint, avg)      # far: one tone (the rows < 1 px: moire)
    jd, jm = s["ln_joint"]
    edge = _ss(N, L, _m(N, L, "ADD", au, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, c2, 1.6), 0.5), 0.5)), h - 0.75, h - 0.25)      # moss creeps in from the kerbs, ragged
    joint = _mix(N, L, edge, jd, jm)
    joint = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, dist, 5.0, 18.0), 0.6), joint, avg)      # r1 mid lane LC 52 / fix 46 vs czech_3 22: the dark joints read as a busy dot grid past ~8 m -> they fill toward the stone's tone with distance (the feet keep them)
    if not s.get("ln_snow"): paint = RD._scale(N, L, _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, dist, 6.0, 25.0), 0.3), paint, s["road"][1]), _m(N, L, "ADD", 1.0, _m(N, L, "MULTIPLY", _ss(N, L, dist, 6.0, 25.0), 0.08)))      # dust: the lane far off a step warmer + lighter (czech_3's dusty lane)
    paint = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, au, 0.16, 0.08), 0.35), paint, jd)      # the gutter line a step darker far off
    kb = _m(N, L, "MULTIPLY", _m(N, L, "GREATER_THAN", au, h - 0.24), _m(N, L, "LESS_THAN", au, h - 0.2))
    paint = _mix(N, L, _m(N, L, "MULTIPLY", kb, 0.6), paint, jd)      # the joint inside the kerb stones
    if s.get("ln_snow"):      # winter far: snow, the two trodden wheel lines bluer with the stones showing through
        sn, trod = s["ln_snow"]
        tr_ = _ss(N, L, _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", au, TRACK)), 0.32, 0.12)
        paint = _mix(N, L, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", tr_, 0.55)), paint, sn)
        paint = _mix(N, L, _m(N, L, "MULTIPLY", tr_, 0.5), paint, trod)
    col = _mix(N, L, lg, paint, joint)
    gravel, _h = RD.dirt(N, L, c2, s)      # the MOUTH: the road's own gravel runs on into the lane, the setts start ragged on it
    col = _mix(N, L, _ss(N, L, _m(N, L, "ADD", v, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, c2, 1.8), 0.5), 0.8)), 0.6, 1.5), gravel, col)
    rough = 0.9
    if s.get("ln_puddle"):      # spring (autumn less): long shallow puddles lying in the gutter, the hour's sky in them (roads.py's way)
        import ridges as RG
        fg = N.new("ShaderNodeGroup"); fg.node_tree = RG._field(); fg.name = "ROAD_FIELD"
        pb = _m(N, L, "SUBTRACT", _noise(N, L, _xyz(N, L, _m(N, L, "MULTIPLY", v, 0.8), 3.0, 1.0), 1.0, 2.0), _m(N, L, "MULTIPLY", au, 1.6))
        pz = _ss(N, L, pb, 0.62 - 0.08 * s["ln_puddle"], 0.63 - 0.08 * s["ln_puddle"])
        col = _mix(N, L, pz, col, _mix(N, L, 0.25, fg.outputs["HazeCol"], "#5a6878")); rough = _m(N, L, "SUBTRACT", 0.9, _m(N, L, "MULTIPLY", pz, 0.75))
    wob = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, _xyz(N, L, v, _m(N, L, "SIGN", u), 3.0), 2.5), 0.5), 0.08)
    alpha = _m(N, L, "LESS_THAN", au, _m(N, L, "ADD", h + 0.05, wob))      # just past the kerb: the verge's own ground shows round it
    alpha = _m(N, L, "MULTIPLY", alpha, _ss(N, L, _m(N, L, "ADD", v, _m(N, L, "MULTIPLY", _noise(N, L, c2, 2.2), 0.3)), 0.0, 0.4))      # the mouth (on the road's own bed): fades into its gravel
    return _finish(m, N, L, b, col, s, alpha, rough)


def sett_mat(name, s):
    """one material for every sett / kerb / gutter stone: the per-sett colour (instancer attribute cl), grime down the
    sides + into the joint (the up-facing top stays clean), a faint stone grain, the wheel tracks' wear (cs.r: paler,
    smoother), snow on the top (cs.g), wet (cs.b: darker, a little sheen), mud low on the sides (spring)"""
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    cl = _att(N, "cl", "INSTANCER").outputs["Color"]; cs = N.new("ShaderNodeSeparateColor"); L.new(_att(N, "cs", "INSTANCER").outputs["Color"], cs.inputs[0])
    wear, snow, wet = cs.outputs[0], cs.outputs[1], cs.outputs[2]
    geo = N.new("ShaderNodeNewGeometry"); nz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nz.inputs[0]); nz = nz.outputs["Z"]
    oc = N.new("ShaderNodeTexCoord").outputs["Object"]; oz = N.new("ShaderNodeSeparateXYZ"); L.new(oc, oz.inputs[0]); oz = oz.outputs["Z"]
    top = _ss(N, L, nz, 0.55, 0.92)      # 1 on the up-facing top, 0 down the sides
    far = _ss(N, L, N.new("ShaderNodeCameraData").outputs["View Distance"], 6.0, 22.0)      # fix round: past ~6 m dustier, the sides less dark (the mid lane read busy + dark)
    grime = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, top), _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", wear, 0.5))), _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", far, 0.7)))
    col = RD._scale(N, L, cl, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", grime, s["ln_grime"])))
    col = RD._scale(N, L, col, _m(N, L, "ADD", 0.94, _m(N, L, "MULTIPLY", _noise(N, L, oc, 38.0, 3.0), 0.12)))      # the stone's grain (fine, low contrast)
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 70.0; L.new(oc, vo.inputs["Vector"])
    col = RD._scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vo.outputs["Distance"], 0.12), 0.12)))      # small pits
    col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", wear, top), 0.45), col, s["ln_wear"])      # polished by the wheels
    if not s.get("ln_snow"): col = RD._scale(N, L, _mix(N, L, _m(N, L, "MULTIPLY", far, 0.25), col, s["road"][1]), _m(N, L, "ADD", 1.0, _m(N, L, "MULTIPLY", far, 0.1)))      # dust, a step lighter
    if s.get("ln_mud"):      # spring: mud up the sides from the joints
        col = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, oz, 0.012, -0.004), _m(N, L, "SUBTRACT", 1.0, top)), col, s["ln_mud"])
    col = _mix(N, L, _m(N, L, "MULTIPLY", wet, 0.55), col, RD._scale(N, L, col, 0.62))      # wet: darker
    if s.get("ln_snow"):      # snow on the tops (soft edge round each stone), the sides keep the stone
        col = _mix(N, L, _m(N, L, "MULTIPLY", snow, _ss(N, L, nz, 0.35, 0.8)), col, s["ln_snow"][0])
    rough = _m(N, L, "SUBTRACT", 0.88, _m(N, L, "ADD", _m(N, L, "MULTIPLY", wet, 0.4), _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", wear, top), 0.15)))      # >= 0.38 (matte rule)
    b.inputs["Specular IOR Level"].default_value = 0.3
    return _finish_r(m, N, L, b, col, dict(s, cool=None), rough)      # no snow re-hue on the stones (r1 winter: every sett went the same snow blue, the trodden lines did not read)


def _finish_r(m, N, L, b, col, s, rough):
    L.new(col, b.inputs["Base Color"]); L.new(rough, b.inputs["Roughness"]); em = FG.light_out(N, L, b, s)
    L.new(em.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"]); m.cycles.emission_sampling = "NONE"
    return m


def ditch_mat(name, s):
    """the ditch's surface from its attribute du (m from its middle): the grassy U slopes (the season's grass, a two-green
    speckle, lit with water.py's SHADE HUE KEEP: r1 drew them with the ground's own material and the slope in shade went
    lavender-blue = read as water in summer), the wet dark mud bottom with a few pebble specks, a ragged edge at the rim
    into the ground's own paint; winter: snow (the season's grass key is snow)"""
    import water as WA
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    du = _m(N, L, "ABSOLUTE", _att(N, "du").outputs["Fac"]); pos = N.new("ShaderNodeNewGeometry").outputs["Position"]
    mud, wet, edge_w = s["ln_bed"]; n1 = _noise(N, L, pos, 2.5)
    vg = N.new("ShaderNodeTexVoronoi"); vg.inputs["Scale"].default_value = 22.0; L.new(pos, vg.inputs["Vector"])
    sg = N.new("ShaderNodeSeparateColor"); L.new(vg.outputs["Color"], sg.inputs[0])
    grass = _mix(N, L, _m(N, L, "GREATER_THAN", sg.outputs[0], 0.55), s["deep"], s["grass"])
    col = _mix(N, L, _ss(N, L, _m(N, L, "ADD", du, _m(N, L, "MULTIPLY", n1, 0.15)), 0.32, 0.12), mud, wet)
    vp = N.new("ShaderNodeTexVoronoi"); vp.inputs["Scale"].default_value = 14.0; L.new(pos, vp.inputs["Vector"])
    sp = N.new("ShaderNodeSeparateColor"); L.new(vp.outputs["Color"], sp.inputs[0])
    col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vp.outputs["Distance"], 0.25), _m(N, L, "GREATER_THAN", sp.outputs[0], 0.85)), col, "#8a7e6a")
    col = _mix(N, L, _ss(N, L, _m(N, L, "ADD", du, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", n1, 0.5), 0.2)), edge_w - 0.04, edge_w + 0.06), col, grass)
    alpha = _m(N, L, "LESS_THAN", _m(N, L, "ADD", du, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, pos, 1.3), 0.5), 0.3)), 0.86)
    b.inputs["Roughness"].default_value = 0.8; m.surface_render_method = "DITHERED"; WA._lit(m, N, L, col, s, alpha, keep=0.75)
    return m


# ---------------------------------------------------------------- setts (geometry near the lenses)
def _proto_mesh(name, sx, sy, sz, p, seed, top=SETT_TOP, mat=None):
    """a sett: a superellipsoid (boxy with round edges, domed top) sx along x sy across, its top `top` over the origin,
    each its own lumps (hand-dressed stone)"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
    f = lambda a, e: math.copysign(abs(a) ** e, a)
    for q in bm.verts:
        x, y, z = q.co; j = 0.006 * MN.noise(Vector((x * 1.7 + seed, y * 1.7, z * 1.7)))
        q.co = Vector((f(x, p) * sx / 2 + j, f(y, p) * sy / 2 + j, f(z, p * (1.5 if z > 0 else 0.6)) * sz / 2 + j))
    zt = max(q.co.z for q in bm.verts)
    for q in bm.verts: q.co.z += top - zt
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for pl in me.polygons: pl.use_smooth = True
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o


PROTOS = [(0.14, 0.16, 0.10, 0.32), (0.14, 0.16, 0.10, 0.45), (0.14, 0.14, 0.10, 0.6),      # sett, worn sett, round cobble (sx along, sy across, sz, p)
          (0.26, 0.16, 0.10, 0.34), (0.5, 0.2, 0.22, 0.3)]                                       # gutter stone (lengthwise), kerb


def setts(g, strip, way, H, s, lenses, near, seed, name, gutter=True):
    """the sett instances on the strip (ray-cast onto it: camber, dish, levelled bed), rows across in running bond,
    a lengthwise gutter line, kerbs, kept within `near` m of a lens (thinning over +-4 m) -> the instancer object"""
    import bounds as BD
    rnd = random.Random(seed); coll = BD._coll(f"{name}_protos"); mat = sett_mat(f"{name}_sett_{s['_name']}", s)
    for i, (sx, sy, sz, p) in enumerate(PROTOS): BD._own(_proto_mesh(f"ln11p_{i}", sx, sy, sz, p, seed + i, SETT_TOP + (0.008 if i == 4 else 0.0), mat), coll)
    dg = bpy.context.evaluated_depsgraph_get(); strip.data.update(); bvh = BVHTree.FromObject(strip, dg)
    pal = s["ln_sett"]; cols = [hx4(c)[:3] for c, _ in pal]; w_ = np.array([w for _, w in pal], float); w_ /= w_.sum()
    P, K, SV, R, CL, CS = [], [], [], [], [], []
    wet = s.get("ln_wet", 0.0); snowy = bool(s.get("ln_snow"))
    def put(v, u, k, along, across, hz, yaw_j, wear=0.0):
        x, y, tx, ty = way.at(v, u); d = min(math.hypot(x - lx, y - ly) for lx, ly in lenses)
        if d > near + 4 or (d > near - 4 and rnd.random() > (near + 4 - d) / 8.0): return
        hit = bvh.ray_cast(Vector((x, y, 50.0)), Vector((0.0, 0.0, -1.0)))
        if hit[0] is None: return
        sx, sy, sz, _ = PROTOS[k]; ci = int(np.searchsorted(np.cumsum(w_), rnd.random()))
        c = np.array(cols[min(ci, len(cols) - 1)]) * rnd.uniform(0.9, 1.08)
        P.append((x, y, hit[0].z - 0.004 - (0.006 * wear))); K.append(k)
        SV.append((along / sx, across / sy, hz * (1.0 - 0.3 * wear)))
        R.append((rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), math.atan2(ty, tx) + yaw_j))
        tr = TRACK; on_track = max(0.0, 1.0 - abs(abs(u) - tr) / 0.28) if k < 3 else 0.0
        sn = 0.0 if not snowy else (0.15 if (on_track > 0.4 or abs(u) < 0.2) else 1.0)
        CL.append(tuple(c) + (1.0,)); CS.append((max(wear, on_track), sn, wet, 1.0))
    total = float(way.S[-1]); Hs = lambda v: float(np.interp(v, way.S, H))
    v = 0.35 + rnd.uniform(0.0, 0.2)
    while v < total - 0.3:
        pitch = rnd.uniform(0.13, 0.155); h = Hs(v) - 0.27; u = -h + rnd.uniform(-0.09, 0.0)
        while u < h - 0.05:
            w = rnd.uniform(0.12, 0.2); w = min(w, h - u) if h - u > 0.08 else w
            uc = u + w / 2
            if not (gutter and abs(uc) < 0.12) and (v > 0.9 or rnd.random() < (v - 0.2) / 0.7):      # the mouth: ragged start
                k = 2 if rnd.random() < 0.12 else (1 if abs(abs(uc) - TRACK) < 0.3 else 0)
                put(v + rnd.uniform(-0.006, 0.006), uc, k, pitch * 0.98, w * 0.975, rnd.uniform(0.85, 1.15), rnd.uniform(-0.07, 0.07), max(0.0, 1.0 - abs(abs(uc) - TRACK) / 0.28))
            u += w
        v += pitch
    if gutter:      # the gutter: long stones laid lengthwise down the middle
        v = 0.6
        while v < total - 0.3:
            ln = rnd.uniform(0.22, 0.3); put(v + ln / 2, rnd.uniform(-0.01, 0.01), 3, ln * 0.94, 0.2, rnd.uniform(0.8, 1.0), rnd.uniform(-0.04, 0.04)); v += ln + rnd.uniform(0.005, 0.015)
    for sd in (-1, 1):      # kerbs: long edge stones, a few tilted / sunk
        v = 0.5 + rnd.uniform(0.0, 0.3)
        while v < total - 0.3:
            ln = rnd.uniform(0.38, 0.6); put(v + ln / 2, sd * (Hs(v) - 0.11), 4, ln * 0.96, 0.21, rnd.uniform(0.85, 1.05), rnd.uniform(-0.05, 0.05)); v += ln + rnd.uniform(0.008, 0.02)
    o = BD._inst(f"{name}_setts", coll, P, K, SV, R, CL, CS, shadow=True); o[TAG] = 1
    assert len(P) > 500, "setts: almost none placed (lenses / near?)"
    return o, len(P)


# ---------------------------------------------------------------- the ditch
def _profile(aw, d=DITCH):
    """depth share 0..1 at |m from the ditch's middle| (a U: flat bottom, rounded slopes, soft lip)"""
    return 1.0 - _smooth((np.asarray(aw, float) - d["bottom"]) / (d["half"] - d["bottom"]))


def ditch(g, way, H, side, s, lenses, name, d=DITCH, v0=0.0, v1=None, seed=5):
    """an open ditch `side` (+1 left / -1 right of the way) in the verge: the ground carved to a U (sunk under the
    strip), a strip with the ground's own material on the slopes + the wet bed, a water / ice ribbon (water.py) when
    the season has water -> (objects, centre line [(x, y)], rim z per sample)"""
    import grass as GR, water as WA
    v1 = float(way.S[-1]) if v1 is None else v1
    sel = np.nonzero((way.S >= v0) & (way.S <= v1))[0]; off = (H[sel] + d["off"] + d["half"]) * side
    CX, CY = way.X[sel] + way.NX[sel] * off, way.Y[sel] + way.NY[sel] * off; CS_ = way.S[sel]
    xs, ys, Z = GR._grid(g)
    rim = GR._bilin(xs, ys, Z, CX, CY); ds = np.gradient(CS_) if len(CS_) > 1 else np.ones(1)
    rim = np.array([float((np.exp(-0.5 * ((CS_ - CS_[i]) / 3.0) ** 2) * ds * rim).sum() / (np.exp(-0.5 * ((CS_ - CS_[i]) / 3.0) ** 2) * ds).sum()) for i in range(len(CS_))])
    TK = _smooth((CS_ - CS_[0]) / 2.5) * _smooth((CS_[-1] - CS_) / 2.5)      # the ditch runs out at both ends (no cut-off box)
    # 1. carve the ground: its verts round the ditch sunk under the profile (+ a margin for the coarse grid's chords)
    me = g.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    box = (co[:, 0] > CX.min() - 3) & (co[:, 0] < CX.max() + 3) & (co[:, 1] > CY.min() - 3) & (co[:, 1] < CY.max() + 3); q = np.nonzero(box)[0]
    kd = KDTree(len(CX))
    for i in range(len(CX)): kd.insert((CX[i], CY[i], 0.0), i)
    kd.balance(); TXs, TYs = way.TX[sel], way.TY[sel]
    for j in q:
        _, i, dist = kd.find((co[j, 0], co[j, 1], 0.0))
        if dist > d["half"] + 1.0: continue
        a = (co[j, 0] - CX[i]) * TXs[i] + (co[j, 1] - CY[i]) * TYs[i]
        if (i == 0 and a < -0.5) or (i == len(CX) - 1 and a > 0.5): continue
        aw = abs(-(co[j, 0] - CX[i]) * TYs[i] + (co[j, 1] - CY[i]) * TXs[i])
        z = rim[i] - (d["depth"] * float(_profile(aw)) + 0.16 * float(_profile(aw - 0.1))) * TK[i] - 0.03
        k = 1.0 - float(_smooth((aw - d["half"] - 0.25) / 0.6))
        co[j, 2] = min(co[j, 2], z * k + co[j, 2] * (1 - k)) if k > 0 else co[j, 2]
    me.vertices.foreach_set("co", co.ravel()); me.update()
    # 2. the strip: columns across the U, rows along (ditch_mat: grassy slopes, wet bed)
    us = np.array([-1.05, -0.85, -0.7, -0.58, -0.47, -0.37, -0.28, -0.2, -0.1, 0.0, 0.1, 0.2, 0.28, 0.37, 0.47, 0.58, 0.7, 0.85, 1.05])
    V, F, DU = [], [], []
    for i in range(len(CX)):
        nx_, ny_ = -TYs[i], TXs[i]
        for uu in us: V.append((CX[i] + nx_ * uu, CY[i] + ny_ * uu, rim[i] - d["depth"] * TK[i] * float(_profile(abs(uu))))); DU.append(uu)
    nc = len(us)
    for i in range(len(CX) - 1):
        for j in range(nc - 1):
            F.append((i * nc + j, (i + 1) * nc + j, (i + 1) * nc + j + 1, i * nc + j + 1))
    sm = bpy.data.meshes.new(name); sm.from_pydata(V, [], F)
    for pl in sm.polygons: pl.use_smooth = True
    sm.attributes.new("du", "FLOAT", "POINT").data.foreach_set("value", DU)
    sm.materials.append(ditch_mat(f"{name}_mat_{s['_name']}", s))
    so = bpy.data.objects.new(name, sm); bpy.context.scene.collection.objects.link(so); made = [so]
    # 3. water / ice: a still ribbon on the bed (water.py's own material: the stream's look, compiled once)
    if s.get("ln_water"):
        lvl, hw = s["ln_water"]; V, F, A = [], [], dict(wu=[], ws=[], wW=[], wd=[], wr=[], wf=[], wt=[], wq=[])
        for i in range(len(CX)):
            if TK[i] < 0.97: continue
            nx_, ny_ = -TYs[i], TXs[i]; ww = hw * (1.0 + 0.25 * MN.noise(Vector((CS_[i] / 2.5, seed, 0.4))))
            for k, uu in enumerate((-1.0, -0.5, 0.0, 0.5, 1.0)):
                V.append((CX[i] + nx_ * uu * ww, CY[i] + ny_ * uu * ww, rim[i] - d["depth"] + lvl))
                for key, val in (("wu", uu), ("ws", CS_[i]), ("wW", ww), ("wd", 0.25 * (1 - abs(uu))), ("wr", 0.0), ("wf", 0.0), ("wt", 0.0), ("wq", 1.0)): A[key].append(val)
        nr = len(V) // 5; F = [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(nr - 1) for j in range(4)]
        wm = bpy.data.meshes.new(name + "_water"); wm.from_pydata(V, [], F)
        for key, vals in A.items(): wm.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", vals)
        wm.materials.append(WA.water_mat(f"tg_stream_water_{s['_name']}", s))      # the stream's material (exists after piece 8: no new compile)
        wo = bpy.data.objects.new(name + "_water", wm); bpy.context.scene.collection.objects.link(wo); wo.visible_shadow = False; made.append(wo)
    return _tag(made), (CX, CY, CS_, rim, TK)


def _bed_z(info, x, y, d=DITCH):
    """the ditch surface z at (x, y) and |m from its middle| (inf far from it)"""
    CX, CY, CS_, rim, TK = info; i = int(np.argmin((CX - x) ** 2 + (CY - y) ** 2)); aw = math.hypot(CX[i] - x, CY[i] - y)
    return rim[i] - d["depth"] * TK[i] * float(_profile(aw)), aw


# ---------------------------------------------------------------- the verge meadow (piece 5) in front of a lens
def verges(g, season, cam, aim, name, way, H, ditch_info=None, radius=18.0):
    """grass.meadow round a lens, its cover only in front of it (water._bank_meadow's way), no blade on the setts (the
    kerb's outer joint allowed), blades on the ditch slopes rooted on the ditch's real surface, none on its wet bed"""
    import grass as GR
    me = g.data; old = np.empty(len(me.vertices), np.float32); has = me.attributes.get("mead") is not None
    if has: me.attributes["mead"].data.foreach_get("value", old)
    ax, ay = aim[0] - cam[0], aim[1] - cam[1]
    made = GR.meadow(g, centre=cam, radius=radius, keep_off=GR.FEET + RD.keep_off(g, near=200.0), lenses=[(cam[0], cam[1], ax, ay, 42.0)], fall=10.0, name=name, season=season)
    if has:
        new = np.empty(len(me.vertices), np.float32); me.attributes["mead"].data.foreach_get("value", new)
        gc = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", gc); gc = gc.reshape(-1, 3); vx, vy = gc[:, 0] - cam[0], gc[:, 1] - cam[1]
        front = (vx * ax + vy * ay) / np.maximum(np.hypot(vx, vy) * math.hypot(ax, ay), 1e-6) >= math.cos(math.radians(44.0))
        me.attributes["mead"].data.foreach_set("value", np.where(front, np.maximum(old, new), old).astype(np.float32)); me.update()
    for o in made:
        if o.type != "MESH" or not len(o.data.vertices): continue
        n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        v, u, a = way.frame(co[:, :2]); h = np.interp(v, way.S, H)
        dead = (np.abs(u) < h - 0.06) & (v > -0.5) & (v < way.S[-1] + 0.5) & (a < 2.0)
        if ditch_info is not None:
            for k in range(n):
                if dead[k]: continue
                z, aw = _bed_z(ditch_info, co[k, 0], co[k, 1])
                if aw < DITCH["half"] + 0.25:
                    if aw < DITCH["bottom"] + 0.06 and o.name.endswith(name): dead[k] = True
                    else: co[k, 2] = z - 0.01
            o.data.vertices.foreach_set("co", co.ravel()); o.data.update()
        vx, vy = co[:, 0] - cam[0], co[:, 1] - cam[1]
        dead |= (vx * ax + vy * ay) / np.maximum(np.hypot(vx, vy) * math.hypot(ax, ay), 1e-6) < math.cos(math.radians(44.0))
        idx = np.nonzero(dead)[0]
        if len(idx):
            bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in idx], context="VERTS"); bm.to_mesh(o.data); bm.free()
    return _tag(made)


def slab(name, at, yaw, size=(1.45, 2.35, 0.24), seed=7):
    """fix round (lead: "the bridge slabs read as planks"): one thick broken stone slab, our own geometry at true size (the
    approved rocks.py stone squashed 7x stretched its print into wood grain): a convex hull of a chipped rim top + bottom
    (rough broken edges, a slightly uneven top), the approved rocks.py chalk material + its line. at = the middle of its top
    face's height minus half its thickness (rests on the rims) -> [slab, line]"""
    import rocks as RK, parts as P
    rnd = random.Random(seed); sx, sy, sz = size; bm = bmesh.new()
    for zz in (-sz / 2, sz / 2):
        for k in range(14):
            a = 2 * math.pi * (k + rnd.uniform(-0.3, 0.3)) / 14; c, s_ = math.cos(a), math.sin(a); r = 1.0 / max(abs(c), abs(s_))      # a square rim
            ch = rnd.uniform(0.82, 0.97) if r > 1.25 else rnd.uniform(0.93, 1.0)      # corners chipped off
            bm.verts.new((c * r * ch * sx / 2 + rnd.uniform(-0.04, 0.04), s_ * r * ch * sy / 2 + rnd.uniform(-0.04, 0.04), zz + rnd.uniform(-0.025, 0.025) * (zz > 0) - 0.03 * (zz < 0) * rnd.random()))
    for _ in range(8):      # break planes on the edges
        a = rnd.uniform(0, 6.28); bm.verts.new((math.cos(a) * sx * 0.52, math.sin(a) * sy * 0.52, rnd.uniform(-sz * 0.3, sz * 0.3)))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    for q in [q for q in bm.verts if not q.link_faces]: bm.verts.remove(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, RK._mat(RK._klass(1.0), "chalk")); o.location = at; o.rotation_euler = (rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02), yaw + rnd.uniform(-0.03, 0.03))
    return [o] + P.shell([o], RK.LINE, thick=0.006)


# ---------------------------------------------------------------- the lane
def lane(g, pts, kind="cobble", width=None, season=None, ditch_side=+1, lenses=((0.0, 0.0),), near=26.0, seed=11, name="tg_lane11"):
    """a village lane along pts (first point = its mouth on a road). -> (objects, info dict: way, H, strip, ditch)"""
    _register()
    t = g["terrain"]; season = season or t["season"]; s = dict(seasons.SEASONS[season], _name=season)
    # roads.road levels + lays the strip + registers the bed; behind the mouth the ground stays the road's (restored)
    me = g.data; n = len(me.vertices); z_before = np.empty(n * 3); me.vertices.foreach_get("co", z_before); z_before = z_before.reshape(-1, 3)
    way = Way(pts)
    if kind == "cobble":
        made = RD.road(g, pts, width=width, kind="lane_cobble", season=season, seed=seed, name=name, verges=0.0, pebbles=0.0, near=0.0)
    else:
        made = RD.road(g, pts, width=width, kind="lane_earth", season=season, seed=seed, name=name, verges=0.0, near=max(math.hypot(*l) for l in lenses) + near)
    co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    behind = ((co[:, 0] - way.X[0]) * way.TX[0] + (co[:, 1] - way.Y[0]) * way.TY[0]) < -0.05
    co[behind, 2] = z_before[behind, 2]
    if kind == "cobble":      # the dish (camber < 0) lies UNDER roads.road's 3 cm sink: the ground showed green through the middle -> 6 cm more under the setts
        box = np.nonzero((co[:, 0] > way.X.min() - 4) & (co[:, 0] < way.X.max() + 4) & (co[:, 1] > way.Y.min() - 4) & (co[:, 1] < way.Y.max() + 4) & ~behind)[0]
        v_, u_, a_ = way.frame(co[box, :2]); h_ = (width or RD.KINDS['lane_cobble']['width']) / 2
        co[box, 2] -= 0.06 * (1.0 - _smooth((np.abs(u_) - h_) / 0.4)) * (a_ < 2.0)
    me.vertices.foreach_set("co", co.ravel()); me.update()
    strip = made[0]; sm = strip.data; ns = len(sm.vertices)
    rv = np.empty(ns, np.float32); sm.attributes["rv"].data.foreach_get("value", rv); rw = np.empty(ns, np.float32); sm.attributes["rw"].data.foreach_get("value", rw)
    nrow = len(way.S); ncol = ns // nrow; H = rw.reshape(nrow, ncol)[:, 0].astype(float)
    sc_ = np.empty(ns * 3); sm.vertices.foreach_get("co", sc_); sc_ = sc_.reshape(-1, 3)
    sc_[:, 2] += 0.04 * (1.0 - _smooth((rv - 0.5) / 2.0))      # the mouth lies OVER the road's edge + verge flecks (r: 2 cm tied with the road strip)
    sm.vertices.foreach_set("co", sc_.ravel())
    out = list(made); info = dict(way=way, H=H, strip=strip, kind=kind, season=season)
    if kind != "cobble":      # roads.road_mat's strip ends square at the mouth: its alpha x a ragged feather over the first 0.6 m (the road's gravel shows)
        m_ = sm.materials[0]; N, L = m_.node_tree.nodes, m_.node_tree.links; mx = next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs["Surface"].links[0].from_node
        a_src = mx.inputs[0].links[0].from_socket; v_ = _att(N, "rv").outputs["Fac"]; c2_ = _xyz(N, L, v_, _att(N, "ru").outputs["Fac"], 0.3)
        L.new(_m(N, L, "MULTIPLY", a_src, _ss(N, L, _m(N, L, "ADD", v_, _m(N, L, "MULTIPLY", _noise(N, L, c2_, 2.2), 0.3)), 0.0, 0.5)), mx.inputs[0])
    if kind == "cobble":
        d = np.min([np.hypot(sc_[:, 0] - lx, sc_[:, 1] - ly) for lx, ly in lenses], axis=0)
        sm.attributes.new("lg", "FLOAT", "POINT").data.foreach_set("value", np.clip((near + 4.0 - d) / 8.0, 0.0, 1.0).astype(np.float32))
        old = sm.materials[0]; sm.materials[0] = strip_mat(f"{name}_strip_{season}", s, float(np.median(H)))
        if old.users == 0: bpy.data.materials.remove(old)
        so, ns_ = setts(g, strip, way, H, s, lenses, near, seed, name); out.append(so); info["setts"] = ns_
        if s.get("leaves"):      # autumn: leaves caught in the gutter + along the kerbs, lying on the stones
            rnd = random.Random(seed + 3); lp = []
            for _ in range(int(way.S[-1] * 9)):
                vv = rnd.uniform(0.3, way.S[-1]); x0, y0, _, _ = way.at(vv)
                if min(math.hypot(x0 - lx, y0 - ly) for lx, ly in lenses) > near: continue
                h = float(np.interp(vv, way.S, H)); r_ = rnd.random()
                uu = rnd.gauss(0.0, 0.09) if r_ < 0.5 else (rnd.choice((-1, 1)) * (h - 0.25 + rnd.gauss(0.0, 0.07)) if r_ < 0.9 else rnd.uniform(-h, h))
                x, y, _, _ = way.at(vv, uu); lp.append((x, y, FG.z_at(g, x, y) + _camber_at(uu, h) + SETT_TOP + 0.012))
            if lp: lv = RD._leaves(f"{name}_leaves", lp, s["leaves"], rnd); lv[TAG] = 1; out.append(lv)
        if s.get("ln_puddle"):      # puddles lying over the gutter stones (near: the strip's are under the setts)
            out += _puddles(g, way, H, s, lenses, near, seed, name)
    if ditch_side:
        dm, dinfo = ditch(g, way, H, ditch_side, s, lenses, f"{name}_ditch", v0=1.0); out += dm; info["ditch"] = dinfo
    return _tag(out), info


def _camber_at(u, h):      # the cobble strip's dish (roads.road's camber term with LANE_KINDS cobble's -0.035)
    return -0.035 * (1 - min(1.0, (u / h) ** 2))



def _puddles(g, way, H, s, lenses, near, seed, name):
    """spring / autumn: long shallow puddles over the gutter (2 cm of water over the dish: the stone tops poke through)"""
    import ridges as RG
    rnd = random.Random(seed + 7); V, F = [], []
    v = 2.0
    while v < way.S[-1] - 2:
        x0, y0, _, _ = way.at(v)
        if min(math.hypot(x0 - lx, y0 - ly) for lx, ly in lenses) < near + 6 and rnd.random() < 0.45 * s["ln_puddle"]:
            ln = rnd.uniform(0.6, 2.2); wd = rnd.uniform(0.18, 0.4); k0 = len(V); n = 10
            for i in range(n + 1):
                tt = i / n; vv = v + ln * tt; w = wd * math.sin(math.pi * tt) ** 0.6 * (1 + 0.2 * MN.noise(Vector((vv * 3, seed, 0.2))))
                for uu in (-w, 0.0, w):
                    x, y, _, _ = way.at(vv, uu + 0.04 * MN.noise(Vector((vv * 2, 1.0, seed))))
                    V.append((x, y, FG.z_at(g, x, y) - 0.035 + SETT_TOP + 0.007))
            for i in range(n): F += [(k0 + i * 3 + j, k0 + (i + 1) * 3 + j, k0 + (i + 1) * 3 + j + 1, k0 + i * 3 + j + 1) for j in range(2)]
            v += ln + rnd.uniform(1.5, 5.0)
        else: v += 1.0
    if not V: return []
    me = bpy.data.meshes.new(name + "_puddles"); me.from_pydata(V, [], F)
    m = bpy.data.materials.new(f"{name}_puddle_{s['_name']}"); N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    fg = N.new("ShaderNodeGroup"); fg.node_tree = RG._field(); fg.name = "ROAD_FIELD"
    b.inputs["Specular IOR Level"].default_value = 0.5
    _finish(m, N, L, b, _mix(N, L, 0.25, fg.outputs["HazeCol"], "#5a6878"), s, rough=0.15)
    me.materials.append(m); o = bpy.data.objects.new(name + "_puddles", me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    return [o]


# ---------------------------------------------------------------- the demo (on pieces 1-10)
# The lane leaves the country road square on its WEST side ~15 m south of the stage (across the road from piece 10's
# field gate), runs west through the stage meadow, through the hedge on the far field edge and on between the fields of
# the west floor (the village = later: the user's call). Its LEFT side (south) has the verge, the ditch, the dry-stone
# wall with a field gate over a slab bridge; its RIGHT side (north) the verge and a post-and-rail fence with a garden gap.
LANE = [(-0.9, -15.0), (-6.0, -15.15), (-14.0, -15.6), (-22.0, -16.3), (-30.0, -16.6), (-38.0, -16.2), (-48.0, -15.1),
        (-60.0, -13.6), (-75.0, -12.6), (-95.0, -13.0), (-120.0, -15.2), (-150.0, -18.6), (-190.0, -21.0)]
NEAR = 26.0
GATE_V = 15.5         # m along the lane: the field gate + slab bridge on the ditch side
GAP_V = (21.0, 24.2)  # the garden gap in the fence (north side)
LANE_VIEW = (2.6, 0.2, 1.6, 30.0, 2.0, 0.8, 22)      # (v, u, h, aim v, aim u, aim h, lens): down the lane at eye height
STAGE_V = 9.5         # the people on the lane (lanestage: the stage lens's framing, looking back at the T)
PEOPLE_LANE = [(-0.6, 0.0), (0.7, 0.3)]                 # show_terrain's stage spots (x across the lens, y away from it)
VIEWS = None; VIEW_FOCUS = {}; PEOPLE_AT = {}


def _views(g, way):
    import bounds as BD
    v, u, h, av, au, ah, lens = LANE_VIEW
    x, y, _, _ = way.at(v, u); xa, ya, _, _ = way.at(av, au)
    cam = (x, y, FG.z_at(g, x, y) + h); aim = (xa, ya, FG.z_at(g, xa, ya) + ah)
    px, py, tx, ty = way.at(STAGE_V)      # lanestage: the lens 4.6 m west of the people, looking east (back at the T)
    fx, fy = -tx, -ty; rx, ry = fy, -fx      # facing (east) + the frame's right
    def P(a, b): return (px + rx * a + fx * b, py + ry * a + fy * b)
    cx, cy = P(0.35, -4.6); ax_, ay_ = P(0.05, 1.0); zc = FG.z_at(g, px, py)
    base = [v_ for v_ in (BD.VIEWS or []) if v_[0] not in ("lane", "lanestage")]
    views = base + [("lane", cam, aim, lens), ("lanestage", (cx, cy, zc + 1.15), (ax_, ay_, zc + 1.15), 30)]
    hv = lambda v: float(np.interp(v, way.S, [LANE_KINDS['cobble']['width'] / 2] * len(way.S)))
    dx_, dy_, _, _ = way.at(GATE_V - 5.5, hv(0) - 0.2); bx_, by_, _, _ = way.at(GATE_V + 1.0, hv(0) + DITCH['off'] + DITCH['half'])      # the ditch close: from the kerb, down into it, the bridge + gate behind
    views.append(("ditch", (dx_, dy_, FG.z_at(g, dx_, dy_) + 1.45), (bx_, by_, FG.z_at(g, bx_, by_) - 0.2), 24))
    people = {"lanestage": [P(a, b) for a, b in PEOPLE_LANE]}
    focus = dict(BD.VIEW_FOCUS, lane=way.at(10.0)[:2] + (0.0,), lanestage=(px, py, 0.0), ditch=(bx_, by_, 0.0))
    return views, focus, people


def build_demo(g, season):
    """this piece on piece 10's demo place: clear the band, the lane + setts + ditch, the wall + gate + fence (piece 10's
    build()), the slab bridge, the verge meadows, the views"""
    import bounds as BD
    global VIEWS, VIEW_FOCUS, PEOPLE_AT
    t = g["terrain"]; s = dict(seasons.SEASONS[season], _name=season)
    if g.data.attributes.get("ln_z0") is None:      # for rebuild(): the ground + the json before this piece
        z = np.empty(len(g.data.vertices) * 3); g.data.vertices.foreach_get("co", z)
        g.data.attributes.new("ln_z0", "FLOAT", "POINT").data.foreach_set("value", z.reshape(-1, 3)[:, 2].astype(np.float32))
        t["ln_roads0"], t["ln_bounds0"] = t.get("roads") or "[]", t.get("bounds") or "[]"
    way = Way(LANE); h0 = LANE_KINDS["cobble"]["width"] / 2
    gone = clear(way, -0.5, way.S[-1] + 1, left=h0 + DITCH["off"] + 2 * DITCH["half"] + 2.6, right=h0 + 1.6)
    VIEWS, VIEW_FOCUS, PEOPLE_AT = _views(g, way)
    lenses = [tuple(v[1][:2]) for v in VIEWS if v[0] in ("lane", "lanestage", "ditch")]
    made, info = lane(g, LANE, kind=globals().get("KIND", "cobble"), season=season, ditch_side=+1, lenses=lenses, near=NEAR, seed=11)
    H = info["H"]; VIEWS, VIEW_FOCUS, PEOPLE_AT = _views(g, way)      # heights again on the levelled bed
    # piece 10: the wall (ditch side) with the field gate's gap, the fence + its garden gap (other side)
    wall_off = lambda v: float(np.interp(v, way.S, H)) + DITCH["off"] + 2 * DITCH["half"] + 0.95
    a = way.at(3.5, wall_off(3.5))[:2]; b = way.at(46.0, wall_off(46.0))[:2]; ln = math.hypot(b[0] - a[0], b[1] - a[1])
    gx, gy, tx, ty = way.at(GATE_V, wall_off(GATE_V)); gap = ((gx - a[0]) * (b[0] - a[0]) + (gy - a[1]) * (b[1] - a[1])) / ln ** 2
    E = [dict(a=list(a), b=list(b), kind="wall", gap=gap, stile=None, len=ln)]
    fo = lambda v: -(float(np.interp(v, way.S, H)) + 1.7)
    runs = [[way.at(v, fo(v))[:2] for v in np.arange(v0, v1, 1.0)] for v0, v1 in ((3.0, GAP_V[0]), (GAP_V[1], 44.0))]
    dx, dy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    bt0 = t.get("bounds") or "[]"; c0 = set(bpy.data.collections.keys())
    bd = BD.build(g, season, lenses=lenses, edge_list=E, fence_runs=runs, gates=[(gx, gy, dx, dy, False)], pole_spots=(), view_lenses=[tuple(v[1]) for v in VIEWS if v[0] in ("lane", "lanestage", "ditch")], hedge_trees=False, seed=31)
    t["bounds"] = json.dumps(json.loads(bt0) + [dict(q, lane11=1) for q in json.loads(t["bounds"])])
    made += _tag(bd); t["ln_colls"] = json.dumps(sorted(set(bpy.data.collections.keys()) - c0) + [c.name for c in bpy.data.collections if c.name.startswith("tg_lane11")])
    # the slab bridge over the ditch at the gate: 4 slabs of the approved rocks.py stone (bounds._stone), resting on the rims
    if info.get("ditch") is not None:
        CX, CY, CS_, rim, _tk = info["ditch"]; i = int(np.argmin(np.abs(CS_ - GATE_V))); yaw = math.atan2(way.TY[np.searchsorted(way.S, GATE_V)], way.TX[np.searchsorted(way.S, GATE_V)])
        for k in (-1, 1):
            vv = GATE_V + k * 0.76; x, y, tx_, ty_ = way.at(vv, float(np.interp(vv, way.S, H)) + DITCH["off"] + DITCH["half"])
            made += _tag(slab(f"{TAG}_slab{k}", (x, y, float(rim[i])), math.atan2(ty_, tx_), seed=7 + k))
    # the verge meadows in front of the two lenses (piece 5), after the ditch is carved
    for vn, nm in (("lane", "tg_meadow_ln11"), ("lanestage", "tg_meadow_ln11s")):
        v_ = next(q for q in VIEWS if q[0] == vn); made += verges(g, season, v_[1][:2], v_[2][:2], nm, way, H, info.get("ditch"))
    print("LANE11", season, "setts", info.get("setts"), "cleared", gone)
    return made


def demo(season="summer"):
    """for show_terrain.py: piece 10's demo place (bounds.demo) + the village lane"""
    import importlib, bounds as BD; importlib.reload(BD)
    objs = BD.demo(season); g = objs[0]
    return objs + build_demo(g, season)


def rebuild(season=None, kind=None):
    """iteration helper: drop this piece's objects / materials, put the ground + the json back, build again (what clear()
    took off the band stays off)"""
    global KIND
    if kind: KIND = kind
    sc = bpy.context.scene; g = sc.objects["tg_field"]; t = g["terrain"]
    for o in [o for o in bpy.data.objects if o.get(TAG) or o.name.startswith(("tg_lane11", "ln11p_", "tg_meadow_ln11"))]: bpy.data.objects.remove(o, do_unlink=True)
    for cn in json.loads(t.get("ln_colls") or "[]"):      # this piece's prototype collections (setts + its bounds.build call's)
        c = bpy.data.collections.get(cn)
        if c:
            for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)
    z0 = np.empty(len(g.data.vertices), np.float32); g.data.attributes["ln_z0"].data.foreach_get("value", z0)
    co = np.empty(len(g.data.vertices) * 3); g.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co[:, 2] = z0; g.data.vertices.foreach_set("co", co.ravel()); g.data.update()
    t["roads"], t["bounds"] = t["ln_roads0"], t["ln_bounds0"]
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for m in [m for m in bpy.data.materials if m.name.startswith("tg_lane11") and m.users == 0]: bpy.data.materials.remove(m)
    return build_demo(g, season or t["season"])

"""OBJECT: HAYSTACK (French / Flemish farm, 1914-18): a field RICK beside the farm and STOOKS of sheaves in the
stubble. No ref video shows one: built from real-world knowledge in the house style (drawn tones, own-colour line).

WHAT REAL ONES ARE (the feature list this file builds):
  - RICK (2026-12-04 offs: v1's straight wall + eave + dome read as a domed hut from afar): ONE continuous hand-built
    stack, a little oval and lumpy, tucked in onto a LOW BASE of flat field stones, swelling to wide SHOULDERS ~1.3 m up
    (3.4 m across), then tapering in a long curve to a rounded peak ~3.7 m with the knot, the top leaning off centre,
    slumped low on one side. No eave: the thatched top starts along a ragged wandering line on the taper.
  - BODY STRAW: laid in rough layers (soft horizontal swells every ~30 cm), loose STRANDS sticking out everywhere,
    drooping (geometry, crossed strips, never a texture alone); greyer WEATHERED straw outside, a DARKER DAMP band at
    the foot (rain splash + ground wet climbs ~0.5 m).
  - TOP: thatch COMBED downhill (ridges in the shape + thousands of long strands lying flat on it, pointing down the
    slope), its lower edge ragged ends lying down the taper; loose hay SLIDING off the shoulders, golden (newer straw, dries in the sun), a twisted straw TOP KNOT.
  - ROPES: twisted straw ropes (two plies, 2 cm) from the knot band down over the top to the shoulder, 8 round, two rings
    round the top crossing them; each ends in a STONE weight hanging against the shoulder (wind can't lift the thatch).
  - WORN: a PULLED-OUT HOLLOW (a ragged scooped bite, sloping torn top) in the body on one side (hay taken for the horses from the face), its inside
    FRESH golden (the inside never saw rain), strands sticking out of the cut edge; LOOSE HAY on the ground round the
    foot, a heap under the hollow.
  - STOOK (field variant): 10 SHEAVES (stalk bundles ~1.1 m, tied with a twisted straw band at ~0.6 m, cut butts
    splayed on the ground, ears fanned at the top) leaned together in two rows of 5, tops meeting (an A in side view),
    on stubble.
  - TONES (lit / mid / shade): cap gold #e9c46c, sides weathered #bfae84, foot damp #4c3f2b, fresh inside #e2bd62,
    rope #b9a066, sheaf gold #e8c870. LINE: very dark straw brown, 12 mm round the rick, 4 mm round sheaves/stones,
    3 mm round ropes; strands none (like grass blades).
USE: haystack(kind="rick"|"stook", seed, at=(0,0,0), rot=0.0) -> [objects]."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
from cl_lib import hx4
import parts as P
import drawn as D; importlib.reload(D)
import rocks as RK; importlib.reload(RK)

# the rick's outline (radius, height): tucked in onto the stones, swelling out to wide SHOULDERS ~1.3 m up, then
# tapering in a long curve to a rounded peak (v1 = a straight wall + eave + dome read as a domed HUT from afar)
PROF = [(1.22, 0.04), (1.42, 0.3), (1.62, 0.75), (1.73, 1.25), (1.70, 1.62), (1.52, 2.1), (1.17, 2.6), (0.74, 3.05),
        (0.34, 3.4), (0.1, 3.6), (0.0, 3.64)]
ZA = 3.64                                   # apex
AH, HW, ZH0, ZH1, HD = -0.97, 0.33, 0.2, 1.38, 0.58     # the hollow: facing angle, half-width (rad), z range, depth
AS = AH + 2.6                               # the slumped side (a bulge low down, the stack settled that way)
LEAN = Vector((0.22, 0.1, 0.0))            # the top sits off centre (built by hand, settled)
NA, NZ = 140, 64
CAP = ("#c9b176", "#a08650", "#66502e")      # weathered greyer gold: v1 #e9c46c read candy yellow; SIDE = ("#bfae84", "#928260", "#57493a"); FRESH = ("#d4b468", "#ac8a44", "#6a5026")
LOOSE = ("#cdb070", "#9f8449", "#5f4b2c"); ROPE = ("#b9a066", "#8d7646", "#56452a"); SHEAF = ("#cfb57a", "#a78a52", "#6c5430")
GREY, DAMP, LINE, LINE_S = "#a49c88", "#4c3f2b", "#2f2615", "#3a2e18"
STRAWS = dict(      # root, tip (screen hex) of the drawn strands
    side=("#6c604a", "#d3c49c"), cap=("#9a8250", "#dccb98"), fresh=("#9a7430", "#f4d888"), ground=("#7a6844", "#dcc68e"),
    sheaf=("#8f6d30", "#f1d68a"))


def _wrap(a): return (a + math.pi) % math.tau - math.pi


def _hollow(a, z):
    """the pulled-out bite: a scooped, ragged hollow (sloping torn top, uneven sides, never a door-shaped panel)"""
    da = _wrap(a - AH)
    if abs(da) > HW * 1.3: return 0.0
    zt = ZH1 - 0.22 * (da / HW + 0.4) ** 2 + 0.12 * noise.noise(Vector((da * 6, 0.3, 1.1)))
    zb = ZH0 + 0.1 * noise.noise(Vector((da * 5, 2.1, 0.4)))
    if not zb < z < zt: return 0.0
    s = (z - zb) / (zt - zb)
    w = HW * (0.6 + 0.4 * math.sin(math.pi * min(1.0, s * 1.2))) + 0.05 * noise.noise(Vector((z * 5, 0.7, 3.3)))
    if abs(da) >= w: return 0.0
    return HD * (1 - (da / w) ** 2) ** 0.6 * math.sin(math.pi * s ** 0.75) ** 0.5 * (1 + 0.15 * noise.noise(Vector((da * 8, z * 8, 0.5))))


def _cr(pts, n):
    """catmull-rom through pts, n samples per span (the outline as one smooth curve)"""
    P_ = [Vector((r, z)) for r, z in pts]; E = [P_[0] * 2 - P_[1]] + P_ + [P_[-1] * 2 - P_[-2]]; out = []
    for i in range(1, len(E) - 2):
        p0, p1, p2, p3 = E[i - 1], E[i], E[i + 1], E[i + 2]
        for k in range(n):
            t = k / n; out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P_[-1]); return [(max(0.0, v.x), v.y) for v in out]


def _rows():
    """NZ (r, z) rows evenly spaced along the outline (more round the peak than a z grid would give)"""
    d = _cr(PROF, 40); L = [0.0]
    for a, b in zip(d, d[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, j = [], 0
    for i in range(NZ):
        t = L[-1] * i / (NZ - 1)
        while j < len(L) - 2 and L[j + 1] < t: j += 1
        f = (t - L[j]) / max(L[j + 1] - L[j], 1e-9); out.append((d[j][0] + (d[j + 1][0] - d[j][0]) * f, d[j][1] + (d[j + 1][1] - d[j][1]) * f))
    return out


def _zc(a):
    """where the thatched top starts: a ragged, wandering line round the upper taper"""
    c, s = math.cos(a), math.sin(a)
    return 2.0 + 0.28 * noise.noise(Vector((c * 2, s * 2, 0.5))) + 0.12 * math.sin(3 * a + 1)


def _surf(a, r, z):
    c, s = math.cos(a), math.sin(a); k = min(1.0, r / 0.5)
    r += 0.012 * math.sin(z * math.tau / 0.31 + 2.5 * noise.noise(Vector((c * 2, s * 2, z * 0.4)))) * (z < _zc(a))      # the laid layers
    r *= 1 + 0.06 * math.cos(2 * (a - 0.4))      # a little oval in plan, never a turned pot
    r += (0.16 * noise.noise(Vector((c * 1.1, s * 1.1, z * 0.5))) + 0.035 * noise.noise(Vector((c * 5, s * 5, z * 4)))) * k      # lumpy, hand-built
    r += 0.14 * math.exp(-_wrap(a - AS) ** 2 / 0.35) * math.exp(-((z - 0.75) / 0.55) ** 2)      # slumped low on one side
    if z > _zc(a) - 0.05: r += (0.022 * math.sin(a * 96 + 3 * noise.noise(Vector((c, s, z)))) + 0.02 * noise.noise(Vector((c * 2, s * 2, z * 1.5)))) * k      # combed thatch
    r -= _hollow(a, z)
    return Vector((r * c, r * s, z)) + LEAN * (z / ZA) ** 2


def _at(a, z, rows, out=0.0):
    """the surface point at angle a and height z (on the part of the outline below the peak), pushed `out` radially"""
    for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
        if z0 <= z <= z1:
            f = 0.0 if z1 == z0 else min(1.0, max(0.0, (z - z0) / (z1 - z0))); p = _surf(a, r0 + (r1 - r0) * f, z)
            return p + Vector((math.cos(a), math.sin(a), 0)) * out
    return _surf(a, 0.0, ZA)


def _grid(name, pos, nrow, mats, idx=None):
    bm = bmesh.new(); V = [[bm.verts.new(pos(j * math.tau / NA, i)) for j in range(NA)] for i in range(nrow)]
    for i in range(nrow - 1):
        for j in range(NA):
            f = bm.faces.new((V[i][j], V[i][(j + 1) % NA], V[i + 1][(j + 1) % NA], V[i + 1][j]))
            if idx: f.material_index = idx(j * math.tau / NA + math.pi / NA, i + 0.5)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, mats[0])
    for m in mats[1:]: me.materials.append(m)
    return o


def _faces(o):
    """(centre, normal, area, material index) of each face, world space"""
    mw = o.matrix_world; n3 = mw.to_3x3()
    return [(mw @ p.center, (n3 @ p.normal).normalized(), p.area, p.material_index) for p in o.data.polygons]


class Straws:
    """drawn strands: each a thin tapered stalk bent by its own weight, as TWO crossed strips (one strip goes to a hair
    edge-on), dark at the root, pale at the tip, each its own shade. add() -> one strand; mesh() -> one object."""
    def __init__(s, rnd): s.rnd, s.V, s.F, s.H, s.R = rnd, [], [], [], []

    def add(s, o, d, L, w=0.0042, droop=0.2, ear=False):
        d = Vector(d).normalized(); ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        w1 = d.cross(ref).normalized(); w2 = d.cross(w1).normalized(); v = s.rnd.uniform(0.82, 1.12); seg = 3
        pts = [Vector(o) + d * L * t - Vector((0, 0, droop * L * t * t)) for t in (0, 1 / 3, 2 / 3, 1)]
        for wv in (w1, w2):
            k = len(s.V)
            for i in range(seg):
                t = i / seg; ww = w * (1 - 0.6 * t) * (2.4 if ear and t > 0.5 else 1.0)
                s.V += [pts[i] - wv * ww, pts[i] + wv * ww]; s.H += [t, t]; s.R += [v, v]
            s.V.append(pts[-1]); s.H.append(1.0); s.R.append(v)
            for i in range(seg - 1): b = k + 2 * i; s.F.append((b, b + 1, b + 3, b + 2))
            b = k + 2 * (seg - 1); s.F.append((b, b + 1, b + 2))

    def mesh(s, name, kind):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F)
        for an, vals in (("h", s.H), ("v", s.R)): me.attributes.new(an, "FLOAT", "POINT").data.foreach_set("value", vals)
        m = bpy.data.materials.get(name) or _straw_mat(name, *STRAWS[kind]); o = P.obj(name, me, m); o.visible_shadow = False
        if P.INK and o.name in P.INK.objects: P.INK.objects.unlink(o)
        return o


def _straw_mat(name, root, tip):
    """parts.meadow's blade colouring: root -> tip by height, x a per-strand shade, own colours + the FLOOR switch"""
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    ha, va = N.new("ShaderNodeAttribute"), N.new("ShaderNodeAttribute"); ha.attribute_name, va.attribute_name = "h", "v"
    mx = N.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = hx4(root); mx.inputs[2].default_value = hx4(tip)
    hp = N.new("ShaderNodeMath"); hp.operation = "POWER"; hp.inputs[1].default_value = 0.6; L.new(ha.outputs["Fac"], hp.inputs[0]); L.new(hp.outputs[0], mx.inputs[0])
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(mx.outputs[0], sc.inputs[0]); L.new(va.outputs["Fac"], sc.inputs["Scale"])
    d, e, f, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    f.name = "FLOOR"; f.inputs[0].default_value = 1.0
    L.new(sc.outputs[0], d.inputs["Color"]); L.new(sc.outputs[0], e.inputs["Color"]); L.new(d.outputs[0], f.inputs[1]); L.new(e.outputs[0], f.inputs[2]); L.new(f.outputs[0], out.inputs["Surface"])
    return m


def _rope(name, path, m, cyclic=False, r=0.0085, pitch=0.09):
    """a twisted straw rope: two plies wound round the path (one tube each)"""
    pts = []
    for i in range(len(path) - 1):
        a, b = Vector(path[i]), Vector(path[i + 1]); n = max(1, int((b - a).length / 0.02))
        pts += [a.lerp(b, k / n) for k in range(n)]
    if not cyclic: pts.append(Vector(path[-1]))
    out, s = [], 0.0
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = True; cu.resolution_u = 3
    for ply in (0, math.pi):
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic; s = 0.0
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if i: s += (p - pts[i - 1]).length
            u = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))).normalized(); w = t.cross(u)
            ph = s / pitch * math.tau + ply; q = p + (u * math.cos(ph) + w * math.sin(ph)) * r * 0.9
            sp.points[i].co = (q.x, q.y, q.z, 1.0)
    return P.obj(name, cu, m)


def _break_bands(m, amt=0.45):
    """the N.L tone borders wander with overlapping strand patches (vertical streaks + tilted tufts): the body's bulges
    drew wide horizontal stripes"""
    N, L = m.node_tree.nodes, m.node_tree.links
    f = next(n for n in N if n.type == "MAP_RANGE" and abs(n.inputs["From Min"].default_value + 0.5) < 1e-6 and n.inputs["Value"].is_linked)
    nl = f.inputs["Value"].links[0].from_socket; tc = N.new("ShaderNodeTexCoord"); acc = nl
    for sc_, rot, w in (((7.0, 7.0, 1.1), (0, 0, 0), 1.0), ((5.0, 5.0, 2.0), (0.5, 0.3, 0.8), 0.7), ((14.0, 14.0, 3.0), (0, -0.6, 0), 0.4)):  # lint:ok
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = sc_; mp.inputs["Rotation"].default_value = rot
        L.new(tc.outputs["Object"], mp.inputs["Vector"]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 6.0
        L.new(mp.outputs[0], nz.inputs["Vector"])
        a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; L.new(nz.outputs["Fac"], a.inputs[0])
        a.inputs[1].default_value = amt * w; a.inputs[2].default_value = -0.5 * amt * w
        s = N.new("ShaderNodeMath"); s.operation = "ADD"; L.new(acc, s.inputs[0]); L.new(a.outputs[0], s.inputs[1]); acc = s.outputs[0]
    L.new(acc, f.inputs["Value"])
    return m


def mats():
    return dict(
        side=_break_bands(D.mat("haystack_side", SIDE, tex="strawHD", metres=0.35, amt=0.45, along="Z", grain=[("thatchHD", 1.1, 0.32), ("plasterHD", 1.2, 0.12)], layers=[("#a89a74", 3.0, 0.4, 0.12)], soft=0.32, sat=0.95, ao=0.55, ao_col="#3e3018", ao_dist=0.12,      # strands hang down, strong enough to break the wide tone bands
                   spots=(GREY, 2.2, 0.28), dirt=(DAMP, 0.0, 0.55, 0.85))),
        fresh=D.mat("haystack_fresh", FRESH, tex="strawHD", metres=0.3, amt=0.34, soft=0.1, sat=0.95, ao=0.7),
        cap=_break_bands(D.mat("haystack_cap", CAP, tex="thatchHD", metres=0.5, amt=0.16, along="Z", grain=[("strawHD", 0.25, 0.22)], soft=0.32, sat=0.95,
                  ao=0.6, ao_col="#3e3018", ao_dist=0.15, spots=("#b2a47e", 2.0, 0.25), layers=[("#a89c7c", 1.8, 0.5, 0.25)],      # sun-bleached grey outside
                  dirt=(DAMP, -0.2, 0.25, 0.7))),      # damp dark where the cap meets the stack
        loose=D.mat("haystack_loose", LOOSE, tex="strawHD", metres=0.3, amt=0.32, soft=0.1, sat=0.95, ao=0.5, dirt=(DAMP, 0.0, 0.12, 0.6)),
        rope=D.mat("haystack_rope", ROPE, tex="strawHD", metres=0.12, amt=0.2, soft=0.1, sat=1.0),
        sheaf=D.mat("haystack_sheaf", SHEAF, tex="strawHD", metres=0.1, amt=0.4, along="Z", grain=[("strawHD", 0.3, 0.16)], soft=0.28, sat=0.95, ao=0.5, layers=[("#b3a47a", 1.8, 0.45, 0.25)],
                    dirt=(DAMP, 0.0, 0.14, 0.6)))


def _apron(name, m):
    """loose hay round the foot: a thin patchy layer, a heap under the hollow; zero-height patches sink under the ground"""
    hc = Vector((math.cos(AH), math.sin(AH), 0)) * 2.05
    def h(p):
        heap = 0.2 * max(0.0, 1 - ((p - hc).length / 0.95) ** 2)
        thin = max(0.0, 0.045 * (noise.noise(p * 1.4) + 0.25)) * max(0.0, 1 - (p.length - 1.35) / 1.4)
        return heap + thin + 0.03 * heap * noise.noise(p * 6)
    bm = bmesh.new(); NR = 22; rows = []
    for i in range(NR + 1):
        r = 1.28 + 1.6 * i / NR; rows.append([])
        for j in range(NA):
            a = j * math.tau / NA; p = Vector((r * math.cos(a), r * math.sin(a), 0)); hh = h(p)
            rows[-1].append(bm.verts.new((p.x, p.y, hh if hh > 0.004 else -0.02)))
    for i in range(NR):
        for j in range(NA): bm.faces.new((rows[i][j], rows[i][(j + 1) % NA], rows[i + 1][(j + 1) % NA], rows[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return P.obj(name, me, m), h, hc


def rick(name, seed=0):
    rnd = random.Random(seed); M = mats(); out = []
    rows = _rows()
    def idx(a, i):
        r, z = rows[min(int(i), NZ - 1)]
        return 2 if z > _zc(a) else int(_hollow(a, z) > 0.05)
    body = _grid(name + "_body", lambda a, i: _surf(a, *rows[i]), NZ, [M["side"], M["fresh"], M["cap"]], idx=idx)
    tip = LEAN
    knot = P.lathe(name + "_knot", [(0, ZA + 0.3), (0.05, ZA + 0.26), (0.08, ZA + 0.14), (0.11, ZA + 0.04), (0.2, ZA - 0.06), (0, ZA - 0.12)], (tip.x, tip.y, 0), M["cap"], seg=20)
    apron, hgt, hc = _apron(name + "_loose", M["loose"])
    out += [body, knot, apron]
    for k in range(24):          # the base: flat field stones under the foot, half hidden
        a = k * math.tau / 24 + rnd.uniform(-0.08, 0.08); r = 1.2 + rnd.uniform(-0.04, 0.05)
        out += RK.rock(rnd.uniform(0.26, 0.36), seed * 100 + k, kind="round", at=(r * math.cos(a), r * math.sin(a), 0.0), grass=False, name=f"{name}_base{k}")
    # ropes: 8 meridians from the knot down over the thatch and the taper to the shoulder, each ending in a stone
    # weight hanging against the shoulder; 2 rings round the top
    for k in range(8):
        a = AH + math.pi / 8 + k * math.tau / 8; c, s = math.cos(a), math.sin(a)
        path = [tip + Vector((0.15 * c, 0.15 * s, ZA - 0.02))]      # from the knot band: 8 ropes meeting in one point drew a black wedge
        z = ZA - 0.08
        while z > 1.5: path.append(_at(a, z, rows, 0.04)); z -= 0.06
        st = RK.rock(rnd.uniform(0.19, 0.24), seed * 100 + 50 + k, kind="round", at=(0, 0, 0), grass=False, name=f"{name}_weight{k}")
        z_s = 1.08 + rnd.uniform(-0.06, 0.06); hang = _at(a, z_s + 0.1, rows, 0.15)
        for o in st: o.location = (hang.x, hang.y, z_s)
        bpy.context.view_layer.update(); top = max((st[0].matrix_world @ Vector(v)).z for v in st[0].bound_box)
        path.append(Vector((hang.x, hang.y, top + 0.03)))
        out.append(_rope(f"{name}_rope{k}", path, M["rope"])); out += st
    for zr in (2.55, 3.1):
        loop = [_at(j * math.tau / 96, zr, rows, 0.045) for j in range(96)]
        out.append(_rope(f"{name}_ring{int(zr * 100)}", loop, M["rope"], cyclic=True))
    out.append(_rope(name + "_knotband", [tip + Vector((0.15 * math.cos(j * math.tau / 24), 0.15 * math.sin(j * math.tau / 24), ZA - 0.02)) for j in range(24)], M["rope"], cyclic=True))
    bpy.context.view_layer.update()
    # strands: sides (weathered, drooping), hollow (fresh, out of the cut), thatch (combed down + a ragged edge),
    # hay sliding off the shoulders, ground (lying)
    SB, SF, SC, SG = (Straws(random.Random(seed + i)) for i in range(4))
    fb = _faces(body); sides = [f for f in fb if f[3] < 2]; wts = [f[2] * (6.0 if f[3] else 1.0) for f in sides]
    for c_, n, _, mi in rnd.choices(sides, wts, k=3400):
        jit = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 0.5))) * 0.35
        if mi: SF.add(c_ + n * 0.005, n * 0.9 + jit, rnd.uniform(0.08, 0.32), droop=0.35)
        else: SB.add(c_ - n * 0.01, n * 0.55 + Vector((0, 0, -0.45)) + jit, rnd.uniform(0.07, 0.28), droop=0.3)
    dome = [f for f in fb if f[3] == 2 and f[1].z > 0.05]
    for c_, n, _, _ in rnd.choices(dome, [f[2] for f in dome], k=7000):      # long, lying flat: short strands sticking out read as a pegboard of dashes
        down = (Vector((0, 0, -1)) - n * n.z).normalized(); side = n.cross(down)
        SC.add(c_ + n * 0.035, down + n * 0.02 + side * rnd.gauss(0, 0.1), rnd.uniform(0.35, 0.8), w=0.004, droop=0.0)      # 3.5 cm out: the combed ridges (+-4 cm) swallowed them into dots
    for j in range(500):         # the thatch's lower edge: ragged ends lying down the taper (no eave: never a roof line)
        a = rnd.uniform(0, math.tau); p = _at(a, _zc(a) + rnd.uniform(-0.05, 0.1), rows, 0.01)
        q = _at(a, _zc(a) - 0.3, rows, 0.01)
        SC.add(p, (q - p).normalized() + Vector((rnd.gauss(0, 0.15), rnd.gauss(0, 0.15), 0)), rnd.uniform(0.15, 0.4), droop=0.08)
    slid = [f for f in sides if 1.0 < f[0].z < 2.1 and f[1].z > -0.2]
    for c_, n, _, _ in rnd.choices(slid, [f[2] for f in slid], k=900):      # loose hay sliding off the shoulders
        down = (Vector((0, 0, -1)) - n * n.z).normalized()
        SB.add(c_ + n * 0.015, down + n * 0.35 + Vector((rnd.gauss(0, 0.25), rnd.gauss(0, 0.25), 0)), rnd.uniform(0.2, 0.5), droop=0.25)
    for j in range(260):         # the top knot: straw ends up and out
        a = rnd.uniform(0, math.tau); z = ZA + rnd.uniform(0.0, 0.25); rr = 0.1 * (1 - (z - ZA) / 0.3)
        SC.add(tip + Vector((rr * math.cos(a), rr * math.sin(a), z)), (math.cos(a) * 0.6, math.sin(a) * 0.6, 1), rnd.uniform(0.1, 0.25), droop=0.25)
    for j in range(2600):        # lying on the ground: thick near the foot, a heap under the hollow
        if rnd.random() < 0.4: p = hc + Vector((rnd.gauss(0, 0.5), rnd.gauss(0, 0.5), 0))
        else: a = rnd.uniform(0, math.tau); r = 1.35 + abs(rnd.gauss(0, 0.55)); p = Vector((r * math.cos(a), r * math.sin(a), 0))
        if p.length < 1.38: continue
        p.z = max(0.0, hgt(p)) + rnd.uniform(0.0, 0.025); a2 = rnd.uniform(0, math.tau)
        SG.add(p, (math.cos(a2), math.sin(a2), rnd.uniform(-0.05, 0.25)), rnd.uniform(0.12, 0.35), droop=0.05)
    out += [SB.mesh(name + "_straw_side", "side"), SF.mesh(name + "_straw_fresh", "fresh"), SC.mesh(name + "_straw_cap", "cap"), SG.mesh(name + "_straw_ground", "ground")]
    out += P.shell([body], LINE, thick=0.012)      # the knot unlined: its shell drew a black flap at the peak; its strands draw it
    out += P.shell([o for o in out if "_rope" in o.name or "_ring" in o.name or "_knotband" in o.name], LINE_S, thick=0.003)
    return out


SHEAF_PROF = [(0, -0.02), (0.1, -0.02), (0.105, 0.04), (0.088, 0.3), (0.066, 0.52), (0.055, 0.6), (0.07, 0.68), (0.098, 0.8), (0.105, 0.86), (0.07, 0.9), (0, 0.91)]


def stook(name, seed=0):
    """10 sheaves, two rows of 5 leaned together (tops meet over the middle line along y), on the stubble"""
    rnd = random.Random(seed); M = mats(); out, ST = [], Straws(random.Random(seed + 9)); bodies, bands = [], []
    for row in (-1, 1):
        for k in range(5):
            y = (k - 2) * 0.24 + rnd.uniform(-0.03, 0.03); lean = math.radians(rnd.uniform(15, 20)); spin = rnd.uniform(0, math.tau)
            mw = Matrix.Translation((row * 0.3 + rnd.uniform(-0.03, 0.03), y, 0)) @ Matrix.Rotation(-row * lean, 4, "Y") @ Matrix.Rotation(math.radians(rnd.uniform(-5, 5)), 4, "X") @ Matrix.Rotation(spin, 4, "Z")
            b = P.lathe(f"{name}_sheaf{row}{k}", SHEAF_PROF, (0, 0, 0), M["sheaf"], seg=18); b.matrix_world = mw; bodies.append(b)
            n3 = mw.to_3x3()
            for j in range(280):        # stalks along the bundle (up the sides), butts splayed at the foot
                a = rnd.uniform(0, math.tau); z = rnd.uniform(0.0, 0.82); r = next(p[0] for p in reversed(SHEAF_PROF) if p[1] <= z) * 0.98
                o = Vector((r * math.cos(a), r * math.sin(a), z)); ST.add(mw @ o, n3 @ Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, 1)), rnd.uniform(0.1, 0.3), w=0.003, droop=0.0)
            for j in range(40):
                a = rnd.uniform(0, math.tau); ST.add(mw @ Vector((0.09 * math.cos(a), 0.09 * math.sin(a), 0.05)), n3 @ Vector((math.cos(a), math.sin(a), -0.6)), rnd.uniform(0.04, 0.09), w=0.0035, droop=0.0)
            for j in range(170):        # the ears fanned out of the top, wider than the bundle, nodding over
                a = rnd.uniform(0, math.tau); rr = rnd.uniform(0.0, 0.095); z = 0.86 - rr * 0.6
                ST.add(mw @ Vector((rr * math.cos(a), rr * math.sin(a), z)), n3 @ Vector((math.cos(a) * (0.15 + rr * 7), math.sin(a) * (0.15 + rr * 7), 1)), rnd.uniform(0.16, 0.3), w=0.0035, droop=0.45, ear=True)
            bands.append(_rope(f"{name}_band{row}{k}", [mw @ Vector((0.06 * math.cos(j * math.tau / 16), 0.06 * math.sin(j * math.tau / 16), 0.6)) for j in range(16)], M["rope"], cyclic=True, r=0.008, pitch=0.05))
    out += bodies + bands + [ST.mesh(name + "_straw", "sheaf")]
    out += P.shell(bodies, LINE, thick=0.004) + P.shell(bands, LINE_S, thick=0.002)
    return out


def haystack(kind="rick", seed=0, at=(0, 0, 0), rot=0.0, name=None):
    """kind "rick" (thatched beehive rick on stones, ropes + weights, pulled hollow, loose hay) or "stook" (10 sheaves).
    origin = the ground at its centre; the rick's hollow faces -y +x (angle AH) before `rot`. -> [objects], root last"""
    name = name or f"haystack_{kind}{seed}"
    objs = rick(name, seed) if kind == "rick" else stook(name, seed)
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root)
    for o in objs:
        if o.parent is None: mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    root.location = at; root.rotation_euler = (0, 0, rot)
    return objs + [root]


STOOKS = [((3.4, -2.7), 0.3), ((5.6, -0.9), -0.2), ((3.3, 1.4), 1.1)]
_d = Vector((math.cos(AH), math.sin(AH), 0)); _t = Vector((-_d.y, _d.x, 0)); _a = AH + math.pi / 8 - math.tau / 8
_w = Vector((math.cos(_a), math.sin(_a), 0))
VIEWS = [  # (name, camera, aim, lens)   sun from -x -y: cameras on the lit side
    ("close", tuple(_w * 4.3 + Vector((-0.35, 0, 1.9))), tuple(_w * 1.7 + Vector((0, 0, 1.55))), 30),     # shoulder, rope, weight stone, straw
    ("in_use", (-2.6, -10.8, 1.65), (1.8, -0.4, 1.45), 24),                                                 # the rick + 3 stooks in the stubble, a man's eye
    ("worn", tuple(_d * 4.4 + _t * 0.9 + Vector((0, 0, 1.45))), tuple(_d * 1.25 + Vector((0, 0, 0.62))), 26),   # the pulled hollow + loose hay
    ("stook", (2.65, -4.45, 1.2), (3.4, -2.7, 0.62), 30)]                                                   # one stook close
OWN_GROUND = False


def demo():
    """for show.py: the rick at the origin, 3 stooks in the stubble beside it"""
    out = haystack("rick", 1, name="haystack_rick")
    for i, ((x, y), r) in enumerate(STOOKS): out += haystack("stook", 10 + i, at=(x, y, 0), rot=r, name=f"haystack_stook{i}")
    rnd = random.Random(4); pts = []
    for gx in range(-50, 50):
        for gy in range(-60, 40):
            x, y = gx * 0.22 + rnd.uniform(-0.08, 0.08), gy * 0.22 + rnd.uniform(-0.08, 0.08)
            if math.hypot(x, y) < 2.9 or any(math.hypot(x - sx, y - sy) < 0.55 for (sx, sy), _ in STOOKS): continue
            pts.append((x, y, rnd.uniform(0.6, 1.0)))
    out.append(P.meadow(pts, "gold", tall=(0.05, 0.13), per=(7, 11), sway=0, name="haystack_stubble"))
    return out

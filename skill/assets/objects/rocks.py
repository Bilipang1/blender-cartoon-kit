"""OBJECT: ROCKS (a kit for the WW1 countryside: Somme / Flanders fields, field edges, shell-turned ground).
Ref: Samurai "Flying Thunder" camp (rocks/ref/thunder_*.png): the fire-ring stones are separate chunky lumps, a lit top,
a dark under-side, no fine grain; BREAKDOWN 5: stone = separate blocks with rough faces and dark gaps.

WHAT REAL ONES ARE (the feature list this file builds):
  - KINDS: field BOULDERS 0.4-1.2 m (ploughed out and left at field edges), MID rocks 0.15-0.4 m, a SCATTER of small
    stones 3-15 cm (the chalk country's flints turn up in every furrow)
  - SHAPE: wider than tall (they lie on their flat side), FACETED broken faces (flint and chalk break in flat shell-like
    planes, never a ball); ~1 in 3 WEATHERED: the same chunk with its edges worn round
  - STONE: two families mixed, flinty grey and chalky grey-buff; 3 flat tones per face toward the sun (each facet its
    own tone = the broken look), asphaltHD as raw paint for cracks, pits and grain (rockHD = a cobble print)
  - MOSS + LICHEN: small dark-to-mid green specks with broken edges in the crevices, on the top and the shade side
    (where damp stays), more on boulders; never big blotches (the rock stays the hero)
  - DIRT: darker earth on the bottom of each rock where it sits IN the ground (sunk 10-20 % of its height: never resting
    on top, never floating)
  - GRASS: tufts packed round the foot of every boulder (the plough and the sheep never reach them), drawn grass
    (parts.meadow)
  - LINE: a dark own-colour shell on boulders and mid rocks (~5 mm / 3 mm); small stones none (rings read as holes)
DRAWN LOOK: drawn.mat (3 tones on N.L, own colours, AgX pre-compensated), moss masked to the top faces here.
USE: rock(size, seed, kind) -> [objects] (kind "broken" / "round" / None = random); scatter(area, n, seed) -> [objects]."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
from cl_lib import hx4

TONES = dict(      # (lit, mid, shade)
    flint=("#9c998f", "#76736b", "#43413c"),
    chalk=("#ada282", "#877d60", "#4e4737"))      # duller: v1 #c2b696 read as clean plaster
LINE = "#2c2924"
DIRT, MOSS, MOSS_DK = "#3a2e21", "#4c5c27", "#2a3618"      # moss/lichen dark-to-mid green (v1 #6c7638 read as paint, v2 big pale blotches)
CLASS = (("boulder", 0.4, 0.26, 0.42), ("mid", 0.15, 0.11, 0.36), ("stone", 0.0, 0.035, 0.0))      # name, min size, dirt band (m), moss cover


def _klass(size): return next(c for c in CLASS if size >= c[1])


def _mat(klass, fam):
    name = f"rocks_{klass[0]}_{fam}"
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = D.mat(name, TONES[fam], tex="asphaltHD", metres=0.45, amt=0.28, grain=[("asphaltHD", 0.12, 0.14)], soft=0.1, split=(0.3, 0.6),
              dirt=(DIRT, 0.0, klass[2], 0.95),
              layers=[("#857e6c", 2.2, 0.45, 0.2), ("#6a6252", 7.0, 0.15, 0.1)], ao=0.75, ao_col="#2a241c", ao_dist=0.05, sat=0.9)      # pitted, stained, grime in cracks
    if klass[3]: _moss(m, klass[3])
    return m


def _moss(m, cover):
    """small dark-to-mid green moss + lichen: fine broken specks (two noise scales), only in the crevices (AO), on the
    up-facing faces and on the shade side; the rock stays the hero (v1: big pale blotches on the lit top)"""
    N, L = m.node_tree.nodes, m.node_tree.links
    hs = next(n for n in N if n.type == "HUE_SAT"); src = hs.inputs["Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord"); geo = N.new("ShaderNodeNewGeometry")
    def nz(scale, lo, hi, vec=None):
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 8.0; t.inputs["Roughness"].default_value = 0.7
        L.new(vec or tc.outputs["Object"], t.inputs["Vector"]); r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi
        L.new(t.outputs["Fac"], r.inputs["Value"]); return r.outputs["Result"]
    def op(o, a, b):
        x = N.new("ShaderNodeMath"); x.operation = o
        for i, v in enumerate((a, b)):
            if isinstance(v, float): x.inputs[i].default_value = v
            else: L.new(v, x.inputs[i])
        return x.outputs[0]
    sz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sz.inputs[0])
    top = N.new("ShaderNodeMapRange"); top.inputs["From Min"].default_value = 0.5; top.inputs["From Max"].default_value = 0.8; L.new(sz.outputs["Z"], top.inputs["Value"])
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"; L.new(geo.outputs["Normal"], dv.inputs[0]); dv.inputs[1].default_value = Vector(D.TO_LIGHT).normalized()
    shade = N.new("ShaderNodeMapRange"); shade.inputs["From Min"].default_value = 0.0; shade.inputs["From Max"].default_value = -0.35; L.new(dv.outputs["Value"], shade.inputs["Value"])
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.06; ao.samples = 8
    crev = N.new("ShaderNodeMapRange"); crev.inputs["From Min"].default_value = 0.85; crev.inputs["From Max"].default_value = 0.55; L.new(ao.outputs["AO"], crev.inputs["Value"])
    where = op("MAXIMUM", op("MAXIMUM", op("MULTIPLY", top.outputs["Result"], 0.75), shade.outputs["Result"]), crev.outputs["Result"])
    lo = 0.64 - cover * 0.25      # specks: a fine noise, broken again by a finer one (ragged edges), never a big blob
    specks = op("MULTIPLY", nz(26.0, lo, lo + 0.04), nz(90.0, 0.42, 0.5))
    fac = op("MINIMUM", op("MULTIPLY", specks, where), 1.0)
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; L.new(nz(14.0, 0.35, 0.65), tint.inputs[0])
    tint.inputs[6].default_value = hx4(MOSS_DK); tint.inputs[7].default_value = hx4(MOSS)
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(fac, mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(tint.outputs[2], mx.inputs[7])
    L.new(mx.outputs[2], hs.inputs["Color"])
    return m


def rock(size, seed=0, kind=None, at=(0.0, 0.0, 0.0), grass=None, name="rock"):
    """one rock `size` m across (its longest side), origin at the ground where it sits, sunk 10-20 %. kind "broken"
    (faceted) / "round" (weathered) / None (1 in 3 round). grass None = tufts round it if it is a boulder.
    -> [rock, line?, grass?]"""
    rnd = random.Random(seed); kl = _klass(size); kind = kind or ("round" if rnd.random() < 0.33 else "broken")
    bm = bmesh.new(); sy, sz_ = rnd.uniform(0.65, 0.9), rnd.uniform(0.5, 0.72) * (1.15 if kl[0] == "stone" else 1.0)
    pts = []
    for _ in range(rnd.randint(18, 28) + (16 if kl[0] == "boulder" else 0)):      # boulders: more, smaller break planes (one big flat top read pale)          # points on a squashed ellipsoid, radius jittered: the hull's faces = break planes
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized() * rnd.uniform(0.72, 1.0)
        pts.append(bm.verts.new((d.x * 0.5, d.y * 0.5 * sy, d.z * 0.5 * sz_)))
    pts.append(bm.verts.new((0, 0, -0.5 * sz_))); pts.append(bm.verts.new((rnd.uniform(-0.1, 0.1), 0, -0.48 * sz_)))      # a flat-ish bottom to lie on
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    if kind == "round":
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=14, offset_type="PERCENT", segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ext = max(max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(2))
    for v in bm.verts: v.co *= size / ext
    z0, z1 = min(v.co.z for v in bm.verts), max(v.co.z for v in bm.verts); sink = rnd.uniform(0.1, 0.2) * (z1 - z0)
    for v in bm.verts: v.co.z += -z0 - sink
    for f in bm.faces: f.smooth = kind == "round"
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, _mat(kl, rnd.choice(("flint", "chalk"))))
    o.location = at; o.rotation_euler = (rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), rnd.uniform(0, 6.28))
    out = [o]
    if kl[0] != "stone": out += P.shell([o], LINE, thick=0.005 if kl[0] == "boulder" else 0.003)
    if grass if grass is not None else kl[0] == "boulder": out.append(P.meadow(_tufts([(Vector(at), size)], random.Random(seed + 1)), "green", sway=0, name=name + "_grass"))
    return out


def _tufts(rocks, rnd):
    """grass clump centres packed round each rock's foot (just outside it, the clumps lean out over the edge)"""
    pts = []
    for c, s in rocks:
        r = s * 0.42; k = max(6, int(s * 22))
        for i in range(k):
            a = 2 * math.pi * i / k + rnd.uniform(-0.2, 0.2); rr = r * rnd.uniform(0.95, 1.25)
            pts.append((c.x + rr * math.cos(a), c.y + rr * math.sin(a), rnd.uniform(0.5, 0.9) * min(1.0, s + 0.3)))
    return pts


def scatter(area, n, seed=0, grass=True, name="rocks"):
    """n rocks in area (x0, y0, x1, y1) on the ground: ~1 in 10 a boulder, 3 in 10 mid, the rest small stones, the small
    ones mostly gathered near the bigger (as the plough leaves them), none overlapping; grass tufts round the boulders.
    -> [objects]"""
    rnd = random.Random(seed); x0, y0, x1, y1 = area; placed, out = [], []
    for i in range(n):
        u = rnd.random(); size = rnd.uniform(0.45, 1.15) if u < 0.1 else rnd.uniform(0.15, 0.38) if u < 0.4 else rnd.uniform(0.03, 0.13)
        for _ in range(40):
            if size < 0.15 and placed and rnd.random() < 0.6:
                c, s = rnd.choice(placed); a = rnd.uniform(0, 6.28); d = s * 0.5 + rnd.uniform(0.05, 0.6)
                p = Vector((c.x + d * math.cos(a), c.y + d * math.sin(a), 0))
            else: p = Vector((rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0))
            if x0 <= p.x <= x1 and y0 <= p.y <= y1 and all((p - c).length > (s + size) * 0.55 for c, s in placed): break
        else: continue
        placed.append((p, size)); out += rock(size, seed * 1000 + i, at=tuple(p), grass=False, name=f"{name}_{i}")
    big = [(c, s) for c, s in placed if s >= 0.4]
    if grass and big: out.append(P.meadow(_tufts(big, rnd), "green", sway=0, name=name + "_grass"))
    return out


VIEWS = [  # (name, camera, aim, lens)   sun from -x -y: the cameras stand on the lit side
    ("close", (-1.35, -1.9, 0.95), (0.0, 0.0, 0.22), 35),            # one boulder: break faces, moss on top, dirt at the foot, tufts
    ("in_use", (-0.9, -1.9, 1.45), (0.6, 2.4, 0.1), 26),              # a scattered group in a grass field, a man's eye
    ("small", (2.15, -3.35, 0.32), (2.6, -2.3, 0.0), 28)]            # small stones and mid rocks at the lens
OWN_GROUND = False      # show.py's dirt plane = the earth they sit in


def demo():
    """for show.py: one big boulder at the origin, a scattered field group behind, a bare patch of small stones at the lens"""
    out = rock(0.95, seed=3, kind="broken", grass=True, name="rocks_hero")
    out += scatter((-3.0, 0.8, 4.0, 4.6), 70, seed=2, name="rocks_field")
    out += scatter((1.7, -2.9, 3.6, -1.6), 26, seed=7, grass=False, name="rocks_patch")
    rnd = random.Random(5); keep = [o for o in out if o.type == "MESH" and o.name.startswith("rocks_") and "grass" not in o.name]
    sizes = [(o.location.copy(), o.dimensions.x) for o in keep]
    pts = []
    for gx in range(-30, 30):
        for gy in range(-16, 40):
            p = Vector((gx * 0.2 + rnd.uniform(-0.08, 0.08), gy * 0.2 + rnd.uniform(-0.08, 0.08), 0))
            if 1.4 < p.x < 3.9 and -3.2 < p.y < -1.3: continue          # the bare patch
            if any((p - c).length < s * 0.42 for c, s in sizes): continue
            pts.append((p.x, p.y, rnd.uniform(0.45, 0.8)))
    out.append(P.meadow(pts, "green", tall=(0.12, 0.3), sway=0, name="rocks_field_grass"))
    return out

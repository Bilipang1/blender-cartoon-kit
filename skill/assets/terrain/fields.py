"""TERRAIN 6: FIELDS (step 5, the world kit; overnight run 2026-12-05, the raised bar: the first sheet at the refs' level).
A PATCHWORK of farmed fields lying on the relief (pieces 1-5): crop, ripe grain, hay, stubble, ploughed, spring shoots,
rape, pasture (a drawn meadow block; the meadow's own blades stay on it near a lens), snow, each field ONE flat drawn block with its own fine directional texture, a margin of the meadow
between fields (piece 10's hedges / walls / fences sit on it), paint far off, geometry where a lens is close.
    import field_ground as FG, grass as GR, fields as FD
    g = FG.ground(...); RD.road(...); GR.meadow(...)          # pieces 1-5 first (the meadow is thinned out of the fields)
    FD.fields(g, areas=[dict(pts=[(x, y), ...], angle=0.0, size=(80, 50))], polygons=[([(x, y), ...], "ripe", 90.0)],
              kinds=None, season=None, seed=1, margin=2.0, keep_off=[(x, y, r)], clear=[(x, y, r)], stream=8.0,
              slope=13.0, forest=0.35, lenses=[(x, y, aim_x, aim_y, half_deg)], near=26.0, stacks=[(x, y, "rick", rot)])
  areas    = where the patchwork grows: irregular Voronoi fields (4-6 sides, long side along `angle`, ~size m), whole
             fields only (a field whose middle lies outside is dropped: the outline is made of field edges, never a ruler)
  polygons = a film's own fields [(pts, kind, row angle deg or None)]: they win over the patchwork (cells touching them go)
  kinds    = {kind: weight} (default: the season's field_kinds); neighbours never share a kind where avoidable
  keep_off = circles CUT out of any field (feet, props); clear = circles no patchwork field may touch (a stage)
  CUT, never under: the road beds + verges (roads.py, + 1.2 m clean margin), the stream bed (relief VALLEYS, `stream` m),
             slopes over slope[1] deg (fields stop where the hill steepens: Cart 3.5 / 46; past slope[0] a field is
             only hay or pasture), worn spots. The piece-2 FOREST: forest = 0.35 CUTS the field where the forest begins
             (density >= 0.35); forest = None THINS THE FOREST instead (the field wins below the slope limit). Either
             way the trees standing INSIDE a field are taken out, the ones in the margins stay (= tree rows along some
             edges), and pasture keeps its trees. The demo THINS (its floors + lower slopes were forest).
  Writes g["terrain"]["fields"] (json: pts, kind, angle) for the pieces after it (10: hedges along the field edges).

FEATURE LIST (refs: terrain/ref/FEATURES_fields.md, frames terrain/ref/fields/; NO ref for spring fields, close furrows,
close stubble, snow in furrows: knowledge in the house style, said so):
  [1] PATCHWORK (Cart 43.6 from above, Spear 10): irregular 4-6 sided polygons, never a grid; long sides along the
      valley, short sides at odd angles; 40-150 m; neighbours differ in kind.
  [2] ONE FLAT BLOCK + FINE DIRECTIONAL TEXTURE per field: wheat / stubble = thin parallel stripes along the long axis +
      wavy sheen bands (Cart 43.6 ochre); hay = broad light / dark mown bands 3-5 m + windrows (Spear 22); green crop =
      fine stipple + rows; ploughed = a darker maroon-brown block with furrow lines along the contour.
  [3] EDGES: a 1-3 m margin a step darker (the meadow + a drawn line), dead straight, seen at every distance (the line
      never thinner than ~2 px); tree rows only along some edges (the forest's trees in the margins stay).
  [4] FOLLOW THE RELIEF: fields drape the ground (the ground's own faces, cut exactly at the field edges) on the floor and
      the lower slopes, stop where the hill steepens / the forest starts; lit like the ground (sun side a step paler).
  [5] NEAR (Katana 34): ripe grain = dense upright stalks ~0.9-1.1 m with ears, darker at the roots, the top one gold
      plane; stubble = short pale stalks in rows; ploughed = furrow ridges 0.3 m apart (lit side / shade side) + clods
      0.06-0.2 m; hay = mown stubble + windrows of lying hay; spring shoots = small green tufts on the ridges.
  [6] FAR: texture fades to the flat block + sheen bands + edge lines past ~300 m, colours toward the air (the presets'
      haze: the END light pass).
  [7] SEASONS: summer green crop + ripe gold + hay + a few ploughed (Cart 43.6 / 3.3); autumn stubble + brown ploughed +
      a few green winter-wheat blocks, meadows grey-ochre (Train 21.4); winter white with the furrow / stubble lines
      showing through, blue in the dips (Sniper 30.2 + the snow rule); spring (knowledge) wet dark ploughed, green shoot
      rows, young lime crop, a yellow rape block.
  [8] HAYSTACKS: the approved haystack.py placed on a hay field (rick) / stooks on a stubble field, never edited.
BUILT AS: ONE field mesh = copies of the ground grid's own faces inside each field (triangulated the way the ground is
drawn, bisected exactly along the field's edges), lifted 2 cm + 0.06 % of the distance from the stage (depth
precision far off), per face kind / row angle / field random, per vertex the distance to the field edge (fe) and the
clearance to road / stream / forest / slope / keep_off (fc, metres: its 0 line = the cut, dithered alpha). One drawn
material: per-kind palette + one pattern pipeline (fine rows, mid rows, sheen bands, mown stripes, windrows, stipple,
clods, field jitter, grain, margin line), lit like the ground (field_ground.light_out + the relief tones). Near the
lenses instanced prototypes (Geometry Nodes Instance on Points, lit like the grass: grass.blade_mat; clods drawn toon).
MEASURED (show_terrain clear, grabs fields_ours/, WORLD-HAZE DIAGNOSTIC fields_ours/diag_world/ = haze 60-700 m 0.6, falloff
edge 0.9 in memory only; richness LC / ED as grass.py, at our grab's pixel scale; sheet terrain/fields_check.jpg):
  summer NEAR ripe (wide) LC 56 / ED 17.6 vs Katana 34.1 50 / 17.8, tones #7e5b03 / #a88325 / #b5933e vs #5f3e15 / #85602e /
  #a57e46 (theirs a sunset grade); MID field (valley) 12.5 / 3.7 vs Cart 43.6 mid fields 13.9 / 3.0; HIGH patchwork 14.1 /
  2.8 vs Cart 43.6 11.4 / 2.9; FAR fields 20.4 / 6.4 vs Cart 3.3 30.2 / 10.8 (their fields smaller + hazier); near pasture
  (high) #4e8d37 vs Cart green #4d8d43; ploughed #805d5d vs Cart (hazed) #70676e; far wheat hazed #c1ab90 vs #b59f65 (the
  world haze washes it: END light pass). autumn MID meadow field (valley, pasture = grass.paint's dashes) 30.7 / 15.2 vs Train 21.4 26.9 / 3.0 (ours
  harder dashes), HIGH patchwork 14.9 / 2.6; NEAR stubble 43 / 14 (no ref: knowledge). Far fields (300-500 m) 12.6 / 1.1 vs
  Cart 3.3 30.2 / 10.8: theirs 20-40 m fields (a film passes a smaller size=). look_check: same kinds of flag as piece 5.
  winter NEAR 4.2 / 0.3 vs Sniper 30.2 8.2 / 0.0 (field snow = the ground's snow, #b9c2d2 both; Sniper's lumpy crust is
  piece 1's), HIGH 4.6 / 0.9 vs 4.0 / 0.0. spring: knowledge only (no ref), as-is stage / low / wide / high.
  Regressions (pieces 1-5, same boxes on grass_ours vs fields_ours): every box identical (one channel of one hill-crown
  median 1 level); grass beside the road summer #628e25 / autumn #6a783a; piece 5 mid-field 50.9 / 24.9 both.
FIX ROUND (coordinator, 2026-12-05): far ploughed kept warm (high diag summer #856953 hue 26, was #7c5755 hue 3; autumn
#796148 hue 31; spring #6d5738 hue 35; near #62350c hue 29); autumn meadow = soft mottling (LC / ED 20.6 / 3.4 vs Train 26.9 /
3.0; grass.paint's dashes 30.7 / 15.2); the demo's far fields 40 x 26 m (FAR; far 4x 18.7 / 3.7 vs Cart 3.3 18.0 / 6.4), far
margins a step crisper; demo haystacks OFF (STACKS: the approved rick drawn in RENDERED took a fresh Blender 5 -> 29 GB)."""
import importlib, json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise, kdtree

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "..", "world"), os.path.join(HERE, "..", "objects"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons
import field_ground as FG
import grass as GR

OLD_TO_LIGHT = tuple(Vector((-0.46, -0.59, 0.67)).normalized())      # = presets.OLD_TO_LIGHT (drawn clods)
KINDS = ("pasture", "crop", "ripe", "hay", "stubble", "plough", "shoot", "rape")
# the drawn pattern per kind: row = fine rows (period m, furrow share, ridge-lit share, k), mid = row bundles (period, k),
# sheen = wavy wind / light bands (period, k), mow = mown stripes (width, k), wind = windrows (spacing, k), stip = speckle k,
# clod = clod jitter k (near). Periods + shares are knowledge where no ref shows them (FEATURES_fields "Not in any ref").
PAT = dict(
    pasture=dict(sheen=(16.0, 0.15), stip=0.5),      # Train 21.4: the meadows carry a dark speckle
    crop=dict(row=(0.25, 0.4, 0.2, 0.55), mid=(1.4, 0.3), sheen=(10.0, 0.25), stip=0.4),
    ripe=dict(row=(0.2, 0.35, 0.25, 0.45), mid=(1.1, 0.22), sheen=(3.2, 0.75), stip=0.15),
    hay=dict(row=(0.15, 0.3, 0.0, 0.25), mow=(4.2, 0.55), wind=(8.4, 0.7), stip=0.3),
    stubble=dict(row=(0.18, 0.35, 0.25, 0.55), mid=(2.2, 0.35), sheen=(2.4, 0.3), stip=0.3),
    plough=dict(row=(0.32, 0.42, 0.28, 0.75), mid=(1.9, 0.35), clod=0.6, sheen=(24.0, 0.12), stip=0.25),
    shoot=dict(row=(0.3, 0.42, 0.14, 0.6), mid=(1.8, 0.3), clod=0.45),      # knowledge: the shoots a thin green line on each ridge, the plants near the lens geometry
    rape=dict(row=(0.45, 0.25, 0.0, 0.3), sheen=(10.0, 0.3), stip=0.45))
LIFT = (0.02, 0.0006, 25.0)      # field mesh over the ground: 2 cm + 0.06 % of the distance past 25 m from the stage (the road's rule, a step more)
EDGE_K = 0.0022      # the margin strip per field side: margin / 2 m, never thinner than ~1.2 px of a 1/3 grab (x the view distance): both sides ~2.5 px
_m, _step = FG._m, FG._step


# ---------------------------------------------------------------- 2D geometry (convex polygons, CCW)
def _area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2.0


def _ccw(p):
    p = [tuple(map(float, q)) for q in p]; return p if _area2(p) > 0 else p[::-1]


def _clip(poly, nx, ny, c):
    """keep the part of the convex polygon where x nx + y ny <= c"""
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        da, db = a[0] * nx + a[1] * ny - c, b[0] * nx + b[1] * ny - c
        if da <= 0: out.append(a)
        if (da <= 0) != (db <= 0): t = da / (da - db); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def _edges(poly):
    """per edge: (outward unit normal nx, ny, c) with inside = x nx + y ny <= c"""
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]; dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy)
        if ln < 1e-6: continue
        nx, ny = dy / ln, -dx / ln; out.append((nx, ny, a[0] * nx + a[1] * ny))
    return out


def _shrink(poly, m):
    for nx, ny, c in _edges(poly):
        poly = _clip(poly, nx, ny, c - m)
        if len(poly) < 3: return []
    return poly


def _inpoly(x, y, poly):      # any polygon (ray cast)
    k = False; n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): k = not k
    return k


def _edge_d(poly, X, Y):
    """distance (m) inside the convex polygon to its nearest edge (< 0 outside), numpy"""
    d = np.full(len(X), 1e9)
    for nx, ny, c in _edges(poly): d = np.minimum(d, c - (X * nx + Y * ny))
    return d


def _which(polys, X, Y):
    """index of the (convex) field polygon each point lies in (-1 for none) + metres in from its edge"""
    out = np.full(len(X), -1); ed = np.full(len(X), -1.0)
    for i, p in enumerate(polys):
        a = np.array(p); sel = np.nonzero((X >= a[:, 0].min()) & (X <= a[:, 0].max()) & (Y >= a[:, 1].min()) & (Y <= a[:, 1].max()))[0]
        if len(sel):
            e = _edge_d(p, X[sel], Y[sel]); k = e >= 0; out[sel[k]] = i; ed[sel[k]] = e[k]
    return out, ed


def _parcels(area, size, angle, rnd, lane=6.0):
    """a FIELD SYSTEM the way land gets divided (Cart 43.6, Spear 10): the (convex) area cut again and again, each cut
    across the long side at a slightly odd angle (+-18 deg) or, on a wide piece, along it (strips), at 36-64 %, until a
    field is about size = (long, short) m along `angle`; the first cut of a big area is a LANE (`lane` m wide, a long
    diagonal track through several fields). Straight edges run on across neighbours (T joints), 4-6 sides each. -> [poly]"""
    L0, S0 = size; out = []; t0 = math.radians(angle); ex = np.array([math.cos(t0), math.sin(t0)]); ey = np.array([-ex[1], ex[0]])
    def rot(v, deg):
        c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c])
    def split(p, depth):
        a = np.array(p); Lp = np.ptp(a @ ex); Wp = np.ptp(a @ ey)
        if (Lp < L0 * 1.35 and Wp < S0 * 1.5) or depth > 14 or abs(_area2(p)) < L0 * S0 * 0.55: out.append(p); return
        first = depth == 0 and lane and Lp > L0 * 3
        n = rot(ex, rnd.uniform(25.0, 40.0) * rnd.choice((-1, 1))) if first else (rot(ex, rnd.uniform(-18.0, 18.0)) if Lp / L0 >= Wp / S0 else rot(ey, rnd.uniform(-6.0, 6.0)))
        pr = a @ n; c = pr.min() + np.ptp(pr) * rnd.uniform(0.36, 0.64); w = lane / 2 if first else 0.0
        for q in (_clip(p, n[0], n[1], c - w), _clip(p, -n[0], -n[1], -c - w)):
            if len(q) >= 3 and abs(_area2(q)) > 1.0: split(_ccw(q), depth + 1)
    split(_ccw(area), 0)
    return out


def _adj(polys, tol=2.5):
    """neighbours: a corner of one within `tol` m of an edge of the other"""
    nb = {i: set() for i in range(len(polys))}; A = [np.array(p) for p in polys]
    for i in range(len(polys)):
        for j in range(i + 1, len(polys)):
            if A[i][:, 0].min() > A[j][:, 0].max() + tol or A[j][:, 0].min() > A[i][:, 0].max() + tol or A[i][:, 1].min() > A[j][:, 1].max() + tol or A[j][:, 1].min() > A[i][:, 1].max() + tol: continue
            if (_edge_d(polys[j], A[i][:, 0], A[i][:, 1]) > -tol).any() or (_edge_d(polys[i], A[j][:, 0], A[j][:, 1]) > -tol).any(): nb[i].add(j); nb[j].add(i)
    return nb


# ---------------------------------------------------------------- what may not be a field (metres of clearance, < 0 = cut)
def _dpath(X, Y, pts):
    d = np.full(len(X), 1e9)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dx, dy = x1 - x0, y1 - y0; l2 = dx * dx + dy * dy or 1e-9
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / l2, 0, 1); d = np.minimum(d, np.hypot(X - x0 - dx * t, Y - y0 - dy * t))
    return d


class _Ground:
    """the ground's grid as it is now (after the roads levelled it) + the masks fields read"""
    def __init__(self, g):
        self.g = g; self.t = g["terrain"]; self.xs, self.ys, self.Z = GR._grid(g)
        n = len(g.data.vertices); fa = g.data.attributes.get("forest"); self.F = np.zeros(self.Z.shape, np.float32)
        if fa is not None: v = np.empty(n, np.float32); fa.data.foreach_get("value", v); self.F = v.reshape(self.Z.shape)
        gx, gy = np.gradient(self.Z, self.xs, self.ys); self.GX, self.GY = gx, gy
        self.S = np.degrees(np.arctan(np.hypot(gx, gy)))

    def z(self, X, Y): return GR._bilin(self.xs, self.ys, self.Z, X, Y)

    def clear(self, X, Y, stream=8.0, slope=13.0, forest=0.35, keep_off=()):
        """metres a point may still be a field (< 0: no): roads + verges + 1.2 m, stream bed, forest, slope, keep_off, worn"""
        X, Y = np.asarray(X, float), np.asarray(Y, float); c = np.full(len(X), 1e3)
        if self.t.get("roads"):
            E, _, _, VW = GR._roadside(self.t, X, Y); c = np.minimum(c, E - VW - 1.2)
        rl = json.loads(self.t.get("relief") or "{}")
        for pts, depth, width in rl.get("valleys", []): c = np.minimum(c, _dpath(X, Y, pts) - stream)
        if forest is not None: c = np.minimum(c, (forest - GR._bilin(self.xs, self.ys, self.F, X, Y)) * 25.0)      # None = THIN the forest instead (the field wins below `slope`)
        c = np.minimum(c, (slope - GR._bilin(self.xs, self.ys, self.S, X, Y)) * 3.0)
        for kx, ky, kr in list(keep_off) + [tuple(w) for w in self.t["worn"]]: c = np.minimum(c, np.hypot(X - kx, Y - ky) - kr * 1.6)
        return c


# ---------------------------------------------------------------- the field mesh (the ground's own faces, cut at the edges)
def _piece(G, poly):
    """the ground faces under the convex polygon, triangulated as the ground is drawn (quad 0-2 diagonal), bisected along
    each edge, the outside dropped -> (verts Nx3, faces)"""
    a = np.array(poly); xs, ys = G.xs, G.ys
    i0, i1 = max(0, np.searchsorted(xs, a[:, 0].min()) - 1), min(len(xs) - 1, np.searchsorted(xs, a[:, 0].max()) + 1)
    j0, j1 = max(0, np.searchsorted(ys, a[:, 1].min()) - 1), min(len(ys) - 1, np.searchsorted(ys, a[:, 1].max()) + 1)
    bm = bmesh.new()
    vs = [[bm.verts.new((xs[i], ys[j], G.Z[i, j])) for j in range(j0, j1 + 1)] for i in range(i0, i1 + 1)]
    for i in range(i1 - i0):
        for j in range(j1 - j0): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="FIXED")
    E = _edges(poly)
    for nx, ny, c in E:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(nx * c, ny * c, 0.0), plane_no=(nx, ny, 0.0), dist=1e-5)
    dead = []
    for f in bm.faces:
        cx = sum(v.co.x for v in f.verts) / len(f.verts); cy = sum(v.co.y for v in f.verts) / len(f.verts)
        if any(cx * nx + cy * ny > c + 1e-4 for nx, ny, c in E): dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.verts.index_update()
    V = np.array([v.co[:] for v in bm.verts]) if len(bm.verts) else np.zeros((0, 3)); Fs = [[v.index for v in f.verts] for f in bm.faces]
    bm.free(); return V, Fs


# ---------------------------------------------------------------- the material
def _pal(s, kind):
    return s["field"][kind]


def field_mat(name, s, present, edge=1.0):
    """one drawn material for every field: the kind (face attribute fk) picks its palette + pattern; rows along fa;
    the margin line; dithered alpha at the clearance's 0 line (fc)"""
    m = bpy.data.materials.new(name); m.surface_render_method = "DITHERED"; m.cycles.emission_sampling = "NONE"
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.9; b.inputs["Specular IOR Level"].default_value = 0.2
    def att(a):
        n = N.new("ShaderNodeAttribute"); n.attribute_name = a; return n.outputs["Fac"]
    def mixc(f, a, b_):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"
        for s_, v in ((x.inputs[0], f), (x.inputs[6], a), (x.inputs[7], b_)):
            if isinstance(v, (int, float)): s_.default_value = v
            elif isinstance(v, str): s_.default_value = hx4(v)
            else: L.new(v, s_)
        return x.outputs[2]
    def scale(c, k):
        v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L.new(c, v.inputs[0])
        if isinstance(k, (int, float)): v.inputs["Scale"].default_value = k
        else: L.new(k, v.inputs["Scale"])
        return v.outputs[0]
    def rng(v, a, b_, lo=0.0, hi=1.0, smooth=True):      # map a..b -> lo..hi, clamped (a / b may be sockets)
        r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
        for k_, x in (("From Min", a), ("From Max", b_), ("To Min", lo), ("To Max", hi)):
            if isinstance(x, (int, float)): r.inputs[k_].default_value = x
            else: L.new(x, r.inputs[k_])
        L.new(v, r.inputs["Value"]); return r.outputs[0]
    def comb(x, y, z):
        c = N.new("ShaderNodeCombineXYZ")
        for i, q in enumerate((x, y, z)):
            if isinstance(q, (int, float)): c.inputs[i].default_value = q
            else: L.new(q, c.inputs[i])
        return c.outputs[0]
    def noise(vec, sc, det=2.0):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = det; L.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]
    fk = att("fk"); is_ = {k: _m(N, L, "COMPARE", fk, float(KINDS.index(k))) for k in present}
    for k in is_: is_[k].node.inputs[2].default_value = 0.5      # the compare's epsilon
    def sel(vals):      # one number per present kind -> a socket (kinds not listed: 0)
        out = 0.0
        for k in present:
            v = vals.get(k, 0.0)
            if v: out = _m(N, L, "MULTIPLY", is_[k], v) if isinstance(out, float) else _m(N, L, "ADD", out, _m(N, L, "MULTIPLY", is_[k], v))
        return out if not isinstance(out, float) else _m(N, L, "ADD", 0.0, 0.0)
    def selc(i):
        c = _pal(s, present[0])[i]
        for k in present[1:]: c = mixc(is_[k], c, _pal(s, k)[i])
        return c
    dark, base, lit = selc(0), selc(1), selc(2)
    geo = N.new("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]; sx = N.new("ShaderNodeSeparateXYZ"); L.new(pos, sx.inputs[0]); X, Y = sx.outputs["X"], sx.outputs["Y"]
    fa, fr = att("fa"), att("fr"); ca, sa = _m(N, L, "COSINE", fa), _m(N, L, "SINE", fa)
    sv = _m(N, L, "ADD", _m(N, L, "MULTIPLY", X, ca), _m(N, L, "MULTIPLY", Y, sa))      # metres along the rows
    rv = _m(N, L, "SUBTRACT", _m(N, L, "MULTIPLY", Y, ca), _m(N, L, "MULTIPLY", X, sa))      # metres across the rows
    d = N.new("ShaderNodeCameraData").outputs["View Distance"]
    def par(key, i):
        return sel({k: PAT[k][key][i] for k in present if key in PAT[k]})
    # the field block: its own value jitter (neighbours of one kind differ) + soft big patches + paint grain (NO PLASTIC)
    jt_ = (0.985, 0.03) if s.get("cool") else (0.93, 0.14)      # snow: hardly any field-to-field jitter (it read a step darker / bluer than the ground's snow)
    c = scale(base, _m(N, L, "ADD", jt_[0], _m(N, L, "MULTIPLY", fr, jt_[1])))
    c = scale(c, _m(N, L, "ADD", 0.95, _m(N, L, "MULTIPLY", noise(pos, 0.03, 2.0), 0.1)))
    # SHEEN / RIPPLES (Cart 43.6: ripe grain = fine wind ripples like sand, short broken crests at an odd angle to the
    # field; green fields + pasture = broad soft bands): crest lit, trough a step darker; small ripples ease toward their
    # average before they pass ~2 px
    if any("sheen" in PAT[k] for k in present):
        p3, k3 = par("sheen", 0), par("sheen", 1); p3 = _m(N, L, "MAXIMUM", p3, 0.1)
        th = _m(N, L, "ADD", 0.35, _m(N, L, "MULTIPLY", fr, 0.8))      # radians off the rows, per field
        q = _m(N, L, "ADD", _m(N, L, "MULTIPLY", sv, _m(N, L, "SINE", th)), _m(N, L, "MULTIPLY", rv, _m(N, L, "COSINE", th)))
        pw = _m(N, L, "MULTIPLY", p3, 7.0); pb = _m(N, L, "MULTIPLY", p3, 3.0)
        warp = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", noise(comb(_m(N, L, "DIVIDE", sv, pw), _m(N, L, "DIVIDE", rv, pw), _m(N, L, "MULTIPLY", fr, 9.0)), 1.0, 2.0), 0.5), 2.2)
        sn = _m(N, L, "SINE", _m(N, L, "MULTIPLY", _m(N, L, "ADD", _m(N, L, "DIVIDE", q, p3), warp), 6.2832))
        brk = rng(noise(comb(_m(N, L, "DIVIDE", sv, pb), _m(N, L, "DIVIDE", rv, _m(N, L, "MULTIPLY", p3, 1.5)), _m(N, L, "ADD", _m(N, L, "MULTIPLY", fr, 5.0), 3.0)), 1.0, 2.0), 0.38, 0.6)      # crests broken into short lengths
        k3 = _m(N, L, "MULTIPLY", k3, rng(d, _m(N, L, "MULTIPLY", p3, 150.0), _m(N, L, "MULTIPLY", p3, 450.0), 1.0, 0.35))
        if s.get("cool"): k3 = _m(N, L, "MULTIPLY", k3, 0.4)      # snow: wind ripples faint
        c = mixc(_m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", rng(sn, 0.4, 0.75), k3), brk), c, lit)
        c = mixc(_m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", rng(sn, -0.45, -0.8), _m(N, L, "MULTIPLY", k3, 0.6)), _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", brk, 0.5))), c, dark)
    # MOWN STRIPES + WINDROWS (hay, Spear 22): alternate bands a step darker, raked windrows as light lines (>= ~2 px)
    if "hay" in present:
        hw, hk = PAT["hay"]["mow"]; ws, wk = PAT["hay"]["wind"]
        odd = rng(_m(N, L, "FRACT", _m(N, L, "DIVIDE", rv, 2 * hw)), 0.48, 0.52)
        c = mixc(_m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", odd, hk), is_["hay"]), c, dark)
        lw = _m(N, L, "MAXIMUM", 0.35, _m(N, L, "MULTIPLY", d, 0.003))
        wd = _m(N, L, "ABSOLUTE", _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _m(N, L, "FRACT", _m(N, L, "DIVIDE", _m(N, L, "ADD", rv, 1.3), ws)), 0.5), ws))
        c = mixc(_m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", wd, lw), wk), is_["hay"]), c, lit)
    # SNOW (winter): the rows show through only where the snow lies thin, in drifts (knowledge + Sniper 30's clean snow;
    # even lines everywhere read as a groomed ski slope)
    thin = 1.0
    if s.get("cool"):
        sx_ = lambda a, k, b_, c, k2: _m(N, L, "SINE", _m(N, L, "ADD", _m(N, L, "MULTIPLY", a, k), _m(N, L, "MULTIPLY", _m(N, L, "SINE", _m(N, L, "MULTIPLY", b_, k2)), c)))
        dr = _m(N, L, "MULTIPLY", sx_(X, 0.29, Y, 1.9, 0.18), sx_(Y, 0.23, X, 1.7, 0.15))      # drifts 4-8 m, mean 0 by construction (checked offline: 36 % shows the rows)
        thin = _m(N, L, "MULTIPLY", rng(dr, 0.05, 0.3), 0.75)      # (a noise's Fac / a warped voronoi left one value over the whole near field: rows everywhere)
    # MID ROWS (row bundles / drill lines, 20-300 m): a soft sine a step darker
    if any("mid" in PAT[k] for k in present):
        p2, k2 = par("mid", 0), par("mid", 1)
        s2 = _m(N, L, "ADD", 0.5, _m(N, L, "MULTIPLY", _m(N, L, "SINE", _m(N, L, "MULTIPLY", _m(N, L, "DIVIDE", rv, _m(N, L, "MAXIMUM", p2, 0.1)), 6.2832)), 0.5))
        f2 = rng(d, _m(N, L, "MULTIPLY", p2, 90.0), _m(N, L, "MULTIPLY", p2, 240.0), 1.0, 0.0)
        c = mixc(_m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", s2, k2), f2), thin), c, dark)
    # FINE ROWS (near, knowledge): each row = a furrow (dark) + the ridge's lit side, faded before they pass ~3 px
    p1 = par("row", 0); wd1, wl1, k1 = par("row", 1), par("row", 2), par("row", 3)
    v1 = _m(N, L, "FRACT", _m(N, L, "DIVIDE", rv, _m(N, L, "MAXIMUM", p1, 0.05)))
    f1 = rng(d, _m(N, L, "MULTIPLY", p1, 70.0), _m(N, L, "MULTIPLY", p1, 170.0), 1.0, 0.0)
    fur = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, rng(v1, _m(N, L, "SUBTRACT", wd1, 0.05), _m(N, L, "ADD", wd1, 0.05))), _m(N, L, "MULTIPLY", k1, f1))
    rid = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", rng(v1, wd1, _m(N, L, "ADD", wd1, 0.06)), _m(N, L, "SUBTRACT", 1.0, rng(v1, _m(N, L, "ADD", wd1, wl1), _m(N, L, "ADD", _m(N, L, "ADD", wd1, wl1), 0.06)))), _m(N, L, "MULTIPLY", k1, f1))
    if not isinstance(thin, float): fur = _m(N, L, "MULTIPLY", fur, thin)
    c = mixc(fur, c, dark); c = mixc(rid, c, lit)
    # CLODS (ploughed, near): cells along the furrows each a step lighter / deeper
    if any("clod" in PAT[k] for k in present):
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 1.0; L.new(comb(_m(N, L, "DIVIDE", sv, 0.16), _m(N, L, "DIVIDE", rv, 0.11), 0.0), vo.inputs["Vector"])
        cs_ = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cs_.inputs[0])
        jt = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", cs_.outputs[0], 0.5), _m(N, L, "MULTIPLY", sel({k: PAT[k]["clod"] for k in present if "clod" in PAT[k]}), rng(d, 4.0, 16.0, 0.5, 0.0)))
        c = scale(c, _m(N, L, "ADD", 1.0, jt))
    # STIPPLE (green crop / hay / rape): small dark dots, a near and a mid size
    if any("stip" in PAT[k] for k in present):
        kst = sel({k: PAT[k]["stip"] for k in present if "stip" in PAT[k]})
        if s.get("cool"): kst = _m(N, L, "MULTIPLY", kst, 0.35)      # snow: only a few stalk tips show
        if s.get("field_speck"): kst = _m(N, L, "MULTIPLY", kst, s["field_speck"])      # autumn: Train 21.4's meadows carry a heavy dark speckle
        for sc_, a_, b2 in ((5.0, 12.0, 30.0), (0.8, 50.0, 250.0), (0.3, 140.0, 900.0)):      # near dots, mid dots, far dots (each ~1-3 px where it shows: Train 21.4's speckle, Cart 3.3's busy far fields)
            vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = sc_; L.new(pos, vo.inputs["Vector"])
            cs_ = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cs_.inputs[0])
            dn = (0.3, 0.2, 0.6) if s.get("field_speck") else (0.28, 0.45, 1.0)      # autumn: dense + soft (Train 21.4: many low-contrast tufts; sparse hard dots raised the edges, not the richness)
            dot = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", vo.outputs["Distance"], dn[0]), _m(N, L, "GREATER_THAN", cs_.outputs[0], dn[1]))
            c = mixc(_m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", dot, _m(N, L, "MULTIPLY", kst, dn[2])), rng(d, a_, b2, 1.0, 0.0) if sc_ > 1 else _m(N, L, "MULTIPLY", rng(d, a_ * 0.5, a_), rng(d, b2, b2 * 2.5, 1.0, 0.0))), c, dark)
    if s.get("field_speck") and "pasture" in present:      # autumn pasture: Train 21.4's soft ochre MOTTLING (fine feathered tufts, low contrast). grass.paint's hard dashes gave LC 31 / ED 15 vs Train 27 / 3; sparse dots LC 14
        mot = _m(N, L, "ADD", _m(N, L, "MULTIPLY", rng(noise(pos, 2.4, 2.0), 0.47, 0.66), 0.6), _m(N, L, "MULTIPLY", rng(noise(pos, 0.8, 2.0), 0.49, 0.64), 0.3))
        c = mixc(_m(N, L, "MULTIPLY", mot, is_["pasture"]), c, dark)
    far_ = rng(d, 150.0, 400.0)      # 0 near -> 1 far off
    ear_ = [is_[k] for k in ("plough", "shoot") if k in present]
    if ear_:      # fix round: far ploughed earth turns a step yellower + less blue, so under the blue air it keeps the near's warm earth hue (it went rose-maroon #7c5755, hue 3; near #663d26, hue 22)
        ek = ear_[0] if len(ear_) == 1 else _m(N, L, "ADD", ear_[0], ear_[1])
        wv = N.new("ShaderNodeVectorMath"); wv.operation = "MULTIPLY"; L.new(c, wv.inputs[0]); wv.inputs[1].default_value = (1.08, 1.32, 0.4)      # linear
        c = mixc(_m(N, L, "MULTIPLY", ek, rng(d, 60.0, 220.0)), c, wv.outputs[0])      # (150-400 m left it at hue 18 in the high lens)
    # RELIEF TONES like the ground (sun-facing slopes a step paler, the far side a step deeper; snow: bluer via `cool`)
    def light(normal=None):
        d_ = N.new("ShaderNodeBsdfDiffuse"); d_.inputs["Color"].default_value = (1, 1, 1, 1)
        if normal is not None: L.new(normal, d_.inputs["Normal"])
        s2_ = N.new("ShaderNodeShaderToRGB"); L.new(d_.outputs[0], s2_.inputs[0]); bw_ = N.new("ShaderNodeRGBToBW"); L.new(s2_.outputs["Color"], bw_.inputs[0]); return bw_.outputs[0]
    bn = None
    if s.get("bump"):      # snow's granular crust (field_ground's)
        h_ = _m(N, L, "ADD", _m(N, L, "ADD", _m(N, L, "MULTIPLY", noise(pos, 2.2, 3.0), 0.45), _m(N, L, "MULTIPLY", noise(pos, 6.0, 6.0), 0.35)), _m(N, L, "MULTIPLY", noise(pos, 28.0, 2.0), 0.2))      # + soft lumps ~0.4 m (Sniper 30's near snow)
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = s["bump"]; bp.inputs["Distance"].default_value = 0.02; L.new(h_, bp.inputs["Height"]); bn = bp.outputs["Normal"]; L.new(bn, b.inputs["Normal"])
    r = _m(N, L, "DIVIDE", light(bn), _m(N, L, "MAXIMUM", light(comb(0.0, 0.0, 1.0)), 1e-4))
    r0, r1, d0, d1 = s.get("rel", (1.06, 1.14, 0.8, 0.9))
    lt, dk = rng(r, r0, r1, smooth=False), _m(N, L, "SUBTRACT", 1.0, rng(r, d0, d1, smooth=False))
    c = scale(c, _m(N, L, "ADD", _m(N, L, "ADD", 1.0, _m(N, L, "MULTIPLY", lt, 0.07)), _m(N, L, "MULTIPLY", dk, -0.1)))
    # THE MARGIN: each field's outer strip (margin / 2) in the edge colour: where two fields meet one darker strip (Cart 43.6), never thinner than ~2 px
    e = _m(N, L, "MINIMUM", att("fe"), att("fc"))
    bw = _m(N, L, "MAXIMUM", edge, _m(N, L, "MULTIPLY", d, EDGE_K))
    band = _m(N, L, "LESS_THAN", e, bw)
    # fix round: far off the strip turns the full edge colour a step deeper (Cart 3.3's far fields: crisp dark banks, ED 6 vs our soft 1.3)
    ec = scale(mixc(_m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, far_), 0.3), s["field_edge"], base), _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", far_, 0.18)))
    c = mixc(_m(N, L, "MULTIPLY", band, _m(N, L, "ADD", 0.85, _m(N, L, "MULTIPLY", far_, 0.15))), c, ec)      # near / mid: a STEP darker grass strip, never an ink outline (Cart 43.6's soft margins; the full edge colour drew stickers: ED 2-3x the ref)
    L.new(c, b.inputs["Base Color"])
    em = FG.light_out(N, L, b, s)
    alpha = _m(N, L, "GREATER_THAN", att("fc"), 0.0)
    tr_, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    L.new(alpha, mx.inputs[0]); L.new(tr_.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- near geometry (prototypes, knowledge + Katana 34)
GEO = dict(ripe=(0, 0.2, 0.15), crop=(1, 0.25, 0.14), stubble=(2, 0.18, 0.12), hay=(3, 8.4, 0.5), plough=(4, 0.32, 0.22), shoot=(5, 0.3, 0.12))      # kind -> (prototype, row spacing m, step along m)
_PROTO_N = 7


def _protos(rnd):
    B_ = GR._B; out = []
    def stalks(n, h, w, lean, ear=0.0, mi=0, spread=0.025):
        B = B_()
        for _ in range(n):
            a = rnd.uniform(0, 6.283); hh = h * rnd.uniform(0.82, 1.0); ox, oy = rnd.gauss(0, spread), rnd.gauss(0, spread)
            tp = GR._blade(B, ox, oy, a, hh, w, rnd.uniform(*lean), mi=mi, seg=3)
            if ear: GR._blade(B, tp[0], tp[1], a + rnd.uniform(-0.4, 0.4), ear, 0.013, 0.12, mi=mi, h0=0.95, oz=tp[2] - ear * 0.15, seg=2)      # the ear: a spindle at the tip, lit gold
        return B
    out.append(("wheat", stalks(8, 1.02, 0.0055, (0.05, 0.32), ear=0.1, spread=0.035)))           # 0 ripe grain ~1 m (Katana 34: waist-high, stalks leaning every way)
    out.append(("cropg", stalks(8, 0.42, 0.013, (0.25, 0.6))))                       # 1 green crop
    out.append(("stub", stalks(12, 0.13, 0.0045, (0.0, 0.1), spread=0.04)))          # 2 stubble (knowledge)
    B = B_()
    for _ in range(46): GR._blade(B, rnd.uniform(-0.3, 0.3), rnd.gauss(0, 0.09), rnd.gauss(0, 0.35), 0.2 * rnd.uniform(0.6, 1.0), 0.008, rnd.uniform(1.1, 1.6), seg=3)
    out.append(("windrow", B))                                                       # 3 lying hay (windrow piece, along x)
    B = B_(); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); k = len(B.V)
    for v in bm.verts:
        q = v.co * (1 + 0.25 * noise.noise(v.co * 1.7)); B.V.append((q.x * 0.09, q.y * 0.06, max(-0.01, q.z * 0.045))); B.H.append(1.0)
    for f in bm.faces: B.F.append(tuple(k + v.index for v in f.verts)); B.M.append(1)
    bm.free(); out.append(("clod", B))                                               # 4 clod (faceted lump, drawn)
    out.append(("shoots", stalks(5, 0.09, 0.006, (0.2, 0.5))))                       # 5 spring shoots
    out.append(("snowstalk", stalks(4, 0.14, 0.004, (0.05, 0.3), spread=0.05)))      # 6 stalks through snow
    return out


def _dk(hexc, k):
    """a screen hex k x darker (a root / gap shade of it)"""
    c = bytes.fromhex(hexc[1:]); return "#%02x%02x%02x" % tuple(int(v * k) for v in c)


def _proto_coll(season, s, kinds):
    key = f"tg_field_protos_{season}"; c = bpy.data.collections.get(key)
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    c = bpy.data.collections.new(key); bpy.context.scene.collection.children.link(c)
    snow = bool(s.get("field_snow")) or season == "winter"
    def fixed(kind):
        dk, ba, li = _pal(s, kind) if kind in s.get("field", {}) else ("#7a6a50", "#a89870", "#c8b890")
        return (li, _dk(dk, 0.55))
    mats = {}
    for i, (nm, B) in enumerate(_protos(random.Random(31))):
        kind = {0: "ripe", 1: "crop", 2: "stubble", 3: "hay", 4: "plough", 5: "shoot", 6: "stubble"}[i]
        if nm == "clod":
            dk, ba, li = _pal(s, "shoot" if "shoot" in kinds and "plough" not in kinds else "plough") if not snow else ("#a4b4d8", "#e8ecf4", "#fbf6ee")
            mt = [P.toon(f"tg_field_clod_{season}", ba, dk, to_light=OLD_TO_LIGHT, split=0.25, soft=0.1)] * 2
        else:
            if snow: lt = ("#9a8670", "#5e5044")      # dry stalks in snow (grass.py's winter stalks)
            elif nm == "shoots": lt = (_pal(s, "shoot")[2], "#3e6a28") if "shoot" in s.get("field", {}) else ("#8cc84a", "#3e6a28")
            elif nm == "wheat": lt = (_pal(s, "ripe")[2], _dk(_pal(s, "ripe")[0], 0.42)) if "ripe" in s.get("field", {}) else ("#f0d68e", "#5a4018")      # Katana 34: dark roots (#653d0a), gold tops
            else: lt = fixed(kind)
            key_ = (nm, lt)
            if key_ not in mats: mats[key_] = GR.blade_mat(f"tg_field_{nm}_{season}", s, lt)
            mt = [mats[key_]] * 2
        if nm != "clod": GR._two_sided(B, (0,))
        me = bpy.data.meshes.new(f"tg_fp{i:02d}_{nm}"); me.from_pydata(B.V, [], B.F)
        me.polygons.foreach_set("material_index", [0] * len(B.F)); me.attributes.new("h", "FLOAT", "POINT").data.foreach_set("value", B.H)
        for p in me.polygons: p.use_smooth = nm != "clod"
        me.update()
        if nm != "clod":      # blades lean their normal UP (grass.py: lit like the ground under them)
            up = Vector((0.0, 0.0, 1.0)); me.normals_split_custom_set([(up + 0.35 * p.normal).normalized() for p in me.polygons for _ in range(p.loop_total)])
        for mm in mt[:1]: me.materials.append(mm)
        o = bpy.data.objects.new(f"tg_fp{i:02d}_{nm}", me); c.objects.link(o); o.location.z = -300.0; o.visible_shadow = nm == "clod"
    return c


def _inst(name, coll, V, A):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [])
    spec = dict(kind=("INT", "value"), sv=("FLOAT_VECTOR", "vector"), rot=("FLOAT", "value"), gn=("FLOAT_VECTOR", "vector"), tv=("FLOAT", "value"))
    for nm, vals in A.items():
        typ, dom = spec[nm]; me.attributes.new(nm, typ, "POINT").data.foreach_set(dom, np.ascontiguousarray(vals, dtype=np.int32 if typ == "INT" else np.float32).ravel())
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
    o.modifiers.new("fields", "NODES").node_group = ng; o.visible_shadow = False
    return o


def _near(G, fl, lenses, near, fall, kc, rng):
    """instance points in the fields within `near` m of a lens (and in its view wedge): along each field's rows"""
    P_, K_, R_, S_, D_ = [], [], [], [], []
    winter = kc.get("winter")
    for f in fl:
        kind = f["kind"]
        if kind == "pasture" or (kind not in GEO and not winter): continue
        poly = f["poly"]; a = np.array(poly)
        if min(np.hypot(a[:, 0] - l[0], a[:, 1] - l[1]).min() for l in lenses) > near + 60 and not any(_inpoly(l[0], l[1], poly) for l in lenses): continue
        pi_, rs, st = (6, 0.18, 0.45) if winter else GEO[kind]
        if winter and kind == "plough": continue      # ploughed under snow: the lines carry it
        an = math.radians(f["angle"]); ca, sa = math.cos(an), math.sin(an)
        u = a[:, 0] * ca + a[:, 1] * sa; v = -a[:, 0] * sa + a[:, 1] * ca
        pk = PAT["stubble" if winter else kind]
        o0 = PAT["hay"]["wind"][0] * 0.5 - 1.3 if kind == "hay" else pk["row"][0] * (pk["row"][1] + 1.0) / 2.0      # on the shader's rows: a ridge's middle / a windrow's middle
        vv = np.arange(math.floor((v.min() - o0) / rs) * rs + o0, v.max(), rs); uu = np.arange(u.min(), u.max(), st)
        if not len(vv) or not len(uu): continue
        UU, VV = np.meshgrid(uu, vv); UU = UU + rng.uniform(-0.35, 0.35, UU.shape) * st; VV = VV + rng.normal(0, 0.012, VV.shape)
        X = (UU * ca - VV * sa).ravel(); Y = (UU * sa + VV * ca).ravel()
        D = np.full(len(X), np.inf)
        for l in lenses:
            dl = np.hypot(X - l[0], Y - l[1])
            if len(l) >= 5:
                cc = ((X - l[0]) * l[2] + (Y - l[1]) * l[3]) / np.maximum(dl, 1e-6) / math.hypot(l[2], l[3])
                dl = np.where((cc < math.cos(math.radians(l[4]))) & (dl > 6.0), np.inf, dl)
            D = np.minimum(D, dl)
        w = (D < near) & (_edge_d(poly, X, Y) > kc["edge"] * 0.8)
        X, Y, D = X[w], Y[w], D[w]
        if not len(X): continue
        cl = G.clear(X, Y, **kc["clear"]); w = cl > 0.1
        p = np.minimum(1.0, fall / np.maximum(D, 0.1)) if kind != "hay" else np.ones(len(X))
        if winter: p = p * 0.22      # a few stalks poke through the snow (Sniper 30: clean snow; 1.0 drew rows of dark sticks)
        w &= rng.random(len(X)) < p
        X, Y, D = X[w], Y[w], D[w]
        n = len(X)
        if not n: continue
        z = G.z(X, Y) + LIFT[0] + LIFT[1] * np.maximum(0.0, np.hypot(X, Y) - LIFT[2]) - 0.01
        sz = rng.uniform(0.85, 1.15, n) * (1.0 + 0.6 * np.clip((D - 8.0) / 25.0, 0, 1))      # farther clumps a little bigger (fewer of them)
        rot = an + (rng.uniform(0, 6.283, n) if pi_ not in (3,) else rng.normal(0, 0.06, n))
        if pi_ == 3: sz = sz * 0 + rng.uniform(0.9, 1.2, n)
        P_.append(np.stack([X, Y, z], 1)); K_.append(np.full(n, pi_)); R_.append(rot); S_.append(sz); D_.append(D)
        if kind == "plough" or kind == "shoot":      # clods along the ridges + (spring) shoots on them
            m2 = rng.random(n) < (0.55 if kind == "plough" else 0.35)
            P_.append(np.stack([X[m2] + rng.normal(0, 0.06, m2.sum()), Y[m2] + rng.normal(0, 0.06, m2.sum()), z[m2] + 0.005], 1)); K_.append(np.full(m2.sum(), 4))
            R_.append(rng.uniform(0, 6.283, m2.sum())); S_.append(rng.uniform(0.6, 1.9, m2.sum())); D_.append(D[m2])
    if not P_: return None
    V = np.concatenate(P_); K = np.concatenate(K_); R = np.concatenate(R_); Sz = np.concatenate(S_)
    gx, gy = GR._bilin(G.xs, G.ys, G.GX, V[:, 0], V[:, 1]), GR._bilin(G.xs, G.ys, G.GY, V[:, 0], V[:, 1]); nn = np.sqrt(1 + gx * gx + gy * gy)
    return V, dict(kind=K.astype(np.int32), sv=np.stack([Sz, Sz, Sz], 1), rot=R, gn=np.stack([-gx / nn, -gy / nn, 1 / nn], 1), tv=rng.normal(0, 0.06, len(V)))


# ---------------------------------------------------------------- the patchwork
def _thin(o, inside):
    """drop the points (an instancer) or the faces (fallen leaves) of o that lie inside a field"""
    me = o.data; faces = len(me.polygons) > 0
    if faces: co = np.array([p.center[:] for p in me.polygons])
    else: co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    if not len(co): return 0
    kill = inside(co[:, 0], co[:, 1])
    if not kill.any(): return 0
    bm = bmesh.new(); bm.from_mesh(me); seq = bm.faces if faces else bm.verts; seq.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[seq[i] for i in np.nonzero(kill)[0]], context="FACES" if faces else "VERTS"); bm.to_mesh(me); bm.free(); me.update()
    return int(kill.sum())


def fields(g, areas=(), polygons=(), kinds=None, season=None, seed=1, margin=2.0, keep_off=(), clear=(), stream=8.0, slope=(12.0, 19.0),
           forest=0.35, lenses=None, near=26.0, fall=9.0, stacks=(), name="tg_fields"):
    """the patchwork + a film's own fields on the ground g (see the module docstring). -> [field mesh, near instancer,
    haystack objects]"""
    t = g["terrain"]; season = season or t["season"]; s = seasons.SEASONS[season]; rnd = random.Random(seed); rng = np.random.default_rng(seed)
    kinds = dict(kinds or s["field_kinds"]); winter = season == "winter" or bool(s.get("field_snow"))
    G = _Ground(g); kc = dict(clear=dict(stream=stream, slope=slope[1], forest=forest, keep_off=list(keep_off)), winter=winter, edge=margin / 2)
    meadowy = {k: w for k, w in kinds.items() if k in ("hay", "pasture")} or {"pasture": 1.0}      # what a slope past slope[0] may carry (hay meadows, pasture: knowledge, Cart 46's hillside fields)
    fl = []
    for pts, kind, ang in polygons:      # a film's own fields first
        p = _ccw(pts)
        if len(p) >= 3: fl.append(dict(poly=p, kind=kind, angle=ang, own=True))
    own = [f["poly"] for f in fl]
    kl, kw = list(kinds), [kinds[k] for k in kinds]
    for ai, ar in enumerate(areas):
        ar = ar if isinstance(ar, dict) else dict(pts=ar)
        cells = _parcels(ar["pts"], ar.get("size", (80.0, 50.0)), ar.get("angle", 0.0), rnd, ar.get("lane", 6.0))
        nb = _adj(cells); got = {}; rim = _edges(_ccw(ar["pts"]))
        for si, poly in enumerate(cells):
            cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
            a = np.array(poly)
            if any((c - (a[:, 0] * nx + a[:, 1] * ny)).min() < 1.0 for nx, ny, c in rim) and rnd.random() < ar.get("ragged", 0.3): continue      # the area's outline made of field edges, never a ruler
            gx_, gy_ = np.meshgrid(np.linspace(a[:, 0].min(), a[:, 0].max(), 9), np.linspace(a[:, 1].min(), a[:, 1].max(), 9))
            X, Y = gx_.ravel(), gy_.ravel(); X, Y = X[_edge_d(poly, X, Y) > 0], Y[_edge_d(poly, X, Y) > 0]
            X, Y = np.concatenate([X, a[:, 0]]), np.concatenate([Y, a[:, 1]])
            if any((np.hypot(X - kx, Y - ky) < kr).any() for kx, ky, kr in list(clear) + list(keep_off)): continue      # a stage / a prop: no field touches it (never an arc cut)
            if any((_edge_d(o, X, Y) > -1.0).any() for o in own): continue      # a film's own field wins
            if (G.clear(X, Y, **kc["clear"]) > 0).mean() < ar.get("fill", 0.5): continue      # mostly forest / road / stream / steep: no field
            p = poly
            # its kind: weighted, never the same as a neighbour already given one (where avoidable)
            taken = {got[j] for j in nb.get(si, ()) if j in got}
            steep = float(np.mean(GR._bilin(G.xs, G.ys, G.S, X, Y))) > slope[0]
            kl_, kw_ = (list(meadowy), list(meadowy.values())) if steep else (kl, kw)
            for _ in range(6):
                k = rnd.choices(kl_, kw_)[0]
                if k not in taken: break
            got[si] = k
            # rows along the long axis (Cart 43.6), ploughing along the contour where the field lies on a slope
            u = a - a.mean(0); ev, evec = np.linalg.eigh(u.T @ u); ax = evec[:, 1]; ang = math.degrees(math.atan2(ax[1], ax[0]))
            if k in ("plough", "shoot"):
                gx = GR._bilin(G.xs, G.ys, G.GX, np.array([cx]), np.array([cy]))[0]; gy = GR._bilin(G.xs, G.ys, G.GY, np.array([cx]), np.array([cy]))[0]
                if math.hypot(gx, gy) > 0.05: ang = math.degrees(math.atan2(gx, -gy))      # perpendicular to the fall line
            fl.append(dict(poly=p, kind=k, angle=ang, own=False))
    for f in fl:
        if f["angle"] is None:
            a = np.array(f["poly"]); u = a - a.mean(0); ev, evec = np.linalg.eigh(u.T @ u); f["angle"] = math.degrees(math.atan2(evec[1, 1], evec[0, 1]))
    # THE MESH
    Vs, Fs, FK, FA, FR, FE, off = [], [], [], [], [], [], 0
    for f in fl:
        V, F = _piece(G, f["poly"])
        if not len(F): continue
        Vs.append(V); Fs += [[i + off for i in q] for q in F]; off += len(V)
        FK += [KINDS.index(f["kind"])] * len(F); FA += [math.radians(f["angle"])] * len(F); FR += [rnd.random()] * len(F)
        FE.append(_edge_d(f["poly"], V[:, 0], V[:, 1]))
    V = np.concatenate(Vs); FE = np.concatenate(FE)
    FC = G.clear(V[:, 0], V[:, 1], **kc["clear"])
    V[:, 2] += LIFT[0] + LIFT[1] * np.maximum(0.0, np.hypot(V[:, 0], V[:, 1]) - LIFT[2])
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], Fs)
    for nm, dom, typ, vals in (("fk", "FACE", "INT", FK), ("fa", "FACE", "FLOAT", FA), ("fr", "FACE", "FLOAT", FR), ("fe", "POINT", "FLOAT", FE), ("fc", "POINT", "FLOAT", FC)):
        me.attributes.new(nm, typ, dom).data.foreach_set("value", np.asarray(vals, dtype=np.int32 if typ == "INT" else np.float32))
    for p in me.polygons: p.use_smooth = True
    present = [k for k in KINDS if any(f["kind"] == k for f in fl)]
    me.materials.append(field_mat(f"{name}_{season}", s, present, margin / 2))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
    made = [o]
    # THE MEADOW + FOREST out of the fields (pasture keeps both: it is the meadow)
    polys = [f["poly"] for f in fl]; nonpast = np.array([f["kind"] != "pasture" for f in fl])
    def inside(X, Y):      # deep inside a non-pasture field (a tree ON the margin strip stays: tree rows along some edges)
        w, ed = _which(polys, X, Y); hit = (w >= 0) & (ed > margin * 0.75)
        hit[hit] = nonpast[w[hit]]
        if hit.any(): hit[hit] = G.clear(X[hit], Y[hit], **kc["clear"]) > -0.4
        return hit
    gone = {}
    for ob in [x for x in bpy.context.scene.objects if x.name.startswith("tg_meadow") and x.type == "MESH"] + [bpy.context.scene.objects.get("tg_forest")]:
        if ob is not None: gone[ob.name] = _thin(ob, inside)
    # NEAR GEOMETRY
    near_o = None
    if lenses:
        r_ = _near(G, fl, lenses, near, fall, kc, rng)
        if r_:
            near_o = _inst(name + "_near", _proto_coll(season, s, present), *r_); made.append(near_o)
    made += place_stacks(g, stacks, name)
    t["fields"] = json.dumps([dict(pts=[list(map(float, q)) for q in f["poly"]], kind=f["kind"], angle=float(f["angle"]), margin=margin / 2) for f in fl])      # margin = the drawn strip inside each edge (piece 10's hedges sit on the edge line)
    print("FIELDS", season, len(fl), "fields", {k: sum(f["kind"] == k for f in fl) for k in present}, "faces", len(Fs), "thinned", gone,
          "near pts", 0 if near_o is None else len(near_o.data.vertices))
    return made


def place_stacks(g, stacks, name="tg_fields"):
    """the APPROVED haystack.py placed (never edited): stacks = [(x, y, "rick" | "stook", rot)] on the field surface"""
    if not stacks: return []
    import haystack as HS; importlib.reload(HS)
    for nm, v in (("SIDE", ("#bfae84", "#928260", "#57493a")), ("FRESH", ("#d4b468", "#ac8a44", "#6a5026"))):      # BUG in the approved haystack.py (line 47): SIDE / FRESH sit inside the CAP line's comment; a reload kept them from an older load, a fresh Blender has none. The file's own values, set at run time only (the file stays untouched: the user's call)
        if not hasattr(HS, nm): setattr(HS, nm, v)
    G = _Ground(g); out = []
    for i, (x, y, kind, rot) in enumerate(stacks):
        z = float(G.z(np.array([x]), np.array([y]))[0]) + LIFT[0] + LIFT[1] * max(0.0, math.hypot(x, y) - LIFT[2])
        out += HS.haystack(kind, seed=int(abs(x * 7 + y * 3)) % 97, at=(x, y, z), rot=rot, name=f"{name}_{kind}{i}")
    return out


def field_at(g, kind, near=(0.0, 0.0)):
    """the centre of the field of `kind` nearest `near` (for placing haystacks), or None"""
    best = None
    for f in json.loads(g["terrain"].get("fields") or "[]"):
        if f["kind"] != kind: continue
        a = np.array(f["pts"]); c = a.mean(0); dd = math.hypot(c[0] - near[0], c[1] - near[1])
        if best is None or dd < best[0]: best = (dd, (float(c[0]), float(c[1])))
    return best and best[1]


# ---------------------------------------------------------------- the demo (on pieces 1-5)
# The patchwork lies on the valley floor in front of the facing ridge (east + west of the stage), on its lower slopes up
# to the forest edge, and along the away-valley's floor; the stage zone stays meadow; ONE field beside the road in front
# of the stage (the wide lens's foreground: wheat / stubble / ploughed / snow by season).
FAR = (40.0, 26.0)      # fix round: where the patchwork is seen far off, fields at the ref's scale (Cart 3.3: 20-40 m; 90 m blocks read as pale stripes)
AREAS = [dict(pts=[(34.0, -330.0), (480.0, -330.0), (480.0, -150.0), (34.0, -150.0)], angle=4.0, size=(92.0, 50.0)),       # east floor, the high lens's foreground: big fields
         dict(pts=[(34.0, -150.0), (480.0, -150.0), (480.0, 95.0), (34.0, 90.0)], angle=4.0, size=FAR),                       # east floor far + the ridge's foot: small fields
         dict(pts=[(-350.0, -330.0), (-34.0, -330.0), (-34.0, -150.0), (-350.0, -150.0)], angle=-6.0, size=(88.0, 48.0)),
         dict(pts=[(-350.0, -150.0), (-34.0, -150.0), (-34.0, 90.0), (-180.0, 120.0), (-350.0, 120.0)], angle=-6.0, size=FAR),      # west floor far + the mouth of the away valley
         dict(pts=[(-345.0, 120.0), (-180.0, 120.0), (-175.0, 460.0), (-345.0, 460.0)], angle=88.0, size=FAR, lane=0.0, fill=0.3),      # the away valley: floor + lower sides (hay / pasture on the steep parts); stops under the valley lens's crown box (y > ~470)
         dict(pts=[(-34.0, -330.0), (34.0, -330.0), (34.0, -36.0), (-34.0, -36.0)], angle=90.0, size=(70.0, 44.0), lane=0.0)]      # south of the stage, either side of the road
NEAR_FIELD = [(4.3, 2.4), (26.0, 3.6), (28.0, -27.0), (4.0, -28.0)]      # right of the road, in front of the stage
NEAR_KIND = dict(summer="ripe", autumn="stubble", spring="shoot", winter="stubble")
CLEAR = [(0.0, 10.0, 34.0)]      # the stage zone (people, road, path, banks, ditch): meadow
STACKS = False      # the demo's haystacks (rick on a hay field, stooks on the near stubble): see demo()
LENSES = [(10.0, -24.0, -0.155, 0.988, 34.0)]      # the wide lens (its foreground = the near field)
try:
    VIEWS = list(GR.VIEWS) + [("high", (60.0, -300.0, 120.0), (110.0, -10.0, 0.0), 30)]      # Cart 43.6: the patchwork from ~120 m up, ~22 deg down, the valley + forest at the top
except Exception: VIEWS = None


def demo(season="summer"):
    """for show_terrain.py: piece 5's demo place + the patchwork + the near field (+ a rick on a hay field in summer,
    stooks on the near stubble in autumn)"""
    import importlib; importlib.reload(GR)
    objs = GR.demo(season); g = objs[0]
    made = fields(g, areas=AREAS, polygons=[(NEAR_FIELD, NEAR_KIND[season], 90.0)], season=season, seed=6, clear=CLEAR, keep_off=GR.FEET, lenses=LENSES, forest=None)
    st = []
    if not STACKS: return objs + made      # 2026-12-05: drawing the approved rick in RENDERED took a fresh Blender from 5 to 29 GB in 20 s (two crashes): off until its owner checks haystack.py
    if season == "summer":
        c = field_at(g, "hay", (60.0, -60.0))
        if c: st.append((c[0], c[1], "rick", 0.6))
    if season == "autumn":
        st += [(9.0, -9.0, "stook", 0.3), (13.5, -4.5, "stook", -0.5), (18.0, -13.0, "stook", 1.0)]
    return objs + made + place_stacks(g, st)

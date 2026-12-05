"""TERRAIN 9: ROCKS, OUTCROPS, CLIFFS ON SLOPES (step 5, the world kit; overnight run 2026-12-05, the raised bar).
PLACES the approved rocks (assets/objects/rocks.py: rock(), its materials _mat / _klass, its LINE, its _tufts): never edits
them. Named rocks_place so it never shadows objects/rocks.py on sys.path.
    import field_ground as FG, rocks_place as RP
    g = ...                                                    # pieces 1-8 first (z_at follows the road bed + the water cut)
    RP.scatter(g, lenses=[(x, y), ...], density=1.0, seed=9)    -> placements (singles, boulders, field-corner piles, bank stones)
    RP.outcrop(g, centre=(x, y), radius=7.0, rows=4, size=(1.4, 3.2), dip=24.0, seed=3)   -> placements
    RP.cliff(g, path=[(x, y), ...], height=14.0, depth=7.0, strata=2.6, dip=8.0, seed=9, season=None)  -> (objects, scree, tops)
    RP.place(g, placements, season=None, lenses=...)           -> the instancers (rocks, their lines near, winter caps) + tufts / leaves
    RP.build(g, season)                                         -> the demo's whole piece on g (all of the above)
  every rock = an INSTANCE of 13 prototypes made once by rocks.rock() (boulder 1.0 m x6, mid 0.3 m x4, stone 0.1 m x3),
  Geometry Nodes Instance on Points from ONE point cloud (scale / turn / tilt per point), never thousands of meshes.

FEATURE LIST (refs: terrain/ref/FEATURES_rocks.md, frames terrain/ref/rocks/, 4x; the green-world refs have NO outcrop on a
meadow slope, no winter rock, no scree under a grey cliff: knowledge in the house style, said plainly):
  [1] SINGLES where real land has them: more on steep slopes (7-22 deg ramp), ridge shoulders (convex ground), the forest edge
      (forest density 0.1-0.6), field corners (a PILE of field stones in the margin: the plough's clearance cairn), along the
      stream bank tops; few on flat meadow; NONE on the road bed + verge, inside fields, in the stream channel / pond, under
      the people, on tree trunks (piece 7 trees + piece 2 forest points).
  [2] SIZES pebble 3 cm -> car-sized 3.5 m (many small, few big; bigger on the steep), small stones gathered near the big
      ones; each SUNK (rock()'s 10-20 % + 8 % more, the downhill side meets the ground), tilted half-way to the slope.
  [3] GRASS TUFTS packed round the foot (rocks._tufts + parts.meadow, the season's blades) near the lenses; MOSS on the
      north / shade side + tops (rocks.py's own _moss, world-normal based: rotation never moves it).
  [4] OUTCROPS (mine_19.5 strata, knowledge for a green slope): big broken slabs breaking out of a slope in 3-5 LAYERS
      along the contour, all tilted the same way (the strata dip into the hill), stepping up the slope, gaps of grass
      between (the tufts run up between them), a rubble apron of mids / stones below.
  [5] CLIFF (mine_19.5): a broken face rising straight out of the slope: STEPPED LEDGES on a diagonal (tilted strata: a lit
      shelf + a dark riser each), a batter, FISSURES every 3-6 m, a ragged top edge, towers + notches along it; the
      approved boulder material (rocks._mat, object-scaled x4 so its grain / moss read at cliff size), a thin own-colour
      line (rocks.LINE); SCREE at its foot (a talus apron: big blocks roll farthest); TREES on top (piece 7's plant():
      pines / spruce / birch on the top surface).
  [6] SEASONS: summer as built; autumn = leaves caught at the rock + cliff feet; winter = snow CAPS on the tops (separate
      objects on the up-facing faces, piece 7's snow material), the faces a step darker + cooler under them (rk_wet
      "all"), small stones + most scree BURIED; spring = wet DARK STREAKS down the cliff faces (rk_wet "streak": a
      see-through overlay that darkens what is under it). The approved rock objects are never edited.
  [7] NEAR = geometry, FAR = the same low protos thinning out (no line past LINE_D: it is under a pixel there).
MEASURED 2026-12-05 (show_terrain.py's build half + own grab loop, preset "clear" as-is, grabs rocks_ours/; WORLD-HAZE DIAGNOSTIC
rocks_ours/diag_world/ = haze 60-700 m 0.6, edge_k 0.9 in memory only; new lens "rocks" = cliff A from the meadow below;
richness LC = mean |luma - 3x3 blur| x 1000, ED = % (Sobel / 4) > 0.1, refs resized to our 367 x 652 grab; sheet rocks_check.jpg):
  cliff face (diag) #83714f / #aa9b81 / #b8aa92 vs mine_19.5 #4d413e / #b0927f / #cbab94 (mid on value; ours grey-beige = the
  approved chalk tones, the ref pinker; our shade far lighter: shallow fissures); cliff + scree LC/ED 27/18 vs mine_19.5 24/21;
  boulder at the feet 37/30 vs mine_11.5 rubble 49/46 (ours grass-filled); crag in the wide 47/39 vs mine_19.5 ledges 19/16.
  Counts (summer): ~2360 rock instances from 13 protos (+570 line instances, winter +1300 caps), 2 cliffs 810 / 2021 verts,
  ~300 near rocks tufted (~230k blade faces), 8 cliff-top trees. Regressions vs water_ours: 0.1-1.4 % px (winter stage /
  wide 2.3-2.4 %: the capped rocks), all from the added rocks / cliffs / the forest points cleared under them. look_check
  68 flags on 26 stills (piece 8: 58 on 22), the same kinds. Memory peak 9.6 GB, calls <= 53 s, no crash.
FIX ROUND (lead, 3 offs): cliff = blocks between cut crevices, own heights (broken skyline), own turned planes, near-vertical
beds with undercuts, a level top, 16 m, trees at its foot; face crop (diag) #433a26 / #ad9f85 / #b8ab92 vs mine_19.5 #5a594f /
#b09784 / #cfae96, cliff + scree LC/ED 31/21 vs 24/21; winter = thick soft snow pads (_pad_mesh); outcrop 1 moved to a spot the
wide lens sees clear (ray-cast), 2.8-4.8 m slabs; regressions stage / wide 0.8-1.3 % (winter 3.1-3.2 %); look_check 69 / 26.
(r1 text below kept for the record)
LEFT (said plainly): the 4 outcrops are built but hardly read in stage / wide / valley (trees, the oak and the near meadow
hide them; they need a lens or a new spot per film); the cliff's fissures are shallow (its shade a step too light vs
mine_19.5's dark cracks); the cliff colour is the approved rocks.py chalk (greyer than the ref); cliff B is small in the
valley lens and the as-is haze washes it (END light pass); moss specks too fine to read past ~10 m; spring streaks subtle;
no ref for winter / spring / autumn rock, an outcrop on a green slope or a grey scree (knowledge).
"""
import importlib, json, math, os, random, sys
import bpy, bmesh, numpy as np
from mathutils import Vector, Quaternion, Euler, noise as MN

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "objects"), os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import seasons
import rocks as RK      # the APPROVED object file (objects/rocks.py): import and call, never edit
import parts as P
from cl_lib import hx4

TAG = "tg_rk9"
PROTOS = [("boulder", 1.0, "broken", 3), ("boulder", 1.0, "broken", 11), ("boulder", 1.0, "broken", 17), ("boulder", 1.0, "broken", 29),
          ("boulder", 1.0, "round", 5), ("boulder", 1.0, "round", 23),
          ("mid", 0.3, "broken", 7), ("mid", 0.3, "broken", 13), ("mid", 0.3, "broken", 19), ("mid", 0.3, "round", 31),
          ("stone", 0.1, "broken", 37), ("stone", 0.1, "broken", 41), ("stone", 0.1, "round", 43)]
CLS = {c: [i for i, p in enumerate(PROTOS) if p[0] == c] for c in ("boulder", "mid", "stone")}
LINE_D = 70.0      # m from the nearest lens: the line instances stop (sub-pixel past it)
TUFT_D = 32.0      # m: grass tufts round the feet only this near a lens
LEAF_D = 32.0
KS = 4.0           # the cliff's object scale: the boulder material's grain / moss / dirt band read at cliff size


def _smooth(x): x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- the ground (piece 1-8's mesh, sampled fast)
class _Ground:
    def __init__(s, g):
        import grass as GR
        s.g, s.GR = g, GR; s.xs, s.ys, s.Z = GR._grid(g)
        fa = g.data.attributes.get("forest"); s.F = np.zeros_like(s.Z)
        if fa:
            fv = np.empty(len(g.data.vertices), np.float32); fa.data.foreach_get("value", fv); s.F = fv.reshape(s.Z.shape)

    def z(s, X, Y): return s.GR._bilin(s.xs, s.ys, s.Z, np.asarray(X, float), np.asarray(Y, float))
    def forest(s, X, Y): return s.GR._bilin(s.xs, s.ys, s.F, np.asarray(X, float), np.asarray(Y, float))

    def grad(s, X, Y, h=2.0):
        X, Y = np.asarray(X, float), np.asarray(Y, float)
        return (s.z(X + h, Y) - s.z(X - h, Y)) / (2 * h), (s.z(X, Y + h) - s.z(X, Y - h)) / (2 * h)

    def slope(s, X, Y, h=3.0):
        gx, gy = s.grad(X, Y, h); return np.degrees(np.arctan(np.hypot(gx, gy)))

    def shoulder(s, X, Y, h=7.0):      # convex ground: higher than the mean round it (crests, ridge shoulders)
        X, Y = np.asarray(X, float), np.asarray(Y, float)
        m = (s.z(X + h, Y) + s.z(X - h, Y) + s.z(X, Y + h) + s.z(X, Y - h)) / 4.0
        return np.clip((s.z(X, Y) - m) / 0.5, 0.0, 1.0)


_KC = {}


def _keep_cache(g):
    """the keep-offs of g, read once per build (roads, water, trees, the forest's trunk points, field outlines + boxes)"""
    import trees as TR, grass as GR
    if _KC.get("g") == g.name and _KC.get("stamp") == len(g["terrain"].get("trees") or ""): return _KC
    t = g["terrain"]; _KC.clear(); _KC.update(g=g.name, stamp=len(t.get("trees") or ""))
    _KC["roads"] = [(np.array([r["x"], r["y"]]).T, float(np.median(r["h"])) + GR.VERGE_W.get(r["kind"], 0.6) + 0.3) for r in json.loads(t.get("roads") or "[]")]
    wl = json.loads(t.get("water") or '{"streams": [], "ponds": []}')
    _KC["streams"] = [(np.array([st["x"], st["y"]]).T, float(np.max(st["W"])) + float(np.median(st["B"])) + 0.25) for st in wl.get("streams", [])]
    _KC["ponds"] = [(p["c"][0], p["c"][1], max(p["a"], p["b"]) + p.get("B", 1.3) + 0.6) for p in wl.get("ponds", [])]
    tr = json.loads(t.get("trees") or "[]"); _KC["trunks"] = np.array([[q["x"], q["y"]] for q in tr]) if tr else np.zeros((0, 2))
    fo = bpy.context.scene.objects.get("tg_forest"); kd = None
    if fo is not None and len(fo.data.vertices):
        from mathutils.kdtree import KDTree
        kd = KDTree(len(fo.data.vertices))
        for i, v in enumerate(fo.data.vertices): kd.insert((v.co.x, v.co.y, 0.0), i)
        kd.balance()
    _KC["kd"] = kd
    _KC["fields"] = [(f["pts"], np.array(f["pts"] + [f["pts"][0]]), min(q[0] for q in f["pts"]), min(q[1] for q in f["pts"]), max(q[0] for q in f["pts"]), max(q[1] for q in f["pts"]), f.get("margin", 1.0)) for f in json.loads(t.get("fields") or "[]")]
    return _KC


def _keep_mask(g, X, Y, R, feet=()):
    """True where a rock of radius R may stand: off the road bed + verge, out of the fields (their margin allowed), out of
    the stream channel + bank face and the pond, off the people and tree trunks"""
    import trees as TR, grass as GR
    K = _keep_cache(g); X, Y = np.atleast_1d(np.asarray(X, float)), np.atleast_1d(np.asarray(Y, float)); R = np.broadcast_to(np.asarray(R, float), X.shape)
    ok = np.ones(len(X), bool)
    for xy, w in K["roads"]: ok &= TR._seg_d(X, Y, xy) > w + R
    for xy, w in K["streams"]: ok &= TR._seg_d(X, Y, xy) > w + R * 0.5
    for px, py, w in K["ponds"]: ok &= np.hypot(X - px, Y - py) > w + R
    for kx, ky, kr in list(feet) + list(GR.FEET): ok &= np.hypot(X - kx, Y - ky) > kr + 0.9 + R
    for tx, ty in K["trunks"]: ok &= np.hypot(X - tx, Y - ty) > 0.9 + R
    for i in np.nonzero(ok)[0]:
        x, y = float(X[i]), float(Y[i])
        if K["kd"] is not None and K["kd"].find((x, y, 0.0))[2] < 1.2 + R[i]: ok[i] = False; continue
        for pts, closed, a0, b0, a1, b1, m in K["fields"]:
            if a0 <= x <= a1 and b0 <= y <= b1 and TR._inpoly(x, y, pts) and TR._seg_d(np.array([x]), np.array([y]), closed)[0] > m * 0.85:
                ok[i] = False; break
    return ok


def _lens_d(lenses, X, Y):
    if not lenses: return np.zeros(len(X))
    return np.min([np.hypot(X - lx, Y - ly) for lx, ly in lenses], axis=0)


# ---------------------------------------------------------------- placements
def _rec(x, y, z, p, sv, q, foot):
    e = q.to_euler("XYZ"); return dict(x=float(x), y=float(y), z=float(z), p=int(p), sv=tuple(float(v) for v in sv), rot=(e.x, e.y, e.z), foot=float(foot))


def _tilt_q(gx, gy, k, yaw):
    n = Vector((-gx * k, -gy * k, 1.0)).normalized()
    return Vector((0.0, 0.0, 1.0)).rotation_difference(n) @ Euler((0.0, 0.0, yaw)).to_quaternion()


def _single(G, x, y, size, cls, rnd, sink=0.08, kind=None):
    pool = [i for i in CLS[cls] if kind is None or PROTOS[i][2] == kind] or CLS[cls]
    p = rnd.choice(pool); k = size / PROTOS[p][1]; sv = (k * rnd.uniform(0.9, 1.1), k * rnd.uniform(0.9, 1.1), k * rnd.uniform(0.85, 1.1))
    gx, gy = G.grad([x], [y], max(0.3, size * 0.4)); gx, gy = float(gx[0]), float(gy[0])
    r = size * 0.35; zs = G.z([x, x + r, x - r, x, x], [y, y, y, y + r, y - r])
    return _rec(x, y, float(zs.min()) - sink * size * 0.6, p, sv, _tilt_q(gx, gy, rnd.uniform(0.35, 0.65), rnd.uniform(0, 6.283)), size)


def scatter(g, lenses, density=1.0, seed=9, near=40.0, mid=180.0, far=480.0, region=(-430.0, -130.0, 430.0, 720.0), extra=()):
    """single rocks + boulders over the land, field-corner piles, stream-bank stones. lenses = the GROUND lenses' (x, y)
    (near tier round each); extra = [(x, y, r, k)] more mid-tier candidates round a high lens's ground (the valley)."""
    G = _Ground(g); rnd = random.Random(seed); npr = np.random.default_rng(seed)
    C = []
    for lx, ly in lenses:      # near tier: dense round each ground lens
        n = int(0.05 * math.pi * near * near * density); a = npr.uniform(0, 2 * np.pi, n); r = near * np.sqrt(npr.uniform(0, 1, n))
        C.append(np.c_[lx + r * np.cos(a), ly + r * np.sin(a)])
    x0, y0, x1, y1 = region
    for dens, box in ((0.004, (-200, -90, 200, 270)), (0.0008, region)):
        bx0, by0, bx1, by1 = box; n = int(dens * (bx1 - bx0) * (by1 - by0) * density)
        C.append(np.c_[npr.uniform(bx0, bx1, n), npr.uniform(by0, by1, n)])
    for ex, ey, er, ek in extra:
        n = int(0.003 * math.pi * er * er * ek * density); a = npr.uniform(0, 2 * np.pi, n); r = er * np.sqrt(npr.uniform(0, 1, n))
        C.append(np.c_[ex + r * np.cos(a), ey + r * np.sin(a)])
    C = np.concatenate(C); X, Y = C[:, 0], C[:, 1]
    D = _lens_d(lenses, X, Y); ex_d = np.min([np.hypot(X - ex, Y - ey) - er for ex, ey, er, ek in extra], axis=0) if extra else np.full(len(X), 1e9)
    sl = G.slope(X, Y); steep = _smooth((sl - 7.0) / 15.0); sh = G.shoulder(X, Y) * _smooth((sl - 4.0) / 6.0)
    fo = G.forest(X, Y); edge = np.clip(1.0 - np.abs(fo - 0.32) / 0.28, 0.0, 1.0)
    w = np.clip(0.1 + 1.5 * steep + 1.1 * sh + 0.9 * edge, 0.0, 1.0)
    tier = np.where(D < near, 0, np.where((D < mid) | (ex_d < 0), 1, 2)); keep = (npr.uniform(0, 1, len(X)) < w) & ((tier < 2) | (np.minimum(D, ex_d) < far))
    keep &= (tier < 2) | (steep > 0.25) | (sh > 0.3) | (edge > 0.4)      # far: only where rocks belong, never a dotted plain
    X, Y, D, tier, steep = X[keep], Y[keep], D[keep], tier[keep], steep[keep]
    size = np.empty(len(X)); u = npr.uniform(0, 1, len(X))
    for i in range(len(X)):
        if tier[i] == 0: size[i] = rnd.uniform(0.45, 1.5) * (1 + 0.7 * steep[i]) if u[i] < 0.14 else rnd.uniform(0.15, 0.4) if u[i] < 0.42 else rnd.uniform(0.03, 0.14)
        elif tier[i] == 1: size[i] = rnd.uniform(0.5, 1.8) * (1 + 0.9 * steep[i]) if u[i] < 0.7 else rnd.uniform(0.25, 0.45)
        else: size[i] = rnd.uniform(1.0, 2.4) * (1 + 0.6 * steep[i])
    size = np.minimum(size, 3.6)
    ok = _keep_mask(g, X, Y, size * 0.5) & (_lens_d(lenses, X, Y) > 3.0 + size)      # never a rock in the lens's lap
    out, placed = [], {}
    def free(x, y, s):
        cx, cy = int(x // 4), int(y // 4)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for px, py, ps in placed.get((cx + i, cy + j), ()):
                    if math.hypot(x - px, y - py) < (s + ps) * 0.55: return False
        return True
    def put(x, y, s): placed.setdefault((int(x // 4), int(y // 4)), []).append((x, y, s))
    big = []
    for i in np.argsort(-size):      # big first, small ones gather round them (as the plough leaves them)
        if not ok[i]: continue
        x, y, s = float(X[i]), float(Y[i]), float(size[i])
        if s < 0.15 and big and rnd.random() < 0.6:
            bx, by, bs = rnd.choice(big); a = rnd.uniform(0, 6.283); d = bs * 0.5 + rnd.uniform(0.05, 0.9)
            x, y = bx + d * math.cos(a), by + d * math.sin(a)
            if not _keep_mask(g, np.array([x]), np.array([y]), s * 0.5)[0]: continue
        if not free(x, y, s): continue
        put(x, y, s); cls = "boulder" if s >= 0.4 else "mid" if s >= 0.15 else "stone"
        out.append(_single(G, x, y, s, cls, rnd))
        if s >= 0.4 and D[i] < near: big.append((x, y, s))
    out += _corner_piles(g, G, lenses, rnd, free, put) + _bank_stones(g, G, lenses, rnd, free, put)
    print("ROCKS9 scatter", len(out), "near", int((tier == 0).sum()), "candidates kept", int(keep.sum()))
    return out


def _corner_piles(g, G, lenses, rnd, free, put, reach=170.0, share=0.4):
    """field stones piled in a field's margin at a corner (1 corner in ~3 in reach of a lens)"""
    out = []
    for f in json.loads(g["terrain"].get("fields") or "[]"):
        p = f["pts"]; n = len(p); m = f.get("margin", 1.0)
        for j in range(n):
            c = np.array(p[j]); a, b = np.array(p[j - 1]) - c, np.array(p[(j + 1) % n]) - c
            if _lens_d(lenses, np.array([c[0]]), np.array([c[1]]))[0] > reach or rnd.random() > share: continue
            bis = a / (np.linalg.norm(a) + 1e-9) + b / (np.linalg.norm(b) + 1e-9); bis /= np.linalg.norm(bis) + 1e-9
            cx, cy = c + bis * m * 0.55; R = rnd.uniform(0.55, 1.0)
            if not _keep_mask(g, np.array([cx]), np.array([cy]), R * 0.6)[0] or not free(cx, cy, R): continue
            put(cx, cy, R * 1.6)
            for k in range(rnd.randint(7, 15)):
                aa = rnd.uniform(0, 6.283); rr = R * math.sqrt(rnd.random()); x, y = cx + rr * math.cos(aa), cy + rr * math.sin(aa)
                s = rnd.uniform(0.18, 0.55) * (1.25 - rr / R * 0.5); cls = "boulder" if s >= 0.4 else "mid"
                rec = _single(G, x, y, s, cls, rnd, sink=0.0); rec["z"] += (1.0 - rr / R) * R * 0.38      # heaped: the middle ones up on the others
                out.append(rec)
    return out


def _bank_stones(g, G, lenses, rnd, free, put, reach=120.0):
    """a few rounded stones + boulders on the stream's bank tops (the water's own stones stay as water.py put them)"""
    out = []
    for st in json.loads(g["terrain"].get("water") or '{"streams": []}').get("streams", []):
        X, Y, W, B = (np.array(st[k]) for k in ("x", "y", "W", "B"))
        d = _lens_d(lenses, X, Y)
        for i in range(1, len(X) - 1):
            if d[i] > reach or rnd.random() > 0.22: continue
            tx, ty = X[i + 1] - X[i - 1], Y[i + 1] - Y[i - 1]; l = math.hypot(tx, ty) or 1.0; nx, ny = -ty / l, tx / l
            sd = rnd.choice((1, -1)); off = W[i] + B[i] + rnd.uniform(0.35, 1.8); x, y = X[i] + sd * nx * off, Y[i] + sd * ny * off
            s = rnd.uniform(0.2, 0.9)
            if not _keep_mask(g, np.array([x]), np.array([y]), s * 0.5)[0] or not free(x, y, s): continue
            put(x, y, s); out.append(_single(G, x, y, s, "boulder" if s >= 0.4 else "mid", rnd, kind="round" if rnd.random() < 0.6 else None))
    return out


def outcrop(g, centre, radius=7.0, rows=4, size=(1.4, 3.2), dip=24.0, seed=3, apron=14, clear=True):
    """big broken slabs breaking out of the slope in layers along the contour (the strata dip into the hill), grass
    between them, a rubble apron below. -> placements"""
    G = _Ground(g); rnd = random.Random(seed); cx, cy = centre
    gx, gy = G.grad([cx], [cy], 6.0); gx, gy = float(gx[0]), float(gy[0]); gl = math.hypot(gx, gy) or 1e-6
    up = Vector((gx / gl, gy / gl, 0.0)); strike = Vector((-up.y, up.x, 0.0)); yaw = math.atan2(strike.y, strike.x)
    out, row_sp = [], (size[0] + size[1]) * 0.42
    for i in range(rows):
        half = radius * (1.0 - 0.45 * i / max(rows - 1, 1)) * rnd.uniform(0.8, 1.1); a = -half + rnd.uniform(-0.6, 0.4)
        while a < half:
            b = rnd.uniform(*size) * (1.0 - 0.25 * i / rows); L_ = b * rnd.uniform(1.3, 2.2)
            c = Vector((cx, cy, 0.0)) + strike * (a + L_ * 0.5) + up * (i * row_sp + rnd.uniform(-0.4, 0.4))
            k = 1.0 / PROTOS[CLS["boulder"][0]][1]; sv = (L_ * k, b * rnd.uniform(0.75, 1.05) * k, b * rnd.uniform(0.55, 0.85) * k)
            q = Quaternion(strike, math.radians(dip + rnd.uniform(-5, 5)))      # + = the slab tops face up the hill: the strata dip into it @ Euler((0.0, 0.0, yaw + rnd.uniform(-0.15, 0.15))).to_quaternion()
            zs = G.z([c.x, c.x + strike.x * L_ * 0.4, c.x - strike.x * L_ * 0.4], [c.y, c.y + strike.y * L_ * 0.4, c.y - strike.y * L_ * 0.4])
            p = rnd.choice([j for j in CLS["boulder"] if PROTOS[j][2] == "broken"])
            out.append(_rec(c.x, c.y, float(zs.min()) - sv[2] * 0.3, p, sv, q, max(L_, b)))
            a += L_ + rnd.uniform(0.3, 1.3)      # a gap of grass between the slabs
    for _ in range(apron):      # rubble below (downhill)
        a = rnd.uniform(-radius, radius); d = rnd.uniform(0.5, 4.0) + abs(rnd.gauss(0, 1.5)); s = rnd.uniform(0.12, 0.7) * (0.6 + d / 6)
        c = Vector((cx, cy, 0.0)) + strike * a - up * d
        out.append(_single(G, c.x, c.y, s, "boulder" if s >= 0.4 else "mid", rnd))
    if clear: _clear_forest_circle(cx, cy, radius + 2.5)      # first: the outcrop stands in its own clearing
    ok = _keep_mask(g, np.array([r["x"] for r in out]), np.array([r["y"] for r in out]), np.array([r["foot"] * 0.4 for r in out]))
    return [r for r, k in zip(out, ok) if k]


def _clear_forest_circle(cx, cy, r):
    """an outcrop stands in its own clearing: piece 2's forest points within r come out (this scene only)"""
    fo = bpy.context.scene.objects.get("tg_forest")
    if fo is None: return 0
    co = np.empty(len(fo.data.vertices) * 3); fo.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    idx = np.nonzero(np.hypot(co[:, 0] - cx, co[:, 1] - cy) < r)[0]
    if len(idx):
        bm = bmesh.new(); bm.from_mesh(fo.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in idx], context="VERTS"); bm.to_mesh(fo.data); bm.free(); fo.data.update()
    _KC.clear(); return len(idx)


# ---------------------------------------------------------------- the cliff
def _resample(pts, step):
    P_ = [Vector((p[0], p[1], 0.0)) for p in pts]; out = [P_[0]]; acc = 0.0
    for a, b in zip(P_[:-1], P_[1:]):
        L_ = (b - a).length; t = step - acc
        while t <= L_: out.append(a.lerp(b, t / L_)); t += step
        acc = L_ - (t - step)
    if (out[-1] - P_[-1]).length > step * 0.3: out.append(P_[-1])
    return out


def wet_mat(name, tint, amount, mode):
    """see-through overlay: where it covers, what is under it gets darker (a Transparent BSDF tinted = a multiply), wet
    streaks running down from the ledges ("streak") or the whole face ("all"); fades out with distance"""
    m = bpy.data.materials.new(name); m.surface_render_method = "BLENDED"; m.use_backface_culling = True; m.cycles.emission_sampling = "NONE"
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); tr = N.new("ShaderNodeBsdfTransparent"); L.new(tr.outputs[0], out.inputs["Surface"])
    cam = N.new("ShaderNodeCameraData"); fd = N.new("ShaderNodeMapRange"); fd.inputs["From Min"].default_value, fd.inputs["From Max"].default_value = 90.0, 320.0
    fd.inputs["To Min"].default_value, fd.inputs["To Max"].default_value = amount, 0.0; L.new(cam.outputs["View Distance"], fd.inputs["Value"]); fac = fd.outputs["Result"]
    if mode == "streak":
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (7.0, 7.0, 0.5)      # lint:ok  object space (x KS = world): streaks ~0.5 m wide, ~6-8 m long
        L.new(tc.outputs["Object"], mp.inputs["Vector"]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 3.0
        L.new(mp.outputs[0], nz.inputs["Vector"]); st = N.new("ShaderNodeMapRange"); st.inputs["From Min"].default_value, st.inputs["From Max"].default_value = 0.53, 0.6
        L.new(nz.outputs["Fac"], st.inputs["Value"]); mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(st.outputs["Result"], mm.inputs[0]); L.new(fac, mm.inputs[1]); fac = mm.outputs[0]
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(fac, mx.inputs[0]); mx.inputs[6].default_value = hx4("#ffffff"); mx.inputs[7].default_value = hx4(tint)
    L.new(mx.outputs[2], tr.inputs["Color"])
    return m


def _overlay(src, name, mat, pick, push):
    """a copy of src's faces that pick(normal_world) keeps, pushed `push` m along their normals (world), same transform"""
    bm = bmesh.new(); bm.from_mesh(src.data); bm.normal_update(); mw3 = src.matrix_world.to_3x3(); k = 1.0 / max(src.scale)
    dead = [f for f in bm.faces if not pick((mw3 @ f.normal).normalized())]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    res = bmesh.ops.split_edges(bm, edges=bm.edges[:]); bm.normal_update()
    for f in bm.faces:
        for v in f.verts: v.co += f.normal * push * k
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = src.matrix_world.copy()
    me.materials.append(mat); o.visible_shadow = False; o[TAG] = 1
    return o


def _pad_mesh(src_me, k, thick, name, nz_min=0.55, rim=0.45, lip=0.3, skirt=0.08):
    """SNOW PADS (lead: "thin white tape"): the up-facing faces of src_me raised `thick` m into a thick soft pad, its rim
    lower (rim x thick) and pushed out over the lip (a rounded overhanging edge), a skirt down to the rock so it never
    floats. k = the source object's uniform scale (pad sizes are world metres). -> mesh"""
    bm = bmesh.new(); bm.from_mesh(src_me); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < nz_min], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    up = Vector((0.0, 0.0, 1.0 / k)); bnd = [e for e in bm.edges if len(e.link_faces) == 1]
    out_d = {}
    for e in bnd:
        f = e.link_faces[0]; m_ = (e.verts[0].co + e.verts[1].co) / 2; d = m_ - f.calc_center_median(); d.z = 0.0
        for v in e.verts: out_d[v] = out_d.get(v, Vector()) + (d.normalized() if d.length > 1e-9 else Vector())
    orig = {v: v.co.copy() for v in bm.verts}
    for v in bm.verts:
        if v in out_d:
            dd = out_d[v]; dd = dd.normalized() if dd.length > 1e-9 else dd
            v.co = orig[v] + up * thick * rim + dd * (lip * thick / k)
        else: v.co = orig[v] + up * thick
    for e in bnd:
        a, b = e.verts; a2 = bm.verts.new(orig[a] - up * skirt); b2 = bm.verts.new(orig[b] - up * skirt)
        try: bm.faces.new((a, b, b2, a2))
        except ValueError: pass
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def cliff(g, path, height=14.0, depth=7.0, strata=2.6, dip=8.0, step=1.0, batter=0.04, fissure=(3.0, 6.5), seed=9, season=None,
          name="tg_cliff9", fam="chalk", scree=1.0, trees=4, clear=6.0):
    """a broken rock face rising out of the slope along `path` (its foot; the face looks downhill), towers + notches,
    stepped tilted ledges, fissures, a top that runs back into the hill; scree below, trees on top. -> (objects, scree
    placements, tree spots [(x, y, z)], info)"""
    import field_ground as FG
    G = _Ground(g); rnd = random.Random(seed); s = seasons.SEASONS[season or g["terrain"]["season"]]
    C = _resample(path, step); n = len(C)
    T = [(C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized() for i in range(n)]
    Nn = [Vector((-t.y, t.x, 0.0)) for t in T]
    mid = n // 2
    if G.z([C[mid].x + Nn[mid].x * 5], [C[mid].y + Nn[mid].y * 5])[0] > G.z([C[mid].x - Nn[mid].x * 5], [C[mid].y - Nn[mid].y * 5])[0]: Nn = [-v for v in Nn]      # out = downhill
    # FIX ROUND (lead: "a low rounded loaf"): BLOCKS between deep crevices, each its own height (a broken skyline of
    # tongues + notches), its own plane (a small turn: lit / mid / shade planes apart under the drawn light) and its own
    # stand-out; near-vertical BEDS 3-6 m stepping back with a dark UNDERCUT under each ledge; a level top (no dome).
    u = np.linspace(0, 1, n); env = _smooth(u / 0.14) * _smooth((1 - u) / 0.14)
    zb = np.array([FG.z_at(g, c.x, c.y) for c in C])
    blk = np.zeros(n, int); fis = np.zeros(n); k = 0; b = 0
    while k < n:
        w_ = max(2, int(rnd.uniform(*fissure) / step))
        blk[k:k + w_] = b; k += w_; b += 1
        if k < n - 1: fis[k] = rnd.uniform(2.0, 3.2); fis[max(k - 1, 0)] = max(fis[max(k - 1, 0)], 0.35); fis[min(k + 1, n - 1)] = 0.45
    nb = b + 1; hb = np.array([rnd.uniform(0.7, 1.08) for _ in range(nb)]); tb = np.array([rnd.uniform(-0.28, 0.28) for _ in range(nb)]); ob = np.array([rnd.uniform(-0.7, 0.5) for _ in range(nb)])
    sc_ = np.array([np.mean(np.nonzero(blk == q)[0]) if np.any(blk == q) else 0.0 for q in range(nb)])
    H = height * hb[blk] * env - 2.0 * (1 - env) ** 2 - 0.9 * np.minimum(fis, 1.0) * env
    RF, RT, RB = int(height / 0.45) + 6, 5, 5
    Y0 = n * step * abs(math.tan(math.radians(dip))) + 4.0; bnd = [0.0]
    while bnd[-1] < height + 2 * Y0 + 8: bnd.append(bnd[-1] + strata * rnd.uniform(0.9, 1.9))
    wk = [rnd.uniform(0.5, 1.4) * (1.0 if rnd.random() > 0.15 else 0.0) for _ in bnd]; cw = np.concatenate([[0.0], np.cumsum(wk)])
    def stair(y):      # step-back at height y: the beds below stepped back, a sharp shelf at each bed top, an undercut at each bed foot
        k = max(0, min(len(bnd) - 2, int(np.searchsorted(bnd, y)) - 1)); fr = (y - bnd[k]) / (bnd[k + 1] - bnd[k])
        return cw[k] + wk[k] * float(_smooth((fr - 0.94) / 0.06)) + 0.55 * (wk[k - 1] > 0 if k else 0) * float(_smooth(1.0 - fr / 0.2))
    Dd = depth * np.array([rnd.uniform(0.75, 1.15) for _ in range(n)])
    V, cols = [], []
    sv = [i * step for i in range(n)]
    for i in range(n):
        c, t, o_ = C[i], T[i], Nn[i]; col = []; q = blk[i]
        hs = np.linspace(-2.4, max(H[i], -1.0), RF); y0 = sv[i] * math.tan(math.radians(dip)) + Y0; st0 = stair(y0)
        plane = ob[q] + tb[q] * (i - sc_[q]) * step      # the block's own plane: turned a little, standing out or set back
        for h in hs:
            hp = max(h, 0.0); st = stair(hp + y0) - st0
            o = plane * min(1.0, hp / 1.0) - batter * hp - st - fis[i] * min(1.0, hp / 0.8) * float(_smooth((H[i] - hp) / 1.0) * 0.6 + 0.4)
            nz3 = Vector((c.x * 0.2, c.y * 0.2, h * 0.25)); o += 0.16 * MN.noise(nz3); tj = 0.1 * MN.noise(nz3 + Vector((7.1, 3.3, 1.9)))
            p = c + o_ * o + t * tj; col.append((p.x, p.y, zb[i] + h))
        p0 = Vector(col[-1][:2] + (0.0,)); ztop = col[-1][2]
        for r in range(1, RT + 1):      # a LEVEL top running back (r1 rose with the slope: a dome from below)
            w = r / RT; p = p0 - o_ * Dd[i] * w + t * 0.15 * MN.noise(Vector((p0.x, p0.y, r * 0.7)))
            col.append((p.x, p.y, ztop - 0.35 * w + 0.15 * MN.noise(Vector((p.x * 0.4, p.y * 0.4, 3.0)))))
        pb = Vector(col[-1][:2] + (0.0,)); zt = col[-1][2]; zg = FG.z_at(g, pb.x - o_.x * 1.5, pb.y - o_.y * 1.5) - 2.2
        for r in range(1, RB + 1):      # the back face down into the hill (mostly buried)
            w = r / RB; p = pb - o_ * (1.5 * w + 0.2 * MN.noise(Vector((pb.x, pb.y, r))))
            col.append((p.x, p.y, zt + (zg - zt) * w))
        cols.append(col)
    R_ = len(cols[0]); org = Vector((C[mid].x, C[mid].y, float(zb.min())))
    for col in cols:
        for p in col: V.append(tuple((Vector(p) - org) / KS))
    F = [(i * R_ + r, (i + 1) * R_ + r, (i + 1) * R_ + r + 1, i * R_ + r + 1) for i in range(n - 1) for r in range(R_ - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [False] * len(F))
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    fm = bm.faces[(mid * (R_ - 1)) + RF // 2]; fm.normal_update()
    if fm.normal.dot(Nn[mid]) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])      # the face looks out (downhill)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="SHORT_EDGE"); bm.to_mesh(me); bm.free()
    _clear_forest(C, Nn, [math.hypot(cols[i][RF + RT - 1][0] - C[i].x, cols[i][RF + RT - 1][1] - C[i].y) for i in range(n)], clear)
    mat = RK._mat(RK._klass(1.0), fam)      # the approved boulder material, as rocks.py makes it
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.location = org; o.scale = (KS, KS, KS); o[TAG] = 1
    bpy.context.view_layer.update()
    out = [o]
    for ln in P.shell([o], RK.LINE, thick=0.05): ln[TAG] = 1; out.append(ln)
    if s.get("rk_snow") and s.get("tree_snow"):
        import trees as TR
        pm = _pad_mesh(o.data, KS, 0.6, name + "_snow"); pm.materials.append(TR.snow_mat(f"tg_rk9_snow_{name}", s))
        po = bpy.data.objects.new(name + "_snow", pm); bpy.context.scene.collection.objects.link(po); po.matrix_world = o.matrix_world.copy(); po.visible_shadow = False; po[TAG] = 1; out.append(po)
    if s.get("rk_wet"):
        tint, amt, mode = s["rk_wet"]
        out.append(_overlay(o, name + "_wet", wet_mat(f"tg_rk9_wet_{name}", tint, amt, mode), lambda nw: nw.z < 0.6, 0.05))
    # scree: a talus apron below the face, big blocks rolled farthest; winter: mostly buried
    scr = []; bury = s.get("rk_bury", 0.0)
    for i in range(n):
        if H[i] < 1.5: continue
        for _ in range(int(H[i] * 0.55 * scree + rnd.random())):
            d = abs(rnd.gauss(0, 1)) * (0.22 * H[i] + 1.5) + 0.4; sz = 0.12 + 0.85 * rnd.random() ** 2 + 0.06 * d
            if bury and (sz < 0.45 or rnd.random() < bury * 0.5): continue
            pp = C[i] + Nn[i] * (d - 0.3) + T[i] * rnd.uniform(-0.5, 0.5) * step
            scr.append(_single(G, pp.x, pp.y, sz, "boulder" if sz >= 0.4 else "mid", rnd, kind="broken"))
    tops = []
    cand = [i for i in range(2, n - 2) if H[i] > height * 0.45]
    for i in rnd.sample(cand, min(trees, len(cand))):
        p = cols[i][RF - 1 + rnd.randint(2, RT - 1)]; tops.append((p[0], p[1], p[2]))
    print("CLIFF9", name, "cols", n, "verts", len(V), "max face", round(float(H.max()), 1), "scree", len(scr), "tops", len(tops))
    return out, scr, tops, dict(C=C, N=Nn, H=H, zb=zb, mid=mid)


def _clear_forest(C, Nn, back, front=2.5):
    """piece 2's forest trees standing inside the cliff mass come out (its point cloud in THIS scene; relief.py untouched)"""
    fo = bpy.context.scene.objects.get("tg_forest")
    if fo is None: return 0
    co = np.empty(len(fo.data.vertices) * 3); fo.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    dead = np.zeros(len(co), bool)
    for c, o_, b in zip(C, Nn, back):
        dx, dy = co[:, 0] - c.x, co[:, 1] - c.y; u = dx * o_.x + dy * o_.y; v = -dx * o_.y + dy * o_.x
        dead |= (u > -(b + 3.0)) & (u < front) & (np.abs(v) < 0.6)      # the mass + a clearing in front (the scree apron)
    idx = np.nonzero(dead)[0]
    if len(idx):
        bm = bmesh.new(); bm.from_mesh(fo.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in idx], context="VERTS"); bm.to_mesh(fo.data); bm.free(); fo.data.update()
    _KC.clear(); return len(idx)


# ---------------------------------------------------------------- build the instances
def _protos(season, s):
    """the 13 prototypes (rocks.rock(), the approved look) + their lines + (winter) their snow caps, in 3 collections"""
    sc = bpy.context.scene; made = {}
    for key in ("rocks", "lines", "caps"):
        c = bpy.data.collections.new(f"{TAG}_{key}"); sc.collection.children.link(c); made[key] = c
    snow = None
    if s.get("rk_snow") and s.get("tree_snow"):
        import trees as TR; snow = TR.snow_mat(f"tg_rk9_snow_{season}", s)
    lines, caps = {}, {}
    for i, (cls, size, kind, seed) in enumerate(PROTOS):
        objs = RK.rock(size, seed=seed, kind=kind, grass=False, name=f"rk9p_{i:02d}_{cls}")
        for o in objs:
            for c in o.users_collection: c.objects.unlink(o)
            o.location = (0.0, 0.0, -300.0); o.rotation_euler = (0.0, 0.0, 0.0); o[TAG] = 1
        r = objs[0]; r.name = f"rk9p_{i:02d}_{cls}"; made["rocks"].objects.link(r)
        if len(objs) > 1: objs[1].name = f"rk9l_{i:02d}"; made["lines"].objects.link(objs[1]); lines[i] = len(lines)
        if snow and cls != "stone":
            me = _pad_mesh(r.data, 1.0, 0.16 * size, f"rk9c_{i:02d}", nz_min=0.42, skirt=0.03 * size); me.materials.append(snow)      # fix round: a thick soft pad (was a 3.5 cm sheet)
            co = bpy.data.objects.new(f"rk9c_{i:02d}", me); co.location = (0.0, 0.0, -300.0); co[TAG] = 1; co.visible_shadow = False
            made["caps"].objects.link(co); caps[i] = len(caps)
    return made, lines, caps


def _instancer(name, coll, recs, index):
    sc = bpy.context.scene; me = bpy.data.meshes.new(name); me.from_pydata([(r["x"], r["y"], r["z"]) for r in recs], [], [])
    for nm, typ, dom, vals in (("kind", "INT", "value", [index(r) for r in recs]), ("sv", "FLOAT_VECTOR", "vector", [c for r in recs for c in r["sv"]]),
                               ("rot", "FLOAT_VECTOR", "vector", [c for r in recs for c in r["rot"]])):
        me.attributes.new(nm, typ, "POINT").data.foreach_set(dom, vals)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o[TAG] = 1
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links; gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    io = N.new("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
    def nat(nm, typ):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = nm; return a.outputs["Attribute"]
    er = N.new("FunctionNodeEulerToRotation"); L.new(nat("rot", "FLOAT_VECTOR"), er.inputs[0])
    L.new(gi.outputs[0], io.inputs["Points"]); L.new(ci.outputs[0], io.inputs["Instance"]); L.new(nat("kind", "INT"), io.inputs["Instance Index"])
    L.new(er.outputs[0], io.inputs["Rotation"]); L.new(nat("sv", "FLOAT_VECTOR"), io.inputs["Scale"]); L.new(io.outputs[0], go.inputs[0])
    o.modifiers.new("rocks", "NODES").node_group = ng
    return o


def place(g, recs, season=None, lenses=(), name="tg_rocks9", tuft_recs=None):
    """the rocks as instances (+ lines near the lenses, + winter caps), grass tufts round the near feet, autumn leaves"""
    season = season or g["terrain"]["season"]; s = seasons.SEASONS[season]; G = _Ground(g); rnd = random.Random(17)
    if s.get("rk_bury"):      # winter: the small stones are under the snow
        recs = [r for r in recs if not (r["foot"] < 0.15 or (r["foot"] < 0.35 and rnd.random() < s["rk_bury"]))]
    made, lines, caps = _protos(season, s)
    X = np.array([r["x"] for r in recs]); Y = np.array([r["y"] for r in recs]); D = _lens_d(lenses, X, Y)
    out = [_instancer(name, made["rocks"], recs, lambda r: r["p"])]
    near_l = [r for r, d in zip(recs, D) if d < LINE_D and r["p"] in lines]
    if near_l:
        lo = _instancer(name + "_lines", made["lines"], near_l, lambda r: lines[r["p"]]); lo.visible_shadow = False; out.append(lo)
    if caps:
        cr = [r for r in recs if r["p"] in caps]
        if cr: co = _instancer(name + "_caps", made["caps"], cr, lambda r: caps[r["p"]]); co.visible_shadow = False; out.append(co)
    # grass tufts round the feet (rocks.py's own ring + parts.meadow), near the lenses
    ts = tuft_recs if tuft_recs is not None else recs
    tr = [r for r, d in zip(ts, _lens_d(lenses, np.array([r["x"] for r in ts]), np.array([r["y"] for r in ts]))) if d < TUFT_D and r["foot"] >= 0.25]
    if tr and s.get("rk_tufts", 1.0) > 0 and s.get("blades") and s.get("tuft_k", 1.0) > 0.1:
        pts = RK._tufts([(Vector((r["x"], r["y"], 0.0)), r["foot"]) for r in tr], rnd)
        keep = _keep_mask(g, np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), 0.05)
        pts = [p for p, k in zip(pts, keep) if k]
        if pts:
            gr = P.meadow(pts, kind=s["blades"], tall=(0.14, 0.36), sway=0, name=name + "_tufts")
            for c in gr.users_collection: c.objects.unlink(gr)
            bpy.context.scene.collection.objects.link(gr); gr[TAG] = 1
            n = len(gr.data.vertices); co = np.empty(n * 3); gr.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            co[:, 2] += G.z(co[:, 0], co[:, 1]) - 0.015; gr.data.vertices.foreach_set("co", co.ravel()); gr.data.update(); out.append(gr)
    if s.get("rk_leaves") and s.get("leaves"):
        import roads as RD
        lp = []
        for r, d in zip(recs, D):
            if d > LEAF_D or r["foot"] < 0.3: continue
            for _ in range(int(r["foot"] * 9 * s["rk_leaves"])):
                a = rnd.uniform(0, 6.283); rr = r["foot"] * rnd.uniform(0.42, 0.8); x, y = r["x"] + rr * math.cos(a), r["y"] + rr * math.sin(a)
                lp.append((x, y, float(G.z([x], [y])[0]) + 0.03))
        if lp:
            lv = RD._leaves(name + "_leaves", lp, s["leaves"], rnd); lv[TAG] = 1; out.append(lv)
    print("ROCKS9 place", season, "rocks", len(recs), "lines", len(near_l), "caps", sum(r["p"] in caps for r in recs), "tufts", len(tr))
    return out


def _plant_tops(g, tops, season, lenses, kinds=("pine", "spruce", "birch", "pine"), seed=21, name="tg_trees9"):
    """piece 7's trees standing ON the cliff top (z_at answers the top there while plant() runs); g['terrain']['trees']
    keeps piece 7's list + these"""
    import field_ground as FG, trees as TR
    t = g["terrain"]; before = json.loads(t.get("trees") or "[]"); rnd = random.Random(seed); orig = FG.z_at
    def z_top(g_, x, y):
        for tx, ty, tz in tops:
            if (x - tx) ** 2 + (y - ty) ** 2 < 1.0: return tz - 0.25
        return orig(g_, x, y)
    T = []
    for (x, y, z), k in zip(tops, kinds * 3): T += TR.single(x, y, k, rnd.uniform(0.45, 0.7), rot=rnd.uniform(0, 6.28))
    for x, y, k, sz in FOOT_TREES: T += TR.single(x, y, k, sz, rot=rnd.uniform(0, 6.28))      # on the ground (z_at as it is there)
    FG.z_at = z_top
    try: made = TR.plant(g, T, season=season, lenses=lenses, keep_off=(), seed=seed, name=name, pools=-1.0, litter=-1.0)
    finally: FG.z_at = orig
    new = json.loads(t.get("trees") or "[]")
    for x in new: x["rk9"] = 1
    t["trees"] = json.dumps(before + new)
    for o in made: o[TAG] = 1
    return made


def _cliff_foot_leaves(g, info, s, lenses, name, rnd):
    import roads as RD
    G = _Ground(g); lp = []
    for c, o_, h, z in zip(info["C"], info["N"], info["H"], info["zb"]):
        if h < 1.0 or _lens_d(lenses, np.array([c.x]), np.array([c.y]))[0] > 70: continue
        for _ in range(int(14 * s["rk_leaves"])):
            p = c + o_ * rnd.uniform(-0.2, 2.2); lp.append((p.x, p.y, float(G.z([p.x], [p.y])[0]) + 0.04))
    if not lp: return []
    lv = RD._leaves(name, lp, s["leaves"], rnd); lv[TAG] = 1; return [lv]


# ---------------------------------------------------------------- the demo place (on pieces 1-8)
# CLIFF_A: a crag band at the forest's lower edge on the facing ridge, ~100 m out: centre-right in the stage lens, the wide
# lens's centre, its own close lens "rocks" in front of it; CLIFF_B on the valley's right side (the valley lens).
# OUTCROPS: on the open meadow slope right of the heads (stage / wide), on the ridge's left shoulder (wide), on the
# grassy mound behind the pond (pond / pine / stage edge), on the valley's left side (valley).
CLIFF_A = dict(path=[(8.0, 64.5), (18.0, 62.5), (28.0, 63.5), (38.0, 66.0), (46.0, 69.0)], height=16.0, depth=7.0, strata=3.2, dip=9.0, seed=9, clear=7.0)
CLIFF_B = dict(path=[(-187.0, 418.0), (-184.0, 440.0), (-186.0, 462.0), (-183.0, 486.0)], height=24.0, depth=9.0, strata=4.0, dip=-7.0, seed=12, fam="chalk", clear=9.0)      # chalk = rocks.py's warmer family
OUTCROPS = [dict(centre=(-12.5, 53.0), radius=7.0, rows=4, size=(2.8, 4.8), seed=3),      # fix round: a spot the wide lens sees clear (ray-cast past the trees / oak: (9, 51) sat behind the stream birches)      # r1 spots (-30, 72) / (-14, 55) / (-318, 400) hid behind trees in every lens; r2 1-2.4 m slabs were specks at 55 m
            dict(centre=(-20.0, 66.0), radius=7.0, rows=4, size=(2.0, 3.8), seed=5),
            dict(centre=(12.5, 27.0), radius=3.0, rows=2, size=(0.8, 1.5), seed=7, apron=6),
            dict(centre=(-300.0, 470.0), radius=10.0, rows=5, size=(2.0, 4.0), seed=8, apron=18)]
ROCK_VIEW = (21.0, 45.0)      # the close rock lens: on the meadow below cliff A (fix round: further back, the whole 16 m face in frame)
HEROES = [(21.2, 50.0, 1.1, 0), (23.2, 50.9, 0.42, 4)]      # (x, y, size, proto): a boulder + a mid rock at the rock lens's feet (the "boulder at the feet" crop)
FOOT_TREES = [(15.5, 59.0, "birch", 0.6), (33.5, 61.5, "pine", 0.55)]      # trees at cliff A's foot: the scale of the face (fix round)      # (x, y, size, proto): a boulder + a mid rock at the rock lens's feet (the "boulder at the feet" crop)


def _views(g, info):
    import water as WA, field_ground as FG
    c = info["C"][info["mid"]]; zc = info["zb"][info["mid"]]; h = float(info["H"][info["mid"]])
    cam = (ROCK_VIEW[0], ROCK_VIEW[1], FG.z_at(g, *ROCK_VIEW) + 2.2); aim = (c.x - 2.0, c.y, zc + h * 0.42)
    base = [v for v in (WA.VIEWS or []) if v[0] != "rocks"]
    return base + [("rocks", cam, aim, 24)], dict(WA.VIEW_FOCUS, rocks=(c.x, c.y - 12.0, 0.0))


VIEWS = None; VIEW_FOCUS = {}


def build(g, season=None):
    """this piece on the ground g (pieces 1-8 already there)"""
    global VIEWS, VIEW_FOCUS
    season = season or g["terrain"]["season"]; s = seasons.SEASONS[season]; rnd = random.Random(4)
    objs, scrA, topsA, infoA = cliff(g, season=season, name="tg_cliff9a", **CLIFF_A)
    o2, scrB, topsB, infoB = cliff(g, season=season, name="tg_cliff9b", **CLIFF_B)
    objs += o2
    VIEWS, VIEW_FOCUS = _views(g, infoA)
    lenses = [tuple(v[1][:2]) for v in VIEWS if v[0] not in ("valley", "high")]
    recs = []
    for oc in OUTCROPS: recs += outcrop(g, **oc)
    recs += scrA + scrB
    G = _Ground(g); hr = random.Random(2)
    for x, y, sz, p in HEROES: rec = _single(G, x, y, sz, PROTOS[p][0], hr); rec["p"] = p; recs.append(rec)
    recs += scatter(g, lenses, seed=9, extra=[(-250.0, 380.0, 150.0, 1.0)])
    objs += place(g, recs, season=season, lenses=lenses)
    objs += _plant_tops(g, topsA + topsB, season, [tuple(v[1]) for v in VIEWS if v[0] != "high"])      # plant() wants 3D lenses (LOD)
    if s.get("rk_leaves") and s.get("leaves"):
        objs += _cliff_foot_leaves(g, infoA, s, lenses, "tg_rocks9_cliffleaves", rnd)
    return objs


def demo(season="summer"):
    """for show_terrain.py: piece 8's demo place (water.demo) + the rocks, outcrops and cliffs"""
    import water as WA; importlib.reload(WA)
    objs = WA.demo(season); g = objs[0]
    return objs + build(g, season)


def rebuild(season=None):
    """iteration helper: drop this piece's objects / collections / materials (pieces 1-8 untouched; g['terrain']['trees']
    back to piece 7's list), build again"""
    sc = bpy.context.scene; g = sc.objects["tg_field"]; t = g["terrain"]
    for o in [o for o in bpy.data.objects if o.get(TAG) or o.name.startswith(("tg_trees9", "tg_rocks9", "tg_cliff9"))]: bpy.data.objects.remove(o, do_unlink=True)
    for c in [c for c in bpy.data.collections if c.name.startswith((TAG, "tg_trees9"))]:
        for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for ng in [n for n in bpy.data.node_groups if n.name.startswith(("tg_rocks9", "tg_trees9"))]: bpy.data.node_groups.remove(ng)
    for m in [m for m in bpy.data.materials if m.name.startswith(("tg_rk9", "tg_t7_")) and m.users == 0]: bpy.data.materials.remove(m)
    tr = json.loads(t.get("trees") or "[]"); t["trees"] = json.dumps([x for x in tr if not x.get("rk9")])
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    return build(g, season or t["season"])

"""TERRAIN 8: WATER (step 5, the world kit; overnight run 2026-12-05, the raised bar: the first sheet at the refs' level).
A stream / river IN its bed (the ground carved, never a sheet floating on it), a pond off the road, ice in winter, on the
ground of pieces 1-7.
    import field_ground as FG, water as WA
    g = FG.ground(...); ...                                  # pieces 1-7 first (the grass / trees / paths are re-snapped)
    z0 = WA.carve_begin(g)                                   # (re-runnable: puts back the ground of the last water build)
    WA.stream(g, pts=None, valley=0, width=2.6, depth=0.55, bank=0.3, B=0.9, meander=1.3, season=None, seed=1,
              lenses=[(x, y), ...], near=45.0, riffles=0.3, rock_at=[(x, y), ...])   # pts None = the relief's VALLEYS[valley]
    WA.pond(g, centre=(x, y), radius=(a, b), rot=0.0, depth=0.6, bank=0.25, B=1.3, season=None, reeds=True, lilies=True)
    WA.carve_end(g, z0)                                      # grass / flowers / leaves / paths / tree points follow the cut
  width / depth = the water's mean width and its deepest (m); bank = the step from the bank top down to the water (m);
  B = the bank zone (bank top -> waterline, m); meander = the swing off the path (m); riffles = share of riffles; rock_at =
  spots that get a riffle + a stone breaking the surface (the approved rocks.py, kind "round": placed, never edited).
  field_ground.z_at() returns the carved bed / bank (bed_z) once a water piece ran: later pieces stand on the true ground.

FEATURE LIST (refs: terrain/ref/FEATURES_water.md, frames terrain/ref/water/, zoomed 4x; "ink" frames = shape only; NO ref
for ice, a daylight pond, close puddles in daylight, the stream in autumn / winter / spring: knowledge in the house style):
  [1] IN ITS BED (Czech 24.25 / 22.6): a stream ~2-3 m wide meandering gently along the valley floor, the water surface
      flat across and a little sunk; banks LOW (0.2-0.5 m), never floating, never z-fighting.
  [2] BANKS STEP DOWN: the meadow's grass to the lip, a short dark cut face of soil, a mud / pebble ledge, a WET DARK BAND
      at the waterline (the Czech mud lip ~0.2 m, shade #67584f), grass hanging over the lip (geometry near), pebbles on
      the ledge (geometry near, paint far).
  [3] THE WATER, DRAWN: flat painted tones deep / mid / shallow (Czech 24.25 #426678 / #477084 / #53798b, muted grey-blue),
      the bed seen through the shallows near the bank (pebble speckle), the sky picked up as a LIGHTER BAND mid-channel,
      a step DARKER band along both banks (spear 10) = the banks' reflection as a soft dark shape + soft dark shapes under
      trees near the water, a few drawn ripple dashes along the flow + glints; no mirror.
  [4] ROCKS + FOAM (Czech 24.25): a few pale rounded stones breaking the surface, a white foam ring round each and white
      flecks / small ripples trailing downstream; RIFFLES (narrower, shallower, flecked) between STILL REACHES (wider,
      deeper, calm).
  [5] FAR (Czech 22.6, spear 9.6-10): a pale sky-coloured grey-blue ribbon (#697e8d / #738898) with crisp edges; the detail
      fades out, no seam where the cut bed hands over to the painted ribbon on the coarse far ground.
  [6] POND (knowledge; spear 27 night = shape: reeds in clumps at the edge): an oval with a wobbly rim, darker deep middle,
      a MUDDY MARGIN, reed clumps (1-1.5 m, cattail heads) on one side, lily pads (summer / spring).
  [7] SEASONS: summer clear blue-green; autumn darker + browner, higher water, leaves floating (geometry near, specks far);
      winter ICE (pale blue-white, cracks, snow drifts on it, dark open water at the riffles with a white ice rim), the
      pond frozen, the banks under snow; spring high muddy water, wet dark banks (a tall wet band).
BUILT AS: the course = the path resampled (dense near the lenses), a gentle meander, smoothed, kept within `lim` m of the
path (trees / fields / road keep off the path by 4 / 8 / ~10 m); per sample the width / depth / riffle / water level (the
lower bank top, smoothed along, minus `bank`). The ground mesh is carved under a BANK STRIP (one mesh across: lip, cut face,
ledge, wet step, bed) with the drawn profile, and a WATER RIBBON (flat across at the level, 5 cm into the banks so the
waterline is a crisp crossing line). Where the ground grid is coarse across the stream (> ~1 m cells: the far valley) the
strip + ribbon hand over to a draped painted ribbon (k attribute; the ground sunk 3 cm under, like the road). Both lit like
the ground (Principled + field_ground.light_out: the presets' field, real shadows, painted shade, haze; self-lit share
wa_self); the water's colour is painted from per-vertex attributes (across, along, depth, riffle, foam, tree shade, k).
MEASURED (show_terrain.py's build half + own grab loop, preset "clear" as-is, grabs water_ours/; WORLD-HAZE DIAGNOSTIC
water_ours/diag_world/ = haze 60-700 m 0.6, falloff edge 0.9 in memory only; tones = shade / mid / lit medians, water boxes on
the blue-dominant pixels; richness LC / ED as grass.py; sheet terrain/water_check.jpg): summer water #3f7188 / #568091 /
#658a9d vs Czech 24.25 #426677 / #477184 / #577b8c (a step lighter); far ribbon (valley, diag) mid #5b7687 / lit #798e9d vs
Czech 22.6 #646d79 / #718896; mud ledge mid #79684e vs the Czech mud lip #67584f; autumn water mid #718d9e (darker deep, leaves),
spring #85816d (muddy), winter ice #bcc7d4 / lit #c3ccd6 (no ref). Richness: stream water 29 / 20 vs Czech 24.25 10 / 15
(motion-blurred) and spear 10 7 / 8 (calm river) = BUSIER (stones, foam ring, flecks in a narrow strip); far ribbon 31 / 26 vs
Czech 22.6 39 / 40; pond 10 / 7 vs spear 10 7 / 8. Regressions vs trees_ours: stage 0.7 % px (the stream bed's blades + the
far bank line at the horizon), valley 0.5 %, high <= 2.2 %; wide 8-12 % = piece 7's fix round (not re-grabbed after it).
look_check 58 flags on 22 stills (piece 7: 62 on 26), the same kinds. Memory peak 13.1 GB, every call < 40 s.
LEFT (said plainly): the stream water is busier than the refs; the camera-side bank edge + pond margin go lavender in the
painted shade (END light pass); valley / high as-is wash to haze (END light pass); the wide lens sees neither the stream nor
the pond (the ripe field + trees in front: the pond has its own lens "pond"); no ref for ice, a daylight pond or the water
in autumn / winter / spring (knowledge).
FIX ROUND (lead, 4 offs): (1) the stream read as a canal -> _course() meanders INSIDE the free corridor (_obstacles: tree trunks
+1 m, field edges +1.5 m, roads + bed + verge; and the low ground: the swing stops where the floor rises 0.4 m), 40-75 m
wavelength, swing up to 4-4.6 m (kept gentle where the corridor < 2 m: s 340-650 = birches 6.5 m south + the ridge foot north,
s 140-320 = fields both sides); width 0.6-1.4x; per-side bank zone = a point-bar ledge on the inside of bends, none outside
(the grass lip drops to the water); grass tongues down the bank (alpha). (2) foam = soft elongated streaks bunched below the
stones / riffles fading downstream, ripples = long thin curved strokes in patches (none on the pond: wq), calmer pebble
specks. (3) pond: shallow band light with the bed showing, deep only mid; margin wide on one side, thin under the reeds;
irregular reed clumps. (4) ice: smooth pale blue-grey sheet, a few long thin cracks, darker clear-ice patches, drifted snow
streaks, snow piled at the margin. Richness on WATER PIXELS (blue mask): stream 8 / 3 vs Czech 24.25 11 / 8, spear 10 6 / 6;
pond 5 / 3; far ribbon 12 / 5 vs Czech 22.6 20 / 22."""
import json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise, kdtree
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "..", "world"), os.path.join(HERE, "..", "objects"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons
import field_ground as FG
import roads as RD

OLD_TO_LIGHT = RD.OLD_TO_LIGHT
CUT = 0.28      # m: the bank's cut face (soil) under the lip
STEP = 0.12     # m: the wet step just above the waterline
EXT = 0.05      # m: the water ribbon reaches into the banks (the waterline = the strip crossing it)
TAG = "tg_water"      # every object this piece makes carries it (rebuild() removes them)


def _smooth(t):
    t = np.clip(t, 0.0, 1.0); return t * t * (3 - 2 * t)


def _nz(a, k, sd, z):
    return np.array([noise.noise(Vector((float(v) / k, sd, z))) for v in np.atleast_1d(a)])


# ---------------------------------------------------------------- the cross-section (one function: carve, strip, z_at)
def prof(c, W_, Zw, D_, zl, B):
    """z of the stream / pond surface at c = metres from the waterline outward (c < 0: under the water, c = -W_ the
    middle): bed (shallow near the bank), wet step, mud ledge, soil cut face, the lip = the ground (zl) at c = B"""
    if c <= 0.0:
        t = min(1.0, max(0.0, (W_ + c) / W_)); return Zw - D_ * (1.0 - t * t)
    if c >= B: return zl
    hb = max(zl - Zw, 0.03); zs = Zw + min(0.06, 0.3 * hb); c0 = max(B - CUT, STEP + 0.01); led = min(1.0, max(0.0, (c0 - STEP) / 0.25))
    zg = max(Zw + (0.2 + 0.25 * led) * hb, zs + 0.01)      # a narrow ledge (outside of a bend) is a step, the face takes the rest
    if c <= STEP: return Zw + (zs - Zw) * c / STEP
    if c <= c0: return zs + (zg - zs) * ((c - STEP) / max(c0 - STEP, 1e-3)) ** 1.3
    u = (c - c0) / max(B - c0, 1e-3); return zg + (zl - zg) * u * u * (3 - 2 * u)


# ---------------------------------------------------------------- the course
def _tan(X, Y):
    TX, TY = np.gradient(X), np.gradient(Y); l = np.maximum(np.hypot(TX, TY), 1e-9); return TX / l, TY / l


def _near_poly(P0, X, Y):
    """nearest point on the polyline P0 for every (X, Y) -> qx, qy, d"""
    best = np.full(len(X), 1e18); qx, qy = X.copy(), Y.copy()
    for a, b in zip(P0, P0[1:]):
        d = b - a; ln2 = max(float(d @ d), 1e-9); t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / ln2, 0, 1)
        px, py = a[0] + d[0] * t, a[1] + d[1] * t; dd = (X - px) ** 2 + (Y - py) ** 2; w = dd < best
        best[w], qx[w], qy[w] = dd[w], px[w], py[w]
    return qx, qy, np.sqrt(best)


def _obstacles(g):
    """(x, y, clearance m) the stream keeps clear of: tree trunks, field edges (every 1 m), road centre lines (+ bed + verge)"""
    t = g["terrain"]; O = [(tr["x"], tr["y"], 1.0) for tr in json.loads(t.get("trees") or "[]")]
    for f in json.loads(t.get("fields") or "[]"):
        p = f["pts"]
        for a, b in zip(p, p[1:] + p[:1]):
            k = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1])))
            O += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k, 1.5) for j in range(k)]
    for r in json.loads(t.get("roads") or "[]"): O += [(x, y, h + 2.5) for x, y, h in zip(r["x"], r["y"], r["h"])]
    return np.array(O, float).reshape(-1, 3)


def _conv(V, sig, step=0.25):
    k = int(3 * sig / step); w = np.exp(-0.5 * ((np.arange(-k, k + 1) * step) / sig) ** 2); w /= w.sum()
    return np.convolve(np.pad(V, k, mode="edge"), w, "valid")


def _course(pts, meander, wave, seed, lim, lenses, obst, R, sigma=5.0, zfun=None, rise=0.4, far_r=None):
    """the stream's centre line: the path smoothed (corners rounded), then a MEANDER of up to `meander` m at a `wave`
    (min, max) m wavelength INSIDE THE FREE CORRIDOR: every 1 m the offsets left / right that keep a circle of R m (the
    stream's widest bank zone) clear of the obstacles (trees, field edges, roads) by their clearance; the swing is clamped
    to it and smoothed (3 rounds), so it bends round the birches and stops short of a field. Then resampled 0.25 m near the
    lenses growing 1.5 % of the distance (max 3 m). -> X, Y, S, TX, TY, DL, narrow (s ranges where the corridor < 2 m)"""
    P0 = np.array(pts, float); seg = np.diff(P0, axis=0); cum = np.concatenate([[0.0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
    s = np.arange(0.0, cum[-1], 0.25); X = _conv(np.interp(s, cum, P0[:, 0]), sigma); Y = _conv(np.interp(s, cum, P0[:, 1]), sigma); TX, TY = _tan(X, Y); NX, NY = -TY, TX
    idx = np.arange(0, len(s), 4); lo, hi = np.full(len(idx), -lim), np.full(len(idx), lim)
    if len(obst):
        kd = kdtree.KDTree(len(obst))
        for j, o in enumerate(obst): kd.insert((o[0], o[1], 0.0), j)
        kd.balance()
        for k, i in enumerate(idx):
            for _, j, _d in kd.find_range((X[i], Y[i], 0.0), R + 3.0 + lim):
                dx, dy = obst[j, 0] - X[i], obst[j, 1] - Y[i]; tt = dx * TX[i] + dy * TY[i]; u = dx * NX[i] + dy * NY[i]; rr = R + obst[j, 2]
                if abs(tt) >= rr: continue
                h = math.sqrt(rr * rr - tt * tt)
                if u >= 0: hi[k] = min(hi[k], u - h)
                else: lo[k] = max(lo[k], u + h)
        if zfun:      # and stay in the LOW ground: the swing stops where the ground rises `rise` m over the local floor (r1 run 1: it climbed the ridge foot)
            ds_ = np.arange(-lim, lim + 0.01, 0.5); mid0 = len(ds_) // 2
            for k, i in enumerate(idx):
                zz = np.array([zfun(X[i] + NX[i] * d, Y[i] + NY[i] * d) for d in ds_]); z0 = zz[mid0 - 4:mid0 + 5].min()
                up = np.nonzero(zz[mid0:] > z0 + rise)[0]; dn = np.nonzero(zz[:mid0 + 1][::-1] > z0 + rise)[0]
                if len(up): hi[k] = min(hi[k], ds_[mid0 + up[0]] - 1.5)
                if len(dn): lo[k] = max(lo[k], ds_[mid0 - dn[0]] + 1.5)
    lo, hi = np.interp(s, s[idx], lo), np.interp(s, s[idx], hi)
    tight = lo > hi - 0.6; mid = np.clip((lo + hi) / 2, -lim, lim)
    lam = wave[0] + (wave[1] - wave[0]) * (0.5 + 0.5 * _nz(s, 140.0, seed * 1.7, 0.4)); ph = 2 * math.pi * np.cumsum(0.25 / lam) + seed
    m = meander * (0.65 + 0.35 * _nz(s, 90.0, seed * 2.3, 1.1)) * np.sin(ph)
    for sg in (5.0, 3.0, 2.0):
        m = np.where(tight, mid, np.clip(m, lo + 0.25, hi - 0.25)); m = _conv(m, sg)
    m = np.where(tight, mid, np.clip(m, lo, hi)); X, Y = X + NX * m, Y + NY * m
    nr = s[(hi - lo) < 2.0]; narrow = []
    for v in nr:
        if narrow and v - narrow[-1][1] < 3.0: narrow[-1][1] = v
        else: narrow.append([v, v])
    S = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))])
    LL = np.array([l[:2] for l in lenses], float); dl = np.min(np.hypot(X[:, None] - LL[None, :, 0], Y[:, None] - LL[None, :, 1]), axis=1)
    keep = [0]
    for i in range(1, len(S)):
        if S[i] - S[keep[-1]] >= min(3.0, 0.25 + 0.015 * max(0.0, dl[i] - 40.0)): keep.append(i)
    if keep[-1] != len(S) - 1: keep.append(len(S) - 1)
    X, Y, S, dl = X[keep], Y[keep], S[keep], dl[keep]; TX, TY = _tan(X, Y)
    print("COURSE swing max %.1f m, mean |swing| %.1f m, corridor < 2 m at s" % (float(np.abs(m).max()), float(np.abs(m).mean())), [(round(a), round(b)) for a, b in narrow if b - a > 5][:12])
    return X, Y, S, TX, TY, dl


def _grid(g):
    import grass as GR; return GR._grid(g)


def _bvh(g):
    return RD._bvh(g)


def _hit(bvh, x, y, z0=0.0):
    h = bvh.ray_cast(Vector((x, y, z0 + 80.0)), Vector((0.0, 0.0, -1.0)))
    return h[0].z if h[0] is not None else z0


def _gauss(S, V, sig):
    out = np.empty(len(V))
    for i in range(len(V)):
        w = np.exp(-0.5 * ((S - S[i]) / sig) ** 2); out[i] = (w * V).sum() / w.sum()
    return out


# ---------------------------------------------------------------- carve bookkeeping (re-runnable) + followers
def carve_begin(g):
    """put the ground back as it was before the last water build (attribute "wz0"), or keep it; -> the grid z as it IS now
    (carve_end moves the things standing on it by the difference)"""
    me = g.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    before = co[:, 2].copy(); a = me.attributes.get("wz0")
    if a is None:
        a = me.attributes.new("wz0", "FLOAT", "POINT"); a.data.foreach_set("value", before.astype(np.float32))
    else:
        z0 = np.empty(n, np.float32); a.data.foreach_get("value", z0); co[:, 2] = z0; me.vertices.foreach_set("co", co.ravel()); me.update()
    g["terrain"]["water"] = json.dumps(dict(streams=[], ponds=[]))
    return before


FOLLOW = ("tg_meadow", "tg_meadow_flowers", "tg_meadow_leaves", "tg_road", "tg_path", "tg_road_pebbles", "tg_path_pebbles",
          "tg_road_crown", "tg_path_crown", "tg_trees7_leaves", "tg_trees7_pools", "tg_fields_near")
POINTS = ("tg_meadow", "tg_meadow_flowers", "tg_trees7", "tg_forest")      # instancer point clouds: a point in the water goes


def carve_end(g, before):
    """the things standing on the ground follow the carve (z += the ground's change under them); instancer points that
    now stand in the water / on the bank face are dropped (blades, flowers, trees)"""
    xs, ys, Z = _grid(g); D = Z - before.reshape(Z.shape)
    if not np.any(np.abs(D) > 1e-5): return
    import grass as GR
    sc = bpy.context.scene; moved = {}
    for nm in FOLLOW + ("tg_trees7", "tg_forest"):
        o = sc.objects.get(nm)
        if o is None or o.type != "MESH" or o.location.length > 1e-6: continue
        me = o.data; n = len(me.vertices)
        if not n: continue
        co = np.empty(n * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        dz = GR._bilin(xs, ys, D, co[:, 0], co[:, 1])
        if nm in POINTS:
            dead = np.nonzero(dz < (-0.02 if nm in ("tg_trees7", "tg_forest") else -0.05))[0]
            if len(dead):
                bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.verts[i] for i in dead], context="VERTS"); bm.to_mesh(me); bm.free()
                keep = np.setdiff1d(np.arange(n), dead); co, dz = co[keep], dz[keep]
            moved[nm] = int(len(dead))
        if np.any(np.abs(dz) > 1e-5):
            co[:, 2] += dz; me.vertices.foreach_set("co", co.ravel()); me.update()
    print("WATER followers", moved)


# ---------------------------------------------------------------- materials (node helpers)
def _m(N, L, op, a, b=None):
    n = N.new("ShaderNodeMath"); n.operation = op
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]


def _ss(N, L, v, lo, hi):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
    for k_, x_ in (("From Min", lo), ("From Max", hi)):
        if isinstance(x_, (int, float)): r.inputs[k_].default_value = x_
        else: L.new(x_, r.inputs[k_])
    L.new(v, r.inputs["Value"]); return r.outputs[0]


def _mix(N, L, f, a, b):
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"
    if isinstance(f, (int, float)): x.inputs[0].default_value = f
    else: L.new(f, x.inputs[0])
    for s_, v in ((x.inputs[6], a), (x.inputs[7], b)):
        if isinstance(v, str): s_.default_value = hx4(v)
        else: L.new(v, s_)
    return x.outputs[2]


def _noise(N, L, vec, scale, detail=2.0):
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; L.new(vec, n.inputs["Vector"]); return n.outputs["Fac"]


def _att(N, name):
    a = N.new("ShaderNodeAttribute"); a.attribute_name = name; return a.outputs["Fac"]


def _vor(N, L, vec, scale, feature="F1"):
    v = N.new("ShaderNodeTexVoronoi"); v.feature = feature; v.inputs["Scale"].default_value = scale; L.new(vec, v.inputs["Vector"]); return v


def _xyz(N, L, x, y, z=0.0):
    c = N.new("ShaderNodeCombineXYZ")
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)): c.inputs[i].default_value = v
        else: L.new(v, c.inputs[i])
    return c.outputs[0]


def _red(N, L, col):
    s = N.new("ShaderNodeSeparateColor"); L.new(col, s.inputs[0]); return s.outputs["Red"]


def _scale(N, L, col, k):
    v = N.new("ShaderNodeVectorMath"); v.operation = "SCALE"; L.new(col, v.inputs[0])
    if isinstance(k, (int, float)): v.inputs["Scale"].default_value = k
    else: L.new(k, v.inputs["Scale"])
    return v.outputs[0]


def _lit(m, N, L, col, s, alpha=None, up=0.0, keep=0.0):
    """Principled (matte) + the ground's light (field_ground.light_out) -> output; alpha = a ragged see-through edge;
    up = how far the shading normal leans up (the bank's steep faces: lit like the ground, not turned into the painted shade)"""
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = 0.88; b.inputs["Specular IOR Level"].default_value = 0.2
    L.new(col, b.inputs["Base Color"]); nrm = None
    if up:
        geo = N.new("ShaderNodeNewGeometry"); va = N.new("ShaderNodeVectorMath"); va.operation = "ADD"; L.new(geo.outputs["Normal"], va.inputs[0]); va.inputs[1].default_value = (0.0, 0.0, up)      # lint:ok
        vn = N.new("ShaderNodeVectorMath"); vn.operation = "NORMALIZE"; L.new(va.outputs[0], vn.inputs[0]); nrm = vn.outputs[0]; L.new(nrm, b.inputs["Normal"])
    em = FG.light_out(N, L, b, dict(s, self=s.get("wa_self", s["self"])), normal=nrm)
    if keep:      # grass.py's SHADE HUE KEEP: in shade the water darkens in its own hue (r1: the painted shade turned the pond royal blue)
        import ridges as RG
        fg = N.new("ShaderNodeGroup"); fg.node_tree = RG._field(); fg.name = "WATERL_FIELD"
        own = _mix(N, L, fg.outputs["Haze"], col, fg.outputs["HazeCol"]); lit = em.inputs["Color"].links[0].from_socket
        l1, l0 = N.new("ShaderNodeRGBToBW"), N.new("ShaderNodeRGBToBW"); L.new(lit, l1.inputs[0]); L.new(own, l0.inputs[0])
        L.new(_mix(N, L, keep, lit, _scale(N, L, own, _m(N, L, "DIVIDE", l1.outputs[0], _m(N, L, "MAXIMUM", l0.outputs[0], 1e-3)))), em.inputs["Color"])
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); sh = em.outputs[0]
    if alpha is not None:
        tr, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"); L.new(alpha, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(sh, mx.inputs[2]); sh = mx.outputs[0]
    L.new(sh, out.inputs["Surface"]); m.cycles.emission_sampling = "NONE"


def water_mat(name, s):
    """the water (or ice) drawn from the ribbon's attributes: wu across (-1..1 at the waterlines), ws along (m), wW half
    width (m), wd depth (0 waterline .. 1 deepest), wr riffle, wf foam (rocks), wt tree shade, wk k (1 = cut bed)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links
    pos = N.new("ShaderNodeNewGeometry").outputs["Position"]
    wu, ws, wW, wd, wr, wf, wt = (_att(N, k) for k in ("wu", "ws", "wW", "wd", "wr", "wf", "wt"))
    au = _m(N, L, "ABSOLUTE", wu); um = _m(N, L, "MULTIPLY", wu, wW)      # metres across
    dist = N.new("ShaderNodeCameraData").outputs["View Distance"]
    fg = N.new("ShaderNodeGroup"); import ridges as RG; fg.node_tree = RG._field(); fg.name = "WATER_FIELD"      # the hour's air colour (not "PACK_FIELD": unwire leaves it)
    near = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, dist, 45.0, 110.0))      # drawn detail fades out (sub-pixel far off)
    deep, mid, shal, bed = s["wa_tones"]; sky, sky_k = s["wa_sky"]; foam = s["wa_foam"]
    flow = _xyz(N, L, _m(N, L, "MULTIPLY", ws, 0.9), _m(N, L, "MULTIPLY", um, 22.0))      # cells ~1.1 m along x ~4.5 cm across: dashes
    ice = s.get("wa_ice")
    if not ice:
        wob = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, pos, 0.7, 2.0), 0.5), 0.22)
        dk = _m(N, L, "ADD", wd, wob)
        col = _mix(N, L, _ss(N, L, dk, 0.14, 0.2), shal, mid); col = _mix(N, L, _ss(N, L, dk, 0.55, 0.62), col, deep)
        # the bed through the shallows: a pebble speckle where it is shallow
        vb = _vor(N, L, pos, 1 / 0.11); pr = _red(N, L, vb.outputs["Color"])
        peb = _m(N, L, "MULTIPLY", _m(N, L, "GREATER_THAN", pr, 0.55), _m(N, L, "LESS_THAN", vb.outputs["Distance"], 0.3))
        shm = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, dk, 0.08, 0.2))
        col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", shm, peb), 0.35), col, bed)
        # the sky band mid-channel (edges wobbling along the flow), the hour's air mixed in
        band = _m(N, L, "ADD", au, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, _xyz(N, L, _m(N, L, "MULTIPLY", ws, 0.12), um), 1.0, 2.0), 0.5), 0.5))
        skyc = _mix(N, L, 0.2, sky, fg.outputs["HazeCol"])
        col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, _ss(N, L, band, 0.3, 0.42)), sky_k), col, skyc)
        # the banks' + trees' reflection: a soft darker band along both banks, darker blobs under trees
        dkb = _m(N, L, "ADD", _m(N, L, "MULTIPLY", _ss(N, L, au, 0.7, 0.98), 0.3), _m(N, L, "MULTIPLY", wt, 0.4))
        col = _scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, dkb))
        if s.get("wa_leaves"):      # autumn: leaf specks drifting (geometry leaves near the lenses lie on top)
            lv = _vor(N, L, pos, 1 / 0.35); lr = _red(N, L, lv.outputs["Color"])
            lk = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", lr, 0.06 * s["wa_leaves"]), _m(N, L, "LESS_THAN", lv.outputs["Distance"], 0.28))
            col = _mix(N, L, lk, col, (s.get("leaves") or ("#c48a40",))[0])
        # ripple strokes: a few long thin curved lines along the flow (isolines of a stretched noise, in patches), near only
        rn = _noise(N, L, _xyz(N, L, _m(N, L, "MULTIPLY", ws, 0.3), _m(N, L, "MULTIPLY", um, 2.4)), 1.0, 1.0)
        ln_ = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", rn, 0.5)), 0.004, _m(N, L, "ADD", 0.011, _m(N, L, "MULTIPLY", wr, 0.008))))
        pm = _ss(N, L, _noise(N, L, _xyz(N, L, _m(N, L, "MULTIPLY", ws, 0.09), _m(N, L, "MULTIPLY", um, 0.6), 3.0), 1.0, 1.0), 0.52, 0.6)
        rip = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", ln_, pm), _m(N, L, "SUBTRACT", 1.0, _ss(N, L, au, 0.75, 0.92))), near)
        rip = _m(N, L, "MULTIPLY", rip, _m(N, L, "SUBTRACT", 1.0, _att(N, "wq")))      # still water (pond): no flow lines (r2: squiggles)
        col = _mix(N, L, _m(N, L, "MULTIPLY", rip, 0.5), col, foam)      # (r1: rows of short dashes)
        vg = _vor(N, L, pos, 1 / 0.4); gl = _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", _red(N, L, vg.outputs["Color"]), 0.008), _m(N, L, "LESS_THAN", vg.outputs["Distance"], 0.08))
        col = _mix(N, L, _m(N, L, "MULTIPLY", gl, near), col, "#ffffff")
        # foam: soft elongated streaks along the flow, bunched just below the stones (wf: ring + trail fading downstream) and
        # a few in the riffles (r1: rows of white pills)
        fs = _noise(N, L, _xyz(N, L, _m(N, L, "MULTIPLY", ws, 1.0), _m(N, L, "MULTIPLY", um, 6.5)), 1.0, 2.0)
        fd = _m(N, L, "ADD", _m(N, L, "MULTIPLY", _m(N, L, "POWER", wf, 1.3), 0.95), _m(N, L, "MULTIPLY", wr, 0.12))
        fk = _m(N, L, "MULTIPLY", _ss(N, L, _m(N, L, "ADD", fs, _m(N, L, "MULTIPLY", fd, 0.3)), 0.8, 0.9), _ss(N, L, fd, 0.03, 0.2))
        fk = _m(N, L, "MAXIMUM", _m(N, L, "MULTIPLY", fk, 0.85), _ss(N, L, wf, 0.86, 0.96))      # the ring right at a stone: solid white
        col = _mix(N, L, _m(N, L, "MULTIPLY", fk, _m(N, L, "SUBTRACT", 1.0, _ss(N, L, dist, 90.0, 170.0))), col, foam)
    else:      # WINTER ICE (no ref: knowledge): pale blue-white, cracks, snow drifts, dark open water at the riffles
        ic, cr, sn, ow, rim = ice
        sp_ = N.new("ShaderNodeSeparateXYZ"); L.new(pos, sp_.inputs[0]); px, py = sp_.outputs["X"], sp_.outputs["Y"]
        col = _mix(N, L, _ss(N, L, _noise(N, L, pos, 0.5, 2.0), 0.42, 0.62), ic, _mix(N, L, 0.5, ic, "#b8cce2"))      # a smooth sheet, soft tone patches
        col = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, _noise(N, L, pos, 0.3, 2.0), 0.6, 0.66), 0.75), col, _mix(N, L, 0.55, ic, cr))      # darker clear-ice patches
        for sc_, w_, fade in ((0.16, 0.006, (70.0, 130.0)), (0.42, 0.004, (25.0, 50.0))):      # a FEW long thin cracks (isolines), never a net (r1: polygon tiles = paving)
            cn = _noise(N, L, pos, sc_, 1.0)
            ck = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, _m(N, L, "ABSOLUTE", _m(N, L, "SUBTRACT", cn, 0.5)), w_ * 0.4, w_))
            col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", ck, 0.8), _m(N, L, "SUBTRACT", 1.0, _ss(N, L, dist, *fade))), col, cr)
        drift = _noise(N, L, _xyz(N, L, _m(N, L, "ADD", _m(N, L, "MULTIPLY", px, 0.35), _m(N, L, "MULTIPLY", py, 0.12)), _m(N, L, "SUBTRACT", _m(N, L, "MULTIPLY", py, 2.4), _m(N, L, "MULTIPLY", px, 0.8))), 1.0, 2.0)
        col = _mix(N, L, _ss(N, L, _m(N, L, "ADD", drift, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, pos, 3.0, 2.0), 0.5), 0.15)), 0.6, 0.68), col, sn)      # snow dusting in drifted streaks
        col = _mix(N, L, _ss(N, L, _m(N, L, "ADD", au, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, pos, 1.4, 2.0), 0.5), 0.35)), 0.8, 0.9), col, sn)      # snow piled at the margin
        op = _m(N, L, "ADD", wr, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _noise(N, L, _xyz(N, L, _m(N, L, "MULTIPLY", ws, 0.5), _m(N, L, "MULTIPLY", um, 2.0)), 1.0, 2.0), 0.5), 0.6))
        op = _m(N, L, "SUBTRACT", op, _m(N, L, "MULTIPLY", au, 0.35))
        col = _mix(N, L, _ss(N, L, op, 0.78, 0.82), col, rim)
        col = _mix(N, L, _ss(N, L, op, 0.84, 0.86), col, ow)      # dark open leads in the riffles
    far_c = _mix(N, L, 0.45, s["wa_far"][0], fg.outputs["HazeCol"])
    col = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, dist, 25.0, 140.0), s["wa_far"][1]), col, far_c)      # far: a pale sky-coloured ribbon (r1 60-240 m: still the deep blue at 100 m, Czech 22.6 far #646d79)
    _lit(m, N, L, col, s, keep=0.75)
    return m


def bank_mat(name, s):
    """the bank strip from its attributes: bc (m from the waterline outward, < 0 under the water), bo (m from the outer
    edge), bk (k): lip (ragged see-through edge over the meadow + a dark grass overhang line), soil cut face, mud ledge
    with pebble specks, the wet dark band, snow in winter"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links
    pos = N.new("ShaderNodeNewGeometry").outputs["Position"]
    bc, bo = _att(N, "bc"), _att(N, "bo")
    soil, soil_d, mud, wet = s["wa_bank"]; winter = bool(s.get("wa_ice"))
    n1 = _noise(N, L, pos, 6.0, 2.0); n2 = _noise(N, L, pos, 2.2, 2.0)
    tg_ = _m(N, L, "MULTIPLY", _ss(N, L, _noise(N, L, pos, 0.8, 2.0), 0.5, 0.66), 0.42)      # grass TONGUES reaching down the bank in places (r1: an even line)
    alpha = _ss(N, L, _m(N, L, "SUBTRACT", _m(N, L, "SUBTRACT", bo, _m(N, L, "MULTIPLY", n1, 0.12)), _m(N, L, "ADD", tg_, _m(N, L, "MULTIPLY", _ss(N, L, n2, 0.45, 0.7), 0.12))), 0.0, 0.012)      # ragged binary-ish edge: the meadow shows past it
    col = _mix(N, L, _m(N, L, "MULTIPLY", _ss(N, L, n2, 0.42, 0.62), 0.35), mud, soil)      # base: mud, soft darker / lighter areas
    # pebble specks on the ledge (light + dark), the paint behind the pebble geometry
    vp = _vor(N, L, pos, 1 / 0.09); pr = _red(N, L, vp.outputs["Color"])
    sp = _m(N, L, "LESS_THAN", vp.outputs["Distance"], 0.22)      # calmer (r1 0.3 / 30 % of cells: a dotted strip, LC 34 vs Czech 13)
    col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", sp, _m(N, L, "GREATER_THAN", pr, 0.9)), 0.6), col, soil_d if winter else "#a49680")
    col = _mix(N, L, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", sp, _m(N, L, "LESS_THAN", pr, 0.05)), 0.6), col, soil_d)
    # the soil cut face below the lip: roots / streaks running down
    face = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, _m(N, L, "ADD", bo, _m(N, L, "MULTIPLY", n2, 0.1)), CUT - 0.02, CUT + 0.06))
    st = _noise(N, L, _xyz(N, L, _m(N, L, "MULTIPLY", n2, 3.0), _m(N, L, "MULTIPLY", _att(N, "bs"), 3.5), _m(N, L, "MULTIPLY", bo, 0.6)), 1.0, 2.0)
    fc = _mix(N, L, _ss(N, L, st, 0.48, 0.56), soil, soil_d)
    col = _mix(N, L, face, col, fc)
    # the grass overhang line at the very top
    lip = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, _m(N, L, "ADD", bo, _m(N, L, "MULTIPLY", n1, 0.06)), 0.07, 0.11))
    col = _mix(N, L, lip, col, s["wa_lip"])
    # the wet dark band at the waterline (and below it)
    wk = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, _m(N, L, "ADD", bc, _m(N, L, "MULTIPLY", n2, 0.05)), s["wa_wet"] - 0.02, s["wa_wet"] + 0.03))
    col = _mix(N, L, wk, col, wet)
    if winter:      # snow over the lip and the ledge, the cut face showing in patches
        snw = _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", face, _ss(N, L, n2, 0.52, 0.58)))
        col = _mix(N, L, _m(N, L, "MULTIPLY", snw, _m(N, L, "SUBTRACT", 1.0, wk)), col, s["wa_bank"][2])
    _lit(m, N, L, col, s, alpha, up=1.2)
    return m


# ---------------------------------------------------------------- near things: reeds, lily pads, floating leaves
def _reeds(name, clumps, s, rnd):
    """reed clumps [(x, y, z, size)]: 8-16 straight tapered blades 0.7-1.5 m fanning a little, 1-3 cattail heads"""
    lit, shade, head = s["wa_reed"]
    bm = bmesh.new(); mats = [P.toon(name + "_blade", lit, shade, to_light=OLD_TO_LIGHT, split=0.0), P.toon(name + "_head", head, "#2e2014", to_light=OLD_TO_LIGHT, split=0.1)]
    for x, y, z, k in clumps:
        for _ in range(max(4, int(rnd.randint(6, 16) * k))):
            a = rnd.uniform(0, 6.283); r0 = rnd.uniform(0, 0.12) * k; h = rnd.uniform(0.7, 1.5) * k; lean = rnd.uniform(0.02, 0.18)
            bx, by = x + r0 * math.cos(a), y + r0 * math.sin(a); dx, dy = math.cos(a) * lean, math.sin(a) * lean; fw = rnd.uniform(0, 6.283)
            wx, wy = 0.022 * math.cos(fw), 0.022 * math.sin(fw); vs = []
            for t in (0.0, 0.35, 0.7, 1.0):
                cx, cy, cz = bx + dx * h * t * t, by + dy * h * t * t, z - 0.05 + h * t; ww = 1.0 - t * 0.92
                vs.append((bm.verts.new((cx - wx * ww, cy - wy * ww, cz)), bm.verts.new((cx + wx * ww, cy + wy * ww, cz))))
            for (a0, b0), (a1, b1) in zip(vs, vs[1:]): bm.faces.new((a0, b0, b1, a1))
        for _ in range(rnd.randint(1, 3) if rnd.random() < 0.8 else 0):
            h = rnd.uniform(0.9, 1.4) * k; ox, oy = rnd.uniform(-0.1, 0.1) * k, rnd.uniform(-0.1, 0.1) * k
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.028, radius2=0.028, depth=0.16 * k,
                                      matrix=__import__("mathutils").Matrix.Translation((x + ox, y + oy, z + h)))
            for f in {f for v in r["verts"] for f in v.link_faces}: f.material_index = 1
            st = [bm.verts.new((x + ox, y + oy, z - 0.05)), bm.verts.new((x + ox + 0.008, y + oy, z - 0.05)), bm.verts.new((x + ox + 0.008, y + oy, z + h)), bm.verts.new((x + ox, y + oy, z + h))]
            bm.faces.new(st)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mt in mats: me.materials.append(mt)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o[TAG] = 1
    return o


def _pads(name, pads, s, rnd):
    """lily pads [(x, y, z, r)]: flat round leaves with a notch, two greens (drawn), lying on the water"""
    lit, shade = s["wa_lily"]; mats = [P.toon(name + "_a", lit, shade, to_light=OLD_TO_LIGHT, split=-0.9), P.toon(name + "_b", shade, "#1e3618", to_light=OLD_TO_LIGHT, split=-0.9)]
    bm = bmesh.new()
    for x, y, z, r in pads:
        a0 = rnd.uniform(0, 6.283); c = bm.verts.new((x, y, z)); ring = []
        for i in range(15):
            a = a0 + 0.35 + (6.283 - 0.7) * i / 14; rr = r * (1.0 + 0.04 * math.sin(i * 2.3))
            ring.append(bm.verts.new((x + rr * math.cos(a), y + rr * math.sin(a), z)))
        mi = 0 if rnd.random() < 0.7 else 1
        for v0, v1 in zip(ring, ring[1:]): bm.faces.new((c, v0, v1)).material_index = mi
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mt in mats: me.materials.append(mt)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o[TAG] = 1; o.visible_shadow = False
    return o


def _tag(objs):
    for o in objs:
        if o is not None: o[TAG] = 1
    return [o for o in objs if o is not None]


def _mesh(name, V, F, A, mat, shadow=False):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    for f in me.polygons: f.use_smooth = True
    for k_, vals in A.items(): me.attributes.new(k_, "FLOAT", "POINT").data.foreach_set("value", np.asarray(vals, np.float32))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = shadow; o[TAG] = 1
    return o


def _tree_shade(g, X, Y):
    """0..1 soft dark shapes on the water under / beside trees (their reflection, drawn)"""
    tr = json.loads(g["terrain"].get("trees") or "[]"); out = np.zeros(len(X))
    for t in tr:
        r = t.get("r", 2.0) + 2.0
        if np.min(np.abs(X - t["x"]) + np.abs(Y - t["y"])) > 3 * r + 6: continue
        out = np.maximum(out, np.exp(-((np.hypot(X - t["x"], Y - t["y"]) / r) ** 2)))
    return out


# ---------------------------------------------------------------- STREAM
def stream(g, pts=None, valley=0, width=2.6, depth=0.55, bank=0.3, B=0.9, meander=6.0, wave=(40.0, 75.0), lim=9.0, season=None, seed=1,
           name="tg_stream", lenses=None, near=45.0, riffles=0.3, rock_at=(), rock_size=(0.6, 0.85)):
    """a stream along pts (default: the relief's stream bed VALLEYS[valley]) cut into the ground g. -> [objects]"""
    t = g["terrain"]; season = season or t["season"]; s = dict(seasons.SEASONS[season], _name=season); rnd = random.Random(seed)
    if pts is None: pts = json.loads(t["relief"])["valleys"][valley][0]
    lenses = list(lenses or [(0.0, 0.0)])
    bvh0 = _bvh(g)
    X, Y, S, TX, TY, DL = _course(pts, meander, wave, seed, lim, lenses, _obstacles(g), width / 2 * 1.4 + B * 1.6 + 0.2, zfun=lambda x, y: _hit(bvh0, x, y)); n = len(X); NX, NY = -TY, TX
    # riffles (noise along + every rock spot), width, depth
    R = _smooth((_nz(S, 26.0, seed * 3.1, 2.2) + 0.4 * _nz(S, 9.0, seed * 3.7, 4.1) - (0.5 - riffles)) / 0.22)
    rocks = []
    for j, (rx, ry) in enumerate(rock_at):
        i = int(np.argmin(np.hypot(X - rx, Y - ry))); rocks.append(i); R = np.maximum(R, _smooth(1.0 - np.abs(S - S[i]) / 5.0))
    W = width / 2 * np.clip(1 + 0.34 * _nz(S, 34.0, seed * 1.9, 5.5) + 0.12 * _nz(S, 11.0, seed * 2.6, 5.9), 0.6, 1.4) * (1 + 0.1 * (1 - R) - 0.15 * R)      # 0.6-1.4x (r1 +-12 %: a canal)
    D = depth * (1 - 0.6 * R)
    # per side: a wide mud / pebble ledge on the INSIDE of a bend (point bar), none on the outside (the grass lip drops to the water)
    th = np.unwrap(np.arctan2(TY, TX)); kap = _gauss(S, np.gradient(th) / np.maximum(np.gradient(S), 1e-3), 2.5)
    nzb = 0.22 * _nz(S, 7.0, seed * 4.3, 7.7) + 0.1 * _nz(S, 2.3, seed * 5.1, 8.8); bmin = CUT + STEP + 0.03
    BBl = np.maximum(bmin, B * (0.5 + 1.05 * np.clip(kap * 22.0, 0, 1) + nzb)); BBr = np.maximum(bmin, B * (0.5 + 1.05 * np.clip(-kap * 22.0, 0, 1) - nzb))
    BB = np.maximum(BBl, BBr)
    xs, ys, _Z = _grid(g); dxg, dyg = np.gradient(xs), np.gradient(ys)
    cell = np.abs(NX) * np.interp(X, xs, dxg) + np.abs(NY) * np.interp(Y, ys, dyg)
    K = 1.0 - _smooth((cell - 0.75) / 0.75)      # 1 = the bed is cut (fine ground), 0 = a painted ribbon draped on the coarse far ground
    lift = 0.0005 * np.maximum(0.0, DL - 30.0)
    ZLl = np.array([_hit(bvh0, X[i] + NX[i] * (W[i] + BBl[i]), Y[i] + NY[i] * (W[i] + BBl[i])) for i in range(n)])
    ZLr = np.array([_hit(bvh0, X[i] - NX[i] * (W[i] + BBr[i]), Y[i] - NY[i] * (W[i] + BBr[i])) for i in range(n)])
    Zb = np.minimum(ZLl, ZLr)
    Zw = _gauss(S, Zb, 3.0) - bank * (1 + 0.25 * _nz(S, 23.0, seed * 2.9, 6.6)) + s.get("wa_lift", 0.0)
    Zw = np.minimum(Zw, Zb - 0.06)
    # 1. CARVE the ground under the strip (k-weighted), sink 2 cm round it
    me = g.data; nv = len(me.vertices); co = np.empty(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    P0 = np.array(pts, float); _, _, dpo = _near_poly(P0, co[:, 0], co[:, 1])
    cand = np.nonzero(dpo < width / 2 * 1.4 + B * 1.6 + lim + 1.0)[0]
    kd = kdtree.KDTree(n)
    for i in range(n): kd.insert((X[i], Y[i], 0.0), i)
    kd.balance(); xy = np.array([X, Y]).T; cut = 0
    for q in cand:
        x, y = co[q, 0], co[q, 1]; _, i, d0 = kd.find((x, y, 0.0))
        if d0 > W[i] + BB[i] + 0.8: continue
        tt, a, b_, u = RD._proj(xy, i, x, y)
        lp = lambda A: A[a] * (1 - tt) + A[b_] * tt
        W_, k_, B_ = lp(W), lp(K), (lp(BBl) if u > 0 else lp(BBr)); c = abs(u) - W_
        if c < B_:
            zt = prof(c, W_, lp(Zw), lp(D), lp(ZLl) if u > 0 else lp(ZLr), B_) - (0.015 if c > B_ - 0.15 else 0.04)
            co[q, 2] -= k_ * max(0.0, co[q, 2] - zt) + 0.03 * (1 - k_); cut += 1
        elif c < B_ + 0.6:
            co[q, 2] -= 0.02 * (1 - (c - B_) / 0.6)
    me.vertices.foreach_set("co", co.ravel()); me.update(); bvh1 = _bvh(g)
    # 2. the BANK STRIP (one mesh across: lip, cut face, ledge, wet step, bed) and the WATER RIBBON
    CSF = lambda B_: [B_, B_ - 0.05, B_ - 0.1, B_ - 0.17, max(B_ - CUT, STEP + 0.04), max(B_ - CUT - 0.12, STEP + 0.03), max((B_ - CUT + STEP) / 2, STEP + 0.02), STEP + 0.01, STEP, STEP / 2, 0.0, -0.06, -0.22]
    V, F, A = [], [], dict(bc=[], bo=[], bk=[], bs=[])
    for i in range(n):
        cols = [(1, c) for c in CSF(BBl[i])] + [(0, None)] + [(-1, c) for c in reversed(CSF(BBr[i]))]
        for sd, c in cols:
            u = 0.0 if sd == 0 else sd * (W[i] + c); cc = -W[i] if sd == 0 else c; B = BBl[i] if sd >= 0 else BBr[i]
            x, y = X[i] + NX[i] * u, Y[i] + NY[i] * u
            zp = prof(cc, W[i], Zw[i], D[i], ZLl[i] if sd >= 0 else ZLr[i], B)
            z = K[i] * zp + (1 - K[i]) * (_hit(bvh0, x, y) + 0.005 + lift[i])
            z = max(z, _hit(bvh1, x, y) + 0.008)
            V.append((x, y, z)); A["bc"].append(cc); A["bo"].append(B - cc); A["bk"].append(K[i]); A["bs"].append(S[i])
    nc = 2 * len(CSF(1.0)) + 1
    F = [(i * nc + j, (i + 1) * nc + j, (i + 1) * nc + j + 1, i * nc + j + 1) for i in range(n - 1) for j in range(nc - 1)]
    strip = _mesh(name + "_bank", V, F, A, bank_mat(f"{name}_bank_{season}", s))
    FR = [-(1 + EXT / 1.3), -1.0, -0.86, -0.62, -0.34, -0.1, 0.1, 0.34, 0.62, 0.86, 1.0, 1 + EXT / 1.3]
    V, A = [], dict(wu=[], ws=[], wW=[], wd=[], wr=[], wf=[], wt=[], wk=[], wx=[], wy=[], wq=[])
    rk = [(S[i], (rnd.uniform(0.15, 0.55) * rnd.choice((-1, 1))) * W[i], rnd.uniform(*rock_size)) for i in rocks]
    for i in range(n):
        for f in FR:
            u = f * W[i]; x, y = X[i] + NX[i] * u, Y[i] + NY[i] * u
            z = K[i] * Zw[i] + (1 - K[i]) * (_hit(bvh0, x, y) + 0.012 + lift[i])
            if K[i] < 0.999: z = max(z, _hit(bvh1, x, y) + 0.012)
            dep = (Zw[i] - prof(min(0.0, abs(u) - W[i]), W[i], Zw[i], D[i], Zw[i] + 0.3, B)) / max(depth, 1e-3) if abs(f) < 1 else 0.0
            fo = 0.0
            for sr, ur, rr in rk:      # flow runs toward smaller s: the trail lies at s < sr
                dd = math.hypot(S[i] - sr, u - ur); ds = sr - S[i]
                ring = math.exp(-((dd - rr * 0.42) / 0.16) ** 2) if dd > rr * 0.3 else 1.0
                trail = math.exp(-((u - ur) / (0.22 + 0.12 * ds)) ** 2) * (1 - ds / 4.5) if 0 < ds < 4.5 else 0.0
                fo = max(fo, ring, trail * 0.8)
            V.append((x, y, z)); A["wu"].append(f); A["ws"].append(S[i]); A["wW"].append(W[i]); A["wd"].append(min(1.0, max(0.0, dep)))
            A["wr"].append(R[i]); A["wf"].append(fo); A["wk"].append(K[i]); A["wx"].append(x); A["wy"].append(y); A["wq"].append(0.0)
    A["wt"] = _tree_shade(g, np.array(A["wx"]), np.array(A["wy"])) * 0.8
    nf = len(FR); F = [(i * nf + j, (i + 1) * nf + j, (i + 1) * nf + j + 1, i * nf + j + 1) for i in range(n - 1) for j in range(nf - 1)]
    water = _mesh(name, V, F, A, water_mat(f"{name}_water_{season}", s))
    made = [water, strip]
    # 3. near things (within `near` m of a lens): rocks, pebbles on the ledges, grass over the lip, reeds, floating leaves
    for j, ((sr, ur, rr), i) in enumerate(zip(rk, rocks)):
        x, y = X[i] + NX[i] * ur, Y[i] + NY[i] * ur
        try:
            import rocks as RK
            made += _tag(RK.rock(rr, seed=seed * 10 + j, kind="round", at=(x, y, prof(abs(ur) - W[i], W[i], Zw[i], D[i], Zw[i] + 0.3, B)), grass=False, name=f"{name}_rock{j}"))
        except Exception as e: print("WATER rock skipped", e)
    pp, gp, rc, lv = [], [], [], []
    for i in range(n):
        if DL[i] > near or K[i] < 0.9: continue
        step_ = (S[min(i + 1, n - 1)] - S[max(i - 1, 0)]) / 2 or 0.25; keep = 1.0 - float(_smooth((DL[i] - near * 0.5) / (near * 0.5)))
        for sd in (1, -1):
            zl = ZLl[i] if sd > 0 else ZLr[i]; B = BBl[i] if sd > 0 else BBr[i]; c0 = B - CUT
            if c0 < STEP + 0.08: c0 = -1.0      # no ledge here (outside of a bend): no pebbles
            for _ in range(int(step_ * 1.3 * max(0.0, c0) / 0.5 + rnd.random())):      # r1 3 a metre: a dotted line; now by the ledge's width
                if rnd.random() > keep or c0 < 0: continue
                c = rnd.uniform(0.01, c0); u = sd * (W[i] + c); a_ = rnd.uniform(-0.5, 0.5) * step_
                pp.append((X[i] + NX[i] * u + TX[i] * a_, Y[i] + NY[i] * u + TY[i] * a_, prof(c, W[i], Zw[i], D[i], zl, B)))
            for _ in range(int(step_ / 0.16 + rnd.random())):
                if rnd.random() > keep: continue
                c = B + rnd.uniform(-0.12, 0.25); u = sd * (W[i] + c); a_ = rnd.uniform(-0.5, 0.5) * step_
                gp.append((X[i] + NX[i] * u + TX[i] * a_, Y[i] + NY[i] * u + TY[i] * a_, rnd.uniform(0.7, 1.25)))
            if R[i] < 0.15 and rnd.random() < step_ / 14.0 and s.get("wa_reed"):
                c = rnd.uniform(-0.1, 0.3); u = sd * (W[i] + c); rc.append((X[i] + NX[i] * u, Y[i] + NY[i] * u, prof(c, W[i], Zw[i], D[i], zl, B), rnd.uniform(0.7, 1.0)))
        if s.get("wa_leaves") and s.get("leaves"):
            for _ in range(int(step_ * W[i] * 2 * 0.8 * s["wa_leaves"] + rnd.random())):
                u = rnd.uniform(-0.9, 0.9) * W[i]; a_ = rnd.uniform(-0.5, 0.5) * step_
                lv.append((X[i] + NX[i] * u + TX[i] * a_, Y[i] + NY[i] * u + TY[i] * a_, Zw[i] + 0.012))
    if pp and s.get("pebble"): made += _tag([RD._pebbles(name + "_pebbles", pp, s["pebble"], rnd)])
    if gp and s.get("blades") and s.get("tuft_k", 1.0) > 0.1:      # grass hanging over the lip: each blade vertex on the cut ground under it (tips over the edge hang down)
        gr = P.meadow(gp, kind=s["blades"], tall=(0.2, 0.46), per=(9, 15), sway=0, name=name + "_lip")
        for vv in gr.data.vertices:      # tips over the edge hang down, never below the water (r1: blades standing in the stream)
            _, i_, _d = kd.find((vv.co.x, vv.co.y, 0.0)); vv.co.z += max(_hit(bvh1, vv.co.x, vv.co.y) - 0.01, Zw[i_] + 0.06)
        made += _tag([gr])
    if rc: made.append(_reeds(name + "_reeds", rc, s, rnd))
    if lv: made += _tag([RD._leaves(name + "_leaves", lv, s["leaves"], rnd)])
    wl = json.loads(t.get("water") or '{"streams": [], "ponds": []}')
    wl["streams"].append(dict(x=X.tolist(), y=Y.tolist(), W=W.tolist(), Zw=Zw.tolist(), D=D.tolist(), K=K.tolist(), zl=ZLl.tolist(), zr=ZLr.tolist(), B=BB.tolist(), Bl=BBl.tolist(), Br=BBr.tolist()))
    t["water"] = json.dumps(wl)
    print("STREAM", season, "samples", n, "ground verts cut", cut, "k<0.5 from s", float(S[np.argmax(K < 0.5)]) if np.any(K < 0.5) else None,
          "riffle share", round(float((R > 0.5).mean()), 2), "pebbles", len(pp), "lip blades", len(gp), "reeds", len(rc), "leaves", len(lv))
    return made


# ---------------------------------------------------------------- POND
def pond(g, centre=(13.5, 7.5), radius=(4.3, 3.0), rot=0.35, depth=0.6, bank=0.25, B=1.3, season=None, seed=2, name="tg_pond",
         reeds=True, lilies=True, reed_side=2.2, spokes=72):
    """an oval pond (wobbly rim) cut into g: muddy margin, reeds on one side (reed_side = their angle, rad), lily pads"""
    t = g["terrain"]; season = season or t["season"]; s = dict(seasons.SEASONS[season], _name=season); rnd = random.Random(seed)
    cx, cy = centre; ca, sa = math.cos(rot), math.sin(rot)
    def wl(th):      # the waterline point (local) at angle th
        k = 1.0 + 0.09 * noise.noise(Vector((math.cos(th) * 1.3, math.sin(th) * 1.3, seed * 1.7))) + 0.04 * noise.noise(Vector((math.cos(th) * 3.1, math.sin(th) * 3.1, seed * 2.3)))
        return radius[0] * math.cos(th) * k, radius[1] * math.sin(th) * k
    def world(lx, ly): return cx + lx * ca - ly * sa, cy + lx * sa + ly * ca
    TH = [2 * math.pi * j / spokes for j in range(spokes)]
    RIM = [wl(th) for th in TH]; RL = [math.hypot(*p) for p in RIM]
    BS = [max(CUT + STEP + 0.03, B * (0.45 + 0.6 * (0.5 + 0.5 * math.cos(th - reed_side - 1.6)) + 0.25 * noise.noise(Vector((math.cos(th) * 2.2, math.sin(th) * 2.2, seed * 3.3))))) for th in TH]      # the margin wide on one side (a trodden mud shore), thin under the reeds
    bvh0 = _bvh(g)
    ZL = [_hit(bvh0, *world(p[0] * (1 + b_ / r), p[1] * (1 + b_ / r))) for p, r, b_ in zip(RIM, RL, BS)]
    Zw = min(ZL) - bank + s.get("wa_lift", 0.0) * 0.5
    Zw = min(Zw, min(ZL) - 0.06)
    def polar(x, y):
        lx, ly = (x - cx) * ca + (y - cy) * sa, -(x - cx) * sa + (y - cy) * ca
        th = math.atan2(ly / radius[1], lx / radius[0]) % (2 * math.pi); j = th / (2 * math.pi) * spokes; j0 = int(j) % spokes; f = j - int(j)
        r = RL[j0] * (1 - f) + RL[(j0 + 1) % spokes] * f; zl = ZL[j0] * (1 - f) + ZL[(j0 + 1) % spokes] * f; b_ = BS[j0] * (1 - f) + BS[(j0 + 1) % spokes] * f
        return math.hypot(lx, ly) - r, r, zl, b_
    me = g.data; nv = len(me.vertices); co = np.empty(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    R0 = max(radius) * 1.15 + max(BS) + 1.0; cand = np.nonzero(np.hypot(co[:, 0] - cx, co[:, 1] - cy) < R0)[0]
    for q in cand:
        c, r, zl, b_ = polar(co[q, 0], co[q, 1])
        if c < b_: co[q, 2] = min(co[q, 2], prof(c, r, Zw, depth, zl, b_) - (0.015 if c > b_ - 0.15 else 0.04))
        elif c < b_ + 0.6: co[q, 2] -= 0.02 * (1 - (c - b_) / 0.6)
    me.vertices.foreach_set("co", co.ravel()); me.update(); bvh1 = _bvh(g)
    CSF = lambda B_: [B_, B_ - 0.05, B_ - 0.1, B_ - 0.17, max(B_ - CUT, STEP + 0.04), max((B_ - CUT) * 0.66, STEP + 0.03), max((B_ - CUT) * 0.4, STEP + 0.02), STEP + 0.01, STEP, STEP / 2, 0.0, -0.08, -0.3]
    V, A = [], dict(bc=[], bo=[], bk=[], bs=[]); CS = CSF(1.0)
    for j, th in enumerate(TH):
        p, r = RIM[j], RL[j]; ux, uy = p[0] / r, p[1] / r; b_ = BS[j]
        for c in CSF(b_):
            x, y = world(p[0] + ux * c, p[1] + uy * c); z = max(prof(c, r, Zw, depth, ZL[j], b_), _hit(bvh1, x, y) + 0.008)
            V.append((x, y, z)); A["bc"].append(c); A["bo"].append(b_ - c); A["bk"].append(1.0); A["bs"].append(th * r)
    nc = len(CS); F = [(j * nc + i, ((j + 1) % spokes) * nc + i, ((j + 1) % spokes) * nc + i + 1, j * nc + i + 1) for j in range(spokes) for i in range(nc - 1)]
    strip = _mesh(name + "_bank", V, F, A, bank_mat(f"{name}_bank_{season}", s))
    RHO = [0.0, 0.22, 0.45, 0.66, 0.82, 0.92, 1.0]
    V, A = [], dict(wu=[], ws=[], wW=[], wd=[], wr=[], wf=[], wt=[], wk=[], wx=[], wy=[], wq=[])
    for j, th in enumerate(TH):
        p, r = RIM[j], RL[j]
        for rho in RHO + [1 + EXT / r]:
            x, y = world(p[0] * rho, p[1] * rho); V.append((x, y, Zw))
            A["wu"].append(rho); A["ws"].append(th * r); A["wW"].append(r); A["wd"].append(min(1.0, 1.4 * (1 - rho) ** 1.3) if rho < 1 else 0.0)      # shallow band at the margin, deep only in the middle (r1 1 - rho^2: a navy disc)
            A["wr"].append(0.0); A["wf"].append(0.0); A["wk"].append(1.0); A["wx"].append(x); A["wy"].append(y); A["wq"].append(1.0)
    A["wt"] = _tree_shade(g, np.array(A["wx"]), np.array(A["wy"])) * 0.8
    nr = len(RHO) + 1; F = [(j * nr + i, ((j + 1) % spokes) * nr + i, ((j + 1) % spokes) * nr + i + 1, j * nr + i + 1) for j in range(spokes) for i in range(nr - 1)]
    water = _mesh(name, V, F, A, water_mat(f"{name}_water_{season}", s))
    made = [water, strip]
    if reeds and s.get("wa_reed"):
        rc = []
        for j, th in enumerate(TH):
            dth = (th - reed_side + math.pi) % (2 * math.pi) - math.pi; gate = noise.noise(Vector((th * 2.6, seed * 0.7, 9.1)))      # clumps in irregular groups with gaps (r1: an even fringe)
            if abs(dth) > 1.15 or gate < -0.15 or rnd.random() > 0.6: continue
            for _ in range(rnd.choice((1, 1, 2, 3))):
                c = rnd.uniform(-0.4, 0.5); p, r = RIM[j], RL[j]; x, y = world(p[0] * (1 + c / r), p[1] * (1 + c / r))
                rc.append((x, y, prof(c, r, Zw, depth, ZL[j], BS[j]), rnd.uniform(0.5, 1.25) * (1 - 0.35 * abs(dth))))
        if rc: made.append(_reeds(name + "_reeds", rc, s, rnd))
    if lilies and s.get("wa_lily"):
        pads = []
        for _ in range(int(14 * (0.5 if season == "autumn" else 1.0))):
            th = reed_side + math.pi * 0.75 + rnd.uniform(-0.9, 0.9); rho = rnd.uniform(0.35, 0.85); p = wl(th)
            x, y = world(p[0] * rho, p[1] * rho); pads.append((x, y, Zw + 0.006, rnd.uniform(0.13, 0.27) * (0.7 if season == "spring" else 1.0)))
        made.append(_pads(name + "_lily", pads, s, rnd))
    if s.get("wa_leaves") and s.get("leaves"):
        lv = []
        for _ in range(int(radius[0] * radius[1] * 3 * s["wa_leaves"])):
            th = rnd.uniform(0, 6.283); rho = math.sqrt(rnd.random()) * 0.92; p = wl(th); x, y = world(p[0] * rho, p[1] * rho); lv.append((x, y, Zw + 0.012))
        made += _tag([RD._leaves(name + "_leaves", lv, s["leaves"], rnd)])
    wlj = json.loads(t.get("water") or '{"streams": [], "ponds": []}')
    wlj["ponds"].append(dict(c=[cx, cy], a=radius[0], b=radius[1], rot=rot, rl=RL, zl=ZL, Zw=Zw, D=depth, B=max(BS), bs=BS))
    t["water"] = json.dumps(wlj)
    print("POND", season, "level", round(Zw, 3), "cut verts", len(cand))
    return made


# ---------------------------------------------------------------- z_at (field_ground.z_at calls it once a water piece ran)
_CACHE = {}


def bed_z(js, x, y, z):
    """the ground at (x, y) as the water piece cut it: the bed under the water, the bank profile, else z"""
    wl = _CACHE.get(js)
    if wl is None:
        wl = _CACHE[js] = json.loads(js)
        for st in wl["streams"]: st["xy"] = np.array([st["x"], st["y"]]).T
    for st in wl.get("streams", []):
        d2 = ((st["xy"] - (x, y)) ** 2).sum(1); i = int(d2.argmin())
        if d2[i] > (st["W"][i] + st["B"][i] + 3.0) ** 2: continue
        tt, a, b, u = RD._proj(st["xy"], i, x, y); lp = lambda k: st[k][a] * (1 - tt) + st[k][b] * tt
        c = abs(u) - lp("W")
        B_ = lp("Bl") if u > 0 else lp("Br")
        if c < B_: k = lp("K"); z = k * prof(c, lp("W"), lp("Zw"), lp("D"), lp("zl") if u > 0 else lp("zr"), B_) + (1 - k) * z
    for p in wl.get("ponds", []):
        ca, sa = math.cos(p["rot"]), math.sin(p["rot"]); lx, ly = (x - p["c"][0]) * ca + (y - p["c"][1]) * sa, -(x - p["c"][0]) * sa + (y - p["c"][1]) * ca
        th = math.atan2(ly / p["b"], lx / p["a"]) % (2 * math.pi); n = len(p["rl"]); j = th / (2 * math.pi) * n; j0 = int(j) % n; f = j - int(j)
        r = p["rl"][j0] * (1 - f) + p["rl"][(j0 + 1) % n] * f; c = math.hypot(lx, ly) - r; b_ = p["bs"][j0] * (1 - f) + p["bs"][(j0 + 1) % n] * f
        if c < b_: z = prof(c, r, p["Zw"], p["D"], p["zl"][j0] * (1 - f) + p["zl"][(j0 + 1) % n] * f, b_)
    return z


# ---------------------------------------------------------------- the demo (on pieces 1-7)
# The stream runs in the relief's stream bed across the valley floor ~35 m behind the stage (the birches of piece 7 on its
# near bank), round the bend and up the valley (far: the painted ribbon); riffles with stones in the close view; a pond
# right of the field path (the wide lens), reeds on its far side.
STREAM_CAM = (35.0, 40.5)      # on the far bank, looking back across the riffle + stones to the near bank's birches (Czech 24.25: stream, bank, birches behind)
STREAM_AIM = (30.0, 33.6)
STREAM_H = 2.6                 # m over the ground at the camera; the aim sits on the water
POND_CAM, POND_AIM, POND_H = (9.6, 4.4), (14.2, 9.2), 2.3      # from the field edge looking north-east: reeds on the far side, the clump + bank behind (r1 from the north: the clump's shadow lay over the pond + lens)
ROCK_AT = [(30.2, 35.3), (32.6, 35.2), (2.5, 35.9)]
POND = dict(centre=(14.0, 8.6), radius=(3.6, 2.5), rot=0.25, reed_side=1.25)      # clear of the field ditch (its end at (11, 10)) and the shoot field (y < 4)
LENSES = [(0.35, -4.6), (10.0, -24.0), STREAM_CAM, POND_CAM]      # the ground spots of the low lenses (dense course + near geometry); the valley / high lenses see the far ribbon


def _stream_lens(g):
    """the close stream lens from the built course (it meanders): on the far (north) bank 6.9 m off the stream centre nearest
    STREAM_AIM and 5 m back along it -> (cam xy, aim xyz)"""
    wl = json.loads(g["terrain"]["water"])["streams"][0]; X, Y = np.array(wl["x"]), np.array(wl["y"])
    i = int(np.argmin(np.hypot(X - STREAM_AIM[0], Y - STREAM_AIM[1]))); j0, j1 = max(i - 4, 0), min(i + 4, len(X) - 1)
    tx, ty = X[j1] - X[j0], Y[j1] - Y[j0]; l = math.hypot(tx, ty) or 1.0; tx, ty = tx / l, ty / l; nx, ny = -ty, tx
    if ny > 0: nx, ny = -nx, -ny      # n points south: the lens stands north of the water
    return (float(X[i] - nx * 6.9 - tx * 5.0), float(Y[i] - ny * 6.9 - ty * 5.0)), (float(X[i]), float(Y[i]), float(wl["Zw"][i]))


def _stream_view(g, cam, aim):
    """the close stream lens + the pond lens on the built ground"""
    zp = json.loads(g["terrain"]["water"])["ponds"][0]["Zw"]
    return [("stream", (cam[0], cam[1], FG.z_at(g, *cam) + STREAM_H), aim, 24),
            ("pond", (POND_CAM[0], POND_CAM[1], FG.z_at(g, *POND_CAM) + POND_H), (POND_AIM[0], POND_AIM[1], zp), 24)]


try:
    import trees as _TR
    VIEWS = list(_TR.VIEWS) + [("stream", (STREAM_CAM[0], STREAM_CAM[1], 0.3), (STREAM_AIM[0], STREAM_AIM[1], -2.6), 24)]      # build() puts the real heights in
    VIEW_FOCUS = dict(_TR.VIEW_FOCUS, stream=(STREAM_AIM[0], STREAM_AIM[1], 0.0), pond=(POND_AIM[0], POND_AIM[1], 0.0))
except Exception: VIEWS, VIEW_FOCUS = None, {}


def _bank_meadow(g, season, cam, aim, name):
    """piece 5's meadow round the close stream lens (its own lens: the demo's meadow is sparse 60 m out); the ground's
    cover attribute keeps the old meadow's cover too; no blade in the water or on the bank face"""
    import grass as GR
    me = g.data; old = np.empty(len(me.vertices), np.float32); has = me.attributes.get("mead") is not None
    if has: me.attributes["mead"].data.foreach_get("value", old)
    ax, ay = aim[0] - cam[0], aim[1] - cam[1]
    made = GR.meadow(g, centre=cam, radius=16.0, keep_off=GR.FEET + RD.keep_off(g), lenses=[(cam[0], cam[1], ax, ay, 40.0)], fall=10.0, name=name, season=season, flowers=False)      # the drifts are piece 5's (r1: a buttercup drift filled the pond lens)
    if has:      # the new cover only in front of this lens (its points elsewhere are dropped below)
        new = np.empty(len(me.vertices), np.float32); me.attributes["mead"].data.foreach_get("value", new)
        gc = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", gc); gc = gc.reshape(-1, 3); vx, vy = gc[:, 0] - cam[0], gc[:, 1] - cam[1]
        front = (vx * ax + vy * ay) / np.maximum(np.hypot(vx, vy) * math.hypot(ax, ay), 1e-6) >= math.cos(math.radians(42.0))
        me.attributes["mead"].data.foreach_set("value", np.where(front, np.maximum(old, new), old).astype(np.float32)); me.update()
    xs, ys, Z = _grid(g); z0 = np.empty(len(me.vertices), np.float32); me.attributes["wz0"].data.foreach_get("value", z0); D = Z - z0.reshape(Z.shape)
    for o in made:
        if o.type != "MESH" or not len(o.data.vertices): continue
        n = len(o.data.vertices); co = np.empty(n * 3); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        vx, vy = co[:, 0] - cam[0], co[:, 1] - cam[1]; cosa = (vx * ax + vy * ay) / np.maximum(np.hypot(vx, vy) * math.hypot(ax, ay), 1e-6)
        dead = np.nonzero((GR._bilin(xs, ys, D, co[:, 0], co[:, 1]) < -0.06) | (cosa < math.cos(math.radians(42.0))))[0]      # and only in front of its lens (r1: the 8 m all-round ring put blades into the stage lens)
        if len(dead) and o.name.startswith(name):
            bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in dead], context="VERTS"); bm.to_mesh(o.data); bm.free()
    return _tag(made)


def build(g, season=None):
    """this piece on the ground g (pieces 1-7 already there)"""
    global VIEWS
    season = season or g["terrain"]["season"]
    z0 = carve_begin(g)
    made = stream(g, season=season, lenses=LENSES, rock_at=ROCK_AT) + pond(g, season=season, **POND)
    carve_end(g, z0)
    cam, aim = _stream_lens(g)
    made += _bank_meadow(g, season, cam, aim, "tg_meadow_w") + _bank_meadow(g, season, POND_CAM, POND_AIM, "tg_meadow_wp")
    if VIEWS: VIEWS = [v for v in VIEWS if v[0] not in ("stream", "pond")] + _stream_view(g, cam, aim)
    VIEW_FOCUS["stream"] = (aim[0], aim[1], 0.0)
    return made


def demo(season="summer"):
    """for show_terrain.py: piece 7's demo place + the stream and the pond"""
    import importlib, trees as TR; importlib.reload(TR)
    objs = TR.demo(season); g = objs[0]
    return objs + build(g, season)


def rebuild(season=None):
    """iteration helper: drop this piece's objects + materials, put the ground back, build again (pieces 1-7 untouched;
    blades / tree points dropped by the last build stay dropped)"""
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.get(TAG)]: bpy.data.objects.remove(o, do_unlink=True)
    for c in [c for c in bpy.data.collections if c.name.startswith("tg_meadow_w")]:
        for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for m in [m for m in bpy.data.materials if m.name.startswith(("tg_stream", "tg_pond"))]: bpy.data.materials.remove(m)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    g = sc.objects["tg_field"]
    return build(g, season or g["terrain"]["season"])

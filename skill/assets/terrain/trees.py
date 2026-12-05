"""TERRAIN 7: NEAR TREES (step 5, the world kit; overnight run 2026-12-05, the raised bar: the first sheet at the refs' level).
Hero trees the lens can stand beside, and the single trees, clumps and tree lines of a place, on the ground of pieces
1-6. Piece 2 (relief.forest) keeps the mid / far forest on the hills; these hand over to it at mid distance in its tones.
    import field_ground as FG, trees as TR
    g = FG.ground(...); ...                                  # pieces 1-6 first (roads, fields: the lines read them)
    T  = TR.single(x, y, "oak", size=1.0)                    # -> [dict(kind, x, y, size, rot, blossom)]
    T += TR.clump((x, y), n=5, radius=5.0, kinds=("spruce", "oak", "birch"), seed=3)
    T += TR.line([(x, y), ...], spacing=8.0, kind="poplar", side=4.0)      # along any polyline, `side` m to its left
    T += TR.road_line(g, road=0, side=4.5, along=(a0, a1), kind="poplar")  # along a road of g (roads.road wrote them)
    T += TR.stream_line(g, side=6.0, along=(a0, a1), kind="birch")         # along the relief's stream bed (VALLEYS)
    T += TR.field_line(g, field=i, edge=j, kind="oak")                     # along a field margin (fields.fields wrote them)
    TR.plant(g, T, season=None, lenses=[(x, y, z), ...], hero=50.0, keep_off=[(x, y, r)], seed=7)
  kinds   = oak, lime (round leafy), spruce, pine (conifers), birch, poplar; size = x the kind's real height
  lenses  = the film's camera spots: geometry LOD 0 (sprigs, roots, fine twigs, snow pads) within `hero` m, LOD 1 past it
  plant() drops (and prints) any tree on a road bed or its verge, inside a field (its margin strip is allowed: tree
  lines), in the stream bed, or whose crown would hang over the stage people (keep_off); writes g["terrain"]["trees"].

FEATURE LIST (refs: terrain/ref/FEATURES_trees.md, frames terrain/ref/trees/, zoomed 4x; NO ref for a close bare birch,
bare broadleaf in the Czech look, close poplar / pine in the house 3D look, blossom: knowledge in the house style, said so):
  [1] SPRUCE (Czech 12 close, Sniper 46 whole): a narrow cone ~3.5x as tall as wide (hero 16 m), stacked TIERS; each
      tier a ring of drooping branch "roofs" (a ridge along the branch, two flat sides): seen from the side a stack of
      "^" chevrons, lit top faces, dark under faces, deep navy gaps toward the trunk; the trunk shows only at the foot.
  [2] ROUND LEAFY oak / lime (Czech 12 left, Czech 31, Train 16): the crown 6-12 big lumpy masses on the main limbs,
      SMALL LEAF SPRIGS standing out of every mass at the silhouette (Czech 12: pinnate sprigs against the sky), the
      masses lit pale on the sun side / top, dark blue-green under and inside, gaps where the trunk + limbs show; oak
      broad and irregular (~12 x 11 m), lime a taller dome (~9 x 14 m); trunk short, crown ~2/3 of the height.
  [3] BIRCH (Czech 22.6 line, Czech 31): slim white trunk with black dashes, black rough base, 9-12 m, a slight lean; the
      crown a loose cluster of small masses on thin drooping limbs from ~1/3 up, the trunk seen through it.
  [4] POPLAR (Mirror 33.5, ink: shape only): a column ~4.5x as tall as wide (16 x 3.5 m), lumpy masses stacked up the
      trunk, short steep limbs; in rows ~8 m apart along a road.
  [5] PINE (Scots: knowledge; Plane 26 umbrella clusters for the crown shape): tall bare trunk, grey-brown furrowed low,
      ORANGE RED-BROWN flaky upper trunk, a few crooked limbs carrying flat needle clumps with spiky needle sprigs.
  [6] BARK per kind: oak / lime grey-brown furrows, birch white + black dashes, pine as [5], spruce dark grey-brown,
      poplar grey; drawn 2 tones by N.L + marks; dark soil band at the root.
  [7] GROUND CONTACT: root flare (buttress lobes sunk into the ground), a soft dark shade pool under the crown (the
      ground's own shade colour, blue on snow), the meadow's blades meet the trunk (piece 5's blades stand round it).
  [8] GROUPINGS: single hero trees framing the near ground (Czech 12: cropped by the frame edge); clumps of 3-7 mixed
      sizes; LINES along a field margin, a road (poplars) and a stream (birches, Czech 22.6), irregular spacing, a gap
      here and there; never on a road bed, never inside a field, never under the stage people.
  [9] SEASONS: summer greens per kind (spruce cool blue-green, oak / lime deep green, birch a lighter yellow-green);
      AUTUMN (Czech 31 / 38, Train 34): oak brown-orange, birch yellow, lime gold, poplar yellow, conifers stay dark
      green, fallen leaves on the ground under the deciduous; WINTER (Sniper 27 / 46 / 56, lawn 17.3): deciduous bare
      with fine twigs (a dark grey-purple twig mass in the crown's outline) + a snow line on the upper side of the big
      limbs, snow PADS on the spruce tiers (cream top, blue underside) and snow caps on the pine clumps; SPRING (lawn 5:
      a duller lime-olive; fresh pale greens; blossom = knowledge: a pale pink-white crown + petals under it).
  [10] LOD: near = geometry (LOD 0: sprigs, fine twigs, pads, root lobes); mid = the same tree simpler (LOD 1: low-poly
      masses, no sprigs, fewer tiers); the crown colour eases from the kind's near tones to piece 2's forest tones
      (seasons crowns / conifer) between `ease` metres from the lens, so a tree line running out to the forest has no seam.
BUILT AS: per kind + LOD (+ bare in winter) ONE prototype mesh (Python: tubes for trunk / limbs / twigs, displaced
icospheres for the leaf masses, 6-vertex leaf outlines for the sprigs, roof cards for the spruce), instanced by Geometry
Nodes (Instance on Points, like relief.forest) with per-tree crown colours "cl" / "cs" (instance attributes). Every leaf
of a sprig carries the crown's smooth normal (blend of its mass's and the crown's): the sprigs make the leafy outline,
the light reads as big lit / shade masses (Czech 12), never a noise of leaves. Drawn materials (FLOOR switch: the light
field wires them like the props): crowns 3 tones by N.L (relief._tone: the forest's own drawn tones) x inner darkness x
painted leaf marks at 2 scales (the fine one only near); spruce cards: under faces dark, navy toward the trunk; bark 2
tones + marks per kind; snow pads cream / blue. Pools = one see-through mesh draped on z_at. Autumn leaves / spring petals
= roads._leaves on the ground under the deciduous near a lens.
MEASURED (show_terrain.py's build + its grab under "clear" as-is, grabs trees_ours/; WORLD-HAZE DIAGNOSTIC trees_ours/diag_world/ =
haze 60-700 m 0.6, falloff edge 0.9 in memory only; the close views tree / pine light-focus their tree (VIEW_FOCUS: with the
stage focus the presets' near-lens term darkened them x0.6); tones shade / mid / lit, richness LC / ED as grass.py; sheet
terrain/trees_check.jpg): summer oak #2b4841 / #4e754b / #6a9258 vs Czech 12 round #31493e / #517948 / #62884d, spruce
#142432 / #4b6950 / #618164 vs Czech 12 #0f1c2c / #43634f / #587e58, birch #324a36 / #7e9a67 / #90aa7e vs Czech 22.6 #2f353b /
#82966a / #96b668; autumn oak #7b390a / #b26b36 / #c98c5d vs Czech 31 #8a4c1b / #ba7231 / #d89751, birch yellow #b28920 /
#c09c43, lime gold #b37e1b / #bb862b (lawn 18.8 orange #c76005 / #dd922e); spring oak #293800 / #6d7f06 / #95a535 vs lawn 5
#353f03 / #686806 / #888212; winter snow on the spruce lit #cbcad1 vs Sniper 46 #dfd8cf. Richness: oak crown 13 / 9 vs Czech 12
7 / 7 (theirs DOF-soft), spruce 27 / 23 vs 22 / 26, tree line mid 48 / 38 vs Czech 22.6 44 / 41, winter twigs 54 / 36 vs lawn
17.3 54 / 33, snow on pines 63 / 36 vs Sniper 46 61 / 51, autumn crown 15 / 12 vs Czech 31 11 / 16, canopy edge 11 / 7 vs
Czech 12 16 / 16, bark 43 / 37 vs lawn 5 30 / 28. Regressions (fields_ours vs trees_ours, same boxes): road at the feet, near
field, patchwork, valley forest identical; changed only where a tree now stands (stage: the oak's crown over the top-left
2/3, the lone birch at the right verge). look_check: 62 flags on 26 stills (piece 6: 74 on 19), same kinds; the stage /
low p10 now inside the refs' range (the trees bring the darks); high sat on the close crowns = the tree refs' own (lawn 5 /
18.8 flag it too). STILL BELOW: the canopy outline has fewer leaf edges than Czech 12; spruce snow ~35 % vs ~55 % cover, a
step grey, darks near-black vs navy; birch crowns stacked round masses (Czech 22.6 airier); pine clumps disc-like
(knowledge); autumn oak a step darker / redder than Czech 31; bark busier than lawn 5.
FIX ROUND 1 (lead, 6 offs): spruce = 2 snow cushions on every roof + a leader cap + rare roof-top snow (snow_th): cover 59 % vs
Sniper 46 52 %, snow lit #e3dcd6 vs #e5dcd1; rim leaf clusters standing out of the masses: canopy edge LC / ED 23 / 18 vs Czech
12 16 / 16; birch = small hanging clusters on thin up-angled limbs (58 / 44 vs Czech 22.6 43 / 41); Scots pine = 4 tilted broken
pads of small masses on crooked limbs (knowledge); autumn oak #a65f04 / #be7f35 / #ca8d4a vs Czech 31 #8a4c1b / #ba7231 /
#d89751; oak limbs taper + bend in 4 segments with a leader, 14-sided trunk, bark 26 / 22 vs lawn 5 30 / 28; winter lace of
fine twigs (72 / 47 vs lawn 17.3 54 / 33). Left: a thin near-black seam where the snow pads meet the roofs (darkest 15 %
#0c1719 vs navy #16293f); spring oak a step lighter than lawn 5 after the new oak shape."""
import json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons
import relief as R
OLD_TO_LIGHT = R.OLD_TO_LIGHT      # = presets.OLD_TO_LIGHT: the drawn N.L the light field is meant to re-aim

KINDS = ("oak", "lime", "spruce", "pine", "birch", "poplar")
DECID = ("oak", "lime", "birch", "poplar")
CONIF = ("spruce", "pine")
# real size of each kind at size 1 (m): (height, crown radius) - the crown radius is what keep_off / pools / lines use
SIZE = dict(oak=(11.0, 5.6), lime=(13.5, 4.4), spruce=(16.0, 2.7), pine=(15.0, 3.0), birch=(11.0, 2.0), poplar=(16.0, 1.8))
EASE = (35.0, 110.0)      # m from the nearest lens: the crown colour eases from the kind's near tones to piece 2's forest tones
HERO = 50.0               # m (3D) from the nearest lens: LOD 0 geometry inside, LOD 1 past it


# ---------------------------------------------------------------- mesh building (plain lists, one mesh per prototype)
class _B:
    def __init__(s):
        s.V, s.F, s.M, s.NR = [], [], [], []
        s.A = dict(bz=[], ba=[], ao=[], bv=[], lv=[])

    def v(s, co, nrm, ba=0.0, ao=1.0, bv=0.5, lv=0.0):
        s.V.append((co[0], co[1], co[2])); s.NR.append(tuple(nrm))
        A = s.A; A["bz"].append(co[2]); A["ba"].append(ba); A["ao"].append(ao); A["bv"].append(bv); A["lv"].append(lv)
        return len(s.V) - 1

    def f(s, idx, mi): s.F.append(tuple(idx)); s.M.append(mi)


def _frame(d):
    d = d.normalized(); a = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = d.cross(a).normalized(); return u, d.cross(u)


def _tube(B, pts, rads, n, mi, lv, flare=None, ao=1.0, flare_n=1):
    """a tapered tube through pts (rings of n + 1 verts: the bark's around-coordinate never wraps); flare = (k, lobes,
    phase) widens the first ring into root buttresses"""
    rings = []
    for k, (p, r) in enumerate(zip(pts, rads)):
        u, w = _frame(pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)])
        ring = []
        for i in range(n + 1):
            a = 2.0 * math.pi * i / n; rad = u * math.cos(a) + w * math.sin(a); rr = r
            if flare and k < flare_n: rr *= 1.0 + flare[0] * max(0.0, math.cos(flare[1] * a + flare[2])) ** 2
            ring.append(B.v(p + rad * rr, rad, ba=i / n, lv=lv, ao=ao))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n): B.f((r0[i], r0[i + 1], r1[i + 1], r1[i]), mi)


def _limb(rnd, p0, d, length, r0, r1, bend=0.22, up=0.0, segs=3):
    pts, dd = [p0], d.normalized()
    for _ in range(segs):
        dd = (dd + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * bend + Vector((0.0, 0.0, up))).normalized()
        pts.append(pts[-1] + dd * (length / segs))
    return pts, [r0 + (r1 - r0) * k / segs for k in range(segs + 1)], dd


def _tilt(axis, ang, az):
    u, w = _frame(axis); return (axis.normalized() * math.cos(ang) + (u * math.cos(az) + w * math.sin(az)) * math.sin(ang)).normalized()


_ICO = {}


def _ico(sub):
    if sub not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
        _ICO[sub] = ([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]); bm.free()
    return _ICO[sub]


def _blob(B, c, r, sub, mi, cc, seed, squash=0.82, bv=0.5, lv=2.0, keep=0.35):
    """a lumpy leaf mass (displaced icosphere): normals = its own radial blended with the crown's (keep = how much of
    its own: the masses read, the light stays one big lit / shade side); ao = 0 on the side facing the crown's middle"""
    vs, fs = _ico(sub); base = len(B.V); out = []
    for q in vs:
        k = 1.0 + 0.16 * noise.noise(q * 1.3 + Vector((seed, 0.0, 0.0))) + 0.06 * noise.noise(q * 3.6 + Vector((0.0, seed, 0.0)))
        co = c + Vector((q.x * r * k, q.y * r * k, q.z * r * k * (squash if q.z > 0 else squash * 0.72)))
        cr = (co - cc); cr = cr.normalized() if cr.length > 1e-4 else q
        nrm = (q * keep + cr * (1.0 - keep)).normalized()
        ao = 0.5 + 0.5 * q.dot(cr)
        B.v(co, nrm, ao=ao, bv=bv, lv=lv); out.append((co, nrm, q, ao))
    for f in fs: B.f([base + i for i in f], mi)
    return out


_LEAF = ((-0.5, 0.0), (-0.25, 0.42), (0.15, 0.5), (0.5, 0.0), (0.15, -0.5), (-0.25, -0.42))      # a leaf outline: round stem end, pointed tip


def _sprig(B, rnd, base, d, nrm, L_, ll, lw, nleaf, mi, bv, ao, spread=0.6):
    """a leaf sprig on a leaf mass: leaves in pairs along a stem + one at the tip, all with the crown's normal, each its
    own value (bv: the leafy texture over the darker mass = Czech 12's leaves with dark gaps)"""
    side = d.cross(nrm); side = side.normalized() if side.length > 1e-4 else _frame(d)[0]
    for k in range(nleaf):
        bv_ = 0.5 * bv + 0.5 * rnd.random()
        tip = k == nleaf - 1; t = 1.0 if tip else (k // 2 + 1) / (nleaf // 2 + 1)
        p = base + d * (L_ * t); sg = 1.0 if k % 2 else -1.0
        ld = d if tip else (d * (1.0 - spread) + side * sg * spread).normalized()
        ls = ld.cross(nrm); ls = ls.normalized() if ls.length > 1e-4 else side
        ls = (ls + nrm * rnd.uniform(-0.5, 0.5)).normalized()      # a little twist: never all flat in one plane
        s_ = rnd.uniform(0.8, 1.2); idx = []
        for px, py in _LEAF:
            co = p + ld * ((px + 0.5) * ll * s_) + ls * (py * lw * s_)
            idx.append(B.v(co, nrm, ao=ao, bv=bv_, lv=3.0))
        B.f(idx, mi)


# ---------------------------------------------------------------- the kinds
def _trunk(B, rnd, h, r, n=10, flare=(0.55, 5, 0.0), lean=0.0, bends=4, sink=0.35):
    pts, rads = [Vector((0.0, 0.0, -sink))], [r * 1.3]
    dd = Vector((lean, 0.0, 1.0)).normalized()
    for k in range(1, bends + 1):
        dd = (dd + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.0)) * 0.05).normalized()
        pts.append(pts[-1] + dd * ((h + sink) / bends)); rads.append(r * (1.0 - 0.55 * k / bends))
    pts.insert(1, Vector((0.0, 0.0, 0.0))); rads.insert(1, r * 1.22); pts.insert(2, Vector((0.0, 0.0, 0.75))); rads.insert(2, r * 1.0)      # root flare: buttresses from the ground to ~0.7 m
    _tube(B, pts, rads, n, 1, 0.0, flare=(flare[0], flare[1], rnd.uniform(0, 6.28)), flare_n=2)
    return pts, rads


def _crown_broad(B, rnd, kind, lod, bare):
    """oak / lime / birch / poplar: trunk + limbs (+ twigs bare) + leaf masses with sprigs (LOD 0)"""
    H, CR = SIZE[kind]
    P_ = dict(      # trunk h to the limbs, trunk r, limbs n, limb tilt (deg from up), limb length, sub per limb, mass r, sprig (len, leaf l, leaf w, leaves), squash
        oak=dict(th=3.2, tr=0.42, n=5, tilt=(48, 70), ln=(4.6, 5.8), sub=3, mr=(1.6, 2.2), sp=(0.7, 0.24, 0.12, 7), sq=0.8, top=1.0),
        lime=dict(th=3.0, tr=0.36, n=6, tilt=(18, 30), ln=(4.4, 5.6), sub=3, mr=(1.5, 2.0), sp=(0.62, 0.22, 0.18, 5), sq=0.9, top=1.0),
        birch=dict(th=3.0, tr=0.17, n=14, tilt=(18, 38), ln=(1.4, 2.6), sub=3, mr=(0.42, 0.68), sp=(0.36, 0.13, 0.085, 7), sq=0.75, top=0.9),
        poplar=dict(th=1.8, tr=0.32, n=14, tilt=(10, 22), ln=(1.8, 3.0), sub=2, mr=(1.0, 1.45), sp=(0.4, 0.15, 0.11, 5), sq=1.05, top=1.0))[kind]
    trunk_h = H * (0.95 if kind in ("birch", "poplar") else 0.45)
    tp, tr_ = _trunk(B, rnd, trunk_h, P_["tr"], n=14 if lod == 0 else 6, bends=6 if lod == 0 else 4, flare=(0.6 if kind != "poplar" else 0.4, 5 if kind != "birch" else 4, 0.0),
                     lean=rnd.uniform(0.02, 0.06) if kind == "birch" else 0.0)
    nside = (6, 8, 6, 3) if lod == 0 else (5, 4, 3, 3)      # fix round: round limbs near (5 sides read as faceted boards)
    masses, ends, mids = [], [], []
    cc = Vector((0.0, 0.0, H * (0.6 if kind in ("oak", "lime") else 0.58)))      # the crown's middle
    for i in range(P_["n"]):
        f = i / max(1, P_["n"] - 1)
        if kind in ("birch", "poplar"):      # limbs all up the trunk
            z0 = P_["th"] + f * (trunk_h * 0.92 - P_["th"])
            seg = min(len(tp) - 2, int(z0 / trunk_h * (len(tp) - 1))); p0 = tp[seg] + (tp[seg + 1] - tp[seg]) * 0.5
            p0 = Vector((p0.x, p0.y, z0))
        else:      # fix round: limbs leave the trunk at spread heights, one a leader (never a symmetric Y)
            p0 = Vector((tp[-1].x, tp[-1].y, P_["th"] + (rnd.uniform(-0.6, 1.4) if i else 1.2)))
        az = i * 2.399 + rnd.uniform(-0.4, 0.4)
        tilt = math.radians(rnd.uniform(*P_["tilt"])) * (1.0 - 0.45 * f if kind in ("birch", "poplar") else (0.4 if i == 0 else rnd.uniform(0.8, 1.1)))
        ln = rnd.uniform(*P_["ln"]) * (1.0 - 0.55 * f ** 2 if kind in ("birch", "poplar") else (1.15 if i == 0 else rnd.uniform(0.75, 1.05)))
        r0 = P_["tr"] * (0.55 if kind in ("oak", "lime") else 0.28)
        d = _tilt(Vector((0.0, 0.0, 1.0)), tilt, az)
        pts, rads, dd = _limb(rnd, p0, d, ln, r0, r0 * 0.3, bend=0.2, up=0.1 if kind != "birch" else 0.04, segs=4 if lod == 0 else 3)      # tapers + bends in 4 segments
        _tube(B, pts, rads, nside[1], 1, 1.0)
        for k in range(P_["sub"]):      # sub-limbs from the outer half
            t = rnd.uniform(0.45, 0.95); seg = min(len(pts) - 2, int(t * (len(pts) - 1))); q0 = pts[seg].lerp(pts[seg + 1], 0.5)
            d2 = _tilt(dd, math.radians(rnd.uniform(30, 55)), rnd.uniform(0, 6.28))
            if kind == "birch": d2 = (d2 + Vector((0.0, 0.0, -0.55))).normalized()      # birch twigs hang
            l2 = ln * rnd.uniform(0.35, 0.55)
            p2, r2, dd2 = _limb(rnd, q0, d2, l2, r0 * 0.45, r0 * 0.12, bend=0.25, segs=3 if lod == 0 else 2)
            _tube(B, p2, r2, nside[2], 1, 2.0)
            ends.append((p2[-1], dd2, l2, r0 * 0.12))
        ends.append((pts[-1], dd, ln * 0.5, r0 * 0.35))
        mids.append((pts[1].lerp(pts[2], 0.6), dd))      # a mass ON the limb too: no bare stick under a summer crown
    if kind == "poplar":      # the leader up the middle
        ends.append((tp[-1], Vector((0.0, 0.0, 1.0)), 2.0, 0.05))
    if bare:      # WINTER: fine twigs (2 levels) from every end = the twig mass in the crown's outline (lawn 17.3)
        n3, n4 = (11, 9) if lod == 0 else (5, 0)      # lawn 17.3: a dense dark lace of fine twigs at the limb ends
        for (p, d, l, r) in ends:
            for _ in range(n3):
                d3 = _tilt(d, math.radians(rnd.uniform(20, 55)), rnd.uniform(0, 6.28))
                if kind == "birch": d3 = (d3 + Vector((0.0, 0.0, -0.6))).normalized()
                l3 = max(0.6, l * rnd.uniform(0.5, 0.8)); p3, r3, dd3 = _limb(rnd, p, d3, l3, max(0.018, r * 0.6), 0.008, bend=0.3, segs=2)
                _tube(B, p3, r3, nside[3], 3, 3.0)
                for _ in range(n4):
                    t = rnd.uniform(0.45, 1.0); q = p3[0].lerp(p3[-1], t)
                    d4 = _tilt(dd3, math.radians(rnd.uniform(25, 60)), rnd.uniform(0, 6.28))
                    if kind == "birch": d4 = (d4 + Vector((0.0, 0.0, -0.9))).normalized()
                    p4, r4, dd4 = _limb(rnd, q, d4, l3 * rnd.uniform(0.35, 0.6), 0.009, 0.004, bend=0.35, segs=1)
                    _tube(B, p4, r4, 3, 3, 4.0)
                    if lod == 0 and kind in ("oak", "lime") and rnd.random() < 0.4:      # the finest twigs at the tips: the lace (all of them: LC 80 vs lawn 17.3's 54)
                        for _ in range(1):
                            p5, r5, _ = _limb(rnd, p4[-1], _tilt(dd4, math.radians(rnd.uniform(25, 55)), rnd.uniform(0, 6.28)), rnd.uniform(0.15, 0.3), 0.005, 0.003, bend=0.3, segs=1)
                            _tube(B, p5, r5, 3, 3, 4.0)
        return
    # LEAF MASSES on the limb ends (+ a few between), squashed, the crown filled
    sub = 3 if lod == 0 else 1
    spots = []
    for (p, d, l, r) in ends:
        spots.append(p + d * rnd.uniform(0.1, 0.5) - Vector((0.0, 0.0, 0.45 if kind == "birch" else 0.0)))      # birch clusters hang
    if kind in ("oak", "lime"): spots += [p + Vector((0.0, 0.0, 0.25)) for p, d in mids]
    if kind == "poplar":      # a lumpy column up the trunk
        spots = [Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), z)) for z in np.linspace(3.2, H - 1.0, 11)]
    if kind == "lime":
        spots += [cc + Vector((rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), rnd.uniform(1.5, 4.0))) for _ in range(3)]
    if kind == "oak":
        spots += [cc + Vector((rnd.uniform(-2.0, 2.0), rnd.uniform(-2.0, 2.0), rnd.uniform(1.0, 2.6))) for _ in range(2)]
    sp = P_["sp"]
    for j, c in enumerate(spots):
        mr = rnd.uniform(*P_["mr"])
        if kind == "poplar": mr *= 0.7 + 0.45 * math.sin(math.pi * min(1.0, max(0.0, (c.z - 1.5) / (H - 1.5)))) ** 0.6      # cigar: thin at the foot and the tip
        if kind == "lime": mr *= 1.0 + 0.35 * (1.0 - abs(c.z - cc.z) / H)
        bv = rnd.random(); sb = sub if (lod or mr > 1.2) else 2
        pts = _blob(B, c, mr, sb, 0, cc, seed=j * 3.7 + rnd.random(), squash=P_["sq"], bv=bv, keep=0.5)
        if lod: continue
        pk = 1.1 * min(1.6, (mr / 1.8) ** 2 * 642.0 / len(pts))      # sprigs per square metre of mass alike on big and small masses
        for (co, nrm, q, ao) in pts:      # sprigs over the outward side: the leafy skin + the leafy outline
            if ao < 0.3 or rnd.random() > pk: continue
            tg = q.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
            dd_ = (q * rnd.uniform(0.35, 0.75) + tg + Vector((0.0, 0.0, -0.7 if kind == "birch" else -0.25))).normalized()      # along the surface, out a little, hanging a little (birch: hanging)
            L_ = sp[0] * rnd.uniform(0.75, 1.25); base = co - q * (0.06 * mr) - dd_ * (L_ * 0.2)
            _sprig(B, rnd, base, dd_, nrm, L_, sp[1], sp[2], sp[3], 0, bv, ao)
            if ao > 0.7 and q.z > -0.35 and rnd.random() < 0.45:      # fix round: leaf clusters standing OUT past the mass = the broken outline + sky gaps (Czech 12)
                for _ in range(rnd.randint(2, 3)):
                    do = (q + Vector((rnd.uniform(-0.45, 0.45), rnd.uniform(-0.45, 0.45), rnd.uniform(-0.3, 0.35)))).normalized()
                    L2 = sp[0] * rnd.uniform(1.1, 1.6); _sprig(B, rnd, co + q * (0.02 * mr), do, nrm, L2, sp[1] * 1.05, sp[2] * 1.05, sp[3], 0, rnd.random(), ao, spread=0.55)


def _spruce(B, rnd, lod, snow):
    """tiers of drooping branch roofs (Czech 12 chevrons), a dark core, the trunk at the foot; snow pads in winter"""
    H, R0 = SIZE["spruce"][0], SIZE["spruce"][1]
    _trunk(B, rnd, H * 0.55, 0.3, n=8 if lod == 0 else 5, flare=(0.5, 5, 0.0), bends=3)      # the trunk shows only at the foot (Czech 12); the core hides the rest
    T = 19 if lod == 0 else 11; z0 = 1.0
    core = [Vector((0.0, 0.0, z0 - 0.2)), Vector((0.0, 0.0, H - 0.4))]
    _tube(B, core, [R0 * 0.42, 0.06], 7, 0, 1.0, ao=0.0)      # the navy core the gaps show
    for i in range(T):
        f = i / (T - 1); z = z0 + (H - z0 - 0.5) * f ** 0.95
        Rt = 0.35 + (R0 - 0.35) * (1.0 - f) ** 1.05
        k = max(5, int(round((6 + 7 * (1.0 - f)) * (1.0 if lod == 0 else 0.7))))
        for j in range(k):
            az = 2.0 * math.pi * j / k + i * 2.399 + rnd.uniform(-0.2, 0.2)
            _roof(B, rnd, z + rnd.uniform(-0.12, 0.12), Rt * rnd.uniform(0.86, 1.1), az, lod, snow)      # Sniper 46: snow on every tier top
    if snow:      # fix round: a snow cap on the leader
        vs, fs = _ico(2 if lod == 0 else 1); base = len(B.V); c = Vector((0.0, 0.0, H - 0.75))
        for q in vs:
            kk = 1.0 + 0.2 * noise.noise(q * 2.0); B.v(c + Vector((q.x * 0.42 * kk, q.y * 0.42 * kk, q.z * (0.55 if q.z > 0 else 0.25) * kk)), q, ao=1.0, lv=2.0)
        for f in fs: B.f([base + i for i in f], 2)


def _roof(B, rnd, z, R_, az, lod, pad):
    o = Vector((math.cos(az), math.sin(az), 0.0)); sd = Vector((-math.sin(az), math.cos(az), 0.0)); up = Vector((0.0, 0.0, 1.0))
    st = (0.0, 0.2, 0.42, 0.64, 0.84, 1.0) if lod == 0 else (0.0, 0.45, 1.0)
    drop = R_ * rnd.uniform(0.3, 0.42); wk = R_ * rnd.uniform(0.34, 0.42); sl = math.radians(rnd.uniform(34, 46))
    ridge, left, right = [], [], []
    for k, t in enumerate(st):
        p = o * (0.12 + R_ * t) + up * (z - drop * t ** 1.4)
        w = wk * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.75 * (1.12 if k % 2 else 0.9)      # serrated lower edge
        ao = 0.25 + 0.75 * t
        ridge.append((p, ao)); left.append((p - sd * (w * math.cos(sl)) - up * (w * math.sin(sl)), ao)); right.append((p + sd * (w * math.cos(sl)) - up * (w * math.sin(sl)), ao))
    def quad(a, b, c, d):
        n = (b[0] - a[0]).cross(c[0] - a[0])
        if n.z < 0: a, b, c, d = d, c, b, a; n = -n
        n = n.normalized() if n.length > 1e-6 else up
        B.f([B.v(q[0], n, ao=q[1], lv=2.0) for q in (a, b, c, d)], 0)
    for k in range(len(st) - 1):
        quad(ridge[k], ridge[k + 1], left[k + 1], left[k]); quad(ridge[k], right[k], right[k + 1], ridge[k + 1])
    if pad:      # a snow pad on the roof (Sniper 46 / 27): a lumpy cushion along the ridge, cream top, blue underside
        pitch = math.atan2(drop, R_) * 0.8; dl = (o * math.cos(pitch) - up * math.sin(pitch)).normalized(); nz = dl.cross(sd).normalized()
        if nz.z < 0: nz = -nz
        for e in range(2):      # fix round: two cushions on every roof, each its own size (Sniper 46 ~51 % white; three + roof-top snow made 68-78 %)
            t_ = rnd.uniform(0.25, 0.8); c = o * (0.12 + R_ * t_) + up * (z - drop * t_ ** 1.4 + 0.06 + R_ * 0.04) + sd * rnd.uniform(-0.3, 0.3) * wk
            L_, W_, T_ = R_ * rnd.uniform(0.22, 0.36), wk * rnd.uniform(0.6, 0.95), (0.1 + R_ * 0.07) * rnd.uniform(0.9, 1.6)
            vs, fs = _ico(2 if lod == 0 else 1); base = len(B.V); sd_ = rnd.uniform(0, 50)
            for q in vs:
                kk = 1.0 + 0.3 * noise.noise(q * 1.7 + Vector((sd_, z, 0.0)))
                co = c + dl * (q.x * L_ * kk) + sd * (q.y * W_ * kk) + nz * (q.z * T_ * kk * (1.0 if q.z > 0 else 0.45))
                n = (dl * q.x / L_ + sd * q.y / W_ + nz * q.z / T_).normalized()
                B.v(co, n, ao=1.0, lv=2.0)
            for f in fs: B.f([base + i for i in f], 2)


def _pine(B, rnd, lod, snow):
    """Scots pine (KNOWLEDGE, no ref close: fix round 2026-12-05): tall bare trunk (red-brown upper), crooked limbs at
    spread heights, each carrying an uneven tilted PAD = a broken clump of small needle masses with gaps (never one disc),
    the limbs showing between the pads; spiky needle sprigs; winter: a snow cap on every mass"""
    H = SIZE["pine"][0]
    tp, _ = _trunk(B, rnd, H * 0.84, 0.3, n=10 if lod == 0 else 5, flare=(0.45, 5, 0.0), bends=6)
    cc = Vector((tp[-1].x, tp[-1].y, H * 0.78)); pads = []
    npad = 4
    for i in range(npad):
        z0 = H * (0.56 + 0.3 * i / (npad - 1)) + rnd.uniform(-0.4, 0.4); az = i * 2.2 + rnd.uniform(-0.5, 0.5)
        d = _tilt(Vector((0.0, 0.0, 1.0)), math.radians(rnd.uniform(48, 72)), az)
        pts, rads, dd = _limb(rnd, Vector((tp[-1].x * z0 / H, tp[-1].y * z0 / H, z0)), d, rnd.uniform(1.4, 2.6) * (1.0 - 0.3 * i / npad), 0.12, 0.05, bend=0.38, up=0.12, segs=4 if lod == 0 else 2)
        _tube(B, pts, rads, 6 if lod == 0 else 4, 1, 1.0)
        pads.append((pts[-1], dd, rnd.uniform(1.0, 1.5)))
    pads.append((Vector((tp[-1].x, tp[-1].y, H - 0.8)), Vector((0.0, 0.0, 1.0)), 0.9))      # the leader's top pad
    j = 0
    for (pc, dd, pr) in pads:
        ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0.0)).normalized(); tilt = Matrix.Rotation(math.radians(rnd.uniform(8, 24)), 3, ax)
        u = tilt @ Vector((1.0, 0.0, 0.0)); w = tilt @ Vector((0.0, 1.0, 0.0)); nrm_p = tilt @ Vector((0.0, 0.0, 1.0))
        for k in range(rnd.randint(6, 9) if lod == 0 else 3):
            a, r = rnd.uniform(0, 6.283), pr * math.sqrt(rnd.random())
            c = pc + (u * math.cos(a) + w * math.sin(a)) * r * (1.25 if math.cos(a) > 0 else 0.8) + nrm_p * rnd.uniform(-0.15, 0.3)
            if lod == 0 and r > 0.4:      # a twig from the limb end to the mass (the pad's structure shows in its gaps)
                tw, trr, _ = _limb(rnd, pc, (c - pc).normalized(), (c - pc).length, 0.04, 0.015, bend=0.2, segs=2); _tube(B, tw, trr, 3, 1, 2.0)
            mr = rnd.uniform(0.32, 0.6) * (1.2 if lod else 1.0); bv = rnd.random(); j += 1
            mp = _blob(B, c, mr, 2 if lod == 0 else 1, 0, cc, seed=j * 5.1, squash=0.55, bv=bv, keep=0.55)
            if snow:      # a snow cap on the mass (cream top, its blue rim seen from below)
                vs, fs = _ico(2 if lod == 0 else 1); base = len(B.V)
                for q in vs:
                    kk = 1.0 + 0.25 * noise.noise(q * 1.8 + Vector((j, 3.0, 0.0)))
                    B.v(c + Vector((q.x * mr * 0.95 * kk, q.y * mr * 0.95 * kk, mr * 0.36 + q.z * (0.32 if q.z > 0 else 0.08) * mr * kk)), q, ao=1.0, lv=2.0)
                for f in fs: B.f([base + i for i in f], 2)
            if lod: continue
            for (co, nrm, q, ao) in mp:      # spiky needle sprigs out of the mass
                if ao < 0.3 or rnd.random() > 0.55: continue
                dd_ = (q + Vector((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.2, 0.3)))).normalized()
                L_ = rnd.uniform(0.25, 0.38); _sprig(B, rnd, co - dd_ * (L_ * 0.35), dd_, nrm, L_, 0.24, 0.033, 9, 0, bv, ao, spread=0.75)


def _proto(name, kind, lod, bare, snow, mats, coll, seed=1):
    rnd = random.Random(seed * 101 + KINDS.index(kind) * 7 + lod)
    B = _B()
    if kind == "spruce": _spruce(B, rnd, lod, snow)
    elif kind == "pine": _pine(B, rnd, lod, snow)
    else: _crown_broad(B, rnd, kind, lod, bare)
    me = bpy.data.meshes.new(name); me.from_pydata(B.V, [], B.F)
    me.polygons.foreach_set("material_index", B.M)
    for nm, vals in B.A.items(): me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", np.asarray(vals, np.float32))
    if kind == "spruce":      # flat roofs: each side one tone; the pads + trunk smooth
        me.polygons.foreach_set("use_smooth", [m != 0 for m in B.M])
    else:
        me.polygons.foreach_set("use_smooth", [True] * len(B.F))
        me.normals_split_custom_set_from_vertices(B.NR)
    for m in mats: me.materials.append(m)
    me.update()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location.z = -300.0      # under the ground: the instances reset it
    return o


# ---------------------------------------------------------------- materials (drawn: FLOOR switch like the props)
def _out(N, L, m, c, alpha=None):
    d, e, mx, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(c, d.inputs["Color"]); L.new(c, e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    if alpha is None: L.new(mx.outputs[0], out.inputs["Surface"])
    else:
        tr, m2 = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
        L.new(alpha, m2.inputs[0]); L.new(tr.outputs[0], m2.inputs[1]); L.new(mx.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], out.inputs["Surface"])


def _math(N, L, op, a, b=None):
    x = N.new("ShaderNodeMath"); x.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): x.inputs[i].default_value = v
        else: L.new(v, x.inputs[i])
    return x.outputs[0]


def _ss(N, L, v, lo, hi, a=0.0, b=1.0):
    r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"
    r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; r.inputs["To Min"].default_value = a; r.inputs["To Max"].default_value = b
    L.new(v, r.inputs["Value"]); return r.outputs[0]


def _scale(N, L, c, k):
    s = N.new("ShaderNodeVectorMath"); s.operation = "SCALE"; L.new(c, s.inputs[0])
    if isinstance(k, (int, float)): s.inputs["Scale"].default_value = k
    else: L.new(k, s.inputs["Scale"])
    return s.outputs[0]


def _att(N, name, kind="GEOMETRY"):
    a = N.new("ShaderNodeAttribute"); a.attribute_type = kind; a.attribute_name = name; return a


def crown_mat(name, snow=None, cards=False, snow_th=0.55):
    """leaf masses / sprigs / spruce roofs: per-tree lit + shade from the instance attributes cl / cs, 3 drawn tones by
    N.L (relief._tone = the forest's own), x inner darkness (ao: the side facing the crown's middle, the spruce's core),
    painted leaf marks at 2 scales (the fine one fades out past ~25 m), cards = under faces dark (the spruce chevrons),
    snow = (lit, shade, gain) on the up-facing faces (pine clumps in winter), the forest's own-colour edge line"""
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry")
    nl = P._dot(N, L, geo.outputs["Normal"], OLD_TO_LIGHT)
    if cards:      # the roofs are lit from above (Czech 12: every top face pale, every under face + gap dark navy)
        nz0 = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nz0.inputs[0])
        nl = _math(N, L, "ADD", _math(N, L, "MULTIPLY", nl, 0.45), _math(N, L, "MULTIPLY", nz0.outputs["Z"], 0.55))
        nl = _math(N, L, "SUBTRACT", nl, _math(N, L, "MULTIPLY", geo.outputs["Backfacing"], 1.4))      # an under face is always shade
    cl, cs = _att(N, "cl", "INSTANCER").outputs["Color"], _att(N, "cs", "INSTANCER").outputs["Color"]
    c, mix = R._tone(N, L, nl, cs, cl, -0.05, 0.42)
    ao = _att(N, "ao").outputs["Fac"]
    c = _scale(N, L, c, _ss(N, L, ao, 0.0, 0.75, 0.85 if cards else 0.7, 1.0))      # fix round: the spruce gaps navy, never black      # inside the crown a step darker (Czech 12: dark blue-green under and in)
    bv = _att(N, "bv").outputs["Fac"]; lf = P._step(N, L, _att(N, "lv").outputs["Fac"], 2.5)      # lf = 1 on the sprigs' leaves
    c = _scale(N, L, c, _ss(N, L, bv, 0.0, 1.0, 0.92, 1.06))      # each mass its own value
    c = _scale(N, L, c, _math(N, L, "ADD", _math(N, L, "MULTIPLY", lf, 0.2 if not cards else 0.0), 0.8 if not cards else 1.0))      # the mass under the leaves = the dark gaps between them
    c = _scale(N, L, c, _math(N, L, "ADD", _math(N, L, "MULTIPLY", lf, _math(N, L, "MULTIPLY", _math(N, L, "SUBTRACT", bv, 0.5), 0.18)), 1.0))      # each leaf its own value (+-9 %: +-13 % was busier than Czech 12)
    cam = N.new("ShaderNodeCameraData")
    for sc_, lo, k, fade in ((1.6, 0.32, 0.86, (30.0, 18.0)),):      # far (LOD 1, no sprigs): the forest's ~0.6 m leaf-cluster grain; near the sprigs are the texture
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = sc_; L.new(geo.outputs["Position"], vo.inputs["Vector"])
        sp = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], sp.inputs[0])
        fl = _math(N, L, "MULTIPLY", P._step(N, L, vo.outputs["Distance"], lo, more=False), P._step(N, L, sp.outputs["Red"], 0.55))
        if fade: fl = _math(N, L, "MULTIPLY", fl, _ss(N, L, cam.outputs["View Distance"], fade[0], fade[1], 1.0, 0.0))
        c = _scale(N, L, c, _ss(N, L, fl, 0.0, 1.0, 1.0, k))
    if snow:      # snow on the up-facing faces (a noisy edge: never a ruled line)
        nz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nz.inputs[0])
        nn = N.new("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value = 1.2; L.new(geo.outputs["Position"], nn.inputs["Vector"])
        up = _math(N, L, "ADD", nz.outputs["Z"], _math(N, L, "MULTIPLY", _math(N, L, "SUBTRACT", nn.outputs["Fac"], 0.5), 0.6))
        sn, _ = R._tone(N, L, nl, snow[1], snow[0], 0.3, 0.62)
        sn = _scale(N, L, sn, snow[2])
        c = mix(P._step(N, L, up, snow_th), c, sn)
    ni = _math(N, L, "ABSOLUTE", P._dot(N, L, geo.outputs["Normal"], geo.outputs["Incoming"]))
    fd = _ss(N, L, cam.outputs["View Distance"], 45.0, 75.0, 0.55, 0.0)
    ln = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", P._step(N, L, ni, 0.2, more=False), fd), _math(N, L, "SUBTRACT", 1.0, lf))      # no line on the leaves (Czech 12: the outline's leaves mid / lit green)
    c = mix(ln, c, _scale(N, L, c, 0.75 if cards else 0.45))
    _out(N, L, m, c); return m


def bark_mat(name, kind, s, snow=None):
    """bark per kind: 2 drawn tones by N.L + its marks (birch dashes, furrows, pine's red upper trunk), a dark soil band at
    the root; snow = (lit, shade, gain): a snow line on the upper side of the big limbs (winter)"""
    b = s["tree_bark"][kind]
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry"); nl = P._dot(N, L, geo.outputs["Normal"], OLD_TO_LIGHT)
    bz, ba, lv = _att(N, "bz").outputs["Fac"], _att(N, "ba").outputs["Fac"], _att(N, "lv").outputs["Fac"]
    c, mix = R._tone(N, L, nl, b[1], b[0], -0.15, 0.3)
    if kind == "pine":      # the orange red-brown upper trunk (Scots pine), grey-brown furrowed below
        cu, _ = R._tone(N, L, nl, b[4], b[3], -0.15, 0.3)
        c = mix(_ss(N, L, bz, SIZE["pine"][0] * 0.38, SIZE["pine"][0] * 0.5), c, cu)
    uv = N.new("ShaderNodeCombineXYZ")
    if kind == "birch":      # black horizontal dashes: fine across, short up the trunk
        L.new(_math(N, L, "MULTIPLY", ba, 5.0), uv.inputs["X"]); L.new(_math(N, L, "MULTIPLY", bz, 9.0), uv.inputs["Y"]); th = 0.63
    elif kind == "pine":      # plates
        L.new(_math(N, L, "MULTIPLY", ba, 7.0), uv.inputs["X"]); L.new(_math(N, L, "MULTIPLY", bz, 2.4), uv.inputs["Y"]); th = 0.62
    else:      # furrows: narrow across, long up the trunk
        L.new(_math(N, L, "MULTIPLY", ba, 13.0), uv.inputs["X"]); L.new(_math(N, L, "MULTIPLY", bz, 0.9), uv.inputs["Y"]); th = 0.6 if kind != "poplar" else 0.66
    tx = N.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = 1.0; tx.inputs["Detail"].default_value = 3.0; L.new(uv.outputs[0], tx.inputs["Vector"])
    trunkish = _ss(N, L, lv, 1.5, 0.5)      # marks on the trunk + main limbs only (the twigs plain)
    mk = _math(N, L, "MULTIPLY", P._step(N, L, tx.outputs["Fac"], th - 0.04), trunkish)
    if kind not in ("birch",):      # long fine furrow lines + pale ridges between (the refs' trunks: drawn lines, a lit edge)
        uv2 = N.new("ShaderNodeCombineXYZ"); L.new(_math(N, L, "MULTIPLY", ba, 24.0), uv2.inputs["X"]); L.new(_math(N, L, "MULTIPLY", bz, 0.3), uv2.inputs["Y"])
        t2 = N.new("ShaderNodeTexNoise"); t2.inputs["Scale"].default_value = 1.0; t2.inputs["Detail"].default_value = 1.0; L.new(uv2.outputs[0], t2.inputs["Vector"])
        mk = _math(N, L, "MAXIMUM", mk, _math(N, L, "MULTIPLY", P._step(N, L, t2.outputs["Fac"], 0.63), trunkish))
        c = _scale(N, L, c, _math(N, L, "ADD", _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", P._step(N, L, t2.outputs["Fac"], 0.4, more=False), trunkish), 0.08), 1.0))
    if kind == "birch":      # the black rough foot of a birch
        mk = _math(N, L, "MAXIMUM", mk, _math(N, L, "MULTIPLY", _ss(N, L, bz, 1.1, 0.4), P._step(N, L, tx.outputs["Fac"], 0.42)))
    mc = N.new("ShaderNodeRGB"); mc.outputs[0].default_value = hx4(b[2])
    c = mix(_math(N, L, "MULTIPLY", mk, 0.6), c, mc.outputs[0])      # fix round: marks ~30 % calmer (lawn 5)
    c = _scale(N, L, c, _ss(N, L, bz, -0.1, 0.45, 0.55, 1.0))      # soil band: the root sits IN the ground
    if snow:      # the snow line on top of the big limbs (lv 1-2, faces up)
        nz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nz.inputs[0])
        on = _math(N, L, "MULTIPLY", P._step(N, L, nz.outputs["Z"], 0.62), _ss(N, L, lv, 0.6, 1.0))
        on = _math(N, L, "MULTIPLY", on, _ss(N, L, lv, 2.6, 2.2))
        sn, _ = R._tone(N, L, nl, snow[1], snow[0], 0.0, 0.5); sn = _scale(N, L, sn, snow[2])
        c = mix(on, c, sn)
    _out(N, L, m, c); return m


def twig_mat(name, s):
    """fine twigs (winter): the dark grey-purple twig mass (lawn 17.3), 2 drawn tones"""
    lit, sh = s["tree_twig"]
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry"); c, _ = R._tone(N, L, P._dot(N, L, geo.outputs["Normal"], OLD_TO_LIGHT), sh, lit, -0.1, 0.35)
    _out(N, L, m, c); return m


def snow_mat(name, s):
    lit, sh, gain = s["tree_snow"]
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry"); nl = P._dot(N, L, geo.outputs["Normal"], OLD_TO_LIGHT)
    nz = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nz.inputs[0])
    k = _math(N, L, "ADD", _math(N, L, "MULTIPLY", nl, 0.6), _math(N, L, "MULTIPLY", nz.outputs["Z"], 0.5))      # the top + sun side cream, the underside blue
    c, _ = R._tone(N, L, k, sh, lit, -0.15, 0.25)      # mostly cream: the blue only on the undersides (Sniper 46 snow lit #ded7cd)
    _out(N, L, m, _scale(N, L, c, gain)); return m


def pool_mat(name, s):
    """the shade pool under a crown: the ground's own shade colour, see-through toward the rim (vertex attribute pk)"""
    col, k = s["tree_pool"]
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = hx4(col)
    a = _math(N, L, "MULTIPLY", _att(N, "pk").outputs["Fac"], k)
    _out(N, L, m, rgb.outputs[0], a)
    m.surface_render_method = "BLENDED"; m.use_backface_culling = True
    return m


# ---------------------------------------------------------------- groupings (pure python: lists of tree dicts)
def single(x, y, kind="oak", size=1.0, rot=None, blossom=False):
    return [dict(kind=kind, x=float(x), y=float(y), size=float(size), rot=rot, blossom=blossom)]


def clump(centre, n=5, radius=5.0, kinds=("spruce", "oak", "birch", "lime"), seed=3, size=(0.55, 1.0), blossom=0):
    """3-7 trees of mixed sizes round centre, the biggest first (near the middle), crowns overlapping a little;
    blossom = how many of the round ones flower (spring)"""
    rnd = random.Random(seed); out = []
    for i in range(n):
        kind = kinds[i % len(kinds)]; sz = size[1] if i == 0 else rnd.uniform(*size)
        for _ in range(40):
            a, r = rnd.uniform(0, 6.283), (0.0 if i == 0 else rnd.uniform(0.45, 1.0) * radius)
            x, y = centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)
            if all(math.hypot(x - t["x"], y - t["y"]) > 0.55 * (SIZE[kind][1] * sz + SIZE[t["kind"]][1] * t["size"]) for t in out): break
        out.append(dict(kind=kind, x=x, y=y, size=sz, rot=None, blossom=kind in ("oak", "lime") and sum(t["blossom"] for t in out) < blossom))
    return out


def _polyline(pts, spacing, side, jitter, rnd, along=None, gap=0.08):
    pts = [Vector((p[0], p[1], 0.0)) for p in pts]; seg = [(a, b, (b - a).length) for a, b in zip(pts, pts[1:])]
    run = sum(s[2] for s in seg); a0, a1 = along or (0.0, run); out, s_ = [], a0 + rnd.uniform(0, spacing * 0.5)
    while s_ < a1:
        acc = 0.0
        for a, b, ln in seg:
            if acc + ln >= s_:
                t = (s_ - acc) / max(ln, 1e-6); p = a.lerp(b, t); d = (b - a).normalized(); nrm = Vector((-d.y, d.x, 0.0))
                q = p + nrm * (side + rnd.uniform(-1, 1) * jitter * spacing * 0.3) + d * rnd.uniform(-1, 1) * jitter * spacing
                if rnd.random() > gap: out.append((q.x, q.y))
                break
            acc += ln
        s_ += spacing * rnd.uniform(1.0 - jitter, 1.0 + jitter)
    return out


def line(pts, spacing=8.0, kind="poplar", side=0.0, jitter=0.15, seed=5, along=None, size=(0.85, 1.1), gap=0.08, kinds=None):
    """trees along a polyline `side` m to its left (negative = right), spacing +- jitter, a gap here and there; kinds =
    a mix ([(kind, weight)]) instead of one kind"""
    rnd = random.Random(seed); out = []
    for x, y in _polyline(pts, spacing, side, jitter, rnd, along, gap):
        k = kind if not kinds else rnd.choices([a for a, _ in kinds], [w for _, w in kinds])[0]
        out.append(dict(kind=k, x=x, y=y, size=rnd.uniform(*size), rot=None, blossom=False))
    return out


def road_line(g, road=0, side=4.5, along=None, kind="poplar", spacing=8.0, **kw):
    """a line along road `road` of g (roads.road wrote its centre line into g["terrain"]["roads"]); side = m from the
    centre to the left (+) / right (-): keep it past the bed + verge (plant() drops a tree on them)"""
    r = json.loads(g["terrain"].get("roads") or "[]")[road]
    return line(list(zip(r["x"], r["y"])), spacing=spacing, kind=kind, side=side, along=along, **kw)


def stream_line(g, side=6.0, along=None, kind="birch", spacing=8.0, valley=0, **kw):
    """birches (willows: a film's own kind) along the relief's stream bed (VALLEYS[valley]), side m off its centre"""
    rl = json.loads(g["terrain"].get("relief") or "{}"); pts = rl["valleys"][valley][0]
    return line(pts, spacing=spacing, kind=kind, side=side, along=along, **kw)


def field_line(g, field=0, edge=0, kind="oak", spacing=9.0, kinds=None, **kw):
    """a tree line along one edge of field `field` (fields.fields wrote the outlines into g["terrain"]["fields"]): on the
    margin strip between it and its neighbour (side 0 = the edge line)"""
    f = json.loads(g["terrain"].get("fields") or "[]")[field]; p = f["pts"]
    a, b = p[edge % len(p)], p[(edge + 1) % len(p)]
    return line([a, b], spacing=spacing, kind=kind, side=0.0, kinds=kinds, along=None, **kw)


# ---------------------------------------------------------------- the checks plant() makes
def _seg_d(X, Y, xy):
    """distance from points (X, Y) to a polyline xy (n x 2)"""
    a, b = xy[:-1], xy[1:]; d = b - a; l2 = np.maximum((d * d).sum(1), 1e-9)
    t = np.clip(((X[:, None] - a[:, 0]) * d[:, 0] + (Y[:, None] - a[:, 1]) * d[:, 1]) / l2, 0.0, 1.0)
    px, py = a[:, 0] + d[:, 0] * t, a[:, 1] + d[:, 1] * t
    return np.sqrt((X[:, None] - px) ** 2 + (Y[:, None] - py) ** 2).min(1)


def _inpoly(x, y, poly):
    inside, n = False, len(poly)
    for i in range(n):
        x0, y0 = poly[i]; x1, y1 = poly[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): inside = not inside
    return inside


def _why_not(t, x, y, cr, tr, roads, fields, valleys, keep_off, stream):
    X, Y = np.array([x]), np.array([y])
    for r in roads:      # the bed + its verge (VERGE ~1.3 m) + the trunk
        if _seg_d(X, Y, r["xy"])[0] < r["hw"] + r["vg"] + tr: return "road " + r["kind"]
    for f in fields:
        if _inpoly(x, y, f["pts"]):
            if _seg_d(X, Y, np.array(f["pts"] + [f["pts"][0]]))[0] > f.get("margin", 1.0) + tr: return "field " + f["kind"]
    for pts, depth, width in valleys:
        if _seg_d(X, Y, np.array(pts))[0] < stream: return "stream bed"
    for kx, ky, kr in keep_off:
        if math.hypot(x - kx, y - ky) < kr + cr: return "over the people"
    return None


# ---------------------------------------------------------------- plant
def _lens_d(lenses, p):
    return min(((p[0] - l[0]) ** 2 + (p[1] - l[1]) ** 2 + (p[2] - l[2]) ** 2) ** 0.5 for l in lenses) if lenses else 0.0


def _lerp_hex(a, b, w):
    ca, cb = hx4(a), hx4(b); return tuple(ca[i] * (1 - w) + cb[i] * w for i in range(3)) + (1.0,)      # linear


def plant(g, trees, season=None, lenses=None, hero=HERO, keep_off=(), stream=4.0, seed=7, name="tg_trees7", pools=90.0, litter=50.0):
    """build the trees: prototypes (per kind + LOD, bare / snowy by season), ONE instancer, the shade pools, the fallen
    leaves / petals near the lenses. -> [instancer, pools, leaves]"""
    import field_ground as FG, roads as RD
    t = g["terrain"]; season = season or t["season"]; s = seasons.SEASONS[season]; rnd = random.Random(seed); sc = bpy.context.scene
    bare = bool(s.get("tree_bare")); snow = s.get("tree_snow")
    roads = [dict(xy=np.array([r["x"], r["y"]]).T, hw=float(np.median(r["h"])), vg=1.3 if r["kind"] in ("road", "track") else 0.6, kind=r["kind"]) for r in json.loads(t.get("roads") or "[]")]      # h = the bed's half width; vg = its verge (grass.VERGE_W)
    fields = json.loads(t.get("fields") or "[]"); valleys = json.loads(t.get("relief") or "{}").get("valleys", [])
    keep, dropped = [], {}
    for tr in trees:
        cr = SIZE[tr["kind"]][1] * tr["size"]; why = _why_not(t, tr["x"], tr["y"], cr, 0.5 * tr["size"], roads, fields, valleys, keep_off, stream)
        if why: dropped[why] = dropped.get(why, 0) + 1; continue
        keep.append(tr)
    # prototypes: only the (kind, lod) pairs used
    coll = bpy.data.collections.new(name + "_protos"); sc.collection.children.link(coll); coll.hide_render = False
    crown = crown_mat(f"tg_t7_crown_{season}"); cards = crown_mat(f"tg_t7_needle_{season}", snow=snow, cards=True, snow_th=0.97)      # winter: snow patches on the flattest roof tops too (0.55 whitened ~80 %: Sniper 46 ~51 %)
    pine_c = crown_mat(f"tg_t7_pine_{season}", snow=snow) if snow else crown
    twig = twig_mat(f"tg_t7_twig_{season}", s); smat = snow_mat(f"tg_t7_snow_{season}", s) if snow else twig
    barks = {k: bark_mat(f"tg_t7_bark_{k}_{season}", k, s, snow=snow if k in DECID else None) for k in KINDS}
    pts_, A = [], dict(kind=[], sv=[], rot=[], cl=[], cs=[])
    want = {}
    for tr in keep:
        z = min(FG.z_at(g, tr["x"] + dx, tr["y"] + dy) for dx, dy in ((0, 0), (0.6, 0), (-0.6, 0), (0, 0.6), (0, -0.6))) - 0.05
        d = _lens_d(lenses, (tr["x"], tr["y"], z + SIZE[tr["kind"]][0] * tr["size"] * 0.4)); lod = 0 if d < hero else 1
        tr.update(z=z, d=d, lod=lod); want.setdefault((tr["kind"], lod), None)
    for i, (kind, lod) in enumerate(sorted(want, key=lambda q: (KINDS.index(q[0]), q[1]))):
        mats = (cards if kind == "spruce" else (pine_c if kind == "pine" else crown), barks[kind], smat, twig)
        _proto(f"tg7p_{i:02d}_{kind}_{lod}", kind, lod, bare and kind in DECID, bool(snow), mats, coll, seed=seed)
        want[(kind, lod)] = i
    for tr in keep:
        kind = tr["kind"]; H = tr["size"]
        if kind in CONIF:
            near = s["tree_crown"][kind]; far = s["conifer"]
        else:
            pal = s["tree_crown"]["blossom"] if (tr["blossom"] and s["tree_crown"].get("blossom")) else s["tree_crown"][kind]
            near = pal[rnd.randrange(len(pal))] if isinstance(pal, list) else pal
            far = s["tree_far"][kind]
        w = R._smooth((tr["d"] - EASE[0]) / (EASE[1] - EASE[0])); vk = rnd.uniform(0.93, 1.06)
        cl_, cs_ = _lerp_hex(near[0], far[0], w), _lerp_hex(near[1], far[1], w)
        pts_.append((tr["x"], tr["y"], tr["z"])); A["kind"].append(want[(kind, tr["lod"])])
        A["sv"].append((H * rnd.uniform(0.95, 1.05), H * rnd.uniform(0.95, 1.05), H)); A["rot"].append(tr["rot"] if tr["rot"] is not None else rnd.uniform(0, 6.283))
        A["cl"].append(tuple(c * vk for c in cl_[:3]) + (1.0,)); A["cs"].append(tuple(c * vk for c in cs_[:3]) + (1.0,))
    me = bpy.data.meshes.new(name); me.from_pydata(pts_, [], [])
    for nm, typ, dom in (("kind", "INT", "value"), ("sv", "FLOAT_VECTOR", "vector"), ("rot", "FLOAT", "value"), ("cl", "FLOAT_COLOR", "color"), ("cs", "FLOAT_COLOR", "color")):
        at = me.attributes.new(nm, typ, "POINT"); flat = [c for v in A[nm] for c in v] if typ in ("FLOAT_VECTOR", "FLOAT_COLOR") else A[nm]
        at.data.foreach_set(dom, flat)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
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
    o.modifiers.new("trees", "NODES").node_group = ng
    made = [o]
    # SHADE POOLS: a disc per tree near a lens, draped on the ground (z_at), dark in the middle, clear at the rim
    V, F, PK = [], [], []
    for tr in keep:
        if tr["d"] > pools: continue
        rp = SIZE[tr["kind"]][1] * tr["size"] * (1.05 if tr["kind"] not in ("poplar", "birch") else 1.5); k0 = len(V)
        nr, ns = 5, 18
        V.append((tr["x"], tr["y"], FG.z_at(g, tr["x"], tr["y"]) + 0.035)); PK.append(1.0)
        for i in range(1, nr + 1):
            for j in range(ns):
                a = 2 * math.pi * j / ns; rr = rp * i / nr * (1.0 + 0.12 * math.sin(3 * a + tr["x"]))
                x, y = tr["x"] + rr * math.cos(a), tr["y"] + rr * math.sin(a)
                V.append((x, y, FG.z_at(g, x, y) + 0.035)); PK.append(max(0.0, 1.0 - (i / nr) ** 2) ** 1.4)
        for j in range(ns): F.append((k0, k0 + 1 + j, k0 + 1 + (j + 1) % ns))
        for i in range(1, nr):
            for j in range(ns):
                a0, a1 = k0 + 1 + (i - 1) * ns, k0 + 1 + i * ns
                F.append((a0 + j, a1 + j, a1 + (j + 1) % ns, a0 + (j + 1) % ns))      # counter-clockwise from above (backface culling)
    if V:
        pm = bpy.data.meshes.new(name + "_pools"); pm.from_pydata(V, [], F); pm.attributes.new("pk", "FLOAT", "POINT").data.foreach_set("value", np.asarray(PK, np.float32))
        pm.polygons.foreach_set("use_smooth", [True] * len(F)); pm.materials.append(pool_mat(f"tg_t7_pool_{season}", s))
        po = bpy.data.objects.new(name + "_pools", pm); sc.collection.objects.link(po); po.visible_shadow = False; made.append(po)
    # FALLEN LEAVES (autumn) / PETALS (spring blossom) under the deciduous near a lens
    lp = []; cols = []
    for tr in keep:
        if tr["d"] > litter: continue
        lc = s.get("tree_litter", {}).get(tr["kind"]) if not tr["blossom"] else s.get("tree_petals")
        if not lc: continue
        cr = SIZE[tr["kind"]][1] * tr["size"]; n = int(s.get("tree_litter_k", 1.0) * 26 * cr * cr)
        for _ in range(n):
            a, r = rnd.uniform(0, 6.283), cr * 1.1 * math.sqrt(rnd.random()) ** 1.3
            x, y = tr["x"] + r * math.cos(a), tr["y"] + r * math.sin(a)
            if any(_seg_d(np.array([x]), np.array([y]), rr["xy"])[0] < rr["hw"] * 0.7 for rr in roads): continue
            lp.append((x, y, FG.z_at(g, x, y) + 0.04)); cols.append(lc)
    if lp:
        cs_all = sorted({c for cl in cols for c in cl})
        made.append(RD._leaves(name + "_leaves", lp, cs_all, rnd))
    t["trees"] = json.dumps([dict(kind=tr["kind"], x=round(tr["x"], 2), y=round(tr["y"], 2), r=round(SIZE[tr["kind"]][1] * tr["size"], 2), h=round(SIZE[tr["kind"]][0] * tr["size"], 2)) for tr in keep])
    print("TREES", season, len(keep), "planted", {k: sum(tr["kind"] == k for tr in keep) for k in KINDS}, "lod0", sum(tr["lod"] == 0 for tr in keep),
          "protos", len(want), "dropped", dropped, "pool verts", len(V), "leaves", len(lp))
    return made


# ---------------------------------------------------------------- the demo place (on pieces 1-6)
# A hero OAK frames the stage lens's left edge (its crown over the left third, never over the people: the sun from the
# right throws its shadow away from them), a slim BIRCH stands at the right edge beyond the ditch; a CLUMP (spruce, oak,
# birches, a lime) stands on the grassy mound's slope right of the path; BIRCHES line the stream's near bank (a gap
# behind the heads keeps the forest band there: the stage lens's subject); a TREE LINE runs along a field margin the wide
# lens sees and one the high lens sees; POPLARS line the road up the valley (the valley lens).
HERO_OAK = (-4.5, 6.2)      # 3.8 m off the road's centre (bed 1.7 + verge 1.3 + trunk)
LONE_BIRCH = (5.2, 9.9)
CLUMP = clump((16.5, 19.0), n=6, radius=5.5, kinds=("spruce", "oak", "birch", "lime", "birch", "pine"), seed=4, size=(0.55, 0.85), blossom=1)
_SP = max((t for t in CLUMP if t["kind"] == "spruce"), key=lambda t: t["size"])
GAP = (-8.0, 9.0)      # x window behind the heads with no stream birches (the stage lens's forest band stays the people's ground)
try:
    import fields as _FD
    VIEWS = list(_FD.VIEWS) + [
        ("tree", (-9.2, 0.8, 1.6), (HERO_OAK[0] + 0.3, HERO_OAK[1], 4.6), 22),                                  # the hero oak close from its side: base, bark, limbs, the crown's edge on the sky (Czech 12)
        ("pine", (_SP["x"] - 5.5, _SP["y"] - 8.5, 1.6), (_SP["x"] - 0.2, _SP["y"], 6.0), 22)]                  # the clump's spruce close: tiers, chevrons (winter: the snow pads, Sniper 46)
except Exception: VIEWS = None
VIEW_FOCUS = dict(tree=(HERO_OAK[0], HERO_OAK[1], 0.0), pine=(_SP["x"], _SP["y"], 0.0))      # the close views' subject = the light's focus (the stage focus put the tree in the presets' near-lens darkening x0.6)


def _pick_edge(fields, cam, aim, half, dmin, dmax, exclude=()):
    """the longest field edge whose middle lies in a lens's view wedge between dmin and dmax"""
    cx, cy = cam[0], cam[1]; ax, ay = aim[0] - cx, aim[1] - cy; al = math.hypot(ax, ay); best = None
    for i, f in enumerate(fields):
        p = f["pts"]
        for j in range(len(p)):
            a, b = p[j], p[(j + 1) % len(p)]; mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; d = math.hypot(mx - cx, my - cy); ln = math.hypot(b[0] - a[0], b[1] - a[1])
            if not (dmin < d < dmax) or ((mx - cx) * ax + (my - cy) * ay) / (d * al) < math.cos(math.radians(half)) or (i, j) in exclude: continue
            if best is None or ln > best[0]: best = (ln, i, j)
    return best and best[1:]


def demo(season="summer"):
    """for show_terrain.py: piece 6's demo place + the trees above"""
    import importlib, fields as FD; importlib.reload(FD)
    objs = FD.demo(season); g = objs[0]
    return objs + plant(g, *layout(g, season))


def layout(g, season):
    """the demo's trees on g -> (trees, season, lenses, hero, keep_off) for plant()"""
    T = single(*HERO_OAK, "oak", 1.0, rot=0.6) + single(*LONE_BIRCH, "birch", 0.9, rot=2.0)
    T += [dict(t) for t in CLUMP]
    T += [tr for tr in stream_line(g, side=6.5, along=(560.0, 740.0), kind="birch", spacing=7.5, seed=8, size=(0.8, 1.05))
          if not GAP[0] < tr["x"] < GAP[1]]      # the stream's near bank from x ~ +90 to -90
    fl = json.loads(g["terrain"].get("fields") or "[]")
    for cam, aim, half, dmin, dmax, kinds, seed in (((10.0, -24.0), (0.0, 40.0), 24.0, 45.0, 220.0, [("oak", 3), ("lime", 2), ("birch", 1), ("pine", 1)], 11),
                                                    ((60.0, -300.0), (110.0, -10.0), 16.0, 120.0, 330.0, [("oak", 3), ("lime", 1), ("poplar", 1)], 12)):
        e = _pick_edge(fl, cam, aim, half, dmin, dmax)
        if e:      # that edge and the next one (an L along two sides of the field)
            for k in (0, 1): T += field_line(g, field=e[0], edge=e[1] + k, kinds=kinds, spacing=9.0, seed=seed + k, gap=0.15)
    rd = json.loads(g["terrain"].get("roads") or "[]")
    if rd:      # poplars along the road up the valley, both sides (the valley lens)
        r = rd[0]; xy = np.array([r["x"], r["y"]]).T; run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(xy, axis=0).T))])
        a0 = float(np.interp(240.0, xy[:, 1], run)) if xy[:, 1].max() > 240 else 0.0; a1 = float(np.interp(470.0, xy[:, 1], run)) if xy[:, 1].max() > 470 else run[-1]
        for sd, sdd in ((5.2, 21), (-5.2, 22)):
            T += road_line(g, road=0, side=sd, along=(a0, a1), kind="poplar", spacing=8.5, seed=sdd, size=(0.9, 1.1), gap=0.06)
    import grass as GR
    lenses = [tuple(v[1]) for v in VIEWS if v[0] != "high"]      # the hero LOD where a lens stands (the high lens: 120 m up = LOD 1)
    for tr in T: tr["blossom"] = bool(tr.get("blossom")) and season == "spring"      # blossom = spring only
    return T, season, lenses, HERO, GR.FEET


def replant(season=None, name="tg_trees7"):
    """iteration helper (lead / fix rounds): drop this piece's objects from the open terrain scene and plant again on
    the ground already there (the other pieces untouched)"""
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.name.startswith(name)]: bpy.data.objects.remove(o, do_unlink=True)
    c = bpy.data.collections.get(name + "_protos")
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for m in [m for m in bpy.data.materials if m.name.startswith("tg_t7_")]: bpy.data.materials.remove(m)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    g = sc.objects["tg_field"]; T, season_, lenses, hero, keep = layout(g, season or g["terrain"]["season"])
    return plant(g, T, season=season_, lenses=lenses, hero=hero, keep_off=keep)

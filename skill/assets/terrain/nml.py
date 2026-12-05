"""TERRAIN 12: NO-MAN'S-LAND (step 5, the world kit; overnight run 2026-12-05, the raised bar). The torn ground in front
of the APPROVED trench (objects/trench.py, placed as it is, never edited): shell craters, churned mud, water standing in
the holes, the approved barbed wire in a belt, blasted stumps, rocks, planks, dead grass; its own demo place (the
trench + no-man's-land + the far relief / ridges), NOT the country-road chain.
    import nml as NML
    made = NML.demo(season)                                    -> trench + field + forest + ridges + this piece
    o, info = NML.torn(g, season, zone=ZONE, craters=None, seed=12)    (g = field_ground.ground: the base it fades into)
    NML.water(o, info, season) / NML.belt(info, rows=BELT_ROWS) / NML.debris(info, season) / NML.tufts(...) / NML.clods(...)
Open parameters: ZONE (the torn area + FADE), TRENCH_AT (where the approved bay stands), HERO (hand-placed craters
(x, y, R, depth, age 0 fresh..1 old)), N_RANDOM + seed (the rest), BELT_ROWS / COIL (the wire), STUMPS / ROCKS / PLANKS,
TRAILS (boot-print paths), season keys nml_* in seasons.py.

FEATURE LIST (refs terrain/ref/FEATURES_no_mans_land.md, frames ref/no_mans_land/: NO ref frame has a crater, churned
mud or water in a hole: knowledge (WW1 Western Front photos, Somme / Ypres 1916-17) in the house style, said plainly):
  [1] SHELL CRATERS (knowledge): bowls 1.6-7.6 m across, 0.3-1.3 m deep, round-ish with a wobbly outline; a RAISED LIP of
      thrown earth (steep inside, long apron outside, uneven height round the ring); OVERLAPPING craters (the newer one
      cuts into the older one's rim); OLDER craters softened (shallower, rounder lips, dead grass back on them).
  [2] CHURNED MUD (bell_42's chunky clods for the shape, czech_10 / czech_22.6 for the earth tones): lumpy ground at
      three sizes (0.5-2 m swells, 20-50 cm lumps, clods as geometry near the lens), dark gaps between lumps, wetter
      darker blotches, the thrown earth on the lips a step paler (clay), the bowls darker with depth; BOOT PRINTS along
      patrol paths (roads.py's prints).
  [3] WATER IN THE HOLES (water.py's still-water drawing, pond-style attributes): a flat sheet at one level in a bowl
      (the bowl's own walls make the waterline), sky-coloured in the middle, muddy at the margin, a DARK WET RIM on the
      mud just above it; summer only a few low puddles, autumn / spring full, winter ice.
  [4] DEBRIS: the approved barbed wire (barbed_wire.fence + concertina) in a BELT of two fence rows + a coil, ~24-29 m
      out, one gap blown by a crater, one bay snapped per chunk (instanced: linked copies of 15 m chunks); blasted stumps
      + tall shattered trunks (stump.py, near = built, far = linked copies of the trunk); a few rocks (rocks.rock); broken
      planks (drawn.mat timber = the stake's); sparse dead grass tufts between the craters (parts.meadow).
  [5] THE TRENCH JOIN: trench.demo() as approved (bay, collapse, dress, grass, 2 courses of sandbags), built round (0, 0)
      with ground far=TF (800 = a plane to the horizon under our holes) and moved whole to TRENCH_AT; our ground covers
      its outer zone 4.5 cm above its surface (same height function trench.height) with a ragged see-through edge onto
      the parapet's spoil, so no seam, no float, no z-fight; its banks run on past the bay ends and fade out.
  [6] SEASONS: summer dried pale mud with dark cracks + some green weeds, few puddles; autumn wet dark mud, full holes;
      winter snow with the dark mud showing on the steep lips, ice in the holes; spring mud + green shoots + full holes.
  [7] NEAR = GEOMETRY (crater lips, clods, tufts, wire, stumps), FAR = PAINT (the churn as painted lumps fading to tone);
      the torn zone fades out (ragged alpha, its edge wandering +-14 m) into the field ground (piece 1) on the relief
      (piece 2: an enemy ridge rising from ~180 m, the far forest from 175 m) + the ridges (piece 3).
MEASURED 2026-12-05 (own build + grab loop on show_terrain.py's build half, preset "clear" as-is + the WORLD-HAZE
DIAGNOSTIC (haze 60-700 m 0.6, edge 0.9, memory only); lenses step (a man on the fire step over the sandbags), low (a
crouch on a lip, across a watered crater to the people + parapet), high (over the trench, craters + belt); people
tommy + poilu (winter: their coats) facing each other on the stage; grabs nml_ours/, sheet nml_check.jpg). "clear" is
the fitting preset: the only NML refs in daylight (czech_22.6 / 23 defence line, sniper_47 / 48.3 winter hits) are
clear sun, and pieces 1-11 were all measured under it. Richness LC / ED (grass.py's method) ours (diag) vs the nearest
ref crop (NO ref has a crater / churned mud / water in a hole: these are loose analogues): see the sheet's lines.
Join: the approved parapet spoil #874517 (step lens) -> our spoil band #823e15 -> our mud (no colour seam).
Crash 2026-12-05 10:38: the memory guard killed Blender at 29.5 GB during the autumn compile of r3's ground material
(a Bump on the lumps + the transparent-shadow pass): both gone (painted lumps; the ground casts no shadow), compiles
since peak 19.8-20.7 GB (fresh Blender, every piece's materials at once). Build 32-59 s, compile ~1.5-2.5 min a season.
FIX ROUND (lead, 2 offs): (1) the spoil-colour join narrowed to a 1.5 m feather (5 m read as one painted orange sheet),
thrown-clay lumps painted out to ~6 m + instanced clay clods (trench.dress()'s tones) on them; (2) crater walls: a dark
topsoil lip over a paler subsoil band, stone grit, wet + damp bands and a muddy tide mark over the water, clods + stones
(instanced) down the walls, roots out of the topsoil and splintered planks half buried in the near bowls (wall_bits()).
Numbers: nml_check.jpg's lines.
"""
import importlib, json, math, os, random, sys
import bpy
import numpy as np
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
OBJ = os.path.abspath(os.path.join(HERE, "..", "objects"))
for p_ in (HERE, OBJ, os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import parts as P
from cl_lib import hx4
import seasons
import field_ground as FG
import roads as RD
import grass as GR

TAG = "tg_nml12"
TRENCH_AT = (0.0, -9.0)        # the approved bay's (0, 0) in the world: its front (+y) faces no-man's-land
BAYS = [TRENCH_AT]             # world.py 2026-12-05: the trench LINE = copies of the approved bay at these (0, 0)s (footprints must not overlap: >= 16 m apart in x)
BAY, COL = (-4.0, 4.0), (1.6, 0.95)      # = trench.demo()'s bay + collapse
TF = 6.0                       # trench.ground(far=): its mesh spans the bay +-3.6 m in x, +-6 m in y
SPOIL = ("#c45a24", "#a8521c", "#8c4a20")      # trench.py's parapet spoil (#a4643c / #875232 / #7a4a30 through ITS emission light) pre-compensated for OUR ground light: measured to its #884517
HOLE = dict(front=(2.6, 0.8, 4.3, 1.0), back=(3.6, 0.8, 7.0, 0.4))      # the hole that shows the bay: (y edge, ragged, x edge, ragged) in front / behind
HOLE_SNOW = dict(front=(1.45, 0.2, 4.15, 0.2), back=(0.95, 0.2, 4.15, 0.2))      # winter: only the dug bay shows; our snow lies over its parapet + parados (the approved objects stay untouched)
LIFT = 0.045                   # m our ground lies over the trench's outer zone (its spoil is lumpy +-3.5 cm)
ZONE, FADE = (-95.0, -70.0, 95.0, 190.0), 28.0      # the torn area (x0, y0, x1, y1), faded out over FADE m (ragged)
DENSE = ((-16.0, 16.0), (-8.0, 24.0))               # 0.12 m grid here (the lenses' near ground), growing outward
FIELD = dict(size=(100.0, 100.0), at=(0.0, 20.0), step=0.5, far=800.0)
AMP = 0.2
FLAT = [(0.0, 0.0, 3.0), (TRENCH_AT[0], TRENCH_AT[1], 9.5)]      # the stage + the trench sit level (the bay's ground is z 0)
STAGE = (0.0, 0.0)
NML_RELIEF = dict(ridges=[([(-900.0, 460.0), (-300.0, 430.0), (0.0, 440.0), (350.0, 420.0), (900.0, 450.0)], 45.0, 260.0),      # the enemy ridge: its foot climbs from ~180 m
                          ([(-900.0, 900.0), (0.0, 860.0), (900.0, 890.0)], 80.0, 300.0)], hills=[], valleys=[], roll=1.2, seed=5, calm=30.0)
HERO = [(3.8, 7.0, 2.1, 0.9, 0.1), (-3.2, 4.6, 1.5, 0.65, 0.0), (6.5, 0.8, 2.6, 1.1, 0.0), (-6.8, 1.8, 3.0, 1.2, 0.55),
        (-9.6, 3.9, 2.0, 0.9, 0.0), (-2.5, 9.8, 1.8, 0.7, 0.2), (11.0, 9.0, 2.4, 1.0, 0.75), (22.5, 15.2, 2.3, 0.95, 0.0)]
WET_HERO = (0, 1, 5)           # HERO craters that always hold water (autumn / winter / spring; summer: a puddle)
N_RANDOM = 950
BELT_ROWS = [(15.0, -45.0, 45.0, (4,)), (19.5, -30.0, 30.0, ())]      # (y, x0, x1, chunks left out: the gap the crater blew)
CHUNK = 15.0                   # m of fence built once and copied along a row (5 bays of 3 m)
COIL = (16.4, -18.0, 18.0, 9.0)      # concertina: y, x0, x1, chunk length
STUMPS = [(-8.0, 9.0, 2.2, 4), (10.5, 4.5, 1.4, 7), (-13.5, 15.5, 2.5, 11), (9.5, 24.0, 3.0, 21), (-4.5, 28.0, 1.8, 13),
          (15.0, 13.0, 0.9, 3), (-17.0, 5.0, 1.7, 9), (13.0, 31.0, 2.4, 17)]      # (x, y, height, seed)
ROCKS = [(-4.2, -2.4, 0.45), (5.0, 3.6, 0.3), (-1.6, 6.9, 0.22), (9.8, 13.2, 0.55), (-11.0, 11.0, 0.38), (2.2, 15.8, 0.3)]
PLANKS = [(-3.0, 2.0, 1.6, 0.3), (3.0, 3.4, 1.2, 1.9), (-8.5, 12.5, 2.0, 0.8), (6.0, 13.2, 1.0, 2.6), (1.5, 17.6, 1.8, 0.2), (-1.8, -3.8, 1.4, 2.2)]
TRAILS = [[(2.6, -2.9), (2.0, -0.4), (1.6, 2.4), (0.6, 5.6), (0.9, 8.6), (2.2, 11.6), (4.2, 14.2)],
          [(-4.8, -2.9), (-3.6, -1.4), (-1.6, -0.2)]]
FEET = [(-0.6, 0.0, 0.45), (0.7, 0.3, 0.45)]
VIEWS = [  # (name, camera, aim, lens)
    ("step", (-1.0, -8.3, 1.25), (0.4, 6.0, 0.0), 24),           # a man on the fire step looking over the sandbags across no-man's-land
    ("low", (5.3, 10.6, None), (-0.5, -6.0, 0.0), 24),           # low over the craters + water toward the people and the parapet (z = ground + 1.1: crouched)
    ("high", (-26.0, -27.0, 19.0), (3.0, 15.0, 0.0), 24)]        # high over the trench, the craters and the wire belt
VIEW_FOCUS = dict(step=(0.05, 0.15, 0.0), low=(0.05, 0.15, 0.0), high=(2.0, 10.0, 0.0))
LENSES = [(-1.0, -8.3), (5.3, 10.6), (0.0, 0.0)]      # ground spots the near geometry (clods, tufts) thins out from
_INFO = {}


def _smooth(t): t = np.clip(t, 0.0, 1.0); return t * t * (3 - 2 * t)


def _nz(X, Y, f, ox, oz):
    return np.fromiter((noise.noise((x * f + ox, y * f, oz)) for x, y in zip(X.tolist(), Y.tolist())), np.float64, len(X))


def _axis(a, b, lo, hi, step=0.12, grow=0.025, cap=2.5):
    out = [a]; v = a
    while v < b:
        d = 0.0 if lo <= v <= hi else min(abs(v - lo), abs(v - hi)); v = min(b, v + min(cap, step + d * grow)); out.append(v)
    return np.array(out)


def craters(seed=12, n=N_RANDOM, zone=ZONE, hero=HERO):
    """the crater list (x, y, R, depth, age, phase), oldest first: HERO + n random, densest 5-80 m in front of the
    trench, thinner behind it; none on the stage, the trench's footprint, the wire rows (but the blown gap), the trails,
    the low lens's ground; overlaps allowed, never one swallowed by another"""
    rnd = random.Random(seed); out = [(x, y, R, D, a, rnd.random()) for x, y, R, D, a in hero]; tries = 0
    pts = [p for t in TRAILS for p in t]
    while len(out) < n + len(hero) and tries < n * 60:
        tries += 1; x = rnd.uniform(zone[0] + 3, zone[2] - 3); y = rnd.uniform(zone[1] + 3, zone[3] - 3); yl = y - TRENCH_AT[1]
        dens = 0.35 if yl < 0 else (0.55 + 0.45 * min(1.0, yl / 12.0)) * (1.0 - 0.5 * max(0.0, (y - 80.0) / 45.0))
        if rnd.random() > dens: continue
        u = rnd.random(); R = rnd.uniform(0.8, 1.4) if u < 0.55 else rnd.uniform(1.4, 2.4) if u < 0.88 else rnd.uniform(2.4, 3.8)
        age = rnd.random() ** 1.4; D = R * rnd.uniform(0.32, 0.48) * (1 - 0.45 * age)
        if math.hypot(x - STAGE[0], y - STAGE[1]) < 3.4 + R * 1.7: continue
        if any(abs(x - bx) < BAY[1] + TF * 0.6 + R * 1.8 + 1.0 and abs(y - by) < TF + R * 1.8 + 1.0 for bx, by in BAYS): continue
        if any(abs(y - ry) < R * 1.6 + 0.8 and x0 - R < x < x1 + R for ry, x0, x1, _ in BELT_ROWS): continue
        if abs(y - COIL[0]) < R * 1.6 + 0.8 and COIL[1] - R < x < COIL[2] + R: continue
        if any(math.hypot(x - px, y - py) < R * 1.3 + 0.6 for px, py in pts): continue
        if any(math.hypot(x - lx, y - ly) < R * 1.8 + 1.5 for lx, ly in LENSES[:2]): continue
        if any(math.hypot(x - sx, y - sy) < R + 1.0 for sx, sy, *_ in STUMPS + ROCKS): continue
        if any(math.hypot(x - c[0], y - c[1]) < 0.5 * (R + c[2]) for c in out): continue
        out.append((x, y, R, D, age, rnd.random()))
    return sorted(out, key=lambda c: -c[4])


def _trails(X, Y):
    """(across, along) metres of the nearest trail within 0.8 m (99 elsewhere)"""
    tu = np.full(len(X), 99.0); tv = np.zeros(len(X)); best = np.full(len(X), 0.8)
    for t in TRAILS:
        s0 = 0.0
        for (ax, ay), (bx, by) in zip(t, t[1:]):
            dx, dy = bx - ax, by - ay; ln = math.hypot(dx, dy); ux, uy = dx / ln, dy / ln
            v = (X - ax) * ux + (Y - ay) * uy; u = -(X - ax) * uy + (Y - ay) * ux
            ok = (v >= -0.2) & (v <= ln + 0.2) & (np.abs(u) < best)
            tu[ok] = u[ok]; tv[ok] = s0 + v[ok]; best[ok] = np.abs(u[ok]); s0 += ln
    return tu, tv


def _field(X, Y, base, cl, T, H=HOLE):
    """z + attributes of the torn ground at the points: the field's base + churn + craters, the trench join"""
    x0, y0, x1, y1 = ZONE
    wz = _smooth((np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) + 14.0 * _nz(X, Y, 0.012, 4.4, 7.7)) / FADE)      # the edge wanders +-14 m (a ruled line from the high lens)
    ws = _smooth((np.hypot(X - STAGE[0], Y - STAGE[1]) - 1.6) / 1.6)      # the stage stays level under the people
    res = (0.07 * _nz(X, Y, 0.6, 1.3, 0.4) + 0.035 * _nz(X, Y, 1.8, 2.7, 1.1) + 0.016 * _nz(X, Y, 4.2, 5.1, 2.3)) * (0.2 + 0.8 * ws)
    for ry, rx0, rx1, _ in BELT_ROWS + [(COIL[0], COIL[1], COIL[2], ())]:      # the wire's line: trodden flatter (the chunks are copies)
        res *= 1.0 - 0.7 * (1 - _smooth((np.abs(Y - ry) - 0.6) / 1.2)) * (1 - _smooth((np.maximum(rx0 - X, X - rx1)) / 2.0))
    A = {k: np.zeros(len(X)) for k in ("crat", "dep", "rim", "old")}
    for cx, cy, R, D, age, ph in cl:
        idx = np.nonzero((np.abs(X - cx) < 2.1 * R) & (np.abs(Y - cy) < 2.1 * R))[0]
        if not len(idx): continue
        dx, dy = X[idx] - cx, Y[idx] - cy; a = np.arctan2(dy, dx)
        wob = 1 + 0.1 * np.sin(3 * a + ph * 6) + 0.06 * np.sin(5 * a + ph * 11)
        u = np.hypot(dx, dy) / (R * wob)
        bowl = np.where(u < 1, -D * np.clip(1 - u * u, 0, 1) ** (1.6 + 1.2 * age), 0.0)
        Hr = D * (0.42 - 0.24 * age) * np.clip(1 + 0.35 * np.sin(2 * a + ph * 3) + 0.2 * np.sin(7 * a + ph * 5), 0.25, 2)
        lip = Hr * np.exp(-((u - 1.0) / np.where(u < 1, 0.13 + 0.1 * age, 0.34 + 0.2 * age)) ** 2)
        apron = 0.35 * Hr * np.exp(-np.maximum(u - 1, 0) / 0.55) * _smooth((u - 0.85) / 0.15)
        s_in = 1 - _smooth((u - 0.82) / 0.2)      # inside the new bowl the older ground is gone
        res[idx] = res[idx] * (1 - s_in) + (bowl + lip + apron) * wz[idx] * ws[idx]
        A["crat"][idx] = np.maximum(A["crat"][idx], np.where(u < 1, 1 - u * u, 0) * wz[idx])
        A["dep"][idx] = np.maximum(A["dep"][idx], -bowl * wz[idx])
        A["rim"][idx] = np.maximum(A["rim"][idx], np.exp(-((u - 1.08) / 0.38) ** 2) * (1 - 0.6 * age) * wz[idx] * ws[idx])
        A["old"][idx] = np.where(u < 1.4, np.maximum(A["old"][idx], age), A["old"][idx])
    z = base + res * wz
    # THE TRENCH JOIN: in its footprint our ground = trench.height + LIFT (over its outer zone, the hole shows the rest);
    # outside it the parapet / parados banks run on and fade over 22 m; a 2 m blend so no step
    r1, r2 = 0.45 + 0.5 * _nz(X, Y, 0.9, 7.1, 3.3), 0.45 + 0.5 * _nz(X, Y, 0.9, 9.4, 4.4)
    (fy, fr, fx_, fxr), (by, br, bx, bxr) = H["front"], H["back"]
    prof = None
    for tx, ty in BAYS:      # one bay = the approved single join; more (world.py's trench line): each bay's own profile in its footprint, the faded banks max-joined between
        xl, yl = X - tx, Y - ty; fx = BAY[1] + TF * 0.6
        near = np.nonzero((np.abs(yl) < TF + 0.5) & (np.abs(xl) < 40.0))[0]
        p = np.zeros(len(X))
        p[near] = [T.height(a, b, BAY[0], BAY[1], COL) for a, b in zip(xl[near].tolist(), yl[near].tolist())]
        p *= np.where(np.abs(xl) > fx, 1 - _smooth((np.abs(xl) - fx) / 3.0), 1.0)      # the banks end round past the bay (10-22 m read as a ruled rail from above)
        d = np.maximum(np.maximum(np.abs(xl) - fx, np.abs(yl) - TF), 0.0)
        h = np.where(yl >= 0, np.maximum(yl - (fy + fr * r1), np.abs(xl) - (fx_ + fxr * r2)), np.maximum(-yl - (by + br * r1), np.abs(xl) - (bx + bxr * r2)))      # <0 = the hole (the bay, its parapet + parados show); behind: the approved parados turf + its grass show (not in winter)
        if prof is None: prof, dF, hm, inside = p, d, h, d == 0
        else: prof = np.where(d == 0, p, np.where(inside, prof, np.maximum(prof, p))); dF = np.minimum(dF, d); hm = np.minimum(hm, h); inside |= d == 0
    wt = 1 - _smooth(dF / 2.0)
    z = (z + prof) * (1 - wt) + (prof + LIFT) * wt
    A["hole"] = hm < 0
    A["fade"] = wz * np.clip(hm / 0.45, 0, 1)      # 1 = our mud; ragged + thinning onto the spoil at the hole's edge
    A["fade"] = np.where(dF > 0, np.maximum(A["fade"], wz * np.clip(dF, 0, 1)), A["fade"])
    A["tj"] = (1 - _smooth(hm / 1.5)) * (hm > 0)      # near the bay: its spoil colour, a 1.5 m feather only (fix round: 5 m read as one painted orange sheet)
    A["tl"] = (1 - _smooth(hm / 6.0)) * (hm > 0)      # thrown clay lumps in the mud out to ~6 m
    A["tu"], A["tv"] = _trails(X, Y)
    gn = _nz(X, Y, 0.16, 3.3, 1.1) + 0.35 * _nz(X, Y, 0.7, 1.7, 2.2)
    A["grs"] = _smooth((gn + 0.4 * A["old"] - 1.3 * A["crat"] - 0.7 * A["rim"] + 0.05) / 0.12) * wz * (np.abs(A["tu"]) > 0.5)      # dead grass between the holes
    A["prof"] = prof; A["wt"] = wt
    A["grs"] *= 1 - A["tj"]      # fresh spoil by the bay: no grass
    return z, A


# ---------------------------------------------------------------- the ground's material
def _A(N, nm):
    a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a.outputs["Fac"]


def _vor(N, L, vec, sc, feature="F1"):
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = feature; vo.inputs["Scale"].default_value = sc; L.new(vec, vo.inputs["Vector"])
    if feature == "DISTANCE_TO_EDGE": return vo.outputs["Distance"], None
    cs = N.new("ShaderNodeSeparateColor"); L.new(vo.outputs["Color"], cs.inputs[0]); return vo.outputs["Distance"], cs.outputs[0]


def ground_mat(name, s):
    """churned mud: 3 tones by the relief light, blotches, the lips' paler thrown clay, painted lumps + dark gaps near,
    darker with depth, wet patches, a dark wet rim over the waterline, dead grass between the holes, cracks (summer),
    shoots (spring), boot prints on the trails, snow with the mud on the steep lips (winter); a ragged see-through edge"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.surface_render_method = "DITHERED"; m.cycles.emission_sampling = "NONE"
    N, L = m.node_tree.nodes, m.node_tree.links; _m, _st, _ns, _ss, _mx = FG._m, FG._step, FG._noise, RD._ss, RD._mix
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.9; b.inputs["Specular IOR Level"].default_value = 0.2
    geo = N.new("ShaderNodeNewGeometry"); pos = geo.outputs["Position"]
    nzs = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], nzs.inputs[0]); nz = nzs.outputs["Z"]
    crat, dep, rim, old, wl, fade, grs, tu, tv, tj, tl = (_A(N, k) for k in ("crat", "dep", "rim", "old", "wl", "fade", "grs", "tu", "tv", "tj", "tl"))
    dist = N.new("ShaderNodeCameraData").outputs["View Distance"]; near = _m(N, L, "SUBTRACT", 1.0, _ss(N, L, dist, 18.0, 55.0))

    def light(normal=None):
        d_ = N.new("ShaderNodeBsdfDiffuse"); d_.inputs["Color"].default_value = (1, 1, 1, 1)      # linear
        if normal is not None: L.new(normal, d_.inputs["Normal"])
        s2 = N.new("ShaderNodeShaderToRGB"); L.new(d_.outputs[0], s2.inputs[0]); bw = N.new("ShaderNodeRGBToBW"); L.new(s2.outputs["Color"], bw.inputs[0]); return bw.outputs[0]
    up = N.new("ShaderNodeCombineXYZ"); up.inputs["Z"].default_value = 1.0
    r = _m(N, L, "DIVIDE", light(), _m(N, L, "MAXIMUM", light(up.outputs[0]), 1e-4))      # (a Bump for the lumps tripled the tree: the autumn compile went 15 -> 29.5 GB, killed)      # field_ground's RELIEF READS: this face's light / flat ground's
    lit, dk = _st(N, L, r, 1.03, 1.1), _m(N, L, "SUBTRACT", 1.0, _st(N, L, r, 0.72, 0.86))

    def tones(t3, k=0.85):
        c = _mx(N, L, _m(N, L, "MULTIPLY", lit, k), t3[1], t3[0]); return _mx(N, L, _m(N, L, "MULTIPLY", dk, k), c, t3[2])
    col = tones(s["nml_mud"])
    col = _mx(N, L, _m(N, L, "MULTIPLY", _st(N, L, _ns(N, L, pos, 0.3, 2.0), 0.56, 0.61), 0.6), col, s["nml_blot"])      # darker wetter blotches 2-4 m
    rk = _st(N, L, _m(N, L, "ADD", rim, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _ns(N, L, pos, 1.6, 2.0), 0.5), 0.6)), 0.42, 0.5)
    col = _mx(N, L, rk, col, tones(s["nml_rim"]))      # thrown earth on the lips, spattered edge
    col = _mx(N, L, _m(N, L, "MULTIPLY", tj, 0.92), col, tones(SPOIL))      # near the bay: the approved trench's spoil clay, so its parapet joins without a colour seam
    lu = _m(N, L, "MULTIPLY", _st(N, L, _m(N, L, "ADD", _ns(N, L, pos, 3.2, 3.0), _m(N, L, "MULTIPLY", tl, 0.12)), 0.58, 0.62), tl)
    col = _mx(N, L, lu, col, tones(SPOIL))      # thrown clay lumps scattered into the mud (the clods() lumps lie on them)
    # churn paint: each lump its own tone (noise, never cells: voronoi cells read as tiles); the lumps' light = the bump above
    lump = _ns(N, L, pos, 4.5, 3.0)      # painted lumps ~10-25 cm: a lit top + a dark underside step, near only (bell_42's clods)
    jit = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _m(N, L, "MULTIPLY", _st(N, L, lump, 0.56, 0.6), 0.32), _m(N, L, "MULTIPLY", _st(N, L, lump, 0.42, 0.38), 0.3)), near)
    col = RD._scale(N, L, col, _m(N, L, "ADD", 1.0, jit))
    col = RD._scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", _ss(N, L, dep, 0.03, 0.7), 0.3)))      # darker down the bowl (read from a low lens; 0.45 sank the walls to one dark tone, LC 6)
    col = _mx(N, L, _m(N, L, "MULTIPLY", _ss(N, L, dep, 0.45, 1.1), 0.45), col, s["nml_pit"])
    wall = _m(N, L, "MULTIPLY", _ss(N, L, crat, 0.05, 0.25), _m(N, L, "SUBTRACT", 1.0, _ss(N, L, crat, 0.75, 0.95)))      # the bowl's walls
    fl = _m(N, L, "MULTIPLY", _st(N, L, _ns(N, L, pos, 13.0, 2.0), 0.64, 0.68), _m(N, L, "MULTIPLY", wall, near))
    col = _mx(N, L, fl, col, s["nml_rim"][1])      # clods + grit fallen back down the walls (r3: the walls read as one smooth dark tone, LC 5 vs 32)
    dw = _m(N, L, "ADD", dep, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _ns(N, L, pos, 1.6, 2.0), 0.5), 0.1))      # layer borders wander
    top = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, _st(N, L, dw, 0.15, 0.19)), wall)
    sub = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _st(N, L, dw, 0.21, 0.25), _m(N, L, "SUBTRACT", 1.0, _st(N, L, dw, 0.52, 0.57))), wall)
    col = _mx(N, L, _m(N, L, "MULTIPLY", top, 0.85), col, s["nml_pit"])      # the dark topsoil lip
    col = _mx(N, L, _m(N, L, "MULTIPLY", sub, 0.85), col, tones(s["nml_rim"]))      # the paler subsoil clay under it
    gr2 = _m(N, L, "MULTIPLY", _st(N, L, _ns(N, L, pos, 24.0, 2.0), 0.6, 0.63), _m(N, L, "MULTIPLY", wall, near))
    col = _mx(N, L, gr2, col, s["nml_stone"])      # stones + grit in the walls
    rn = _st(N, L, _ns(N, L, pos, 6.0, 1.0), 0.47, 0.5)
    col = RD._scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", rn, wall), _m(N, L, "MULTIPLY", near, 0.38))))      # darker wet blotches on the walls
    if s.get("nml_wet"):
        wc, wk = s["nml_wet"]
        wm = _st(N, L, _m(N, L, "ADD", _ns(N, L, pos, 0.22, 2.0), _m(N, L, "MULTIPLY", crat, 0.35)), 0.55, 0.6)
        col = _mx(N, L, _m(N, L, "MULTIPLY", wm, wk), col, wc)
    wb = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, _ss(N, L, wl, 0.02, 0.16)), _m(N, L, "GREATER_THAN", wl, -0.03))
    col = _mx(N, L, _m(N, L, "MULTIPLY", wb, 0.85), col, s["nml_wetrim"])      # the dark wet band just over the waterline
    wb2 = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _st(N, L, wl, 0.15, 0.17), _m(N, L, "SUBTRACT", 1.0, _st(N, L, wl, 0.3, 0.32))), _m(N, L, "GREATER_THAN", wl, -0.03))
    col = RD._scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", wb2, 0.22)))      # a second, damp band
    if s.get("nml_tide"):
        td = _m(N, L, "MULTIPLY", _st(N, L, wl, 0.32, 0.335), _m(N, L, "SUBTRACT", 1.0, _st(N, L, _m(N, L, "ADD", wl, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _ns(N, L, pos, 4.0, 2.0), 0.5), 0.03)), 0.37, 0.385)))
        col = _mx(N, L, _m(N, L, "MULTIPLY", td, 0.85), col, s["nml_tide"])      # the muddy tide mark where the water stood higher
    gl, gsh, gk = s["nml_grass"]
    gm = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _st(N, L, grs, 0.5, 0.56), gk), _m(N, L, "ADD", 0.5, _m(N, L, "MULTIPLY", _st(N, L, _ns(N, L, pos, 5.0, 3.0), 0.45, 0.55), 0.5)))      # broken: never a flat carpet patch
    gcol = _mx(N, L, _m(N, L, "MULTIPLY", _st(N, L, _ns(N, L, pos, 7.0, 3.0), 0.5, 0.58), 0.7), gl, gsh)
    gcol = _mx(N, L, _m(N, L, "MULTIPLY", dk, 0.6), gcol, gsh)
    col = _mx(N, L, gm, col, gcol)      # dead grass between the holes (blades near = tufts())
    if s.get("nml_crack"):
        cc, ck = s["nml_crack"]; ce, _ = _vor(N, L, pos, 5.0, "DISTANCE_TO_EDGE")
        bed = _m(N, L, "MAXIMUM", _ss(N, L, dep, 0.06, 0.3), _st(N, L, _ns(N, L, pos, 0.45, 2.0), 0.6, 0.64))      # dried bowl floors + dried puddle beds only
        crk = _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, _ss(N, L, ce, 0.01, 0.03)), _st(N, L, _ns(N, L, pos, 2.5, 2.0), 0.46, 0.5))      # broken: a crack runs, then stops
        crk = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", crk, _m(N, L, "MULTIPLY", bed, _m(N, L, "SUBTRACT", 1.0, gm))), _m(N, L, "SUBTRACT", 1.0, _ss(N, L, dist, 6.0, 22.0)))
        col = _mx(N, L, _m(N, L, "MULTIPLY", crk, ck), col, cc)
    if s.get("nml_shoot"):
        sc_, sk = s["nml_shoot"]; sd, sr = _vor(N, L, pos, 22.0)      # ~1 cm flecks (9 / m drew round green dots)
        sh = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "LESS_THAN", sd, 0.17), _m(N, L, "LESS_THAN", sr, sk)), _m(N, L, "MINIMUM", _m(N, L, "ADD", gm, _m(N, L, "MULTIPLY", rk, 0.5)), 1.0))
        col = _mx(N, L, sh, col, sc_)
    pr = RD._prints(N, L, tu, tv, 0.0, 0.66, 3)
    col = RD._scale(N, L, col, _m(N, L, "SUBTRACT", 1.0, _m(N, L, "MULTIPLY", pr, _m(N, L, "MULTIPLY", near, 0.4))))
    snow = None
    if s.get("nml_snow"):
        thr = s["nml_snow"]
        show = _st(N, L, _m(N, L, "ADD", _m(N, L, "ADD", _m(N, L, "MULTIPLY", rim, 0.5), _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, nz), 1.8)),
                            _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _ns(N, L, pos, 1.2, 3.0), 0.5), 0.7)), thr, thr + 0.06)
        scol = _mx(N, L, _m(N, L, "MULTIPLY", lit, 0.8), s["grass"], s["pale"]); scol = _mx(N, L, _m(N, L, "MULTIPLY", dk, 0.8), scol, s["deep"])
        col = _mx(N, L, show, scol, col); snow = _m(N, L, "SUBTRACT", 1.0, show)
    L.new(col, b.inputs["Base Color"])
    em = FG.light_out(N, L, b, dict(s, cool=None))
    if snow is not None and s.get("cool"):      # field_ground's snow rule (darker snow goes BLUE) on the snow only: the mud stays brown
        c_ = em.inputs["Color"].links[0].from_socket; hx_, k_ = s["cool"]; lc = N.new("ShaderNodeRGBToBW"); L.new(c_, lc.inputs[0])
        crr = hx4(hx_); cl = 0.2126 * crr[0] + 0.7152 * crr[1] + 0.0722 * crr[2]
        bl = N.new("ShaderNodeVectorMath"); bl.operation = "SCALE"; bl.inputs[0].default_value = tuple(v / cl for v in crr[:3]); L.new(_m(N, L, "POWER", lc.outputs[0], 0.75), bl.inputs["Scale"])      # linear
        t_ = _m(N, L, "MULTIPLY", _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, _st(N, L, lc.outputs[0], 0.3, 0.8)), k_), snow)
        L.new(FG._mix(N, L, t_, c_, bl.outputs[0]), em.inputs["Color"])
    al = _st(N, L, _m(N, L, "ADD", _m(N, L, "ADD", fade, _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _ns(N, L, pos, 0.5, 3.0), 0.5), 0.4)), _m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", _ns(N, L, pos, 0.05, 2.0), 0.5), 0.6)), 0.42, 0.5)      # ragged at two sizes: mud tongues + field islands at the far edge
    tr, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"); L.new(al, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL"); L.new(mx.outputs[0], out.inputs["Surface"])
    m["season"] = s.get("_name", "")
    return m


# ---------------------------------------------------------------- build
def place_trench(at=TRENCH_AT, far=TF):
    """the approved trench.demo() as it is (bay, collapse, dress, grass, sandbags), its ground with far=`far`, built round
    (0, 0) (dress() ray-casts by name: build it before any other ground) and moved whole to `at`"""
    T = importlib.import_module("trench"); importlib.reload(T)
    g0 = T.ground
    T.ground = lambda name, x0, x1, col=None, far_=800.0: g0(name, x0, x1, col, far=far)      # run time only: trench.py untouched
    before = set(bpy.data.objects.keys())
    try: T.demo(*BAY)
    finally: T.ground = g0
    new = [bpy.data.objects[k] for k in set(bpy.data.objects.keys()) - before]
    for o in new:
        if o.parent is None: o.location.x += at[0]; o.location.y += at[1]
        o[TAG] = 1
    return new, T


def torn(g, season, T, zone=ZONE, seed=12, name="tg_nml"):
    """the torn ground mesh over the zone (dense near the lenses), its attributes, the field sunk under it"""
    s = dict(seasons.SEASONS[season], _name=season)
    gco = np.empty(len(g.data.vertices) * 3); g.data.vertices.foreach_get("co", gco); gco = gco.reshape(-1, 3)
    (sx, sy), (ax, ay), st, far = FIELD["size"], FIELD["at"], FIELD["step"], FIELD["far"]
    gxs = np.array(FG._axis(ax - far, ax + far, ax - sx / 2, ax + sx / 2, st)); gys = np.array(FG._axis(ay - far, ay + far, ay - sy / 2, ay + sy / 2, st))
    GZ = gco[:, 2].reshape(len(gxs), len(gys))
    xs = _axis(zone[0], zone[2], *DENSE[0]); ys = _axis(zone[1], zone[3], *DENSE[1])
    XX, YY = np.meshgrid(xs, ys, indexing="ij"); X, Y = XX.ravel(), YY.ravel()
    cl = craters(seed)
    Z, A = _field(X, Y, GR._bilin(gxs, gys, GZ, X, Y), cl, T, HOLE_SNOW if s.get("nml_snow") else HOLE)
    nx, ny = len(xs), len(ys); I = np.arange(nx * ny).reshape(nx, ny)
    Zg = Z.reshape(nx, ny); Zp = np.pad(Zg, 1, mode="edge"); Zd = np.max([Zp[1 + i:1 + i + nx, 1 + j:1 + j + ny] for i in (-1, 0, 1) for j in (-1, 0, 1)], axis=0)
    Z = np.where(A["wt"] > 0.01, np.maximum(Zg, Zd).ravel(), Z)      # over the bay's outer zone our 12 cm chords ride ABOVE its sharp crests (its outline shell showed through)
    q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
    q = q[~A["hole"][q].all(1)]
    me = bpy.data.meshes.new(name); me.from_pydata(np.column_stack([X, Y, Z]), [], q)
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    A["wl"] = np.full(len(X), 9.0)
    info = dict(xs=xs, ys=ys, Z=Z.reshape(nx, ny), A=A, craters=cl, s=s, season=season, X=X, Y=Y)
    _INFO.clear(); _INFO.update(info)
    W = water_levels(info)
    for c, zw in W: _wl(info, c, zw)
    for k in ("crat", "dep", "rim", "old", "wl", "fade", "grs", "tu", "tv", "tj", "tl"):
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", A[k].astype(np.float32))
    me.materials.append(ground_mat(f"{name}_{season}", s))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o[TAG] = 1; o.visible_shadow = False      # its ragged edge would shade the field under it; the drawn tones shade the bowls
    # the field under it: just below where we fade, well below where we are solid, deep in the trench's footprint
    zz = GR._bilin(xs, ys, info["Z"], gco[:, 0], gco[:, 1]); fd = GR._bilin(xs, ys, A["fade"].reshape(nx, ny), gco[:, 0], gco[:, 1])
    inz = (gco[:, 0] > zone[0]) & (gco[:, 0] < zone[2]) & (gco[:, 1] > zone[1]) & (gco[:, 1] < zone[3])
    gco[inz, 2] = np.minimum(gco[inz, 2], zz[inz] - 0.04 - 0.3 * np.clip((fd[inz] - 0.97) / 0.02, 0, 1))
    inF = np.any([(np.abs(gco[:, 0] - bx) < BAY[1] + TF * 0.6 + 0.3) & (np.abs(gco[:, 1] - by) < TF + 0.3) for bx, by in BAYS], axis=0)
    gco[inF, 2] = -2.6
    g.data.vertices.foreach_set("co", gco.ravel()); g.data.update()
    info["water"] = W
    print("NML torn", season, "verts", len(X), "faces", len(q), "craters", len(cl), "water", len(W))
    return o, info


def z_at(X, Y):
    """our ground's height at points (the mesh's own grid, bilinear)"""
    return GR._bilin(_INFO["xs"], _INFO["ys"], _INFO["Z"], np.atleast_1d(np.asarray(X, float)), np.atleast_1d(np.asarray(Y, float)))


def water_levels(info):
    """[(crater, level)]: the bottom + fill x depth, under the lowest point of its lip; HERO wet ones always (summer: a puddle)"""
    s = info["s"]; fill, share = s["nml_fill"]; rnd = random.Random(7); out = []
    hero = {tuple(HERO[i][:2]) for i in WET_HERO}
    for c in info["craters"]:
        cx, cy, R, D, age, ph = c
        if (cx, cy) not in hero and rnd.random() > share: continue
        if D < 0.3: continue
        a = np.linspace(0, 2 * math.pi, 36, endpoint=False); rz = z_at(cx + R * np.cos(a), cy + R * np.sin(a))
        bot = float(z_at(cx, cy)[0]); f = fill if (cx, cy) not in hero else max(fill, 0.22)
        zw = min(bot + f * D * (0.6 + 0.4 * (1 - age)), float(rz.min()) - 0.07)
        if zw - bot > 0.05: out.append((c, zw))
    return out


def _wl(info, c, zw):
    cx, cy, R = c[:3]; A = info["A"]; X, Y = info["X"], info["Y"]
    idx = np.nonzero(np.hypot(X - cx, Y - cy) < R * 1.25)[0]; Zf = info["Z"].ravel()
    A["wl"][idx] = np.minimum(A["wl"][idx], Zf[idx] - zw)


def water(info, season, name="tg_nml_water", spokes=32):
    """one mesh of flat sheets, each at its crater's level, out to where the bowl rises through it (+5 cm under the mud);
    water.py's still-water drawing (pond attributes), ice in winter"""
    import water as WA
    s = dict(info["s"]); s.update(s.get("nml_wa") or {})
    V, F, A = [], [], dict(wu=[], ws=[], wW=[], wd=[], wr=[], wf=[], wt=[], wk=[], wx=[], wy=[], wq=[])
    RHO = [0.0, 0.25, 0.5, 0.7, 0.85, 0.95, 1.0]
    for (cx, cy, R, D, age, ph), zw in info["water"]:
        th = np.linspace(0, 2 * math.pi, spokes, endpoint=False); uu = np.linspace(0.0, 1.3, 66)
        px = cx + np.outer(np.cos(th), uu * R); py = cy + np.outer(np.sin(th), uu * R)
        zz = z_at(px.ravel(), py.ravel()).reshape(spokes, len(uu))
        rl = np.array([uu[np.argmax(row >= zw)] * R if (row >= zw).any() else 1.25 * R for row in zz]) + 0.05
        k0 = len(V); nr = len(RHO)
        for j, t in enumerate(th):
            for rho in RHO:
                x, y = cx + math.cos(t) * rl[j] * rho, cy + math.sin(t) * rl[j] * rho; V.append((x, y, zw))
                A["wu"].append(rho ** 2 if rho <= 1 else rho); A["ws"].append(t * rl[j]); A["wW"].append(rl[j]); A["wd"].append(min(1.0, 1.4 * (1 - rho) ** 1.3))      # rho^2: the sky band spreads over most of the sheet, the dark band only at the edge (rho: a pale disc in a blue ring = a target)
                for k in ("wr", "wf", "wt"): A[k].append(0.0)
                A["wk"].append(1.0); A["wx"].append(x); A["wy"].append(y); A["wq"].append(1.0)
        F += [(k0 + j * nr + i, k0 + ((j + 1) % spokes) * nr + i, k0 + ((j + 1) % spokes) * nr + i + 1, k0 + j * nr + i + 1) for j in range(spokes) for i in range(nr - 1)]
    if not V: return []
    return [WA._mesh(name, V, F, A, WA.water_mat(f"{name}_{season}", s))]


def _copy(objs, dx, dy, dz, rz=None):
    out = []
    for o in objs:
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location = (o.location.x + dx, o.location.y + dy, o.location.z + dz)
        if rz is not None: c.rotation_euler.z = rz
        c[TAG] = 1; out.append(c)
    return out


def belt(rows=BELT_ROWS, coil=COIL):
    """the approved barbed wire in a belt: one 15 m fence chunk (5 bays, a wooden stake, a snapped strand) + one 9 m
    concertina built once on level ground, then LINKED COPIES along the rows (data shared), each sunk to the lowest
    ground under it (the screw feet go 15 cm in)"""
    BW = importlib.import_module("barbed_wire"); importlib.reload(BW)
    n0 = set(bpy.data.objects.keys())
    ch = BW.fence("nml_fence", [i * 3.0 for i in range(6)], 0.0, lambda x, y: 0.0, seed=4, snapped=2, stake=3)
    cv = [o for o in ch if o.type == "CURVE"]
    ch += P.shell([o for o in cv if "wire" in o.name], BW.LINE, thick=0.0012) + P.shell([o for o in cv if "wire" not in o.name], BW.LINE, thick=0.002)
    ch += P.shell([o for o in ch if o.name.startswith("nml_fence_stake")], "#2e2116", thick=0.003)
    co = BW.concertina("nml_coil", 0.0, coil[3], 0.0, lambda x, y: 0.0)
    co += P.shell([co[0]], BW.LINE, thick=0.0012) + P.shell([co[1]], BW.LINE, thick=0.002)
    made = []
    for y, x0, x1, gaps in rows:
        for k, xa in enumerate(np.arange(x0, x1 - 1e-3, CHUNK)):
            if k in gaps: continue
            zs = z_at(xa + np.linspace(0, CHUNK, 16), np.full(16, y)); made += _copy(ch, xa, y, float(zs.min()) - 0.03)
    y, x0, x1, ln = coil
    for xa in np.arange(x0, x1 - 1e-3, ln):
        zs = z_at(xa + np.linspace(0, ln, 10), np.full(10, y)); made += _copy(co, xa, y, float(zs.min()) - 0.02)
    for o in ch + co: bpy.data.objects.remove(o, do_unlink=True)      # the masters (at the origin) go; their data stays in the copies
    print("NML belt objects", len(made), "new", len(set(bpy.data.objects.keys()) - n0))
    return made


def debris(season):
    """blasted stumps + tall shattered trunks (near built, far linked copies of the trunks), rocks, broken planks"""
    ST = importlib.import_module("stump"); importlib.reload(ST); RK = importlib.import_module("rocks"); importlib.reload(RK)
    D = importlib.import_module("drawn"); BW = importlib.import_module("barbed_wire")
    made, trunks = [], []
    for x, y, h, sd in STUMPS:
        z = float(z_at(x, y)[0]); objs = ST.stump(h, "blasted", seed=sd, at=(x, y, z - 0.05), grass=False, name=f"nml_stump{sd}")
        made += objs
        if h >= 1.8: trunks.append([o for o in objs if o.name == f"nml_stump{sd}" or (o.name.startswith("drawn_line") and (o.location - Vector((x, y, z - 0.05))).length < 1e-4)])
    rnd = random.Random(31)
    for i in range(22):      # the shattered wood far off: copies of the trunks (+ their lines)
        x, y = rnd.uniform(-70, 70), rnd.uniform(34, 100)
        if abs(x) < 12 and y < 50: continue
        src = rnd.choice(trunks); z = float(z_at(x, y)[0])
        made += _copy(src, x - src[0].location.x, y - src[0].location.y, z - 0.05 - src[0].location.z, rnd.uniform(0, 6.28))
    for i, (x, y, sz) in enumerate(ROCKS): made += RK.rock(sz, seed=60 + i, at=(x, y, float(z_at(x, y)[0])), grass=False, name=f"nml_rock{i}")
    wood = D.mat("barbed_wire_stake", BW.WOOD, tex="timberHD", metres=0.5, amt=0.3, along="Z", dirt=(BW.MUD, -0.5, -0.25, 0.8), ao=0.4)
    for i, (x, y, ln, yaw) in enumerate(PLANKS):
        ex, ey = math.cos(yaw) * ln / 2, math.sin(yaw) * ln / 2; z0, z1 = (float(v) for v in z_at([x - ex, x + ex], [y - ey, y + ey]))
        o = P.board(f"nml_plank{i}", (ln, 0.2, 0.03), (x, y, (z0 + z1) / 2 + 0.005), wood, rot=(rnd.uniform(-0.05, 0.05), -math.atan2(z1 - z0, ln), yaw))
        made += [o] + P.shell([o], "#2e2116", thick=0.003)
    for o in made: o[TAG] = 1
    return made


def _near_pts(info, n, keep, cond, seed, rmax=32.0):
    """n candidate points falling off as 1/d from the nearest lens, where cond(attrs at the point) holds"""
    rng = np.random.default_rng(seed); A = info["A"]; xs, ys = info["xs"], info["ys"]; sh = (len(xs), len(ys))
    X = rng.uniform(-rmax, rmax, n * 6); Y = rng.uniform(-8.0, 34.0, n * 6)
    d = np.min([np.hypot(X - lx, Y - ly) for lx, ly in LENSES], axis=0)
    ok = rng.random(len(X)) < np.minimum(1.0, 4.0 / np.maximum(d, 0.5))
    at = {k: GR._bilin(xs, ys, A[k].reshape(sh), X, Y) for k in ("crat", "rim", "grs", "fade", "wl", "dep", "tl")}
    at["hole"] = GR._bilin(xs, ys, A["hole"].astype(float).reshape(sh), X, Y)
    ok &= cond(at) & (at["hole"] < 0.01) & (at["fade"] > 0.9) & (at["wl"] > 0.04)
    for fx, fy, fr in keep: ok &= np.hypot(X - fx, Y - fy) > fr
    return X[ok][:n], Y[ok][:n]


def _wall_pts(info, k, seed, near=16.0, per_m2=40.0):
    """points on the walls (u 0.3-0.95) of every bowl within `near` m of the step / low lenses, above its water"""
    rng = np.random.default_rng(seed); X, Y = [], []
    for cx, cy, R_, D_, age, ph in info["craters"]:
        if min(math.hypot(cx - lx, cy - ly) for lx, ly in LENSES[:2]) > near: continue
        n = int(per_m2 * k * math.pi * R_ * R_ * 0.8); a = rng.uniform(0, 6.283, n); u = np.sqrt(rng.uniform(0.09, 0.9, n))
        X.append(cx + R_ * u * np.cos(a)); Y.append(cy + R_ * u * np.sin(a))
    if not X: return np.zeros(0), np.zeros(0)
    X, Y = np.concatenate(X), np.concatenate(Y); A = info["A"]; sh = (len(info["xs"]), len(info["ys"]))
    wl = GR._bilin(info["xs"], info["ys"], A["wl"].reshape(sh), X, Y); ok = wl > 0.05
    for fx, fy, fr in FEET: ok &= np.hypot(X - fx, Y - fy) > fr
    return X[ok], Y[ok]


def tufts(info, season):
    """sparse dead grass clumps between the craters (+ green weeds in summer, shoots in spring, stalks in winter)"""
    s = info["s"]; made = []
    for j, (kind, tall, amount) in enumerate(s["nml_tuft"]):
        X, Y = _near_pts(info, int(1800 * amount), FEET, lambda a: a["grs"] > 0.45, 11 + j)
        if not len(X): continue
        rnd = random.Random(5 + j)
        gr = P.meadow([(x, y, rnd.uniform(0.6, 1.15)) for x, y in zip(X.tolist(), Y.tolist())], kind=kind, tall=tall, per=(5, 10), sway=0, name=f"tg_nml_tufts{j}")
        co = np.empty(len(gr.data.vertices) * 3); gr.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        co[:, 2] += z_at(co[:, 0], co[:, 1]) - 0.01; gr.data.vertices.foreach_set("co", co.ravel()); gr.data.update(); gr[TAG] = 1; made.append(gr)
    return made


def clods(info, season, name="tg_nml_clods"):
    """clods as geometry on the lips near the lenses: 5 faceted lumps instanced (Geometry Nodes), never unique meshes"""
    s = info["s"]; key = f"{name}_protos_{season}"; c = bpy.data.collections.get(key)
    if c: [bpy.data.objects.remove(o, do_unlink=True) for o in list(c.objects)]; bpy.data.collections.remove(c)
    c = bpy.data.collections.new(key); bpy.context.scene.collection.children.link(c)
    mats = [P.toon(f"tg_nml_clod{i}_{season}", lit, sh, mid=mid, to_light=RD.OLD_TO_LIGHT, soft=0.15) for i, (lit, mid, sh) in enumerate(s["nml_clod"])]
    clay = P.toon(f"tg_nml_clay_{season}", "#94491c", "#5a2e16", mid="#7a3d18", to_light=RD.OLD_TO_LIGHT, soft=0.15)      # = trench.dress()'s clod tones (read-only copy)
    stone = P.toon(f"tg_nml_stone_{season}", "#c9bba4", "#7d6f5e", mid="#a29380", to_light=RD.OLD_TO_LIGHT, soft=0.15)      # = trench.dress()'s stone tones
    mats_k = {5: clay, 6: clay, 7: stone} if not s.get("nml_snow") else {5: mats[0], 6: mats[1], 7: mats[0]}      # winter: the thrown lumps lie under snow (orange clay clods on snow read as litter)
    rnd = random.Random(9)
    for i in range(8):
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); ph = rnd.random() * 6
        for v in bm.verts: v.co *= 1 + 0.28 * math.sin(1.3 * v.co.x * 3 + 0.9 * v.co.y * 3 + 0.7 * v.co.z * 3 + ph); v.co.z *= 0.75
        if i == 7:
            for v in bm.verts: v.co.z *= 0.8      # a stone: rounder, less squashed
        me = bpy.data.meshes.new(f"tg_nml_clod{i}"); bm.to_mesh(me); bm.free(); me.materials.append(mats_k.get(i) or mats[i % len(mats)])
        o = bpy.data.objects.new(f"tg_nml_clod{i}", me); c.objects.link(o); o.location.z = -300.0; o.visible_shadow = True
    X, Y = _near_pts(info, int(1800 * s["nml_clod_k"]), FEET, lambda a: (a["rim"] > 0.35) | ((a["crat"] < 0.05) & (a["grs"] < 0.3)) | ((a["crat"] > 0.1) & (a["crat"] < 0.85)), 21)      # + clods fallen back into the bowls
    rng = np.random.default_rng(4); n = len(X); r = rng.uniform(0.025, 0.09, n) * np.where(rng.random(n) < 0.15, 1.6, 1.0); K = rng.integers(0, 5, n)
    Xb, Yb = _wall_pts(info, s["nml_clod_k"], 23)      # the bowl walls: clods + stones sliding down
    nb = len(Xb); rb = rng.uniform(0.02, 0.075, nb); Kb = np.where(rng.random(nb) < 0.35, 7, rng.integers(0, 5, nb))
    Xt, Yt = _near_pts(info, 900, FEET, lambda a: a["tl"] > 0.15, 25, rmax=20.0)      # thrown clay lumps by the bay
    nt = len(Xt); rt = rng.uniform(0.04, 0.13, nt); Kt = np.where(rng.random(nt) < 0.75, rng.integers(5, 7, nt), rng.integers(0, 5, nt))
    X, Y, r, K = np.concatenate([X, Xb, Xt]), np.concatenate([Y, Yb, Yt]), np.concatenate([r, rb, rt]), np.concatenate([K, Kb, Kt]); n = len(X)
    V = np.column_stack([X, Y, z_at(X, Y) + r * 0.15])
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], [])
    me.attributes.new("kind", "INT", "POINT").data.foreach_set("value", K.astype(np.int32))
    me.attributes.new("rot", "FLOAT", "POINT").data.foreach_set("value", rng.uniform(0, 6.28, n).astype(np.float32))
    me.attributes.new("sv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.column_stack([r * 1.2, r, r]).astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o[TAG] = 1
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links; gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = c; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    io = N.new("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
    def nat(nm, typ):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = nm; return a.outputs["Attribute"]
    rz = N.new("ShaderNodeCombineXYZ"); L.new(nat("rot", "FLOAT"), rz.inputs["Z"]); er = N.new("FunctionNodeEulerToRotation"); L.new(rz.outputs[0], er.inputs[0])
    L.new(gi.outputs[0], io.inputs["Points"]); L.new(ci.outputs[0], io.inputs["Instance"]); L.new(nat("kind", "INT"), io.inputs["Instance Index"])
    L.new(er.outputs[0], io.inputs["Rotation"]); L.new(nat("sv", "FLOAT_VECTOR"), io.inputs["Scale"]); L.new(io.outputs[0], go.inputs[0])
    o.modifiers.new("clods", "NODES").node_group = ng
    return [o]


def wall_bits(info, season, name="tg_nml_roots", near=16.0, seed=41):
    """roots out of the topsoil band of the bowls near the lenses (one curve object) + a few splintered planks half
    buried in the walls (the stake's drawn timber)"""
    rnd = random.Random(seed); cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.006; cu.bevel_resolution = 1
    D = importlib.import_module("drawn"); BW = importlib.import_module("barbed_wire"); made = []
    wood = D.mat("barbed_wire_stake", BW.WOOD, tex="timberHD", metres=0.5, amt=0.3, along="Z", dirt=(BW.MUD, -0.5, -0.25, 0.8), ao=0.4)
    nb = 0
    for cx, cy, R_, D_, age, ph in info["craters"]:
        if R_ < 1.2 or min(math.hypot(cx - lx, cy - ly) for lx, ly in LENSES[:2]) > near: continue
        zw = next((w for c, w in info["water"] if c[0] == cx and c[1] == cy), -99.0)
        for k in range(rnd.randint(4, 8)):
            a = rnd.uniform(0, 6.283); u = rnd.uniform(0.8, 0.9); x, y = cx + R_ * u * math.cos(a), cy + R_ * u * math.sin(a); z = float(z_at(x, y)[0])
            if z < zw + 0.1: continue
            ln = rnd.uniform(0.08, 0.28); sp = cu.splines.new("POLY"); sp.points.add(5)
            dx, dy = -math.cos(a), -math.sin(a)
            for j in range(6):
                t = j / 5; p = (x + dx * ln * t + rnd.uniform(-0.01, 0.01), y + dy * ln * t + rnd.uniform(-0.01, 0.01), z - 0.01 - ln * 0.8 * t * t)
                sp.points[j].co = (*p, 1.0); sp.points[j].radius = 1.0 - 0.75 * t
        if nb < 6 and rnd.random() < 0.5:      # a splintered plank (a revetment / duckboard piece thrown in) half buried in the wall
            a = rnd.uniform(0, 6.283); u = rnd.uniform(0.72, 0.88); x, y = cx + R_ * u * math.cos(a), cy + R_ * u * math.sin(a); z = float(z_at(x, y)[0])
            if z > zw + 0.1:
                ln = rnd.uniform(0.6, 1.1); o = P.board(f"nml_wplank{nb}", (ln, 0.16, 0.03), (x, y, z + 0.05), wood, rot=(rnd.uniform(-0.2, 0.2), -rnd.uniform(0.5, 0.9), a + math.pi + rnd.uniform(-0.5, 0.5)))
                made += [o] + P.shell([o], "#2e2116", thick=0.003); nb += 1
    ro = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ro)
    ro.data.materials.append(P.toon(f"{name}_{season}", "#9a7048", "#6a4a2e", to_light=RD.OLD_TO_LIGHT, soft=0.1))      # = trench.dress()'s root tones
    for o in made + [ro]: o[TAG] = 1
    return made + [ro]


def views():
    """VIEWS with the low lens's height on the ground"""
    out = []
    for nm, cam, aim, lens in VIEWS:
        if cam[2] is None: cam = (cam[0], cam[1], float(z_at(cam[0], cam[1])[0]) + 1.1)
        out.append((nm, cam, aim, lens))
    return out


def demo(season="summer"):
    """for show_terrain.py (PIECE="nml"): the approved trench + the field on the relief + the far forest + ridges + the
    torn ground, water, the wire belt, stumps, rocks, planks, tufts, clods. The people stand on the stage (0, 0)."""
    global VIEWS
    import relief as RL, ridges as RG
    for mod in (FG, RD, GR, seasons): importlib.reload(mod)
    made, T = place_trench()
    g = FG.ground("tg_field", season=season, amp=AMP, flat=FLAT, relief=NML_RELIEF, **FIELD)
    made.append(g); made.append(RL.forest(g, near=175.0))
    made += RG.ridges(RG.DEMO_LAYERS, season, g=g)
    o, info = torn(g, season, T); made.append(o)
    made += water(info, season) + belt() + debris(season) + tufts(info, season) + clods(info, season) + wall_bits(info, season)
    VIEWS = views()
    return made

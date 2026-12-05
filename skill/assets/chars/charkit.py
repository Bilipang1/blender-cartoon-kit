"""STEP 4: THE CHARACTER KIT (resource pack). Layers drawn ON TOP of a cast.py person, before it is rigged, so they
move with the skeleton; cast.py, toon_bl.py and motions.py stay untouched (approved). Built on step 1's cause 3 (the
subject is not the clearest spot) and the user's "why don't ours stand out like theirs" (2026-12-04), with the
Czech-hedgehog ref (assets/study/REF_czech_hedgehog_tiles.jpg): white face against dark, one accent colour on the
hero, a lit rim, contact with the ground.
  rim      a thin light line just inside the outline on the SHADE side (head, hat, body): cuts the figure out of the
           place behind it. side=+1 = the right edge (library.blend is drawn lit from the upper left)
  contact  a soft dark pool on the ground under the feet (3D, under the card): he stands ON the ground
  puttees  wrapped bands up the shins (British 1916), boots muddy
  webbing  1908 pattern: shoulder straps, belt, two ammo pouch sets
  scarf    the HERO COLOUR (one per film, nobody else wears it): a band round the neck, a knot, a tail that swings
  face     blush, stubble, sweat (a drop on the brow)
    import charkit; c = charkit.get("gunner", dict(rim=1, contact=1, puttees=1, webbing=1, scarf="#b8402e", face=("blush",)))"""
import math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "chars")
CH = os.path.join(HERE, "..", "..", "characters")
if CH not in sys.path: sys.path.insert(0, CH)
import toon_bl as T
import cast as C

ROLES = {"khat": "hat", "khair": "head", "kbody": "upper", "kfront": "front", "kfacex": "face",
         "krimhead": "head", "krimhat": "hat", "krimbody": "upper", "kscarf": "front",      # a front detail: it slides and narrows with the turn, gone from behind
         "kweb": "upper", "kface": "face",
         "kputteeL": "shin.L", "kputteeR": "shin.R", "kmudL": "foot.L", "kmudR": "foot.R", "kdrop": "head",
         "kshoeL": "foot.L", "kshoeR": "foot.R"}
RIM = "#fff3d6"      # warm pale: the refs' lit edges are cream, never white
WEB = "#9a9468"      # 1908 webbing: pale khaki-green, lighter than the serge


def _loop(ob):
    """the outer outline of a flat part (its boundary edges in order), card coordinates (x, z)"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.edges.ensure_lookup_table()
    edges = [e for e in bm.edges if e.is_boundary]
    if not edges: bm.free(); return []
    nxt = {}
    for e in edges:
        a, b = e.verts; nxt.setdefault(a.index, []).append(b.index); nxt.setdefault(b.index, []).append(a.index)
    co = {v.index: (v.co.x + ob.location.x, v.co.z) for v in bm.verts}
    loops, seen = [], set()
    for s in nxt:
        if s in seen: continue
        loop, prev, cur = [s], None, s; seen.add(s)
        while True:
            nb = [n for n in nxt[cur] if n != prev and n not in seen]
            if not nb: break
            prev, cur = cur, nb[0]; loop.append(cur); seen.add(cur)
        loops.append(loop)
    bm.free()
    best = max(loops, key=lambda l: (max(co[i][0] for i in l) - min(co[i][0] for i in l)) * (max(co[i][1] for i in l) - min(co[i][1] for i in l)))
    return [co[i] for i in best]


def _rim(c, name, pts, side=1, w=0.032, inset=0.05, reach=0.25):      # inset 0.03 sat under the ink ring's thick side (toon_bl THICK -35 deg = lower right)
    """the rim: the arc of the outline facing (side, slightly up), drawn as a thin tapering stroke inside the ink"""
    if len(pts) < 8: return None
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    L = Vector((side * 0.92, 0.38)).normalized(); n = len(pts); keep = []
    for i, (x, z) in enumerate(pts):
        (xa, za), (xb, zb) = pts[i - 1], pts[(i + 1) % n]
        nx, nz = zb - za, xa - xb; ln = math.hypot(nx, nz) or 1.0; nx, nz = nx / ln, nz / ln
        if nx * (x - cx) + nz * (z - cz) < 0: nx, nz = -nx, -nz
        keep.append((nx * L.x + nz * L.y > reach, (x - nx * inset, z - nz * inset)))
    # the longest run of kept points (the loop may start in the middle of it)
    flags = [k for k, _ in keep]
    if all(flags) or not any(flags): return None
    start = next(i for i in range(n) if flags[i] and not flags[i - 1]); run = []
    for j in range(n):
        k, p = keep[(start + j) % n]
        if not k: break
        run.append(p)
    if len(run) < 4: return None
    return c.ink(name, T.stroke(run, 0.25 * w, 0.25 * w, w), RIM)


def _behind(ob, ref, d=0.0006):
    """put a new part just behind `ref` (toon_bl: more negative y = nearer the lens)"""
    ob.location.y = ref.location.y + d


def _infront(ob, ref, d=0.0006):
    ob.location.y = ref.location.y - d


def add(c, o, k):
    """draw the kit `k` onto the drawn (not yet rigged) person c of outfit o"""
    c.group = c.coll
    part = lambda tok: next((ob for ob in c.coll.all_objects if ob.type == "MESH" and ob.name.split(".")[1] == tok and len(ob.name.split(".")) == 2), None)
    head, body = part("head"), part("body")
    inkof = lambda ob: bpy.data.objects.get(ob.name + ".ink") or min((x for x in c.coll.all_objects if x.name.startswith(ob.name + ".")), key=lambda x: x.location.y, default=ob)
    a_px, torso, legs, tw = C.BUILD[o.get("build", "adult")]
    bot = C.CHIN - C.HH * torso; sole = bot - C.HH * legs; Ta = tw / 2 / 1.06
    bpts = _loop(body) if body else []
    W = (lambda z: C.span(bpts, z)) if bpts else (lambda z: (-Ta, Ta))
    if k.get("puttees"):      # bands wound up the shin from the boot to under the knee, slanting, darker at each turn
        col = k.get("puttee_col", C.shade(o["pants"], 0.82))
        for s in (-1, 1):
            hip, ank = (s * 0.15, bot + 0.12 * C.HH), (s * 0.22, sole + 0.04); kn = ((hip[0] + ank[0]) / 2, (hip[1] + ank[1]) / 2)
            sd = "L" if s < 0 else "R"; z0, z1 = ank[1] + 0.03, kn[1] - 0.06; n = 7
            for i in range(n):
                t0, t1 = i / n, (i + 0.8) / n; za, zb = z0 + (z1 - z0) * t0, z0 + (z1 - z0) * t1
                xa = ank[0] + (kn[0] - ank[0]) * t0; xb = ank[0] + (kn[0] - ank[0]) * t1; hw = 0.09
                ob = c.ink(f"kputtee{sd}{i}", [(xa - hw, za), (xa + hw, za + 0.03), (xb + hw, zb + 0.03), (xb - hw, zb)], col if i % 2 else C.shade(col, 0.9))
            ob2 = c.ink(f"kputtee{sd}top", T.stroke([(kn[0] - 0.09, z1 + 0.02), (kn[0] + 0.09, z1 + 0.05)], 0.02), C.shade(col, 0.6))
        if k.get("mud", True):
            for s in (-1, 1):
                sd = "L" if s < 0 else "R"; fx = s * 0.22 + s * 0.05
                c.ink(f"kmud{sd}", T.blob(0.11, 0.035, 2.0, 2.0, seed=4 + s, cx=fx, cz=sole + 0.03, noise=0.01, n=24), "#5a4430")
    if k.get("shoes"):        # (user 2026-12-04 "no side profile legs of the women") a real shoe on each foot bone: sole, toe, instep, a heel
        col = k.get("shoe_col", o.get("boots", "#3a2a20"))      # drawn pointing outward like the engine's foot: the foot's turn driver points it the way she faces, so side-on it reads in profile
        for s in (-1, 1):
            sd = "L" if s < 0 else "R"; ax = c.joints[f"leg{s}"][2][0] if f"leg{s}" in getattr(c, "joints", {}) else s * 0.22; z0 = sole
            shoe = [(ax - s * 0.05, z0 + 0.1), (ax + s * 0.04, z0 + 0.085), (ax + s * 0.12, z0 + 0.05), (ax + s * 0.18, z0 + 0.03), (ax + s * 0.19, z0 + 0.0),
                    (ax + s * 0.06, z0 + 0.0), (ax + s * 0.0, z0 + 0.035), (ax - s * 0.055, z0 + 0.035)]      # the heel lifts the back of the foot; the sole stands on the ground line
            C.patch(c, f"kshoe{sd}", shoe if s > 0 else shoe[::-1], col, 0.014)
            C.patch(c, f"kshoe{sd}heel", C.rect(min(ax - s * 0.055, ax - s * 0.015), z0, max(ax - s * 0.055, ax - s * 0.015), z0 + 0.04), C.shade(col, 0.7), 0.012)
            c.ink(f"kshoe{sd}hi", T.stroke([(ax + s * 0.04, z0 + 0.07), (ax + s * 0.13, z0 + 0.04)], 0.008), C.mixh(col, "#ffffff", 0.35))
    if k.get("webbing"):      # straps from the shoulders to the belt, the belt, pouches either side of the buckle
        zb = bot + 0.2 * C.HH; (a0, a1) = W(zb)
        for s in (-1, 1):
            c.ink(f"kweb{s}", T.stroke([(s * 0.42 * Ta, C.CHIN - 0.04), (s * 0.5 * Ta, zb)], 0.05), WEB)
            c.ink(f"kweb{s}e", T.stroke([(s * 0.42 * Ta - 0.02, C.CHIN - 0.05), (s * 0.5 * Ta - 0.02, zb)], 0.008), C.shade(WEB, 0.7))
        c.ink("kwebbelt", [(a0 + 0.015, zb - 0.04), (a1 - 0.015, zb - 0.04), (a1 - 0.015, zb + 0.04), (a0 + 0.015, zb + 0.04)], WEB)
        c.ink("kwebbelt2", T.stroke([(a0 + 0.03, zb + 0.026), (a1 - 0.03, zb + 0.026)], 0.008), C.shade(WEB, 1.18))
        for s in (-1, 1):
            for j in range(2):
                x = s * (0.22 + j * 0.2) * Ta; C.patch(c, f"kwebpouch{s}{j}", C.rect(x - 0.07, zb - 0.1, x + 0.07, zb + 0.07), C.shade(WEB, 0.92), 0.01)
                c.ink(f"kwebflap{s}{j}", T.stroke([(x - 0.06, zb + 0.02), (x + 0.06, zb + 0.02)], 0.008), C.shade(WEB, 0.65))
        C.patch(c, "kwebbuckle", C.rect(-0.04, zb - 0.04, 0.04, zb + 0.04), "#b8b090", 0.01)
    if k.get("rim") and bpts:
        r = _rim(c, "krimbody", bpts, k.get("side", 1))
        if r: _behind(r, inkof(body), 0.0003)      # in front of the body's drawn shade, just behind its ink line
    if k.get("scarf"):        # the hero colour: a band at the neck, a knot on his left, a tail that hangs (and swings)
        col = k["scarf"]; z = C.CHIN - 0.02
        band = [(-0.36 * Ta, z + 0.05), (0.0, z + 0.075), (0.36 * Ta, z + 0.05), (0.38 * Ta, z - 0.07), (0.0, z - 0.04), (-0.38 * Ta, z - 0.07)]
        b1 = C.patch(c, "kscarf", band, col, 0.014); kx = 0.22 * Ta
        knot = C.patch(c, "kscarfknot", T.ellipse(0.05, 0.045, 16, kx, z - 0.05), C.shade(col, 0.85), 0.012)
        tail = [(kx - 0.04, z - 0.06), (kx + 0.05, z - 0.07), (kx + 0.09, z - 0.34), (kx + 0.03, z - 0.37), (kx - 0.01, z - 0.3)]
        t1 = C.patch(c, "kscarftail", tail, C.shade(col, 0.92), 0.012)
        fold = c.ink("kscarffold", T.stroke([(kx + 0.0, z - 0.1), (kx + 0.05, z - 0.3)], 0.009), C.shade(col, 0.7))
        for ob in [x for x in c.coll.all_objects if (x.name.split(".") + [""])[1].startswith("kscarf")]: _behind(ob, head, 0.0004 + 0.00005 * len(ob.name))
        tl = [x for x in c.coll.all_objects if (x.name.split(".") + [""])[1] in ("kscarftail", "kscarffold")]
        for ob in tl:      # the tail swings about the knot (a driver on the frame: alive while he stands)
            for v in ob.data.vertices: v.co.x -= kx; v.co.z -= (z - 0.06)
            ob.location.x += kx; ob.location.z += z - 0.06
            d = ob.driver_add("rotation_euler", 1).driver; d.expression = "0.09 * sin(frame / 7.0) + 0.03 * sin(frame / 2.9)"
    if k.get("rim") and head:
        r = _rim(c, "krimhead", c.head_pts if getattr(c, "head_pts", None) else _loop(head), k.get("side", 1), w=0.034)
        if r: _behind(r, inkof(head), 0.0003)
    face = k.get("face", ())
    mx, my = T.FX + 0.01, -0.185 + T.FZ
    if "blush" in face:
        sk = o.get("skin", "#f9eee0")
        for s in (-1, 1):
            ob = c.ink(f"kfaceblush{s}", T.ellipse(0.055, 0.03, 20, T.FX + s * 0.2, T.EZ - 0.12 + T.FZ), C.mixh(sk, "#f08a80", 0.45)); _infront(ob, head, 0.0002)
    if "stubble" in face:
        rs = __import__("random").Random(5); vs, fs = [], []
        for i in range(70):
            ang = rs.uniform(math.radians(200), math.radians(340)); rr = rs.uniform(0.2, 0.36)
            x, zz = T.FX + rr * math.cos(ang) * 1.15, -0.06 + rr * math.sin(ang) * 0.95 + T.FZ
            if abs(x - mx) < 0.05 and zz > my - 0.02: continue      # not over the mouth
            b = len(vs); r_ = 0.006; vs += [(x - r_, zz - r_), (x + r_, zz - r_), (x + r_, zz + r_), (x - r_, zz + r_)]; fs.append([b, b + 1, b + 2, b + 3])
        ob = c._obj("kfacestubble", vs, fs, T.flat_mat(C.mixh(o.get("skin", "#f9eee0"), "#4a4a5a", 0.45))); _infront(ob, head, 0.0002)
    if "sweat" in face:
        n0 = set(c.coll.all_objects); T._drop(c, T.FX + 0.27, 0.16 + T.FZ, 0.9)
        for ob in set(c.coll.all_objects) - n0: ob.name = ob.name.replace(".drop", ".kdrop")
    if k.get("uni"): uniform(c, o, k["uni"], head, Ta, bot, W)
    extras(c, o, k, head, body, bpts, Ta, bot)
    if k.get("rim"):      # the hat's rim last: it sits on the hat
        hats = [ob for ob in c.coll.all_objects if ob.type == "MESH" and ob.name.split(".")[1].startswith(("cap", "brim", "hat", "helmet", "brodie", "crown"))
                and "ink" not in ob.name and len(ob.name.split(".")) == 2]
        if hats:
            big = max(hats, key=lambda ob: (lambda xs, zs: (max(xs) - min(xs)) * (max(zs) - min(zs)))([v.co.x for v in ob.data.vertices], [v.co.z for v in ob.data.vertices]))
            r = _rim(c, "krimhat", _loop(big), k.get("side", 1), w=0.026, inset=0.035)
            if r: _infront(r, min(hats, key=lambda ob: ob.location.y))
    return c


# ---------------------------------------------------------------- UNIFORM CONSTRUCTION (step 4b round 5) ----------------------------------------------------------------
# User 2026-12-04: "I didn't like our uniforms, they look too basic". A uniform reads as a uniform by its MADE parts: a
# collar with badges, shoulder straps with titles, pocket flaps with buttons and a box pleat, the placket and side seams,
# creases where cloth bends, wear low down. Parts that sit round the body use the engine's own longitude rule (ob["lon"],
# ob["r"]: cast.get() drives them to slide and narrow with the turn, like the pockets); collar parts sit behind the head.
def _at_lon(c, Ta, lon, draw, r=None):
    """r = the body's half width where the part sits (default 0.9 Ta, the engine's pocket radius). Up at the shoulders
    the egg is far narrower: a collar / strap on 0.9 Ta stuck out past the shoulder at 45-90 deg (round 5 test)."""
    r = r or 0.9 * Ta
    before = set(c.coll.all_objects); draw(); new = [ob for ob in c.coll.all_objects if ob not in before]
    C.recentre(new, r * math.sin(lon))
    for ob in new: ob["lon"], ob["r"] = lon, r
    return new


def uniform(c, o, u, head, Ta, bot, W):
    jk = o.get("vest") or o["jacket"]; dk = C.shade(jk, 0.62); fl = C.shade(jk, 0.9); br = u.get("brass", "#c9a84a"); HH = C.HH; CH = C.CHIN
    if u.get("flaps", 1) and o.get("pockets"):          # filled pocket flaps (pointed), a button, a box pleat down the pocket
        for s in (-1, 1):
            for lon, z0, h in ((0.55, 0.24, 0.2), (0.62, 0.7, 0.26)):
                x, zt, hw = s * 0.9 * Ta * math.sin(lon), CH - z0 * HH, 0.2 * Ta
                def flap(x=x, zt=zt, hw=hw, h=h, s=s, lon=lon):
                    tag = f"{s}{int(lon * 100)}"
                    C.patch(c, f"kbodyflap{tag}", [(x - hw, zt), (x + hw, zt), (x + hw, zt - 0.3 * h * HH), (x, zt - 0.44 * h * HH), (x - hw, zt - 0.3 * h * HH)], fl, 0.011)
                    c.ink(f"kbodypleat{tag}", T.stroke([(x, zt - 0.44 * h * HH), (x, zt - h * HH + 0.01)], 0.009), dk)
                    c.ink(f"kbodyflapb{tag}", T.ellipse(0.026, 0.026, 12, x, zt - 0.31 * h * HH), C.shade(br, 0.55))
                    c.ink(f"kbodyflapbc{tag}", T.ellipse(0.018, 0.018, 12, x, zt - 0.31 * h * HH), br)
                _at_lon(c, Ta, s * lon, flap)
    if u.get("placket", 1):                              # the front opening seam beside the buttons
        _at_lon(c, Ta, 0.0, lambda: c.ink("kbodyplacket", T.stroke([(0.05, CH - 0.1), (0.05, bot + 0.1)], 0.008), dk))
    if u.get("seams", 1):                                # side seams, curving with the body
        for s in (-1, 1):
            xs = s * 0.9 * Ta * math.sin(1.0)
            _at_lon(c, Ta, s * 1.0, lambda xs=xs, s=s: c.ink(f"kbodyseam{s}", T.stroke(T.bend((xs, CH - 0.22), (xs + s * 0.03, (CH + bot) / 2), (xs - s * 0.01, bot + 0.06), 10), 0.008), C.shade(jk, 0.72)))
    if u.get("creases", 1):                              # cloth bends: under the arms, at the waist
        for s in (-1, 1):
            a0, a1 = W(bot + 0.32); xe = (a1 if s > 0 else a0) * 0.86
            for j, dz in enumerate((0.0, 0.07)):
                c.ink(f"kbodycrease{s}{j}", T.stroke(T.bend((xe, bot + 0.3 + dz), (xe - s * 0.07, bot + 0.33 + dz), (xe - s * 0.13, bot + 0.31 + dz), 6), 0.008, 0.002, 0.002), C.shade(jk, 0.74))
            a0, a1 = W(CH - 0.2); xa = (a1 if s > 0 else a0) * 0.88
            c.ink(f"kbodycreasearm{s}", T.stroke(T.bend((xa, CH - 0.16), (xa - s * 0.06, CH - 0.24), (xa - s * 0.05, CH - 0.32), 6), 0.008, 0.002, 0.002), C.shade(jk, 0.74))
    if u.get("wear", 1):                                 # mud and wear low on the skirts of the tunic
        rs = __import__("random").Random(len(o["jacket"]) + 7)
        for i in range(5):
            z = bot + rs.uniform(0.04, 0.16); a0, a1 = W(z); xw = rs.uniform(a0 * 0.75, a1 * 0.75)
            c.ink(f"kbodywear{i}", T.blob(rs.uniform(0.04, 0.08), rs.uniform(0.015, 0.03), 2.0, 2.0, seed=20 + i, cx=xw, cz=z, noise=0.008, n=18), C.mixh(jk, "#4a3a28", 0.38))
    hw = lambda z: (lambda a0, a1: 0.92 * (a1 - a0) / 2)(*W(z))      # the body's half width at a height
    if u.get("collar", 1):                               # (user: "the collar still looks off") a collar HUGS THE NECK: a band along the head's lower outline
        hp = getattr(c, "head_pts", None) or _loop(head); cz = sum(p[1] for p in hp) / len(hp)
        arc = sorted([p for p in hp if p[1] < cz - 0.34 and abs(p[0]) < 0.3], key=lambda p: p[0])      # only the chin's curve: up the head's sides it read as a hood (r5 test 2)
        cc = C.shade(jk, 0.96)
        if len(arc) > 4:
            band = [(px, pz + 0.01) for px, pz in arc] + [(px * 1.04, pz - 0.07) for px, pz in arc[::-1]]
            ob = C.patch(c, "kbodycollar", band, cc, 0.012); _behind(ob, head, 0.0006)      # its top edge hides behind the head: only the band under the chin shows
            ob = c.ink("kbodycollarline", T.stroke([(px * 1.05, pz - 0.035) for px, pz in arc[2:-2]], 0.007), C.shade(jk, 0.7)); _behind(ob, head, 0.0005)      # the fold of a stand-and-fall collar
        zc = min(p[1] for p in hp)
        for s in (-1, 1):                                # the two collar points meeting under the chin (front: they turn away with the chest)
            ob = C.patch(c, f"kfrontcollarpt{s}", [(s * 0.005, zc + 0.01), (s * 0.15, zc - 0.005), (s * 0.03, zc - 0.11)], cc, 0.011)
            if u.get("badges") and not o.get("tabs"):
                c.ink(f"kfrontcollarb{s}", T.blob(0.026, 0.022, 2.0, 2.0, seed=4, cx=s * 0.085, cz=zc - 0.035, noise=0.003, n=14), u["badges"])
            if u.get("lace"): c.ink(f"kfrontcollarl{s}", T.stroke([(s * 0.01, zc + 0.003), (s * 0.15, zc - 0.009)], 0.016), u["lace"])
    if u.get("straps", 1):                               # shoulder straps: a strip from the collar to the shoulder, a button, a brass title
        rs_ = hw(CH - 0.08); ls = math.asin(min(0.95, 0.47 * Ta / rs_))
        for s in (-1, 1):
            def strap(s=s):
                C.patch(c, f"kbodystrap{s}", T.stroke([(s * 0.3 * Ta, CH - 0.03), (s * 0.64 * Ta, CH - 0.1)], 0.07), C.shade(jk, 0.97), 0.011)
                c.ink(f"kbodystrapb{s}", T.ellipse(0.02, 0.02, 10, s * 0.36 * Ta, CH - 0.042), br)
                if u.get("titles", 1): c.ink(f"kbodystrapt{s}", T.stroke(T.bend((s * 0.5 * Ta, CH - 0.07), (s * 0.56 * Ta, CH - 0.09), (s * 0.61 * Ta, CH - 0.09), 6), 0.016), br)
            for ob in _at_lon(c, Ta, s * ls, strap, rs_): _behind(ob, head, 0.0005)
    if u.get("wings"):                                   # a pilot's wings over the left breast pocket
        x = 0.9 * Ta * math.sin(0.55); z = CH - 0.17 * HH
        def wings():
            for s_ in (-1, 1): C.patch(c, f"kbodywing{s_}", [(x, z), (x + s_ * 0.16, z + 0.035), (x + s_ * 0.13, z - 0.005), (x + s_ * 0.05, z - 0.03)], u["wings"], 0.008)
            c.ink("kbodywingc", T.ellipse(0.026, 0.03, 12, x, z - 0.005), C.shade(u["wings"], 0.7))
        _at_lon(c, Ta, 0.55, wings)


def contact(c, k=0.42, rx=0.48, ry=0.2):
    """a soft dark pool on the ground under the feet, a child of the card's root (outside the card's collection: no bone)"""
    me = bpy.data.meshes.new(c.name + "_contact"); n = 32
    me.from_pydata([(0, 0, 0)] + [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n), 0) for i in range(n)], [], [(0, i, i % n + 1) for i in range(1, n + 1)])
    ca = me.color_attributes.new("a", "FLOAT_COLOR", "POINT"); ca.data[0].color = (1, 1, 1, 1)
    for i in range(1, n + 1): ca.data[i].color = (0, 0, 0, 1)
    m = bpy.data.materials.get("kit_contact")
    if m is None:
        m = bpy.data.materials.new("kit_contact"); m.surface_render_method = "BLENDED"; N, L = m.node_tree.nodes, m.node_tree.links
        for x in list(N): N.remove(x)
        at = N.new("ShaderNodeVertexColor"); at.layer_name = "a"; sep = N.new("ShaderNodeSeparateColor"); L.new(at.outputs["Color"], sep.inputs[0])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6; L.new(sep.outputs[0], pw.inputs[0])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k; L.new(pw.outputs[0], mu.inputs[0])
        tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.02, 0.015, 0.02, 1)
        mx = N.new("ShaderNodeMixShader"); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], N.new("ShaderNodeOutputMaterial").inputs["Surface"])
    me.materials.append(m)
    ob = bpy.data.objects.new(c.name + "_contact", me); bpy.context.scene.collection.objects.link(ob); ob.parent = c.root
    ob.location = (0.0, 0.0, c.root.get("sole", -2.0) + 0.01); ob.visible_shadow = False
    return ob


def legs_behind_skirt(c, k=0.27):
    """(user 2026-12-04, 4b sheet: "the leg needs to stay behind the skirt") the engine brings the near leg toward the lens
    by DEPTH * hip x * sin(turn) (0.225 at 90 deg), past the skirt, so side-on its thigh was drawn over the dress. On a
    person with a skirt (dress or coat) the legs, feet and leg kit go BACK by k * |sin(turn)|: side-on both legs stay
    behind the skirt and the body, their own order kept; at 0 / 180 nothing moves. (Tried first: the skirt forward = its
    straight top edge cut across the body like a box.)"""
    # EVERYONE since 2026-12-04 (user: "360 means 360 in 30fps or 60fps", "do the same for other characters"): on a
    # trousered person the near leg's thigh came over the jacket near the front and back views and dropped behind it
    # in ONE frame (land girl 167 -> 168 deg, 1.8 x its neighbours). Legs always behind the body = no crossing. k covers
    # this person's own hips (the engine's DEPTH * hip x), so wide builds stay behind too.
    arm = getattr(c, "arm", None)
    if arm is None: return 0
    import motions as M_
    k = max(k, M_.DEPTH * max(abs(c.joints[j][0][0]) for j in ("leg-1", "leg1")) + 0.05)      # the hip x the engine moves the leg by (motions.rig)
    n = 0
    for ob in c.coll.all_objects:      # leg lines hang on the root, feet / shoes on foot bones: both have y = depth
        if ob.type != "MESH" or not (ob.name.split(".") + [""])[1].startswith(("leg", "kshoe", "kputtee", "kmud")): continue
        y0 = ob.location.y; d = ob.driver_add("location", 1).driver; v = d.variables.new(); v.name, v.type = "a", "SINGLE_PROP"
        v.targets[0].id, v.targets[0].data_path = arm, '["turn"]'; d.expression = f"{y0:.5f} + {k} * abs(sin(radians(a)))"; n += 1
    return n


def get(name, k, base=None, outfits=None, tag=None):
    """a person of outfit `base` (default name) drawn fresh with kit k, rigged like cast.get (new name = never the
    library's drawing). outfits = a film's people.py (read only) for outfits not in cast.OUTFITS."""
    if outfits and (base or name) not in C.OUTFITS: exec(open(outfits, encoding="utf-8").read(), {"OUTFITS": C.OUTFITS})
    nm = tag or name
    C.OUTFITS[nm] = dict(C.OUTFITS[base or name])
    orig = C.person; keep = dict(C.ROLES)
    C.person = lambda n_, o_, seed=3: add(orig(n_, o_, seed), o_, k)
    C.ROLES.update(ROLES)
    try: c = C.get(nm)
    finally: C.person = orig; C.ROLES.clear(); C.ROLES.update(keep)
    legs_behind_skirt(c)
    if k.get("soft", False): soft_body(c)      # OFF by default: the body is the ANIM KIT's job (skill/ANIM_KIT.md, characters/soft.py), this was a duplicate
    if k.get("contact"): contact(c)
    return c


# ---------------------------------------------------------------- the soft body (step 4, user 2026-12-04) ----------------------------------------------------------------
# "BODY AND LEGS ACT AS ONE": the body egg hung rigid on the bone `upper`, which every lean / rock / tilt turns about the
# hip point (motions.py), so the egg's bottom swung into the legs and nothing folded. Here, AFTER rig() (motions.py and
# its actions untouched), the egg and everything on it are skinned between `upper` (top) and two new deform bones that
# ride the hips: `kbelly` (the lower body: it squashes when the hips drop, stretches when they lift) and `kfrontlow`
# (the chest details low on the body: they keep `front`'s turn drivers). Rigging skill rules: a smooth blend across the
# fold band (a hard 1/0 cut creases), small props rigid on ONE weight read at their centre (buttons, pockets, buckles
# never stretch), deform bones apart from what the motions key.
def _smooth(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


def soft_body(c, band=(-0.06, 0.5), squash=0.35, hipswing=0.18):
    """band = the fold zone from the hip point (head widths): below band[0] the body is all hips, above band[1] all
    upper. squash = how much the lower body flattens per head width the hips drop (and stretches when they lift)."""
    arm = c.arm; hz = arm.data.bones["upper"].head_local.z
    vl = bpy.context.view_layer; act = vl.objects.active; vl.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT"); E = arm.data.edit_bones
    for nm, par in (("kbelly", "hips"), ("kfrontlow", "kbelly")):
        if nm in E: continue
        src = E["upper"] if nm == "kbelly" else E["front"]
        eb = E.new(nm); eb.head, eb.tail, eb.roll = src.head.copy(), src.tail.copy(), src.roll; eb.parent = E[par]
    bpy.ops.object.mode_set(mode="OBJECT"); vl.objects.active = act
    pb = arm.pose.bones["kbelly"]; pb.rotation_mode = "XYZ"; arm.pose.bones["kfrontlow"].rotation_mode = "XYZ"
    for i, expr in ((2, f"1 - max(-0.1, min(0.14, -hz * {squash}))"), (0, f"1 + 0.5 * max(-0.1, min(0.14, -hz * {squash}))")):
        d = pb.driver_add("scale", i).driver; v = d.variables.new(); v.name, v.type = "hz", "TRANSFORMS"
        t = v.targets[0]; t.id, t.bone_target, t.transform_type, t.transform_space = arm, "hips", "LOC_Z", "LOCAL_SPACE"; d.expression = expr
    fr = arm.pose.bones["front"]; fl = arm.pose.bones["kfrontlow"]      # the low chest details turn like the high ones
    for fc in (arm.animation_data.drivers if arm.animation_data else []):
        if fc.data_path.startswith('pose.bones["front"]'):
            path = fc.data_path.split(".")[-1]; d = fl.driver_add(path, fc.array_index).driver
            for v0 in fc.driver.variables:
                v = d.variables.new(); v.name, v.type = v0.name, v0.type; v.targets[0].id = v0.targets[0].id; v.targets[0].data_path = v0.targets[0].data_path
            d.expression = fc.driver.expression
    inv = arm.matrix_world.inverted(); moved = 0
    for o in [o for o in c.coll.all_objects if o.type == "MESH" and o.parent == arm and o.parent_type == "BONE" and o.parent_bone in ("upper", "front")]:
        top = o.parent_bone; low = "kbelly" if top == "upper" else "kfrontlow"
        mw = o.matrix_world.copy(); o.parent_type = "OBJECT"; o.parent_bone = ""; o.matrix_world = mw
        tok = (o.name.split(".") + [""])[1]
        soft = tok in ("body", "krimbody", "kweb-1", "kweb1", "kweb-1e", "kweb1e")      # the egg, its line and the long straps bend; everything else stays rigid
        g_up = o.vertex_groups.get(top) or o.vertex_groups.new(name=top); g_lo = o.vertex_groups.get(low) or o.vertex_groups.new(name=low)
        L = [inv @ o.matrix_world @ v.co for v in o.data.vertices]
        cz = sum(p.z for p in L) / max(len(L), 1); cx = sum(p.x for p in L) / max(len(L), 1)
        for v, p in zip(o.data.vertices, L):
            w = _smooth(((p.z if soft else cz) - hz - band[0]) / (band[1] - band[0]))
            g_up.add([v.index], w, "REPLACE"); g_lo.add([v.index], 1 - w, "REPLACE")
            if soft and hipswing and tok == "body":      # the hips swing with the thighs: the lowest band of the egg follows its own side's thigh a little
                s = "L" if p.x < 0 else "R"; g = o.vertex_groups.get("thigh." + s) or o.vertex_groups.new(name="thigh." + s)
                ws = hipswing * (1 - _smooth((p.z - hz + 0.25) / 0.25)) * min(1.0, abs(p.x) / 0.3)
                if ws > 0.01:
                    g.add([v.index], ws, "REPLACE"); g_lo.add([v.index], (1 - w) * (1 - ws), "REPLACE")
        md = o.modifiers.get("soft") or o.modifiers.new("soft", "ARMATURE"); md.object = arm
        moved += 1
    c.soft = True; print("NOTE kit.soft_body", c.name, "parts", moved); return moved


# ---------------------------------------------------------------- the 20-character extras (step 4b, user 2026-12-04) ----------------------------------------------------------------
# Pieces the cast library lacks, drawn as kit layers in the house style (flat colour + ink): khat* ride the hat bone,
# khair* the head (behind or beside it), kfacex* the face (they slide with a turn), kbody* the upper body, kfront* the
# chest (gone from behind). k["x"] = a dict of these keys:
#   lashes        three short ink strokes off each eye's outer corner (women)
#   bun=col       a bun of hair on the crown, behind the head
#   braids=col    two braids hanging beside the jaw to the shoulders
#   nurse=col     a nurse's veil cap: a white band on the brow, the veil falling behind to the shoulders (+ red cross)
#   headscarf=col a scarf over the hair, knotted on top (munitions girls)
#   beret=col     a soft beret tipped to one side
#   turban=col    a wrapped turban, folds across it (Indian Army)
#   beard=col     a full beard round the jaw (behind the mouth)
#   crest=col     a ridge along the top of a helmet (the French Adrian)
#   apron=col     a bib apron on the front (+ cross=col: a red cross on the bib)
#   shawl=col     a knitted shawl over the shoulders
#   headset=col   a telephone operator's headset band + ear piece + mouth horn
#   pearls        a string of pearls under the chin
#   freckles      dots across the nose and cheeks
def extras(c, o, k, head, body, bpts, Ta, bot):
    x = k.get("x") or {}
    if not x: return
    hp = getattr(c, "head_pts", None) or _loop(head); a = max(p[0] for p in hp); top = max(p[1] for p in hp); fx, ez = T.FX, T.EZ + T.FZ
    sk = o.get("skin", "#f9eee0")
    def put(ob, ref, behind=False, d=0.0004):
        if ob is None: return
        (_behind if behind else _infront)(ob, ref, d)
    if x.get("bun"):
        col = x["bun"]; ob = C.patch(c, "khairbun", T.blob(0.2, 0.17, 2.2, 2.2, seed=3, cx=0.05, cz=top + 0.06, noise=0.006, n=40), col, 0.018); put(ob, head, True)
        c.ink("khairbunl", T.stroke(T.bend((-0.08, top + 0.05), (0.05, top + 0.13), (0.16, top + 0.06), 8), 0.012), C.shade(col, 0.6))
    if x.get("braids"):
        col = x["braids"]
        for s in (-1, 1):
            xs = s * (a - 0.02); pts = [(xs, -0.05), (xs + s * 0.05, -0.35), (xs + s * 0.06, -0.62)]
            ob = c.ink(f"khairbraid{s}", T.stroke(T.bend(*pts, 10), 0.09, 0.07, 0.1), col); put(ob, head, True)
            for i in range(5):
                zz = -0.1 - i * 0.11; c.ink(f"khairbraidl{s}{i}", T.stroke([(xs + s * 0.01 * i - 0.04, zz), (xs + s * 0.01 * i + 0.04, zz - 0.05)], 0.012), C.shade(col, 0.55))
            c.ink(f"khairbraidtie{s}", T.ellipse(0.04, 0.025, 12, xs + s * 0.06, -0.64), x.get("tie", "#c8322a"))
    if x.get("beard"):
        col = x["beard"]; my = -0.185 + T.FZ
        jaw = [p for p in hp if p[1] < -0.02]; jaw.sort(key=lambda p: p[0])
        outer = [(px * 0.62, pz * 1.02 - 0.02) for px, pz in jaw]      # 0.62 of the jaw (0.8 still stuck out at 90): it slides with the face in a turn and must stay on the head (1.03 stuck out at 45-90 deg)
        inner = [(fx + 0.15 * math.cos(t), my + 0.06 + 0.12 * math.sin(t)) for t in [math.pi + math.pi * i / 16 for i in range(17)]]
        ob = C.patch(c, "kfacexbeard", outer[::-1] + inner, col, 0.014); put(ob, head, False, 0.0003)
    if x.get("freckles"):
        rs = __import__("random").Random(9); vs, fs = [], []
        for i in range(22):
            px, pz = fx + rs.uniform(-0.25, 0.25), ez - 0.11 + rs.uniform(-0.05, 0.05)
            if abs(px - fx) < 0.04: continue
            b0 = len(vs); r_ = 0.008; vs += [(px - r_, pz - r_), (px + r_, pz - r_), (px + r_, pz + r_), (px - r_, pz + r_)]; fs.append([b0, b0 + 1, b0 + 2, b0 + 3])
        ob = c._obj("kfacexfreckles", vs, fs, T.flat_mat(C.mixh(sk, "#a0603a", 0.55))); put(ob, head, False, 0.0002)
    if x.get("lashes"):
        for s in (-1, 1):
            ex = fx + s * T.EX
            for j, ang in enumerate((25, 45, 65)):
                t = math.radians(ang); x0, z0 = ex + s * 0.055 * math.cos(t * 0.3), ez + 0.02 + 0.03 * j / 2
                c.ink(f"kfacexlash{s}{j}", T.stroke([(x0, z0), (x0 + s * 0.05 * math.cos(t), z0 + 0.05 * math.sin(t))], 0.014, 0.004), T.INK)
    if x.get("pearls"):
        for i in range(13):
            t = math.pi * (1.15 + 0.7 * i / 12); px, pz = 0.3 * Ta * math.cos(t) / 0.75, C.CHIN - 0.05 + 0.09 * math.sin(t)
            c.ink(f"kfrontpearl{i}", T.ellipse(0.024, 0.024, 10, px, pz), "#f4f0e6")
    if x.get("apron"):
        col = x["apron"]; zt, zb_ = C.CHIN - 0.12, bot - 0.15; (l0, l1) = C.span(bpts, zb_ + 0.05) if bpts else (-Ta, Ta)
        C.patch(c, "kfrontapron", [(-0.32 * Ta, zt), (0.32 * Ta, zt), (0.34 * Ta, C.CHIN - 0.6), (0.85 * l1, zb_), (0.85 * l0, zb_), (-0.34 * Ta, C.CHIN - 0.6)], col, 0.014)
        if x.get("cross"):
            zc = zt - 0.17; w, h = 0.11, 0.035
            c.ink("kfrontcross", C.rect(-w, zc - h, w, zc + h), x["cross"]); c.ink("kfrontcross2", C.rect(-h, zc - w, h, zc + w), x["cross"])
    if x.get("shawl"):
        col = x["shawl"]; z = C.CHIN - 0.02
        ob = C.patch(c, "kbodyshawl", [(-0.95 * Ta, z - 0.35), (-0.5 * Ta, z + 0.06), (0.0, z + 0.09), (0.5 * Ta, z + 0.06), (0.95 * Ta, z - 0.35), (0.25 * Ta, z - 0.55), (0.0, z - 0.62), (-0.25 * Ta, z - 0.55)], col, 0.016)
        put(ob, head, True, 0.0003)
        for i in range(5): c.ink(f"kbodyshawlk{i}", T.stroke([(-0.7 * Ta + 0.35 * Ta * i, z - 0.18), (-0.55 * Ta + 0.3 * Ta * i, z - 0.36)], 0.01), C.shade(col, 0.7))
    if x.get("headset"):
        col = x["headset"]
        c.ink("khatheadset", T.stroke([(a * math.cos(t), 0.02 + (top - 0.02) * math.sin(t) * 1.02) for t in [math.pi * i / 20 for i in range(21)]], 0.035), col)
        c.ink("khatheadear", T.ellipse(0.075, 0.09, 20, a + 0.02, -0.02), C.shade(col, 0.8))
        c.ink("kfacexhorn", T.stroke([(a - 0.05, -0.08), (fx + 0.16, -0.24 + T.FZ)], 0.016), col); c.ink("kfacexhorn2", T.ellipse(0.04, 0.03, 12, fx + 0.14, -0.25 + T.FZ), C.shade(col, 0.7))
    if x.get("turban"):
        col = x["turban"]; zb_ = top * 0.2
        dome = [(-0.56, zb_), (-0.6, zb_ + 0.18), (-0.5, top + 0.08), (-0.2, top + 0.24), (0.15, top + 0.26), (0.45, top + 0.14), (0.6, zb_ + 0.2), (0.56, zb_)]
        C.patch(c, "khatturban", T.bend(dome[0], dome[1], dome[2], 6) + T.bend(dome[2], dome[4], dome[6], 10)[1:] + [dome[7]], col, 0.02)
        for i in range(4): c.ink(f"khatturbanf{i}", T.stroke(T.bend((-0.55 + 0.05 * i, zb_ + 0.05 + 0.07 * i), (0.0, zb_ + 0.18 + 0.09 * i), (0.55 - 0.05 * i, zb_ + 0.07 + 0.08 * i), 10), 0.014), C.shade(col, 0.7))
        c.ink("khatturbantail", T.stroke([(0.42, top + 0.1), (0.52, top + 0.2)], 0.05), C.shade(col, 0.88))
    if x.get("beret"):
        col = x["beret"]; zb_ = top - 0.12
        C.patch(c, "khatberet", T.blob(0.5, 0.15, 2.0, 1.6, egg=-0.1, rot=math.radians(-10), seed=5, cx=0.12, cz=zb_ + 0.1, n=48), col, 0.018)
        c.ink("khatberetstalk", T.stroke([(0.12, zb_ + 0.24), (0.15, zb_ + 0.3)], 0.025), C.shade(col, 0.7))
    if x.get("headscarf"):
        col = x["headscarf"]
        cap = [(px * 1.06, pz * 1.06) for px, pz in hp if pz > 0.05]; cap.sort(key=lambda p: p[0])
        C.patch(c, "khatscarf", cap + [(0.5, 0.05), (-0.5, 0.05)], col, 0.016)
        c.ink("khatscarfknot", T.ellipse(0.09, 0.06, 16, 0.0, top + 0.06), C.shade(col, 0.8))
        for s in (-1, 1): c.ink(f"khatscarfend{s}", T.stroke([(0.0, top + 0.06), (s * 0.12, top + 0.16)], 0.05), C.shade(col, 0.9))
        if x.get("dots"):
            for i in range(9): c.ink(f"khatscarfdot{i}", T.ellipse(0.022, 0.022, 10, -0.38 + 0.095 * i, 0.12 + 0.18 * abs(math.sin(i))), x["dots"])
    if x.get("nurse"):
        col = x["nurse"]; zb_ = top * 0.45
        veil = T.bend((-a * 1.02, zb_), (-a * 1.15, -0.15), (-0.42, -0.52), 10) + T.bend((-0.42, -0.52), (0.0, -0.6), (0.42, -0.52), 8)[1:] + T.bend((0.42, -0.52), (a * 1.15, -0.15), (a * 1.02, zb_), 10)[1:]
        ob = C.patch(c, "khairveil", veil, C.shade(col, 0.92), 0.016); put(ob, head, True, 0.0006)      # soft, hangs behind the head to the shoulders (a straight trapezoid read as a sign board, user sheet 4b r1)
        C.patch(c, "khatnurseband", [(-0.5, zb_ - 0.02), (0.5, zb_ - 0.02), (0.46, zb_ + 0.12), (0.0, zb_ + 0.15), (-0.46, zb_ + 0.12)], col, 0.016)
        C.patch(c, "khatnursetop", [(-0.48, zb_ + 0.1), (0.0, top + 0.1), (0.48, zb_ + 0.1)], col, 0.016)
        if x.get("cross"): c.ink("kfacexnursex", C.rect(-0.06, zb_ + 0.02, 0.06, zb_ + 0.08), x["cross"]); c.ink("kfacexnursex2", C.rect(-0.02, zb_ - 0.0, 0.02, zb_ + 0.1), x["cross"])      # on the face layer: it turns away with the face (on the hat it showed from behind)
    if x.get("crest"):
        col = x["crest"]      # a ridge standing ON the helmet's dome (drawn from the head's top it sat inside the helmet in the helmet's colour: unseen)
        hats = [ob for ob in c.coll.all_objects if ob.type == "MESH" and (ob.name.split(".") + [""])[1] == "helmet" and len(ob.name.split(".")) == 2]
        dome = _loop(hats[0]) if hats else hp; zt = max(p[1] for p in dome)
        arc = sorted([p for p in dome if abs(p[0]) < 0.3 and p[1] > zt - 0.14], key=lambda p: p[0])
        C.patch(c, "khatcrest", [(px, pz - 0.015) for px, pz in arc] + [(px, pz + 0.075 * (1 - (px / 0.3) ** 2) + 0.012) for px, pz in arc[::-1]], C.shade(col, 0.88), 0.014)
    # ---- UNIQUE TRAITS (user 2026-12-04: "more unique characteristics please"): small marks that tell one person from
    # another at a glance. Face ones (kfacex*) slide and narrow with the face, so they stay inside ~0.65 of the head's
    # half width; they are drawn after the face sets, so they sit in front of the eyes and mouth.
    mx, my = fx + 0.01, -0.185 + T.FZ; ex0, ex1 = fx - T.EX, fx + T.EX
    if x.get("cig"):          # a cigarette in the mouth's corner, its lit tip, a thin curl of smoke
        cx, cz = mx + 0.05, my - 0.04      # low in the corner, clear of a moustache (r4: 0.11 long under a bar moustache was unreadable)
        C.patch(c, "kfacexcig", T.stroke([(cx, cz), (cx + 0.16, cz - 0.04)], 0.028), "#f2eee4", 0.01)      # its own ink line: white paper on a white face vanished without it
        c.ink("kfacexcigtip", T.ellipse(0.017, 0.015, 10, cx + 0.165, cz - 0.041), "#d8582e")
        c.ink("kfacexsmoke", T.stroke(T.bend((cx + 0.17, cz - 0.03), (cx + 0.13, cz + 0.05), (cx + 0.18, cz + 0.13), 10), 0.009, 0.004, 0.012), "#dfe3ea")
    if x.get("cigar"):        # a fat cigar, ash tip, smoke
        cx, cz = mx + 0.05, my - 0.04
        c.ink("kfacexcigar", T.stroke([(cx, cz), (cx + 0.17, cz - 0.03)], 0.05, 0.045, 0.045), "#6a3e22")
        c.ink("kfacexcigarband", T.stroke([(cx + 0.05, cz - 0.009 + 0.024), (cx + 0.05, cz - 0.009 - 0.024)], 0.018), "#c8963a")
        c.ink("kfacexcigarash", T.ellipse(0.02, 0.022, 10, cx + 0.175, cz - 0.031), "#a8a4a0")
        c.ink("kfacexsmoke", T.stroke(T.bend((cx + 0.18, cz - 0.01), (cx + 0.14, cz + 0.07), (cx + 0.19, cz + 0.15), 10), 0.01, 0.004, 0.014), "#dfe3ea")
    if x.get("pipe"):         # a briar pipe from the mouth's corner: stem down, bowl up
        px0, pz0 = mx + 0.06, my - 0.02
        c.ink("kfacexpipe", T.stroke([(px0, pz0), (px0 + 0.1, pz0 - 0.06)], 0.018), "#2e1c12")
        C.patch(c, "kfacexpipebowl", [(px0 + 0.085, pz0 - 0.02), (px0 + 0.155, pz0 - 0.02), (px0 + 0.15, pz0 - 0.1), (px0 + 0.12, pz0 - 0.115), (px0 + 0.09, pz0 - 0.1)], "#6a3e22", 0.01)
        c.ink("kfacexpipetop", T.ellipse(0.035, 0.01, 12, px0 + 0.12, pz0 - 0.02), "#2a1a12")
    if x.get("eyepatch"):     # over the screen-left eye, its cord across the brow to the head's sides
        C.patch(c, "kfacexpatch", T.ellipse(0.085, 0.075, 24, ex0, ez - 0.02), "#1e1a1e", 0.01)
        c.ink("kfacexpatchcord", T.stroke([(-0.62 * a, ez + 0.1), (ex0, ez + 0.03), (ex1 + 0.05, ez + 0.12), (0.62 * a, ez + 0.17)], 0.014), "#1e1a1e")
    if x.get("scar"):         # a healed cut down the screen-right cheek with stitch marks
        sc_ = C.mixh(sk, "#8a3040", 0.6); p0, p1 = (ex1 + 0.0, ez + 0.02), (ex1 + 0.07, ez - 0.17)      # r4: paler/thinner read as nothing
        c.ink("kfacexscar", T.stroke([p0, p1], 0.018, 0.008, 0.008), sc_)
        for i in range(3):
            t_ = 0.25 + 0.25 * i; qx, qz = p0[0] + (p1[0] - p0[0]) * t_, p0[1] + (p1[1] - p0[1]) * t_
            c.ink(f"kfacexscars{i}", T.stroke([(qx - 0.035, qz - 0.01), (qx + 0.035, qz + 0.01)], 0.01), sc_)
    if x.get("mole"):         # a beauty mark by the mouth
        c.ink("kfacexmole", T.ellipse(0.016, 0.016, 10, mx - 0.14, my + 0.04), "#4a2e26")
    if x.get("bags"):         # tired / old: an arc under each eye
        for s, ex_ in ((-1, ex0), (1, ex1)):
            c.ink(f"kfacexbag{s}", T.stroke(T.bend((ex_ - 0.06, ez - 0.075), (ex_, ez - 0.105), (ex_ + 0.06, ez - 0.075), 8), 0.009), C.shade(sk, 0.72))
    if x.get("plaster"):      # a crossed sticking plaster on the screen-left cheek
        for i, d_ in enumerate((1, -1)):
            c.ink(f"kfacexplaster{i}", T.stroke([(ex0 - 0.06, ez - 0.13 - 0.03 * d_), (ex0 + 0.05, ez - 0.13 + 0.03 * d_)], 0.04), "#e6c49a")
    if x.get("smudge"):       # grease on the cheek and the brow
        sm = C.mixh(sk, "#3a3640", 0.55)
        c.ink("kfacexsmudge", T.blob(0.06, 0.03, 2.0, 2.0, seed=12, cx=ex1 + 0.03, cz=ez - 0.15, noise=0.008, n=20), sm)
        c.ink("kfacexsmudge2", T.blob(0.045, 0.02, 2.0, 2.0, seed=13, cx=ex0 + 0.02, cz=ez + 0.13, noise=0.006, n=18), sm)
    if x.get("pencil"):       # a pencil tucked behind the screen-right ear (on the head: it stays put when the face turns)
        c.ink("khairpencil", T.stroke([(0.62 * a, 0.16), (1.08 * a, -0.06)], 0.032), "#e8b830")
        c.ink("khairpenciltip", T.stroke([(1.08 * a, -0.06), (1.16 * a, -0.1)], 0.02, 0.02, 0.004), "#3a3030")
    if x.get("earrings"):     # a drop pearl at each ear
        for s in (-1, 1):
            c.ink(f"khairearring{s}", T.ellipse(0.026, 0.032, 12, s * (a - 0.03), -0.17), x.get("earring_col", "#f4f0e6"))
    if x.get("medal"):        # one medal on the left breast: ribbon + disc
        mx_ = 0.4 * Ta; mz = C.CHIN - 0.3      # r4: 0.07 wide read as a speck
        C.patch(c, "kfrontmedal", C.rect(mx_ - 0.05, mz, mx_ + 0.05, mz + 0.1), x.get("medal_col", "#7a1e2a"), 0.01)
        c.ink("kfrontmedals", C.rect(mx_ - 0.012, mz, mx_ + 0.012, mz + 0.1), "#e8d8a0")
        C.patch(c, "kfrontmedald", T.ellipse(0.055, 0.055, 18, mx_, mz - 0.05), "#c8963a", 0.01)
    if x.get("brooch"):       # a cameo brooch at the collar
        C.patch(c, "kfrontbrooch", T.ellipse(0.045, 0.055, 16, 0.0, C.CHIN - 0.1), "#d8b45a", 0.008)
        c.ink("kfrontbrooch2", T.ellipse(0.025, 0.033, 12, 0.0, C.CHIN - 0.1), "#f2e8dc")

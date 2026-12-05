"""Flat cartoon characters built INSIDE Blender.

This is a PORT of the drawing rules the cartoon engine already has (cartoon-short/src/engine/toon.ts: Pen.inkRing,
Pen.crescent, the LIMB tube, the hand ball, blobPts / headBlob), not a new invention. What it carries over:
  - nothing is symmetrical: heads are lopsided beans, eyes / brows / limbs differ a little left to right
  - the ink line is thick on one side and thin on the other
  - arms and legs are TUBES ~0.056 of the head width: ink edges, a navy core, a lit stripe; hands are shaded balls
  - every head and body has a soft shadow on the side away from the light, bodies also a pale strip on the lit edge
Everything is in HEAD WIDTHS (head = 1.0 wide), drawn in the X-Z plane facing -Y, head centre at 0,0, light upper-left.
Run headless:   blender -b --factory-startup --python toon_bl.py -- <out.blend> <sheet.png> [height] [centre z]
"""
import math, os, random, sys
import bpy
import numpy as np

sys.path.append(os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
from cl_lib import hx4, lin  # screen colour -> linear (look skill 2a)

INK = "#241726"                 # engine INK: a plum near-black
LIMB_C, LIMB_HI = "#231d42", "#4b4472"   # engine LIMB core and its lit stripe
INK_W = 0.036                   # mean outline width (measured on the ref: 0.017 thin side, 0.052 thick side)
INK_K = 0.5                     # thick-thin swing: w = INK_W * (1 + INK_K cos(angle - THICK))
THICK = math.radians(-35)       # the thick side: away from the light, pulled toward the ground
LIMB_W = 0.056                  # arm / leg width (measured 0.052-0.057; the engine's 7u / 1.17)
LIGHT = (-0.5, 0.866)           # unit vector toward the light (engine DEF_LIGHT, upper-left)
LIGHT_H = (-0.94, 0.34)         # torsos are shaded from the side (engine lightH): pale strip down the lit edge, shadow down the far edge
FLOOR = 0.13                    # emission floor of a lit card (look skill 3: 0.12-0.15)
BEND = 0.34                     # how much of a limb takes part in a bend, each side of the joint (share of its shorter piece): the refs' elbows and knees are round
STEP = 0.002                    # depth between layers, so nothing z-fights
SH_SKIN, SH_BODY = (0.88, 0.85, 0.98), (0.72, 0.80, 0.86)   # head shadow measured on the ref (lavender); engine SH_BODY_C  # lint:ok
LIGHT_HEAD = (-0.8, 0.6)        # measured: the head's shadow sits on its right edge and under the chin
if os.environ.get("CHAR_LIGHT") == "R":     # the drawn shade is baked: a shot whose sun is on the RIGHT of the frame uses the mirrored cast (library_R.blend), or the shade sits on the sunny side (user 2026-11-29)
    LIGHT, LIGHT_H, LIGHT_HEAD = [(-x, z) for x, z in (LIGHT, LIGHT_H, LIGHT_HEAD)]


# ---------- colour (mixing happens in screen space, like the engine's canvas) ----------
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def mul(h, k): return tuple(c * f for c, f in zip(rgb(h), k))
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))


# ---------- shapes: lists of (x, z) ----------
def blob(a, b, n_top=2.0, n_bot=2.0, egg=0.0, asym=0.0, rot=0.0, noise=0.0, seed=0, cx=0.0, cz=0.0, n=96):
    """the engine's bean (blobPts): separate crown / jaw roundness, egg taper (+ = wider at the bottom),
    a bulge to one side, a tilt, and a soft wobble so it never looks machine-made"""
    rs = random.Random(seed); ph = [rs.random() * 2 * math.pi for _ in range(3)]
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)                    # s < 0 = the top (canvas y runs down)
        e = 2 / (n_top if s < 0 else n_bot)
        X = math.copysign(abs(c) ** e, c); Y = math.copysign(abs(s) ** e, s)
        X *= (1 + egg * Y) * (1 + asym * math.copysign(1, X))
        r = 1 + noise * (math.cos(2 * t + ph[0]) + 0.7 * math.cos(3 * t + ph[1]) + 0.5 * math.cos(4 * t + ph[2]))
        x, y = a * X * r, b * Y * r
        out.append((cx + x * math.cos(rot) - y * math.sin(rot), cz - (x * math.sin(rot) + y * math.cos(rot))))
    return out


def ellipse(rx, rz, n=40, cx=0.0, cz=0.0):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


def arc(cx, cz, r, a0, a1, n=16, sz=1.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + sz * r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def bend(p0, p1, p2, n=14):
    """a limb's centre line: from p0 to p2, pulled toward p1 (quadratic curve)"""
    return [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1])
            for t in (i / n for i in range(n + 1))]


def sway(p0, p1, p2, p3, n=18):
    """a loose limb: from p0 to p3 through two pulls (cubic curve), so it can S-bend like a drawn line"""
    return [tuple((1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))
            for t in (i / n for i in range(n + 1))]


def stroke(path, w0, w1=None, wm=None):
    """a marker line along `path` as a filled shape with round ends: width w0 at the start, wm mid, w1 at the end"""
    w1 = w0 if w1 is None else w1
    wm = max(w0, w1) if wm is None else wm
    left, right, n, ends = [], [], len(path), []
    for i, (x, z) in enumerate(path):
        (xa, za), (xb, zb) = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        ln = math.hypot(xb - xa, zb - za) or 1.0
        dx, dz = (xb - xa) / ln, (zb - za) / ln
        nx, nz = -dz, dx
        t = i / (n - 1)
        w = (w0 + (wm - w0) * t * 2 if t < 0.5 else wm + (w1 - wm) * (t - 0.5) * 2) / 2
        left.append((x + nx * w, z + nz * w)); right.append((x - nx * w, z - nz * w))
        if i in (0, n - 1): ends.append((x, z, dx, dz, nx, nz, w))
    cap = lambda x, z, dx, dz, nx, nz, w, sgn: [
        (x + w * (-sgn * math.cos(a) * nx + sgn * math.sin(a) * dx), z + w * (-sgn * math.cos(a) * nz + sgn * math.sin(a) * dz))
        for a in (math.pi * k / 8 for k in range(1, 8))]
    return right + cap(*ends[1], 1) + left[::-1] + cap(*ends[0], -1)


def strip(path, w):
    """stroke() as a mesh that can BEND: a four-sided face per step along the path and a fan at each round end
    (one big many-sided face folds over itself when a skeleton bends it)"""
    pts, n = stroke(path, w), len(path)
    L = lambda i: 2 * n + 6 - i                              # stroke() lists the right edge, a cap, the left edge backwards, a cap
    faces = [[i, i + 1, L(i + 1), L(i)] for i in range(n - 1)]
    return pts, faces + [[n - 1] + list(range(n, n + 7)) + [L(n - 1)], [L(0)] + list(range(2 * n + 7, 2 * n + 14)) + [0]]


def trim(path, d):
    """the path with `d` cut off each end (the limb's lit stripe stays inside the tube)"""
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:])]
    total, out, run = sum(seg), [], 0.0
    for (a, b), s in zip(zip(path, path[1:]), seg):
        for t in (0.0, 1.0):
            pos = run + t * s
            if d <= pos <= total - d:
                q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                if not out or math.hypot(q[0] - out[-1][0], q[1] - out[-1][1]) > 1e-9: out.append(q)      # no doubled points: on a tight bend they fold the stripe over itself and it fills as a wedge
        run += s
    return out


def crescent(cx, cz, w, low, up, tilt=0.0, tip=0.0, n=16):
    """a filled smile: tips w apart, lower edge sagging `low`, upper edge `up`, `tip` = thickness left at the tips"""
    xs = [-w / 2 + w * i / n for i in range(n + 1)]
    edge = lambda sag, lift: [(cx + x, cz - sag * (1 - (2 * x / w) ** 2) + tilt * x + lift) for x in xs]
    return edge(low, 0.0) + edge(up, tip)[::-1]


# ---------- materials ----------
def _lit(m, colour_socket_maker):
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial"); mx = N.new("ShaderNodeMixShader"); mx.name = "FLOOR"
    dif = N.new("ShaderNodeBsdfDiffuse"); emi = N.new("ShaderNodeEmission"); mx.inputs[0].default_value = FLOOR
    L.new(dif.outputs[0], mx.inputs[1]); L.new(emi.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    colour_socket_maker(N, L, dif.inputs[0], emi.inputs[0])
    return m


def flat_mat(colour):
    m = bpy.data.materials.get("flat" + colour)
    if m: return m
    def mk(N, L, a, b): a.default_value = b.default_value = hx4(colour)
    return _lit(bpy.data.materials.new("flat" + colour), mk)


def paint_mat():
    """one material for every shaded shape: it shows the colours stored on the mesh's points"""
    m = bpy.data.materials.get("paint")
    if m: return m
    def mk(N, L, a, b):
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "Col"; L.new(at.outputs["Color"], a); L.new(at.outputs["Color"], b)
    return _lit(bpy.data.materials.new("paint"), mk)


# ---------- a character ----------
class Card:
    """one character; parts are added back to front, each a layer closer to the lens"""

    def __init__(self, name, seed=1):
        self.name, self.layer, self.rs = name, 0, random.Random(seed)
        self.coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(self.coll)
        self.root = bpy.data.objects.new(name, None); self.coll.objects.link(self.root)
        self.group = self.coll

    def j(self, amount):
        """a small hand-drawn difference, so left never equals right"""
        return (self.rs.random() * 2 - 1) * amount

    def part(self, name):
        self.group = bpy.data.collections.new(f"{self.name}.{name}"); self.coll.children.link(self.group)

    def _obj(self, name, verts, faces, mat, colours=None):
        self.layer += 1
        me = bpy.data.meshes.new(name); me.from_pydata([(x, 0.0, z) for x, z in verts], [], faces)
        if colours is not None:
            ca = me.color_attributes.new("Col", 'FLOAT_COLOR', 'POINT')
            ca.data.foreach_set("color", [v for c in colours for v in (*lin(*c), 1.0)])
        me.materials.append(mat)
        ob = bpy.data.objects.new(f"{self.name}.{name}", me); ob.parent = self.root
        ob.location.y = -self.layer * STEP; self.group.objects.link(ob)
        return ob

    def ink(self, name, pts, colour=INK):
        return self._obj(name, pts, [list(range(len(pts)))], flat_mat(colour))

    def ink_ring(self, name, pts, w0=INK_W, k=INK_K, thick=THICK):
        """engine Pen.inkRing: the outline as a ring that is thick on one side and thin on the other"""
        n = len(pts); cx = sum(p[0] for p in pts) / n; cz = sum(p[1] for p in pts) / n
        outer, inner = [], []
        for i, (x, z) in enumerate(pts):
            (xa, za), (xb, zb) = pts[i - 1], pts[(i + 1) % n]
            nx, nz = zb - za, xa - xb; ln = math.hypot(nx, nz) or 1.0; nx, nz = nx / ln, nz / ln
            if nx * (x - cx) + nz * (z - cz) < 0: nx, nz = -nx, -nz
            h = 0.5 * w0 * (1 + k * math.cos(math.atan2(z - cz, x - cx) - thick))
            outer.append((x + nx * h, z + nz * h)); inner.append((x - nx * h, z - nz * h))
        faces = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        return self._obj(name + ".ink", outer + inner, faces, flat_mat(INK))

    def shaded(self, name, pts, base, shadow_k=None, off=0.0, soft=0.05, hl=0.0, hl_col=None, ink=INK_W, rings=20, light=LIGHT):
        """engine Pen.crescent + inkRing: flat lit colour, a soft shadow hugging the edge away from the light
        (the lit area = the shape moved `off` toward the light), an optional pale strip `hl` wide on the lit edge."""
        n = len(pts); cx = sum(p[0] for p in pts) / n; cz = sum(p[1] for p in pts) / n
        ang = np.array([math.atan2(z - cz, x - cx) for x, z in pts]); rad = np.array([math.hypot(x - cx, z - cz) for x, z in pts])
        o = np.argsort(ang); ang, rad = ang[o], rad[o]
        def depth(x, z):                                   # how far inside the outline a point is (+ inside)
            return float(np.interp(math.atan2(z - cz, x - cx), ang, rad, period=2 * math.pi)) - math.hypot(x - cx, z - cz)
        sm = lambda e0, e1, v: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, (v - e0) / (e1 - e0))))
        cb = rgb(base); cs = mul(base, shadow_k) if shadow_k else cb; ch = rgb(hl_col) if hl_col else cb
        verts, cols = [(cx, cz)], []
        for r in range(1, rings + 1):
            verts += [(cx + (x - cx) * r / rings, cz + (z - cz) * r / rings) for x, z in pts]
        for x, z in verts:
            c = cb
            if shadow_k: c = mix(cs, cb, sm(-soft, soft, depth(x - light[0] * off, z - light[1] * off)))
            if hl: c = mix(ch, c, sm(-0.2 * hl, 0.2 * hl, depth(x + light[0] * hl, z + light[1] * hl)))
            cols.append(c)
        faces = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
        for r in range(rings - 1):
            a, b = 1 + r * n, 1 + (r + 1) * n
            faces += [[a + i, b + i, b + (i + 1) % n, a + (i + 1) % n] for i in range(n)]
        ob = self._obj(name, verts, faces, paint_mat(), cols)
        if ink: self.ink_ring(name, pts, ink)
        return ob

    def limb(self, name, path, w=LIMB_W, hand=0.0, foot=0.0):
        """engine LIMB tube: ink the full width, the navy core 0.72 w, a lit stripe 0.17 w pushed 0.19 w toward the light.
        hand = radius of the shaded hand ball at the end; foot = length of a short foot stroke (sign = which way)."""
        self.ink(name + ".ink", stroke(path, w))
        self.ink(name + ".core", stroke(path, 0.72 * w), LIMB_C)
        st = [(x + LIGHT[0] * 0.19 * w, z + LIGHT[1] * 0.19 * w) for x, z in trim(path, 0.45 * w)]
        if len(st) > 1: self.ink(name + ".lit", stroke(st, 0.17 * w), LIMB_HI)
        x, z = path[-1]
        if foot:
            f = [(x - math.copysign(0.012, foot), z + 0.004), (x + foot, z - 0.022)]   # a small foot, toe dipping
            self.ink(name + ".foot", stroke(f, 1.08 * w)); self.ink(name + ".footc", stroke(f, 0.72 * 1.08 * w), LIMB_C)
        if hand:                                           # engine dot(): an ink ball, lighter toward the light
            self.ink(name + ".hand", ellipse(hand, hand, 28, x, z))
            hx_, hz_ = x + LIGHT[0] * 0.35 * hand, z + LIGHT[1] * 0.35 * hand
            tone = lambda bx, bz: mix(rgb(LIMB_HI), rgb(LIMB_C), min(1.0, math.hypot(bx - hx_, bz - hz_) / (0.42 * hand)))      # a flat dark knob with one small glint, as in the references (hand_refs.py); it was a shaded ball
            ball = [(x, z)] + [p for r in (0.27, 0.54, 0.8) for p in ellipse(r * hand, r * hand, 28, x, z)]
            faces = [[0, 1 + i, 1 + (i + 1) % 28] for i in range(28)]
            for r in range(2): faces += [[1 + r * 28 + i, 29 + r * 28 + i, 29 + r * 28 + (i + 1) % 28, 1 + r * 28 + (i + 1) % 28] for i in range(28)]
            self._obj(name + ".handc", ball, faces, paint_mat(), [tone(*p) for p in ball])


    def limb2(self, name, p0, p1, p2, w=LIMB_W, hand=0.0, foot=0.0, col=LIMB_C, hi=LIMB_HI, core=0.72, foot_col=LIMB_C, foot_w=None, hand_col=None):
        """a limb with a JOINT, drawn as ONE unbroken line from p0 (shoulder / hip) through p1 (elbow / knee) to p2
        (hand / ankle), like the refs' limbs: a soft tube with no corner in it. motions.py skins the line to two bones
        (`.skin.` parts: weights blend across the joint), so Blender bends it in a smooth curve when a joint turns.
        hand / foot as in limb(); the hand and the foot are their own stiff pieces on the lower bone.
        col / hi / core = the tube's colour, its lit stripe and how much of the width is colour (a trouser leg: the
        cloth colour, 0.85); foot_col / foot_w = a boot; hand_col = a skin hand (default: the dark knob of the refs)."""
        # the line is drawn as a STRAIGHT limb bent at the joint the same way the skeleton bends it (each point near the
        # joint turns by its share of the bend). So turning the joint back gives a dead straight limb, and any pose is
        # one smooth bend: no wave left over from the drawing.
        L1, L2 = math.dist(p0, p1), math.dist(p1, p2); z = BEND * min(L1, L2)
        ux, uz = (p1[0] - p0[0]) / L1, (p1[1] - p0[1]) / L1
        th = math.atan2(ux * (p2[1] - p1[1]) - uz * (p2[0] - p1[0]), ux * (p2[0] - p1[0]) + uz * (p2[1] - p1[1]))      # the bend at the joint as drawn
        sm = lambda t: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, t)))
        us = [(L1 - z) * k / 4 for k in range(4)] + [L1 - z + 2 * z * k / 20 for k in range(21)] + [L1 + z + (L2 - z) * k / 4 for k in range(1, 5)]
        path = []
        for u in us:
            a, dd = th * sm((u - (L1 - z)) / (2 * z)), u - L1
            path.append((p1[0] + dd * (ux * math.cos(a) - uz * math.sin(a)), p1[1] + dd * (ux * math.sin(a) + uz * math.cos(a))))
        self._obj(f"{name}.skin.ink", *strip(path, w), flat_mat(INK))
        self._obj(f"{name}.skin.core", *strip(path, core * w), flat_mat(col))
        st = [(x + LIGHT[0] * 0.19 * w, z + LIGHT[1] * 0.19 * w) for x, z in trim(path, 0.45 * w)]
        self._obj(f"{name}.skin.lit", *strip(st, 0.17 * w), flat_mat(hi))
        x, z = p2
        if foot:
            fw = foot_w or 1.08 * w
            f = [(x - math.copysign(0.012, foot), z + 0.004), (x + foot, z - 0.022)]
            self.ink(name + ".foot.ink", stroke(f, fw)); self.ink(name + ".foot.core", stroke(f, 0.72 * fw), foot_col)
        if hand:
            self.ink(name + ".low.hand", ellipse(hand, hand, 28, x, z))
            hx_, hz_ = x + LIGHT[0] * 0.35 * hand, z + LIGHT[1] * 0.35 * hand
            c_hi, c_lo = (rgb(hand_col), mul(hand_col, (0.84, 0.80, 0.88))) if hand_col else (rgb(LIMB_HI), rgb(LIMB_C))  # lint:ok
            tone = lambda bx, bz: mix(c_hi, c_lo, min(1.0, math.hypot(bx - hx_, bz - hz_) / (0.42 * hand)))      # a flat dark knob with one small glint, as in the references (hand_refs.py); it was a shaded ball
            ball = [(x, z)] + [p for r in (0.27, 0.54, 0.8) for p in ellipse(r * hand, r * hand, 28, x, z)]
            faces = [[0, 1 + i, 1 + (i + 1) % 28] for i in range(28)]
            for r in range(2): faces += [[1 + r * 28 + i, 29 + r * 28 + i, 29 + r * 28 + (i + 1) % 28, 1 + r * 28 + (i + 1) % 28] for i in range(28)]
            self._obj(name + ".low.handc", ball, faces, paint_mat(), [tone(*p) for p in ball])
            if name.startswith("arm"):                      # HAND SHAPES for acting, each hidden until motions.set_hand() shows it. Read off the references:
                ux, uz = (p2[0] - p1[0]) / L2, (p2[1] - p1[1]) / L2      # a pointing hand is the knob with ONE finger out along the forearm (random numbers f505),
                def finger(tag, a, ln):                                 # an open hand is the knob with short fingers fanned out (second draw f990)
                    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); dx, dz = ux * ca - uz * sa, ux * sa + uz * ca
                    pth = [(x + dx * hand * 0.5, z + dz * hand * 0.5), (x + dx * ln, z + dz * ln)]
                    for nm, wd, c_ in ((".o", 0.62 * w, INK), ("", 0.36 * w, col)):
                        ob = self.ink(f"{name}.low.hand{tag}{nm}", stroke(pth, wd), c_); ob.hide_render = ob.hide_viewport = True
                finger("point", 0, 2.3 * hand)
                for a in (-52, -18, 16, 50): finger("open", a, 1.75 * hand)
        self.joints = {**getattr(self, "joints", {}), name: (p0, p1, p2)}


def on_curve(p0, pull, p2):
    """the middle point of bend(p0, pull, p2): where a limb drawn as that curve has its joint"""
    return (0.25 * p0[0] + 0.5 * pull[0] + 0.25 * p2[0], 0.25 * p0[1] + 0.5 * pull[1] + 0.25 * p2[1])


# ---------- faces: each one is its own group (its own asset), drawn on the head (head centre 0,0) ----------
# Board section 1: two kinds of eye. Calm = solid ovals. Alarmed = white circles with a rim and a dot.
EX, EZ, FX = 0.128, 0.046, -0.02           # eye spacing, eye-line height, the face sits a touch left of centre


def _eyes(c, kind, lid=None, look=0.0, r=1.0, drop=0.0, looks=None, rs=None, pupil=0.024):
    """kind: oval | ring | up (shut, happy) | down (shut, asleep) | line (squeezed).  lid = tilt of a lid line, or None.
    drop = how far the lid hangs down over the eye (bored). looks / rs = a pupil shift (x, z) and a size per eye (dazed)."""
    for s in (-1, 1):
        ex, ez, k = FX + s * EX + c.j(0.006), EZ + c.j(0.006), r * (1 + c.j(0.06)) * (rs[(s + 1) // 2] if rs else 1.0)
        lx, lz = looks[(s + 1) // 2] if looks else (look, 0.0)
        if kind == "oval":
            top = ez + 0.004 - drop if lid is not None else 9
            c.ink(f"eye{s}", [p for p in ellipse(0.047 * k, 0.060 * k, 40, ex + look, ez - 0.044) if p[1] < top])
            if lid is not None:
                c.ink(f"lid{s}", stroke([(ex + s * 0.008 - 0.088, ez - drop - s * lid), (ex + s * 0.008 + 0.088, ez - drop + s * lid)], 0.032))
        elif kind == "ring":
            c.shaded(f"eye{s}", ellipse(0.094 * k, 0.096 * k, 36, ex, ez - 0.03), "#ffffff", ink=0.028, rings=2)      # measured on grin / shock / mocking: 23-27 % of the head wide, almost touching
            c.ink(f"pupil{s}", ellipse(pupil, pupil * 1.1, 16, ex + lx + c.j(0.006), ez - 0.03 + lz + c.j(0.006)))
        elif kind == "up":
            c.ink(f"eye{s}", stroke(arc(ex, ez - 0.085, 0.082 * k, 163, 17, 12), 0.022, 0.022, 0.034))      # laughing arcs: 19 x 10.6 % measured (horse f140)
        elif kind == "down":
            c.ink(f"eye{s}", stroke(arc(ex, ez + 0.085, 0.14 * k, 232, 308, 12), 0.026, 0.026, 0.034))      # asleep: a wide, nearly flat line, 18.8 x 4.7 % measured (samurai f515)
        elif kind == "line":
            c.ink(f"eye{s}", stroke([(ex - s * 0.065, ez - 0.012), (ex + s * 0.06, ez - 0.04)], 0.034))


def _brows(c, inner=0.0, outer=0.0, lift=0.0, w=0.034, cock=0.0):
    """inner / outer = how far each end goes up (+) or down (-): angry = inner down, sad = inner up. cock = one brow up"""
    for s in (-1, 1):
        ex, up = FX + s * (EX + 0.012), lift + c.j(0.012) + (cock if s > 0 else 0.0)
        pts = [(x, z + up + (inner if (x - ex) * s < 0 else outer) * abs(x - ex) / 0.075) for x, z in arc(ex, 0.055, 0.15, 121, 59, 12)]
        c.ink(f"brow{s}", stroke(pts, w, w - 0.004, w + 0.01))


def _smile(c, w=0.138, low=0.042, dx=0.0, z=-0.175, tilt=0.07):
    c.ink("mouth", crescent(FX + 0.012 + dx, z, w, low, 0.010, tilt=tilt, tip=0.012))


def _frown(c, w=0.12, z=-0.20):
    c.ink("mouth", crescent(FX + 0.01, z, w, -0.008, -0.04, tilt=0.03, tip=0.012))


def _open(c, w, h, z=-0.13, teeth=True, tongue=True):
    """an open mouth: flat top, round bottom, dark red inside, a strip of teeth, a tongue"""
    shape = [(FX + w / 2, z), (FX - w / 2, z)] + [(FX + (w / 2) * math.cos(a), z + h * math.sin(a)) for a in (math.radians(180 + 180 * i / 20) for i in range(1, 20))]
    shape = [(x, zz + (x - FX) * 0.05) for x, zz in shape]
    c.shaded("mouth", shape, "#7a1c2c", ink=0.024, rings=3)
    if tongue: c.ink("tongue", ellipse(w * 0.27, h * 0.3, 20, FX + 0.01, z - h * 0.66), "#ec7c90")
    if teeth: c.ink("teeth", [(FX - w * 0.40, z - 0.008), (FX + w * 0.40, z - 0.004), (FX + w * 0.36, z - h * 0.22), (FX - w * 0.36, z - h * 0.24)], "#ffffff")


def _teeth_box(c, w, h, z=-0.17, curve=0.0):
    """clenched teeth: a rounded white box with the gaps drawn in"""
    sag = lambda x: curve * (1 - (2 * x / w) ** 2)
    box = [(FX + x, z + zz - sag(x)) for x, zz in blob(w / 2, h / 2, 5, 5, n=40)]
    c.shaded("mouth", box, "#ffffff", ink=0.024, rings=3)
    for k in (-0.25, 0.0, 0.25): c.ink("gap", stroke([(FX + k * w, z + h * 0.4 - sag(k * w)), (FX + k * w, z - h * 0.4 - sag(k * w))], 0.009), "#3a2a3c")
    c.ink("bite", stroke([(FX + x, z - sag(x)) for x in (-0.45 * w, -0.2 * w, 0.0, 0.2 * w, 0.45 * w)], 0.009), "#3a2a3c")


def _drop(c, x, z, k=1.0):
    """a sweat drop: blue tear, ink rim, one highlight"""
    tear = [(x, z + 0.075 * k)] + [(x + 0.034 * k * math.cos(a), z + 0.034 * k * math.sin(a)) for a in (math.radians(40 - 260 * i / 16) for i in range(17))]
    c.shaded("drop", tear, "#8fd0ff", ink=0.014, rings=3); c.ink("drop.hi", ellipse(0.008 * k, 0.014 * k, 10, x - 0.012 * k, z + 0.005 * k), "#ffffff")


def face_calm(c):
    c.part("face_calm"); _eyes(c, "oval", lid=0.002); _brows(c); _smile(c, w=0.15, low=0.046, tilt=0.02)      # horse f225: the small smile sits in the middle

def face_smug(c):
    c.part("face_smug"); _eyes(c, "oval", lid=0.006, r=0.92); _brows(c, lift=-0.01, cock=0.05); _smile(c, w=0.15, dx=0.028, tilt=0.12)      # horse f315

def face_laugh(c):
    c.part("face_laugh"); _eyes(c, "up"); _brows(c, lift=0.045); _open(c, 0.34, 0.2, z=-0.11)

def face_grin(c):
    """railroads f1665: big ringed eyes with big pupils, a smile of teeth 46 % of the head wide"""
    c.part("face_grin"); _eyes(c, "ring", pupil=0.036); _brows(c, lift=0.075); _teeth_box(c, 0.39, 0.078, z=-0.15, curve=0.075)

def face_angry(c):
    """railroads f495: the lids slant down to the middle, heavy brows pressed onto them, a small frown"""
    c.part("face_angry"); _eyes(c, "oval", lid=0.032); _brows(c, inner=-0.06, outer=0.02, lift=0.0, w=0.046); _frown(c)

def face_clenched(c):
    """tickets f780 (the HELD face; the squeezed lines on the board's frame are the 2 frames of the change): open dot
    eyes, brows up, a tall box of teeth 25 x 21 % of the head"""
    c.part("face_clenched"); _eyes(c, "oval"); _brows(c, lift=0.04, cock=0.03); _teeth_box(c, 0.24, 0.19, z=-0.165)

def face_shock(c):
    c.part("face_shock"); _eyes(c, "ring", r=1.04); _brows(c, lift=0.09)
    c.shaded("mouth", ellipse(0.07, 0.046, 24, FX + 0.01, -0.2), "#7a1c2c", ink=0.024, rings=2)      # jar f135: wider than tall, 18.5 x 9.5 %
    _drop(c, -0.50, 0.30); _drop(c, -0.58, 0.14, 0.75)

def face_nervous(c):
    """horse f1170: flat lids, eyes to the side, a wide wobbly mouth, one BIG sweat drop on the temple"""
    c.part("face_nervous"); _eyes(c, "oval", lid=-0.004, look=0.02, r=0.95); _brows(c, inner=0.045, outer=-0.02, lift=0.02)
    c.ink("mouth", stroke([(FX - 0.11 + 0.22 * i / 16, -0.185 + 0.016 * math.sin(i * 1.6)) for i in range(17)], 0.024))
    _drop(c, 0.25, 0.12, 1.8)

def face_sad(c):
    c.part("face_sad"); _eyes(c, "oval", lid=-0.012); _brows(c, inner=0.05, outer=-0.03, lift=0.01); _frown(c, w=0.2)

def face_asleep(c):
    """samurai f515: eyes as wide flat lines, thick brows resting low on them, a small open mouth"""
    c.part("face_asleep"); _eyes(c, "down"); _brows(c, lift=-0.04, w=0.052)
    c.shaded("mouth", ellipse(0.045, 0.04, 20, FX + 0.01, -0.165), "#7a1c2c", ink=0.022, rings=2)
    for i, (x, z, k) in enumerate(((0.48, 0.42, 0.11), (0.60, 0.58, 0.08), (0.69, 0.70, 0.055))):
        c.ink(f"z{i}", stroke([(x, z), (x + k, z), (x, z - k), (x + k, z - k)], 0.26 * k))


FACES = None      # filled in below, after the last face


def _tongue(c, x, z, w, h):
    """a tongue hanging out: pink, ink rim, a line down its middle"""
    c.shaded("tongue", [(x - w / 2, z), (x + w / 2, z)] + [(x + (w / 2) * math.cos(a), z + h * math.sin(a)) for a in (math.radians(-180 * i / 16) for i in range(1, 16))], "#ec7c90", ink=0.018, rings=3)
    c.ink("tongue.line", stroke([(x, z - 0.012), (x, z - 0.6 * h)], 0.008), "#b8506a")


def face_bored(c):
    """board: calm / bored (tickets f450): the lids hang half down, brows flat and low, a flat open mouth"""
    c.part("face_bored"); _eyes(c, "oval", lid=0.0, drop=0.034); _brows(c, lift=-0.02, w=0.03)
    c.ink("mouth", crescent(FX + 0.04, -0.155, 0.32, 0.034, -0.012, tilt=0.03, tip=0.03))      # 34 x 9 % measured: a long flat dark mouth, a little open
    c.ink("teeth", [(FX - 0.045, -0.158), (FX + 0.13, -0.15), (FX + 0.125, -0.166), (FX - 0.04, -0.172)], "#ffffff")

def face_rage(c):
    """board: rage (railroads f540): the whole head goes purple, heavy brows pressed on the eyes, bared teeth, steam"""
    c.part("face_rage")
    c.shaded("tint", getattr(c, "head_pts", None) or blob(0.477, 0.433, 1.72, 2.6, egg=-0.175, asym=0.131, rot=math.radians(-6.5), seed=5, cx=-0.057),
             RAGE, (0.72, 0.62, 0.86), off=0.3 * 0.477, soft=0.13 * 0.477, light=LIGHT_HEAD, rings=28)  # lint:ok
    _eyes(c, "oval", lid=0.036, r=1.1); _brows(c, inner=-0.07, outer=0.03, lift=-0.06, w=0.052); _teeth_box(c, 0.25, 0.155, z=-0.17)
    for s in (-1, 1):                                       # steam: a puff of three bumps either side, above the ears
        for i, (dx, dz, r) in enumerate(((0.0, 0.0, 0.11), (0.1, 0.045, 0.085), (0.075, -0.07, 0.08), (-0.05, 0.08, 0.072))):
            c.shaded(f"puff{s}{i}", ellipse(r, r * 0.9, 20, s * (0.5 + dx), 0.34 + dz), "#ffffff", (0.86, 0.84, 0.94), off=0.02, soft=0.02, ink=0.018, rings=4)  # lint:ok

def face_dazed(c):
    """board: dazed (second draw f900): ringed eyes of two sizes pointing different ways, one brow up, a wobbly mouth, tongue out"""
    c.part("face_dazed"); _eyes(c, "ring", looks=((-0.036, 0.034), (0.04, -0.036)), rs=(1.08, 0.86)); _brows(c, inner=0.03, outer=-0.01, lift=0.05, cock=0.05)
    for k, (p0, p1, p2) in enumerate((((-0.085, -0.13), (0.0, -0.2), (0.07, -0.25)), ((0.075, -0.14), (-0.01, -0.17), (-0.07, -0.245)))):      # second draw f900: the mouth is a crossed scribble
        c.ink(f"mouth{k}", stroke([(FX + x, z) for x, z in bend(p0, p1, p2, 10)], 0.022))

def face_mocking(c):
    """board: mocking (second draw f990): wide ringed eyes, brows up, a small grin with the tongue stuck out"""
    c.part("face_mocking"); _eyes(c, "ring", r=0.98, pupil=0.03); _brows(c, lift=0.075)
    c.ink("mouth", crescent(FX + 0.012, -0.17, 0.16, 0.035, 0.008, tip=0.012))
    _tongue(c, FX + 0.012, -0.185, 0.115, 0.17)      # second draw f990: the tongue hangs a long way


RAGE = "#9e43c9"   # the head's colour in a rage (read off railroads f540 by face_refs.py)
FZ = 0.04          # the whole face sits this much higher than it was first drawn: measured with face_refs.py, the references'
                   # eyes, brows and mouth all sit 4-5 % of the head higher than ours did (calm: eyes +4.7 against -0.6)


def _lifted(fn):
    def draw(c):
        fn(c)
        for ob in c.group.objects:
            if not ob.name.split(".")[1].startswith("tint"):
                for v in ob.data.vertices: v.co.z += FZ
    draw.__name__, draw.__doc__ = fn.__name__, fn.__doc__
    return draw


FACES = {f.__name__[5:]: _lifted(f) for f in (face_calm, face_bored, face_smug, face_laugh, face_grin, face_angry, face_rage, face_clenched, face_shock,
                                               face_nervous, face_dazed, face_mocking, face_sad, face_asleep)}


# ---------- parts the motion pack needs on every character (ports of engine toon.ts talkMouth and arms.ts) ----------
def shut_lines(c):
    """a shut eye: one ink line per eye, its own group. motions.py keeps it shrunk to nothing until a blink shuts the eye"""
    c.part("shut")
    for s in (-1, 1):
        ex = FX + s * EX
        c.ink(f"shut{s}", stroke([(ex + s * 0.008 - 0.085, EZ - 0.015 + FZ), (ex + s * 0.008 + 0.085, EZ - 0.015 + s * 0.003 + FZ)], 0.032))
    c.group = c.coll


def talk_mouths(c):
    """the six lip-flap mouths, each its own hidden group talk_N: 0 shut, 1 small, 2 mid, 3 wide, 4 round O, 5 teeth band"""
    mx, mz = FX + 0.01, -0.185 + FZ
    for lv in range(6):
        c.part(f"talk_{lv}")
        if lv == 0: c.ink("mouth", stroke([(mx + 0.06 * math.cos(math.radians(a)), mz + 0.02 - 0.025 * math.sin(math.radians(a))) for a in range(15, 166, 15)], 0.034))
        elif lv == 1: _open(c, 0.13, 0.065, z=mz + 0.022, teeth=False, tongue=False)
        elif lv == 2: _open(c, 0.18, 0.11, z=mz + 0.03)
        elif lv == 3: _open(c, 0.23, 0.16, z=mz + 0.04)
        elif lv == 4:
            c.shaded("mouth", ellipse(0.055, 0.07, 24, mx, mz - 0.02), "#7a1c2c", ink=0.022, rings=2)
            c.ink("tongue", ellipse(0.028, 0.016, 14, mx, mz - 0.066), "#ec7c90")
        else: _teeth_box(c, 0.20, 0.06, z=mz + 0.005)
        for o in c.group.objects: o.hide_render = o.hide_viewport = True
    c.group = c.coll


# engine arms.ts, for the screen-right arm: (elbow, hand) from the shoulder in head HEIGHTS, x = out to the side, y = DOWN.
# motions.py reaches for the HAND spot by turning the shoulder and the elbow (the arm's length never changes); the elbow
# spot only says which way the elbow bends.
ARMS = {"rest": ((0.42, 0.42), (0.36, 0.86)), "point": ((0.5, 0.0), (0.85, -0.12)), "one_up": ((0.42, 0.05), (0.5, -0.5)),
        "shrug": ((0.5, 0.28), (0.78, 0.12)), "belly": ((0.34, 0.4), (-0.16, 0.78)), "sweep": ((0.6, 0.15), (1.0, 0.1)),
        "cup": ((0.3, 0.15), (0.06, -0.42)), "menace": ((0.5, 0.3), (0.6, 0.6)),
        "sip": ((0.35, 0.2), (-0.2, -0.4)),             # a glass to the LIPS: the hand comes in over the chest (added 2026-11-23; "cup" stops beside the head, a hand to the ear)
        "push": ((0.27, 0.4), (0.15, 0.66)),            # both arms: hands forward-down on a handle, or holding a thing in front (engine PUSH)
        "whisper": ((0.26, 0.36), (0.16, -0.16)), "palm_up": ((0.5, 0.25), (0.75, 0.15))}


def head(c):
    """the bean FITTED to the ref outline with fit_head.py (height / width 0.93, pointed crown, full jaw, a bulge to one
    side, tilted 5 deg), shadow on the far edge and under the chin"""
    pts = blob(0.477, 0.433, 1.72, 2.6, egg=-0.175, asym=0.131, rot=math.radians(-6.5), noise=0.006, seed=5, cx=-0.057)
    c.head_pts = pts
    c.shaded("head", pts, "#eaf0f6", SH_SKIN, off=0.3 * 0.477, soft=0.13 * 0.477, light=LIGHT_HEAD, rings=28)


# ---------- the study character: a measuring stick for the drawing rules, never used in a film ----------
# Engine build "adult": head + torso 1.1 + legs 1.4 head-heights; hips 15 u from centre, feet 22 u, knees bow out a little.
def study(face="calm"):
    c = Card("study", seed=7)
    top, bot = -0.40, -1.39                                 # torso: 0.99 tall (1.1 head-heights), top tucked behind the chin
    sole, sh = bot - 1.26, -0.62                            # legs: 1.26 (1.4 head-heights)
    for s, hipx, footx, bow, toe in ((-1, -0.15, -0.175, 0.018, 0.10), (1, 0.155, 0.17, 0.01, 0.11)):   # legs: straight and parallel (ref duel 33 s), a hair of bow
        ankle = (footx, sole + 0.035 + c.j(0.006))
        c.j(0.03)                                           # (keeps the later hand-drawn differences as they were)
        knee = ((hipx + footx) / 2 + s * bow, (bot + 0.10 + ankle[1]) / 2)      # the knee sits HALFWAY down the leg: walks and poses count on equal pieces
        c.limb2(f"leg{s}", (hipx, bot + 0.10), knee, ankle, foot=s * toe)
    c.limb2("arm1", (0.25, sh), on_curve((0.25, sh), (0.42, sh - 0.32), (0.33, sh - 0.66)), (0.33, sh - 0.66), hand=0.059)
    body = blob(0.30, 0.495, 3.0, 2.6, egg=0.07, asym=0.03, rot=math.radians(-2.5), noise=0.006, seed=11, cx=0.005, cz=(top + bot) / 2)
    c.shaded("body", body, "#6be9c4", SH_BODY, off=0.8 * 0.30, soft=0.1 * 0.30, hl=0.24 * 0.30, hl_col="#b9f1e6", light=LIGHT_H, rings=36)
    c.limb2("arm-1", (-0.25, sh), on_curve((-0.25, sh), (-0.43, sh - 0.30), (-0.36, sh - 0.66)), (-0.36, sh - 0.66), hand=0.059)   # hangs with a soft elbow (held straight out it read as a stick)
    for s in (-1, 1):                                       # bow tie: two puffy wings, each drawn on its own
        wing = [(s * x * (1 + c.j(0.05)), z * (1 + c.j(0.06)) - 0.585 + s * 0.006)
                for x, z in ((0.03, 0.04), (0.11, 0.09), (0.19, 0.10), (0.215, 0.065), (0.22, 0.0), (0.215, -0.065), (0.19, -0.10), (0.11, -0.09), (0.03, -0.04))]
        c.shaded(f"bow{s}", wing, "#dc2c40", SH_BODY, off=0.07, soft=0.02, ink=0.02, rings=6, light=LIGHT_H)
        for dx, dz in ((0.085, 0.025), (0.14, 0.055), (0.185, 0.03), (0.11, -0.03), (0.175, -0.025), (0.14, -0.065)):
            c.ink(f"dot{s}", ellipse(0.02, 0.02, 12, s * dx + c.j(0.004), dz - 0.585 + c.j(0.004)), "#ffffff")
    c.shaded("knot", blob(0.05, 0.053, 4, 4, seed=3, cz=-0.585, n=32), "#cf2440", SH_BODY, off=0.03, soft=0.01, ink=0.02, rings=4)
    head(c)
    t = math.radians(-4)                                    # the hat sits a little crooked
    spin = lambda pts: [(0.04 + x * math.cos(t) - z * math.sin(t), 0.40 + x * math.sin(t) + z * math.cos(t)) for x, z in pts]
    c.shaded("brim", spin(ellipse(0.325, 0.042, 48)), "#2a2030", ink=0.016, rings=3)
    c.shaded("crown", spin(blob(0.205, 0.095, 6, 6, egg=-0.04, seed=2, cz=0.11, n=48)), "#6b4526", (0.62, 0.62, 0.7), off=0.13, soft=0.03, ink=0.018, rings=8)  # lint:ok
    c.ink("band", spin([(-0.198, 0.02), (0.198, 0.02), (0.2, 0.105), (-0.2, 0.105)]), "#dcc48e")
    for name, fn in FACES.items():                          # every face rides on the card; only one shows at a time
        fn(c); c.group.asset_mark()
        for o in c.group.objects: o.hide_render = o.hide_viewport = name != face
    return c


def face_sheet(cols=5, dx=1.3, dz=1.25):
    """every face on its own bare head, in a grid, for checking against the board"""
    cards = []
    for i, (name, fn) in enumerate(FACES.items()):
        c = Card("sheet_" + name, seed=7); head(c); fn(c)
        c.root.location = ((i % cols - (cols - 1) / 2) * dx, 0, -(i // cols) * dz); cards.append(c)
    return cards


# ---------- a flat, evenly lit picture, for the side-by-side ----------
def render_sheet(path, height=3.5, centre=-0.95, res=(720, 1080), x=0.0):
    sc = bpy.context.scene
    def floor(v):
        for m in bpy.data.materials:
            n = m.node_tree.nodes.get("FLOOR") if m.node_tree else None
            if n: n.inputs[0].default_value = v
    floor(1.0)                                             # sheet = the drawn colours only, no scene light
    cam = bpy.data.objects.new("sheet_cam", bpy.data.cameras.new("sheet_cam")); sc.collection.objects.link(cam)
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = height * max(1.0, res[0] / res[1])
    cam.location = (x, -10, centre); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
    sc.world = bpy.data.worlds.new("sheet"); sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = hx4("#8fc8ea")
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam); floor(FLOOR)


def render_lit(path, card, res=(720, 1080)):
    """the same card standing in a scene: sun from the upper left, a ground to throw its shadow on (look skill 3, 4)"""
    from mathutils import Vector
    sc = bpy.context.scene
    zs = [(o.matrix_world @ Vector(v.co)).z for o in card.coll.all_objects if o.type == 'MESH' for v in o.data.vertices]
    card.root.location.z -= min(zs)                        # feet on the ground
    bpy.context.view_layer.update()
    made = []
    def add(name, data, loc):
        o = bpy.data.objects.new(name, data); o.location = loc; sc.collection.objects.link(o); made.append(o); return o
    gm = bpy.data.meshes.new("ground"); gm.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [[0, 1, 2, 3]])
    mat = bpy.data.materials.new("ground"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = hx4("#6fb04a")
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    gm.materials.append(mat); add("ground", gm, (0, 0, 0))
    sun = add("sun", bpy.data.lights.new("sun", 'SUN'), (0, 0, 10)); sun.data.color = hx4('#fff1dc')[:3]; sun.data.energy = 1.6   # look skill 3: day key 1.6 (4.0 washed every colour out through AgX); sun.data.angle = math.radians(1.5)
    sun.rotation_euler = Vector((0.45, 0.55, -0.70)).to_track_quat('-Z', 'Y').to_euler()
    cam = add("cam", bpy.data.cameras.new("cam"), (0.8, -11.5, 1.5)); cam.data.lens = 95
    cam.rotation_euler = (Vector((0, 0, 1.75)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
    sc.world = bpy.data.worlds.new("day"); sc.world.use_nodes = True
    # the lens sees a blue sky, but the fill light it gives is near-white (a blue fill turned the white head grey-blue)
    wn, wl = sc.world.node_tree.nodes, sc.world.node_tree.links
    bg = wn["Background"]; bg.inputs[0].default_value = hx4("#f2f4fb"); bg.inputs[1].default_value = 0.75
    sky = wn.new("ShaderNodeBackground"); sky.inputs[0].default_value = hx4("#5fa8ee")
    lp = wn.new("ShaderNodeLightPath"); mx = wn.new("ShaderNodeMixShader")
    wl.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); wl.new(bg.outputs[0], mx.inputs[1]); wl.new(sky.outputs[0], mx.inputs[2])
    wl.new(mx.outputs[0], wn["World Output"].inputs[0])
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in made: bpy.data.objects.remove(o)
    card.root.location.z = 0


if __name__ == "__main__":
    # blender -b --factory-startup --python toon_bl.py -- <library.blend> <out folder>
    blend, out = sys.argv[sys.argv.index("--") + 1:][:2]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sheet = face_sheet()
    render_sheet(os.path.join(out, "faces.png"), height=2.5, centre=-0.625, res=(1625, 625))
    for c in sheet:
        for o in list(c.coll.all_objects): bpy.data.objects.remove(o)
    card = study()
    render_sheet(os.path.join(out, "study.png"), height=3.9, centre=-1.10)
    render_lit(os.path.join(out, "lit.png"), card)
    card.coll.asset_mark()
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("TOON_OK", len(card.coll.all_objects), "objects,", len(FACES), "faces")

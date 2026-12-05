"""OBJECT: WW1 BRITISH PETROL TIN (2-gallon square tin, the "flimsy" era; the jerrycan proper is 1937+). Batch 2
(containers). No ref video has one: built from real knowledge in the house style (drum.py = the closest finished object).

WHAT A REAL 2-GALLON WW1 PETROL TIN IS (the feature list this file builds):
  - TRUE SIZE: 330 mm wide, 170 mm deep, 380 mm tall (2 imp. gal = 9.1 l, full ~8 kg): one man carries one in each
    hand by the top handle, a lorry carries hundreds in wooden cases, a dump stacks them on the ground.
  - PARTS (7 told-apart parts):
      1 the BODY: one sheet of tinned steel folded round four rounded upright corners (r 10 mm), the side SEAM a
        folded lap up the middle of the left end (u = 0 of the wrap)
      2 two pressed BEADS round the body 55 mm from top and bottom (out 2.5 mm): stiffen the sheet, take the knocks
      3 the BOTTOM and TOP SEAMS: the rolled double seams where the ends are crimped on, a fat lip (out 4 mm, 12 mm
        tall); the top panel sits 5 mm down inside the top seam (water stands there: rust)
      4 the SPOUT: a short neck (r 19 mm) at one end of the top, on a flange
      5 the SCREW CAP: brass, knurled (20 flats), r 24 mm (Pratts-pattern caps were brass)
      6 the HANDLE: a steel wire bail (r 4 mm) arching 70 mm over the top, along the long side
      7 two handle LUGS: folded steel ears spot-soldered to the top, the bail through them
  - SURFACES: body, top, handle, lugs = PAINTED steel (army khaki green, drawn tones by N.L toward the show sun,
    metallic 0: drawn.mat with metalHD_olive as raw paint); cap = bare tarnished brass in drawn tones (#a68a52 / #7f683d / #544429).
  - TONES (2-3): khaki green paint #646747 lit / #4e5236 mid / #343624 shade; faded stencil #bdb18f; bare steel in
    the chips + edges #7a7670; rust #5e3a22 -> #76492b.
  - MARKINGS (real, readable, stencilled cream): front: W broad-arrow D, MOTOR SPIRIT, 2 GALLS, 1917 small; back:
    PETROL, W broad-arrow D. Stencil bridges in the letters, worn through in places (tins rub in their cases).
  - WEAR + DIRT and why: paint CHIPS thick on the four upright corners, the seams and the beads (every knock lands
    there); RUST RUNS down from the chips (rain); rust along the bottom seam (stands in wet mud) and round the top
    panel (water stands inside the seam); mud low on the body. A battered tin: a DENT punched into the front (dropped
    off a lorry onto a corner), the top seam crushed at that corner, far more rust.
  - LINE: a dark olive shell (#23250f) 3 mm = 1 % of the width (corners, seams and beads still read at 3 m), parts 2 mm.
DRAWN LOOK: `python petrol_tin.py` (system python + PIL) re-makes petrol_tin/wrap.png, the mask picture the body reads
(R stencil, G chips, B rust strength); u = metres round the body from the left-end seam, v = z / H."""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
WRAP = os.path.join(HERE, "petrol_tin", "wrap.png")
A, B, H, RC = 0.165, 0.085, 0.38, 0.010          # half width (x), half depth (y), height, corner radius (m)
LIP, BEAD, INSET = 0.004, 0.0025, 0.005
LINE = "#23250f"
TONES = ("#646747", "#4e5236", "#343624"); STENCIL = "#bdb18f"; BARE = "#7a7670"; RUST = ("#5e3a22", "#76492b")      # NO PLASTIC 2026-12-04: duller khaki, faded stencil, brown rust (was orange)
BRASS = ("#a68a52", "#7f683d", "#544429")      # tarnished brass lit / mid / shade (v1 #e9bd62 read candy)
PER = 4 * (A - RC) + 4 * (B - RC) + math.tau * RC     # perimeter of the body (m)
PX = 2000                                              # wrap px per metre round (0.5 mm a px) ... and per metre up
WRAP_W, WRAP_H = int(PER * PX), int(H * PX)


def _ring(a, b, rc, step=0.02, k=4):
    """points round a rounded rectangle, counter-clockwise from the top, starting mid left end (the seam) -> [(x, y, u)]
    u = metres along the base ring (the same u for every offset ring, so the wrap stays put)"""
    pts = []
    corners = [(-a + rc, -b + rc, math.pi), (a - rc, -b + rc, 1.5 * math.pi), (a - rc, b - rc, 0.0), (-a + rc, b - rc, 0.5 * math.pi)]
    ub = [0.0]
    def line(p, q, u0, n):
        for i in range(n): t = i / n; pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, u0 + (q[2] - u0) * t))
    sides = [B - RC, 2 * (A - RC), 2 * (B - RC), 2 * (A - RC), B - RC]     # base-ring lengths: left-lower, front, right, back, left-upper
    arc = math.pi / 2 * RC; u = 0.0
    start = (-a, 0.0, 0.0)
    for ci, (cx, cy, a0) in enumerate(corners):
        p0 = (cx + rc * math.cos(a0), cy + rc * math.sin(a0), u + sides[ci])
        line(start, p0, u, max(1, round(sides[ci] / step))); u += sides[ci]
        for i in range(k):
            t = a0 + math.pi / 2 * i / k; pts.append((cx + rc * math.cos(t), cy + rc * math.sin(t), u + arc * i / k))
        u += arc; t = a0 + math.pi / 2; start = (cx + rc * math.cos(t), cy + rc * math.sin(t), u)
    line(start, (-a, 0.0, PER), u, max(1, round(sides[4] / step)))
    return pts


def _u_front(x):  # u of a point x on the front face (y = -B)
    return (B - RC) + math.pi / 2 * RC + (x + A - RC)


def _u_back(x):
    return (B - RC) + 2 * (A - RC) + 2 * (B - RC) + 3 * math.pi / 2 * RC + (A - RC - x)


def make_wrap(seed=5):
    """the mask picture: R = stencil letters, G = paint chips, B = rust strength (runs fade down from the chips)"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    rnd = random.Random(seed); W, Hh = WRAP_W, WRAP_H
    row = lambda z: int((1 - z / H) * Hh); col = lambda u: int(u * PX)
    st = Image.new("L", (W, Hh), 0); d = ImageDraw.Draw(st)
    f = lambda s: ImageFont.truetype("C:/Windows/Fonts/STENCIL.TTF", s)

    def text(t, size, u, z):
        fn = f(size); bb = d.textbbox((0, 0), t, font=fn)
        d.text((col(u) - (bb[2] - bb[0]) // 2 - bb[0], row(z) - (bb[3] - bb[1]) // 2 - bb[1]), t, font=fn, fill=255)

    def wd(u, z, s):      # W, the War Department broad arrow (shaft + two barbs), D
        text("W", s, u - s * 0.85 / PX, z); text("D", s, u + s * 0.85 / PX, z); x, y = col(u), row(z)
        d.line((x, y - 0.42 * s, x, y + 0.45 * s), fill=255, width=int(s * 0.17))
        for sg in (-1, 1): d.line((x, y - 0.47 * s, x + sg * 0.37 * s, y - 0.02 * s), fill=255, width=int(s * 0.16))
    uf, ub_ = _u_front(0.0), _u_back(0.0)
    wd(uf, 0.285, 88); text("MOTOR SPIRIT", 64, uf, 0.205); text("2 GALLS", 92, uf, 0.135); text("1917", 40, uf, 0.082)
    text("PETROL", 96, ub_, 0.21); wd(ub_, 0.13, 70)
    a = np.asarray(st, dtype=np.float32) / 255
    nz = np.asarray(Image.effect_noise((W // 8, Hh // 8), 60).resize((W, Hh), Image.BICUBIC), dtype=np.float32) / 255
    a *= (nz > 0.17)                                        # worn through where it rubbed in the case
    ch = Image.new("L", (W, Hh), 0); dc = ImageDraw.Draw(ch); rust = Image.new("F", (W, Hh), 0.0); dr = ImageDraw.Draw(rust)
    ucs = [_u_front(-A + RC) - math.pi / 4 * RC, _u_front(A - RC) + math.pi / 4 * RC, _u_back(A - RC) - math.pi / 4 * RC, _u_back(-A + RC) + math.pi / 4 * RC, 0.0, PER]
    spots = []
    for _ in range(170): spots.append((rnd.choice(ucs) + rnd.gauss(0, 0.007), rnd.uniform(0.0, H)))      # the four corners + the seam
    for z0, z1, n in ((0.0, 0.016, 150), (H - 0.016, H, 120), (0.05, 0.06, 70), (H - 0.06, H - 0.05, 70), (0.02, H - 0.02, 45)):
        for _ in range(n): spots.append((rnd.uniform(0, PER), rnd.uniform(z0, z1)))
    for u, z in spots:
        x, y = col(u % PER), row(z); rx, ry = rnd.uniform(2, 10), rnd.uniform(2, 7)
        pts = [(x + rx * math.cos(t) * rnd.uniform(0.6, 1.2), y + ry * math.sin(t) * rnd.uniform(0.6, 1.2)) for t in [i * math.tau / 9 for i in range(9)]]
        dc.polygon(pts, fill=255)
        if rnd.random() < 0.5:                              # a rust run down from the chip
            L = rnd.uniform(30, 200); w = max(2, rx * rnd.uniform(0.3, 0.7)); xx = x
            for k in range(12):
                y0, y1 = y + L * k / 12, y + L * (k + 1) / 12; xn = xx + rnd.uniform(-2, 2)
                dr.line((xx, y0, xn, y1), fill=float(1 - k / 12 * 0.85), width=int(max(1, w * (1 - k / 14)))); xx = xn
        dr.ellipse((x - rx, y - ry, x + rx, y + ry), fill=1.0)
    r = np.asarray(rust, dtype=np.float32)
    zz = (1 - np.arange(Hh)[:, None] / Hh) * H
    foot = np.clip((0.03 - zz) / 0.022, 0, 1) * (1.5 * nz - 0.25)       # the foot stood in the wet: patchy
    r = np.maximum(r, np.clip(foot, 0, 1))
    r = np.asarray(Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255
    g = np.asarray(ch, dtype=np.float32) / 255
    img = np.stack([a, g, np.clip(r, 0, 1)], -1)
    os.makedirs(os.path.dirname(WRAP), exist_ok=True); Image.fromarray((img * 255).astype(np.uint8)).save(WRAP)
    return WRAP


try:
    import bpy, bmesh
    from mathutils import Vector
except ImportError:
    bpy = None

if bpy:
    import importlib
    sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
    sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
    import parts as P
    import cl_lib as CL
    import drawn as D
    from cl_lib import hx, hx4


def _brass():      # drawn brass tones: toon_metal on a 2 cm cap mirrored the sky (read blue-black in the viewport)
    return D.mat("petrol_tin_brass", BRASS, tex="metalHD", metres=0.03, amt=0.2, sat=0.9, split=(0.3, 0.7), spots=("#4c4a30", 60.0, 0.35), ao=0.4)


# NO PLASTIC (user 2026-12-04): faint grit + pitting at the seen size, grime in the beads/seams (AO), blotchy faded paint
GRIT = dict(sat=0.9, grain=[("sandHD", 0.03, 0.12), ("rustHD", 0.08, 0.08)], ao=0.5, ao_col="#1e1a12", ao_dist=0.03)
FADE = ("#5a5d40", 8.0, 0.45, 0.1)


def _paint(name, wear=0.4, wrap=True):
    """painted steel = drawn.mat (3 khaki tones on N.L, no texture: metalHD_olive drew panel lines on the sheet, mud low). wrap: the mask picture's
    stencil / chips / rust go in on the tone (each as the tone x its colour / the lit tone, so they shade with it).
    wear 0..1 = how far the rust reaches. wrap=False (top, handle, lugs): rust patches from noise."""
    m = bpy.data.materials.get(name)
    if m: return m
    if not wrap:
        return D.mat(name, TONES, tex="metalHD_olive", metres=0.45, amt=0.05, **GRIT, spots=(RUST[0], 14.0, 0.12 + 0.3 * wear), layers=[FADE])
    m = D.mat(name, TONES, tex=None, **GRIT, dirt=("#4a3524", 0.0, 0.05, 0.5), layers=[FADE], edges=(BARE, 0.05, 0.45))      # bare steel only on the box's edges
    N, L = m.node_tree.nodes, m.node_tree.links
    ramp = next(n for n in N if n.type == "VALTORGB")
    sc = next(n for n in N if n.type == "VECT_MATH" and n.operation == "SCALE" and n.inputs[0].is_linked and n.inputs[0].links[0].from_node == ramp)
    lit = hx(TONES[0]); tc = N.new("ShaderNodeTexCoord")
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(WRAP, check_existing=True); ti.image.colorspace_settings.name = "Non-Color"
    L.new(tc.outputs["UV"], ti.inputs["Vector"]); sp = N.new("ShaderNodeSeparateColor"); L.new(ti.outputs["Color"], sp.inputs[0])

    def tone(hexc):      # the ramp's tone x (colour / lit tone): the mark shades with the paint
        t = N.new("ShaderNodeVectorMath"); t.operation = "MULTIPLY"; L.new(ramp.outputs["Color"], t.inputs[0])
        t.inputs[1].default_value = tuple(c / l for c, l in zip(hx(hexc), lit)); return t.outputs[0]

    def mr(sock, a, b):
        n = N.new("ShaderNodeMapRange"); n.inputs[1].default_value, n.inputs[2].default_value = a, b; L.new(sock, n.inputs[0]); return n.outputs[0]

    def mix(fac, a, b):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(fac, x.inputs[0]); L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    rust = mix(mr(nz.outputs["Fac"], 0.4, 0.6), tone(RUST[0]), tone(RUST[1]))
    col = ramp.outputs["Color"]
    col = mix(mr(sp.outputs[0], 0.35, 0.6), col, tone(STENCIL))
    col = mix(mr(sp.outputs[1], 0.4, 0.6), col, tone(BARE))
    col = mix(mr(sp.outputs[2], 1 - wear, 1.05 - wear), col, rust)
    L.new(col, sc.inputs[0])
    return m


def _body_mesh(name, dent=None):
    """the body: rounded-rectangle rings up a profile (offset, z): bottom seam lip, beads, top seam lip, top panel set
    down inside. Faces carry the wrap UV (u = metres round / PER, v = z / H). dent = (x on the front, z, depth)."""
    def run(z0, z1, off, step=0.02):
        n = max(1, round(abs(z1 - z0) / step)); return [(off, z0 + (z1 - z0) * i / n) for i in range(1, n + 1)]

    def bump(z, h, o):
        return [(o * s, z + dz) for s, dz in ((0.45, -h), (0.9, -h * 0.5), (1.0, 0.0), (0.9, h * 0.5), (0.45, h))]
    prof = [(LIP * 0.6, 0.0), (LIP, 0.003), (LIP, 0.009), (LIP * 0.5, 0.012), (0.0, 0.014)]
    for zb in (0.055, H - 0.055):
        prof += run(prof[-1][1], zb - 0.008, 0.0); prof += bump(zb, 0.006, BEAD); prof.append((0.0, zb + 0.008))
    prof += run(prof[-1][1], H - 0.014, 0.0)
    prof += [(LIP * 0.5, H - 0.012), (LIP, H - 0.009), (LIP, H - 0.003), (LIP * 0.6, H), (-0.002, H), (-INSET, H - INSET)]
    bm = bmesh.new(); uv = bm.loops.layers.uv.verify(); rings = []
    for off, z in prof:
        rings.append([(bm.verts.new((x, y, z)), u) for x, y, u in _ring(A + off, B + off, RC + off)])
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(n):
            jn = (j + 1) % n; un = r0[jn][1] if jn else PER
            f = bm.faces.new((r0[j][0], r0[jn][0], r1[jn][0], r1[j][0]))
            for l, (u, vv) in zip(f.loops, ((r0[j][1], r0[j][0]), (un, r0[jn][0]), (un, r1[jn][0]), (r1[j][1], r1[j][0]))):
                l[uv].uv = (u / PER, vv.co.z / H)
    bot = bm.faces.new([v for v, _ in reversed(rings[0])]); top = bm.faces.new([v for v, _ in rings[-1]])
    bot.material_index = top.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if dent:
        dx, dz, depth = dent
        for v in bm.verts:
            if v.co.y < -B + 0.02 and abs(v.co.x) < A - 0.004:
                f_ = math.exp(-((v.co.x - dx) ** 2) / (2 * 0.06 ** 2) - ((v.co.z - dz) ** 2) / (2 * 0.06 ** 2)); v.co.y += depth * f_
            if v.co.z > H - 0.03:                          # the top seam crushed in at the corner that hit
                f_ = math.exp(-((v.co.x - A) ** 2 + (v.co.y + B) ** 2) / (2 * 0.05 ** 2)) * (v.co.z - (H - 0.03)) / 0.03
                v.co.z -= 0.012 * f_; v.co.x -= 0.006 * f_; v.co.y += 0.006 * f_
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, None)


def tin(name, loc=(0, 0, 0), yaw=0.0, wear=0.4, dent=None, tilt=0.0, seed=0, handle_up=True):
    """one tin, origin = the middle of its foot. yaw turns it (0 = front, the MOTOR SPIRIT face, to -Y). dent = (x, z,
    depth) on the front or None (a dented tin also gets its top seam crushed at the +x front corner). tilt (rad) leans
    it about X (a carried tin swings). handle_up False = the bail laid flat on the top. -> [objects] (body first)"""
    rnd = random.Random(seed); tag = f"petrol_tin_paint_{int(wear * 100)}"
    body = _body_mesh(name, dent); body.data.materials.append(_paint(tag, wear)); body.data.materials.append(_paint(tag + "_top", wear, wrap=False))
    P.crisp([body], 50)
    pm = _paint(tag + "_top", wear, wrap=False); zt = H - INSET; xs = A - 0.05
    parts = [body]
    parts.append(P.cyl(name + "_flange", 0.026, 0.004, (xs, 0, zt + 0.002), pm, seg=32))
    parts.append(P.cyl(name + "_spout", 0.019, 0.02, (xs, 0, zt + 0.012), pm, seg=32))
    parts.append(P.cyl(name + "_cap", 0.024, 0.02, (xs, 0, zt + 0.03), _brass(), seg=20, rot=(0, 0, rnd.uniform(0, 1))))
    parts.append(P.cyl(name + "_captop", 0.019, 0.004, (xs, 0, zt + 0.041), _brass(), seg=32))
    lx = 0.085
    for sx in (-1, 1):
        parts.append(P.rbox(name + "_lug", (0.014, 0.016, 0.022), (sx * lx, 0, zt + 0.011), pm, bevel=0.01))
    if handle_up: pts = [(-lx, 0, zt + 0.016), (-lx * 0.9, 0, zt + 0.055), (-lx * 0.45, 0, zt + 0.074), (0, 0, zt + 0.078), (lx * 0.45, 0, zt + 0.074), (lx * 0.9, 0, zt + 0.055), (lx, 0, zt + 0.016)]
    else: pts = [(-lx, 0, zt + 0.016), (-lx * 0.9, -0.03, zt + 0.012), (-lx * 0.45, -0.05, zt + 0.008), (0, -0.054, zt + 0.008), (lx * 0.45, -0.05, zt + 0.008), (lx * 0.9, -0.03, zt + 0.012), (lx, 0, zt + 0.016)]
    parts.append(P.tube(name + "_bail", pts, 0.004, pm))
    lines = P.shell([body], LINE, thick=0.003) + P.shell(parts[1:], "#22230f", thick=0.0018)
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.2
    for o in parts + lines: o.parent = root
    root.rotation_euler = (tilt, 0, yaw); root.location = loc
    return parts + lines + [root]


VIEWS = [  # (name, camera, aim, lens)
    ("close", (-0.32, -1.0, 0.62), (0.0, 0.0, 0.2), 35),             # tin A: stencil, beads, seams, chips, rust runs
    ("top", (0.25, -0.42, 0.85), (0.04, 0.0, 0.38), 40),             # A's top: brass cap, spout, bail, lugs, rust ring
    ("in_use", (-0.9, -2.4, 1.25), (0.25, 0.3, 0.3), 30),             # a dump: three on the ground + one at carried height
    ("damaged", (1.15, -0.35, 0.5), (0.7, 0.45, 0.2), 32)]          # tin B: the dent, the crushed corner, heavy rust


def demo():
    """for show.py: A upright (new-ish), B dented + rusted, C turned, D at carried height (handle at a hanging hand, 0.75 m, swinging)"""
    out = tin("tin_A", (0, 0, 0), math.radians(6), wear=0.3, seed=1)
    out += tin("tin_B", (0.7, 0.45, 0), math.radians(-30), wear=0.75, dent=(0.05, 0.19, 0.038), seed=2, handle_up=False)
    out += tin("tin_C", (-0.5, 0.35, 0), math.radians(95), wear=0.5, seed=3)
    out += tin("tin_D", (-0.35, 1.25, 0.30), math.radians(-12), wear=0.45, tilt=math.radians(5), seed=4)
    return out


if __name__ == "__main__" and bpy is None:
    print(make_wrap())

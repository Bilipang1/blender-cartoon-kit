"""OBJECT: TIN BUCKET (WW1 galvanised pail, ~10 l / 2 imp. gal). Batch 2 (containers). No ref video has one: built from
real knowledge (the pressed, hot-dip galvanised pail in every trench: water, slops, bailing, coke for the brazier).

WHAT A REAL WW1 GALVANISED BUCKET IS (the feature list this file builds):
  - TRUE SIZE: 0.28 m across the top, 0.22 m across the foot, 0.27 m tall, sheet ~0.6 mm (drawn 2 mm). Full = ~10 kg,
    carried by the bail at the hip, set down on the floor of the bay.
  - PARTS (6 told-apart parts):
      1 the BODY: one tapered pressed cone, open top, flat bottom set up inside the foot
      2 the ROLLED RIM: the top edge rolled out over a wire (a fat bead, r 5 mm): the widest thing on it
      3 the ROLLED FOOT RING: the bottom seam rolled into a ring (r 4 mm) that stands it off the wet floor
      4 two PRESSED RIBS round the body at 1/3 and 2/3 height (4 mm out): stiffening, they catch the light as two bands
      5 two side LUGS: riveted ear plates under the rim, a round boss with the bail's hole
      6 the BAIL: ONE swept wire (5 mm) hooked through both lugs, a turned WOODEN GRIP (22 mm) on its middle
  - SURFACES: body, lugs, bail = galvanised zinc, dull bare metal: drawn tones by N.L (drawn.mat), metallic 0, no shine,
    metalHD as raw paint (the spangle). Grip = pale worn wood (timberHD). Water = muddy flat colour filling to the wall.
  - TONES (2-3): zinc grey lit #b0b4b0 / mid #8d9290 / shade #5e6462; white-ish OXIDE BLOOM #cdd0c6 in patches (wet
    zinc turns chalky); rust #7a4420 at the foot (the bottom seam stands in the wet, the zinc goes there first).
  - WEAR + DIRT and why: oxide bloom anywhere it stayed wet; rust low at the foot seam; DENTS on the body (dropped,
    kicked down the trench), a dented one has its rim knocked oval and lies tipped over on its side, bail on the ground.
  - LINE: a dark zinc-grey shell (#262a29, 2.5 mm ~1 % of the bucket: still reads at 3 m), bail + grip 1.2 mm.
DRAWN LOOK: drawn.mat (3 tones + texture as raw paint, own colours, emission-floor) on every part; parts.shell line."""
import importlib, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
R0, R1, H = 0.11, 0.137, 0.265          # wall radius at the foot / under the rim bead, wall top (m)
BEAD, FOOT, RIB, WALL = 0.005, 0.004, 0.004, 0.002
RIBS = (0.09, 0.18)
ZINC = ("#878b85", "#6c706a", "#474b47")      # NO PLASTIC 2026-12-04: dull weathered zinc (v2 #9aa09c read clean); v1 #b0b4b0 read white in sun
BLOOM = "#9c9e94"; RUST = "#5e3b23"      # were only in the comment above: bucket() raised NameError when called alone (well.py found it)
WOOD = ("#9c8462", "#7b6548", "#4f3f2c")      # handled, greyed grip (v1 #c9a46e read clean)
LINE, LINE_S = "#262a29", "#2a2620"

import bpy
from mathutils import Matrix
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
import drawn as D; importlib.reload(D)


def wall_r(z):
    """outer wall radius at height z: the taper + the two pressed ribs"""
    r = R0 + (R1 - R0) * z / H
    for zr in RIBS: r += RIB * math.exp(-((z - zr) / 0.007) ** 2)
    return r


def _profile():
    """(r, z): bottom plate underside, foot ring, outer wall, rim bead, inner wall, inner floor"""
    zs = [0.016 + (H - 0.022) * i / 60 for i in range(61)]                # outer wall up to just under the bead
    p = [(0.0, 0.008), (R0 - 0.01, 0.008)]
    p += [(R0 + FOOT * math.cos(t), FOOT + FOOT * math.sin(t)) for t in [math.radians(d) for d in range(-150, 101, 25)]]   # the foot rolled into a ring
    p += [(wall_r(z), z) for z in zs]
    cr = R1 - WALL + BEAD                                               # the rim rolled out over a wire: round the bead to its inner edge
    p += [(cr + BEAD * math.cos(t), H + BEAD * math.sin(t)) for t in [math.radians(-110 + d * 29) for d in range(11)]]
    p += [(wall_r(z) - WALL, z) for z in reversed(zs)]
    p += [(R0 - WALL - 0.002, 0.012), (0.0, 0.012)]
    return p


def mats():
    """NO PLASTIC (user 2026-12-04, "plasticky"): faint pitting grain (no metalHD: its panel lines read as seams), grime in
    the rolled bead + foot seam (AO), dull blotches, bare bright zinc only as broken lines on the top bead."""
    zn = dict(soft=0.14, sat=0.9, grain=[("sandHD", 0.025, 0.12), ("rustHD", 0.08, 0.08)])
    rim = ("#a9aca3", 40.0, 0.5, 0.03, H + BEAD, H - 0.004)
    return dict(
        zinc=D.mat("bucket_zinc", ZINC, **zn, spots=(BLOOM, 14.0, 0.3), dirt=(RUST, 0.0, 0.06, 0.8), ao=0.55, ao_col="#2a2620",
                   layers=[("#787b73", 7.0, 0.45, 0.12), rim]),      # blotchy dull zinc, then the bright rubbed bead
        lug=D.mat("bucket_zinc_lug", ZINC, **zn, spots=(BLOOM, 9.0, 0.25), ao=0.4, ao_col="#2a2620"),      # own origin at z 0: the foot rust would cover it
        wood=D.mat("bucket_wood", WOOD, tex="timberHD", metres=0.2, amt=0.25, soft=0.15, sat=0.9, layers=[("#6a5640", 10.0, 0.5, 0.15)]),      # hand grime
        water=_water())


def _water():
    """muddy water: the flat brown + a darker band at the wall, ONE pale broken sky streak, floating straw + dark bits"""
    m = bpy.data.materials.get("bucket_water")
    if m: return m
    import shell as SH
    m = D.mat("bucket_water", ("#6b5638", "#5e4a30", "#4e3d28"), soft=0.0, sat=1.0,
              spots=[("#2e2418", 60.0, 0.34), ("#a08a58", 50.0, 0.31)]); N, L = m.node_tree.nodes, m.node_tree.links      # dark bits, straw bits
    tc = N.new("ShaderNodeTexCoord"); g = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], g.inputs[0])

    def op(o, a, b=None, c=None):
        n = N.new("ShaderNodeMath"); n.operation = o
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]

    def rng(v, a, b, lo=0.0, hi=1.0):
        n = N.new("ShaderNodeMapRange"); n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, b, lo, hi
        L.new(v, n.inputs[0]); return n.outputs[0]
    dx, dy = op("SUBTRACT", g.outputs["X"], 0.5), op("SUBTRACT", g.outputs["Y"], 0.5)
    rad = op("SQRT", op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dy, dy))); rad = op("MULTIPLY", rad, 2.0)
    SH._over(m, rng(rad, 0.74, 0.86, 0.0, 0.85), "#3a2c1c")      # darker by the wall (the wall's shadow + silt)
    band = op("ABSOLUTE", op("SUBTRACT", op("MULTIPLY_ADD", dy, -0.45, dx), -0.12))      # a slanted line across the surface
    st = op("MULTIPLY", rng(band, 0.016, 0.008), rng(rad, 0.62, 0.55))      # thin, kept off the wall
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; L.new(tc.outputs["Generated"], nz.inputs["Vector"])
    st = op("MULTIPLY", st, rng(nz.outputs["Fac"], 0.48, 0.52))      # broken into dashes
    return SH._over(m, op("MULTIPLY", st, 0.8), "#8c8f86")      # pale sky


def bucket(name, loc=(0, 0, 0), yaw=0.0, bail=0.0, water=None, dents=(), oval=0.0, tipped=False, seed=0):
    """one bucket, origin = the middle of its foot (upright). yaw turns it. bail = the bail's angle from upright (rad,
    toward -y). water = the water's height (m) or None. dents = [(angle deg, z, depth m)]. oval = rim knocked out of
    round (0..0.1). tipped = lies on its side (mouth to -y after yaw), bail on the ground. -> [objects]"""
    M = mats(); rnd = random.Random(seed)
    body = P.lathe(name, _profile(), (0, 0, 0), M["zinc"], seg=72)
    me = body.data
    for v in me.vertices:
        r = v.co.xy.length
        if r < 0.05: continue
        a = math.atan2(v.co.y, v.co.x); k = 0.0
        for ad, zd, dep in dents:
            da = math.atan2(math.sin(a - math.radians(ad)), math.cos(a - math.radians(ad))) * r
            q = (da * da) / (2 * 0.045 ** 2) + ((v.co.z - zd) ** 2) / (2 * 0.04 ** 2)
            k += dep * (math.exp(-q) - 0.45 * math.exp(-q / 3.2)) / 0.55      # the pit + a raised lip round it (it catches the light)
        s = (r - k) / r; v.co.x *= s; v.co.y *= s
        if oval: f = max(0.0, (v.co.z - 0.12) / (H - 0.12)); v.co.x *= 1 + oval * f; v.co.y *= 1 - oval * f
    P.crisp([body], 50)
    parts = [body]
    zp = H - 0.03; xp = wall_r(zp) + 0.012                             # the bail's pivot (through the lug bosses)
    for sx in (-1, 1):
        rl = wall_r(zp)
        parts.append(P.rbox(name + "_lug", (0.004, 0.034, 0.04), (sx * (rl + 0.0035), 0, zp + 0.004), M["lug"], bevel=0.01, rot=(0, sx * math.atan((R1 - R0) / H), 0)))
        parts.append(P.cyl(name + "_boss", 0.008, 0.008, (sx * (rl + 0.009), 0, zp), M["lug"], rot=(0, math.pi / 2, 0), seg=16))
    top = 0.17
    pts = [(-xp + 0.002, 0, zp - 0.002), (-xp - 0.006, 0, zp + 0.02)]
    pts += [(-xp * math.cos(t) * 1.04, 0, zp + top * math.sin(t)) for t in (0.5, 0.95, 1.3)]
    pts += [(-0.045, 0, zp + top), (0.045, 0, zp + top)]
    pts += [(xp * math.cos(t) * 1.04, 0, zp + top * math.sin(t)) for t in (1.3, 0.95, 0.5)]
    pts += [(xp + 0.006, 0, zp + 0.02), (xp - 0.002, 0, zp - 0.002)]

    def swing(p, th):
        y, z = p[1], p[2] - zp
        return (p[0], y * math.cos(th) - z * math.sin(th), zp + y * math.sin(th) + z * math.cos(th))
    a_tip = math.atan2(H - FOOT, (R1 - WALL + 2 * BEAD) - (R0 + FOOT)) if tipped else 0.0      # rim bead + foot ring both on the ground
    if tipped:
        reach = top + 0.011; h = zp * math.cos(a_tip) + (R0 + FOOT) * math.sin(a_tip) - FOOT * math.cos(a_tip)
        bail = math.pi / 2 + math.asin(min(1.0, h / reach)) - a_tip                     # the bail fell till the grip hit the ground
    wire = P.tube(name + "_bail", [swing(p, bail) for p in pts], 0.0025, M["lug"])
    grip = P.cyl(name + "_grip", 0.011, 0.09, (0, 0, 0), M["wood"], seg=20)
    grip.matrix_basis = Matrix.Translation(swing((0, 0, zp + top), bail)) @ Matrix.Rotation(bail, 4, "X") @ Matrix.Rotation(math.pi / 2, 4, "Y")
    parts += [wire, grip]
    if water is not None:
        parts.append(P.cyl(name + "_water", wall_r(water) - WALL + 0.0008, 0.002, (0, 0, water - 0.001), M["water"], seg=72))
    lines = P.shell([body], LINE, thick=0.0025) + P.shell(parts[1:4] + [wire], LINE, thick=0.0012) + P.shell([grip], LINE_S, thick=0.0012)
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.15
    for o in parts + lines: o.parent = root
    if tipped:
        root.rotation_euler = (a_tip, 0, yaw)
        bpy.context.view_layer.update()
        zmin = min((root.matrix_world @ v.co).z for v in body.data.vertices)
        root.location = (loc[0], loc[1], -zmin + 0.001)
    else:
        root.rotation_euler = (0, 0, yaw); root.location = loc
    return parts + lines + [root]


VIEWS = [  # (name, camera, aim, lens)
    ("close", (-0.2, -0.95, 0.5), (0.0, 0.0, 0.2), 35),               # bucket A: rim bead, ribs, foot ring, lugs, bail + grip
    ("top", (0.62, -0.25, 0.85), (0.6, 0.38, 0.17), 38),              # bucket B: muddy water to the wall, the bail laid down
    ("in_use", (-0.8, -2.1, 1.05), (0.25, 0.25, 0.2), 30),            # by the crate: A, B with water, C tipped over
    ("damaged", (0.25, -1.25, 0.45), (-0.55, -0.3, 0.12), 34)]       # bucket C: dents, oval rim, on its side, bail down


def demo():
    """for show.py: A upright bail up, B full of muddy water beside the crate (bail laid back), C dented + tipped over"""
    import crate as C; importlib.reload(C)
    out = bucket("bucket_A", (0, 0, 0), math.radians(8), bail=math.radians(-6), seed=1)
    out += bucket("bucket_B", (0.6, 0.38, 0), math.radians(-20), bail=math.radians(78), water=0.2, dents=((150, 0.13, 0.006),), seed=2)
    out += C.crate("bucket_crate", (0.72, 0.9, 0), math.radians(12))
    out += bucket("bucket_C", (-0.5, -0.25, 0), math.radians(-35), dents=((80, 0.15, 0.03), (20, 0.07, 0.018)), oval=0.05, tipped=True, seed=3)
    return out

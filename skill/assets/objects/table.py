"""OBJECT: WW1 DUGOUT / HQ TABLE + CHAIR. Batch 4 (camp). Refs (crops in table/ref/): the Grave Bell coffin on two
cross-legged trestles (38 s: plain boards, dark own-colour line, legs splayed), its bedside candle (14 s), the Burglar's
spindle-back kitchen chair (24 s: thin parts each with its line, a few flat tones). Built from real WW1 dugout kit.

WHAT A REAL ONE IS (the feature list this file builds):
  TABLE table(): ~1.2 x 0.7 x 0.75 m
  - TOP: four sawn deal planks (0.16-0.18 x 0.028 m) along the length, ~5 mm gaps (the line closes them to dark seams,
    never holes), ends a little ragged; two nail heads per plank over each trestle (dots, no line)
  - TWO SAWHORSE TRESTLES under the ends: a beam across (0.07 x 0.08) + four splayed legs (0.05 x 0.045), a spreader
    batten low on each pair of legs; between the trestles an X BRACE of two diagonal battens at the back (the
    cross-bracing that stops the racking a dugout table gets)
  - WEAR ON THE TOP: KNIFE CUTS (short dark slits, a 5-bar tally), CANDLE WAX (a stub candle stuck in its own puddle, a
    few drips round it, one drip run over the front edge, two old cold puddles), a RING STAIN (a mug's broken brown ring
    + a fainter one overlapping), all flat on the wood (decals 0.6 mm proud)
  - THE MAP pinned flat with four brass drawing pins: a trench map of the Ypres salient (real places, real layout: north
    up): YPRES, ST JULIEN, ZONNEBEKE, PASSCHENDAELE, HOOGE, ZILLEBEKE, WYTSCHAETE, the title SHEET 28 N.W. 1:20,000, a
    grid, roads, the British line in blue and the German line in red round the salient
  CHAIR chair(): a plain kitchen chair, seat 0.45 m up
  - ROUND SEAT (0.4 m) dished in the middle where it is sat on (the dish shades as a worn hollow), paler rubbed patches
  - FOUR TURNED LEGS, a little splayed, an H of stretchers; two BACK POSTS leaning back ~10 deg, a TOP RAIL, five SPINDLES
  - ONE WOBBLY LEG: the front-left leg 16 mm short, a wad of FOLDED PAPER (three layers, one bent over) wedged under it
  WOOD: unpainted deal / pine weathered grey-brown, 3 flat tones + timberHD grain (raw paint); trestle feet muddy; DARKER
  GRIME where hands go: the table's front plank, the chair's top rail and seat edge. LINE: parts.shell, dark grey-brown,
  3 mm (furniture size). Origins: table = floor under its middle, long along x, front (where a man sits) toward -y;
  chair = floor under its seat, front toward -y."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)
import vickers as V

TOP_Z, LEN, DEP, PT = 0.75, 1.2, 0.7, 0.028
LINE = "#2b241c"
DEAL = ("#968c79", "#746b5b", "#49433a")         # NO PLASTIC 2026-12-04: weathered deal, greyer (was #a8957a, clean)
GRIMY = ("#7c7261", "#5f5748", "#3c362d")        # where hands go: darker, oily
LEGW = ("#8c8371", "#6c6455", "#443f36")
WEAR, ADIRT, DAMP = "#b4ac99", "#2a2219", "#5e584b"      # pale worn edge line, grime in the joints, damp low on the legs
GRAIN = [("planksHD", 0.35, 0.12)]
MUD, GRIME, RUB = "#5a4532", "#4e4234", "#b9a88c"
WAX = ("#f0e4c2", "#d8c9a0", "#a8976c")
OLDWAX = ("#bf9a62", "#9f7d48", "#705634")       # cold wax, warm + dirtied (yellowed, dust in it): #d9c799 still read as pale dots
PAPER = ("#e9ddb9", "#d3c49b", "#a99a72")
INK, GRID, BLUE, RED, CUT, STAIN = "#2a2620", "#a3967a", "#2f4f8a", "#b0302a", "#3a2e22", "#5e4a33"
TIMES = r"C:\Windows\Fonts\timesbd.ttf"


def _mats():
    w = dict(grain=GRAIN, edges=(WEAR, 0.04, 0.45), ao_col=ADIRT, ao_dist=0.05, sat=1.0)
    return dict(top=D.mat("table_deal", DEAL, tex="timberHD", metres=0.6, amt=0.3, ao=0.7, layers=[(GRIMY[0], 3.0, 0.3, 0.25)], **w),
                grimy=D.mat("table_grimy", GRIMY, tex="timberHD", metres=0.6, amt=0.3, spots=(GRIME, 6.0, 0.3), ao=0.7, **w),
                leg=D.mat("table_leg", LEGW, tex="timberHD", metres=0.5, amt=0.25, along="Z", dirt=(MUD, 0.0, 0.16, 0.85), ao=0.7,
                          layers=[(DAMP, 4.0, 0.8, 0.3, 0.0, 0.35)], **w),
                seat=D.mat("table_seat", DEAL, tex="timberHD", metres=0.5, amt=0.25, spots=(RUB, 4.0, 0.25), ao=0.6, **w),
                wax=D.mat("table_wax", WAX, soft=0.2), oldwax=D.mat("table_oldwax", OLDWAX, soft=0.2, sat=0.85, spots=("#4e3c26", 220.0, 0.3)), paper=D.mat("table_paper", PAPER, soft=0.05), crease=D.mat("table_crease", ("#6e5f44", "#5e5139", "#463c2b"), soft=0.0),
                ink=D.mat("table_ink", (INK, INK, INK), soft=0.0), grid=D.mat("table_grid", (GRID, GRID, GRID), soft=0.0),
                blue=D.mat("table_blue", (BLUE, BLUE, BLUE), soft=0.0), red=D.mat("table_red", (RED, RED, RED), soft=0.0),
                cut=D.mat("table_cut", (CUT, CUT, CUT), soft=0.0), stain=D.mat("table_stain", (STAIN, STAIN, STAIN), soft=0.0),
                pin=D.mat("table_pin", ("#d8b25a", "#a88436", "#6a5020"), soft=0.1),
                nail=D.mat("table_nail", ("#4a4440", "#3a3430", "#2a2420"), soft=0.05))


def _strut(name, a, b, w, t, m):
    """a sawn batten from point a to point b (w across, t deep) -> object"""
    a, b = Vector(a), Vector(b)
    return P.rbox(name, (w, t, (b - a).length), (a + b) / 2, m, 0.004, (b - a).to_track_quat("Z", "Y").to_euler())


def _rod(name, a, b, r, m, r2=None):
    a, b = Vector(a), Vector(b)
    return P.cyl(name, r, (b - a).length, (a + b) / 2, m, (b - a).to_track_quat("Z", "Y").to_euler(), r2=r2, seg=12)


def _flat(name, bm, m, z=0.0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = P.obj(name, me, m); o.location.z = z; return o


def _strip(bm, a, b, w):
    """a flat strip a -> b (2D points, z 0), w wide"""
    a, b = Vector((*a, 0)), Vector((*b, 0)); n = (b - a).cross(Vector((0, 0, 1))).normalized() * w / 2
    bm.faces.new([bm.verts.new(p) for p in (a - n, b - n, b + n, a + n)])


def _poly(bm, pts, w):
    for p, q in zip(pts, pts[1:]): _strip(bm, p, q, w)


def _ring(bm, c, r0, r1, a0=0.0, a1=math.tau, n=36):
    vs = [(bm.verts.new((c[0] + r * math.cos(a0 + (a1 - a0) * i / n), c[1] + r * math.sin(a0 + (a1 - a0) * i / n), 0)))
          for i in range(n + 1) for r in (r0, r1)]
    for i in range(n): bm.faces.new((vs[2 * i], vs[2 * i + 2], vs[2 * i + 3], vs[2 * i + 1]))


def _blob(name, loc, r, h, m, sx=1.0):
    """a wax drop: a flattened half sphere (h tall) sitting on loc"""
    o = P.lathe(name, [(0, h), (r * 0.55, h * 0.9), (r * 0.85, h * 0.6), (r, 0.0), (0, 0.0)], loc, m, seg=20, scale=(sx, 1, 1))
    return o


def _text(name, body, size, m, loc):
    o = V._text(name, body, size, m, TIMES); o.location = loc; return o


MAP_W, MAP_H = 0.46, 0.34
PLACES = [("YPRES", 0.021, (-0.13, -0.005)), ("ST JULIEN", 0.014, (-0.02, 0.085)), ("ZONNEBEKE", 0.014, (0.125, 0.04)),
          ("PASSCHENDAELE", 0.014, (0.135, 0.125)), ("HOOGE", 0.014, (0.03, -0.03)), ("ZILLEBEKE", 0.014, (-0.03, -0.085)),
          ("WYTSCHAETE", 0.014, (-0.1, -0.14))]
FRONT = [(-0.06, 0.17), (-0.015, 0.11), (0.03, 0.06), (0.06, 0.0), (0.045, -0.06), (0.0, -0.11), (-0.05, -0.15), (-0.09, -0.17)]
ROADS = [[(-0.13, -0.005), (-0.02, 0.07), (0.07, 0.11), (0.13, 0.11)],            # Ypres - St Julien - Passchendaele
         [(-0.13, -0.005), (0.035, -0.012), (0.125, 0.025), (0.22, 0.04)],         # the Menin road out through Hooge, on to Zonnebeke
         [(-0.13, -0.005), (-0.05, -0.07), (-0.1, -0.125)],                        # south to Zillebeke, Wytschaete
         [(-0.23, -0.02), (-0.13, -0.005)]]                                        # in from Poperinghe (off the sheet)


def map_sheet(name, M, c, yaw=0.0):
    """the trench map lying flat, middle at c (x, y, z of the table top), pinned at its corners -> [objects]"""
    out = []; hw, hh = MAP_W / 2, MAP_H / 2
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-hw, -hh, 0), (hw, -hh, 0), (hw, hh, 0), (-hw, hh, 0))])
    out.append(_flat(name + "_paper", bm, M["paper"], 0.0004))
    bm = bmesh.new()
    for i in range(1, 5): x = -hw + i * MAP_W / 5; _strip(bm, (x, -hh + 0.01), (x, hh - 0.01), 0.0012)
    for i in range(1, 4): y = -hh + i * MAP_H / 4; _strip(bm, (-hw + 0.01, y), (hw - 0.01, y), 0.0012)
    _poly(bm, [(-hw + 0.006, -hh + 0.006), (hw - 0.006, -hh + 0.006), (hw - 0.006, hh - 0.006), (-hw + 0.006, hh - 0.006), (-hw + 0.006, -hh + 0.006)], 0.002)
    out.append(_flat(name + "_grid", bm, M["grid"], 0.0007))
    bm = bmesh.new()
    for r in ROADS: _poly(bm, r, 0.0025)
    out.append(_flat(name + "_roads", bm, M["ink"], 0.0008))
    for tag, dx, m in (("blue", 0.012, M["blue"]), ("red", -0.012, M["red"])):     # the two zigzag trench traces; +offset = west: British west, German east
        bm = bmesh.new(); pts = []
        for p, q in zip(FRONT, FRONT[1:]):
            for k in range(6):
                t = k / 6; nrm = Vector((q[1] - p[1], -(q[0] - p[0]))).normalized()
                pts.append((p[0] + (q[0] - p[0]) * t + nrm.x * (dx + (0.004 if k % 2 else -0.004)), p[1] + (q[1] - p[1]) * t + nrm.y * (dx + (0.004 if k % 2 else -0.004))))
        _poly(bm, pts + [FRONT[-1]], 0.003); out.append(_flat(name + "_" + tag, bm, m, 0.0009))
    for nm, s, (x, y) in PLACES:
        out.append(_text(name + "_t", nm, s, M["ink"], (x - (0.035 if nm == "HOOGE" else 0.0), y + 0.012, 0.001)))      # Hooge sat on the line: its name goes west of it
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=12, radius=0.004 if nm == "YPRES" else 0.0028)
        o = _flat(name + "_dot", bm, M["ink"], 0.001); o.location.x, o.location.y = x, y; out.append(o)
    out.append(_text(name + "_title", "SHEET 28 N.W.   1:20,000", 0.014, M["ink"], (-hw + 0.1, hh - 0.022, 0.001)))
    out.append(_text(name + "_n", "N", 0.014, M["ink"], (hw - 0.025, hh - 0.04, 0.001)))
    bm = bmesh.new(); _strip(bm, (hw - 0.025, hh - 0.075), (hw - 0.025, hh - 0.052), 0.0025)
    bm.faces.new([bm.verts.new(p) for p in ((hw - 0.031, hh - 0.056, 0), (hw - 0.019, hh - 0.056, 0), (hw - 0.025, hh - 0.048, 0))])
    out.append(_flat(name + "_arrow", bm, M["ink"], 0.001))
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        out.append(P.cyl(name + "_pin", 0.0055, 0.003, (sx * (hw - 0.012), sy * (hh - 0.012), 0.0019), M["pin"], seg=14))
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.05
    for o in out: o.parent = root
    root.location = c; root.rotation_euler.z = yaw
    return [root] + out


def table(name, loc=(0, 0, 0), yaw=0.0, seed=0, candle=True, dressed=True):
    """the trestle table, origin = the floor under its middle, long along x, front toward -y. dressed = knife cuts,
    wax, ring stain and the map on the top -> [root, parts..., lines...]"""
    random.seed(seed); rnd = random.Random(seed); M = _mats(); wood, small = [], []
    widths = (0.18, 0.165, 0.178, 0.163); gap = (DEP - sum(widths)) / 3; y = -DEP / 2
    for i, w in enumerate(widths):           # i 0 = the front plank: hands, elbows, grime
        wood.append(P.board(name + "_plank", (LEN + rnd.uniform(-0.01, 0.01), w, PT), (rnd.uniform(-0.006, 0.006), y + w / 2, TOP_Z - PT / 2), M["grimy"] if i == 0 else M["top"],
                              rot=(0, 0, rnd.uniform(-0.004, 0.004)), flat=True))      # flat: a tilted plank swallowed the map
        y += w + gap
    bz = TOP_Z - PT - 0.04                  # trestle beam middle (0.08 tall: its top carries the planks)
    nails = bmesh.new()
    for sx in (-1, 1):
        x = sx * 0.43
        wood.append(P.rbox(name + "_beam", (0.07, DEP - 0.04, 0.08), (x, 0, bz), M["leg"], 0.006))
        for sy in (-1, 1):
            a0 = Vector((x - 0.03, sy * 0.27, bz)); a1 = Vector((x + 0.03, sy * 0.27, bz))
            f0 = Vector((x - 0.15, sy * 0.33, 0.0)); f1 = Vector((x + 0.15, sy * 0.33, 0.0))
            wood += [_strut(name + "_leg", a0, f0, 0.05, 0.045, M["leg"]), _strut(name + "_leg", a1, f1, 0.05, 0.045, M["leg"])]
            sp = a0.lerp(f0, 0.62), a1.lerp(f1, 0.62); off = Vector((0, sy * 0.034, 0))
            wood.append(_strut(name + "_spreader", sp[0] + off, sp[1] + off, 0.06, 0.02, M["leg"]))
        y = -DEP / 2
        for w in widths:
            for dy in (-0.045, 0.045):
                bmesh.ops.create_cone(nails, cap_ends=True, segments=8, radius1=0.004, radius2=0.0035, depth=0.002,
                                      matrix=Matrix.Translation((x + rnd.uniform(-0.01, 0.01), y + w / 2 + dy, TOP_Z + 0.0008)))
            y += w + gap
    for k, (za, zb) in enumerate(((0.12, 0.6), (0.6, 0.12))):       # the X brace on the back legs, one batten on the other
        yb = 0.33 * 0.62 + 0.27 * 0.38 + 0.03 + 0.022 * k
        wood.append(_strut(name + "_brace", (-0.43 + 0.1, yb, za), (0.43 - 0.1, yb, zb), 0.06, 0.02, M["leg"]))
    small.append(_flat(name + "_nails", nails, M["nail"]))
    out = wood + small
    if dressed:
        bm = bmesh.new()                    # knife cuts + a five-bar tally near the front edge
        for i in range(9):
            cx, cy = rnd.uniform(-0.52, 0.52), rnd.uniform(-0.31, 0.3); a = rnd.uniform(0, math.pi); L_ = rnd.uniform(0.03, 0.08)
            _strip(bm, (cx - math.cos(a) * L_ / 2, cy - math.sin(a) * L_ / 2), (cx + math.cos(a) * L_ / 2, cy + math.sin(a) * L_ / 2), 0.0018)
        for i in range(4): _strip(bm, (-0.47 + i * 0.012, -0.31), (-0.468 + i * 0.012, -0.27), 0.002)
        _strip(bm, (-0.476, -0.302), (-0.43, -0.278), 0.002)
        out.append(_flat(name + "_cuts", bm, M["cut"], TOP_Z + 0.0006))
        bm = bmesh.new(); _ring(bm, (0.36, -0.17), 0.041, 0.046, 0.4, 0.4 + math.radians(300))
        _ring(bm, (0.395, -0.15), 0.042, 0.0445, 2.0, 2.0 + math.radians(200))
        out.append(_flat(name + "_ring", bm, M["stain"], TOP_Z + 0.0005))
        for i, (x, y_, r) in enumerate(((-0.42, 0.22, 0.028), (0.12, 0.27, 0.02))):        # old cold puddles
            out.append(_blob(name + "_oldwax", (x, y_, TOP_Z), r, 0.003, M["oldwax"], sx=1.3))
    if candle:
        cx, cy = 0.33, 0.15
        out += [_blob(name + "_puddle", (cx, cy, TOP_Z), 0.034, 0.006, M["wax"], 1.15),
                P.cyl(name + "_candle", 0.011, 0.07, (cx, cy, TOP_Z + 0.035), M["wax"], seg=16, r2=0.0105),
                _rod(name + "_wick", (cx, cy, TOP_Z + 0.069), (cx + 0.002, cy, TOP_Z + 0.08), 0.0011, M["nail"])]
        for dx, dy, r in ((0.05, -0.02, 0.008), (-0.045, 0.03, 0.006), (0.03, 0.05, 0.005)):
            out.append(_blob(name + "_drip", (cx + dx, cy + dy, TOP_Z), r, 0.003, M["wax"]))
        for dz, h in ((0.02, 0.012), (0.045, 0.022)):                         # the side runs down the candle
            out.append(_blob(name + "_run", (cx + 0.0105, cy - 0.003, TOP_Z + 0.07 - dz), 0.004, h, M["wax"]))
        fx = -0.08                                                              # a drip run over the front edge
        out += [_blob(name + "_edgedrip", (fx, -DEP / 2 + 0.012, TOP_Z), 0.012, 0.003, M["oldwax"]),
                _rod(name + "_edgerun", (fx, -DEP / 2 - 0.002, TOP_Z - 0.002), (fx + 0.001, -DEP / 2 - 0.002, TOP_Z - 0.02), 0.0022, M["oldwax"], r2=0.003)]
    if dressed: out += map_sheet(name + "_map", M, (-0.04, -0.03, TOP_Z), math.radians(-3))
    lines = P.shell(wood + [o for o in out if o.name.startswith(name + "_candle")], LINE, thick=0.003)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.2
    for o in out + lines:
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler.z = yaw
    return [root] + out + lines


def chair(name, loc=(0, 0, 0), yaw=0.0, wedge=True):
    """the kitchen chair, origin = the floor under the seat, front toward -y. wedge = the front-left leg short and
    packed with folded paper -> [root, parts..., lines...]"""
    M = _mats(); wood, small = [], []
    SZ = 0.44
    seat = P.lathe(name + "_seat", [(0, 0.008), (0.09, 0.009), (0.15, 0.013), (0.185, 0.016), (0.2, 0.012), (0.202, -0.006),
                                    (0.19, -0.012), (0, -0.012)], (0, 0, SZ), M["seat"], seg=36, scale=(1.0, 0.93, 1.0))
    wood.append(seat)
    feet = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            top = Vector((sx * 0.135, sy * 0.125, SZ - 0.01)); foot = Vector((sx * 0.165, sy * 0.155, 0.0))
            if wedge and (sx, sy) == (-1, -1): foot.z = 0.016                     # the short leg
            feet[sx, sy] = (top, foot)
            wood.append(_rod(name + "_leg", foot, top, 0.014, M["leg"], r2=0.018))
    def on(k, t): return feet[k][1].lerp(feet[k][0], t)
    for sx in (-1, 1): wood.append(_rod(name + "_stretch", on((sx, -1), 0.3), on((sx, 1), 0.3), 0.01, M["leg"]))
    wood.append(_rod(name + "_stretch", (on((-1, -1), 0.3) + on((-1, 1), 0.3)) / 2, (on((1, -1), 0.3) + on((1, 1), 0.3)) / 2, 0.009, M["leg"]))
    lean = math.atan2(0.08, 0.46); posts = []
    for sx in (-1, 1):
        a, b = Vector((sx * 0.15, 0.14, SZ)), Vector((sx * 0.165, 0.22, 0.92)); posts.append((a, b))
        wood.append(_rod(name + "_post", a, b, 0.016, M["top"], r2=0.014))
    wood.append(P.rbox(name + "_toprail", (0.38, 0.026, 0.07), (0, 0.213, 0.87), M["grimy"], 0.01, (-lean, 0, 0)))
    for i in range(5):
        x = -0.1 + i * 0.05
        wood.append(_rod(name + "_spindle", (x, 0.135, SZ + 0.01), (x, 0.2, 0.84), 0.0075, M["leg"]))
    if wedge:                                                                    # three layers of folded paper under the short leg
        f = feet[-1, -1][1]
        for k, (h, rot) in enumerate(((0.0025, 0.12), (0.0075, -0.05), (0.0125, 0.2))):
            small.append(P.rbox(name + "_paper", (0.05, 0.036, 0.0045), (f.x - 0.004 + 0.003 * k, f.y + 0.002, h), M["paper"], 0.004, (0, 0, rot)))
        # the top sheet's end folded back UP as a flap (a dog-ear lifted 35 deg) with a dark crease at the bend: the edge-on bend read as nothing
        rz, fa = 0.2, math.radians(35); c0 = Vector((f.x + 0.002, f.y + 0.002, 0.0148)); hx_ = c0 + Vector((0.025 * math.cos(rz), 0.025 * math.sin(rz), 0))
        fc = hx_ + Vector((0.01 * math.cos(fa) * math.cos(rz), 0.01 * math.cos(fa) * math.sin(rz), 0.01 * math.sin(fa)))
        small.append(P.rbox(name + "_paperfold", (0.02, 0.034, 0.0015), tuple(fc), M["paper"], 0.0006, (0, -fa, rz)))
        dz = Vector((-math.sin(rz), math.cos(rz), 0)) * 0.017
        small.append(_rod(name + "_crease", hx_ - dz, hx_ + dz, 0.0011, M["crease"]))
    lines = P.shell(wood + small, LINE, thick=0.0025)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.15
    for o in wood + small + lines: o.parent = root
    root.location = loc; root.rotation_euler.z = yaw
    return [root] + wood + small + lines


VIEWS = [  # (name, camera, aim, lens)  table at the origin (front -y), the chair pulled out at its front
    ("close", (0.0, -0.48, 1.45), (0.04, 0.04, 0.75), 24),          # the top: map, wax, candle, ring, knife cuts
    ("in_use", (-1.9, -2.6, 1.55), (0.0, 0.0, 0.55), 24),            # table + chair pulled out + lantern + telephone, a man's eye
    ("worn", (0.72, -0.98, 0.13), (0.49, -0.63, 0.03), 40)]          # the wedged leg of the chair
OWN_GROUND = False


def demo():
    """for show.py: the dressed table, the chair pulled out at its front turned a little, a lit lantern and the field
    telephone (lid open) on the top"""
    out = table("table", (0, 0, 0)) + chair("chair", (0.28, -0.72, 0), math.radians(160))
    for mod, call in (("lantern", lambda L: L.lantern("table_lantern", (0.47, 0.2, TOP_Z), math.radians(20), lit=True)),
                      ("telephone", lambda T: T.telephone("table_phone", (-0.42, 0.2, TOP_Z), math.radians(12), leads=False))):
        if os.path.exists(os.path.join(HERE, mod + ".py")):
            m = importlib.import_module(mod); importlib.reload(m); out += call(m)
    return out

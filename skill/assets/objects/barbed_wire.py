"""OBJECT: BARBED WIRE + PICKETS (WW1 wire entanglement). Batch 1 (trench kit). No ref video is known to have one: built
from real WW1 knowledge (British/French front 1915-18: screw pickets, plain fences + concertina coils, wiring parties at
night).

WHAT REAL WW1 WIRE IS (the feature list this file builds):
  - SCREW PICKETS: a round iron bar ~19 mm thick, ~1.4 m above the ground, a corkscrew foot (screwed in silently at night,
    no hammering) and the bar bent into EYES (pigtail loops ~5 cm across) at ~0.3 / 0.65 / 1.0 m and one at the top;
    the strands run THROUGH the eyes. Spaced ~3 m. They lean a little, never two the same. A spare lies on the ground
    with its corkscrew foot showing.
  - WOODEN STAKES: a ~7 cm square sawn post, ~1.3 m, the older/cheaper picket; the strands are held to its face by small
    U staples.
  - STRANDS: barbed wire = TWO wires (~2.5 mm) twisted round each other (one twist every ~7 cm), real 2-POINT BARBS every
    ~12 cm: a short piece of wire wound 1.5 turns round the pair, its two cut ends sticking out ~2 cm on opposite sides,
    pointed; each barb at its own angle round the strand. 4 strands per bay through the eyes + one diagonal brace per
    bay; each sags a few cm in the middle (hand-strained, never taut as a rod).
  - CONCERTINA: a coil of the same barbed wire ~0.8 m across, pulled out along the line in front of the fence, sitting
    on the ground a little squashed (its own weight), pegged by a short picket.
  - DAMAGE: a SNAPPED top strand (shell splinter / wire cutters): the two loose ends spring back from the break, curl
    into loose spirals (the twisted wire's spring) and droop toward the ground; the rest of that bay stays strung.
  - RUST: the wire is rust orange-brown all over (weeks in the rain), the iron pickets a darker rust brown with paler
    rust patches (rustHD as raw paint); the wooden stake = weathered grey-brown timber, mud low.
  - LINE: one dark rust-brown ink shell round every swept tube (wire, barb, picket) - ONE tube per bent thing, never
    chained capsules; the line is real size: bold close, a hair far away.
DRAWN LOOK: wire = cl_lib.toon_metal (rough, soft bands), pickets = drawn.mat rust, timber = drawn.mat 3 tones + timberHD; ground = trench.py."""
import importlib, math, os, random, sys
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
import drawn as D; importlib.reload(D)
from cl_lib import hx4, toon_metal, BANDS_SOFT

WIRE_R, PICKET_R = 0.0019, 0.0095          # one of the two twisted wires; the picket bar
LINE = "#2a140a"
WIRE = "#a86a4e"                            # rust orange-brown (blue carried: AgX MHC crushed #9a5430 to #632702)
IRON = "#a07058"                            # older, darker rust on the pickets (#8a5536 came out #592d0b)
IRON_PALE = "#a06848"                       # fresh rust patches
IRON_T = ("#7e5440", "#62402f", "#3e281c")  # drawn pickets: old dark rust (lit, mid, shade)
WOOD = ("#a8916c", "#82694a", "#4e3d2a")    # = duckboard's weathered timber
MUD = "#5e4630"
EYES = (0.3, 0.65, 1.0, 1.36)               # eye heights on a screw picket (last = the top eye)


def _frame(t):
    n = t.cross(Vector((0, 0, 1)))
    if n.length < 1e-4: n = t.cross(Vector((1, 0, 0)))
    n.normalize(); return n, t.cross(n).normalized()


def _curve(name, splines, r, m):
    """one curve object of many POLY splines (pts, radius factor or [factors]) swept by one bevel"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 2; cu.use_fill_caps = True
    for pts, rad in splines:
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for i, (p_, q) in enumerate(zip(sp.points, pts)):
            p_.co = (q[0], q[1], q[2], 1.0); p_.radius = rad[i] if isinstance(rad, (list, tuple)) else rad
    return P.obj(name, cu, m)


def wire_mat():
    m = bpy.data.materials.get("barbed_wire_rust")
    if m: return m
    m = bpy.data.materials.new("barbed_wire_rust"); m.cycles.emission_sampling = "NONE"
    return toon_metal(m, WIRE, bands=BANDS_SOFT, rough=0.55, rim_hex="#c08a68", floor=0.95)      # 0.55: the strands measured #4d2312 against #9a5430


def iron_mat():
    """drawn rust (drawn.mat): toon_metal's cream rim read as a gloss streak down the whole bar = plastic (2026-12-04)"""
    m = bpy.data.materials.get("barbed_wire_iron")
    if m: return m
    return D.mat("barbed_wire_iron", IRON_T, tex="rustHD", metres=0.08, amt=0.35, grain=[("asphaltHD", 0.1, 0.14)], soft=0.15,
                 spots=[(IRON_PALE, 11.0, 0.14), ("#3c2418", 24.0, 0.15)], dirt=(MUD, -0.1, 0.35, 0.85),
                 ao=0.6,      # no edge rim: on a thin bar it took over and read pale salmon at 3 m
                 ao_col="#24160e", ao_dist=0.02, sat=0.9)


def barbed(path, rnd, pitch=0.075, every=0.125, barb=0.02):
    """a twisted pair along a dense polyline + 2-point barbs -> splines for _curve"""
    s = [0.0]
    for a, b in zip(path, path[1:]): s.append(s[-1] + (b - a).length)
    tw = WIRE_R * 1.05; out = []
    for k in (0.0, math.pi):
        pts = []
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); n, b = _frame(t); a = k + math.tau * s[i] / pitch
            pts.append(p + (n * math.cos(a) + b * math.sin(a)) * tw)
        out.append((pts, 1.0))
    d, i = rnd.uniform(0.04, every), 0
    while d < s[-1] - 0.04:
        while s[i + 1] < d: i += 1
        p = path[i].lerp(path[i + 1], (d - s[i]) / max(s[i + 1] - s[i], 1e-6)); t = (path[i + 1] - path[i]).normalized(); n, b = _frame(t)
        a0 = rnd.uniform(0, math.tau); u = n * math.cos(a0) + b * math.sin(a0); w = t.cross(u); rr = WIRE_R * 2.6
        pts = [p + u * barb + t * 0.005]; rad = [0.25]                       # cut tip 1, pointed
        for j in range(13):                                                 # 1.5 turns round the pair
            a = j / 12 * 3 * math.pi; pts.append(p + (u * math.cos(a) + w * math.sin(a)) * rr + t * (0.003 - 0.006 * j / 12)); rad.append(0.85)
        pts.append(p - u * barb - t * 0.005); rad.append(0.25)              # cut tip 2, the other side
        out.append((pts, rad)); d += every * rnd.uniform(0.85, 1.15)
    return out


def span(a, b, sag, step=0.01, wob=0.004, seed=0):
    """dense sagging polyline from a to b"""
    a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / step)); ph = random.Random(seed).uniform(0, 6)
    return [a.lerp(b, t) + Vector((0, wob * math.sin(ph + t * 9), -sag * 4 * t * (1 - t))) for t in (i / n for i in range(n + 1))]


def picket(name, at, lean=(0.0, 0.0), spin=0.0, h=1.36):
    """screw picket standing at `at` (ground point), origin there; -> (obj, world points of the eye centres)"""
    pts, eyes, e, rl = [Vector((0, 0, -0.15))], [], 0.034, 0.026
    for z in EYES:
        z = z * h / 1.36
        pts += [Vector((0, 0, z - 0.04)), Vector((0, 0.004, z - 0.025))]
        for j in range(17):
            a = -math.pi / 2 - math.pi / 2 + j / 16 * math.tau                # round from the shaft side
            pts.append(Vector((0, e + rl * math.cos(a), z + rl * math.sin(a))))
        pts += [Vector((0, 0.004, z + 0.025)), Vector((0, 0, z + 0.04))]; eyes.append(Vector((0, e, z)))
    pts = pts[:-1]                                                            # the top eye is the bar's end
    M = Matrix.Translation(Vector(at)) @ Matrix.Rotation(spin, 4, "Z") @ Matrix.Rotation(lean[0], 4, "X") @ Matrix.Rotation(lean[1], 4, "Y")
    o = _curve(name, [([M @ p for p in pts], 1.0)], PICKET_R, iron_mat())
    return o, [M @ p for p in eyes]


def spare(name, at, yaw):
    """a screw picket lying on the ground: corkscrew foot showing"""
    pts = [Vector((0.05 * math.cos(j / 10 * math.pi), 0.05 * math.sin(j / 10 * math.pi), -0.38 + 0.3 * j / 50)) for j in range(51)]      # 2.5 turns
    pts += [Vector((0, 0, -0.06)), Vector((0, 0, 1.2))]
    for j in range(17):
        a = -math.pi + j / 16 * math.tau; pts.append(Vector((0, 0.034 + 0.026 * math.cos(a), 1.236 + 0.026 * math.sin(a))))
    M = Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Z")
    return _curve(name, [([M @ p for p in pts], 1.0)], PICKET_R, iron_mat())


def curl(start, d, length, turns=2.0, r0=0.07, r1=0.02, droop=0.25, seed=0):
    """a snapped end springing back: runs `length` along d, drooping, then spirals tighter (the wire's spring)"""
    d = Vector(d).normalized(); n, b = _frame(d); out = []; rnd = random.Random(seed); m = int(length / 0.01)
    for i in range(m + 1):
        t = i / m; out.append(Vector(start) + d * length * t * 0.75 - Vector((0, 0, droop * t * t)))
    c0 = out[-1]; k = int(turns * 60)
    for i in range(1, k + 1):
        t = i / k; a = t * turns * math.tau; r = r0 + (r1 - r0) * t
        out.append(c0 + d * (length * 0.25 * t + r * math.sin(a)) + (n * math.sin(a * 0.3) * 0.02) - Vector((0, 0, r * (1 - math.cos(a)) + droop * 0.3 * t)))
    return out


def fence(name, xs, y, ground, seed=4, snapped=1, stake=-1):
    """a line of screw pickets (index `stake` = a wooden post) along x at y, 4 strands through the eyes + a diagonal per bay;
    bay `snapped` has its top strand broken. ground(x, y) -> z. -> objects"""
    rnd = random.Random(seed); objs, posts = [], []
    for i, x in enumerate(xs):
        g = Vector((x, y + rnd.uniform(-0.08, 0.08), ground(x, y)))
        if i == stake:
            h = 1.3; z0 = g.z - 0.1
            o = P.board(name + "_stake", (0.07, 0.07, h + 0.1), (g.x, g.y, z0 + (h + 0.1) / 2), D.mat("barbed_wire_stake", WOOD, tex="timberHD", metres=0.5, amt=0.3, along="Z", dirt=(MUD, -0.5, -0.25, 0.8), ao=0.4),
                        rot=(rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04), rnd.uniform(-0.3, 0.3)))
            bpy.context.view_layer.update(); M = o.matrix_world       # a board's origin = its centre
            eyes = [M @ Vector((0, 0.04, z - (h + 0.1) / 2 + 0.1)) for z in (0.3, 0.65, 1.0, 1.24)]
            for j, z in enumerate((0.3, 0.65, 1.0, 1.24)):      # U staples holding each strand to the post face
                zl = z - (h + 0.1) / 2 + 0.1
                objs.append(P.tube(f"{name}_staple{j}", [M @ Vector((-0.012, 0.035, zl)), M @ Vector((-0.011, 0.046, zl)), M @ Vector((0, 0.049, zl + 0.002)),
                                                         M @ Vector((0.011, 0.046, zl)), M @ Vector((0.012, 0.035, zl))], 0.0022, iron_mat()))
            objs.append(o); posts.append(eyes); continue
        o, eyes = picket(f"{name}_picket{i}", g, (rnd.uniform(-0.06, 0.06), rnd.uniform(-0.05, 0.05)), rnd.uniform(-0.25, 0.25))
        objs.append(o); posts.append(eyes)
    spl = []
    for i in range(len(xs) - 1):
        A, B = posts[i], posts[i + 1]
        for k in range(4):
            if i == snapped and k == 3:                                         # the break: two ends spring back and curl
                L_ = (B[k] - A[k]).length
                spl += barbed(curl(A[k], B[k] - A[k], L_ * 0.42, 2.2, 0.13, 0.04, 0.32, seed=1), rnd)
                spl += barbed(curl(B[k], A[k] - B[k], L_ * 0.25, 1.6, 0.11, 0.035, 0.55, seed=2), rnd)
                continue
            spl += barbed(span(A[k], B[k], rnd.uniform(0.03, 0.07) + 0.01 * k, seed=i * 7 + k), rnd)
        spl += barbed(span(A[3], B[0], 0.05, seed=i), rnd)                       # the diagonal brace, top to bottom
    w = _curve(name + "_wire", spl, WIRE_R, wire_mat())
    return objs + [w]


def concertina(name, x0, x1, y, ground, R=0.4, coils=42, seed=5):
    """a coil pulled out along x, resting on the ground, squashed by its own weight -> [wire, peg]"""
    rnd = random.Random(seed); pts = []; n = int(coils * 2.6 * R * math.pi / 0.012)
    for i in range(n + 1):
        t = i / n; a = t * coils * math.tau; x = x0 + (x1 - x0) * t + 0.03 * math.sin(a * 0.5 + 1)
        r = R * (1 + 0.06 * math.sin(t * 23 + seed))                           # the coils never quite round
        x += 0.3 * R * math.sin(a) * (1 if int(t * coils) % 2 == 0 else -1)      # neighbour coils lean opposite ways (the clips): a crossing mesh, not hanging loops
        pts.append(Vector((x, y + r * math.cos(a), ground(x, y) + 0.85 * r + 0.85 * r * math.sin(a) + 0.008)))      # -0.02 buried the bottom arcs: the loops read cut off
    w = _curve(name + "_wire", barbed(pts, rnd, every=0.14), WIRE_R, wire_mat())
    xp = (x0 + x1) / 2 + 0.35; g = Vector((xp, y + R * 0.95, ground(xp, y + R * 0.95)))
    peg, _ = picket(name + "_peg", g, (0.12, 0.0), 0.0, h=0.62)
    return [w, peg]


VIEWS = [  # (name, camera, aim, lens)  fence along x at y 3.0, concertina at y 3.9, parapet sandbags at y 1.36
    ("close", (-2.55, 2.45, 0.78), (-2.85, 3.05, 0.66), 34),          # one picket's eyes + strands at arm's length: twist, barbs, rust
    ("in_use", (-0.6, 0.55, 0.95), (0.6, 4.2, 0.25), 22),             # a man on the fire step looking over the parapet at the wire
    ("damaged", (1.45, 0.95, 1.45), (1.45, 3.0, 0.95), 22),           # the snapped top strand of bay x 0..2.9 curling back
    ("coil", (3.2, 5.9, 1.3), (1.4, 3.6, 0.25), 26)]                  # from the enemy side: the concertina, the spare picket's corkscrew, the fence
OWN_GROUND = True


def demo():
    """for show.py: the trench bay (trench.ground + 2 courses of sandbags on the parapet), a picket fence of 4 bays in
    front (one a wooden stake, one bay snapped), a concertina coil in front of it, a spare picket on the ground"""
    T = importlib.import_module("trench"); importlib.reload(T)
    g = T.ground("trench_ground", -4.0, 4.0, None); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()

    def ground(x, y):
        hp, _ = T._cast(dg, (x, y, 3.0), (0, 0, -1)); return hp.z if hp is not None else 0.0
    out = [g]
    SB = importlib.import_module("sandbag"); importlib.reload(SB)
    out += SB.wall("bwp", -2.6, 1.4, 1.36, courses=2, z0=0.33, seed=11, earth=False, torn=0, grass=False, marked=0.15)
    out += fence("barbed", [-5.6, -2.8, 0.0, 2.9, 5.7], 3.0, ground, snapped=2, stake=3)
    out += concertina("barbed_coil", -4.5, 4.5, 3.95, ground)
    zs = max(ground(1.0 + dx, 3.45) for dx in (-0.7, 0, 0.7))      # between the fence and the coil: seen over the parapet; the corkscrew props the foot end up, half sunk in the mud
    out.append(spare("barbed_spare", (1.6, 3.45, zs + 0.03), math.radians(8)))
    cv = [o for o in out if o.type == "CURVE"]
    out += P.shell([o for o in cv if "wire" in o.name], LINE, thick=0.0012)
    out += P.shell([o for o in cv if "wire" not in o.name], LINE, thick=0.002)
    out += P.shell([o for o in out if o.name.startswith("barbed_stake")], "#2e2116", thick=0.003)
    out += P.shell([g], T.LINE, thick=0.012)
    return out

"""OBJECT: WW1 BRITISH ARMY STRETCHER (the pattern the RAMC bearers carried up every communication trench: two ash
poles, a canvas bed, two jointed steel traverses, four iron feet). Batch 4 (camp / aid post). Built from real-world
knowledge in the house style (no ref has one); drawing treatment = tent.py canvas + table.py wood.

WHAT A REAL ONE IS (the feature list this file builds):
  - TRUE SIZE: 2.29 m long over the handles, 0.57 m wide over the poles, the bed 1.84 m x ~0.45 m; it stands on its
    feet with the poles ~0.15 m off the ground (a bearer lifts it from a crouch).
  - PARTS (10 told-apart parts):
      1 two POLES: round ash, ~44 mm across, dark varnished brown
      2 the HANDLES: each pole end turned down to a 34 mm grip behind a turned COLLAR (bead); the grips worn PALE by
        hands, the varnish gone
      3 the CANVAS BED: heavy khaki duck, SAGS in the middle between the poles (most in the middle, less at the ends
        and over the traverses), a little rippled between the lacing points; MUD patches, one dark old STAIN
      4 the HEMS: the canvas doubled along both sides and at both ends, a shade darker band
      5 EYELETS: dark iron grommets along both long hems every 8 cm
      6 the LACING: a hemp cord through each eyelet, over the top of the pole, round its outside, under and back up
        through the gap to the next eyelet (one long spiral per side)
      7 two TRAVERSES: flat steel bars on edge across under the poles, each JOINTED in the middle (a hinge knuckle +
        rivet) so the poles can come together; hung from the poles on
      8 BRACKETS: a clamp band round the pole + a lug down to the traverse's pivot pin (bolt heads)
      9 four FEET: round iron stirrups (two legs down from a plate under the pole, a runner along the ground), the
        runners muddy
     10 FOLDED (folded=True): poles pushed together, the traverses broken at the knee hanging out under them, the
        canvas gathered into a bundle on top, two leather STRAPS buckled round it
  - SURFACES + TONES: canvas khaki #c4b27f / #9d8b5e / #6a5c3c (canvasHD raw paint), hem #a8955f.., mud #6b5434,
    stain #5a2e22 (old blood gone brown); poles #a7774a / #82593a / #523726 (timberHD, grain along), grips
    #d6b98a / #b3966a / #7a6446; iron PAINTED black-grey #5d5f5c / #454744 / #2b2c2b (drawn tones, metallic 0, the
    pack's PAINTED-metal rule) with rust chips #8a5a34; cord #cdbd94..; strap leather #8a5a34..; blanket = bunk.py
    army grey wool + its dark stripe.
  - LINE: parts.shell in a very dark shade of each part's own colour: 3 mm round poles / canvas / blanket, 2 mm
    round iron, 1.5 mm round the cord.
IN USE (demo): in the trench of trench.py (ground() used as it is): one open on the floor with a folded grey blanket
at the head end; one folded closed, leaning on the rear wall.
Origin = the ground under the middle, long along x, across y, up z."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
import drawn as D; importlib.reload(D)

PY, PZ, PR = 0.27, 0.148, 0.022          # pole centre across, pole axis height, pole radius
HX, GX = 1.145, 0.975                    # handle end, collar (grip starts) along x
CX = 0.92                                # canvas half length
YE = PY - 0.045                          # canvas edge across (the lacing gap)
TX, FX = 0.56, 0.68                      # traverses, feet along x
FY = 0.045                               # folded: pole centre across
BZ = PZ - 0.07                           # traverse pivot height
SAG = 0.055
SP = 0.08                                # lacing spacing
CANVAS = ("#ab9d77", "#887b57", "#5c5139"); HEM = ("#978862", "#766a4a", "#4f4631")      # used, faded: v1 #c4b27f read as clean plastic; MUD = "#6b5434"
STAIN = ("#7a5236", "#664430", "#4a3222"); FRINGE = ("#97805a", "#7a6548", "#55462f")      # old blood gone rust-brown, mid-dark (the near-black #5a3a2a blob read as a HOLE) + a lighter dried tide-mark fringe
WOOD = ("#8e6c4c", "#6d5239", "#463425"); GRIP = ("#ab9070", "#8a7154", "#5c4a36")      # duller: v1 #a7774a orange, #d6b98a bare-new grips
IRON = ("#5d5f5c", "#454744", "#2b2c2b"); RUST = "#8a5a34"
CORD = ("#ab9d7a", "#8a7d5e", "#5c5240")      # duller: v1 #cdbd94 bright new; STRAP = ("#8a5a34", "#6b4426", "#45301c")
BLANKET = ("#77736a", "#5b5850", "#3e3c38"); STRIPE = ("#4a4038", "#3a322c", "#28221e")      # = bunk.py
L_CANVAS, L_WOOD, L_IRON, L_CORD, L_BLANKET = "#3a3020", "#2e2015", "#262826", "#4a4030", "#2a2a2a"


def _mats():
    cv = dict(tex="canvasHD", metres=0.07, amt=0.36, grain=[("plasterHD", 0.6, 0.18)], spots=(MUD, 3.0, 0.2), sat=0.9,
              layers=[("#94866a", 2.5, 0.5, 0.2), ("#76644a", 5.0, 0.3, 0.12)], ao=0.75, ao_col="#3a2c1c", ao_dist=0.06)      # weave, greyed + grimy patches, dark along the poles/lacing
    wool = dict(tex="strawHD", metres=0.12, amt=0.22, grain=[("plasterHD", 0.4, 0.12)], soft=0.2, ao=0.3, ao_col="#2c2620", ao_dist=0.03, sat=1.0)      # high AO read stiff/padded
    return dict(canvas=D.mat("stretcher_canvas", CANVAS, **cv),
                hem=D.mat("stretcher_hem", HEM, **cv),
                stain=D.mat("stretcher_stain", STAIN, **dict(cv, spots=None, layers=[("#6c4630", 4.0, 0.4, 0.2)])),      # the canvas weave shows through
                fringe=D.mat("stretcher_fringe", FRINGE, **dict(cv, spots=None, layers=None)),
                wood=D.mat("stretcher_wood", WOOD, tex="timberHD", metres=0.3, amt=0.35, ao=0.5, ao_col="#2a1e14", sat=0.9, layers=[("#6e5640", 4.0, 0.3, 0.2)]),
                grip=D.mat("stretcher_grip", GRIP, tex="timberHD", metres=0.2, amt=0.3, sat=0.9, layers=[("#7a6248", 5.0, 0.45, 0.15)]),      # hand-greased dark patches
                iron=D.mat("stretcher_iron", IRON, soft=0.1, spots=(RUST, 9.0, 0.12), dirt=(MUD, 0.0, 0.05, 0.85)),
                cord_dark=D.mat("stretcher_cord_dark", ("#6e6450", "#58503f", "#3e382c"), tex="canvasHD", metres=0.04, amt=0.25, soft=0.1, sat=0.9),      # folded: pale loops round the poles read as ladder rungs
                cord=D.mat("stretcher_cord", CORD, tex="canvasHD", metres=0.04, amt=0.25, soft=0.1, sat=0.9, layers=[("#9a8a68", 6.0, 0.4, 0.2)]),
                strap=D.mat("stretcher_strap", STRAP, tex="leatherHD", metres=0.08, amt=0.25, soft=0.1, sat=0.9),
                blanket=D.mat("stretcher_blanket", BLANKET, **wool, layers=[("#6a6356", 3.0, 0.35, 0.2)]),
                stripe=D.mat("stretcher_stripe", STRIPE, **wool))


def _open(x, u):
    """the open bed: sags most mid-span, less at the hemmed ends and over the traverses, scallops between lacings"""
    y = u * YE; ax = abs(x)
    ex = 0.35 + 0.65 * max(0.0, math.cos(math.pi / 2 * ax / CX)) ** 0.7
    ex *= 1 - 0.3 * math.exp(-((ax - TX) / 0.08) ** 2)
    z = PZ + 0.004 - SAG * ex * (1 - u * u)
    z += 0.004 * math.cos(math.tau * (x + CX) / SP) * abs(u) ** 4              # pulled up at each lacing point
    z += 0.004 * noise.noise(Vector((x * 3, y * 3, 0.7)))
    return Vector((x, y, z))


def _folded(x, u):
    """the folded bed: gathered into a bundle on top of the two poles, pleats running along it"""
    phi = math.radians(90 - u * 115)
    rx, rz = 0.072 + 0.006 * noise.noise(Vector((x * 2, 1.3, 0))), 0.05
    r = 1 + 0.09 * math.sin(phi * 7 + x * 3) + 0.12 * noise.noise(Vector((x * 3.5, phi * 0.8, 2.1))) + 0.06 * math.sin(x * 11 + phi * 2)      # pleats + bunched lumps
    r = 1 + (r - 1) * (1 - 0.8 * math.exp(-((abs(x) - 0.4) / 0.05) ** 2)) - 0.18 * math.exp(-((abs(x) - 0.4) / 0.04) ** 2)      # the straps pull it in
    return Vector((x, rx * r * math.cos(phi), PZ + 0.065 + rz * r * math.sin(phi)))


def _normal(fn, x, u):
    a = fn(x + 0.005, u) - fn(x - 0.005, u); b = fn(x, u + 0.01) - fn(x, u - 0.01)
    return a.cross(b).normalized()


def _sheet(name, fn, xs, us, m, off=0.0, thick=0.0):
    """a grid over (x, u) on the bed surface, lifted `off` along its normal; thick > 0 = a closed slab (the line needs it)"""
    bm = bmesh.new()
    vs = [[bm.verts.new(fn(x, u) + _normal(fn, x, u) * off) for u in us] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(us) - 1): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    if thick:
        bm.normal_update(); r = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, m)


def _lin(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]


def _stain(name, fn, m, c=(0.05, 0.12), r=0.07, seed=4, off=0.0065):
    """an old stain soaked into the bed: an irregular blob in (x, u) lying `off` proud, its edge ragged (low lobes +
    fine wicking along the weave)"""
    rnd = random.Random(seed); k = [rnd.uniform(0.5, 1.2) for _ in range(9)]; ph = [rnd.uniform(0, math.tau) for _ in range(9)]
    bm = bmesh.new(); ctr = bm.verts.new(fn(c[0], c[1]) + _normal(fn, c[0], c[1]) * off); ring = []
    for i in range(72):
        a = math.tau * i / 72
        f = 1 + sum(k[j] * math.cos(j * a + ph[j]) for j in range(1, 4)) * 0.13 + sum(k[j] * math.cos(j * a + ph[j]) for j in range(5, 9)) * 0.045
        f += 0.06 * noise.noise(Vector((math.cos(a) * 4, math.sin(a) * 4, seed)))
        x, u = c[0] + math.cos(a) * r * 1.3 * f, c[1] + math.sin(a) * r * f / YE
        ring.append(bm.verts.new(fn(x, u) + _normal(fn, x, u) * off))
    for i in range(72): bm.faces.new((ctr, ring[i], ring[(i + 1) % 72]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return P.obj(name, me, m)


def _rod(name, a, b, r, m, seg=12):
    a, b = Vector(a), Vector(b)
    return P.cyl(name, r, (b - a).length, (a + b) / 2, m, (b - a).to_track_quat("Z", "Y").to_euler(), seg=seg)


def _bar(name, a, b, m, w=0.025, t=0.008):
    """a flat steel bar on edge from a to b"""
    a, b = Vector(a), Vector(b)
    return P.rbox(name, (t, w, (b - a).length), (a + b) / 2, m, 0.12, (b - a).to_track_quat("Z", "Y").to_euler())


def _pole(name, y, M):
    rot = (0, math.pi / 2, 0)
    body = P.lathe(name, [(0, -GX + 0.005), (0.02, -GX), (0.026, -GX + 0.008), (0.027, -GX + 0.018), (0.024, -GX + 0.03), (PR, -GX + 0.045),
                          (PR, GX - 0.045), (0.024, GX - 0.03), (0.027, GX - 0.018), (0.026, GX - 0.008), (0.02, GX), (0, GX - 0.005)],
                   (0, y, PZ), M["wood"], seg=20, rot=rot)
    grips = []
    for s in (-1, 1):
        g = P.lathe(f"{name}_grip", [(0, 0), (0.019, 0), (0.017, 0.015), (0.017, 0.14), (0.0175, 0.16), (0.012, 0.17), (0, 0.17)],
                    (s * (GX - 0.002), y, PZ), M["grip"], seg=16, rot=(0, s * math.pi / 2, 0))
        grips.append(g)
    return [body] + grips


def _lacing(name, side, py, fn, M, mc):
    """one cord per side: eyelet -> over the pole -> round its outside -> under -> up through the gap -> next eyelet"""
    xs = [-CX + 0.04 + SP * i for i in range(int((2 * CX - 0.08) / SP) + 1)]
    u_edge = side * 0.985; pts, eyes = [], []
    for i, x in enumerate(xs):
        n = _normal(fn, x, u_edge); e = fn(x, u_edge) + n * 0.006; eyes.append((e, n))
        pts.append(e)
        if i == len(xs) - 1: break
        for k, a in enumerate((120, 80, 30, -20, -70, -120, -160)):
            ar = math.radians(a); xx = x + SP * (k + 1) / 9
            pts.append(Vector((xx, side * (py + math.cos(ar) * (PR + 0.004)), PZ + math.sin(ar) * (PR + 0.004))))      # a 0 = outward, 90 = up
        pts.append(fn(x + SP * 0.9, u_edge) - _normal(fn, x + SP * 0.9, u_edge) * 0.004)
    cord = P.tube(name, pts, 0.0028, mc)
    eyelets = [P.cyl(f"{name}_eye", 0.0075, 0.003, e, M["iron"], n.to_track_quat("Z", "Y").to_euler(), seg=12) for e, n in eyes]
    return cord, eyelets


def _foot(name, x, y, M):
    z0 = 0.009
    pts = [Vector((x - 0.055, y, PZ - PR + 0.004)), Vector((x - 0.052, y, 0.06)), Vector((x - 0.04, y, z0 + 0.004)),
           Vector((x - 0.015, y, z0)), Vector((x + 0.015, y, z0)), Vector((x + 0.04, y, z0 + 0.004)), Vector((x + 0.052, y, 0.06)), Vector((x + 0.055, y, PZ - PR + 0.004))]
    st = P.tube(name, pts, 0.0085, M["iron"])
    plate = P.rbox(name + "_plate", (0.15, 0.03, 0.006), (x, y, PZ - PR - 0.001), M["iron"], 0.3)
    bolts = [P.cyl(name + "_bolt", 0.0055, 0.006, (x + d, y, PZ - PR - 0.006), M["iron"], seg=8) for d in (-0.035, 0.035)]
    return [st, plate] + bolts


def _bracket(name, x, y, side, M):
    """clamp band round the pole + a lug down to the traverse pivot; the pin's bolt head"""
    band = P.lathe(name, [(PR + 0.0005, -0.012), (PR + 0.0035, -0.01), (PR + 0.0035, 0.01), (PR + 0.0005, 0.012)], (x, y, PZ), M["iron"], seg=20, rot=(0, math.pi / 2, 0))
    lug = P.rbox(name + "_lug", (0.006, 0.03, PZ - BZ + 0.01), (x + 0.008, y, (PZ + BZ) / 2 - 0.012), M["iron"], 0.3)
    pin = _rod(name + "_pin", (x + 0.014, y, BZ), (x - 0.008, y, BZ), 0.006, M["iron"], seg=10)
    return [band, lug, pin]


def stretcher(name="stretcher", folded=False, loc=(0, 0, 0), rot=(0, 0, 0), blanket=True, seed=0):
    """the stretcher, origin = the ground under its middle, long along x. folded = poles together, traverses broken,
    canvas bundled + strapped (stand it / lean it with rot). -> [root, parts..., lines...]"""
    M = _mats(); py = FY if folded else PY; fn = _folded if folded else _open
    wood, canvas, iron, small = [], [], [], []
    for s in (-1, 1): wood += _pole(f"{name}_pole{'LR'[s > 0]}", s * py, M)
    xs = _lin(-CX, CX, 92); us = _lin(-1.0, 1.0, 40)
    canvas.append(_sheet(name + "_canvas", fn, xs, us, M["canvas"], thick=0.004))
    for s in (-1, 1):      # hems: along both sides and across both ends
        canvas.append(_sheet(name + "_hem", fn, xs, _lin(0.86 * s, 0.995 * s, 3)[::s], M["hem"], off=0.0055, thick=0.0015))
        canvas.append(_sheet(name + "_hemend", fn, _lin(s * (CX - 0.05), s * (CX - 0.002), 3)[::s], _lin(-0.86, 0.86, 30), M["hem"], off=0.0055, thick=0.0015))
    if not folded:      # folded: inside the bundle. Fringe ring under, the stain over it
        small.append(_stain(name + "_stainfringe", fn, M["fringe"], r=0.082, seed=seed + 4, off=0.006))
        small.append(_stain(name + "_stain", fn, M["stain"], r=0.066, seed=seed + 4, off=0.0066))
    cords = []
    for s in (-1, 1):
        c, eyes = _lacing(f"{name}_lace{'LR'[s > 0]}", s, py, fn, M, M["cord_dark"] if folded else M["cord"]); cords.append(c); small += eyes
    for sx in (-1, 1):
        for s in (-1, 1): iron += _foot(f"{name}_foot", sx * FX, s * py, M) + _bracket(f"{name}_brk", sx * TX, s * py, s, M)
        x = sx * TX - 0.004
        if folded:
            knee = Vector((x, 0, BZ - math.sqrt(PY ** 2 - FY ** 2)))
            for s in (-1, 1): iron.append(_bar(f"{name}_trav", (x, s * FY, BZ), knee, M["iron"]))
        else:
            knee = Vector((x, 0, BZ))
            for s in (-1, 1): iron.append(_bar(f"{name}_trav", (x, s * PY, BZ), knee, M["iron"]))
            iron.append(P.rbox(f"{name}_hplate", (0.006, 0.034, 0.07), (x - 0.007, 0, BZ), M["iron"], 0.3))
        iron.append(_rod(f"{name}_knuckle", knee + Vector((0.02, 0, 0)), knee - Vector((0.02, 0, 0)), 0.0095, M["iron"], seg=12))
        iron.append(_rod(f"{name}_rivet", knee + Vector((0.026, 0, 0)), knee - Vector((0.026, 0, 0)), 0.005, M["iron"], seg=8))
    straps = []
    if folded:      # two leather straps buckled round the bundle and the poles
        for sx in (-1, 1):
            x = sx * 0.4; hull = []
            for a in range(0, 360, 20):
                ar = math.radians(a); y, z = 0.072 * math.cos(ar), PZ + 0.065 + 0.052 * math.sin(ar)
                if math.sin(ar) < -0.3: z = PZ - PR - 0.008 + 0.006 * abs(math.cos(ar)); y = (FY + PR + 0.006) * math.copysign(min(1.0, abs(math.cos(ar)) * 1.6), math.cos(ar))
                hull.append(Vector((x, y, z)))
            hull.append(hull[0])
            straps.append(P.tube(f"{name}_strap", hull, 0.006, M["strap"]))
            iron.append(P.rbox(f"{name}_buckle", (0.022, 0.006, 0.03), (x, 0.075, PZ + 0.065), M["iron"], 0.3))
    if blanket and not folded:
        small += _blanket(name + "_blanket", M)
    lines = (P.shell(wood, L_WOOD, thick=0.003) + P.shell(canvas[:1], L_CANVAS, thick=0.003) + P.shell(iron, L_IRON, thick=0.002)
             + P.shell(cords + straps, L_CORD, thick=0.0015) + P.shell([o for o in small if "blanket" in o.name], L_BLANKET, thick=0.003))
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.3
    out = wood + canvas + iron + cords + straps + small
    for o in out + lines: o.parent = root
    root.location = loc; root.rotation_euler = rot
    return [root] + out + lines


def _blanket(name, M, x0=0.36, x1=0.86, w=0.2, h=0.035):
    """a grey army blanket at the head end, DRAPED (a pad read stiff): the under layer follows the canvas sag across,
    over the +y pole and falls down its outside in soft folds; the top layer = the blanket folded back over itself,
    lying lumpy in the sag. Each a thin solidified sheet."""
    out = []
    NU, NV, R = 36, 72, PR + 0.014

    def section(x, k, y0, y1, lift):
        pts = [(y0 + (y1 - y0) * i / 30, _open(x, (y0 + (y1 - y0) * i / 30) / YE).z + lift) for i in range(31)]
        if k == 0:      # up over the pole and down its outside
            pts += [(PY + R * math.cos(math.radians(a)), PZ + R * math.sin(math.radians(a))) for a in range(140, -11, -10)]
            hang = 0.075 + 0.035 * noise.noise(Vector((x * 4, 0.3, 1.7)))
            ye, ze = pts[-1]; pts += [(ye + 0.012 * t * t, ze - hang * t) for t in (i / 8 for i in range(1, 9))]
        L = [0.0]
        for p, q in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        res, j = [], 0
        for i in range(NV + 1):      # resample by arc length: even quads round the pole
            s = L[-1] * i / NV
            while j < len(L) - 2 and L[j + 1] < s: j += 1
            f = (s - L[j]) / max(L[j + 1] - L[j], 1e-9); p, q = pts[j], pts[j + 1]
            res.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, s / L[-1]))
        return res

    for k, (a, b, y0, y1, lift) in enumerate(((x0, x1, -w - 0.02, YE - 0.01, 0.006), (x0 + 0.025, x1 - 0.035, -w + 0.01, 0.1, 0.016))):
        bm = bmesh.new(); grid = []
        for i in range(NU + 1):
            x = a + (b - a) * i / NU; row = []
            for y, z, t in section(x, k, y0, y1, lift):
                past = max(0.0, y - (PY + R * 0.5))      # the falling part: folds swing in and out along x
                fold = (0.009 * math.sin(x * 38 + 3 * noise.noise(Vector((x * 3, k, 0.5)))) * min(1.0, past / 0.02)) if k == 0 else 0.0
                lump = 0.005 * noise.noise(Vector((x * 14, y * 14, k))) * (1 if y < YE else 0.3)
                if k == 1: lump += 0.012 * math.sin(math.pi * t) ** 0.5      # the folded-back half: a soft roll, low at its edges
                row.append(bm.verts.new((x + 0.006 * noise.noise(Vector((y * 6, k, 2.0))), y + fold, z + lump)))
            grid.append(row)
        for i in range(NU):
            for j in range(NV): bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.007)
        for f in bm.faces: f.smooth = True
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); out.append(P.obj(name, me, M["blanket"]))
    top = out[-1]; dg = top.data      # the dark stripes near the end: the top layer's own faces there, recoloured
    top.data.materials.append(M["stripe"])
    for f in dg.polygons:
        c = f.center
        if x1 - 0.13 < c.x < x1 - 0.11 or x1 - 0.095 < c.x < x1 - 0.075: f.material_index = 1
    return out


def _settle(objs, ground_z, slide=None, step=0.01, n=80):
    """drop the root until its lowest point meets ground_z(x, y); slide = a world vector to push it along until
    it leans on something (stops when the contact starts lifting it). Works on the evaluated world verts."""
    root = objs[0]; dg = bpy.context.evaluated_depsgraph_get()
    def need():
        bpy.context.view_layer.update(); dg.update(); best = -1e9
        for o in objs[1:]:
            if o.type not in ("MESH", "CURVE") or o.name.startswith("drawn_line"): continue
            e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
            for v in list(me.vertices)[::3]:
                p = mw @ v.co; best = max(best, ground_z(p.x, p.y) - p.z)
            e.to_mesh_clear()
        return best
    root.location.z += need(); z_floor = root.location.z
    if slide:
        for _ in range(n):
            root.location += Vector(slide) * step; root.location.z += need()
            if root.location.z > z_floor + 0.012: root.location -= Vector(slide) * step; root.location.z = z_floor; root.location.z += need(); break
    return root.location.copy()


VIEWS = [  # (name, camera, aim, lens)  open stretcher at (0, 0.08) on the floor; folded leaning on the rear wall at x -2.3
    ("close", (1.5, 0.36, -1.2), (0.8, 0.06, -1.52), 26),         # the handle + collar, the lacing round the pole, canvas, a foot
    ("hinge", (1.75, 0.1, -1.5), (0.5, 0.08, -1.58), 32),         # low: under the poles, the traverse knuckle, brackets, feet
    ("in_use", (2.7, 0.1, -0.2), (-0.7, -0.15, -1.45), 22),          # a man's eye down the trench: open on the floor, folded on the wall
    ("folded", (-3.55, 0.2, -0.95), (-2.3, -0.45, -0.85), 26)]       # the folded one: bundle, straps, poles, broken traverses
OWN_GROUND = True       # the trench IS the ground


def demo():
    """for show.py: trench.py's bay (ground() as it is), the open stretcher with a blanket on the floor, a folded one
    leaning on the rear wall"""
    T = importlib.import_module("trench"); importlib.reload(T)
    x0, x1, col = -4.0, 4.0, (1.6, 0.95)
    g = T.ground("trench_ground", x0, x1, col)
    hz = lambda x, y: T.height(x, y, x0, x1, col)
    a = stretcher("stretcherA", loc=(0.0, 0.08, -2.0), seed=1)
    _settle(a, hz)
    lean = math.radians(14); c, s = math.cos(lean), math.sin(lean)
    X = Vector((0, -s, c)); Z = Vector((-math.cos(math.radians(50)), math.sin(math.radians(50)) * c, math.sin(math.radians(50)) * s))
    R = Matrix((X, Z.cross(X), Z)).transposed()      # columns: local x up the lean, z (canvas) out toward -x and off the wall: the bundle shows from both ends of the bay
    b = stretcher("stretcherB", folded=True, loc=(-2.3, -0.1, -1.0), rot=R.to_euler(), seed=2)
    _settle(b, hz, slide=(0, -1, 0))
    return [g] + a + b

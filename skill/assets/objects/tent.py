"""OBJECT: WW1 BRITISH BELL TENT (Tent, Circular, Mk V/VI pattern: the round "bell tent" of every Western Front camp,
base depot and rest billet; 8-15 men lay in it feet to the pole). Batch 4 (camp). Built from real knowledge; the
drawing treatment of the canvas (pale flat cloth, the seams as narrow darker bands running down the slope, a darker
strip along the hem, almost no texture) from the Samurai camp tents (tent/ref/samurai_9s, _15s inside; _3.5s far).

WHAT A REAL ONE IS (the feature list this file builds):
  - TRUE SIZE: ~4.1 m across at the eave, 3.0 m to the top of the single centre pole, the eave ~0.55 m off the ground;
    a 1.8 m man stands upright only within ~1 m of the pole and stoops in the door (door top 1.85 m).
  - PARTS (10 told-apart parts):
      1 the CONE (the roof): narrow canvas cloths sewn edge to edge from eave to top, a little BELLED (sags in between
        eave and top: "bell"); the cloth sags in a SCALLOP between every two guy points along the eave and is pulled
        into TENSION WRINKLES that fan up from each guy point
      2 the SEAMS: double-stitched overlaps running straight down the slope, 32 of them, a narrow band a shade darker
      3 the EAVE BAND: a reinforcing tape round the eave where the guy beckets are sewn
      4 the WALLING: a short vertical curtain ~0.55 m, hung inside the eave, its foot (sod cloth) flaring onto the
        ground; soft vertical folds; its own seams
      5 the HEM: the foot of the walling: DARK and DAMP from the wet ground, MUD splashed up it (rain hits the ground
        and throws earth onto the cloth: the lowest 20-40 cm)
      6 the DOOR: a slit up the front from the ground to 1.85 m; tied open, both flaps are ROLLED back beside the
        opening and held by two TIES each; the inside reads dark; closed = one more seam down the front
      7 the POLE: one round wooden pole, seen through the door, standing on the trampled floor
      8 the CAP (finial): a canvas cap sewn over the top where the pole's spike comes through, a small wooden knob on it
      9 GUY ROPES: 16 ropes from the eave beckets to the pegs, each ONE swept tube (cartoon-look 2d) that runs eave ->
        runner -> round the peg -> back up to the runner; taut ones straight, a SLACK one sags
     10 RUNNERS + PEGS: a flat wooden slider (runner, 12 cm, two holes) on each guy ~half a metre above its peg; the
        pegs = square wooden pegs ~38 cm, ~14 cm showing, driven LEANING AWAY from the tent, a notch (lip) at the head
        that holds the rope, mud at the foot
  - SURFACES + TONES: canvas = weathered cream-khaki, 3 tones lit #d8c9a0 / mid #b5a47b / shade #7f6f4f, canvasHD as
    raw paint (faint weave), sun-and-rain stains #a8966b in patches; seams / eave band a shade darker; inside the
    tent #5e5038 / #4a3f2b / #332a1c (seen through the door); hem damp #6b5638, mud #4e3b28; rope weathered hemp
    #cdb98f / #a8946c / #6f5f43; pegs + runners + pole weathered wood #a08660 / #7d6646 / #4d3d29.
  - WEAR (wear 0..1): more stain patches, the damp + mud climb higher; `slack` = guys gone slack (rope sags in a
    curve, runner slid down to the peg, the canvas at that point sags in, its wrinkles gone); `pulled` = a peg
    pulled out, lying on the grass, its rope loose on the ground.
  - LINE: a dark khaki shell (#2e2618) round the cone + walling (12 mm on a 4 m tent: a hair at 10 m, bold near),
    3 mm round ropes, 4 mm round pegs, runners, pole, flap rolls.
IN USE (demo): two tents on camp grass, one door tied open, the other closed and worn (mud, slack guy, pulled peg)."""
import importlib, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
import bpy, bmesh
from mathutils import Matrix, Vector, noise
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
import drawn as D; importlib.reload(D)

RE, ZE, RT, ZA = 2.08, 0.55, 0.09, 2.93         # eave radius + height, top ring radius + height (the cap covers the top)
RW, ZW = 2.0, 0.62                              # walling radius, walling top (hidden under the eave)
NG, NS = 16, 32                                 # guy ropes, cloths (seams)
RP = 3.55                                       # peg ring radius
A0 = -math.pi / 2                               # the door faces -y
DOOR_W, DOOR_TOP = 0.42, 1.85                   # door half-width at the foot, door top height
NA, NH = 160, 30                                # cone grid: around, up
CANVAS = ("#d2c39a", "#ad9d76", "#75684c"); SEAM = ("#c0b088", "#9b8b66", "#675a43")      # lit = target #d8c9a0 after grain; grain + grime carry the wear; INSIDE = ("#5e5038", "#4a3f2b", "#332a1c")
STAIN, DAMP, MUD, GRIME = "#958660", "#6b5638", "#4e3b28", "#7d6e52"
ROPE = ("#cdb98f", "#a8946c", "#6f5f43"); WOOD = ("#a08660", "#7d6646", "#4d3d29"); TIE = ("#6e5a3c", "#574631", "#3a2e1f")
LINE, LINE_R, LINE_W = "#2e2618", "#3a3020", "#2b2116"
GUYS = [A0 + math.pi / NG + k * math.tau / NG for k in range(NG)]      # the door sits between two guys


def _wrap(a):
    return (a + math.pi) % math.tau - math.pi


def _cone_r(t):
    return RT + (RE - RT) * (1 - t) ** 1.15      # belled: sags in between eave and top


def _disp(a, t, slack=()):
    """outward push of the cone at angle a, height t (0 eave .. 1 top): scallop between guys, tension wrinkles fanning
    up from each guy point (none on a slack guy: it sags in), cloth bulging between seams, a little crumple"""
    k = min(range(NG), key=lambda i: abs(_wrap(a - GUYS[i]))); du = _wrap(a - GUYS[k]); u = min(1.0, abs(du) / (math.pi / NG))
    r = _cone_r(t); lo = (1 - t) ** 2
    d = -0.13 * math.sin(math.pi / 2 * u) * lo                              # scallop
    if k in slack: d -= 0.22 * (1 - u) ** 1.5 * lo                          # the slack point falls in
    else:
        x, y = du * r, t * 3.0; rho = math.hypot(x, y); th = math.atan2(x, y + 0.04)
        d += 0.06 * math.exp(-rho / 0.9) * min(1.0, rho / 0.1) * (0.5 + 0.5 * math.cos(th * 7)) ** 2      # tension fan
    v = ((a - A0) / (math.tau / NS)) % 1.0
    d += 0.022 * math.sin(math.pi * v) ** 0.6 * (0.35 + 0.65 * (1 - t))      # each cloth bulges, the seams crease
    p = Vector((math.cos(a) * r, math.sin(a) * r, t * 3)) * 2.2
    d += 0.012 * noise.noise(p)
    return d * min(1.0, r / 0.45)


def cone_pos(a, t, slack=(), off=0.0):
    r = _cone_r(t) + _disp(a, t, slack) + off; z = ZE + (ZA - ZE) * t + off * 0.6
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def _door_ha(t, door):
    """half-angle of the door opening at cone height t (0 when closed or above the door top)"""
    z = ZE + (ZA - ZE) * t
    if not door or z >= DOOR_TOP: return 0.0
    return DOOR_W * (1 - (z - ZE) / (DOOR_TOP - ZE)) ** 0.8 / _cone_r(t)


def _wall_pos(a, z, wear, off=0.0):
    fold = 0.014 * math.sin((a - A0) * NS + 0.6) * (1 - z / ZW * 0.5) + 0.006 * noise.noise(Vector((math.cos(a), math.sin(a), z)) * 5)
    flare = 0.07 * max(0.0, 1 - z / 0.06) ** 1.5      # the sod cloth turns out onto the ground
    r = RW + fold + flare + off
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def _grid(rows, pos):
    """rows = [(t_or_z, ha)], quads between rows; each row spans the angles round the back from the door's right edge
    to its left edge (a clean door edge, no stair steps). -> bmesh"""
    bm = bmesh.new(); vs = []
    for (h, ha) in rows:
        vs.append([bm.verts.new(pos(A0 + ha + (math.tau - 2 * ha) * j / NA, h)) for j in range(NA + 1)])
    for r0, r1 in zip(vs, vs[1:]):
        for j in range(NA): bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bm.normal_update()
    f = max(bm.faces, key=lambda f: f.calc_center_median().z)      # wind every face outward (the top row faces up-out)
    c = f.calc_center_median()
    if f.normal.dot(Vector((c.x, c.y, 0.3))) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = True
    return bm


def _mesh(name, bm, m, inside=None):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = P.obj(name, me, m); out = [o]
    if inside:      # the inside of the cloth: a copy 1.5 cm in, turned to face in, in the dark inside tones
        bm.normal_update()
        for v in bm.verts: v.co -= v.normal * 0.015
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); me2 = bpy.data.meshes.new(name + "_in"); bm.to_mesh(me2)
        out.append(P.obj(name + "_in", me2, inside))
    bm.free(); return out


def _strip(bm, pts, side, w):
    """a flat band through pts (already lifted off the cloth), width w across `side` vectors"""
    rows = [(bm.verts.new(p - s * w / 2), bm.verts.new(p + s * w / 2)) for p, s in zip(pts, side)]
    for (a, b), (c, d) in zip(rows, rows[1:]): bm.faces.new((a, b, d, c))


def _seams(door, slack, wear):
    bm = bmesh.new(); ts = [i / NH for i in range(NH + 1)]
    for k in range(NS + (0 if door else 1)):
        a = A0 + k * math.tau / NS if k < NS else A0          # k = NS: the closed door's overlap
        if k == 0: continue      # A0 = the door line: open = no cloth, closed = the overlap (k = NS)
        seg = []
        for t in ts:
            ha = _door_ha(t, door)
            if abs(_wrap(a - A0)) < ha + 0.004:
                if len(seg) > 1: _strip(bm, *seg_side(seg), 0.032 if k < NS else 0.05)
                seg = []; continue
            seg.append((cone_pos(a, t, slack, 0.006), a))
        if len(seg) > 1: _strip(bm, *seg_side(seg), 0.032 if k < NS else 0.05)
        wz = [0.04 + (ZW - 0.06) * i / 6 for i in range(7)]      # the walling's seams (none in the open door)
        if not (door and abs(_wrap(a - A0)) < DOOR_W / RW): _strip(bm, [_wall_pos(a, z, wear, 0.005) for z in wz], [Vector((-math.sin(a), math.cos(a), 0))] * 7, 0.028 if k < NS else 0.045)
    # the eave band: round the eave, broken by the door
    ha = _door_ha(0.0, door); ring = [A0 + ha + (math.tau - 2 * ha) * j / NA for j in range(NA + 1)]
    pts = [cone_pos(a, 0.012, slack, 0.006) for a in ring]
    rows = [(cone_pos(a, 0.0, slack, 0.006), cone_pos(a, 0.035, slack, 0.006)) for a in ring]
    for (a_, b_), (c_, d_) in zip(rows, rows[1:]): bm.faces.new((bm.verts.new(a_), bm.verts.new(c_), bm.verts.new(d_), bm.verts.new(b_)))
    for f in bm.faces: f.smooth = True
    return bm


def seg_side(seg):
    pts = [p for p, a in seg]; side = [Vector((-math.sin(a), math.cos(a), 0)) for p, a in seg]
    return pts, side


def _roll(name, side, M):
    """a door flap rolled back beside the opening, from the ground up to the door top, two ties round it -> objects"""
    pts, rad = [], []
    for i in range(9):
        z = 0.03 + (DOOR_TOP - 0.03) * i / 8
        if z < ZE:
            a = A0 + side * (DOOR_W / RW + 0.07); p = _wall_pos(a, z, 0) + Vector((math.cos(a), math.sin(a), 0)) * 0.05
        else:
            t = (z - ZE) / (ZA - ZE); a = A0 + side * (_door_ha(t, True) + 0.06 / _cone_r(t)); p = cone_pos(a, t, (), 0.06)
        pts.append(p); rad.append(1.0 - 0.75 * i / 8)
    o = P.tube(name, pts, 0.07, M["canvas"])
    for bp, r_ in zip(o.data.splines[0].bezier_points, rad): bp.radius = r_
    ties = []
    for j, i in enumerate((2, 5)):
        c, r_ = pts[i], 0.07 * rad[i] + 0.006; d = (pts[i + 1] - pts[i - 1]).normalized(); s = d.cross(Vector((0, 0, 1))).normalized(); n = d.cross(s)
        ring = [c + (s * math.cos(q) + n * math.sin(q)) * r_ for q in [math.tau * m / 10 for m in range(11)]]
        ties.append(P.tube(f"{name}_tie{j}", ring, 0.008, M["tie"]))
    return [o] + ties


def _peg(name, at, out_dir, M, lying=False):
    """a square wooden peg, origin at its ground point, leaning away from the tent; the head's lip on the tent side"""
    body = P.rbox(name, (0.042, 0.042, 0.38), (0, 0, -0.38 / 2 + 0.14), M["wood"], bevel=0.12)
    lip = P.rbox(name + "_lip", (0.05, 0.06, 0.035), (0, 0.012, 0.125), M["wood"], bevel=0.12)
    yaw = math.atan2(out_dir.y, out_dir.x) + math.pi / 2
    for o in (body, lip):
        if lying: o.matrix_basis = Matrix.Translation(at + Vector((0, 0, 0.02))) @ Matrix.Rotation(yaw + 0.5, 4, "Z") @ Matrix.Rotation(math.radians(88), 4, "X") @ Matrix.Translation(o.location - Vector((0, 0, 0.12)))
        else: o.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(math.radians(20), 4, "X") @ Matrix.Translation(o.location)
    return [body, lip]


def _guy(name, k, M, slack=False, pulled=False, rnd=None):
    """one guy rope: eave becket -> runner -> round the peg -> back up to the runner, as ONE tube; the runner; the peg"""
    a = GUYS[k]; out = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-math.sin(a), math.cos(a), 0))
    top = cone_pos(a, 0.0, (k,) if slack else ()) + out * 0.012 - Vector((0, 0, 0.012))
    peg_at = out * (RP + rnd.uniform(-0.08, 0.08)); objs = []
    if pulled:      # the peg torn out, lying a little toward the tent, the rope loose on the ground to it
        peg_at = out * (RP - 0.35); end = peg_at + side * 0.12 + Vector((0, 0, 0.02))
        mid = [top.lerp(end, f) for f in (0.25, 0.5, 0.75)]
        mid = [p + Vector((0, 0, -(p.z - 0.012) * (1 if i else 0.55))) + side * 0.08 * i for i, p in enumerate(mid)]
        rope = P.tube(name, [top] + mid + [end], 0.008, M["rope"])
        return [rope] + _peg(name + "_peg", peg_at, out, M, lying=True)
    c = peg_at + out * (0.1 * math.tan(math.radians(20))) + Vector((0, 0, 0.1))      # the peg's middle under its lip
    notch = c - out * 0.03                                                          # the rope on the tent side of it
    f_run = 0.9 if slack else 0.68
    run = top.lerp(notch, f_run); dirv = (notch - top).normalized()
    if slack: run.z -= 0.07
    h1, h2 = run - dirv * 0.035, run + dirv * 0.035
    if slack:       # sags in a curve all the way down
        pts = [top] + [top.lerp(h1, f) - Vector((0, 0, 0.34 * math.sin(math.pi * f) ** 0.8)) for f in (0.25, 0.5, 0.75)] + [h1]
    else:
        pts = [top, top.lerp(h1, 0.5) - Vector((0, 0, 0.012)), h1]
    pts += [c + side * 0.034 - out * 0.006, c + out * 0.034, c - side * 0.034 - out * 0.006, h2 + side * 0.012, h2 + dirv * 0.03 + side * 0.012]      # round the back of the peg
    rope = P.tube(name, pts, 0.008, M["rope"])
    rn = P.rbox(name + "_runner", (0.12, 0.034, 0.018), (0, 0, 0), M["wood"], bevel=0.25)
    rn.matrix_basis = Matrix.Translation(run) @ dirv.to_track_quat("X", "Z").to_matrix().to_4x4()
    return [rope, rn] + _peg(name + "_peg", peg_at, out, M)


def mats(wear):
    w = int(wear * 100)
    hem = (DAMP, 0.0, 0.4 + 0.3 * wear, 0.8 + 0.15 * wear)      # damp creeps up the wall
    cloth = dict(tex="canvasHD", metres=0.28, amt=0.2, grain=[("plasterHD", 1.6, 0.1)], soft=0.14, sat=1.0, gain=1.28,
                 layers=[("#c2b89c", 1.3, 0.35, 0.25), (GRIME, 3.5, 0.15, 0.2)],      # greyed sun-faded patches, grime smears
                 ao=0.7, ao_col="#3e3120", ao_dist=0.25)      # grime in the folds + under the valance
    return dict(
        canvas=D.mat(f"tent_canvas_{w}", CANVAS, **cloth, spots=(STAIN, 1.6, 0.05 + 0.2 * wear), dirt=hem),
        seam=D.mat(f"tent_seam_{w}", SEAM, **cloth, spots=(STAIN, 1.6, 0.05 + 0.2 * wear), dirt=hem),
        hem=D.mat(f"tent_hem_{w}", (DAMP, "#58462e", "#3c2f1e"), tex="canvasHD", metres=0.25, amt=0.2, soft=0.1, sat=0.95,
                  dirt=(MUD, 0.0, 0.08 + 0.1 * wear, 0.6 + 0.3 * wear)),
        inside=D.mat("tent_inside", INSIDE, tex="canvasHD", metres=0.25, amt=0.18, soft=0.05, sat=0.95),
        rope=D.mat("tent_rope", ROPE, tex="canvasHD", metres=0.05, amt=0.25, soft=0.1, sat=0.9, layers=[(GRIME, 6.0, 0.4, 0.2)]),
        tie=D.mat("tent_tie", TIE, tex="canvasHD", metres=0.05, amt=0.2, soft=0.1, sat=0.95),
        wood=D.mat("tent_wood", WOOD, tex="timberHD", metres=0.5, amt=0.25, along="Z", soft=0.12, sat=1.0, dirt=(MUD, -0.2, 0.02, 0.9)),
        floor=D.mat("tent_floor", ("#4e3f2c", "#40331f", "#2e2416"), tex="dirtHD", metres=0.8, amt=0.2, soft=0.0, sat=1.0))


def tent(name, loc=(0, 0, 0), rot=0.0, door_open=True, wear=0.3, slack=(), pulled=(), seed=0):
    """one bell tent, origin = the foot of the pole on the ground, door toward -y (rot = turn round z, radians).
    wear 0..1 = stains + damp/mud height; slack = guy indices gone slack; pulled = guy indices whose peg is out
    (GUYS[k]: k 0 and 15 flank the door, counting anticlockwise from the door's right). -> [objects], root last"""
    M = mats(wear); rnd = random.Random(seed); sl = tuple(slack) + tuple(pulled)
    rows = [(i / NH, _door_ha(i / NH, door_open)) for i in range(NH + 1)]
    canvas = _mesh(name, _grid(rows, lambda a, t: cone_pos(a, t, sl)), M["canvas"], M["inside"])
    haw = DOOR_W / RW if door_open else 0.0
    wz = [0.0, 0.02, 0.06, 0.14, 0.26, 0.4, 0.52, ZW]
    wall = _mesh(name + "_wall", _grid([(z, haw) for z in wz], lambda a, z: _wall_pos(a, z, wear)), M["canvas"], M["inside"])
    hz = [0.0, 0.02, 0.06, 0.1 + 0.06 * wear]      # the hem band: damp cloth + mud, lifted off the walling
    hem = _mesh(name + "_hem", _grid([(z, haw) for z in hz], lambda a, z: _wall_pos(a, z, wear, 0.004)), M["hem"])
    seams = _mesh(name + "_seams", _seams(door_open, sl, wear), M["seam"])
    cp = [(0, ZA + 0.09), (0.05, ZA + 0.08)] + [(_cone_r(t) + 0.02, ZE + (ZA - ZE) * t + 0.035) for t in (0.99, 0.96, 0.92, 0.88)]
    cap = P.lathe(name + "_cap", cp + [(cp[-1][0] + 0.012, cp[-1][1] - 0.04), (0, ZA - 0.2)], (0, 0, 0), M["seam"], seg=32)      # sits on the cone, hem turned down
    z0 = ZA + 0.085
    knob = P.lathe(name + "_knob", [(0, z0 + 0.09), (0.022, z0 + 0.085), (0.034, z0 + 0.06), (0.03, z0 + 0.035), (0.014, z0 + 0.018), (0.014, z0 - 0.01), (0, z0 - 0.01)], (0, 0, 0), M["wood"], seg=16)
    pole = P.cyl(name + "_pole", 0.032, z0, (0, 0, z0 / 2), M["wood"], seg=16)
    fl = bpy.data.meshes.new(name + "_floor"); bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=RW - 0.01); bm.to_mesh(fl); bm.free()
    floor = P.obj(name + "_floor", fl, M["floor"]); floor.location.z = 0.004
    parts = canvas + wall + hem + seams + [cap, knob, pole, floor]
    lines = P.shell([canvas[0], wall[0], cap], LINE, thick=0.012) + P.shell([knob, pole], LINE_W, thick=0.004)
    if door_open:
        for s in (-1, 1):
            r_ = _roll(f"{name}_roll{'LR'[s > 0]}", s, M); parts += r_; lines += P.shell(r_[:1], LINE, thick=0.004)
    for k in range(NG):
        g = _guy(f"{name}_guy{k}", k, M, slack=k in slack, pulled=k in pulled, rnd=rnd); parts += g
        lines += P.shell(g[:1], LINE_R, thick=0.003) + P.shell(g[1:], LINE_W, thick=0.004)
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.5
    for o in parts + lines: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rot)
    return parts + lines + [root]


B_AT, B_ROT = (6.2, 3.4, 0.0), math.radians(-35)      # tent B: closed, worn, its door turned toward the lens side
VIEWS = [  # (name, camera, aim, lens)
    ("close", (1.55, -5.0, 1.05), (0.15, -1.8, 1.05), 26),          # A's door tied open, seams, a guy + runner + peg in front
    ("in_use", (-6.5, -10.5, 2.3), (2.8, 0.8, 1.0), 22),            # two tents on camp grass, a man's eye a bit high
    ("worn", (2.6, -3.9, 1.35), (5.2, 1.0, 0.5), 24)]              # B: muddy damp hem, the slack guy, the pulled peg


def demo():
    """for show.py: A door tied open, light wear; B closed, worn, one guy slack + one peg pulled (both toward the lens)"""
    out = tent("tentA", (0, 0, 0), 0.0, door_open=True, wear=0.25, seed=1)
    out += tent("tentB", B_AT, B_ROT, door_open=False, wear=0.9, slack=(14,), pulled=(0,), seed=2)
    rnd = random.Random(7); pts = []
    for gx in range(-60, 62):
        for gy in range(-70, 46):
            x, y = gx * 0.2 + rnd.uniform(-0.08, 0.08), gy * 0.2 + rnd.uniform(-0.08, 0.08)
            if math.hypot(x, y) < RW + 0.12 or math.hypot(x - B_AT[0], y - B_AT[1]) < RW + 0.12: continue
            near = min(math.hypot(x, y), math.hypot(x - B_AT[0], y - B_AT[1]))
            pts.append((x, y, rnd.uniform(0.6, 0.9) if near < RP + 0.5 else rnd.uniform(0.8, 1.1)))      # trampled round the tents
    out.append(P.meadow(pts, "green", tall=(0.1, 0.26), sway=0))
    return out

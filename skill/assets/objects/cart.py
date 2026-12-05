"""OBJECT: WW1 TWO-WHEELED GENERAL SERVICE / FARM CART (the plank cart that carried rations, ammunition, sandbags and
wounded up the roads behind the line; the same build as a farm tip cart). Ref: "How One Cart Stopped an Entire Army"
(crops in cart/ref/: 14.5 s cart on grass, 30.5 s night wheel, 37 s cart on the terrace, 48.5 s cart side): warm
plank boxes in 3 flat tones, each board its own thin dark line, the plank joins read as dark lines, thin spokes,
dark iron tyres, square shafts with iron tips. Built from real-world knowledge in that drawing treatment.

WHAT A REAL ONE IS (the feature list this file builds; shafts point to local +y, the axle runs along x):
  - TRUE SIZE: body 2.4 x 1.3 m inside, floor 0.95 m up, sides 0.37 m (top 1.32 m: a 1.8 m man's chest); wheels
    1.4 m (r 0.70) on a 1.6 m track, OUTSIDE the body; shafts 2.3 m out in front of the body, tips 0.65 m apart
  - BODY: 7 floor planks along the length (5 mm gaps over a dark underlay: dark seams, never holes); each side = 2
    boards on edge; a head board (2 boards) at the front; 4 STAKES a side outside the boards, standing proud above them
  - UNDERFRAME: two sole bars along the length (they run on into the shafts), the AXLE BED across under them, the
    iron axle in it
  - TAIL BOARD: hinged at the floor's back edge, let down flat and held by two CHAINS from the rear stakes (tail=False
    shuts it)
  - WHEELS: 12 oval wooden spokes, a felloe of 6 pieces (a bolt at each join), the iron TYRE, a fat wooden NAVE with two
    iron bands, the axle arm out past it with a washer and a LINCH PIN (a pin with a ring head through the arm)
  - SHAFTS: square, tapering, an iron tip ferrule each, a front bar between them; in use the cart rests forward on
    the shaft tips (rest=True tips the body about the axle until the tips touch the ground)
  - DRAG SHOE: the iron skid shoe hung on a chain under the right side, ahead of the wheel (slipped under the tyre
    to lock it on a hill)
  SURFACES + TONES (drawn.mat, metallic 0: PAINTED wood + iron, RESOURCE_PACK): GS grey-green (paint="green") or a
    faded farm blue (paint="blue"), CHIPPED to bare wood on every bevelled edge (fieldgun._chip) and in a few patches;
    iron tyres, bands, chain, shoe dark blue-grey; bare worn wood inside the floor where loads slide
  WEAR + DIRT, and why: mud thrown up by the wheels: caked on the tyres and the low half of each wheel, splashed on the
    low side boards, stakes' feet, tail board and the drag shoe (it rides on the road); grime in the creases (AO)
  LINE: a dark shell of each part's own colour: paint #1f2619 / #1b2230, iron #141618, worn wood #2b2414
  LOAD: load="sacks" (sandbag.bag(), 2 layers), "crates" (crate.crate(), a stack of 5), "mixed" (crates at the front,
  sacks behind). Origin = the ground under the middle of the axle."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)
import vickers as V                                 # rod / mesh helpers (read only)
import fieldgun as FG                               # its wheel approach: _axial, edge chips (read only)

AZ = 0.695                                          # axle height: the tyre (r 0.70) sits 5 mm into the road
WR, WX = 0.70, 0.80                                 # wheel radius, wheel centre x
FZ, LEN, HW = 0.95, 2.4, 0.65                       # floor top, body length, body half width
SIDE_H, BT = 0.185, 0.025                           # side board height, board thickness
PAINTS = {"green": (("#8a9582", "#76816e", "#5e6859"), "#1f2619"),      # #8d9a7a read lime-olive; shade #535c4f came out #40493c
          "blue": (("#8ea3b3", "#7a90a2", "#607485"), "#1b2230")}
IRON = ("#5a5d60", "#4a4d50", "#3c3e41")
WORN = ("#8f846e", "#6f6653", "#464034")         # NO PLASTIC 2026-12-04: grey worn floor boards (was #b39672, crate-yellow)
FADE, GRIME, WEAR = "#a8a897", "#2a251b", "#a89a80"      # chalky faded paint patches, grime in the joints, pale bare-wood edge line
GRAIN = [("planksHD", 0.3, 0.2)]
DARK = ("#4a3c2e", "#3e3226", "#30271e")         # under the floor gaps: near black read as a hole under the tipped body
BARE, MUD = "#a88a62", "#55402f"      # fieldgun's #6b4428 read as an orange rust band on the green
L_IRON, L_WOOD = "#141618", "#2b2414"


def _mats(paint):
    tones, _ = PAINTS[paint]; t = paint[0]
    def pm(key, dirt=None, amt=0.18, cover=0.42):
        return FG._chip(D.mat(f"cart_{key}_{t}", tones, tex="timberHD", metres=0.6, amt=amt, spots=(BARE, 9.0, 0.035), dirt=dirt, ao=0.6, sat=1.0,
                              grain=GRAIN, layers=[(FADE, 2.5, 0.45, 0.25), (PAINTS[paint][0][2], 5.0, 0.2, 0.2, -0.3, 0.1)], ao_col=GRIME, ao_dist=0.05), BARE, cover)
    return dict(paint=pm("paint"), low=pm("low", (MUD, -0.10, 0.05, 0.5)), stake=pm("stake", (MUD, -0.32, -0.08, 0.75)),
                tail=pm("tail", (MUD, -0.2, 0.05, 0.45)), shaft=pm("shaft", amt=0.22, cover=0.55),
                wheel=pm("wheel", (MUD, -0.72, -0.05, 0.55), amt=0.25),
                floor=D.mat("cart_floor", WORN, tex="timberHD", metres=0.6, amt=0.3, along="Y", ao=0.7, sat=1.0, grain=GRAIN,
                            spots=(MUD, 5.0, 0.3), edges=(WEAR, 0.04, 0.45), ao_col=GRIME, ao_dist=0.05),
                tyre=D.mat("cart_tyre", IRON, tex="rustHD", metres=0.3, amt=-0.15, dirt=(MUD, -0.75, 0.15, 0.55), sat=1.0),
                iron=D.mat("cart_iron", IRON, soft=0.1, sat=1.0),
                shoe=D.mat("cart_shoe", IRON, dirt=(MUD, -0.2, 0.15, 0.8), sat=1.0),
                dark=D.mat("cart_dark", DARK, soft=0.02, sat=1.0))


def _link(bm, c, d, side, L=0.045, r=0.0045):
    """one oval chain link centred at c, long along d, its flat plane holding d and side"""
    for k in range(10):
        a0, a1 = k / 10 * math.tau, (k + 1) / 10 * math.tau
        p0 = c + d * (L / 2 * math.cos(a0)) + side * (L * 0.28 * math.sin(a0))
        p1 = c + d * (L / 2 * math.cos(a1)) + side * (L * 0.28 * math.sin(a1))
        V._rod(bm, p0, p1, r, seg=5)


def _chain(bm, a, b, L=0.045, r=0.0045):
    """a taut chain a -> b, the links turned 90 deg one to the next"""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = max(1, int((b - a).length / (L * 0.72)))
    s0 = d.cross(Vector((0, 0, 1))) if abs(d.z) < 0.95 else d.cross(Vector((1, 0, 0))); s0.normalize(); s1 = d.cross(s0)
    for i in range(n):
        _link(bm, a + (b - a) * ((i + 0.5) / n), d, s0 if i % 2 else s1, L, r)


def _wheel(name, side, M):
    """one wheel at x = side * WX (fieldgun's build at cart size, a wooden nave) -> (wood, iron)"""
    c = (side * WX, 0.0, AZ)
    tyre = FG._axial(P.lathe(name + "_tyre", [(0.676, -0.04), (WR, -0.04), (WR, 0.04), (0.676, 0.04), (0.676, -0.04)], c, M["tyre"], seg=64), side)
    felloe = FG._axial(P.lathe(name + "_felloe", [(0.598, -0.036), (0.678, -0.036), (0.678, 0.036), (0.598, 0.036), (0.598, -0.036)], c, M["wheel"], seg=64), side)
    nave = FG._axial(P.lathe(name + "_nave", [(0.0, -0.19), (0.085, -0.19), (0.10, -0.15), (0.125, -0.09), (0.132, -0.04), (0.132, 0.04),
                                              (0.117, 0.09), (0.097, 0.13), (0.088, 0.155), (0.0, 0.155)], c, M["wheel"], seg=32), side)
    bands = [FG._axial(P.lathe(name + "_band", [(0.088, h0), (rr, h0), (rr, h1), (0.088, h1), (0.088, h0)], c, M["iron"], seg=32), side)
             for h0, h1, rr in ((-0.18, -0.15, 0.107), (0.11, 0.14, 0.11))]
    P.crisp([tyre, felloe, nave] + bands, 40)
    bm = bmesh.new()
    for k in range(12):
        a = k / 12 * math.tau + 0.13; u = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0))
        r0, r1 = 0.115, 0.615; rot = Matrix((t, (0, 0, 1), u)).transposed().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=0.75, depth=r1 - r0,
                              matrix=Matrix.Translation(u * (r0 + r1) / 2) @ rot @ Matrix.Diagonal((0.02, 0.03, 1, 1)))
    bm.transform(Matrix.Rotation(side * math.pi / 2, 4, "Y"))
    spokes = V._mesh(name + "_spokes", bm, M["wheel"]); spokes.location = c
    jb = bmesh.new()                                   # felloe joints: a bolt head each side of the 6 joins
    for k in range(6):
        a = k / 6 * math.tau + 0.4; p = Vector((0, 0.637 * math.cos(a), 0.637 * math.sin(a)))
        bmesh.ops.create_cone(jb, cap_ends=True, segments=6, radius1=0.011, radius2=0.011, depth=0.084, matrix=Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bolts = V._mesh(name + "_bolts", jb, M["iron"]); bolts.location = c
    x = side * WX
    washer = P.cyl(name + "_washer", 0.06, 0.012, (x + side * 0.162, 0, AZ), M["iron"], rot=(0, math.pi / 2, 0), seg=20)
    pb = bmesh.new(); px = x + side * 0.182                # the linch pin through the axle arm, its ring head on top
    V._rod(pb, (px, 0, AZ - 0.06), (px, 0, AZ + 0.055), 0.0075, seg=8)
    _link(pb, Vector((px, 0.0, AZ + 0.082)), Vector((0, 0, 1)), Vector((0, 1, 0)), 0.05, 0.005)
    pin = V._mesh(name + "_linchpin", pb, M["iron"])
    return [felloe, spokes, nave], [tyre, bolts, washer, pin] + bands


def _to(objs, pivot, inv):
    for o in objs: o.parent = pivot; o.matrix_parent_inverse = inv
    return objs


def rest_tilt():
    """the body tilt (rad, about the axle) that puts the shaft tips on the ground"""
    y, dz, r = 3.55 - 0.03, 0.97 - AZ, 0.03
    a = 0.0
    for _ in range(40):                                 # tip z = AZ + y sin a + dz cos a = r
        f = AZ + y * math.sin(a) + dz * math.cos(a) - r; a -= f / (y * math.cos(a) - dz * math.sin(a))
    return a


def cart(name, loc=(0, 0, 0), yaw=0.0, load=None, paint="green", rest=True, tail=True, seed=0):
    """the cart, origin = the ground under the middle of the axle, shafts toward local +y. load = None / "sacks" /
    "crates" / "mixed"; rest = tipped forward onto its shaft tips (False: level, as if in the horse's shafts);
    tail = the tail board let down on its chains -> [root, parts...]"""
    rnd = random.Random(seed); M = _mats(paint); line_paint = PAINTS[paint][1]
    paintp, wood, iron, dark = [], [], [], []
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.5
    pivot = bpy.data.objects.new(name + "_pivot", None); bpy.context.scene.collection.objects.link(pivot); pivot.empty_display_size = 0.2
    pivot.parent = root; pivot.location = (0, 0, AZ); pivot.rotation_euler.x = rest_tilt() if rest else 0.0
    inv = Matrix.Translation((0, 0, -AZ))               # body parts are written level, in cart coords
    y0, y1 = -LEN / 2, LEN / 2
    # underframe: sole bars, axle bed, the dark underlay under the floor gaps, the axle
    for s in (-1, 1):
        paintp.append(P.rbox(name + "_sole", (0.08, LEN + 0.1, 0.10), (s * 0.52, 0, 0.84), M["paint"], 0.012))
    paintp.append(P.rbox(name + "_axlebed", (1.16, 0.13, 0.10), (0, 0, 0.745), M["paint"], 0.012))
    dark.append(P.rbox(name + "_underlay", (2 * HW - 0.02, LEN - 0.02, 0.008), (0, 0, FZ - BT - 0.005), M["dark"], 0.0))
    iron.append(V.rod(name + "_axle", (-(WX + 0.205), 0, AZ), (WX + 0.205, 0, AZ), 0.04, M["iron"], seg=16))
    # floor: 7 planks along the length
    widths = [0.19, 0.185, 0.19, 0.18, 0.19, 0.185, 0.18]; gap = (2 * HW - sum(widths)) / 6; x = -HW
    for w in widths:
        wood.append(P.board(name + "_floor", (w, LEN, BT), (x + w / 2, rnd.uniform(-0.005, 0.005), FZ - BT / 2), M["floor"], flat=True)); x += w + gap
    # sides: 2 boards on edge a side; head board at the front
    for s in (-1, 1):
        for k in range(2):                              # the low board reaches down over the floor's edge (a black slot showed there)
            h = SIDE_H + (BT + 0.012 if k == 0 else 0.0); z = FZ + SIDE_H / 2 + k * (SIDE_H + 0.004) - (h - SIDE_H) / 2
            paintp.append(P.board(name + "_side", (BT, LEN + 2 * BT, h), (s * (HW + BT / 2), 0, z), M["low"] if k == 0 else M["paint"], flat=True))
        for yy in (-1.15, -0.42, 0.42, 1.15):            # stakes outside the boards, proud above them
            paintp.append(P.board(name + "_stake", (0.05, 0.065, 0.62), (s * (HW + BT + 0.025), yy, 1.10), M["stake"]))
    for k in range(2):
        paintp.append(P.board(name + "_head", (2 * HW, BT, SIDE_H), (0, y1 + BT / 2, FZ + SIDE_H / 2 + k * (SIDE_H + 0.004)), M["low"] if k == 0 else M["paint"], flat=True))
    # tail board: down on its chains, or shut
    tb = bmesh.new(); TL = 2 * HW - 0.02
    if tail:
        for k in range(2):
            paintp.append(P.board(name + "_tail", (TL, SIDE_H, BT), (0, y0 - 0.01 - SIDE_H / 2 - k * (SIDE_H + 0.004), FZ - BT / 2 - 0.004), M["tail"], flat=True))
        ty = y0 - 0.01 - 2 * SIDE_H - 0.004
        for s in (-1, 1):
            _chain(tb, (s * (HW + BT + 0.025), -1.15, 1.37), (s * (TL / 2 - 0.03), ty + 0.03, FZ - 0.002))
            V._rod(tb, (s * (TL / 2 - 0.03), ty + 0.03, FZ - 0.006), (s * (TL / 2 - 0.03), ty + 0.03, FZ + 0.012), 0.009, seg=8)      # the eye bolt
        for s in (-1, 1):                               # hinge straps at the floor's back edge
            V._rod(tb, (s * 0.42 - 0.05, y0 - 0.006, FZ - BT / 2 - 0.004), (s * 0.42 + 0.05, y0 - 0.006, FZ - BT / 2 - 0.004), 0.012, seg=8)
    else:
        for k in range(2):
            paintp.append(P.board(name + "_tail", (TL, BT, SIDE_H), (0, y0 - BT / 2, FZ + SIDE_H / 2 + k * (SIDE_H + 0.004)), M["tail"], flat=True))
        for s in (-1, 1): _chain(tb, (s * (HW + BT + 0.025), -1.15, 1.37), (s * (TL / 2 - 0.03), y0 - BT - 0.01, FZ + 2 * SIDE_H - 0.03))
    iron.append(V._mesh(name + "_tailchains", tb, M["iron"]))
    # shafts: square, tapering, on from the sole bars; iron tips; a front bar
    sb = bmesh.new()
    for s in (-1, 1):
        a, b = Vector((s * 0.52, y1, 0.86)), Vector((s * 0.33, y1 + 2.35, 0.97))
        paintp.append(V.rod(name + "_shaft", a, b, 0.045, M["shaft"], seg=4, r2=0.032))
        V._rod(sb, b - (b - a).normalized() * 0.06, b + (b - a).normalized() * 0.01, 0.035, seg=8, r2=0.03)
        V._rod(sb, a.lerp(b, 0.55) + Vector((s * 0.035, 0, 0)), a.lerp(b, 0.55) + Vector((s * 0.075, 0, 0.0)), 0.012, seg=6)      # tug hook stud
    iron.append(V._mesh(name + "_tips", sb, M["iron"]))
    fa, fb = Vector((-0.52, y1, 0.86)), Vector((-0.33, y1 + 2.35, 0.97)); t = 0.3 / 2.35
    pa = fa.lerp(fb, t); paintp.append(V.rod(name + "_frontbar", pa, Vector((-pa.x, pa.y, pa.z)), 0.032, M["shaft"], seg=4))
    # drag shoe on its chain, under the right side ahead of the wheel
    body = paintp + wood + iron + dark
    FG._edges([o for o in paintp if "wn" in o.modifiers])
    body_lines = P.shell(paintp, line_paint, thick=0.003) + P.shell(wood, L_WOOD, thick=0.0025) + P.shell(iron, L_IRON, thick=0.002)
    _to(body + body_lines, pivot, inv)
    # wheels stay level on the root (they turn on the axle whatever the body does)
    wheels = []
    for s in (-1, 1):
        w_, i_ = _wheel(name + ("_wR" if s > 0 else "_wL"), s, M)
        wheels += w_ + i_ + P.shell(w_, line_paint, thick=0.003) + P.shell(i_, L_IRON, thick=0.0025)
    # drag shoe: its chain hangs plumb from the hook under the (tipped) sole bar, so it is built on the root
    a = pivot.rotation_euler.x; hy, hz = 0.95, 0.79 - AZ
    hook = Vector((0.56, hy * math.cos(a) - hz * math.sin(a), AZ + hy * math.sin(a) + hz * math.cos(a)))
    cb = bmesh.new(); _chain(cb, hook, (hook.x, hook.y, 0.40)); hang = [V._mesh(name + "_shoechain", cb, M["iron"])]
    shoe = [P.rbox(name + "_shoe", (0.10, 0.03, 0.32), (hook.x, hook.y, 0.24), M["shoe"], 0.01),
            P.rbox(name + "_shoelip", (0.10, 0.07, 0.025), (hook.x, hook.y + 0.02, 0.09), M["shoe"], 0.008)]
    wheels += hang + shoe + P.shell(hang + shoe, L_IRON, thick=0.002)
    for o in wheels: o.parent = root
    loads = []
    if load:
        SB = importlib.import_module("sandbag"); C = importlib.import_module("crate")
        if load in ("crates", "mixed"):
            spots = [(-0.3, 0.8, 0, 5), (0.27, 0.8, 0, -4), (-0.3, 0.32, 0, 3), (0.27, 0.32, 0, -2),
                     (-0.29, 0.8, 0.293, 1), (0.26, 0.32, 0.293, -5), (-0.02, 0.56, 0.586, 86)]      # stacked 3 high: one course hid behind the 0.37 m sides
            if load == "crates": spots += [(-0.3, -0.2, 0, 2), (0.27, -0.2, 0, -6)]
            for i, (x_, y_, z_, yw) in enumerate(spots):
                cr = C.crate(f"{name}_crate{i}", (x_, y_, FZ + z_), math.radians(yw), lid=0.08 if i == 6 else 0.0)
                cr[0].parent = pivot; cr[0].matrix_parent_inverse = inv; loads += cr
        if load in ("sacks", "mixed"):
            ys = [-0.95, -0.65, -0.35, -0.05] if load == "mixed" else [-0.95, -0.65, -0.35, -0.05, 0.25, 0.55, 0.85]
            k = 0
            for layer in range(2):
                for y_ in ys[:len(ys) - layer]:
                    for x_ in (-0.42, -0.14, 0.14, 0.42):
                        if layer and rnd.random() < 0.35: continue
                        b = SB.bag(f"{name}_sack{k}", seed=seed * 50 + k, beaten=0.35, mouth=k % 2); k += 1
                        b.rotation_euler.z = math.pi / 2 + rnd.uniform(-0.12, 0.12)
                        b.location = (x_ + rnd.uniform(-0.02, 0.02), y_ + 0.15 * layer, FZ + 0.125 * layer - 0.005)
                        b.parent = pivot; b.matrix_parent_inverse = inv; loads.append(b)
    root.location = loc; root.rotation_euler.z = yaw
    return [root, pivot] + body + body_lines + wheels + loads


VIEWS = [  # (name, camera, aim, lens)   cart A at the origin, shafts to +y, resting on them, mixed load
    ("close", (2.05, -2.55, 1.35), (0.72, -1.05, 0.82), 30),           # the right hub, linch pin, tail board down on its chains
    ("in_use", (5.2, -4.6, 2.3), (0.0, 0.7, 0.75), 24),               # the loaded cart on the road, resting on its shafts, a 1.8 m man by it
    ("worn", (2.25, 1.15, 0.62), (0.8, 0.1, 0.45), 30),               # chipped paint, the muddy wheel, the drag shoe on its chain
    ("profile", (8.0, 0.9, 1.0), (0.0, 0.9, 0.75), 30)]               # side on: size against the man


def demo():
    """for show.py: cart A loaded (crates + sacks) resting on its shafts on the dirt road, a 1.8 m stand-in man beside
    it; cart B empty, faded blue, level with its tail board shut, behind"""
    out = cart("cart_A", (0, 0, 0), 0.0, load="mixed")
    out += cart("cart_B", (-3.6, 3.2, 0), math.radians(-25), paint="blue", rest=False, tail=False, seed=3)
    m = D.mat("cart_man", ("#b8b4ac", "#9a968e", "#77736c"), soft=0.1, sat=1.0)      # scale stand-in only
    out += [P.cyl("cart_man", 0.17, 1.56, (1.75, 1.6, 0.78), m, seg=16), P.lathe("cart_manhead", [(0, -0.12), (0.09, -0.1), (0.12, 0), (0.09, 0.1), (0, 0.12)], (1.75, 1.6, 1.68), m, seg=16)]
    return out

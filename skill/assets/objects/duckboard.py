"""OBJECT 3: DUCKBOARD (trench board, "bath mat"). Batch 1 (trench kit). No ref video has one: built from real WW1
knowledge (British trench-board pattern 1915-18); the wood drawing follows the ref's laid timber (Mine Salting 23.5 s
sleepers, crop in duckboard/ref/).

WHAT A REAL WW1 DUCKBOARD IS (the feature list this file builds):
  - a ladder of sawn softwood: TWO RUNNERS ~1.83 m (6 ft) long, 75 x 50 mm, laid on edge ~0.4 m apart, and ~16 SLATS
    75 x 22 mm, ~0.56 m long, nailed across them with a ~35 mm gap (mud and water fall through); slats overhang the
    runners ~5 cm each side
  - two nails per slat per runner: dark round heads, ~8 mm (1/20 of a slat's width: drawn as dots, no line)
  - laid end to end down the trench floor over the drain (the sump the water runs in), so the floor in use is a chain
    of them, never one; each board sits a little differently on the soft floor (tilt, one end sunk)
  - wood: pale grey-brown when dry and sun-bleached on the slat TOPS, darker and browner on the sides, the runners
    darkest (always wet); each tone set = 3 flat tones (lit top / mid side / shade) with the timber grain drawn faint
  - wear + dirt: MUD on the runners low (they stand in it) and in patches on the slat tops where boots carried it,
    thickest toward the board ends (men step on at the ends); the slat tops in the walking line stay pale (boots wipe)
  - damage a board that has stood a while has: a SNAPPED slat (two halves, the broken ends dropped into the gap), a
    MISSING slat (only its nails left in the runners), the whole board sunk at one end into the mud
  - line: a dark brown shell round every slat and runner (~3 mm = 4 % of a slat's width: the parts stay apart at 3 m)
DRAWN LOOK: drawn.mat 3 tones + timberHD grain (raw paint), own colours, shell line; the floor it lies on = trench.py."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

LENGTH, WIDTH, SLAT_W, SLAT_T, GAP = 1.83, 0.56, 0.075, 0.022, 0.035
RUN = (0.05, 0.075)                       # runner width, height (on edge)
LINE = "#2e2116"
WOOD = [("#8c8270", "#6b6252", "#433c32"),       # NO PLASTIC 2026-12-04: grey weathered (v2 #a8916c read crate-yellow, too clean)
        ("#867a64", "#675c4a", "#41372b")]       # browner, wetter
RUNNER = ("#6e6352", "#554b3e", "#363028")       # low in the wet: darker
WEAR, GRIME, DAMP = "#aea38c", "#2a2219", "#5f584b"      # pale worn edge line, joint grime, damp boot-trodden patches
GRAIN = [("planksHD", 0.3, 0.12)]                # NO PLASTIC (1): grain at the seen size
MUD = "#5e4630"      # v1 #4e3a26 read as black burn marks on the slats


def _box(bm, c, s, rot=0.0):
    r = bmesh.ops.create_cube(bm, size=1.0)["verts"]
    for v in r:
        p = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])); p.rotate(__import__("mathutils").Euler((rot, 0, 0)))
        v.co = p + Vector(c)


def board(name, loc=(0, 0, 0), yaw=0.0, seed=0, broken=-1, missing=-1, sink=(0.0, 0.0)):
    """one duckboard, origin = the middle of its underside, long along local x. broken / missing = slat index or -1.
    sink = (pitch, roll) radians: one end / one side down in the mud. -> [objects] (root first, the rest parented)"""
    rnd = random.Random(seed); random.seed(seed)          # parts.board's crooked ends use the random module
    tone = WOOD[seed % len(WOOD)]
    ms = D.mat(f"duckboard_slat{seed % len(WOOD)}", tone, tex="timberHD", metres=0.5, amt=0.3, along="Y", spots=[(MUD, 5.0, 0.37)], ao=0.7,
               grain=GRAIN, layers=[(DAMP, 2.5, 0.45, 0.25)], edges=(WEAR, 0.025, 0.4), ao_col=GRIME, ao_dist=0.04, sat=1.0)      # slats run across (y): grain along them
    mr = D.mat("duckboard_runner", RUNNER, tex="timberHD", metres=0.5, amt=0.2, dirt=(MUD, -0.03, 0.03, 0.8), ao=0.7, grain=GRAIN,
               ao_col=GRIME, ao_dist=0.04, sat=1.0)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.2
    parts = []
    for s in (-1, 1):
        parts.append(P.board(name + "_runner", (LENGTH, RUN[0], RUN[1]), (0, s * 0.2, RUN[1] / 2), mr, bev=0.004))
    n = int((LENGTH - 0.04) / (SLAT_W + GAP)); x0 = -(n - 1) * (SLAT_W + GAP) / 2
    nails = bmesh.new()
    for i in range(n):
        x = x0 + i * (SLAT_W + GAP) + rnd.uniform(-0.006, 0.006)
        for s in (-1, 1):                                   # the nails stay even where the slat is gone
            for dx in (-0.02, 0.02):
                bmesh.ops.create_cone(nails, cap_ends=True, segments=8, radius1=0.004, radius2=0.0035, depth=0.003,
                                      matrix=__import__("mathutils").Matrix.Translation((x + dx, s * 0.2 + rnd.uniform(-0.006, 0.006), RUN[1] + (0 if i == missing else SLAT_T) + 0.0012)))
        if i == missing: continue
        z = RUN[1] + SLAT_T / 2
        if i == broken:                                     # snapped at the left runner's inside: the two ends drop into the gap
            a = P.board(name + "_slatA", (SLAT_W, 0.30, SLAT_T), (x, -0.13, z), ms, rot=(math.radians(-14), 0, 0), flat=True)
            b = P.board(name + "_slatB", (SLAT_W, 0.23, SLAT_T), (x, 0.165, z - 0.012), ms, rot=(math.radians(11), math.radians(4), 0), flat=True)
            a.location.z -= 0.025; b.location.z -= 0.005; parts += [a, b]
            continue
        parts.append(P.board(name + "_slat", (SLAT_W, WIDTH + rnd.uniform(-0.015, 0.015), SLAT_T), (x, rnd.uniform(-0.01, 0.01), z), ms))
    me = bpy.data.meshes.new(name + "_nails"); nails.to_mesh(me); nails.free()
    nail = P.obj(name + "_nails", me, D.mat("duckboard_nail", ("#4a4440", "#3a3430", "#2a2420"), soft=0.05))
    lines = P.shell([p for p in parts], LINE, thick=0.003)
    for o in parts + [nail] + lines: o.parent = root
    root.location = loc; root.rotation_euler = (sink[1], sink[0], yaw)
    return [root] + parts + [nail] + lines


VIEWS = [  # (name, camera, aim, lens)  trench floor at z -1.65, the chain runs along x at y 0.02
    ("close", (-0.55, -0.32, -0.9), (-0.95, 0.05, -1.6), 30),          # one board from a man's knee: slats, gaps, nails, grain, mud
    ("in_use", (-3.6, -0.15, -0.05), (1.5, 0.05, -1.5), 22),           # down the trench: the chain on the floor, a man's eye
    ("damaged", (1.25, -0.42, -1.05), (0.95, 0.05, -1.62), 30),        # the snapped slat + the missing one
    ("top", (-0.3, -0.05, 1.3), (0.4, 0.05, -1.65), 24)]                # from above the bay: the whole chain                   # from the parados: the whole chain in the bay
OWN_GROUND = True


def demo():
    """for show.py: a trench bay (trench.ground, the floor only dressed) with a chain of four boards end to end, one
    sunk at its end, one snapped + missing a slat, a spare leaning on the rear wall"""
    T = importlib.import_module("trench"); importlib.reload(T)
    g = T.ground("trench_ground", -4.0, 4.0, None); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    out = [g]

    def floor(x, y):
        hp, _ = T._cast(dg, (x, y, 0.5), (0, 0, -1)); return hp.z if hp is not None else T.FLOOR_D      # the ground only: a board built earlier lifted the next one
    for i, (x, kw) in enumerate(((-2.8, {}), (-0.92, dict(sink=(math.radians(1.6), 0))), (0.94, dict(broken=6, missing=9)), (2.8, dict(sink=(0, math.radians(-2)))))):
        z = max(floor(x + dx, dy) for dx in (-0.8, 0, 0.8) for dy in (-0.2, 0.2)) - 0.015      # rests on the high spots, sunk a little
        out += board(f"duckboard_{i}", (x, 0.02, z), math.radians(random.Random(i).uniform(-1.5, 1.5)), seed=i + 1, **kw)
    sp = board("duckboard_spare", (-3.3, -0.47, floor(-3.3, -0.3) + 0.9), 0.0, seed=7)      # stood on end against the rear wall, slats to the bay
    sp[0].rotation_euler = (0, math.radians(-80), math.radians(-90)); out += sp
    out += P.shell([g], T.LINE, thick=0.012)
    return out

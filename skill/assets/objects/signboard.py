"""OBJECT: WW1 TRENCH SIGN BOARDS (hand-painted direction / warning boards nailed to a stake in the trench floor).
No ref video has a trench sign: built from real-world knowledge (British trenches 1915-18 named their trenches after
London streets, "PICCADILLY CIRCUS", "REGENT STREET", and painted direction and warning boards on any plank to hand).
The drawing follows the ref signs (signboard/ref/: Grave Bell name board = flat pale board, dark line, crisp readable
dark lettering; Mine Salting board = pale planks, painted words in a hand-cut face, board lines between planks).

WHAT A REAL ONE IS (the feature list this file builds):
  - BOARD: one or two rough planks (a box lid, a duckboard slat) ~0.6-1.0 x 0.14-0.18 m, ~22 mm thick, sawn ends a
    little out of square; a direction board gets a POINTED end (the arrow), two-line boards are two planks with a
    6 mm gap between them, one line of words per plank
  - STAKE: a square picket ~6 x 6 cm, driven into the trench floor ~15 cm (the foot sits IN the mud), the board nailed
    on its face at eye height (1.2-1.5 m over the floor)
  - LETTERING: real readable words painted freehand with a brush: block capitals of a hand face (Segoe Print Bold),
    each word wobbling on its baseline, the stroke edges uneven; white paint on a dark tarred board or bare wood, black
    paint on a whitewashed board; lettering fills ~85 % of the plank
  - TEXTS (real WW1 trench signs): "PICCADILLY CIRCUS", "TO FIRING LINE" + a painted arrow on a pointed board,
    "DANGER" / "SNIPER", "KEEP YOUR" / "HEAD DOWN"
  - NAILS: rusty round heads, two per plank at the stake; a rust run streaks down the board from each one (wet)
  - DAMAGE: CHIPPED PAINT (the board's paint and the lettering worn through to the wood in patches), a SPLIT PLANK (a
    wedge crack running in from one end along the grain), ONE SIGN HANGING ASKEW from its last nail (~20 deg, the
    other nail's hole left empty and dark)
  - SURFACES + TONES (3 flat tones each, drawn.mat): bare deal wood pale yellow-brown + timberHD grain as raw paint;
    whitewash off-white; tar black-brown (lifted: AgX crushes near-black); stake weathered grey-brown; paint white /
    black; rust red-brown
  - WEAR + DIRT, and why: mud splashed up the stake's foot (trench floor), grime low on the boards, chips at random
  - LINE: a dark shell of each part's own colour, 3 mm (crate / duckboard)
DRAWN LOOK: drawn.mat (3 tones + texture as raw paint, own colours), parts.shell line."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

FONT = r"C:\Windows\Fonts\segoeprb.ttf"           # Segoe Print Bold: brush capitals; Ink Free if missing
FONT2 = r"C:\Windows\Fonts\Inkfree.ttf"
T_, GAP, STK = 0.022, 0.006, 0.06                  # plank thickness, gap between planks, stake side
WOOD = ("#a69676", "#837459", "#524837")           # NO PLASTIC 2026-12-04: grey weathered deal (was #d2b17c, crate-yellow)
WASH = ("#cdc6b3", "#b2aa96", "#847c6b")           # whitewash, faded + dirtied (was #ebe3cf, clean)
TAR = ("#5a524a", "#46403a", "#302c28")            # tarred board, lifted (AgX MHC crushes near-black)
STAKE = ("#8a857a", "#6a6559", "#433f37")          # = fence posts
P_WHITE = ("#dcd5c3", "#c3bba8", "#948c7a")        # faded paint
P_BLACK = ("#3a3631", "#312d29", "#26231f")
WEAR, GRIME, DAMP = "#b8b09c", "#2a2219", "#5c5547"      # pale worn edge line, grime in the joints, damp low on the stake
GRAIN = [("planksHD", 0.3, 0.12)]
RUST = ("#a0582c", "#7e4220", "#4f2913")
MUD = "#5a4128"
LINES = {"wood": "#3a2615", "wash": "#4a4232", "tar": "#1f1b17", "stake": "#2b241c"}
BOARDS = {"wood": WOOD, "wash": WASH, "tar": TAR}


def _mats(board, paint):
    bt = BOARDS[board]
    pt = P_WHITE if paint == "white" else P_BLACK
    return dict(
        board=D.mat("signboard_" + board, bt, tex="timberHD", metres=0.45, amt=0.25 if board == "wood" else 0.14,
                    spots=None if board == "wood" else ("#857258", 16.0, 0.34), dirt=(MUD, -0.11, -0.05, 0.6), ao=0.6, sat=1.0,
                    grain=GRAIN, layers=[(bt[1], 3.0, 0.35, 0.3)], edges=(WEAR, 0.03, 0.5), ao_col=GRIME, ao_dist=0.04),
        paint=D.mat("signboard_paint_%s_%s" % (paint, board), pt, soft=0.05, spots=(bt[1], 26.0, 0.28),      # chipped through to the board
                    grain=[("planksHD", 0.3, 0.14)], layers=[(pt[1], 4.0, 0.4, 0.3)], sat=1.0),      # faded patchy paint, the board's grain through it
        stake=D.mat("signboard_stake", STAKE, tex="timberHD", metres=0.5, along="Z", dirt=(MUD, 0.05, 0.4, 0.8), ao=0.6, grain=GRAIN,
                    layers=[(DAMP, 4.0, 0.8, 0.3, 0.0, 0.6)], edges=(WEAR, 0.04, 0.5), ao_col=GRIME, ao_dist=0.04, sat=1.0),
        rust=D.mat("signboard_rust", RUST, soft=0.1, spots=("#3b2a20", 12.0, 0.3)),
        streak=D.mat("signboard_streak", ("#8a4a26", "#7a4022", "#5e311a"), soft=0.0),
        hole=D.mat("signboard_hole", ("#1f1813", "#1f1813", "#1f1813"), soft=0.0))


def _plank(name, w, h, m, rnd, point=0.0, split=None):
    """one plank in the XZ plane, front face at y 0 looking -y, back at y T_. point = length of a pointed +x end;
    split = (v, depth): a wedge crack in from the +x end at height v"""
    def j(): return rnd.uniform(-0.004, 0.004)
    a, b = -w / 2, w / 2
    pts = [(a + j(), -h / 2), (b - point + j(), -h / 2)]
    if point: pts.append((b, 0.0))
    elif split:
        v, d = split
        pts += [(b + j(), -h / 2 + 0.002), (b, v - 0.014), (b - d * 0.55, v - 0.0045), (b - d, v), (b - d * 0.5, v + 0.005), (b, v + 0.014)]      # wide enough to read past 1 m
    else: pts.append((b + j(), -h / 2 + 0.003))
    pts += [(b - point + j(), h / 2), (a + j(), h / 2 - 0.002)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, 0.0, z)) for x, z in pts])
    if f.normal.y > 0: f.normal_flip()
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); vs = [e for e in ex["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=vs, vec=(0, T_, 0)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])      # the concave caps (split, point)
    if split:      # the crack: its torn walls pale fresh wood (the lighter edge), a dark backing behind the gap (reads as a deep crack)
        for f_ in bm.faces:
            c = f_.calc_center_median()
            if abs(f_.normal.y) < 0.5 and c.x > b - d - 0.002 and abs(c.z - v) < 0.016 and c.x < b - 0.001: f_.material_index = 1
        bk = [bm.verts.new((x, T_ + 0.0008, z)) for x, z in ((b, v - 0.015), (b, v + 0.015), (b - d - 0.004, v))]
        bm.faces.new(bk).material_index = 2
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, m)
    if split:
        o.data.materials.append(D.mat("signboard_crack_fresh", ("#b8a37e", "#9c8762", "#6e5c40"), soft=0.1, sat=0.9))
        o.data.materials.append(D.mat("signboard_crack_dark", ("#2a2016", "#241b13", "#1e1711"), soft=0.0, sat=1.0))
    return o


def _text(name, body, w, h, m, rnd):
    """brush lettering fitted into w x h, flat in XZ facing -y, centred on 0: the baseline wobbles, the strokes are uneven"""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = 1.0; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    fp = FONT if os.path.exists(FONT) else FONT2
    if os.path.exists(fp): cu.font = bpy.data.fonts.load(fp, check_existing=True)
    tmp = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(tmp); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    s = min(w / (max(xs) - min(xs)), h / (max(ys) - min(ys))); cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    ph, tilt = rnd.uniform(0, 50), rnd.uniform(-0.025, 0.025)
    for v in me.vertices:
        x, y = (v.co.x - cx) * s, (v.co.y - cy) * s
        y += h * (0.07 * noise.noise(Vector((x * 6.0, ph, 0.0))) + tilt * x / max(w, 0.1))              # the hand drifts off the line
        x += h * 0.025 * noise.noise(Vector((x * 70, y * 70, ph))); y += h * 0.025 * noise.noise(Vector((x * 70, y * 70, ph + 9)))   # brush edge
        v.co = (x, 0.0, y)
    return P.obj(name, me, m)


def _arrow(name, w, h, m):
    """a painted arrow pointing +x, flat in XZ facing -y"""
    bm = bmesh.new(); s = h * 0.16
    pts = [(-w / 2, -s), (w / 2 - h * 0.5, -s * 0.8), (w / 2 - h * 0.55, -h / 2), (w / 2, 0.02 * h), (w / 2 - h * 0.5, h / 2), (w / 2 - h * 0.45, s * 0.9), (-w / 2, s * 1.1)]
    f = bm.faces.new([bm.verts.new((x, 0.0, z)) for x, z in pts])
    if f.normal.y > 0: f.normal_flip()
    bmesh.ops.triangulate(bm, faces=[f]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, m)


def _nail(name, m, at, r=0.0055):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r, radius2=r * 0.75, depth=0.004,
                          matrix=Matrix.Translation(at) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, m)


def _flat(name, pts, m):
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new(p) for p in pts])
    if f.normal.y > 0: f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return P.obj(name, me, m)


def sign(name, lines, loc=(0, 0, 0), face=(0, -1), board="wash", paint="black", w=0.9, h=0.16, up=1.4,
         arrow=False, split=None, askew=0.0, stake=1.65, seed=0):
    """one sign on its stake. lines = the words, one plank each (top first). loc = the stake's foot (put it ~15 cm
    under the ground), face = the (x, y) way the words look. up = the boards' middle above the foot. arrow = a pointed
    +x end with a painted arrow after the words. split = plank index that has a wedge crack. askew = radians the
    boards swing round their last nail (hangs off the +x nail, the -x one pulled out). -> [root, parts...]"""
    rnd = random.Random(seed); M = _mats(board, paint)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.2
    parts, decals, wood = [], [], []
    st = P.rbox(name + "_stake", (STK, STK, stake), (0, T_ + STK / 2, stake / 2), M["stake"], 0.01)
    n = len(lines); tot = n * h + (n - 1) * GAP
    nx = 0.0                                                      # the nails go through the stake, at x 0 of the board
    board_parts = []
    for i, words in enumerate(lines):
        zc = up + tot / 2 - h / 2 - i * (h + GAP)
        pl = _plank(name + "_plank", w, h, M["board"], rnd, point=h * 0.55 if arrow else 0.0,
                    split=(rnd.uniform(-0.02, 0.025), w * 0.28) if split == i else None)
        pl.location = (0, 0, zc); board_parts.append(pl); wood.append(pl)
        tw = w * (0.62 if arrow else 0.86) - (h * 0.55 if arrow else 0.0); tx = -w * 0.17 if arrow else 0.0
        if split == i: tw = min(tw, w * 0.62); tx = -w * 0.14 if not arrow else tx       # the words stop short of the crack
        tx_ = _text(name + "_txt", words, tw, h * 0.64, M["paint"], rnd); tx_.location = (tx, -0.0009, zc); decals.append(tx_)
        if arrow:
            ar = _arrow(name + "_arw", w * 0.2, h * 0.5, M["paint"]); ar.location = (w * 0.24, -0.0009, zc); decals.append(ar)
        for dz in (-h * 0.25, h * 0.25):                          # two nails into the stake, a rust run under each
            if askew and not (i == 0 and dz < 0):                  # hangs off ONE nail: the others pulled out, a hole each
                hl = P.cyl(name + "_hole", 0.0035, 0.0006, (nx, -0.0004, zc + dz), M["hole"], seg=10); hl.rotation_euler.x = math.pi / 2; board_parts.append(hl); continue
            nl = _nail(name + "_nail", M["rust"], (nx + rnd.uniform(-0.006, 0.006), -0.002, zc + dz)); board_parts.append(nl)
            ln = rnd.uniform(0.025, 0.06); x0_ = nl.data.vertices[0].co.x
            board_parts.append(_flat(name + "_streak", [(x0_ - 0.003, -0.0006, zc + dz - 0.004), (x0_ + 0.003, -0.0006, zc + dz - 0.004), (x0_ + 0.0008, -0.0006, zc + dz - ln)], M["streak"]))
    if askew:                                                     # hangs from the top plank's lower nail: swing every board part round it
        piv = Vector((nx, 0, up + tot / 2 - h / 2 - h * 0.25))
        R = Matrix.Translation(piv) @ Matrix.Rotation(askew, 4, "Y") @ Matrix.Translation(-piv)
        for o in board_parts + decals: o.matrix_basis = R @ o.matrix_basis
    lines_ = P.shell(wood, LINES[board], thick=0.003) + P.shell([st], LINES["stake"], thick=0.003)
    allp = [st] + board_parts + decals + lines_
    for o in allp: o.parent = root
    root.location = loc; root.rotation_euler.z = math.atan2(face[0], -face[1])
    return [root] + allp


# ---- the demo: four signs in the approved trench bay (trench.demo: floor -1.65, rear wall -y, fire step +y, bay x -4..4)
import trench as TR
COL = (1.6, 0.95)
SIGNS = [  # (name, lines, (x, y), face, board, paint, kw)
    ("sg_picc", ["PICCADILLY CIRCUS"], (-1.3, -0.24), (-0.5, 0.86), "wash", "black", dict(w=0.98, h=0.17, up=1.55, seed=1)),
    ("sg_snip", ["DANGER", "SNIPER"], (0.75, 0.36), (-0.45, -0.89), "tar", "white", dict(w=0.62, h=0.15, up=1.42, seed=2)),
    ("sg_head", ["KEEP YOUR", "HEAD DOWN"], (2.95, -0.24), (-0.35, 0.94), "wood", "black", dict(w=0.7, h=0.15, up=1.5, split=1, askew=math.radians(-19), seed=3)),
    ("sg_fire", ["TO FIRING LINE"], (3.45, 0.12), (-1.0, 0.0), "wash", "black", dict(w=0.9, h=0.16, up=1.5, arrow=True, seed=4))]

VIEWS = [  # (name, camera, aim, lens)
    ("close", (-2.05, 0.75, -0.2), (-1.3, -0.24, -0.27), 22),          # PICCADILLY CIRCUS at arm's length: lettering, chips, nails
    ("in_use", (-3.4, 0.1, -0.05), (2.0, 0.0, -0.6), 22),              # a man's eye down the bay: three signs on their stakes
    ("worn", (2.25, 0.7, -0.15), (2.95, -0.24, -0.36), 26),            # KEEP YOUR HEAD DOWN hanging off its last nail, the split plank
    ("arrow", (2.3, 0.55, -0.1), (3.45, 0.12, -0.3), 26)]            # the pointed TO FIRING LINE board + the danger board's back
OWN_GROUND = True


def demo():
    importlib.reload(TR)
    out = TR.demo()
    for nm, ln, (x, y), f, b, p, kw in SIGNS:
        z = TR.height(x, y, -4.0, 4.0, COL) - 0.15
        out += sign(nm, ln, (x, y, z), f, b, p, **kw)
    return out

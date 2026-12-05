"""OBJECT: WW1 DUGOUT BUNK (two-tier timber bunk of a British / German front-line dugout, 1915-18). No ref video has a
WW1 bunk: built from real-world knowledge; the drawing treatment follows the prison bunks of "The Prisoner Who Tunneled
Into a Bank" (crops in bunk/ref/: 27 s = the blanket, 38 s = the frame): the blanket is a few BIG soft rolling ridges
in hard flat tones (no small crinkles), one plain stripe across it; the frame is thin straight members with a line.

WHAT A REAL ONE IS (the feature list this file builds):
  - FRAME: four ROUGH POSTS (sawn pit-prop timber ~10 x 10 cm, 1.75 m: under the dugout's ~1.9 m roof), SIDE RAILS
    12 x 6 cm nailed to the posts' inside faces at two heights (lower bed 0.38 m, upper bed 1.18 m: a man sits on
    the lower bed without hitting the upper), END RAILS butting between them, a low STRETCHER at each end ~0.12 m
    (the one the boots kick); every member a little crooked (parts.board / own wobble), no two the same
  - BED per tier ~1.82 x 0.66 m inside the rails (= 1.9 x 0.7 m over the rails):
      lower = CHICKEN WIRE stapled over the rails, SAGGING in the middle (8 cm: men slept on it for months), drawn as a
              hexagon-ish lozenge mesh of ~5 cm cells (real 25 mm cells alias to grey mush at 2 m: the cell is drawn
              at the size the eye reads it), the floor seen through it
      upper = HESSIAN SACKING (sandbag cloth) stretched and nailed along the rails, a shallow sag, its weave faint
  - NAILS: dark round heads ~1 cm at every joint and along the sacking's edge (dots, no line of their own)
  - BLANKET: grey army wool, one dark stripe near each end; lower bed = RUMPLED (three big rolling ridges, pushed back
    at the head into a roll, its sides hanging over the rails); upper bed = FOLDED in a stack of three layers at the foot
  - KIT BAG: a khaki canvas sausage bag (~0.6 m, 0.3 m round), its neck cord tied, hung by a cord loop on a NAIL in the
    foot-end front post; it hangs a little away from the post and dented where it rests on it
  - CANDLE: a stub (~6 cm of wax with a run of drips) stuck in a flat round TIN (a cigarette-tin lid) on top of the
    head-end front post, lit: a small flame
  - WOOD: damp-darkened softwood, 3 flat tones (lit / side / shade) with timberHD grain faint along each member;
    posts darkest at the foot; MUD splashed on the lower stretchers + the lower side rail (boots, the wet floor),
    thickest low on the post feet
  - LINE: a dark brown shell round every timber, the blanket and the bag (~3 mm: the joints stay apart at 3 m)
DRAWN LOOK: drawn.mat 3 tones + tex_pack paint, own colours (FLOOR emission); the wire = its own see-through drawn mat.
in use: against a plank dugout wall, a lit lantern (lantern.py, used unedited) on a nail beside it."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
import drawn as D; importlib.reload(D)
from cl_lib import hx4

PX, PY, PH = 1.02, 0.44, 1.75          # post centres +-x, +-y; post height
PS = 0.10                                # post section
RAIL_H, RAIL_T = 0.12, 0.06
BEDS = (0.38, 1.18)                      # side rail centre heights
IX, IY = 0.91, 0.33                      # inside half-size of a bed
LINE = "#2a1f15"
WOOD = ("#7f6b52", "#5f4f3c", "#3b3126")          # damp-darkened softwood
POSTW = ("#776450", "#594a39", "#372e24")
MUD = "#563c27"      # wet clay: #6e4528 vanished into the lit timber (measured #7a5c39), #4c3322 read as cow-print patches
BLANKET = ("#77736a", "#5b5850", "#3e3c38")       # army grey wool, warmed by use (v1 #7c7b76 read as grey plastic)
STRIPE = ("#4a4038", "#3a322c", "#28221e")
SACK = ("#b09a6e", "#8c7a54", "#5c4f36")          # hessian
BAG = ("#736c52", "#58533f", "#3a372a")      # v2 #857c5c read pale at distance      # #8f8458 measured #8c7b40: yellow jar           # khaki canvas
WAX = ("#efe6cc", "#cfc4a6", "#9a9078")
TIN = ("#8a8a80", "#6a6a62", "#45453f")
NAIL = ("#4a4440", "#3a3430", "#2a2420")
WIRE = "#55554f"


def _mats():
    return dict(
        rail=D.mat("bunk_rail", WOOD, tex="timberHD", metres=0.5, amt=0.3, ao=0.4),
        low=D.mat("bunk_rail_low", WOOD, tex="timberHD", metres=0.5, amt=0.3, spots=(MUD, 9.0, 0.42), ao=0.4),      # dirt by height showed nothing on these short members (measured): patchy clay
        end=D.mat("bunk_end", WOOD, tex="timberHD", metres=0.5, amt=0.3, along="Y", ao=0.4),
        endlow=D.mat("bunk_end_low", WOOD, tex="timberHD", metres=0.5, amt=0.3, along="Y", spots=(MUD, 9.0, 0.52), ao=0.4),
        post=D.mat("bunk_post", POSTW, tex="timberHD", metres=0.5, amt=0.3, along="Z", dirt=(MUD, -0.875, -0.6, 0.85), ao=0.4),
        blanket=D.mat("bunk_blanket", BLANKET, tex="strawHD", metres=0.12, amt=0.22, grain=[("plasterHD", 0.4, 0.12)], soft=0.1, ao=0.75, ao_col="#2c2620", ao_dist=0.05, sat=1.0, layers=[("#6a6356", 3.0, 0.35, 0.2)]),      # wool weave + body-worn browner patches
        stripe=D.mat("bunk_stripe", STRIPE, tex="strawHD", metres=0.12, amt=0.22, grain=[("plasterHD", 0.4, 0.12)], soft=0.1, ao=0.75, ao_col="#2c2620", ao_dist=0.05, sat=1.0),
        sack=D.mat("bunk_sack", SACK, tex="canvasHD", metres=0.06, amt=0.26, grain=[("plasterHD", 0.8, 0.1)], ao=0.7, ao_col="#3a2c1c", ao_dist=0.05, sat=0.9,
                   layers=[("#8f8160", 3.0, 0.4, 0.2)]),      # sandbagHD read as cobbles at bed size
        bag=D.mat("bunk_bag", BAG, tex="canvasHD", metres=0.12, amt=0.24, along="Z", grain=[("plasterHD", 0.8, 0.1)], dirt=(MUD, -0.62, -0.46, 0.5), ao=0.7, ao_col="#2e2618", ao_dist=0.05, sat=0.85),
        wax=D.mat("bunk_wax", WAX, soft=0.1), tin=D.mat("bunk_tin", TIN, soft=0.1),
        nail=D.mat("bunk_nail", NAIL, soft=0.05), cord=D.mat("bunk_cord", ("#9c8860", "#7a6a48", "#4e4430"), soft=0.05))


def wire_mat():
    """chicken wire: a lozenge mesh of 5 cm cells drawn on the object's (x, y) in metres, the holes see-through"""
    m = bpy.data.materials.get("bunk_wire")
    if m: return m
    m = bpy.data.materials.new("bunk_wire"); m.cycles.emission_sampling = "NONE"; m.surface_render_method = "DITHERED"
    N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); tc = N.new("ShaderNodeTexCoord"); sx = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sx.inputs[0])

    def M(op, a, b=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    cell, w = 0.05, 0.09                                     # cell (m), wire = 9 % of a cell each side (~4.5 mm drawn)
    lines = []
    for sgn in (1, -1):
        d = M("DIVIDE", M("ADD", sx.outputs["X"], M("MULTIPLY", sx.outputs["Y"], sgn * 1.6)), cell)      # 1.6: lozenges longer than wide (the hexagon's look)
        lines.append(M("GREATER_THAN", M("ABSOLUTE", M("SUBTRACT", M("FRACT", d), 0.5)), 0.5 - w))
    mask = M("MAXIMUM", *lines)
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = hx4(WIRE); e.inputs["Strength"].default_value = 1.0
    t = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.name = "FLOOR"
    L.new(mask, mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _sheet(name, z0, sag, m, nx=40, ny=16, lift=0.0):
    """a bed surface over the inside of a tier: top of the rails at z0, sagging `sag` in the middle"""
    bm = bmesh.new(); vs = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            x = -IX - 0.02 + (2 * IX + 0.04) * i / nx; y = -IY - 0.03 + (2 * IY + 0.06) * j / ny
            fx, fy = min(1.0, abs(x) / IX), min(1.0, abs(y) / IY)
            row.append(bm.verts.new((x, y, z0 + lift - sag * (1 - fx ** 2) * (1 - fy ** 4))))
        vs.append(row)
    for i in range(nx):
        for j in range(ny): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, m)


def _blanket(name, x0, x1, top, sag, mats, seed, roll=True):
    """a rumpled blanket from x0 to x1 over a sagging bed (top = the bed's rail top), big soft ridges, sides hanging
    over the rails, a roll where it is pushed back at x0, a dark stripe near the x1 end"""
    rnd = random.Random(seed); bm = bmesh.new(); nx, nv = 56, 30; hw = IY + 0.075; drop = 0.13
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]
    vs = []
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx; row = []
        for j in range(nv + 1):
            v = -hw - drop + 2 * (hw + drop) * j / nv
            fx = min(1.0, abs(x) / IX)
            bed = top + 0.012 - sag * (1 - fx ** 2) * (1 - min(1.0, abs(v) / IY) ** 4)
            ridge = (0.075 * math.sin(x * 6.5 + v * 4.0 + ph[0]) + 0.035 * math.sin(x * 11.0 - v * 6.0 + ph[1])
                     + 0.02 * math.sin(v * 9.0 + ph[2]))      # few BIG ridges (ref 27 s): small crinkles read as a flat slab * max(0.0, 1 - (abs(v) / hw) ** 3)
            ridge = max(ridge, -0.004) + 0.02
            if abs(v) <= hw:
                p = (x, v, bed + ridge)
            else:                                            # over the rail and down its outer face
                d = abs(v) - hw; a = min(d / 0.06, 1.0) * math.pi / 2
                y = math.copysign(hw + 0.04 * math.sin(a) + 0.01 + 0.03 * max(0, d - 0.06) * math.sin(x * 7 + ph[3]), v)
                p = (x, y, top + 0.02 + 0.04 * math.cos(a) - max(0.0, d - 0.06) - 0.04 * (1 - math.cos(a)))
            row.append(bm.verts.new(p))
        vs.append(row)
    stripe = lambda xm: 0.12 < (x1 - xm) < 0.2
    for i in range(nx):
        for j in range(nv):
            f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
            f.material_index = 1 if stripe(x0 + (x1 - x0) * (i + 0.5) / nx) else 0
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.012)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, mats["blanket"]); o.data.materials.append(mats["stripe"]); out = [o]
    if roll:                                                 # pushed back at the head: a soft roll across the bed
        r = P.tube(name + "_roll", [(x0 + 0.02, -hw - 0.03, top + 0.03), (x0 - 0.01, -0.1, top + 0.07), (x0 + 0.01, 0.12, top + 0.065), (x0 - 0.01, hw + 0.03, top + 0.03)], 0.055, mats["blanket"])
        r.data.bevel_resolution = 4; out.append(r)
    return out


def _folded(name, x, top, mats):
    """the folded blanket: three stacked layers, each a little off the one below, the stripe showing on the top layer"""
    out = []
    for k in range(3):
        o = P.rbox(f"{name}_{k}", (0.42 - k * 0.012, 0.58 - k * 0.02, 0.045), (x + (k - 1) * 0.012, (k - 1) * 0.008, top + 0.025 + k * 0.042), mats["blanket"], bevel=0.05, rot=(0, 0, math.radians((k - 1) * 2.5)))
        out.append(o)
    out.append(P.rbox(name + "_stripe", (0.07, 0.56, 0.046), (x + 0.12, 0.008, top + 0.025 + 2 * 0.042 + 0.002), mats["stripe"], bevel=0.05, rot=(0, 0, math.radians(2.5))))
    return out


def _kitbag(name, nail, mats):
    """a canvas kit bag hanging by its cord from the nail at `nail` (it sticks out +x from the post face)"""
    nx_, ny_, nz_ = nail; cx = nx_ - 0.06; top = nz_ - 0.16      # its side rests on the post face
    prof = [(0.0, -0.56), (0.13, -0.555), (0.178, -0.52), (0.188, -0.42), (0.182, -0.22), (0.176, -0.11), (0.165, -0.06), (0.12, -0.03), (0.06, -0.01), (0.045, 0.0), (0.0, 0.0)]      # square shoulders: a tapered top read as a bottle      # a fat sausage slumped low, gathered at the neck
    body = P.lathe(name, [(r, z) for r, z in prof], (cx + 0.13, ny_, top), mats["bag"], seg=28, scale=(0.72, 1.0, 1.0), rot=(0, math.radians(4), 0))
    for v in body.data.vertices:      # the cord gathers the mouth into pleats; the body slumps with soft dents
        th = math.atan2(v.co.y, v.co.x); g = max(0.0, (v.co.z + 0.09) / 0.09)
        k = 1 + 0.16 * g * math.sin(9 * th) + 0.04 * math.sin(3 * th + v.co.z * 11)
        v.co.x *= k; v.co.y *= k
    neck = P.lathe(name + "_neck", [(0.0, 0.0), (0.05, 0.0), (0.045, 0.02), (0.06, 0.045), (0.0, 0.05)], (cx + 0.13, ny_, top - 0.01), mats["bag"], seg=16)
    cord = P.tube(name + "_cord", [(cx + 0.13, ny_ + 0.02, top + 0.03), (nx_ + 0.02, ny_ + 0.01, nz_ + 0.012), (nx_ + 0.02, ny_ - 0.01, nz_ + 0.012), (cx + 0.13, ny_ - 0.02, top + 0.03)], 0.006, mats["cord"])
    return [body, neck, cord]


def _candle(name, at, mats, lit=True):
    """a stub of wax in a flat tin on the post top at `at`"""
    x, y, z = at
    tin = P.lathe(name + "_tin", [(0, 0), (0.042, 0), (0.044, 0.004), (0.045, 0.016), (0.041, 0.016), (0.04, 0.003), (0, 0.003)], (x, y, z), mats["tin"], seg=32)
    wax = P.lathe(name + "_wax", [(0, 0.003), (0.024, 0.003), (0.019, 0.012), (0.017, 0.05), (0.014, 0.056), (0.004, 0.058), (0, 0.058)], (x + 0.004, y, z), mats["wax"], seg=20)
    drip = P.lathe(name + "_pool", [(0, 0.003), (0.034, 0.003), (0.03, 0.009), (0, 0.011)], (x + 0.004, y, z), mats["wax"], seg=20)
    wick = P.cyl(name + "_wick", 0.0015, 0.012, (x + 0.004, y, z + 0.063), mats["nail"], seg=6)
    out = [tin, wax, drip, wick]
    if lit:
        L_ = importlib.import_module("lantern")
        fl = P.lathe(name + "_flame", [(0, 0.066), (0.006, 0.071), (0.0075, 0.079), (0.006, 0.088), (0.003, 0.096), (0, 0.103)], (x + 0.004, y, z), L_._flame_mat(), seg=16)
        fl.visible_shadow = False; out.append(fl)
    return out


def bunk(name, loc=(0, 0, 0), yaw=0.0, seed=0, worn=True, lit=True):
    """one two-tier bunk, origin = the middle of its foot print on the floor, long along local x, front = -y, head
    end = -x. worn = the wire sags deep. -> [root, ...]"""
    random.seed(seed); rnd = random.Random(seed); mats = _mats(); wood = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            wood.append(P.board(f"{name}_post", (PS + rnd.uniform(-0.01, 0.006), PS, PH + rnd.uniform(-0.03, 0.01)), (sx * PX, sy * PY, PH / 2), mats["post"]))
    for t, zc in enumerate(BEDS):
        for sy in (-1, 1):
            wood.append(P.board(f"{name}_rail", (2 * PX + PS, RAIL_T, RAIL_H), (0, sy * (PY - PS / 2 - RAIL_T / 2), zc), mats["low" if t == 0 else "rail"]))
        for sx in (-1, 1):
            wood.append(P.board(f"{name}_end", (RAIL_T, 2 * IY, RAIL_H * 0.85), (sx * (IX + RAIL_T / 2), 0, zc - 0.005), mats["end"]))
    for sx in (-1, 1):                                       # the low stretcher at each end, muddy
        wood.append(P.board(f"{name}_stretch", (0.05, 2 * PY + PS, 0.08), (sx * (PX + PS / 2 + 0.025), 0, 0.14), mats["endlow"]))
    tops = [zc + RAIL_H / 2 for zc in BEDS]
    sag_low = 0.08 if worn else 0.03
    wire = _sheet(name + "_wire", tops[0] + 0.002, sag_low, wire_mat(), nx=36, ny=12)
    sack = _sheet(name + "_sack", tops[1] + 0.004, 0.025, mats["sack"], lift=0.0)
    soft = _blanket(name + "_blanket", -0.12, IX + 0.03, tops[0] + 0.004, sag_low, mats, seed + 3)
    fold = _folded(name + "_folded", IX - 0.24, tops[1] - 0.004, mats)
    # nails: two at each rail end on the post faces, a row along the sacking's edge, the kit bag's nail
    nb = bmesh.new()

    def nail(p, axis, ln=0.004, r=0.006):
        q = Vector(axis).to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_cone(nb, cap_ends=True, segments=8, radius1=r, radius2=r * 0.85, depth=ln, matrix=Matrix.Translation(p) @ q)
    for zc in BEDS:
        for sx in (-1, 1):
            for sy in (-1, 1):
                yf = sy * (PY + PS / 2 + 0.0015)          # driven through the post into the rail: heads on the post's outer face
                for dz in (-0.03, 0.03): nail((sx * PX + rnd.uniform(-0.015, 0.015), yf, zc + dz), (0, sy, 0))
    for k in range(13):
        x = -IX + 2 * IX * k / 12
        for sy in (-1, 1): nail((x, sy * (IY + 0.03), tops[1] + 0.006), (0, 0, 1), r=0.005)
    bag_nail = (PX + PS / 2, -PY, 1.02)
    bmesh.ops.create_cone(nb, cap_ends=True, segments=8, radius1=0.003, radius2=0.003, depth=0.07, matrix=Matrix.Translation((bag_nail[0] + 0.035, bag_nail[1], bag_nail[2])) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bmesh.ops.create_cone(nb, cap_ends=True, segments=8, radius1=0.007, radius2=0.007, depth=0.003, matrix=Matrix.Translation((bag_nail[0] + 0.07, bag_nail[1], bag_nail[2])) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    me = bpy.data.meshes.new(name + "_nails"); nb.to_mesh(me); nb.free(); nails = P.obj(name + "_nails", me, mats["nail"])
    bag = _kitbag(name + "_kitbag", (bag_nail[0] + 0.06, bag_nail[1], bag_nail[2]), mats)
    head_post = next(o for o in wood if "_post" in o.name and o.location.x < 0 and o.location.y < 0)
    candle = _candle(name + "_candle", (head_post.location.x, head_post.location.y, head_post.location.z + head_post.dimensions.z / 2), mats, lit)
    inked = wood + [sack] + soft + fold + bag + candle[:3]
    lines = P.shell(wood + fold + candle[:3], LINE, thick=0.003) + P.shell([sack] + soft + bag, "#2c2a28", thick=0.004)
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.2
    every = wood + [wire, sack, nails] + soft + fold + bag + candle + lines
    for o in lines: o.visible_shadow = False
    for o in every: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, yaw)
    return [root] + every


VIEWS = [  # (name, camera, aim, lens)   bunk along x at y 0, front -y, head -x, its back to the wall at y 0.52
    ("close", (-0.75, -0.95, 1.05), (-0.25, 0.0, 0.42), 28),         # the lower bed: the wire at the head, the blanket pushed back into a roll
    ("in_use", (-0.5, -3.9, 1.5), (0.0, 0.2, 1.0), 24),            # the whole bunk against the dugout wall, lantern lit, a man's eye
    ("worn", (-1.55, -1.05, 0.62), (-0.5, 0.05, 0.3), 26),          # low at the head: the sagging wire, the muddy rail + stretcher
    ("upper", (-0.4, -1.1, 1.75), (0.6, 0.0, 1.25), 28)]             # the upper tier: sacking, the folded blanket, the candle


def demo():
    """for show.py: one bunk with its back to a plank dugout wall, a lit lantern on a nail in the wall at its head"""
    L_ = importlib.import_module("lantern")
    out = bunk("bunk", (0, 0, 0), 0.0, seed=2)
    random.seed(4)
    wall = D.mat("bunk_wall", ("#7a644a", "#5c4b37", "#3a2f23"), tex="timberHD", metres=0.6, amt=0.3, along="Z", dirt=(MUD, -0.95, -0.6, 0.8), ao=0.5)
    n0 = len(P.NEW); P.wall_boards("bunk_wallboard", wall, -2.6, 2.6, 0.0, 5.0, 0.53, face="y", thick=0.025)      # tall: no sky over a dugout wall
    boards = P.NEW[n0:]
    beam = P.board("bunk_wallbeam", (0.14, 0.14, 2.05), (-1.55, 0.47, 1.025), wall)
    roof = P.board("bunk_roofbeam", (5.2, 0.16, 0.16), (0, 0.44, 2.13), wall)      # the roof bearer: it is a dugout
    out += boards + [beam, roof] + P.shell(boards + [beam, roof], LINE, thick=0.003)
    nail_z = 1.5
    nail = P.cyl("bunk_lampnail", 0.0022, 0.09, (-1.55, 0.40 - 0.045, nail_z), D.mat("bunk_nail", NAIL), rot=(math.pi / 2, 0, 0), seg=8)
    out += [nail] + L_.lantern("bunk_lantern", (-1.55, 0.40 - 0.078, nail_z + 0.0022 - L_.ring_top()), 0.0, lit=True, lamp=True)
    return out

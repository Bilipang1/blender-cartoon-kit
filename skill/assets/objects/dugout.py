"""OBJECT: CORRUGATED-TIN DUGOUT ENTRANCE (WW1 "elephant iron" shelter door in the trench wall). Batch (trench kit).
No ref video has one: built from real WW1 knowledge (British front 1916-18); the drawing treatment of a dark doorway in
an earth face follows the Mine Salting entrance (dugout/ref/: a timber frame, the inside graded to dark with depth).

WHAT A REAL WW1 DUGOUT ENTRANCE IS (the feature list this file builds):
  - ELEPHANT IRON: curved corrugated-iron sheets (~3 in / 76 mm pitch, ~19 mm deep, ~3 mm sheet) bent into a
    half-round ~2 m across, standing on short straight legs; the corrugations run ROUND the arch (the wave runs along
    the shelter's length). Two sheets lap ~6 cm, the front one on the outside. The front edge stands ~7 cm proud of
    the frame: its wavy rim is the thing you read first.
  - set into the FRONT (parapet) wall of the fire bay at floor level, under the parapet; the fire step is cut away
    where it stands; the arch's roof is buried: EARTH piled on it to a flat top, and SANDBAGS (two courses of the
    approved bag) laid on the earth over the door; sandbag revetments (4 courses) hold the earth beside it on the
    fire step
  - TIMBER FRAME in the arch's mouth: two door posts ~12 cm square, a lintel ~16 cm deep across them, the rest of the
    half-round closed by horizontal planks cut to the curve; a threshold board at the floor
  - the DOORWAY ~0.8 m wide x 1.8 m high, DARK: a timber-lined stair goes DOWN inside (5 steps ~18 cm), the inside
    drawn darker with every step (no light reaches it: Mine Salting's tunnel)
  - GAS CURTAIN: a grey-khaki army blanket ROLLED UP above the door against the lintel, tied with two cords (let down
    and wetted against gas)
  - WEAR: rust patches on the iron + RUST STREAKS running down from the top (rain), mud splashed low on the iron legs,
    posts and planks (boots, the floor's mud), the timber weathered grey-brown (= duckboard's timber)
  - LINE: a dark shell round every part (iron ~3 mm, timber ~3 mm, the blanket ~3 mm); the earth = trench.py's line
DRAWN LOOK: drawn.mat 3 tones everywhere (the painted sheet = drawn recipe, rustHD as raw paint, stretched rust spots
= streaks; the shading of the corrugation comes from the real wave in the mesh); earth = trench.earth_mat; bags =
sandbag.wall (approved, used as is)."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

R, ZS, FL = 1.0, -0.45, -1.65          # arch radius, spring height (legs below), trench floor
Y0, Y1 = 0.40, 1.9                     # iron front rim / back end (the front wall of the bay faces -y)
PITCH, AMP, SHEET = 0.076, 0.0095, 0.003
DOOR_W, DOOR_TOP = 0.8, 0.15           # 0.8 x 1.8 m from the floor
TOP = 0.68                             # flat top of the earth over the arch
LINE = "#2e2116"
IRON = ("#7e7a6e", "#625e54", "#46433c")      # duller: v1 #8e8a7e read as clean grey plastic        # weathered galvanised grey
RUST = "#93603f"      # v1 #a0603e at cover 0.55 read as orange paint blobs
WOOD = ("#a8916c", "#82694a", "#4e3d2a")        # = duckboard's weathered timber
PLANK = ("#8c6e4c", "#6c5538", "#46341f")      # browner + wetter than the posts: the frame reads apart from its filling
BLANKET = ("#9a8a64", "#7a6c4c", "#544a34")      # warmer: the grey-olive read as a metal pipe
CORD = ("#ad9b78", "#8a7a5a", "#5e5240")
MUD = "#7c4a2a"      # the floor's red clay: #5e4630 vanished into the shaded timber (measured #62421e vs wood shade)
DARK = [("#5e4a36", "#4c3c2e", "#3e3226"), ("#544538", "#473b31", "#40362e"), ("#4e4238", "#463a32", "#40362f")]      # deepest = dark warm brown: AgX crushes these ~1/3 (#221b15 rendered #0b0602)
STEP_LIT = ("#8a7052", "#6c573e", "#4a3b2a")      # the top step catches the daylight from the door


def half(z):
    """inside half-width of the arch at height z"""
    return R if z <= ZS else math.sqrt(max(R * R - (z - ZS) ** 2, 0.0))


def _profile(step=0.025):
    """(x, z, nx, nz) round the arch: left leg up, the half-round, right leg down"""
    out = []; n = int((ZS - FL) / step)
    out += [(-R, FL + (ZS - FL) * i / n, -1.0, 0.0) for i in range(n)]
    m = int(math.pi * R / step)
    out += [(R * math.cos(a), ZS + R * math.sin(a), math.cos(a), math.sin(a)) for a in (math.pi * (1 - i / m) for i in range(m + 1))]
    out += [(R, ZS - (ZS - FL) * i / n, 1.0, 0.0) for i in range(1, n + 1)]
    return out


def iron_mat():
    m = bpy.data.materials.get("dugout_iron")
    if m: return m
    m = D.mat("dugout_iron", IRON, tex="rustHD", metres=0.2, amt=0.28, grain=[("asphaltHD", 0.25, 0.14)], spots=(RUST, 3.3, 0.46), dirt=(MUD, FL, FL + 0.5, 0.8),
              layers=[("#6e695e", 4.0, 0.4, 0.2)], edge=("#a7a497", 0.06, 0.4), ao=0.8, ao_col="#2a2018", ao_dist=0.05, sat=0.9)      # pitted zinc, grime in the troughs, wear only on the turned rim
    N, L = m.node_tree.nodes, m.node_tree.links
    nz = next(n for n in N if n.type == "TEX_NOISE" and abs(n.inputs["Scale"].default_value - 3.3) < 1e-3)
    src = nz.inputs["Vector"].links[0].from_socket; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.2, 2.2, 0.07)   # lint:ok  rust runs DOWN in thin sharp drips (0.18 read soft)
    nz.inputs["Detail"].default_value = 8.0
    L.new(src, mp.inputs["Vector"]); L.new(mp.outputs[0], nz.inputs["Vector"])
    return m


def sheet(name, ya, yb, lift):
    """one corrugated sheet from ya to yb, `lift` m out from the arch (laps), real thickness"""
    prof = _profile(); ny = int((yb - ya) / (PITCH / 8)); bm = bmesh.new(); rows = []
    for j in range(ny + 1):
        y = ya + (yb - ya) * j / ny; w = AMP * math.sin(math.tau * y / PITCH) + lift
        rows.append([bm.verts.new((x + nx * w, y, z + nz * w)) for x, z, nx, nz in prof])
    for j in range(ny):
        for i in range(len(prof) - 1): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
    bm.normal_update()
    if sum(f.normal.z for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])      # out = away from the inside
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=SHEET)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, iron_mat())


def blanket_earth(name, T, m):
    """the earth piled on the roof: a heightfield over the arch to a flat top, falling off at the sides and back, sunk
    under the trench ground wherever it is lower; its front row turned down as a battered face to the iron / the step"""
    SHIFT = 0.6      # built 0.6 m back + moved forward: earth_mat reads object y > 1.12 as thrown clay (spoil), never a turf patch
    xs = [-1.7 + i * 0.04 for i in range(86)]; ys = [0.85 + j * 0.04 for j in range(44)]      # 45 cm of the arch left bare: the corrugations show
    def roof(x, y):
        d = max(0.0, abs(x) - 0.8); b = max(0.0, y - 2.0)
        return TOP + 0.02 * math.sin(x * 7 + y * 5) - 1.6 * d - 3.0 * d * d - 1.6 * b - 2.0 * b * b
    def arch(x): return ZS + math.sqrt(max(R * R - x * x, 0.0)) if abs(x) < R else -9.0
    bm = bmesh.new(); grid = []
    for x in xs:
        row = []
        for y in ys:
            g = T.height(x, y, -4.0, 4.0, None); r = roof(x, y)
            row.append(bm.verts.new((x, y + SHIFT, r if r > g + 0.01 else g - 0.03)))
        grid.append(row)
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            q = (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])
            bm.faces.new(q)
    skirt = []
    for i, x in enumerate(xs):      # the front face, battered back 25 cm
        v = grid[i][0]; zb = arch(x) - 0.03 if abs(x) < R + 0.02 else T.height(x, ys[0] + 0.25, -4.0, 4.0, None) - 0.06
        skirt.append(bm.verts.new((x, ys[0] + SHIFT + (0.0 if abs(x) < R else 0.25), min(zb, v.co.z - 0.02))))
    for i in range(len(xs) - 1): bm.faces.new((skirt[i], skirt[i + 1], grid[i + 1][0], grid[i][0]))
    dead = [f for f in bm.faces if all(v.co.z < T.height(v.co.x, v.co.y - SHIFT, -4.0, 4.0, None) - 0.005 for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.normal_update()
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.attributes.new("fresh", "FLOAT", "POINT")
    o = P.obj(name, me, m); o.location.y = -SHIFT; o.data.set_sharp_from_angle(angle=math.radians(50)); return o


def _plank(name, x0, xb, xt, zb, zt, m, xt0=None, y=0.485, d=0.03):
    """a facade plank cut to the arch: x0 = its door end (or bottom-left), xb / xt = its arch end at the bottom / top
    (a straight cut along the curve: stepped square ends left gaps that read as holes)"""
    if xt is None: q = [(x0, zb), (xb, zb), (-xt0, zt), (xt0, zt)]
    else: q = [(x0, zb), (xb, zb), (xt, zt), (x0, zt)]
    zc = (zb + zt) / 2      # origin at its middle: drawn.mat's mud is in object z
    bm = bmesh.new(); f_ = [bm.verts.new((x, y - d / 2, z - zc)) for x, z in q]; b_ = [bm.verts.new((x, y + d / 2, z - zc)) for x, z in q]
    bm.faces.new(f_); bm.faces.new(b_[::-1])
    for i in range(4): bm.faces.new((f_[i], b_[i], b_[(i + 1) % 4], f_[(i + 1) % 4]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, m); o.location.z = zc; return o


def entrance(name, T, g):
    """the whole entrance at x 0 in the bay's front wall; cuts the doorway's tunnel out of the ground `g` -> [objects]"""
    rnd = random.Random(5); random.seed(5)
    bm = bmesh.new(); bm.from_mesh(g.data)      # the tunnel: the ground the door + stair go through
    cut = [f for f in bm.faces if abs(f.calc_center_median().x) < 0.45 and 0.30 < f.calc_center_median().y < 1.95 and f.calc_center_median().z > FL + 0.03]
    bmesh.ops.delete(bm, geom=cut, context="FACES"); bm.to_mesh(g.data); bm.free()
    iron = [sheet(name + "_iron0", Y0, 1.0, 0.013), sheet(name + "_iron1", 0.94, Y1, 0.0)]
    mw = D.mat("dugout_post", WOOD, tex="timberHD", metres=0.6, amt=0.28, along="Z", dirt=(MUD, -0.95, -0.55, 0.8), ao=0.7, ao_col="#2e2214", ao_dist=0.08,
               layers=[("#887d68", 2.0, 0.25, 0.2)], sat=0.9)      # grey weathered patches, grime in the joints      # dirt is in object z: a post's foot is -0.95
    mp = D.mat("dugout_plank", PLANK, tex="timberHD", metres=0.6, amt=0.28, ao=0.5)
    mpm = D.mat("dugout_plank_mud", PLANK, tex="timberHD", metres=0.6, amt=0.28, dirt=(MUD, -0.075, 0.07, 0.8), ao=0.5)      # the two bottom planks: splashed
    ml = D.mat("dugout_lintel", WOOD, tex="timberHD", metres=0.6, amt=0.28, ao=0.7, ao_col="#2e2214", ao_dist=0.08, layers=[("#887d68", 2.0, 0.25, 0.2)], sat=0.9)
    wood = []
    for s in (-1, 1):
        wood.append(P.board(name + "_post", (0.12, 0.12, DOOR_TOP - FL + 0.08), (s * (DOOR_W / 2 + 0.06), 0.45, (FL + DOOR_TOP) / 2 + 0.04), mw))
    wood.append(P.board(name + "_lintel", (1.16, 0.14, 0.16), (0.0, 0.46, DOOR_TOP + 0.08), ml))
    wood.append(P.board(name + "_sill", (0.92, 0.24, 0.06), (0.0, 0.50, FL - 0.005), mpm, flat=True))
    z, hp = FL, 0.15
    while z < ZS + R - 0.03:      # planks cut to the arch: beside the door, then full width over the lintel
        zt = min(z + hp, ZS + R - 0.015); hw = half(zt) - 0.012; zc = (z + zt) / 2
        if zt <= DOOR_TOP + 0.17:
            for s in (-1, 1):
                a = DOOR_W / 2 + 0.11
                if hw > a + 0.02: wood.append(_plank(name + "_plank", s * a, s * (half(z) - 0.012), s * hw, z, zt, mpm if zc < FL + 0.3 else mp))
        elif hw > 0.05: wood.append(_plank(name + "_plank", -(half(z) - 0.012), half(z) - 0.012, None, z, zt, mp, xt0=-hw))
        z = zt
    # the stair down, timber-lined, darker with each step
    inner = []
    for i in range(5):
        if i == 0: m = D.mat("dugout_steplit", STEP_LIT, tex="timberHD", metres=0.5, amt=0.25, ao=0.5, ao_col="#2e2214")      # the top step catches the daylight
        else: m = D.mat(f"dugout_dark{min((i + 1) // 2, 2)}", DARK[min((i + 1) // 2, 2)], tex="timberHD", metres=0.5, amt=0.2, sat=0.8)      # sat < 1: AgX took the blue to 0
        yt = 0.62 + i * 0.26; zt = FL - 0.18 * (i + 1)
        inner.append(P.board(name + "_step", (0.80, 0.30, zt - (FL - 1.1)), (0.0, yt + 0.13, (zt + FL - 1.1) / 2), m, flat=True))
    for k, (ya, yb) in enumerate(((0.50, 0.95), (0.95, 1.45), (1.45, 1.92))):
        m = D.mat(f"dugout_dark{k}", DARK[k], sat=0.8)
        for s in (-1, 1): inner.append(P.board(name + "_lining", (0.03, yb - ya, DOOR_TOP - FL + 1.2), (s * 0.415, (ya + yb) / 2, (DOOR_TOP + FL - 1.2) / 2), m, flat=True))
        inner.append(P.board(name + "_ceiling", (0.86, yb - ya, 0.04), (0.0, (ya + yb) / 2, DOOR_TOP + 0.02), m, flat=True))
    inner.append(P.board(name + "_back", (0.86, 0.03, 3.2), (0.0, 1.92, DOOR_TOP + 0.05 - 1.6), D.mat("dugout_dark2", DARK[2], sat=0.8), flat=True))
    # the gas curtain rolled up on the lintel, two cords
    mb = D.mat("dugout_blanket", BLANKET, tex="canvasHD", metres=0.12, amt=0.3, grain=[("plasterHD", 0.8, 0.12)], ao=0.7, ao_col="#2e2416", ao_dist=0.08, sat=0.9,
               layers=[("#7a6c50", 2.5, 0.4, 0.2)], dirt=(MUD, -1.0, -0.6, 0.7))
    TIES = (-0.3, 0.32)
    prof = [(0.0, -0.48), (0.05, -0.48)] + [(0.066 + 0.008 * min(1.0, min(abs(z - t) for t in TIES) / 0.09) - 0.012 * max(0.0, 1 - min(abs(z - t) for t in TIES) / 0.03), z)
                                          for z in [-0.47 + 0.94 * i / 40 for i in range(41)]] + [(0.05, 0.48), (0.0, 0.48)]      # pinched at the ties, bulging between
    roll = [P.lathe(name + "_curtain", prof, (0.0, 0.39 - 0.066, DOOR_TOP + 0.03), mb, seg=32, rot=(0, math.radians(90), 0))]
    for v in roll[0].data.vertices:      # fold ridges + the rolled edge's spiral: a cloth roll, never a pipe
        th = math.atan2(v.co.y, v.co.x); k = 1 + 0.07 * math.sin(5 * th + v.co.z * 9) ** 3 + 0.05 * math.sin(th + v.co.z * 4)
        v.co.x *= k; v.co.y *= k
    mc = D.mat("dugout_cord", CORD, tex="canvasHD", metres=0.04, amt=0.25, soft=0.1, sat=0.85)
    for x in (-0.3, 0.32):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.063, minor_radius=0.005, location=(x, 0.39 - 0.066, DOOR_TOP + 0.03), rotation=(0, math.radians(90), 0))
        t = bpy.context.active_object; t.name = name + "_cord"; t.data.materials.append(mc); roll.append(t)
    lines = P.shell(iron, LINE, thick=0.003) + P.shell(wood + roll[:1], LINE, thick=0.003) + P.shell(roll[1:], LINE, thick=0.0015)
    earth = blanket_earth(name + "_earth", T, g.active_material)
    return iron + wood + inner + roll + [earth] + lines


VIEWS = [  # (name, camera, aim, lens)  door at x 0 in the bay's front wall (faces -y), rim at y 0.40, floor -1.65
    ("close", (-0.25, -0.4, 0.3), (0.75, 0.42, 0.05), 30),           # the iron rim's corrugations, a post, the lintel, the planks
    ("in_use", (-2.9, -0.3, -0.05), (0.2, 0.45, -0.75), 22),          # from down the trench at a man's eye: the entrance in the wall
    ("front", (0.1, -0.52, -0.75), (0.0, 0.6, -0.45), 14),            # across the trench: the whole thing + the dark stair
    ("worn", (-0.85, -0.45, -0.7), (0.15, 0.42, -0.45), 24),          # rolled curtain, rust streaks
    ("mud", (-0.75, -0.4, -1.05), (0.3, 0.45, -1.45), 22)]            # mud splashed low on the iron legs, posts, planks, sill          # rolled curtain, rust streaks, mud low
OWN_GROUND = True


def demo():
    """for show.py: the trench bay (trench.ground) with the entrance in its front wall at x 0, sandbags on its earth
    roof and on the fire step beside it, 2 courses on the parapet either side"""
    T = importlib.import_module("trench"); importlib.reload(T)
    SB = importlib.import_module("sandbag"); importlib.reload(SB)
    g = T.ground("trench_ground", -4.0, 4.0, None); out = [g]
    out += entrance("dugout", T, g)
    out += SB.wall("dgroof", -0.8, 0.8, 0.92, courses=2, z0=TOP - 0.02, seed=4, earth=False, torn=0, grass=False, marked=0.1)
    out += SB.wall("dgside", -1.78, -1.04, 0.58, courses=4, z0=FL + 0.6, seed=6, earth=False, torn=0, grass=False, marked=0.0)
    out += SB.wall("dgside", 1.04, 1.8, 0.58, courses=4, z0=FL + 0.6, seed=8, earth=False, torn=0, grass=False, marked=0.15)
    out += P.shell([g], T.LINE, thick=0.012)
    return out

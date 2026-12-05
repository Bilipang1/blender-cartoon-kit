"""OBJECT: VILLAGE / FARMYARD WELL of 1914-18 (French Flanders, Picardy: the brick well in every farm court behind the
line; troops drew their water from them, shells knocked them about). No ref video has one: built from real-world
knowledge in the house drawing treatment (BREAKDOWN 5: a brick wall = separate blocks with rough faces + dark gaps).

WHAT A REAL ONE IS (the feature list this file builds; origin = the ground at the middle of the shaft, crank on -x):
  - TRUE SIZE: round wall 1.24 m across, 0.82 m high (a 1.8 m man's hip), shaft 0.86 m across; posts 1.9 m, the
    roller at 1.45 m (a man winds at chest height), roof ridge 2.4 m (he ducks a little under the eaves)
  - WALL: old red bricks laid as SEPARATE BLOCKS, 16 a course, 9 courses of 8 cm, every other course half a brick on;
    each brick its own rough faces (jittered, flat shaded = chipped facets), corners worn back, 3 brick colours mixed;
    1.2 cm gaps that look into a dark mortar core 10 cm deep (dark joints, never painted lines)
  - COPING: a ring of 8 dressed stone slabs (0.22 m wide, 0.10 m thick) overhanging the wall 4 cm outside and 3 cm in,
    dark gaps between them; a WORN DIP on the front slab where the bucket is set down (paler, rubbed smooth)
  - SHAFT: the same brick courses go on down below the ground (darker, wet), then a brick-painted liner fading to black,
    WATER at -2.8 m: a dark disc with a pale glint (the sky in it)
  - POSTS + ROOF: two hewn oak posts each side, a cross plate on each, two rafters each side up to a ridge beam, a roof
    of SEPARATE BOARDS down the slope (gaps, a little askew, mossy), a ridge board on top
  - WINDLASS: a turned log roller between the posts, iron bands at its ends, an iron axle through both posts; on -x the
    CRANK (iron arm + handle with a worn wooden grip)
  - ROPE: ONE swept tube: wound on the roller (11 turns), over the front of it down to the bucket's bail, a loop round
    the grip; hemp, one line
  - BUCKET: bucket.bucket() (the pack's tin pail) resting on the worn dip of the coping, bail tilted toward the roller
  - WEAR + DIRT, and why: MOSS + DAMP low on the wall (splashed water, the ground wet round it); moss in patches on
    the roof boards (they hold the wet); a dark damp patch of trodden mud round the foot
  - DAMAGE (damaged=True, shell splinters): bricks KNOCKED OUT of the face (broken stubs left in the holes, the bricks
    on the ground), a CHIPPED coping slab (a bite out of its outer top edge, the chunk on the ground), one roof board
    gone and one knocked askew
  - LINE: own-colour dark shells: brick #2a1610 4 mm, stone #2a2824 4 mm, wood #2b241c 4 mm, iron #1e1d1c 2 mm,
    rope #2e2416 2.5 mm
DRAWN LOOK: drawn.mat (3 tones on N.L, texture as raw paint, own colours) on every part; parts.shell line."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

R_IN, R_OUT, COURSE, GAP, N_BR, COURSES = 0.43, 0.58, 0.08, 0.012, 16, 9
CP_IN, CP_OUT, CP_H, N_CP = 0.40, 0.62, 0.10, 8
TOP = COURSES * COURSE + CP_H                    # 0.82
POST_X, AXLE_Z, ROLL_R, ROPE_R = 0.70, 1.45, 0.08, 0.011
WEAR_A, CHIP_A, HOLE_A = math.radians(-100), math.radians(-150), math.radians(-128)
BRICK = (("#9e5a44", "#7a4232", "#47251a"), ("#925042", "#6f3a2e", "#422119"), ("#8f6250", "#6c4a3c", "#3f2b22"))      # old dull red (v1 #b0674a read orange-new)
STUB = ("#5e3428", "#4a291f", "#2e1912")      # the broken stub deep in a hole: in shade
SHAFT = ("#6e4434", "#4e3024", "#2c1a12")
CORE = ("#4a4238", "#383128", "#231e18")
STONE, WORN = ("#a29b8b", "#7d776a", "#4a463e"), ("#b4ad9b", "#908a7a", "#5a554a")      # duller: v1 #b3ab9b read clean
WOOD, ROOF = ("#9a8c78", "#766a58", "#4a4034"), ("#8e8170", "#6c6152", "#403830")
IRON, ROPE = ("#6f6c68", "#53504c", "#302e2b"), ("#ae9670", "#8a764f", "#5a4a2e")
MOSS, DAMP, RUST, BLACK = "#4e5a2a", "#3b3a26", "#7a4420", "#1e1a15"      # deep shaft: dark, never pure black
WATER, GLINT, MUD = ("#2a373c", "#223035", "#1a2428"), ("#b4c8cc", "#a2b6ba", "#8ea2a6"), ("#4a3a2a", "#3e3022", "#2c2218")


def mats():
    g = lambda n, t, **k: D.mat(n, t, **k)
    m = dict(brick=[g(f"well_brick{i}", t, tex="asphaltHD", metres=0.3, amt=0.2, soft=0.1, dirt=(MOSS, 0.0, 0.17, 0.5),
                      spots=(DAMP, 6.0, 0.18), grain=[("plasterHD", 0.12, 0.12)], ao=0.75, ao_col="#2a1a12", ao_dist=0.03, sat=0.85,      # pitted, grime in the joints (v1 read clean new brick)
                      layers=[("#7c5444", 2.5, 0.4, 0.2), ("#5e4436", 9.0, 0.15, 0.1)]) for i, t in enumerate(BRICK)])      # brickOldHD drew little bricks on every brick, concreteHD a slab grid, rockHD cobbles
    m["rubble"] = [g(f"well_rubble{i}", t, tex="asphaltHD", metres=0.3, amt=0.2, soft=0.1, sat=0.85, grain=[("plasterHD", 0.12, 0.12)], ao=0.75, ao_col="#2a1a12", ao_dist=0.03) for i, t in enumerate(BRICK)]
    m["stub"] = g("well_stub", STUB, soft=0.05, sat=0.95)
    m["shaft"] = g("well_shaft", SHAFT, tex="asphaltHD", metres=0.3, amt=0.18, soft=0.1, dirt=(BLACK, -1.2, -0.05, 1.0), spots=(MOSS, 7.0, 0.35))
    m["liner"] = g("well_liner", SHAFT, tex="brickOldHD", metres=0.6, amt=0.15, dirt=(BLACK, -1.9, -0.9, 1.0))
    m["core"] = g("well_core", CORE, soft=0.05)
    m["stone"] = g("well_stone", STONE, tex="asphaltHD", metres=0.35, amt=0.26, grain=[("asphaltHD", 0.1, 0.12)], soft=0.1, spots=[(MOSS, 8.0, 0.12), ("#6e6656", 14.0, 0.18)],
                    layers=[("#8e8676", 2.0, 0.45, 0.2)], ao=0.75, ao_col="#2e2820", ao_dist=0.05, sat=0.9)
    m["worn"] = g("well_worn", WORN, tex="asphaltHD", metres=0.35, amt=0.12, soft=0.12, sat=0.9)
    m["wood"] = g("well_wood", WOOD, tex="timberHD", metres=0.6, amt=0.3, along="Z", dirt=(MUD[0], 0.0, 0.25, 0.85), spots=(MOSS, 6.0, 0.12), ao=0.3)
    m["beam"] = g("well_beam", WOOD, tex="timberHD", metres=0.6, amt=0.3, ao=0.3)
    m["roof"] = g("well_roof", ROOF, tex="timberHD", metres=0.6, amt=0.3, along="Y", spots=(MOSS, 5.0, 0.3), ao=0.3)
    m["roller"] = g("well_roller", WOOD, tex="timberHD", metres=0.5, amt=0.25, ao=0.3)
    m["iron"] = g("well_iron", IRON, tex="rustHD", metres=0.08, amt=0.3, soft=0.1, spots=[(RUST, 10.0, 0.3), ("#5a3622", 22.0, 0.15)], ao=0.6, ao_col="#2a1c12", ao_dist=0.02)
    m["grip"] = g("well_grip", ("#a88a62", "#866c4a", "#584630"), tex="timberHD", metres=0.15, amt=0.3, sat=0.9, layers=[("#76603e", 5.0, 0.4, 0.15)])      # hand-greased
    m["rope"] = g("well_rope", ROPE, tex="canvasHD", metres=0.04, amt=0.25, soft=0.15, sat=0.85, layers=[("#8e7c5a", 6.0, 0.4, 0.2)])
    m["water"] = g("well_water", WATER, soft=0.0, sat=1.0)
    m["glint"] = g("well_glint", GLINT, soft=0.0, sat=1.0)
    m["mud"] = g("well_mud", MUD, tex="mudHD", metres=0.8, amt=0.15, soft=0.05)
    return m


def _template(cuts):
    """a unit cube cut into a grid: every brick / slab is this, bent onto the ring (verts, faces)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    bm.verts.index_update(); tv = [v.co.copy() for v in bm.verts]; tf = [[v.index for v in f.verts] for f in bm.faces]
    bm.free(); return tv, tf


def _block(bm, tpl, a0, a1, r0, r1, z0, z1, rnd, rough=0.005, mi=0, bend=None):
    """one block on the ring: angle a0..a1, radius r0..r1, height z0..z1; its outer and inner faces jittered (rough),
    the edges round them worn back. bend(a, r, z) -> (dr, dz) for dips and bites."""
    tv, tf = tpl; vs = []
    for c in tv:
        u, v, w = c.x + 0.5, c.y + 0.5, c.z + 0.5
        a = a0 + u * (a1 - a0); r = r0 + v * (r1 - r0); z = z0 + w * (z1 - z0)
        face = v < 0.01 or v > 0.99; edge = u < 0.01 or u > 0.99 or w < 0.01 or w > 0.99
        if face:
            s = 1 if v > 0.5 else -1
            r += s * rnd.uniform(-rough, rough * 0.6)
            if edge: r -= s * rnd.uniform(rough * 0.3, rough * 1.6); z += rnd.uniform(-0.002, 0.002)
        if bend: dr, dz = bend(a, r, z); r += dr; z += dz
        vs.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
    for f in tf:
        bf = bm.faces.new([vs[i] for i in f]); bf.material_index = mi; bf.smooth = False


def _angd(a, b): return math.atan2(math.sin(a - b), math.cos(a - b))


def wall(name, M, damaged, rnd):
    """the brick courses (from -1.0 m in the shaft up to the coping), the mortar core, the coping slabs. -> objects, rubble spots"""
    tpl = _template(2); bm = bmesh.new(); holes = []
    hole_set = {(3, 0), (4, 0), (4, 1), (6, -1)} if damaged else set()
    for c in range(-12, COURSES):
        z0 = c * COURSE; off = 0.5 * (c % 2)
        for i in range(N_BR):
            a0 = (i + off) * math.tau / N_BR; a1 = (i + 1 + off) * math.tau / N_BR
            g = GAP / R_OUT * 0.5; a0 += g; a1 -= g
            mid = (a0 + a1) / 2; k = round(_angd(mid, HOLE_A) / (math.tau / N_BR))
            r1 = R_OUT; stub = False
            if c >= 0 and abs(_angd(mid, HOLE_A)) < math.tau / N_BR * 1.6 and (c, k) in hole_set:
                r1 = R_OUT - rnd.uniform(0.085, 0.1); holes.append((mid, z0)); stub = True          # a broken stub left in the hole
            mi = 3 if c < 0 else 4 if stub else rnd.choice((0, 0, 1, 2))
            _block(bm, tpl, a0, a1, R_IN, r1, z0 + GAP / 2, z0 + COURSE - GAP / 2, rnd, 0.0045, mi)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:              # the shaft side of every brick: the wet dark inside
        c = f.calc_center_median(); rad = Vector((c.x, c.y, 0)).normalized()
        if f.normal.dot(rad) < -0.6 and c.xy.length < R_IN + 0.02: f.material_index = 3
    me = bpy.data.meshes.new(name + "_bricks"); bm.to_mesh(me); bm.free()
    bricks = P.obj(name + "_bricks", me, M["brick"][0])
    for m in M["brick"][1:] + [M["shaft"], M["stub"]]: me.materials.append(m)
    core = P.lathe(name + "_core", [(R_IN + 0.02, -1.0), (R_OUT - 0.1, -1.0), (R_OUT - 0.1, COURSES * COURSE), (R_IN + 0.02, COURSES * COURSE)], (0, 0, 0), M["core"], seg=64)
    liner = P.lathe(name + "_liner", [(R_IN + 0.005, -0.94), (R_IN + 0.005, -2.85)], (0, 0, 0), M["liner"], seg=48)
    # coping: 8 slabs, the worn dip at WEAR_A, the bite at CHIP_A
    tpl = _template(3); bm = bmesh.new()

    def bend(a, r, z):
        dr = dz = 0.0
        if z > TOP - 0.02:
            if r > CP_OUT - 0.03 or r < CP_IN + 0.03: dz -= 0.012      # the top edges rounded by years of hands
            dz -= 0.009 * math.exp(-(_angd(a, WEAR_A) / 0.16) ** 2) * math.exp(-((r - 0.51) / 0.08) ** 2)
        if damaged:
            f = max(0.0, 1 - abs(_angd(a, CHIP_A)) / 0.2) * max(0.0, (r - 0.5) / 0.12) * max(0.0, (z - TOP + 0.075) / 0.075)
            if f > 0: dz -= 0.06 * f * rnd.uniform(0.7, 1.1); dr -= 0.05 * f * rnd.uniform(0.6, 1.0)
        return dr, dz
    for i in range(N_CP):
        a0 = (i + 0.37) * math.tau / N_CP + 0.009 / CP_OUT; a1 = (i + 1.37) * math.tau / N_CP - 0.009 / CP_OUT
        _block(bm, tpl, a0, a1, CP_IN, CP_OUT, COURSES * COURSE, TOP, rnd, 0.003, 0, bend)
    for f in bm.faces:              # the rubbed dip: paler stone
        c = f.calc_center_median()
        if c.z > TOP - 0.03 and abs(_angd(math.atan2(c.y, c.x), WEAR_A)) < 0.2 and 0.43 < c.xy.length < 0.59: f.material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name + "_coping"); bm.to_mesh(me); bm.free()
    coping = P.obj(name + "_coping", me, M["stone"]); me.materials.append(M["worn"])
    out = [bricks, core, liner, coping] + P.shell([bricks], "#2a1610", thick=0.004) + P.shell([coping], "#2a2824", thick=0.004)
    return out, holes


def roof_frame(name, M, damaged, rnd):
    """posts, cross plates, rafters, ridge, boards. -> objects"""
    wood = []
    for sx in (-1, 1):
        wood.append(P.rbox(f"{name}_post", (0.13, 0.13, 2.0), (sx * POST_X, 0, 0.9), M["wood"], bevel=0.02, rot=(0, 0, rnd.uniform(-0.03, 0.03))))
        wood.append(P.rbox(f"{name}_plate", (0.12, 1.3, 0.1), (sx * POST_X, 0, 1.95), M["beam"], bevel=0.02))
    P0, P1 = Vector((0.62, 2.0)), Vector((0.0, 2.36)); d = (P1 - P0).normalized(); n = Vector((d.y, -d.x))       # the roof plane's up normal on the +y side (y, z)
    slope = math.atan2(P1.y - P0.y, P0.x - P1.x); ln = (P1 - P0).length
    boards = []
    for sy in (-1, 1):
        for sx in (-1, 1):          # rafters: up from each plate's end to the ridge
            c = (P0 + P1) / 2
            wood.append(P.rbox(f"{name}_rafter", (0.07, ln + 0.04, 0.07), (sx * POST_X, sy * c.x, c.y), M["beam"], bevel=0.015, rot=(-sy * slope, 0, 0)))
        x = -0.9
        while x < 0.88:
            w = rnd.uniform(0.13, 0.17); cx = x + w / 2; x += w
            if damaged and sy == -1 and 0.2 < cx < 0.36: continue                   # a board blown off
            askew = damaged and sy == -1 and -0.4 < cx < -0.25
            L = ln + 0.16 + rnd.uniform(-0.03, 0.02)
            mid2 = P1 + (P0 - P1).normalized() * (L / 2 - 0.02) + n * 0.047          # its top end at the ridge, the bottom out past the eave
            rot = (-sy * slope + rnd.uniform(-0.01, 0.01) + (0.06 if askew else 0), 0, rnd.uniform(-0.015, 0.015) + (0.12 * sy if askew else 0))
            boards.append(P.rbox(f"{name}_board", (w - 0.012, L, 0.022), (cx, sy * mid2.x, mid2.y + (0.02 if askew else 0)), M["roof"], bevel=0.004, rot=rot))
    wood.append(P.rbox(f"{name}_ridge", (1.84, 0.08, 0.08), (0, 0, P1.y), M["beam"], bevel=0.015))
    for sy in (-1, 1):
        q = P1 + n * 0.075 + (P0 - P1).normalized() * 0.05
        boards.append(P.rbox(f"{name}_cap", (1.86, 0.11, 0.02), (0, sy * q.x, q.y), M["roof"], bevel=0.004, rot=(-sy * slope, 0, 0)))
    return wood + boards + P.shell(wood + boards, "#2b241c", thick=0.004)


def windlass(name, M, rnd):
    """roller, bands, axle, crank on -x. -> objects, roller wind radius"""
    rol = P.cyl(name + "_roller", ROLL_R, 1.2, (0, 0, AXLE_Z), M["roller"], rot=(0, math.pi / 2, 0), seg=20)
    iron = [P.cyl(name + "_band", ROLL_R + 0.004, 0.03, (sx * 0.57, 0, AXLE_Z), M["iron"], rot=(0, math.pi / 2, 0), seg=24) for sx in (-1, 1)]
    iron.append(P.cyl(name + "_axle", 0.022, 1.74, (-0.07, 0, AXLE_Z), M["iron"], rot=(0, math.pi / 2, 0), seg=12))
    ca = math.radians(35)                                                             # the crank arm hangs down and a little forward
    arm_c = Vector((-0.92, -0.15 * math.sin(ca), AXLE_Z - 0.15 * math.cos(ca)))
    iron.append(P.rbox(name + "_arm", (0.018, 0.045, 0.34), tuple(arm_c), M["iron"], bevel=0.01, rot=(-ca, 0, 0)))
    hz = Vector((-0.92, -0.3 * math.sin(ca), AXLE_Z - 0.3 * math.cos(ca)))
    iron.append(P.cyl(name + "_pin", 0.012, 0.16, (hz.x - 0.07, hz.y, hz.z), M["iron"], rot=(0, math.pi / 2, 0), seg=10))
    grip = P.cyl(name + "_grip", 0.02, 0.11, (hz.x - 0.085, hz.y, hz.z), M["grip"], rot=(0, math.pi / 2, 0), seg=16)
    parts = [rol, grip] + iron
    return parts + P.shell([rol, grip], "#2b241c", thick=0.003) + P.shell(iron, "#1e1d1c", thick=0.002)


def rope(name, M, grip, span=0.27, turns=11):
    """ONE swept tube: the turns on the roller, off the front-top of it, down to the bucket's grip, a loop round it"""
    Rw = ROLL_R + ROPE_R; C = Vector((0.0, AXLE_Z)); G = Vector((grip.y, grip.z + 0.012))
    cg = G - C; dd = cg.length; base = math.atan2(cg.y, cg.x); beta = math.acos(Rw / dd)
    t_ang = max((base + beta, base - beta), key=lambda t: math.sin(t))               # the tangent point on the top-front
    pts = []; n = turns * 12
    for i in range(n + 1):               # wound from x1 back to x0, ending at the tangent angle
        ph = t_ang - math.tau * (n - i) / 12
        x = grip.x + span * (1 - i / n)          # the lead comes off straight above the bucket (v1 crossed the coil)
        pts.append((x, Rw * math.cos(ph), AXLE_Z + Rw * math.sin(ph)))
    tx = Vector(pts[-1])
    for k in (0.35, 0.7):
        p = tx.lerp(Vector((grip.x, grip.y, grip.z + 0.012)), k); pts.append(tuple(p))
    for j in range(9):                     # a loop round the grip (axis x), then the tail end tucked
        a = math.pi / 2 + j * math.tau / 8; r = 0.02 + 0.011
        pts.append((grip.x + 0.012 * j / 8 - 0.006, grip.y + r * math.cos(a) * 1.0, grip.z + r * math.sin(a)))
    t = P.tube(name + "_rope", pts, ROPE_R, M["rope"])
    return [t] + P.shell([t], "#2e2416", thick=0.0025)


def well(name="well", damaged=False, seed=0):
    """the whole well at the origin (shaft centre on the ground), crank on -x, bucket resting on the front coping.
    damaged = knocked-out bricks, a chipped coping, roof boards gone/askew, rubble on the ground. -> [objects]"""
    import bucket as B; importlib.reload(B)
    for k, v in (("BLOOM", "#bdc1b6"), ("RUST", "#7a4420")):      # bucket.py's colours sat in a comment 2026-12-04: supply them, never edit it
        if not hasattr(B, k): setattr(B, k, v)
    rnd = random.Random(seed); M = mats()
    out, holes = wall(name, M, damaged, rnd)
    out += roof_frame(name, M, damaged, rnd) + windlass(name, M, rnd)
    out.append(P.cyl(name + "_water", R_IN, 0.01, (0, 0, -2.8), M["water"], seg=48))
    out.append(P.cyl(name + "_glint", 0.16, 0.01, (0.1, 0.12, -2.795), M["glint"], seg=32))
    bx, by = 0.51 * math.cos(WEAR_A), 0.51 * math.sin(WEAR_A); bail = -0.4
    out += B.bucket(name + "_bucket", (bx, by, TOP - 0.007), 0.0, bail=bail, seed=4)
    grip = Vector((bx, by - 0.17 * math.sin(bail), TOP - 0.007 + 0.235 + 0.17 * math.cos(bail)))
    out += rope(name, M, grip)
    bm = bmesh.new(); rim = []                         # damp trodden mud round the foot, a ragged edge
    for i in range(48):
        a = math.tau * i / 48; r = 0.95 + 0.22 * math.sin(3 * a + 1) * (a > math.pi) + rnd.uniform(-0.07, 0.07) + (0.35 if -2.4 < _angd(a, 0) < -0.8 else 0)
        rim.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0.004)))
    inner = [bm.verts.new(((R_IN + 0.01) * math.cos(math.tau * i / 48), (R_IN + 0.01) * math.sin(math.tau * i / 48), 0.004)) for i in range(48)]
    for i in range(48): bm.faces.new((inner[i], rim[i], rim[(i + 1) % 48], inner[(i + 1) % 48]))      # a ring: open over the shaft
    me = bpy.data.meshes.new(name + "_mud"); bm.to_mesh(me); bm.free()
    out.append(P.obj(name + "_mud", me, M["mud"]))
    if damaged:                                         # the knocked-out bricks and the coping bite lie at the foot
        rub = []
        for j, (a, z) in enumerate(holes):
            rr = R_OUT + 0.18 + 0.12 * j; aa = a + rnd.uniform(-0.25, 0.25)
            rub.append(P.rbox(f"{name}_rubble", (0.2 if j % 2 else 0.11, 0.1, 0.065), (rr * math.cos(aa), rr * math.sin(aa), 0.03),
                              M["rubble"][j % 3], bevel=0.012, rot=(rnd.uniform(-0.15, 0.15), rnd.uniform(-0.1, 0.1), rnd.uniform(0, 3))))
        rr = CP_OUT + 0.3
        rub.append(P.rbox(f"{name}_chunk", (0.12, 0.09, 0.06), (rr * math.cos(CHIP_A), rr * math.sin(CHIP_A), 0.028), M["stone"], bevel=0.02, rot=(0.2, 0.1, 0.7)))
        out += rub + P.shell(rub, "#2a1610", thick=0.003)
    return out


VIEWS = [  # (name, camera, aim, lens)  sun from -x -y: the cameras stand on the lit side; crank on -x
    ("close", (-1.25, -1.35, 1.7), (-0.15, -0.2, 1.3), 30),        # windlass, the rope's turns, the rope down to the bucket's bail
    ("in_use", (-3.9, -5.2, 1.65), (0.0, 0.0, 1.0), 26),           # the well in a grass farmyard, rocks about, a man's eye
    ("worn", (-1.05, -1.75, 0.5), (-0.2, -0.45, 0.32), 30),        # mossy damp foot, knocked-out bricks, chipped coping, rubble
    ("down", (0.3, -0.36, 1.62), (-0.05, 0.08, -2.8), 22)]           # over the coping into the shaft: bricks going dark, water glint
OWN_GROUND = True       # show.py's plane would close the shaft: demo() lays the same dirt with a hole for it


def demo():
    """for show.py: a damaged well in a farmyard of grass, rocks about, trodden mud in front"""
    import rocks as RK; importlib.reload(RK)
    import texmat as TM
    out = well("well", damaged=True, seed=1)
    bm = bmesh.new(); k = 64                          # the yard: show.py's dirt, a hole where the shaft goes down
    ring = [[bm.verts.new((r * math.cos(math.tau * i / k), r * math.sin(math.tau * i / k), 0)) for i in range(k)] for r in (R_IN + 0.01, 3.0, 200.0)]
    for a, b in zip(ring, ring[1:]):
        for i in range(k): bm.faces.new((a[i], b[i], b[(i + 1) % k], a[(i + 1) % k]))      # up-facing (v1 faced down: the sky glared off it)
    me = bpy.data.meshes.new("well_yard"); bm.to_mesh(me); bm.free(); out.append(P.obj("well_yard", me, TM.hand("t_obj_dirt", "dirtHD", 1.4)))
    out += RK.scatter((-4.5, 1.6, 4.5, 6.0), 30, seed=3, name="well_rocks")
    out += RK.rock(0.5, seed=8, kind="round", at=(1.7, -0.6, 0), name="well_rockA")
    rnd = random.Random(5); pts = []
    for gx in range(-30, 31):
        for gy in range(-28, 34):
            p = Vector((gx * 0.2 + rnd.uniform(-0.08, 0.08), gy * 0.2 + rnd.uniform(-0.08, 0.08), 0)); r = p.length
            if r < 0.7: continue
            if r < 1.5 and p.y < -0.25 and abs(p.x) < 1.1: continue          # trodden bare in front where they stand to draw
            if (p - Vector((1.7, -0.6, 0))).length < 0.25: continue
            pts.append((p.x, p.y, rnd.uniform(0.45, 0.85) if r > 0.9 else rnd.uniform(0.7, 1.0)))
    out.append(P.meadow(pts, "green", tall=(0.12, 0.3), sway=0, name="well_grass"))
    return out

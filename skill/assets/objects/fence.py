"""OBJECT: WOODEN FENCE + POSTS (post-and-rail farm fence of the WW1 countryside: Flanders / Picardy field edges).
No ref video has this fence type: built from real-world knowledge; the drawing treatment (flat tones, dark own-colour
line, painted grass at the foot) follows the Grave Bell picket fence (crops in fence/ref/).

WHAT A REAL ONE IS (the feature list this file builds):
  - POSTS: hewn (axe-squared) oak/chestnut, ~0.14 x 0.12 m, an irregular octagon (the axe faces + the round of the log
    left on the corners), 1.3 m above the ground, ~0.12 m seen going into it, ~2.4 m apart (a bay)
  - SPLIT TOP: the top ~17 cm of a weathered post splits down the grain in two halves that splay a little apart
  - RAILS: split (riven) rails, a rough wedge section ~0.075 x 0.105 m, three per bay at 0.38 / 0.75 / 1.10 m, nailed on
    the field-side face of the posts, butting end to end at the post's middle (the end posts: rails run past a little)
  - NAILS: two dark round heads at every rail end (~1 cm: dots on the rail face, no line of their own)
  - DAMAGE: ONE LEANING POST (heaved by frost and shell blast, ~10 deg back and a little sideways: its rails skew with
    it), ONE BROKEN RAIL (snapped mid-bay: one half still nailed and drooping, the other hanging from its nails to the
    ground), splintered (jagged) ends at the break
  - WOOD: weathered silver grey-brown, 3 flat tones (lit / side / shade), timberHD grain faint along the length
    (posts up, rails along); the rails a touch paler (thinner, drier)
  - WEAR + DIRT: MUD at every post's foot (splashed ~20 cm up, patchy), MOSS in small olive patches (posts more than
    rails: they hold the wet)
  - GRASS: a field of drawn grass (parts.meadow) with tufts packed round each post foot (the mower never reaches them)
  - LINE: a dark grey-brown shell round every post and rail (~4 mm: the split and the rails stay apart at 6 m)
DRAWN LOOK: drawn.mat 3 tones + timberHD as raw paint, own colours; line = parts.shell."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

H, BURY, SPLIT, BAY = 1.30, 0.12, 0.17, 2.4
POST = [(-0.07, -0.045), (-0.045, -0.062), (0.04, -0.06), (0.068, -0.04), (0.07, 0.04), (0.042, 0.06), (-0.04, 0.062), (-0.066, 0.042)]
RAIL = [(-0.035, -0.05), (0.034, -0.046), (0.04, 0.012), (0.0, 0.055), (-0.038, 0.03)]      # local x = across (-x = the field face), y = up
RAILS = (0.38, 0.75, 1.10)
LINE = "#2b241c"
POST_T = ("#8a857a", "#6a6559", "#4b463d")       # NO PLASTIC 2026-12-04: silver-grey weathered (was #9a8c78, clean tan)
RAIL_T = ("#938d80", "#716b5e", "#4d483f")
WEAR, GRIME, DAMP = "#b0aa9c", "#2a241b", "#5c574c"      # pale worn edge/corner line, joint grime, damp wood low down
GRAIN = [("boardsHD_grey", 0.3, 0.2)]
MUD, MOSS = "#5a4532", "#66763a"


def _log(bm, prof, z0, length, rnd, mx=Matrix(), segs=5, wob=0.006, jag=(0.0, 0.0), first=None):
    """an irregular prism along local z (z0 .. z0+length) into bm through matrix mx: each ring wobbles a little (hewn,
    never turned); jag = (start, end) splinter depth: that end is a fan of spikes instead of a flat cut. first = (ox, oy, k)
    for ring 0 (to continue another log's last ring without a step). -> the last ring's (ox, oy, k)"""
    rings = []
    for i in range(segs + 1):
        z = z0 + length * i / segs; ox, oy, k = rnd.uniform(-wob, wob), rnd.uniform(-wob, wob), rnd.uniform(0.94, 1.04)
        if i == 0 and first: ox, oy, k = first
        last = (ox, oy, k)
        rings.append([bm.verts.new(mx @ Vector((x * k + ox, y * k + oy, z))) for x, y in prof])
    n = len(prof)
    for a, b in zip(rings, rings[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    for ring, j_, sgn, z in ((rings[0], jag[0], -1, z0), (rings[-1], jag[1], 1, z0 + length)):
        if j_:
            for v in ring: v.co += mx.to_3x3() @ Vector((0, 0, sgn * rnd.uniform(0, j_)))      # spikes of torn grain
            c = bm.verts.new(mx @ Vector((0, 0, z - sgn * j_ * 0.3)))
            for j in range(n): bm.faces.new((ring[j], ring[(j + 1) % n], c) if sgn > 0 else (ring[(j + 1) % n], ring[j], c))
        else: bm.faces.new(ring if sgn > 0 else ring[::-1])
    return last


def _half(prof, side):
    """the part of the profile on one side of x = 0 (the split runs across the post's width)"""
    out = []
    for p, q in zip(prof, prof[1:] + prof[:1]):
        if p[0] * side >= 0: out.append(p)
        if (p[0] * side >= 0) != (q[0] * side >= 0):
            t = p[0] / (p[0] - q[0]); out.append((0.0, p[1] + t * (q[1] - p[1])))
    return out


def post(name, foot, tilt=(0.0, 0.0), seed=0):
    """one hewn post, origin = its foot at the ground; tilt = (back, sideways) radians. -> object"""
    rnd = random.Random(seed); bm = bmesh.new()
    top = _log(bm, POST, -BURY, H + BURY - SPLIT, rnd, segs=6)
    for side in (-1, 1):                         # the split top: two halves hinged at the post's top ring (same ring, no step, no line), splayed apart above
        sh = Matrix.Identity(4); sh[0][2] = side * math.tan(math.radians(4.5))      # a shear, not a turn: the bottom ring stays the post's top ring exactly
        mx = Matrix.Translation((0, 0, H - SPLIT)) @ sh
        _log(bm, _half(POST, side), 0.0, SPLIT, rnd, mx, segs=2, wob=0.003, jag=(0, 0.02), first=top)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)      # halves welded onto the post: one surface, the grain and the line run on
    bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > 0.95 and abs(f.calc_center_median().z - (H - SPLIT)) < 0.004], context="FACES_ONLY")      # the inner caps at the weld drew the outline across the post
    for f in bm.faces: f.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    m = D.mat("fence_post", POST_T, tex="timberHD", metres=0.6, amt=0.3, along="Z", dirt=(MUD, 0.0, 0.24, 0.85), spots=(MOSS, 6.0, 0.14), ao=0.7,
               grain=GRAIN, layers=[(DAMP, 4.0, 0.8, 0.3, 0.0, 0.55)], ao_col=GRIME, ao_dist=0.05, sat=1.0)
    o = P.obj(name, me, m); o.location = foot; o.rotation_euler = (-tilt[0], tilt[1], 0); return o


def rail(name, a, b, seed=0, jag=(0.0, 0.0)):
    """one split rail from point a to point b (its middle line), field face toward -y, two nails at each un-jagged end.
    -> [rail, nails]"""
    rnd = random.Random(seed); a, b = Vector(a), Vector(b); L = (b - a).length
    q = (b - a).to_track_quat("Z", "Y"); bm = bmesh.new()
    _log(bm, RAIL, 0.0, L, rnd, segs=6, wob=0.005, jag=jag)
    for f in bm.faces: f.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    m = D.mat("fence_rail", RAIL_T, tex="timberHD", metres=0.6, amt=0.3, along="Z", spots=(MOSS, 6.0, 0.08), ao=0.6,
              grain=GRAIN, layers=[(DAMP, 3.0, 0.3, 0.25)], edges=(WEAR, 0.04, 0.45), ao_col=GRIME, ao_dist=0.05, sat=1.0)
    o = P.obj(name, me, m); o.location = a; o.rotation_euler = q.to_euler()
    nb = bmesh.new()
    for z, j_ in ((0.05, jag[0]), (L - 0.05, jag[1])):
        if j_: continue
        for dz in (-0.018, 0.018):
            bmesh.ops.create_cone(nb, cap_ends=True, segments=8, radius1=0.006, radius2=0.005, depth=0.01,
                                  matrix=Matrix.Translation((-0.038, rnd.uniform(-0.02, 0.01), z + dz)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    nme = bpy.data.meshes.new(name + "_nails"); nb.to_mesh(nme); nb.free()
    n = P.obj(name + "_nails", nme, D.mat("fence_nail", ("#4a4440", "#3a3430", "#2a2420"), soft=0.05))
    n.location, n.rotation_euler = o.location, o.rotation_euler
    return [o, n]


def fence(name, x0=0.0, bays=4, lean=-1, broken=(-1, -1), seed=0):
    """a run of `bays` bays along +x from x0 at y 0. lean = post index that leans; broken = (bay, rail index) snapped.
    -> [objects] (posts, rails, nails, lines)"""
    rnd = random.Random(seed); posts, rails, out = [], [], []
    for i in range(bays + 1):
        tilt = (math.radians(8), math.radians(-9)) if i == lean else (rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02))
        p = post(f"{name}_post{i}", (x0 + i * BAY + rnd.uniform(-0.06, 0.06), rnd.uniform(-0.03, 0.03), 0), tilt, seed * 10 + i)
        posts.append(p)
    bpy.context.view_layer.update()

    def at(i, h, dx=0.0):          # the rail's middle line where it lies on post i's field face, h up the post
        return posts[i].matrix_world @ Vector((dx, -(0.062 + 0.036), h))
    for i in range(bays):
        for k, h in enumerate(RAILS):
            h += rnd.uniform(-0.03, 0.03)
            a = at(i, h, 0.004 if i else -0.09); b = at(i + 1, h, -0.004 if i + 1 < bays else 0.09)
            tag = f"{name}_rail{i}_{k}"
            if (i, k) == tuple(broken):          # snapped mid-bay: A droops from its nails, B hangs from post i+1 to the ground
                brk = a.lerp(b, 0.46); brk.z -= 0.07; brk.y -= 0.02
                rails += rail(tag + "A", a, brk, seed * 50 + i * 3 + k, jag=(0, 0.05))
                foot = a.lerp(b, 0.6); foot.z = 0.045; foot.y -= 0.16
                rails += rail(tag + "B", foot, b, seed * 50 + i * 3 + k + 1, jag=(0.05, 0))
                continue
            rails += rail(tag, a, b, seed * 50 + i * 3 + k)
    wood = posts + [r for r in rails if not r.name.endswith("_nails")]
    return posts + rails + P.shell(wood, LINE, thick=0.004)


VIEWS = [  # (name, camera, aim, lens)  fence along x from -4.8 to 4.8 at y 0, the field face toward -y (the sun's side)
    ("close", (0.42, -0.62, 1.48), (0.0, 0.0, 1.12), 32),            # post 2's split top + the top rails' nails
    ("in_use", (-6.6, -4.6, 1.55), (0.6, 0.0, 0.55), 22),            # four bays running across the field, a man's eye
    ("damaged", (0.9, -2.7, 1.15), (1.5, 0.0, 0.55), 24)]            # the broken rail in bay 2 + the leaning post 3
OWN_GROUND = False      # show.py's dirt plane is the field floor under the grass


def demo():
    """for show.py: four bays across a grass field, post 3 leaning, bay 2's middle rail snapped"""
    out = fence("fence", -4.8, 4, lean=3, broken=(2, 1), seed=1)
    rnd = random.Random(5); pts = []
    for o in out:
        if "_post" in o.name and o.type == "MESH" and not o.name.startswith("drawn"):
            pts += [(o.location.x + 0.13 * math.cos(a), o.location.y + 0.13 * math.sin(a), 1.15) for a in (0.3, 1.9, 3.4, 4.9)]
    for gx in range(-32, 33):
        for gy in range(-18, 14):
            pts.append((gx * 0.24 + rnd.uniform(-0.1, 0.1), gy * 0.24 + rnd.uniform(-0.1, 0.1), rnd.uniform(0.8, 1.15)))
    out.append(P.meadow(pts, "green", sway=0))
    return out

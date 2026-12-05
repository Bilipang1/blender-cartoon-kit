"""OBJECT: AMMO CRATE, British WW1 .303 S.A.A. box (Small Arms Ammunition, 1,000 rounds of Mark VII ball in chargers).
No ref video has one: built from real-world knowledge; the drawing follows the ref crates (board/props/sheets/BOX6_vs_refs.jpg:
pale deal planks, dark board lines, painted words in a dark red-brown, iron bands with nail dots).

WHAT A REAL WW1 S.A.A. BOX IS (the feature list this file builds):
  - TRUE SIZE ~0.47 x 0.19 x 0.29 m (about 18.5 x 7.5 x 11.5 in), ~30 kg full: a two-man carry by its rope handles
  - BODY: deal boards ~19 mm thick; each long side = 2 boards on edge (one board line across the middle), each end =
    2 boards, a bottom board; a dark core inside so a board gap reads as a dark line, never as a hole to the sky
  - SLIDING LID: one board running in grooves along the top, it slides out over ONE end (that end is lower by the lid's
    thickness); a brass screw head with its slot near that end holds it shut; a slid-open lid shows the tin liner inside
  - ROPE BECKETS: one per end, a hemp rope loop whose two ends go down through a wooden cleat and are knotted under it
    (12 mm rope, the cleat 13 x 3.5 cm), so the box is lifted by both ends
  - METAL CORNER STRAPS: an iron angle strap down each upright edge (two 3.5 cm legs), 3 nails per leg
  - STENCILS (real readable text, dark red-brown paint, a stencil face): front "1000" / "CARTRIDGES S.A. BALL" /
    ".303 INCH MARK VII" / "IN CHARGERS" + the War Department broad arrow; each end the broad arrow + "S.A.A."; the lid "S.A.A."
  - SURFACES + TONES (3 flat tones each, lit / mid / shade, drawn.mat): wood pale yellow deal + crateHD grain as raw paint;
    iron blue-grey; rope tan; brass screw; stencil paint dark red-brown; tin liner grey
  - WEAR + DIRT, and why: mud on the lower boards (it stands in the trench floor) fading up; darker grime patches where
    hands go (round the beckets, the lid end); rust spots on the straps (wet trench); the stencil worn through in spots
    (boxes dragged and stacked)
  - LINE: a dark shell of each part's own colour (wood #3a2615, iron #1e2327, rope #3d2c19), 3 mm (like the duckboard)
DRAWN LOOK: drawn.mat (3 tones + texture as raw paint, own colours), parts.shell line."""
import importlib, math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

L_, W_, H_, T_ = 0.47, 0.19, 0.29, 0.019          # length (x), width (y), height (z), board thickness
LID_T, ST, LEG = 0.014, 0.0025, 0.035              # lid thickness, strap thickness, strap leg width
FONT = r"C:\Windows\Fonts\STENCIL.TTF"
WOOD = ("#968b74", "#73685a", "#4a4134")          # NO PLASTIC 2026-12-04: weathered grey pine (#b39b70 still warm tan in sun) (v3 #dcb779 read clean candy yellow)
MUD = "#4e3a26"
IRON = ("#5e5f5b", "#484945", "#2f302d")          # dull dark strap steel (v3 #6a7580 read blue-grey plastic)
ROPE = ("#a89a7a", "#877a5c", "#574e38")          # grey hemp, handled darker
BRASS = ("#a68a52", "#7f683d", "#544429")          # tarnished, never candy (#e6b84e)
PAINT = ("#6c3626", "#5a2e20", "#3f2117")          # faded stencil red
TIN = ("#8c8e88", "#70726d", "#4a4c48")
LINE_W, LINE_I, LINE_R = "#3a2615", "#1e2327", "#3d2c19"


def _mats():
    """NO PLASTIC (user 2026-12-04): weathered pine with dust grain, grey blotches, grime in the joints (AO), pale rubbed
    lines only on the board edges; dull dark strap steel worn bright on its edges; tarnished brass."""
    wd = dict(tex="timberHD", metres=0.5, amt=0.3, grain=[("sandHD", 0.04, 0.08)], spots=("#7e6a4c", 3.0, 0.22), ao=0.6, ao_col="#2a1d12",
              sat=0.8, layers=[("#8d887d", 6.0, 0.45, 0.15)], edges=("#aaa290", 0.1, 0.45))      # grey weathering, rubbed edges
    return dict(
        wood=D.mat("crate_wood", WOOD, **wd),
        low=D.mat("crate_wood_low", WOOD, **wd, dirt=(MUD, -0.06, 0.0, 0.92)),
        iron=D.mat("crate_iron", IRON, tex="rustHD", metres=0.08, amt=-0.14, spots=("#5e3c24", 9.0, 0.28), ao=0.5, ao_col="#1c1712", sat=0.9,
                   edges=("#7a7871", 0.12, 0.5)),      # rubbed bare steel only on the strap edges
        rope=D.mat("crate_rope", ROPE, tex="strawHD", metres=0.08, amt=0.3, soft=0.18, sat=0.9, layers=[("#77684c", 9.0, 0.45, 0.15)]),
        brass=D.mat("crate_brass", BRASS, tex="rustHD", metres=0.05, amt=-0.2, soft=0.2, sat=0.9, split=(0.3, 0.7), spots=("#4c4a30", 40.0, 0.35)),
        paint=D.mat("crate_paint", PAINT, tex="timberHD", metres=0.5, amt=0.2, sat=0.95, spots=(WOOD[1], 14.0, 0.22)),          # worn through to the wood in spots
        tin=D.mat("crate_tin", TIN, tex="rustHD", metres=0.06, amt=-0.12, soft=0.15, sat=0.9, ao=0.4),
        nail=D.mat("crate_nail", ("#3e3a38", "#33302e", "#25221f"), soft=0.05))


def _text(name, body, size, m):
    """a flat stencil word in the local XY plane (facing +Z), centred"""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if os.path.exists(FONT): cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    tmp = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(tmp); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.curves.remove(cu)
    return P.obj(name, me, m)


def _arrow(name, size, m):
    """the War Department broad arrow: a stem and two arms meeting at the top, flat in XY"""
    bm = bmesh.new(); w = size * 0.13
    for a, b in (((0, -size / 2), (0, size / 2)), ((-size * 0.34, -size * 0.32), (0, size / 2)), ((size * 0.34, -size * 0.32), (0, size / 2))):      # crow's foot: the arms as long as the stem
        a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b - a); n = Vector((-d.y, d.x, 0)).normalized() * w / 2
        e = d.normalized() * w * 0.3
        vs = [bm.verts.new(p) for p in (a - n, a + n, b + n + e, b - n + e)]; bm.faces.new(vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, m)


def _on(o, face, u, v, out=0.0008):
    """put a flat XY decal on a face of the box: face = '-y' front, '+y' back, '+x' / '-x' ends, '+z' lid top;
    (u, v) = across / up on that face from its middle"""
    if face == "-y": o.location = (u, -W_ / 2 - out, v); o.rotation_euler = (math.pi / 2, 0, 0)
    if face == "+y": o.location = (-u, W_ / 2 + out, v); o.rotation_euler = (math.pi / 2, 0, math.pi)
    if face == "+x": o.location = (L_ / 2 + out, u, v); o.rotation_euler = (math.pi / 2, 0, math.pi / 2)
    if face == "-x": o.location = (-L_ / 2 - out, -u, v); o.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
    if face == "+z": o.location = (u, v, H_ + 0.002 + out); o.rotation_euler = (0, 0, 0)
    return o


def crate(name, loc=(0, 0, 0), yaw=0.0, lid=0.0, rot=(0, 0)):
    """one S.A.A. box, origin = the middle of its underside, long along local x. lid = how far the lid is slid out
    (metres, 0 = shut with its screw in). rot = (pitch, roll) radians. -> [root, parts...]"""
    M = _mats(); parts, lines = [], []
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.15
    g = 0.0015                                       # half a board gap
    for s in (-1, 1):                                # the long sides: two boards each
        for k, m in ((0, M["low"]), (1, M["wood"])):
            parts.append(P.rbox(name + "_side", (L_, T_, H_ / 2 - 2 * g), (0, s * (W_ / 2 - T_ / 2), H_ / 4 + k * H_ / 2), m, 0.01))
    for s in (-1, 1):                                # the ends, between the sides; the +x end is lower: the lid slides out over it
        top = H_ - (LID_T + 0.001 if s > 0 else 0.0); hb = top / 2
        for k, m in ((0, M["low"]), (1, M["wood"])):
            parts.append(P.rbox(name + "_end", (T_, W_ - 2 * T_ - 2 * g, hb - 2 * g), (s * (L_ / 2 - T_ / 2), 0, hb / 2 + k * hb), m, 0.01))
    core = P.rbox(name + "_core", (L_ - 2 * T_ - 0.004, W_ - 2 * T_ - 0.004, H_ - LID_T - 0.006), (0, 0, (H_ - LID_T - 0.006) / 2 + 0.002), M["nail"], 0.0)
    liner = P.rbox(name + "_liner", (L_ - 2 * T_ - 0.006, W_ - 2 * T_ - 0.006, 0.002), (0, 0, H_ - LID_T - 0.003), M["tin"], 0.0)
    lid_o = P.rbox(name + "_lid", (L_ - T_ - 0.002, W_ - 2 * T_ - 0.003, LID_T), (T_ / 2 + 0.001 + lid, 0, H_ - LID_T / 2 + 0.002), M["wood"], 0.01)
    parts += [lid_o]
    # rope beckets: a cleat on each end, the loop above it, the knots under it
    for s in (-1, 1):
        x = s * (L_ / 2 + 0.011); zc = H_ * 0.62
        cl = P.rbox(name + "_cleat", (0.022, 0.13, 0.035), (x, 0, zc), M["wood"], 0.012); parts.append(cl)
        xo = s * (L_ / 2 + 0.012)
        rope = P.tube(name + "_rope", [(xo, -0.045, zc + 0.012), (xo + s * 0.004, -0.05, zc + 0.05), (xo + s * 0.008, 0, zc + 0.072),
                                       (xo + s * 0.004, 0.05, zc + 0.05), (xo, 0.045, zc + 0.012)], 0.0055, M["rope"])
        for yy in (-0.045, 0.045):
            kn = P.rbox(name + "_knot", (0.016, 0.018, 0.016), (x - s * 0.002, yy, zc - 0.024), M["rope"], 0.9)
            parts.append(kn)
        lines += P.shell([rope], LINE_R, thick=0.002); parts.append(rope)
    # corner straps: an iron angle down each upright edge, the corner square belongs to the long-side leg (no overlap)
    straps, nails = [], bmesh.new()
    for sx in (-1, 1):
        for sy in (-1, 1):
            hs = H_ - 0.008 - (LID_T if sx > 0 else 0.0)
            a = P.rbox(name + "_strap", (LEG + ST, ST, hs), (sx * (L_ / 2 - LEG / 2 + ST / 2), sy * (W_ / 2 + ST / 2), hs / 2 + 0.004), M["iron"], 0.004)
            b = P.rbox(name + "_strap", (ST, LEG, hs), (sx * (L_ / 2 + ST / 2), sy * (W_ / 2 - LEG / 2), hs / 2 + 0.004), M["iron"], 0.004)
            straps += [a, b]
            for zf in (0.12, 0.5, 0.88):
                z = 0.004 + hs * zf
                for p, mx in (((sx * (L_ / 2 - LEG / 2), sy * (W_ / 2 + ST + 0.0008), z), Matrix.Rotation(math.pi / 2, 4, "X")),
                              ((sx * (L_ / 2 + ST + 0.0008), sy * (W_ / 2 - LEG / 2), z), Matrix.Rotation(math.pi / 2, 4, "Y"))):
                    bmesh.ops.create_cone(nails, cap_ends=True, segments=8, radius1=0.0035, radius2=0.003, depth=0.002, matrix=Matrix.Translation(p) @ mx)
    me = bpy.data.meshes.new(name + "_nails"); nails.to_mesh(me); nails.free(); nail_o = P.obj(name + "_nails", me, M["nail"])
    extra = [core, liner, nail_o]
    if lid == 0:                                     # the brass screw that holds the lid shut, near the sliding end
        sc_ = P.cyl(name + "_screw", 0.0075, 0.003, (L_ / 2 - 0.03, 0, H_ + 0.0035), M["brass"], seg=16)
        slot = P.rbox(name + "_slot", (0.012, 0.0022, 0.0012), (L_ / 2 - 0.03, 0, H_ + 0.0052), M["nail"], 0.0)
        slot.rotation_euler.z = 0.6; extra += [sc_, slot]; lines += P.shell([sc_], "#4a3210", thick=0.0012)
    # stencils
    dec = []
    dec.append(_on(_text(name + "_st", "1000", 0.075, M["paint"]), "-y", 0.04, 0.215))
    dec.append(_on(_arrow(name + "_arw", 0.06, M["paint"]), "-y", -0.12, 0.215))
    for t_, sz, v in (("CARTRIDGES S.A. BALL", 0.026, 0.128), (".303 INCH MARK VII", 0.026, 0.093), ("IN CHARGERS", 0.02, 0.062)):
        dec.append(_on(_text(name + "_st", t_, sz, M["paint"]), "-y", 0.0, v))
    dec.append(_on(_text(name + "_st", "1000 CARTRIDGES S.A.A.", 0.024, M["paint"]), "+y", 0.0, 0.2))
    for f in ("+x", "-x"):
        dec.append(_on(_arrow(name + "_arw", 0.045, M["paint"]), f, 0.0, 0.055))      # below the becket: the rope loop takes 0.15-0.26
        dec.append(_on(_text(name + "_st", "S.A.A.", 0.03, M["paint"]), f, 0.0, 0.112))
    dec.append(_on(_text(name + "_st", "S.A.A.  .303", 0.03, M["paint"]), "+z", lid - 0.02, 0.0))
    lines += P.shell(parts, LINE_W, thick=0.003) + P.shell(straps, LINE_I, thick=0.002)
    allp = parts + straps + extra + dec + lines
    for o in allp: o.parent = root
    root.location = loc; root.rotation_euler = (rot[1], rot[0], yaw)
    return [root] + allp


VIEWS = [  # (name, camera, aim, lens)  crate A at the origin, the stack at x 2
    ("close", (-0.62, -0.95, 0.62), (0.0, 0.0, 0.14), 30),            # the box at arm's length: front stencil, lid, straps, becket
    ("in_use", (1.05, -1.35, 1.05), (2.05, 0.15, 0.3), 26),            # a small stack on the trench floor, the top box's lid slid open
    ("corner", (0.5, -0.42, 0.52), (0.2, -0.07, 0.2), 34),             # the worn corner: strap, nails, mud, the lid screw
    ("end", (-0.85, -0.35, 0.42), (-0.24, 0.0, 0.19), 32)]             # the rope becket + the end stencil


def demo():
    """for show.py: crate A shut at the origin; a stack: two boxes side by side, a third across them with its lid slid
    open, a fourth on the ground turned"""
    out = crate("crate_A", (0, 0, 0), 0.0)
    out += crate("crate_B", (2.0, 0.0, 0), math.radians(1.5))
    out += crate("crate_C", (2.0, 0.205, 0), math.radians(-2))
    out += crate("crate_D", (2.02, 0.1, H_ + 0.003), math.radians(88), lid=0.09)
    out += crate("crate_E", (2.45, -0.45, 0), math.radians(-35))
    return out

"""OBJECT: VICKERS MACHINE GUN, Mk I (.303, British service 1912-68) on the Mk IV tripod. HERO prop (main prop rule,
look skill 2d): built from real-world knowledge; the drawing follows the Sniper ref's guns (dark blue-grey steel that
turns pale on its lit edges, warm wood, bright brass rounds, a dark line round every part).

WHAT A REAL VICKERS IS (the feature list this file builds; gun looks along local +y, gunner's right = +x):
  - TRUE SIZE: gun 1.12 m long, 0.11 m across the jacket; ~15 kg gun + 4 kg water + 22 kg tripod; bore ~0.65 m up
    on the tripod's low setting
  PARTS (11 told apart, each its own line):
   1 WATER JACKET: a 0.63 m steel tube round the barrel, R 56 mm, CORRUGATED lengthwise (24 flutes, 3 mm deep) between
     two plain end bands; a brass FILLER CAP on top at the rear, a brass DRAIN PLUG under the front, the STEAM NOZZLE
     under the front where the condenser hose screws on (brass union nut)
   2 MUZZLE: the front cap (gland), the recoil BOOSTER (a short drum) and the FLASH CONE flaring forward; the front
     sight blade on its bracket on top of the jacket's front band
   3 RECEIVER: the box 0.40 x 0.10 x 0.14 m, side plates with two rows of domed RIVETS each side, stamped serials on the
     left plate ("VICKERS LTD 1916" / "No. C 2483"), "Mk I" on the right
   4 TOP COVER: a lid over the receiver, hinged at the front (hinge pin), a catch at the rear, the REAR SIGHT LEAF
     standing up on it (base block + leaf + slide)
   5 FEED BLOCK: across the front of the receiver, out 5 cm each side, a dark slot each side the belt runs through,
     brass feed pawls on top
   6 CRANK HANDLE on the right side: hub, arm lying back, roller at its end; the FUSEE SPRING BOX on the left side
   7 SPADE GRIPS: two upright walnut grips held by a steel top and bottom arm off the rear crosspiece; between them the
     thumb TRIGGER ("push") with the safety catch above it; the trigger and grip caps worn BARE by hands (pale steel)
   8 BELT + ROUNDS: a canvas belt (45 mm wide), the .303 rounds in its pockets every 20 mm (brass case 56 mm, rim, a
     cupro-nickel bullet), ONE swept tube with its pocket bulges, from the AMMO BOX (olive steel, lid open, handle,
     stencil) up into the feed block's right side; the empty belt hangs out the left side flat to the ground
   9 CONDENSER HOSE: ONE swept tube (rubbered canvas, R 14 mm) from the steam nozzle down to the CONDENSER CAN (olive
     can, filler cap, handle, brass union on its top)
  10 TRIPOD Mk IV: the CROSSHEAD (body + brass traverse dial with tick marks + the two cheeks and the pin that hold the
     gun), three steel tube LEGS (two front splayed, a long rear one), a clamp collar + lever on each, a SHOE on each
     foot (flat plate + ankle pin, its spike in the ground)
  11 ELEVATING GEAR: the screw from the receiver's rear down to a collar on the rear leg, a sleeve, a hand wheel
  SURFACES + TONES (drawn.mat, 3 flat tones on N.L to the show sun: the same brightness from every camera, which the
  camera-band toon_metal could not keep): NO PLASTIC (2026-12-04): near-black oiled blued steel, fine pitting (rustHD) + a slow mottle (metalHD), oily grime in
  seams + round fittings (AO), thin broken bare-steel lines only on raised edges (box edges + round rims);
  hand-worn steel dull grey; tarnished brass + bronze; dark oiled walnut grips with grain + oily patches; dirty canvas
  belt (canvasHD weave); faded olive box + can with rust spots and worn edges; rubbered hose
  WEAR + DIRT, and why: bare-steel chips on the jacket, legs and shoes (knocks, dragged over parapets); the trigger and
  grip caps polished pale by hands; mud on the tripod shoes and the lower legs (they stand in the trench); rust spots on
  the box and can; dark grime in creases (AO)
  LINE: a dark shell of each part's own colour (steel #14171c, wood #2e1a0e, canvas #3d3420, brass #4a3210, olive
  #252913, hose #1c1b15), 2.5 mm on the big parts, 1.5 mm on the small ones"""
import importlib, math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

FONT = r"C:\Windows\Fonts\arialbd.ttf"
STENCIL = r"C:\Windows\Fonts\STENCIL.TTF"
R_J = 0.056                                       # jacket radius
STEEL = ("#4a4e52", "#3d4044", "#33363a")      # lead r2: lit ~#3d4246, shade ~#202326 after AgX, near neutral      # NO PLASTIC: near-black oiled blued steel (was #6c7785 -> lit #7a8693 light blue-grey); shade kept above ~#22262b
WORN = ("#6c7176", "#54585d", "#3a3d41")         # bare steel rubbed by hands, dull not chrome
BARE = "#9aa1a8"                                 # thin bare-steel lines on raised edges
BRASS = ("#9a8048", "#735e33", "#46391f")        # tarnished, never candy
NICKEL = ("#b4b0a4", "#8d8a80", "#5e5c55")
WOOD = ("#664a3a", "#4d372a", "#30231b")         # oiled walnut, darker where held
CANVAS = ("#968a66", "#776c4f", "#514935")
HOSE = ("#4e4d40", "#3d3c32", "#2a2a22")
OLIVE = ("#596043", "#454a33", "#2f3224")
DECK = ("#b08a5a", "#8c6a40", "#5e4529")
GRIME = "#14110d"                                # oil + dirt in seams, round fittings
PIT = [("rustHD", 0.022, -0.15), ("rustHD", 0.11, -0.08), ("plasterHD", 1.7, 0.10)]      # pitting + scratches at the seen size, a slow mottle; amt < 0: rust blobs read dark (pits), never pale polka dots
L_STEEL, L_WOOD, L_CANVAS, L_BRASS, L_OLIVE, L_HOSE = "#14171c", "#2e1a0e", "#3d3420", "#4a3210", "#252913", "#1c1b15"


def _mats():
    return dict(
        steel=D.mat("vickers_steel", STEEL, grain=PIT, edges=(BARE, 0.03, 0.45), edge=(BARE, 0.1, 0.5), ao=0.8, ao_col=GRIME, ao_dist=0.04, sat=0.8),
        jacket=D.mat("vickers_jacket", STEEL, grain=PIT, soft=0.3, edge=(BARE, 0.06, 0.7), ao=1.0, ao_col=GRIME, ao_dist=0.008, sat=0.8),      # flutes: dark ridges, thin catches
        legs=D.mat("vickers_legs", STEEL, grain=PIT, edge=(BARE, 0.12, 0.55), dirt=("#4a3524", 0.0, 0.16, 0.8), ao=0.6, ao_col=GRIME, ao_dist=0.04, sat=0.8),
        worn=D.mat("vickers_worn", WORN, grain=PIT, edge=("#b0b5b9", 0.1, 0.6), soft=0.18, ao=0.6, ao_col=GRIME, ao_dist=0.03, sat=0.9),
        dark=D.mat("vickers_dark", ("#22262c", "#1c1f24", "#15171b"), soft=0.04, sat=1.0),
        brass=D.mat("vickers_brass", BRASS, grain=[("rustHD", 0.05, -0.22)], spots=[("#4a3c24", 14.0, 0.35)], edge=("#c2a35e", 0.1, 0.5), ao=0.6, ao_col=GRIME, ao_dist=0.03, soft=0.2, sat=0.85),
        bronze=D.mat("vickers_bronze", ("#8c7244", "#6a5532", "#41331d"), grain=[("rustHD", 0.1, -0.16)], spots=[("#4a3a22", 12.0, 0.3)], ao=0.5, ao_col=GRIME, ao_dist=0.03, soft=0.15, sat=1.0),
        nickel=D.mat("vickers_nickel", NICKEL, grain=[("rustHD", 0.05, 0.12)], soft=0.2, sat=1.0),
        wood=D.mat("vickers_wood", WOOD, tex="timberHD", metres=0.07, amt=0.55, along="Z", spots=[("#2a1c13", 10.0, 0.35)], ao=0.6, ao_col=GRIME, ao_dist=0.03, sat=0.85),
        canvas=D.mat("vickers_canvas", CANVAS, tex="plasterHD", metres=0.12, amt=0.3, spots=[("#5e5136", 9.0, 0.35), ("#3e3322", 22.0, 0.18)], ao=0.6, ao_col=GRIME, ao_dist=0.02, sat=1.0),
        hose=D.mat("vickers_hose", HOSE, tex="plasterHD", metres=0.12, amt=0.22, soft=0.15, spots=[("#3a3226", 8.0, 0.3)], sat=1.0),
        olive=D.mat("vickers_olive", OLIVE, tex="metalHD_olive", metres=0.4, amt=0.12, grain=[("rustHD", 0.12, -0.14)], spots=[("#6e3f22", 11.0, 0.2)], edges=("#7c7c6c", 0.03, 0.5), ao=0.6, ao_col=GRIME, ao_dist=0.04, sat=1.0),
        paint=D.mat("vickers_paint", ("#c9bd98", "#b0a47f", "#857b5d"), spots=(OLIVE[1], 16.0, 0.25), sat=1.0),
        deck=D.mat("vickers_deck", DECK, tex="timberHD", metres=0.6, amt=0.3, dirt=("#5a4128", -0.4, -0.12, 0.7), ao=0.4))


def _mesh(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return P.obj(name, me, m)


def _rod(bm, a, b, r, seg=12, r2=None):
    """a cylinder from a to b into bmesh bm"""
    a, b = Vector(a), Vector(b); d = b - a
    mx = Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d.length, matrix=mx)


def rod(name, a, b, r, m, seg=12, r2=None):
    bm = bmesh.new(); _rod(bm, a, b, r, seg, r2); return _mesh(name, bm, m)


def turn(name, prof, y0, z, m, seg=32, x=0.0):
    """a turned part along +y: prof = [(radius, distance along y from y0)]"""
    o = P.lathe(name, prof, (x, y0, z), m, seg=seg, rot=(-math.pi / 2, 0, 0)); P.crisp([o], 40); return o


def _jacket(name, y0, y1, z, m, flutes=24, amp=0.003, band=0.035, seg=96):
    """the corrugated water jacket along +y: plain bands at both ends, flutes between"""
    bm = bmesh.new(); ys = [y0, y0 + band - 0.004, y0 + band]
    n = int((y1 - y0 - 2 * band) / 0.02); ys += [y0 + band + (y1 - y0 - 2 * band) * i / n for i in range(1, n)] + [y1 - band, y1 - band + 0.004, y1]
    rings = []
    for y in ys:
        fl = 1.0 if y0 + band <= y <= y1 - band else 0.0
        ring = []
        for j in range(seg):
            t = j / seg * math.tau; r = R_J - amp + amp * fl * math.cos(flutes * t) + (0.0 if fl else amp + 0.0025)
            ring.append(bm.verts.new((r * math.cos(t), y, z + r * math.sin(t))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(seg): bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = _mesh(name, bm, m); P.crisp([o], 25); return o


def _text(name, body, size, m, font=FONT):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    if os.path.exists(font): cu.font = bpy.data.fonts.load(font, check_existing=True)
    tmp = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(tmp); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.curves.remove(cu)
    return P.obj(name, me, m)


def _catmull(pts, step):
    """a smooth path through pts, resampled every `step` metres -> [(pos, tangent, s)]"""
    pts = [Vector(p) for p in pts]; ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]; dense = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(40):
            t = k / 40
            dense.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    dense.append(pts[-1]); cum = [0.0]
    for a, b in zip(dense, dense[1:]): cum.append(cum[-1] + (b - a).length)
    out, j, s = [], 0, 0.0
    while s <= cum[-1]:
        while cum[j + 1] < s: j += 1
        f = (s - cum[j]) / max(cum[j + 1] - cum[j], 1e-9); p = dense[j].lerp(dense[j + 1], f)
        out.append((p, (dense[j + 1] - dense[j]).normalized(), s)); s += step
    return out


def belt(name, pts, M, full=True, w=0.045, pitch=0.02, t=0.003, s_rounds=(0.0, 9.0)):
    """the canvas belt as ONE swept tube along pts, its width along local y; full = rounds in its pockets (cases bulge
    the canvas), else flattened empty pockets. Rounds only between s_rounds (metres along the belt). -> [belt, rounds]"""
    path = _catmull(pts, 0.002); rc = 0.0058; Y = Vector((0, 1, 0))
    bm = bmesh.new(); rings = []
    for p, tg, s in path:
        n = tg.cross(Y)
        n = n.normalized() if n.length > 1e-4 else Vector((0, 0, 1))
        du = abs(((s + pitch / 2) % pitch) - pitch / 2)
        bul = max(0.0, 1 - (du / (0.36 * pitch)) ** 2) ** 0.5 * (rc + 0.0008 if full and s_rounds[0] <= s <= s_rounds[1] else rc * 0.3)
        d = t / 2 + bul
        ring = [p + Y * a + n * b for a, b in ((-w / 2, 0), (-w / 2 + 0.003, d), (w / 2 - 0.003, d), (w / 2, 0), (w / 2 - 0.003, -d), (-w / 2 + 0.003, -d))]
        rings.append([bm.verts.new(v) for v in ring])
    for a, b in zip(rings, rings[1:]):
        for j in range(6): bm.faces.new((a[j], a[(j + 1) % 6], b[(j + 1) % 6], b[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    b_o = _mesh(name, bm, M["canvas"]); out = [b_o]
    if full:
        rb = bmesh.new(); along = Matrix.Rotation(-math.pi / 2, 4, "X")       # cone z -> +y (bullet forward)
        for p, tg, s in path[::int(round(pitch / 0.002))]:
            if not (s_rounds[0] <= s <= s_rounds[1]): continue
            base = p + Y * (-w / 2 - 0.004)
            n0 = len(rb.faces)
            bmesh.ops.create_cone(rb, cap_ends=True, segments=10, radius1=0.0066, radius2=0.0066, depth=0.002, matrix=Matrix.Translation(base + Y * 0.001) @ along)
            bmesh.ops.create_cone(rb, cap_ends=True, segments=10, radius1=rc, radius2=rc * 0.78, depth=0.056, matrix=Matrix.Translation(base + Y * 0.03) @ along)
            n1 = len(rb.faces)
            bmesh.ops.create_cone(rb, cap_ends=True, segments=10, radius1=0.0041, radius2=0.0006, depth=0.022, matrix=Matrix.Translation(base + Y * 0.069) @ along)
            rb.faces.ensure_lookup_table()
            for f in rb.faces[n1:]: f.material_index = 1
        r_o = _mesh(name + "_rounds", rb, M["brass"]); r_o.data.materials.append(M["nickel"]); out.append(r_o)
    return out


def vickers(name, loc=(0, 0, 0), yaw=0.0, hp=0.55, front=0.42, spread=0.40, rear=0.80, kit=True):
    """the gun on its tripod, origin = the ground under the crosshead, firing along local +y. hp = crosshead top
    height, front / spread / rear = where the feet stand. kit = the ammo box + belt and the condenser can + hose.
    -> [root, parts...]"""
    M = _mats(); B = hp + 0.10; big, small, wood, canv, brass, olive, hose = [], [], [], [], [], [], []
    S = M["steel"]
    # 1 water jacket + fittings
    jac = _jacket(name + "_jacket", 0.03, 0.66, B, M["jacket"]); big.append(jac)
    brass += [P.cyl(name + "_filler", 0.016, 0.016, (0, 0.10, B + R_J + 0.006), M["brass"], seg=16),
              P.cyl(name + "_filler_top", 0.011, 0.006, (0, 0.10, B + R_J + 0.016), M["brass"], seg=6),
              P.cyl(name + "_drain", 0.009, 0.012, (0, 0.62, B - R_J - 0.004), M["brass"], seg=6)]
    small.append(rod(name + "_nozzle", (0, 0.57, B - R_J + 0.01), (0, 0.57, B - R_J - 0.028), 0.009, S))
    brass.append(P.cyl(name + "_union", 0.0135, 0.014, (0, 0.57, B - R_J - 0.03), M["brass"], seg=6))
    # 2 muzzle
    big.append(turn(name + "_muzzle", [(0.0, 0.0), (0.040, 0.0), (0.040, 0.022), (0.030, 0.026), (0.030, 0.034), (0.026, 0.036),
                                      (0.026, 0.075), (0.031, 0.078), (0.047, 0.128), (0.043, 0.13), (0.012, 0.115), (0.0, 0.115)], 0.66, B, S))
    small += [P.rbox(name + "_fs_base", (0.014, 0.03, 0.02), (0, 0.635, B + R_J + 0.012), S, 0.01),
              P.rbox(name + "_fs_blade", (0.003, 0.012, 0.02), (0, 0.635, B + R_J + 0.03), S, 0.002)]
    # 3 receiver + rear crosspiece, rivets, stamps
    big.append(P.rbox(name + "_receiver", (0.10, 0.39, 0.135), (0, -0.165, B - 0.0025), S, 0.012))
    big.append(P.rbox(name + "_rearplate", (0.12, 0.016, 0.15), (0, -0.366, B), S, 0.01))
    rv = bmesh.new()
    for sx in (-1, 1):
        for zr in (B - 0.05, B + 0.045):
            for k in range(8):
                y = -0.335 + k * 0.045
                if sx < 0 and zr < B and -0.125 < y < 0.005: continue       # behind the fusee box
                bmesh.ops.create_uvsphere(rv, u_segments=8, v_segments=4, radius=0.0042,
                                          matrix=Matrix.Translation((sx * 0.0498, y, zr)) @ Matrix.Diagonal((0.55, 1, 1, 1)))
    rivets = _mesh(name + "_rivets", rv, S); small.append(rivets)
    stamps = []
    for body, z, yy, sx in (("VICKERS LTD  1916", B + 0.018, -0.22, -1), ("No. C 2483", B - 0.004, -0.22, -1), ("Mk I   C 2483", B + 0.02, -0.26, 1)):
        st = _text(name + "_stamp", body, 0.011, M["dark"]); st.location = (sx * 0.0506, yy, z); st.rotation_euler = (math.pi / 2, 0, sx * math.pi / 2); stamps.append(st)
    # 4 top cover + rear sight
    big.append(P.rbox(name + "_cover", (0.096, 0.30, 0.012), (0, -0.185, B + 0.068), S, 0.012))
    small += [rod(name + "_hinge", (-0.05, -0.03, B + 0.07), (0.05, -0.03, B + 0.07), 0.008, S),
              P.rbox(name + "_catch", (0.03, 0.012, 0.012), (0, -0.343, B + 0.074), M["worn"], 0.01),
              P.rbox(name + "_rs_base", (0.03, 0.022, 0.012), (0, -0.30, B + 0.08), S, 0.01),
              P.rbox(name + "_rs_leaf", (0.022, 0.004, 0.058), (0, -0.30, B + 0.112), S, 0.003),
              P.rbox(name + "_rs_slide", (0.026, 0.008, 0.008), (0, -0.30, B + 0.118), M["worn"], 0.004)]
    # 5 feed block
    big.append(P.rbox(name + "_feed", (0.20, 0.058, 0.066), (0, 0.0, B + 0.032), S, 0.012))
    for sx in (-1, 1): small.append(P.rbox(name + "_slot", (0.003, 0.05, 0.016), (sx * 0.1005, 0.0, B + 0.03), M["dark"], 0.0))
    brass += [P.rbox(name + "_pawl", (0.02, 0.022, 0.008), (x, 0.0, B + 0.067), M["brass"], 0.006) for x in (-0.04, 0.04)]
    # 6 crank handle (right), fusee box (left)
    small += [rod(name + "_crank_hub", (0.05, -0.12, B - 0.012), (0.068, -0.12, B - 0.012), 0.016, S, seg=16),
              P.rbox(name + "_crank_arm", (0.01, 0.17, 0.018), (0.072, -0.20, B - 0.022), S, 0.008, rot=(0.12, 0, 0)),
              rod(name + "_crank_roller", (0.066, -0.285, B - 0.033), (0.086, -0.285, B - 0.033), 0.011, M["worn"], seg=14),
              P.rbox(name + "_fusee", (0.018, 0.12, 0.05), (-0.059, -0.06, B - 0.025), S, 0.012)]
    brass.append(P.cyl(name + "_fusee_screw", 0.007, 0.003, (-0.069, -0.06, B - 0.025), M["brass"], seg=12, rot=(0, math.pi / 2, 0)))
    # 7 spade grips + trigger
    for sx in (-1, 1):
        wood.append(rod(name + "_grip", (sx * 0.068, -0.425, B - 0.05), (sx * 0.068, -0.425, B + 0.05), 0.017, M["wood"], seg=16))
        small += [P.cyl(name + "_gcap", 0.019, 0.01, (sx * 0.068, -0.425, B + zz), M["worn"], seg=16) for zz in (-0.058, 0.058)]
    small += [P.rbox(name + "_garm", (0.155, 0.07, 0.014), (0, -0.400, B + zz), S, 0.01) for zz in (-0.072, 0.072)]
    # thumb trigger = a lever: a dark worn-steel paddle on a stem out of the receiver, a pressed groove across it (a plain pale plate read as a tile)
    trig = P.rbox(name + "_trigger", (0.040, 0.0055, 0.030), (0, -0.393, B - 0.010), M["steel"], 0.006, rot=(-0.32, 0, 0))
    stem = P.rbox(name + "_trigger_stem", (0.010, 0.024, 0.007), (0, -0.381, B + 0.001), M["steel"], 0.003, rot=(-0.2, 0, 0))
    groove = P.rbox(name + "_trigger_groove", (0.032, 0.0012, 0.0022), (0, -0.3962, B - 0.012), M["dark"], 0.0, rot=(-0.32, 0, 0))
    safety = P.rbox(name + "_safety", (0.012, 0.006, 0.034), (0, -0.384, B + 0.036), M["brass"], 0.008, rot=(-0.15, 0, 0))
    small += [trig, stem]; brass.append(safety)
    # 10 tripod
    L_ = M["legs"]; top = hp - 0.09
    small.append(P.cyl(name + "_xhead", 0.046, 0.09, (0, 0, hp - 0.065), S, seg=20))      # cyl/rbox: object z ~0, the low-dirt mask would paint them all mud
    brass.append(P.cyl(name + "_dial", 0.072, 0.012, (0, 0, hp - 0.026), M["bronze"], seg=48))
    tk = bmesh.new()
    for k in range(36):
        a = k / 36 * math.tau; ln = 0.012 if k % 3 == 0 else 0.007
        _rod(tk, (0.0725 * math.cos(a), 0.0725 * math.sin(a), hp - 0.026 + 0.006 - ln), (0.0725 * math.cos(a), 0.0725 * math.sin(a), hp - 0.026 + 0.006), 0.0011, seg=4)
    ticks = _mesh(name + "_ticks", tk, M["dark"])
    for sx in (-1, 1): small.append(P.rbox(name + "_cheek", (0.008, 0.07, 0.085), (sx * 0.056, 0.005, hp + 0.02), S, 0.008))
    small.append(rod(name + "_pin", (-0.066, 0.005, hp + 0.045), (0.066, 0.005, hp + 0.045), 0.009, M["worn"], seg=12))
    feet = [(-spread, front, 0.0), (spread, front, 0.0), (0.0, -rear, 0.0)]
    legs, mud = [], []
    for k, f in enumerate(feet):
        f = Vector(f); a = Vector((f.x, f.y, 0)).normalized() * 0.03 + Vector((0, 0, top)); d = (f - a).normalized()
        legs.append(rod(name + "_leg", a, f + Vector((0, 0, 0.02)), 0.017, L_, seg=14))
        c = a.lerp(f, 0.42); small.append(rod(name + "_collar", c - d * 0.025, c + d * 0.025, 0.024, L_, seg=14))
        side = d.cross(Vector((0, 0, 1))).normalized()
        small.append(rod(name + "_clamp", c + side * 0.02, c + side * 0.075 + Vector((0, 0, 0.02)), 0.006, M["worn"], seg=8))
        yaw_f = math.atan2(d.y, d.x) - math.pi / 2
        sh = P.rbox(name + "_shoe", (0.07, 0.10, 0.014), (f.x, f.y, 0.007), L_, 0.01, rot=(0, 0, yaw_f)); mud.append(sh)
        small.append(rod(name + "_ankle", f + Vector((0, 0, 0.022)) - side * 0.03, f + Vector((0, 0, 0.022)) + side * 0.03, 0.009, L_, seg=10))
        small.append(rod(name + "_spike", (f.x, f.y, 0.0), (f.x, f.y, -0.05), 0.012, L_, seg=8, r2=0.002))
    # 11 elevating gear: receiver rear -> collar on the rear leg
    a = Vector((0, -0.035, top)); f = Vector(feet[2]); tl = (0.27 - 0.035) / (rear - 0.035); low = a.lerp(f, tl)
    z0, z1 = low.z + 0.025, B - 0.07
    small += [rod(name + "_el_sleeve", (0, -0.27, z0), (0, -0.27, z0 + (z1 - z0) * 0.45), 0.013, L_, seg=14),
              rod(name + "_el_screw", (0, -0.27, z0 + (z1 - z0) * 0.4), (0, -0.27, z1), 0.008, M["worn"], seg=12),
              rod(name + "_el_collar", low - (f - a).normalized() * 0.03, low + (f - a).normalized() * 0.03, 0.024, L_, seg=14),
              P.rbox(name + "_el_head", (0.04, 0.03, 0.02), (0, -0.27, z1 - 0.004), S, 0.008)]
    zw = z0 + (z1 - z0) * 0.45; bmw = bmesh.new()
    for k in range(24):
        a0, a1 = k / 24 * math.tau, (k + 1) / 24 * math.tau
        _rod(bmw, (0.04 * math.cos(a0), -0.27 + 0.04 * math.sin(a0), zw), (0.04 * math.cos(a1), -0.27 + 0.04 * math.sin(a1), zw), 0.006, seg=8)
    for k in range(4):
        a0 = k / 4 * math.tau + 0.4; _rod(bmw, (0, -0.27, zw), (0.04 * math.cos(a0), -0.27 + 0.04 * math.sin(a0), zw), 0.0035, seg=6)
    small.append(_mesh(name + "_handwheel", bmw, L_))
    # 8 + 9: kit
    if kit:
        bx = (0.42, -0.04)                         # ammo box: long along y, 0.11 x 0.28 x 0.20
        olive += [P.rbox(name + "_box_" + s, sz, (bx[0] + p[0], bx[1] + p[1], p[2]), M["olive"], 0.006) for s, sz, p in (
            ("l", (0.004, 0.28, 0.20), (-0.053, 0, 0.10)), ("r", (0.004, 0.28, 0.20), (0.053, 0, 0.10)),
            ("f", (0.11, 0.004, 0.20), (0, -0.138, 0.10)), ("b", (0.11, 0.004, 0.20), (0, 0.138, 0.10)), ("bot", (0.11, 0.28, 0.006), (0, 0, 0.003)))]
        small.append(P.rbox(name + "_box_in", (0.10, 0.27, 0.004), (bx[0], bx[1], 0.17), M["dark"], 0.0))
        lid = P.rbox(name + "_box_lid", (0.11, 0.28, 0.008), (bx[0] + 0.059, bx[1], 0.20 + 0.052), M["olive"], 0.006, rot=(0, math.radians(-75), 0)); olive.append(lid)
        hnd = P.tube(name + "_box_handle", [(bx[0] + 0.07, bx[1] - 0.05, 0.27), (bx[0] + 0.088, bx[1] - 0.04, 0.275), (bx[0] + 0.092, bx[1], 0.276),
                                           (bx[0] + 0.088, bx[1] + 0.04, 0.275), (bx[0] + 0.07, bx[1] + 0.05, 0.27)], 0.004, M["legs"]); small.append(hnd)
        for body, z, sz in ((".303  VICKERS", 0.135, 0.022), ("250", 0.085, 0.04)):
            t_ = _text(name + "_box_st", body, sz, M["paint"], STENCIL); t_.location = (bx[0] + 0.0556, bx[1], z); t_.rotation_euler = (math.pi / 2, 0, math.pi / 2); olive.append(t_)
        feed = [(0.098, 0, B + 0.03), (0.16, 0, B + 0.028), (0.245, -0.008, B - 0.04), (0.33, -0.022, B - 0.2),
                (0.39, -0.034, B - 0.34), (0.418, -0.04, 0.25), (0.42, -0.04, 0.15)]
        canv += belt(name + "_belt", feed, M, full=True)
        empty = [(-0.098, 0, B + 0.03), (-0.16, 0, B + 0.026), (-0.225, 0.006, B - 0.08), (-0.25, 0.012, 0.3),
                 (-0.262, 0.02, 0.09), (-0.30, 0.025, 0.012), (-0.40, 0.03, 0.0075), (-0.52, 0.03, 0.0075)]
        canv += belt(name + "_belt_empty", empty, M, full=False)
        cn = (-0.45, 0.21)                         # condenser can 0.12 x 0.24 x 0.30, left of the gun inside the front-left leg's reach
        olive.append(P.rbox(name + "_can", (0.12, 0.24, 0.30), (cn[0], cn[1], 0.15), M["olive"], 0.02))
        brass += [P.cyl(name + "_can_cap", 0.02, 0.016, (cn[0], cn[1] - 0.07, 0.307), M["brass"], seg=8),
                  P.cyl(name + "_can_union", 0.015, 0.03, (cn[0], cn[1] + 0.06, 0.312), M["brass"], seg=6)]
        small.append(P.tube(name + "_can_handle", [(cn[0], cn[1] - 0.04, 0.30), (cn[0], cn[1] - 0.03, 0.345), (cn[0], cn[1] + 0.0, 0.355),
                                                  (cn[0], cn[1] + 0.03, 0.345), (cn[0], cn[1] + 0.035, 0.30)], 0.005, M["legs"]))
        hose.append(P.tube(name + "_hose", [(0, 0.57, B - R_J - 0.035), (-0.01, 0.6, B - 0.2), (-0.08, 0.63, 0.15), (-0.2, 0.6, 0.06),
                                            (-0.42, 0.52, 0.1), (-0.5, 0.40, 0.17), (cn[0], cn[1] + 0.09, 0.3), (cn[0], cn[1] + 0.06, 0.335)], 0.014, M["hose"]))
    lines = (P.shell(big + legs, L_STEEL, thick=0.0025) + P.shell(small + mud + [ticks], L_STEEL, thick=0.0012) + P.shell(wood, L_WOOD, thick=0.002)
             + P.shell(brass, L_BRASS, thick=0.0012) + P.shell([o for o in canv if not o.name.endswith("_rounds")], L_CANVAS, thick=0.0018)
             + P.shell([o for o in canv if o.name.endswith("_rounds")], L_BRASS, thick=0.0009)
             + P.shell([o for o in olive if "_st" not in o.name], L_OLIVE, thick=0.002) + P.shell(hose, L_HOSE, thick=0.002))
    allp = big + legs + small + mud + wood + brass + canv + olive + hose + stamps + [ticks, groove] + lines
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.3
    for o in allp: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, yaw)
    return [root] + allp


OWN_GROUND = True       # the trench demo is the ground (show.py drops its plane)
G = (0.0, -5.5, 0.0)                               # gun A on the flat ground behind the parados
def _g(x, y, z): return (G[0] + x, G[1] + y, G[2] + z)


VIEWS = [  # (name, camera, aim, lens)
    ("close", _g(0.42, -1.0, 1.0), _g(0.02, -0.22, 0.62), 35),        # grips + thumb trigger + top cover + feed block + belt in
    ("in_use", (0.35, -0.55, 0.85), (0.85, 1.4, 0.3), 24),          # gun B on its platform behind the parapet sandbags, in the trench
    ("profile", _g(2.6, 0.1, 1.05), _g(0.0, 0.0, 0.33), 30),         # side profile from the right: the whole gun, tripod, box, can
    ("worn", _g(-0.62, -0.42, 0.78), _g(-0.04, -0.12, 0.64), 40),     # the worn left side: stamps, rivets, fusee box, chips
    ("front", _g(-0.75, 1.55, 0.75), _g(-0.1, 0.35, 0.42), 30)]       # muzzle cone, front sight, steam hose, condenser can


def demo():
    """for show.py: the approved trench (its own demo, untouched) with an emplacement: a plank platform over the fire step,
    gun B on it firing through a gap in the parapet sandbags; gun A alone on the flat ground behind the parados"""
    T = importlib.import_module("trench"); importlib.reload(T)
    SB = importlib.import_module("sandbag")
    out = T.demo()
    out += SB.wall("vkb", 1.32, 3.6, 1.36, courses=2, z0=0.33, seed=12, earth=False, torn=0, grass=False, marked=0.15)
    M = _mats(); top = -0.15
    for y in (0.08, 0.62, 1.12):                   # bearers across, posts down to the floor / the fire step
        out.append(P.rbox("vickers_bearer", (1.5, 0.09, 0.08), (0.8, y, top - 0.075), M["deck"], 0.02))
    for x in (0.1, 1.5):
        out.append(P.rbox("vickers_post", (0.09, 0.09, 1.5), (x, 0.08, -0.9), M["deck"], 0.02))
        out.append(P.rbox("vickers_post", (0.09, 0.09, 0.82), (x, 0.62, -0.63), M["deck"], 0.02))
    deck = [P.rbox("vickers_plank", (1.5, 0.18, 0.03), (0.8, 0.12 + i * 0.19, top - 0.015), M["deck"], 0.012, rot=(0, 0, (i % 3 - 1) * 0.006)) for i in range(6)]
    out += deck + P.shell(deck + [o for o in out if o.name.startswith(("vickers_bearer", "vickers_post"))], L_WOOD, thick=0.003)
    out += vickers("vickers_B", (0.8, 0.70, top), 0.0, hp=0.62, front=0.42, spread=0.38, rear=0.62)
    out += vickers("vickers_A", G, 0.0)
    return out

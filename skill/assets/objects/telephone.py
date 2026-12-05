"""OBJECT: WW1 BRITISH FIELD TELEPHONE "D Mk III" (1915 on: the buzzer telephone in its leather case, in every battalion
HQ dugout and forward post). No ref video has one: built from real-world knowledge in the house style; coils, posts and
wire drawn like the Mirror ref's telegraph key (BREAKDOWN §6 "Mirror 50.2": brass posts in flat tones, a dark line
round each part, wire as one line).

WHAT A REAL D Mk III IS (the feature list this file builds; front = -y, the case stands on z 0, long along x):
  - TRUE SIZE: case 0.25 x 0.13 x 0.24 m with the lid shut (~3.5 kg); a man carries it on its shoulder strap
  PARTS (each its own line):
   1 CASE: brown leather sewn over a wooden box: 4 walls + bottom, 6 mm thick; STITCHING in pale waxed thread down
     each front / side edge and round the top band (dashes ~4 mm)
   2 LID: a leather lid hinged along the back top edge, its skirt fits over the case top; open it rests tipped back
     past upright; inside it a printed INSTRUCTION CARD (real readable text) faces the user
   3 CLOSING STRAP + BUCKLE: a leather tab off the lid front with two holes, a brass buckle (frame + tongue) on a short
     strap sewn to the case front
   4 SHOULDER STRAP: 25 mm leather on a brass D-RING each side (a leather tab holds each ring), ONE swept ribbon
   5 PANEL: the instrument board inside, varnished teak, 45 mm under the case rim
   6 HANDSET (the "hand microtelephone"): black ebonite, earpiece cup + mouthpiece horn on a straight handle with a
     steel PRESS-SWITCH on top; it lies on its side across the back of the panel, cups facing front (the earpiece cap
     with its dark ear hole)
   7 HANDSET CORD: braided cloth, ONE swept tube from the handle into an ebonite grommet in the panel
   8 BUZZER KEY: a brass lever on an ebonite pivot block, a black knob at its front end, a brass contact stud under it
   9 TERMINALS: three brass binding posts (hex base, post, knurled nut, cap) at the right: L1, L2 (the line), E (earth),
     each with an ivorine label (black letters); a brass maker's plate "TELEPHONE D Mk III"
  10 WIRE LEADS: from L1 + L2 up over the right wall (lid open) and down the outside, where they join the FIELD CABLE
  11 GENERATOR CRANK on the left side: brass bushing in the leather, steel hub, flat arm, ebonite knob
  12 FIELD CABLE: D3 twisted pair, ONE swept mesh (two strands twisting round each other, 30 mm lay), dark rubbered
     braid; it runs down the crate, along the trench floor and onto a CABLE DRUM (iron flanges, axle, crank, the
     cable wound on in turns you can count)
  SURFACES + TONES (drawn.mat: 3 flat tones on N.L to the show sun): leather chocolate brown (leatherHD as raw paint),
  pale worn patches where hands and the strap rub, mud low; teak panel (timberHD); ebonite near-black warm; brass =
  drawn tones by N.L + one pale streak (shell._streaked, never toon_metal); worn steel pale; ivorine + card cream
  LINE: a dark shell of each part's own colour: leather #2a160b 2.5 mm, wood #2e1a0e, ebonite #0e0c0b, brass #4a3210,
  steel #14171c, cable #14110d; 1.2-1.5 mm on the small parts
  WEAR: worn pale leather on the edges and corners (carried, dragged on the trench floor), mud low on the case, the
  closing tab creased; the knob + key polished"""
import importlib, math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)
import vickers as V
import shell as SH

TIMES = r"C:\Windows\Fonts\timesbd.ttf"
CW, CD, CH, LH, T = 0.25, 0.13, 0.20, 0.04, 0.006      # case width (x), depth (y), body height, lid height, wall
PZ = 0.155                                              # panel top
HINGE = (0.0, CD / 2 + 0.0045, CH)
LEATHER = ("#7a5238", "#5e3f2b", "#3d281b")      # NO PLASTIC: dark dull brown, never orange (#9a6444 read orange plastic)
WOOD = ("#b07040", "#8c5531", "#5c361d")
EBON = ("#4a443e", "#3a3530", "#29251f")
BRASS = ("#94794a", "#715b37", "#483a24")      # tarnished, never candy (#f0b848)
STEEL = ("#5c5a54", "#484640", "#302f2b")      # worn dull grimy steel (#8c9094 still read pale + clean on the press-switch + crank)
IVORY = ("#efe4c6", "#d6c8a4", "#a39572")
THREAD = ("#bfae88", "#a39270", "#76694e")      # waxed thread, dirtied
CORD = ("#6a4a30", "#553a25", "#382618")
CABLE = ("#5a5246", "#463f35", "#2c2822")
LEAD1 = ("#a8452e", "#883624", "#5a2418")
OLIVE = ("#6f7445", "#585c37", "#3b3e26")      # #7d8249 read lime (#7f7f2c) on the big flat flange
L_LEA, L_WOOD, L_EB, L_BR, L_ST, L_CAB = "#3a2416", "#2e1a0e", "#1f1a15", "#4a3210", "#1c1f24", "#1a1611"      # lines dark own colour, never black (AgX MHC crushes #2a160b to #0a0704)


def _mats():
    """NO PLASTIC (user 2026-12-04): leather with real grain, darker oiled patches where hands go, scuffed pale edges +
    corners; brass tarnished + grimy; ebonite dull with dirt in its grooves (AO)."""
    hand = ("#53392a", 6.0, 0.4, 0.1)                      # darker oiled patches where hands grip
    lea = dict(tex="leatherHD", metres=0.09, amt=0.3, ao=0.45, ao_col="#21160e", sat=0.95,
               edges=("#a08670", 0.028, 0.5))           # scuffed pale edges + corners (thin, broken)
    return dict(
        leather=D.mat("telephone_leather", LEATHER, **lea, layers=[hand, ("#4a3426", 4.0, 1.0, 0.1, 0.09, 0.02)],      # top band handled most
                      dirt=("#4a3524", -0.1, -0.06, 0.6)),
        lid=D.mat("telephone_lid", LEATHER, **lea, layers=[hand]),
        strap=D.mat("telephone_strap", LEATHER, tex="leatherHD", metres=0.08, amt=0.28, sat=0.95, layers=[("#4f3627", 9.0, 0.5, 0.1)]),
        wood=D.mat("telephone_wood", WOOD, tex="timberHD", metres=0.25, amt=0.2, ao=0.5, sat=0.9),
        ebon=D.mat("telephone_ebon", EBON, tex="plasterHD", metres=0.04, amt=0.12, soft=0.14, sat=0.9, ao=0.7, ao_col="#1e1813", ao_dist=0.02,
                   layers=[("#5a5245", 12.0, 0.4, 0.08)]),      # dull worn ebonite, browned where held
        hole=D.mat("telephone_hole", ("#221d18", "#1e1a16", "#1a1613"), soft=0.02, sat=1.0),      # dark, never pure black
        brass=SH._brass("telephone_brass", BRASS, streak="#a89466", broken=0.35, tarnish=0.55, ao=0.5, ao_col="#2a2214", ao_dist=0.01),      # shell.py tarnished brass: oxide, finger marks, grime
        steel=D.mat("telephone_steel", STEEL, tex="rustHD", metres=0.05, amt=-0.18, soft=0.14, sat=0.75, ao=0.6, ao_col="#1e1a14", ao_dist=0.01,
                    spots=[("#36302a", 30.0, 0.4)]),      # oily grime patches (a Layer Weight rim covered the tiny press-switch: pale)
        ivory=D.mat("telephone_ivory", IVORY, soft=0.1, sat=1.0),
        ink=D.mat("telephone_ink", ("#2a2418", "#241f15", "#1a160f"), soft=0.02, sat=1.0),
        thread=D.mat("telephone_thread", THREAD, soft=0.1, sat=0.9),
        cord=D.mat("telephone_cord", CORD, tex="plasterHD", metres=0.12, amt=0.25),
        cable=D.mat("telephone_cable", CABLE, soft=0.15, sat=1.0),
        lead1=D.mat("telephone_lead1", LEAD1, soft=0.15),
        iron=D.mat("telephone_iron", OLIVE, tex="metalHD_olive", metres=0.4, amt=0.18, spots=("#8a4b28", 11.0, 0.18), ao=0.3, sat=1.0),
        rwood=D.mat("telephone_reelwood", WOOD, tex="timberHD", metres=0.3, amt=0.25, sat=1.0))


def _frame(t, prev):
    """a side vector at right angles to t, carried from prev (parallel transport: no flip where the path stands up)"""
    n = prev - t * t.dot(prev)
    if n.length < 1e-6: n = t.cross(Vector((0, 0, 1))) if abs(t.z) < 0.95 else t.cross(Vector((1, 0, 0)))
    return n.normalized()


def _sweep(name, path, section, m):
    """one swept mesh: section(i, p, t, s, n1, n2) -> ring of verts; caps at both ends"""
    bm = bmesh.new(); rings = []; n1 = None
    for i, (p, t, s) in enumerate(path):
        n1 = _frame(t, n1 if n1 is not None else (t.cross(Vector((0, 0, 1))) if abs(t.z) < 0.95 else t.cross(Vector((1, 0, 0)))))
        n2 = t.cross(n1); rings.append([bm.verts.new(v) for v in section(i, p, t, s, n1, n2)])
    k = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for j in range(k): bm.faces.new((a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return V._mesh(name, bm, m)


def field_cable(name, pts, M, a=0.0024, b=0.0021, lay=0.03):
    """the D3 twisted pair: ONE mesh whose section is two strands (a peanut) turning round the path every `lay` m"""
    def sec(i, p, t, s, n1, n2):
        ph = s / lay * math.pi
        return [p + (n1 * math.cos(th) + n2 * math.sin(th)) * (a + b * math.cos(th - ph) ** 2) for th in [j / 14 * math.tau for j in range(14)]]
    return _sweep(name, V._catmull(pts, 0.003), sec, M["cable"])


def strap(name, pts, M, w=0.025, th=0.003):
    """the shoulder strap: ONE flat ribbon; its width lies flat (across the path, level) wherever it can"""
    def sec(i, p, t, s, n1, n2):
        k = min(1.0, max(0.0, (p.z - 0.006) / 0.03))      # lying: face up; up the case side: face out of the side (edge-on it read as a stick)
        nf = Vector((0, 0, 1)).lerp(Vector((1 if p.x > 0 else -1, 0, 0)), k).normalized()
        wv = nf.cross(t)
        wv = wv.normalized() if wv.length > 0.2 else n1
        nv = t.cross(wv).normalized()
        return [p + wv * x + nv * y for x, y in ((-w / 2, -th / 2), (w / 2, -th / 2), (w / 2, th / 2), (-w / 2, th / 2))]
    return _sweep(name, V._catmull(pts, 0.004), sec, M["strap"])


def _ring(name, c, r, rr, m, axis="x"):
    """a D-ring / buckle frame: a loop of short rods round c in the plane across `axis`"""
    bm = bmesh.new(); c = Vector(c)
    def at(a):
        u, v = r * math.cos(a), r * math.sin(a)
        return c + (Vector((0, u, v)) if axis == "x" else Vector((u, 0, v)))
    for k in range(14): V._rod(bm, at(k / 14 * math.tau), at((k + 1) / 14 * math.tau), rr, seg=6)
    return V._mesh(name, bm, m)


def _stitches(name, runs, M, out):
    """pale thread dashes along runs [(a, b)], standing `out` off the face (normal given per run)"""
    bm = bmesh.new()
    for a, b, n in runs:
        a, b, n = Vector(a), Vector(b), Vector(n); d = b - a; k = int(d.length / 0.0065)
        for i in range(k):
            p = a + d * ((i + 0.5) / k) + n * out
            mx = Matrix.Translation(p) @ d.to_track_quat("X", "Z").to_matrix().to_4x4()
            bmesh.ops.create_cube(bm, size=1.0, matrix=mx @ Matrix.Diagonal((0.0038, 0.0011, 0.0011, 1)))
    return V._mesh(name, bm, M["thread"])


def _txt(name, body, size, m, loc, rot=(0, 0, 0), font=TIMES):
    o = V._text(name, body, size, m, font); o.location = loc; o.rotation_euler = rot; return o


def telephone(name, loc=(0, 0, 0), yaw=0.0, lid_open=True, leads=True, strap_on=True):
    """the case on its bottom (origin = the middle of the underside), front to -y. lid_open: the lid tipped back,
    the instruments in view; leads: L1 + L2 out over the right wall (only with the lid open), ending at JOIN where the
    field cable goes on. -> [root, parts...]"""
    M = _mats(); lea, wood, eb, br, st, small, lid = [], [], [], [], [], [], []
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.1
    hw, hd = CW / 2, CD / 2
    # 1 case
    lea += [P.rbox(name + "_bottom", (CW, CD, T), (0, 0, T / 2), M["leather"], 0.01),
            P.rbox(name + "_front", (CW, T, CH - T), (0, -hd + T / 2, T + (CH - T) / 2), M["leather"], 0.012),
            P.rbox(name + "_back", (CW, T, CH - T), (0, hd - T / 2, T + (CH - T) / 2), M["leather"], 0.012)]
    for sx in (-1, 1): lea.append(P.rbox(name + "_side", (T, CD - 2 * T, CH - T), (sx * (hw - T / 2), 0, T + (CH - T) / 2), M["leather"], 0.012))
    runs = [((-hw + 0.007, -hd, 0.012), (-hw + 0.007, -hd, CH - 0.012), (0, -1, 0)), ((hw - 0.007, -hd, 0.012), (hw - 0.007, -hd, CH - 0.012), (0, -1, 0)),
            ((-hw + 0.014, -hd, CH - 0.008), (hw - 0.014, -hd, CH - 0.008), (0, -1, 0))]
    for sx in (-1, 1): runs += [((sx * hw, -hd + 0.007, 0.012), (sx * hw, -hd + 0.007, CH - 0.012), (sx, 0, 0)), ((sx * hw, hd - 0.007, 0.012), (sx * hw, hd - 0.007, CH - 0.012), (sx, 0, 0))]
    small.append(_stitches(name + "_stitch", runs, M, 0.0004))
    # 5 panel
    wood.append(P.rbox(name + "_panel", (CW - 2 * T - 0.001, CD - 2 * T - 0.001, PZ - T), (0, 0, T + (PZ - T) / 2), M["wood"], 0.004))
    # 6 handset: earpiece (-x), mouthpiece (+x), handle; on its side, cups to the front
    ear = P.lathe(name + "_ear", [(0.0, 0.0), (0.012, 0.002), (0.022, 0.008), (0.027, 0.016), (0.027, 0.025), (0.025, 0.028), (0.0, 0.028)],
                  (-0.075, 0.06, PZ + 0.027), M["ebon"], seg=32, rot=(math.pi / 2, 0, 0))
    mouth = P.lathe(name + "_mouth", [(0.0, 0.0), (0.01, 0.002), (0.017, 0.009), (0.02, 0.02), (0.024, 0.029), (0.022, 0.031), (0.0, 0.031)],
                    (0.075, 0.06, PZ + 0.024), M["ebon"], seg=32, rot=(math.pi / 2, 0, 0))
    handle = V.rod(name + "_handle", (-0.058, 0.047, PZ + 0.027), (0.058, 0.047, PZ + 0.025), 0.011, M["ebon"], seg=16)
    eb += [ear, mouth, handle]; P.crisp([ear, mouth], 40)
    small += [P.cyl(name + "_earhole", 0.006, 0.001, (-0.075, 0.032 - 0.0003, PZ + 0.027), M["hole"], rot=(math.pi / 2, 0, 0), seg=16),
              P.cyl(name + "_mouthhole", 0.009, 0.001, (0.075, 0.029 - 0.0003, PZ + 0.024), M["hole"], rot=(math.pi / 2, 0, 0), seg=16)]
    st.append(P.rbox(name + "_pressel", (0.03, 0.008, 0.005), (0.0, 0.047, PZ + 0.0385), M["steel"], 0.006))
    # 7 handset cord into its grommet
    eb.append(P.cyl(name + "_grommet", 0.0065, 0.004, (-0.1, 0.0, PZ + 0.002), M["ebon"], seg=16))
    cord = P.tube(name + "_cord", [(-0.045, 0.047, PZ + 0.019), (-0.06, 0.026, PZ + 0.008), (-0.085, 0.018, PZ + 0.0055), (-0.107, 0.028, PZ + 0.0055),
                                   (-0.112, 0.01, PZ + 0.0055), (-0.1, 0.0, PZ + 0.004)], 0.0034, M["cord"])
    # 8 buzzer key
    eb.append(P.rbox(name + "_keyblock", (0.016, 0.014, 0.01), (-0.04, -0.012, PZ + 0.005), M["ebon"], 0.006))
    br += [P.rbox(name + "_key", (0.008, 0.042, 0.0035), (-0.04, -0.03, PZ + 0.0115), M["brass"], 0.004, rot=(-0.06, 0, 0)),
           P.cyl(name + "_contact", 0.0032, 0.006, (-0.04, -0.046, PZ + 0.003), M["brass"], seg=12)]
    eb.append(P.cyl(name + "_knob", 0.0072, 0.011, (-0.04, -0.047, PZ + 0.0185), M["ebon"], seg=20))
    small.append(_txt(name + "_lbl", "BUZZER", 0.0055, M["ink"], (-0.04, -0.0035, PZ + 0.0002)))
    # 9 terminals + labels + maker's plate
    for lab, y in (("L1", -0.045), ("L2", -0.02), ("E", 0.005)):
        br += [P.cyl(name + "_tbase", 0.0072, 0.004, (0.095, y, PZ + 0.002), M["brass"], seg=6),
               P.cyl(name + "_tpost", 0.003, 0.016, (0.095, y, PZ + 0.008), M["brass"], seg=10),
               P.cyl(name + "_tnut", 0.0065, 0.007, (0.095, y, PZ + 0.0145), M["brass"], seg=16),
               P.cyl(name + "_tcap", 0.0042, 0.003, (0.095, y, PZ + 0.0195), M["brass"], seg=12)]
        small += [P.rbox(name + "_ivo", (0.014, 0.011, 0.0012), (0.075, y, PZ + 0.0006), M["ivory"], 0.0),
                  _txt(name + "_lbl", lab, 0.0075, M["ink"], (0.075, y, PZ + 0.0013))]
    br.append(P.rbox(name + "_plate", (0.048, 0.017, 0.0014), (0.022, -0.042, PZ + 0.0007), M["brass"], 0.0))
    small += [_txt(name + "_lbl", "TELEPHONE", 0.0055, M["ink"], (0.022, -0.0385, PZ + 0.0015)),
              _txt(name + "_lbl", "D Mk III", 0.0062, M["ink"], (0.022, -0.0465, PZ + 0.0015))]
    # 11 generator crank, left side
    br.append(P.cyl(name + "_bush", 0.012, 0.004, (-hw - 0.001, -0.02, 0.10), M["brass"], rot=(0, math.pi / 2, 0), seg=20))
    st += [V.rod(name + "_hub", (-hw, -0.02, 0.10), (-hw - 0.016, -0.02, 0.10), 0.0065, M["steel"], seg=14),
           P.rbox(name + "_arm", (0.005, 0.013, 0.056), (-hw - 0.0135, -0.02, 0.077), M["steel"], 0.005)]
    eb.append(V.rod(name + "_cknob", (-hw - 0.016, -0.02, 0.055), (-hw - 0.043, -0.02, 0.055), 0.0065, M["ebon"], seg=14, r2=0.0078))
    # 3 buckle on the case front (lid tab drops over it shut)
    lea.append(P.rbox(name + "_keeper", (0.022, 0.003, 0.05), (0, -hd - 0.0015, 0.115), M["strap"], 0.004))
    br += [_ring(name + "_buckle", (0, -hd - 0.0045, 0.146), 0.012, 0.0018, M["brass"], axis="y"),
           V.rod(name + "_tongue", (0, -hd - 0.0045, 0.134), (0, -hd - 0.0062, 0.157), 0.0013, M["brass"], seg=6)]
    # 4 strap rings
    for sx in (-1, 1):
        lea.append(P.rbox(name + "_rtab", (0.004, 0.022, 0.03), (sx * (hw + 0.002), 0.035, 0.178), M["strap"], 0.004))
        br.append(_ring(name + "_dring", (sx * (hw + 0.005), 0.035, 0.158), 0.011, 0.0022, M["brass"], axis="x"))
    # 2 lid (built shut, hung on its pivot at the hinge)
    s = 0.0045
    lid += [P.rbox(name + "_lidtop", (CW + 2 * s, CD + 2 * s, T), (0, 0, CH + LH - T / 2), M["lid"], 0.012),
            P.rbox(name + "_lidf", (CW + 2 * s, 0.004, LH - T + 0.016), (0, -hd - s + 0.002, CH + (LH - T - 0.016) / 2), M["lid"], 0.008),
            P.rbox(name + "_lidb", (CW + 2 * s, 0.004, LH - T), (0, hd + s - 0.002, CH + (LH - T) / 2), M["lid"], 0.008)]
    for sx in (-1, 1): lid.append(P.rbox(name + "_lids", (0.004, CD + 2 * s - 0.008, LH - T + 0.016), (sx * (hw + s - 0.002), 0, CH + (LH - T - 0.016) / 2), M["lid"], 0.008))
    tab = P.rbox(name + "_tab", (0.024, 0.0035, 0.05), (0, -hd - s - 0.0018, CH - 0.03), M["strap"], 0.006); lid.append(tab)
    lsmall = [P.cyl(name + "_tabhole", 0.0022, 0.004, (0, -hd - s - 0.0018, z), M["hole"], rot=(math.pi / 2, 0, 0), seg=10) for z in (CH - 0.038, CH - 0.05)]
    lsmall.append(_stitches(name + "_lstitch", [((-hw + 0.004, -hd - s - 0.0005, CH + 0.012), (hw - 0.004, -hd - s - 0.0005, CH + 0.012), (0, -1, 0)),
                                                 ((-hw + 0.004, -hd - s - 0.0005, CH + LH - 0.007), (hw - 0.004, -hd - s - 0.0005, CH + LH - 0.007), (0, -1, 0))], M, 0.0))
    card = P.rbox(name + "_card", (CW - 0.05, CD - 0.03, 0.0012), (0, 0, CH + LH - T - 0.0007), M["ivory"], 0.0); lid.append(card)
    zc = CH + LH - T - 0.0015; up = (math.pi, 0, 0)       # text faces down shut: tipped back it reads upright to the front
    for body, y, sz in (("TELEPHONE SET  D Mk III", -0.035, 0.0105), ("TO CALL: PRESS BUZZER KEY", -0.016, 0.0078),
                        ("TERMINALS  L1  L2 : LINE", -0.002, 0.0078), ("E : EARTH PIN", 0.011, 0.0078), ("PRESS SWITCH TO SPEAK", 0.025, 0.0078)):
        lsmall.append(_txt(name + "_card_t", body, sz, M["ink"], (0, y, zc), up))
    # 10 leads over the right wall
    out = []
    if leads and lid_open:
        for y, m in ((-0.045, M["lead1"]), (-0.02, M["cable"])):
            out.append(P.tube(name + "_lead", [(0.1, y, PZ + 0.012), (0.109, y, PZ + 0.02), (0.113, y, 0.188), (0.122, y, CH + 0.0055),
                                               (0.131, y, 0.192), (0.1335, y, 0.17), JOIN], 0.0023, m))
    # 4 shoulder strap lying behind the case (z 0 = what it stands on)
    if strap_on:
        out.append(strap(name + "_strap", [(-hw - 0.006, 0.035, 0.148), (-hw - 0.02, 0.05, 0.09), (-hw - 0.03, 0.062, 0.02), (-0.13, 0.077, 0.0035),
                                           (-0.04, 0.08, 0.0035), (0.06, 0.078, 0.0035), (0.13, 0.077, 0.0035), (hw + 0.03, 0.062, 0.02),
                                           (hw + 0.02, 0.05, 0.09), (hw + 0.006, 0.035, 0.148)], M))
    lines = (P.shell(lea + [o for o in out if "_strap" in o.name], L_LEA, thick=0.0025) + P.shell(wood, L_WOOD, thick=0.002)
             + P.shell(eb + [cord], L_EB, thick=0.0014) + P.shell(br, L_BR, thick=0.0012) + P.shell(st, L_ST, thick=0.0012)
             + P.shell([o for o in out if "_lead" in o.name], L_CAB, thick=0.0010))
    llines = P.shell(lid, L_LEA, thick=0.0025)
    for o in lea + wood + eb + br + st + small + [cord] + out + lines: o.parent = root
    piv = bpy.data.objects.new(name + "_hinge", None); bpy.context.scene.collection.objects.link(piv); piv.location = HINGE; piv.empty_display_size = 0.03
    inv = Matrix.Translation(HINGE).inverted()
    for o in lid + lsmall + llines: o.parent = piv; o.matrix_parent_inverse = inv
    piv.parent = root; piv.rotation_euler.x = math.radians(-105) if lid_open else 0.0
    root.location = loc; root.rotation_euler = (0, 0, yaw)
    return [root, piv] + lea + wood + eb + br + st + small + [cord] + out + lines + lid + lsmall + llines


JOIN = (0.135, -0.034, 0.15)       # where the two leads meet the field cable (case-local)


def _wind_mat(z0, pitch=0.0048):
    """the cable turns on the drum: CABLE tones + a dark gap between each turn (local z = the axle), so the turns read
    from straight on, not only where the profile's bumps catch the light at a slant"""
    m = bpy.data.materials.get("telephone_wind")
    if m: return m
    m = D.mat("telephone_wind", CABLE, soft=0.15, sat=1.0); N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.new("ShaderNodeTexCoord"); sz = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sz.inputs[0])
    u = N.new("ShaderNodeMath"); u.operation = "MULTIPLY_ADD"; L.new(sz.outputs["Z"], u.inputs[0]); u.inputs[1].default_value = 1 / pitch; u.inputs[2].default_value = -z0 / pitch
    pp = N.new("ShaderNodeMath"); pp.operation = "PINGPONG"; L.new(u.outputs[0], pp.inputs[0]); pp.inputs[1].default_value = 0.5      # 0 at a gap, 0.5 on a turn's crown
    r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.06; r.inputs["From Max"].default_value = 0.16
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.9, 0.0; L.new(pp.outputs[0], r.inputs["Value"])
    return SH._over(m, r.outputs["Result"], "#0e0c0a")


def reel(name, loc=(0, 0, 0), yaw=0.0):
    """the cable drum standing on its flanges, axle along local x; -> ([root, parts...], take-off point local)"""
    M = _mats(); R, zc, hw = 0.13, 0.13, 0.062
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root)
    fl = [P.cyl(name + "_flange", R, 0.01, (sx * hw, 0, zc), M["iron"], rot=(0, math.pi / 2, 0), seg=40) for sx in (-1, 1)]
    holes = [P.cyl(name + "_lighten", 0.022, 0.0104, (sx * hw, 0.075 * math.cos(a), zc + 0.075 * math.sin(a)), M["cable"], rot=(0, math.pi / 2, 0), seg=16)
             for sx in (-1, 1) for a in (0.5, 0.5 + math.tau / 3, 0.5 + 2 * math.tau / 3)]
    prof = [(0.0, -hw + 0.005)] + [(0.092 + 0.0035 * abs(math.sin(math.pi * i / 2)), -hw + 0.005 + i * 0.0048 / 2) for i in range(int((2 * hw - 0.01) / 0.0024) + 1)] + [(0.0, hw - 0.005)]
    wind = P.lathe(name + "_wind", [(r, z) for r, z in prof], (0, 0, zc), _wind_mat(-hw + 0.005), seg=48, rot=(0, math.pi / 2, 0))
    ax = V.rod(name + "_axle", (-hw - 0.03, 0, zc), (hw + 0.03, 0, zc), 0.011, M["steel"], seg=14)
    arm = P.rbox(name + "_carm", (0.006, 0.014, 0.08), (hw + 0.024, 0, zc - 0.035), M["steel"], 0.005)
    kn = V.rod(name + "_cknob", (hw + 0.027, 0, zc - 0.07), (hw + 0.065, 0, zc - 0.07), 0.009, M["rwood"], seg=14, r2=0.0105)
    lines = P.shell(fl, L_ST, thick=0.0025) + P.shell([wind], L_CAB, thick=0.0018) + P.shell([ax, arm], L_ST, thick=0.0014) + P.shell([kn], L_WOOD, thick=0.0014)
    allp = fl + holes + [wind, ax, arm, kn] + lines
    for o in allp: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, yaw)
    return [root] + allp, Vector((0.0, -0.0935, zc - 0.012))


OWN_GROUND = True
FX, FY = -0.1, 0.24                                 # crate B on the trench floor (between the drain and the fire step)
G = (0.0, -5.5)                                      # phone A on the flat ground behind the parados
_Z = {}


def _ground(x, y):
    g = bpy.data.objects.get("trench_ground")
    ok, hit, n, i = g.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)))
    return hit.z if ok else 0.0


def _g(x, y, z): return (G[0] + x, G[1] + y, _Z.get("G", 0.0) + z)


VIEWS = [  # (name, camera, aim, lens)  filled in by demo() (heights come off the ground)
]


def demo():
    """for show.py: the approved trench; B on an S.A.A. crate on the trench floor, lid open, its cable down the crate
    front and along the floor onto a drum; A open on the ground behind the parados with its cable to a drum, C shut
    beside it (the worn leather)"""
    T = importlib.import_module("trench"); importlib.reload(T)
    C = importlib.import_module("crate"); importlib.reload(C)
    out = T.demo(); bpy.context.view_layer.update()
    fz = _ground(FX, FY); _Z["G"] = gz = _ground(*G)
    out += C.crate("tel_crate", (FX, FY, fz), 0.0)
    top = fz + C.H_ + 0.003
    out += telephone("telephone_B", (FX, FY, top), 0.0)
    rx, ry = FX + 0.55, 0.25; rz = _ground(rx, ry)
    rb, tk = reel("tel_reel_B", (rx, ry, rz), 0.0); out += rb
    loc = lambda p: Vector((FX + p[0], FY + p[1], top + p[2]))
    pts = [loc(JOIN), loc((0.136, -0.06, 0.08)), loc((0.12, -0.084, 0.008)), loc((0.112, -0.1, 0.004)), loc((0.106, -0.1015, -0.012)),
           loc((0.1, -0.1015, -0.12)), loc((0.1, -0.103, -0.24))]
    for x, y in ((FX + 0.12, FY - 0.125), (FX + 0.24, FY - 0.13), (FX + 0.36, FY - 0.115), (rx - 0.03, ry - 0.125)):
        pts.append(Vector((x, y, _ground(x, y) + 0.0045)))
    pts += [Vector((rx, ry - 0.115, rz + 0.04)), Vector((rx, ry, rz)) + tk]
    out.append(field_cable("telephone_B_cable", pts, _mats())); out += P.shell(out[-1:], L_CAB, thick=0.0012)
    # A + C on the flat ground
    out += telephone("telephone_A", _g(0, 0, 0), 0.0)
    ra, tka = reel("tel_reel_A", _g(0.6, -0.05, 0), math.radians(-90))
    out += ra
    tw = Vector(_g(0.6, -0.05, 0)) + Matrix.Rotation(math.radians(-90), 3, "Z") @ tk
    pa = [Vector(_g(*JOIN)), Vector(_g(0.137, -0.05, 0.06)), Vector(_g(0.15, -0.07, 0.0045)), Vector(_g(0.3, -0.1, 0.0045)), Vector(_g(0.42, -0.06, 0.0045)),
          Vector(_g(0.47, -0.05, 0.0045)), tw + Vector((-0.04, 0, -0.08)), tw]
    out.append(field_cable("telephone_A_cable", pa, _mats())); out += P.shell(out[-1:], L_CAB, thick=0.0012)
    out += telephone("telephone_C", _g(-0.45, 0.25, 0), math.radians(18), lid_open=False, leads=False)
    VIEWS[:] = [
        ("close", _g(0.2, -0.52, 0.6), _g(0.0, -0.01, 0.16), 40),          # A open: handset, key, terminals, the card in the lid
        ("terminals", _g(0.33, -0.25, 0.33), _g(0.1, -0.02, 0.17), 50),    # the posts, labels, leads over the wall, the cable on
        ("in_use", (FX - 0.75, -0.3, fz + 1.05), (FX + 0.2, FY, fz + 0.25), 26),   # B on the crate in the trench, cable to the drum
        ("worn", _g(-0.75, -0.3, 0.38), _g(-0.45, 0.25, 0.12), 34),        # C shut: worn leather, stitching, buckle, strap, crank
        ("reel", _g(0.55, -0.75, 0.45), _g(0.45, -0.05, 0.1), 32)]         # the drum: turns of cable, flanges, crank
    return out

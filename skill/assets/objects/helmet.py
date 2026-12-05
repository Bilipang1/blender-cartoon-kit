"""OBJECT: WW1 BRITISH BRODIE HELMET (Steel Helmet Mk I, 1916-18: "tin hat", "soup bowl"). Batch 3 (kit). No ref video
has one as a 3D prop (our characters wear it as a flat card): built from real knowledge in the house style.

WHAT A REAL MK I BRODIE IS (the feature list this file builds):
  - TRUE SIZE: one pressed manganese-steel shell, ~0.30 m across x 0.33 m front-to-back (an OVAL, longer fore-aft),
    ~0.10 m tall; the bowl ~0.21 m across, the BRIM ~4.5 cm wide all round and nearly FLAT, drooping a little at its
    edge. ~1 kg. What makes it a Brodie and not a bowl or a hat: the wide flat brim on the same plane all round, the
    shallow round crown, the oval plan, the rolled rim.
  - PARTS (8 told-apart parts):
      1 the SHELL: shallow bowl with near-upright sides turning into a round crown, a soft fillet into the brim
      2 the ROLLED RIM: a separate steel edging crimped round the brim (r 4 mm bead): the edge that takes the knocks
      3 the CROWN RIVET: one domed rivet at the top (it holds the liner inside)
      4 two CHINSTRAP LUGS: riveted inside at the sides, their rivet heads show outside
      5 the LINER: oilcloth (American cloth) crown hanging inside, 12 mm off the steel, its edge just above the brim plane
      6 the CHINSTRAP: ONE leather strap from lug to lug (one swept strip + one line, cartoon-look 2d)
      7 the BUCKLE on the strap (brass)
      8 option: a HESSIAN COVER (sandbag cloth) laced over the shell and brim, wrinkled, turned under the rim
  - SURFACES: shell, rim, lugs, rivets = PAINTED steel, matt khaki green with SAND thrown into the wet paint (the anti-
    shine finish): drawn tones by N.L (drawn.mat), metallic 0, sandHD as raw paint. Liner = oilcloth (noise grain; canvasHD made plaid), strap
    = leather (leatherHD), cover = hessian (a procedural over-under weave, stitched edge, damp patch).
  - TONES (2-3): paint lit #74724a / mid #585a39 / shade #3b3d27; bare steel in chips #6a6660; mud #4a3524; oilcloth
    #8c6f45 / #6e5534 / #4a3822; leather #7a4a28 / #5e3820 / #3c2414; hessian #a8946a / #85724e / #574a31.
  - WEAR + DIRT and why: paint CHIPS thickest on the rolled rim (every knock lands on the edge), a few on the crown;
    mud low on the brim (put down in the trench). Damaged (`dent`): a DENT punched into the bowl side (shrapnel / a
    fall), far more chips, the liner pushed in with it.
  - LINE: a dark olive shell (#23250f) 3 mm = 1 % of the width (brim edge and bowl still read at 3 m); strap,
    liner and buckle 1.5 mm in their own dark shades.
IN USE: upside down on sandbags (liner + strap seen), hung on a stake (strap hanging), dropped on the ground (dented).
rifle.py did not exist when this was built: the stake stands in for the rifle butt."""
import importlib, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
import bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
import drawn as D; importlib.reload(D)
import shell as SH; importlib.reload(SH)          # wear layers: _over / _noise / _grain (read only)

RB, ZB, HC, T = 0.112, 0.012, 0.084, 0.0025      # bowl radius at its foot, foot height, crown top, steel (drawn) thickness
RR, ZR, BEAD = 0.148, -0.003, 0.004              # brim edge radius, rim bead centre height, bead radius
OVAL, PW = 1.1, 1.75                              # fore-aft stretch (y), crown roundness (superellipse power)
GAP, LT = 0.012, 0.0015                          # liner off the steel, liner thickness
RL = RB - T - GAP; LTOP = HC - T - GAP; LZ = 0.006   # liner radius, liner crown top, liner edge height
PIVOT = LTOP - LT                                # inside of the liner crown: where a stake top touches
PAINT = ("#6c6a4d", "#525339", "#363828"); BARE = "#3f3d3a"; MUD = "#4a3524"      # faded olive (v1 #74724a read toy-green); chips = dark bare steel
LINER = ("#8c6f45", "#6e5534", "#4a3822"); LEATHER = ("#6e4c34", "#553a28", "#37261a")
BRASS = ("#a68a52", "#7f683d", "#544429"); HESSIAN = ("#978460", "#776646", "#4e432e")      # round 2: #a8946a read pale + plain      # brass tarnished, never candy; hessian weathered: v1 #b9a173 sank into the new sandbags
LINE, LINE_L, LINE_S, LINE_H = "#23250f", "#2e2416", "#2a180c", "#3b2a19"
ZL = 0.024; XL = RB * (1 - ((ZL - ZB) / (HC - ZB)) ** PW) ** (1 / PW) - T - 0.0034      # chinstrap lugs: inside the bowl wall at ZL (a fixed XL poked through)


def dome_z(r, rb, zb, top):
    """height of a crown of foot radius rb at radius r"""
    q = min(1.0, r / rb); return zb + (top - zb) * max(0.0, 1 - q ** PW) ** (1 / PW)


def _dome(rb, zb, top, n=26, down=True):
    """crown points from the top (r 0) to the foot (rb, zb), dense near the steep foot"""
    ts = [math.pi / 2 * (1 - i / n) for i in range(n + 1)]
    p = [(rb * math.cos(t) ** (2 / PW), zb + (top - zb) * math.sin(t) ** (2 / PW)) for t in ts]
    return p if down else p[::-1]


def brim_z(r):      # top of the brim: flat, drooping a little toward the edge
    return 0.0065 - 0.011 * max(0.0, (r - RB) / (RR - RB)) ** 1.5


def _shell_prof():
    p = _dome(RB, ZB, HC) + [(RB + 0.004, 0.0088), (RB + 0.009, brim_z(RB + 0.009) + 0.0008)]
    rs = [RB + 0.015 + (RR - 0.003 - RB - 0.015) * i / 10 for i in range(11)]
    p += [(r, brim_z(r)) for r in rs] + [(r, brim_z(r) - T) for r in reversed(rs)]
    p += [(RB + 0.006, 0.0088 - T - 0.0012), (RB - T, ZB - 0.001)]
    return p + _dome(RB - T, ZB - 0.001, HC - T, down=False)


def _bead_prof():
    return [(RR + BEAD * math.cos(a), ZR + BEAD * math.sin(a)) for a in [math.tau * i / 14 for i in range(15)]]


def _liner_prof():
    return _dome(RL, LZ + 0.002, LTOP) + [(RL, LZ), (RL - LT, LZ)] + _dome(RL - LT, LZ + 0.002, LTOP - LT, down=False)


def _cover_prof():
    o, i_ = 0.0045, 0.0025                          # outer / inner skin off the paint
    p = _dome(RB + o, ZB, HC + o) + [(RB + 0.004 + o * 0.7, 0.0088 + o), (RB + 0.009, brim_z(RB + 0.009) + o)]
    rs = [RB + 0.015 + (RR - 0.004 - RB - 0.015) * k / 8 for k in range(9)]
    p += [(r, brim_z(r) + o) for r in rs]
    p += [(RR + 0.0085 * math.cos(a), ZR + 0.0085 * math.sin(a)) for a in [math.radians(90 - 18 * k) for k in range(11)]]
    ru = [RR - 0.004 - 0.018 * k / 4 for k in range(5)]
    p += [(r, brim_z(r) - T - 0.004) for r in ru] + [(r, brim_z(r) - T - 0.0025) for r in reversed(ru)]
    p += [(RR + 0.007 * math.cos(a), ZR + 0.007 * math.sin(a)) for a in [math.radians(-90 + 18 * k) for k in range(11)]]
    p += [(r, brim_z(r) + i_) for r in reversed(rs)] + [(RB + 0.004 + i_ * 0.7, 0.0088 + i_)]
    return p + _dome(RB + i_, ZB + 0.001, HC + i_, down=False)


def _shape(o, dent, k=1.0, wrinkle=0.0, seed=0, off=0.0):
    """oval plan, the dent pushed into the bowl (k = how much of it this part takes; off = how far inside the shell this
    part sits: its dent weight is read off the shell, else the liner lagged and showed through), cloth wrinkles (outward only)"""
    if dent: ad, zd, dep = dent; c = Vector((RB * math.cos(math.radians(ad)), RB * math.sin(math.radians(ad)) * OVAL, zd))
    wd = [0.0] * len(o.data.vertices)
    for v in o.data.vertices:
        v.co.y *= OVAL
        if dent and v.co.z > 0.008:
            q = v.co + Vector((v.co.x, v.co.y, 0)).normalized() * off if off else v.co
            w = math.exp(-((q - c).length ** 2) / (2 * 0.036 ** 2)); n = (c - Vector((0, 0, -0.04))).normalized()
            w *= min(1.0, (v.co.z - 0.008) / 0.03) ** 1.5      # eased in from the brim: pushed hard at the foot, the fillet folded over (a slit)
            v.co -= n * dep * k * w
            if k == 1.0: wd[v.index] = w
        if wrinkle:
            a = math.atan2(v.co.y, v.co.x); f = 0.5 + 0.5 * math.sin(13 * a + 70 * v.co.z + seed) * math.sin(7 * a - 40 * v.co.z)
            d = Vector((v.co.x, v.co.y, v.co.z + 0.05)).normalized(); v.co += d * wrinkle * f * min(1.0, v.co.xy.length / 0.05)      # none at the pole (a star)
    if dent and k == 1.0:      # "dent" weight: the shader lifts the dent's dark wall to mid (it read as a hole)
        a = o.data.attributes.get("dent") or o.data.attributes.new("dent", "FLOAT", "POINT"); a.data.foreach_set("value", wd)


def _spline(pts, n=6):
    """Catmull-Rom through pts -> dense points"""
    P_ = [Vector(pts[0])] + [Vector(p) for p in pts] + [Vector(pts[-1])]; out = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for s in range(n):
            t = s / n; out.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    return out + [Vector(pts[-1])]


def _strip(name, pts, w, th, m, side=(0, 1, 0)):
    """the chinstrap: ONE swept flat strip (width w along `side`, thickness th) through pts -> object, + frames"""
    sp = _spline(pts); bm = bmesh.new(); rings = []; frames = []
    for i, p in enumerate(sp):
        t = (sp[min(i + 1, len(sp) - 1)] - sp[max(i - 1, 0)]).normalized()
        s = Vector(side) - t * t.dot(Vector(side)); s.normalize(); n = t.cross(s)
        rings.append([bm.verts.new(p + s * a * w / 2 + n * b * th / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); frames.append((p, t, s, n))
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(4): bm.faces.new((r0[j], r0[(j + 1) % 4], r1[(j + 1) % 4], r1[j]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return P.obj(name, me, m), frames


def _strap_pts(mode):
    """the chinstrap's path lug to lug (helmet's own axes, crown up). hang = hanging below the brim and a little
    forward (helmet hung up); in = the helmet lies upside down: the strap falls into the liner and lies on it."""
    if mode == "hang":
        half = [(-XL, 0, ZL - 0.004), (-XL + 0.002, -0.004, -0.004), (-0.088, -0.018, -0.045), (-0.062, -0.045, -0.1), (-0.024, -0.064, -0.128)]
        return half + [(-x, y, z) for x, y, z in reversed(half)]
    y = -0.02; li = lambda x: dome_z(math.hypot(x, y / OVAL), RL - LT, LZ + 0.002, LTOP - LT)
    half = [(-XL, 0, ZL - 0.004), (-XL + 0.003, -0.004, 0.0), (-0.084, -0.012, -0.003), (-0.074, y, li(0.074) - 0.0035)]
    half += [(x, y, li(x) - 0.0035) for x in (-0.05, -0.022)]
    return half + [(-x, y_, z) for x, y_, z in reversed(half)]


def _dent_shade(m):
    """THE DENT READS AS A DENT, not a hole: where the "dent" weight > ~0.3 the N.L into the tone ramp is floored at mid
    (no dark core), and the dent's far wall (turned to the light) gets the lit tone + a little more (the lit rim)"""
    N, L = m.node_tree.nodes, m.node_tree.links
    if "DENT" in N: return m
    dv = next(n for n in N if n.type == "VECT_MATH" and n.operation == "DOT_PRODUCT"); nl = dv.outputs["Value"]
    users = [l.to_socket for l in nl.links]
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "dent"; at.attribute_type = "GEOMETRY"; at.name = "DENT"
    t = D._m(N, L, "MINIMUM", D._m(N, L, "MULTIPLY", at.outputs["Fac"], 3.0), 1.0)
    floor = D._m(N, L, "MULTIPLY_ADD", t, 1.14, -1.0)                        # t 0 -> -1 (no floor), t 1 -> 0.14 (mid)
    rim = D._m(N, L, "MULTIPLY", D._m(N, L, "GREATER_THAN", nl, 0.0), D._m(N, L, "MULTIPLY", t, 1.0))      # firm lit rim on the far wall
    out = D._m(N, L, "ADD", D._m(N, L, "MAXIMUM", nl, floor), rim)
    for s_ in users: L.new(out, s_)
    hollow = N.new("ShaderNodeMapRange"); hollow.inputs["From Min"].default_value, hollow.inputs["From Max"].default_value = 0.25, 0.75
    hollow.inputs["To Max"].default_value = 0.75; hollow.interpolation_type = "SMOOTHSTEP"; L.new(at.outputs["Fac"], hollow.inputs["Value"])
    return SH._over(m, hollow.outputs["Result"], "#444430")      # the hollow a little darker + dirtier than the dome: mid, never shade


def _fold(m, colour="#2f2e20", s=0.85):
    """GRIME IN THE RIM FOLD: where the bowl meets the brim (plan radius ~RB, low z) dirt packs dark"""
    N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    r = D._m(N, L, "SQRT", D._m(N, L, "ADD", D._m(N, L, "POWER", sp.outputs["X"], 2.0), D._m(N, L, "POWER", D._m(N, L, "DIVIDE", sp.outputs["Y"], OVAL), 2.0)))
    band = N.new("ShaderNodeMapRange"); band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = 0.0, 0.011
    band.inputs["To Min"].default_value, band.inputs["To Max"].default_value = 1.0, 0.0
    L.new(D._m(N, L, "ABSOLUTE", D._m(N, L, "SUBTRACT", r, RB + 0.004)), band.inputs["Value"])
    low = N.new("ShaderNodeMapRange"); low.inputs["From Min"].default_value, low.inputs["From Max"].default_value = 0.012, 0.03
    low.inputs["To Min"].default_value, low.inputs["To Max"].default_value = 1.0, 0.0; L.new(sp.outputs["Z"], low.inputs["Value"])
    nz = SH._noise(m, 60.0, 0.75, 0.15)
    sn = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sn.inputs[0])      # outer skin only: on the underside it hit black
    up = D._m(N, L, "GREATER_THAN", sn.outputs["Z"], 0.2)
    return SH._over(m, D._m(N, L, "MULTIPLY", D._m(N, L, "MULTIPLY", band.outputs["Result"], low.outputs["Result"]), D._m(N, L, "MULTIPLY", D._m(N, L, "MULTIPLY", nz, s), up)), colour)


def _paint(m):
    """uneven faded paint + scuffs + grit at the close view (round 2: the dome still read smooth)"""
    SH._over(m, SH._noise(m, 14.0, 0.44, 0.12, strength=0.55), "#75735b")                  # faded blotches, hard-ish edged
    SH._over(m, SH._noise(m, 22.0, 0.4, 0.1, strength=0.5), "#45452f")                 # weathered dark blotches
    SH._over(m, SH._noise(m, 90.0, 0.05, 0.02, (1, 10, 1), strength=0.8), "#8a8673")     # scuffs: thin scratched lines
    SH._over(m, SH._noise(m, 70.0, 0.05, 0.02, (10, 1, 0.6), strength=0.8), "#8a8673")
    return SH._grain(SH._grain(m, 900.0, 0.12, detail=2.0), 380.0, 0.08, detail=3.0)      # thrown-in sand grit, readable at 0.5 m; stacked deeper it hit black in the shade


def _hessian(m):
    """real hessian: a coarse over-under weave (~11 mm thread pairs, faded at grazing angles: 4 and 7 mm moired) as a value layer, slubs, dirt and a darker damp patch"""
    N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    k = math.tau / 0.011
    top = D._m(N, L, "MULTIPLY", D._m(N, L, "SINE", D._m(N, L, "MULTIPLY", sp.outputs["X"], k)), D._m(N, L, "SINE", D._m(N, L, "MULTIPLY", sp.outputs["Y"], k)))
    az = N.new("ShaderNodeMath"); az.operation = "ARCTAN2"; L.new(sp.outputs["Y"], az.inputs[0]); L.new(sp.outputs["X"], az.inputs[1])
    side = D._m(N, L, "MULTIPLY", D._m(N, L, "SINE", D._m(N, L, "MULTIPLY", az.outputs[0], 69.0)), D._m(N, L, "SINE", D._m(N, L, "MULTIPLY", sp.outputs["Z"], k)))      # 69 whole threads round: no seam
    sn = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sn.inputs[0])
    bl = N.new("ShaderNodeMapRange"); bl.inputs["From Min"].default_value, bl.inputs["From Max"].default_value = 0.55, 0.8; L.new(D._m(N, L, "ABSOLUTE", sn.outputs["Z"]), bl.inputs["Value"])
    mixw = N.new("ShaderNodeMix"); L.new(bl.outputs["Result"], mixw.inputs[0]); L.new(side, mixw.inputs[2]); L.new(top, mixw.inputs[3])      # brim + crown: x/y threads; bowl wall: round + up (a slanted projection beat into wavy bands)
    wa, wb = mixw.outputs[0], 1.0
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5      # the weave fades out where the dome turns away: it moired there
    fd = N.new("ShaderNodeMapRange"); fd.inputs["From Min"].default_value, fd.inputs["From Max"].default_value = 0.35, 0.75
    fd.inputs["To Min"].default_value, fd.inputs["To Max"].default_value = 0.16, 0.0; L.new(lw.outputs["Facing"], fd.inputs["Value"])
    wv = D._m(N, L, "MULTIPLY_ADD", wa, fd.outputs["Result"], 1.0)          # x (1 +- 0.16): the under/over bumps
    hs = next(n for n in N if n.type == "HUE_SAT"); src = hs.inputs["Color"].links[0].from_socket
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(src, sc.inputs[0]); L.new(wv, sc.inputs["Scale"]); L.new(sc.outputs[0], hs.inputs["Color"])
    SH._over(m, SH._noise(m, 6.0, 0.4, 0.04, strength=0.85), "#5f5139")                  # darker damp patch
    SH._over(m, SH._noise(m, 30.0, 0.3, 0.1, strength=0.7), "#5a4a33")                   # dirt smudges
    return SH._grain(m, 160.0, 0.1, (1, 1, 4))                                             # slubs: uneven threads


def mats(wear):
    """NO PLASTIC (user 2026-12-04, "plasticky"): sand grit in the paint at the seen size, faded scuffs on the crown,
    darker + grimier toward the brim, chips to dark steel on the rolled rim only, mud low, AO in the creases."""
    w = int(wear * 100)
    grit = dict(tex="sandHD", metres=0.06, amt=0.24, grain=[("gravelHD", 0.03, 0.16)], soft=0.12, sat=0.92)      # thrown-in sand: grit visible at the seen size
    under = ("#4a4a35", 9.0, 1.0, 0.1, -0.004, 0.03)                             # darker, dirtier toward the brim
    return dict(
        paint=_dent_shade(_fold(_paint(D.mat(f"helmet_paint_{w}", PAINT, ao=0.45, **grit, dirt=(MUD, -0.006, 0.012, 0.35 + 0.3 * wear),
                    layers=[under, ("#7d7a62", 34.0, 0.42, 0.04, HC, 0.045),           # faded, scuffed crown: hard small scuffs, never a soft glow
                            ("#56553e", 9.0, 0.45, 0.08)])))),                          # blotchy faded paint
        rim=_fold(D.mat(f"helmet_rim_{w}", PAINT, **grit, layers=[under], spots=(BARE, 60.0, 0.3 + 0.35 * wear), dirt=(MUD, -0.01, 0.004, 0.5))),
        stud=D.mat(f"helmet_stud_{w}", PAINT, **grit, ao=0.4),      # rivets: a chip over a whole rivet read as a bullet hole
        liner=SH._grain(D.mat("helmet_liner", LINER, soft=0.12, sat=0.9, ao=0.4,
                    layers=[("#5c4630", 8.0, 0.4, 0.2)]), 260.0, 0.06),      # sweat-darkened oilcloth; canvasHD seams made plaid
        leather=D.mat("helmet_leather", LEATHER, tex="leatherHD", metres=0.08, amt=0.28, soft=0.15, sat=0.85,
                      layers=[("#4e3424", 11.0, 0.45, 0.15)]),
        brass=D.mat("helmet_brass", BRASS, sat=0.9, split=(0.3, 0.7), spots=("#4c4a30", 40.0, 0.35)),
        hessian=_hessian(D.mat("helmet_hessian", HESSIAN,      # sandbagHD read as pale bricks, canvasHD as plaid: the weave is procedural (_hessian)
                       soft=0.12, sat=0.9, ao=0.3, dirt=(MUD, -0.004, 0.03, 0.5),
                      layers=[("#7e6c4c", 7.0, 0.4, 0.2)])),
        stitch=D.mat("helmet_stitch", ("#46392a", "#3c3124", "#30271c"), soft=0.0, sat=0.9))


def helmet(name, loc=(0, 0, 0), rot=(0.0, 0.0, 0.0), cover=False, dent=0.0, wear=0.3, strap="hang", pivot=0.0, seed=0):
    """one Mk I helmet, origin = the middle of the brim plane (crown up). rot = (x, y, z) radians on the root (pi on x =
    upside down). dent = depth in m (0 = none) punched into the bowl's front-right (-y, +x). wear 0..1 = chips + mud. strap =
    "hang" | "in" | None. pivot = lift the origin this far up the helmet (PIVOT: hang it by its liner on a stake top).
    cover = the hessian cover on. -> [objects], root last"""
    M = mats(wear); rnd = random.Random(seed)
    dn = (-55 + rnd.uniform(-10, 10), 0.055, dent)      # front-right: its walls turn across the light, so it reads if dent else None
    shell = P.lathe(name, _shell_prof(), (0, 0, 0), M["paint"], seg=72); _shape(shell, dn)
    bead = P.lathe(name + "_rim", _bead_prof(), (0, 0, 0), M["rim"], seg=72); _shape(bead, None)
    liner = P.lathe(name + "_liner", _liner_prof(), (0, 0, 0), M["liner"], seg=48); _shape(liner, dn, k=1.08, off=GAP + T)      # 0.7 / 0.85 let a 42 mm dent push the shell through the 12 mm gap (liner showed)
    rivet = P.lathe(name + "_rivet", [(0, HC + 0.0045), (0.003, HC + 0.004), (0.0058, HC + 0.0022), (0.007, HC - 0.002), (0, HC - 0.002)], (0, 0, 0), M["stud"], seg=20)
    P.crisp([shell, bead], 60)
    parts = [shell, bead, liner, rivet]; small = [rivet]
    for sx in (-1, 1):
        small.append(P.rbox(name + "_lug", (0.004, 0.014, 0.018), (sx * XL, 0, ZL), M["stud"], bevel=0.01))
        small.append(P.cyl(name + "_lugrivet", 0.0042, 0.004, (sx * (RB * (1 - ((ZL - ZB) / (HC - ZB)) ** PW) ** (1 / PW) + 0.0004), 0, ZL), M["stud"], rot=(0, math.pi / 2, 0), seg=14))
    parts += small[1:]
    lines = P.shell([shell], LINE, thick=0.003) + P.shell([bead] + small[1::2], LINE, thick=0.0012) + P.shell([liner], LINE_L, thick=0.0015)      # rivets unlined: a ring read as a hole
    if strap:
        st, fr = _strip(name + "_strap", _strap_pts(strap), 0.016, 0.003, M["leather"])
        p, t, s, n = fr[len(fr) // 2 - 9]
        bk = P.rbox(name + "_buckle", (0.022, 0.016, 0.006), (0, 0, 0), M["brass"], bevel=0.02)
        bk.matrix_basis = Matrix.Translation(p) @ Matrix((list(t) + [0], list(s) + [0], list(n) + [0], [0, 0, 0, 1])).transposed()
        parts += [st, bk]; lines += P.shell([st], LINE_S, thick=0.0015) + P.shell([bk], "#3a2a10", thick=0.0012)
    if cover:
        cv = P.lathe(name + "_cover", _cover_prof(), (0, 0, 0), M["hessian"], seg=72); _shape(cv, dn, wrinkle=0.003, seed=seed)
        bm = bmesh.new(); rs = RR - 0.007
        for k_ in range(60):                       # STITCHED EDGE: a running stitch round the brim, 4 mm stitches
            a = k_ / 60 * math.tau; p = Vector((rs * math.cos(a), rs * math.sin(a) * OVAL, brim_z(rs) + 0.0068))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(p) @ Matrix.Rotation(a + math.pi / 2, 4, "Z") @ Matrix.Diagonal((0.0045, 0.0018, 0.0016, 1)))
        me = bpy.data.meshes.new(name + "_stitch"); bm.to_mesh(me); bm.free()
        parts += [cv, P.obj(name + "_stitch", me, M["stitch"])]; lines += P.shell([cv], LINE_H, thick=0.003)
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.15
    for o in parts + lines:
        o.parent = root; o.location.z -= pivot
    root.rotation_euler = rot; root.location = loc
    return parts + lines + [root]


def settle(objs, sink=0.002):
    """drop a built helmet straight down onto whatever is under it (ground, sandbags): ray-cast under its shell"""
    root = objs[-1]; sc = bpy.context.scene; root.location.z = 3.0
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); gap = 9.0
    own = {o.name for o in objs}
    for o in objs[:2]:
        for v in list(o.data.vertices)[::3]:
            p = o.matrix_world @ v.co; q = p.copy()
            for _ in range(20):      # step past the helmet's own parts and lines
                hit, at, _n, _i, ob, _m = sc.ray_cast(dg, q, Vector((0, 0, -1)))
                if not hit or ob.name not in own: break
                q = at - Vector((0, 0, 1e-4))
            if hit: gap = min(gap, p.z - at.z)
    root.location.z -= gap + sink
    return objs


def stake(name, at, h=1.235):
    """a round wooden stake driven in the ground, its top rounded (a helmet hangs on it by its liner)"""
    m = D.mat("helmet_stake", ("#9a8c78", "#766a58", "#4a4034"), tex="timberHD", metres=0.6, amt=0.3, along="Z", dirt=(MUD, 0.0, 0.2, 0.8))
    o = P.lathe(name, [(0, -0.1), (0.032, -0.1), (0.032, h - 0.02), (0.027, h - 0.006), (0.016, h - 0.001), (0, h)], at, m, seg=20)
    return [o] + P.shell([o], "#2b241c", thick=0.002)


VIEWS = [  # (name, camera, aim, lens)
    ("close", (0.37, -0.47, 1.36), (0.75, 0.15, 1.17), 42),             # A on the stake: brim, rim, rivet, strap + buckle
    ("inside", (-0.42, 0.18, 1.02), (-0.25, 0.7, 0.58), 40),          # B upside down on the sandbags: liner, lugs, strap
    ("cover", (0.12, 0.05, 0.86), (0.35, 0.72, 0.6), 40),             # D in its hessian cover on the sandbags
    ("in_use", (0.15, -1.95, 1.1), (0.15, 0.3, 0.55), 26),                # the bay: wall with B + D, A hung on the stake, C dropped
    ("damaged", (0.03, -1.28, 0.42), (-0.15, -0.6, 0.06), 42)]       # C: dent, chips, mud, on the ground


def demo():
    """for show.py: A hung on a stake, B upside down on the sandbags, D (cover) on the sandbags, C dented on the ground"""
    import sandbag as S; importlib.reload(S)
    out = S.wall("hwall", -1.2, 1.2, 0.5, courses=4, seed=3, torn=0, grass=False)
    out += stake("helmet_stake_A", (0.75, 0.15, 0))
    out += helmet("helmet_A", (0.75, 0.15, 1.235), (math.radians(6), math.radians(-8), math.radians(15)), strap="hang", pivot=PIVOT, seed=1)
    out += settle(helmet("helmet_B", (-0.25, 0.7, 0), (math.pi, math.radians(4), math.radians(25)), strap="in", seed=2))
    out += settle(helmet("helmet_D", (0.35, 0.72, 0), (math.radians(-3), 0, math.radians(-20)), cover=True, strap=None, seed=4))
    out += settle(helmet("helmet_C", (-0.15, -0.6, 0), (math.radians(4), math.radians(-3), math.radians(10)), dent=0.038, wear=0.8, strap=None, seed=3))
    return out

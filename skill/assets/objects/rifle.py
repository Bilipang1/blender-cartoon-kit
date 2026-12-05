"""OBJECT: RIFLE, Short Magazine Lee-Enfield Mk III (SMLE, the British WW1 service rifle, 1907-18). Batch 3 (kit).
Ref: "The Deadliest Sniper Never Used a Scope" (crops in rifle/ref/: t20 the rifle held close, t28 lying in the snow,
t68 down the barrel): a red-brown wood stock with a paler lit top, grey-dark steel with pale bands, a cream sling, a dark
line round every part. The SMLE itself is built from real knowledge.

WHAT A REAL SMLE Mk III IS (the feature list this file builds), local frame: muzzle +x, top +z, bolt side (right) -y,
origin = the bore line straight above the trigger:
  - TRUE SIZE: 1.13 m overall (44.5 in), barrel 0.64 m, length of pull (butt plate to trigger) 0.335 m, 4.0 kg.
  - PARTS (told apart, each its own line):
      1 BUTT: walnut, semi-pistol grip at the wrist, belly dropping to the toe (0.13 m deep at the plate), 41 mm wide;
        a BRASS BUTT PLATE; the round BRASS MARKING DISC (33 mm) on its right side; a SLING SWIVEL under the belly
      2 FOREND: walnut, full length to the NOSE CAP (the SMLE's look: no bare barrel in front of the sight), the
        MAGAZINE through it; the HANDGUARD on top from the sight to the nose cap, a MIDDLE BAND with the front swivel
      3 BODY (receiver): blued steel, the butt socket behind it, the bolt-way, the CHARGER BRIDGE over the bolt, the
        receiver ring, the barrel's knox form in front
      4 BOLT: bright (in-the-white) steel, the handle turned DOWN on the right with its ROUND KNOB beside the wrist
      5 COCKING PIECE: the knurled knob at the back of the bolt over the wrist, the safety lever on the left
      6 REAR LADDER SIGHT: bed on the barrel just ahead of the body, two side wings, the ladder leaf folded down with
        its slide
      7 NOSE CAP: the stubby steel cap at the muzzle, the two EARS guarding the front sight blade, the BAYONET BOSS
        under it, the muzzle just showing
      8 MAGAZINE: 10-round steel box under the body, 57 mm out of the stock, a floor plate
      9 TRIGGER GUARD: ONE swept steel strip with one line (look 2d), a fat TRIGGER blade that reads big up close
     10 SLING: Mills pattern 1908 khaki webbing, 32 mm, ONE swept strip, brass tips at both ends
     11 (bayonet=True) 1907 PATTERN BAYONET, a separate part: 0.43 m bright single-edged blade with a fuller, wooden
        grips with two bolts, the crossguard's MUZZLE RING round the muzzle, the pommel on the boss
  - SURFACES + TONES (3 drawn tones by N.L toward the sun each, drawn.mat; bare steel per RESOURCE_PACK = drawn tones,
    never toon_metal: one brightness from every camera): oiled walnut warm brown (timberHD grain as raw paint, darker
    grain), blued steel blue-black, bright steel (bolt, blade) pale grey, brass, khaki webbing (canvasHD weave)
  - WEAR + DIRT and why: the wood DARKER + oily where hands go (the wrist, the left hand's place on the forend, the
    cheek on the comb) and on the knocked corners (toe, heel) = a "wear" attribute on the mesh; NO PLASTIC (2026-12-04):
    near-black blued steel with fine pitting (rustHD), grime in seams + round fittings (AO), thin broken bare-steel
    lines only on raised edges; tarnished brass; dirt patches on the sling
  - LINE: a dark shell of each part's own colour: wood #2a170d 1.8 mm, steel #121418 1.2 mm, brass #3d290c, webbing
    #352e1a (the refs draw the rifle's line as heavy as a hand's)
DRAWN LOOK: drawn.mat (3 tones + texture as raw paint, own colours), parts.shell line."""
import importlib, math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)
from cl_lib import hx4

WOOD = ("#664a3a", "#4f3a2d", "#32251d")      # NO PLASTIC 2026-12-04: oiled walnut, browner (#7a4c36 read red-orange in sun); was #8c523a      # v3 #a2644a -> #a05b39 matched the trench earth (no separation): darker. measured lit: v1 #9a5c36 -> #a05003 (s 0.98 orange), v2 #a46c54 sat 0.9 -> #a16e57 (s 0.46 pink)
WORN = "#3e2619"                                   # NO PLASTIC: where hands hold it the walnut goes darker + oily (was a paler screen)
BLUED = ("#43474b", "#383b3f", "#2e3135")       # near-black blued steel = the Vickers' look: the thin rifle shows almost only its lit tone, so its tones sit half a step under the Vickers' hexes (measured 2026-12-04: steel mean luma 64 -> ~60 = the Vickers' 59.6)
BRIGHT = ("#7f8386", "#63676b", "#43474b")      # in-the-white bolt: dull worked steel, not chrome
BRASS = ("#62573a", "#4c432b", "#302a1b")        # tarnished dark (#9a8048 read pale tan)
WEB = ("#908360", "#72664a", "#4e4532")
BARE, GRIME = "#9aa1a8", "#14110d"
PIT = [("rustHD", 0.022, 0.15), ("rustHD", 0.11, 0.08), ("plasterHD", 1.7, 0.10)]      # pitting + scratches at the seen size, a slow mottle; amt > 0 here: at the rifle's close lens the -0.15 rust blobs read as PALE dots
LINE_W, LINE_S, LINE_B, LINE_G = "#2a170d", "#121418", "#3d290c", "#352e1a"

# stock stations (x, z top, z bottom, half width): butt plate -> socket; forend socket -> nose cap
BUTT = [(-0.332, -0.034, -0.166, 0.0205), (-0.30, -0.032, -0.155, 0.0205), (-0.24, -0.029, -0.133, 0.020),
        (-0.18, -0.026, -0.110, 0.019), (-0.13, -0.022, -0.093, 0.017), (-0.10, -0.019, -0.088, 0.0155),
        (-0.075, -0.016, -0.094, 0.0155), (-0.055, -0.012, -0.085, 0.016), (-0.042, -0.008, -0.067, 0.0165),
        (-0.030, -0.005, -0.056, 0.0165)]
FORE = [(-0.012, 0.000, -0.044, 0.021), (0.03, 0.002, -0.046, 0.0215), (0.17, 0.002, -0.048, 0.0215),
        (0.24, 0.006, -0.044, 0.021), (0.30, 0.007, -0.038, 0.019), (0.45, 0.008, -0.031, 0.0175),
        (0.60, 0.008, -0.026, 0.016), (0.702, 0.007, -0.022, 0.0145)]
GUARD = [(0.33, 0.019, -0.001, 0.0135), (0.50, 0.0185, -0.001, 0.013), (0.702, 0.017, -0.001, 0.012)]


def _at(st, x, k):
    """station value k (1 z top, 2 z bottom, 3 half width) at x, linear between stations"""
    for a, b in zip(st, st[1:]):
        if a[0] <= x <= b[0]: t = (x - a[0]) / (b[0] - a[0]); return a[k] + (b[k] - a[k]) * t
    return st[0][k] if x < st[0][0] else st[-1][k]


def _sp(v, p): return math.copysign(abs(v) ** p, v)


def _loft(name, st, m, n=20, sq=2.4, wear=None):
    """a stock-like body along x through rounded-square sections (x, z top, z bottom, half width), capped; wear(x, y, z)
    -> 0..1 stored as the 'wear' point attribute"""
    bm = bmesh.new(); rings = []
    for x, zt, zb, hw in st:
        zc, hz = (zt + zb) / 2, (zt - zb) / 2
        rings.append([bm.verts.new((x, hw * _sp(math.cos(a), 2 / sq), zc + hz * _sp(math.sin(a), 2 / sq)))
                      for a in (math.tau * i / n for i in range(n))])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.set_sharp_from_angle(angle=math.radians(50))
    if wear:
        me.attributes.new("wear", "FLOAT", "POINT").data.foreach_set("value", [min(1.0, max(0.0, wear(*v.co))) for v in me.vertices])
    return P.obj(name, me, m)


def _ball(name, r, loc, m):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = P.obj(name, me, m); o.location = loc; return o


def _ring(name, c, r, minor, axis, m, seg=14):
    """a closed wire ring (swivel, muzzle ring) round axis 'x' / 'y' through c"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(seg - 1); sp.use_cyclic_u = True
    for i, p in enumerate(sp.points):
        a = math.tau * i / seg; u, v = r * math.cos(a), r * math.sin(a)
        p.co = ((c[0], c[1] + u, c[2] + v, 1) if axis == "x" else (c[0] + u, c[1], c[2] + v, 1))
    cu.bevel_depth = minor; cu.bevel_resolution = 2
    return P.obj(name, cu, m)


def _strip(name, pts, w, t, m):
    """ONE swept flat strip (webbing): width along local y, thickness across, through pts"""
    bm = bmesh.new(); secs = []
    for i, p in enumerate(pts):
        p = Vector(p); tg = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        nrm = tg.cross(Vector((0, 1, 0))).normalized(); wy = Vector((0, w / 2, 0)); tn = nrm * (t / 2)
        secs.append([bm.verts.new(p + a + b) for a, b in ((wy, tn), (-wy, tn), (-wy, -tn), (wy, -tn))])
    for s0, s1 in zip(secs, secs[1:]):
        for i in range(4): bm.faces.new((s0[i], s0[(i + 1) % 4], s1[(i + 1) % 4], s1[i]))
    bm.faces.new(secs[0][::-1]); bm.faces.new(secs[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return P.obj(name, me, m)


def _wear_mat(name, tones, worn, **kw):
    """drawn.mat + the hand wear: the 'wear' attribute (patchy) screens a paler colour over the tones"""
    m = D.mat(name, tones, **kw)
    if m.get("wear_on"): return m
    N, L = m.node_tree.nodes, m.node_tree.links; hs = next(n for n in N if n.type == "HUE_SAT"); src = hs.inputs["Color"].links[0].from_socket
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "wear"; tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; nz.inputs["Detail"].default_value = 3.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    pr = N.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 0.38; pr.inputs["From Max"].default_value = 0.6; L.new(nz.outputs["Fac"], pr.inputs["Value"])
    f = N.new("ShaderNodeMath"); f.operation = "MULTIPLY"; L.new(at.outputs["Fac"], f.inputs[0]); L.new(pr.outputs["Result"], f.inputs[1])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MIX"; L.new(f.outputs[0], mx.inputs[0])
    L.new(src, mx.inputs[6]); mx.inputs[7].default_value = hx4(worn); L.new(mx.outputs[2], hs.inputs["Color"])
    m["wear_on"] = 1; return m


def _mats():
    return dict(
        wood=_wear_mat("rifle_wood", WOOD, WORN, tex="timberHD", metres=0.12, amt=0.45, along="X", spots=[("#3a2418", 12.0, 0.3)], ao=0.6, ao_col=GRIME, ao_dist=0.03, sat=0.72),
        blued=D.mat("rifle_blued", BLUED, soft=0.14, grain=PIT, edges=(BARE, 0.04, 0.45), edge=(BARE, 0.1, 0.5), ao=0.8, ao_col=GRIME, ao_dist=0.02, sat=0.8),
        bright=D.mat("rifle_bright", BRIGHT, soft=0.16, grain=PIT, spots=[("#3e3a30", 20.0, 0.25)], edge=("#b4b8ba", 0.1, 0.6), ao=0.7, ao_col=GRIME, ao_dist=0.02, sat=0.9),
        brass=D.mat("rifle_brass", BRASS, soft=0.2, grain=[("rustHD", 0.04, -0.2)], spots=[("#3c3622", 320.0, 0.35), ("#4a4128", 140.0, 0.3)], edge=("#827047", 0.1, 0.35), ao=0.6, ao_col=GRIME, ao_dist=0.02, sat=0.75),
        web=D.mat("rifle_web", WEB, tex="plasterHD", metres=0.12, amt=0.3, spots=[("#5e5136", 6.0, 0.3), ("#3e3322", 18.0, 0.15)], soft=0.16, sat=1.0),
        blade=_wear_mat("rifle_blade", ("#6c7073", "#55595c", "#3a3d40"), "#2c2820", grain=PIT, spots=[("#3e3a30", 40.0, 0.2)], edge=("#a4a8aa", 0.08, 0.5), ao=0.6, ao_col=GRIME, ao_dist=0.02, sat=0.8),      # grime near the hilt = the wear attribute
        hole=D.mat("rifle_hole", ("#1d1f22", "#1a1c1f", "#151719"), soft=0.0, sat=1.0))


def _butt_wear(x, y, z):
    grip = math.exp(-((x + 0.07) / 0.035) ** 2)                                          # the right hand round the wrist
    cheek = math.exp(-((x + 0.2) / 0.05) ** 2) * (1.0 if z > _at(BUTT, x, 1) - 0.012 else 0.0) * 0.8
    ends = 0.7 if x < -0.31 and (z < _at(BUTT, x, 2) + 0.015 or z > _at(BUTT, x, 1) - 0.01) else 0.0     # toe + heel knocked
    return grip + cheek + ends


def _fore_wear(x, y, z):
    return math.exp(-((x - 0.3) / 0.08) ** 2) * (1.0 if z < 0.0 else 0.4) + (0.5 if x > 0.66 else 0.0)  # the left hand under the forend


def bayonet(name, M):
    """the 1907 pattern bayonet as fixed: pommel on the boss, muzzle ring round the muzzle, blade under the barrel.
    -> (parts, lines)"""
    hilt = P.rbox(name + "_pommel", (0.03, 0.017, 0.026), (0.687, 0, -0.04), M["blued"], 0.01)
    grips = [P.rbox(name + "_grip", (0.085, 0.004, 0.024), (0.745, s * 0.0095, -0.04), M["wood"], 0.012) for s in (-1, 1)]
    tang = P.rbox(name + "_tang", (0.1, 0.015, 0.026), (0.75, 0, -0.04), M["blued"], 0.006)
    bolts = [P.cyl(name + "_bolt", 0.0035, 0.025, (x, 0, -0.04), M["bright"], rot=(math.pi / 2, 0, 0), seg=10) for x in (0.725, 0.77)]
    cross = P.rbox(name + "_cross", (0.009, 0.014, 0.056), (0.8, 0, -0.035), M["blued"], 0.01)
    ring = _ring(name + "_mring", (0.8, 0, 0.0), 0.0105, 0.003, "x", M["blued"])
    st = [(0.804, -0.027, -0.052, 0.0032), (0.95, -0.027, -0.051, 0.003), (1.15, -0.028, -0.049, 0.0026),
          (1.205, -0.029, -0.044, 0.002), (1.232, -0.031, -0.036, 0.001)]                    # the clip point rises to the back edge
    blade = _loft(name + "_blade", st, M["blade"], n=12, sq=1.4, wear=lambda x, y, z: max(0.0, 1.0 - (x - 0.804) / 0.14))
    fuller = [P.rbox(name + "_fuller", (0.3, 0.0007, 0.005), (0.97, s * 0.0029, -0.035), M["hole"], 0.0) for s in (-1, 1)]
    parts = [hilt, tang, cross, blade] + grips + bolts
    lines = P.shell([hilt, tang, cross, blade, ring] + bolts, LINE_S, thick=0.0012) + P.shell(grips, LINE_W, thick=0.0012)
    return parts + [ring] + fuller, lines


def rifle(name="rifle", matrix=None, bayonet_on=False, sag=0.012, bayonet=None):
    """one SMLE Mk III, origin = the bore above the trigger, muzzle +x, bolt side -y. matrix = its placement (4x4);
    bayonet_on fixes the 1907 bayonet (bayonet= is the same switch, for the brief's name). sag = how far the sling
    droops below the stock (local -z). -> [root, parts...]"""
    if bayonet is not None: bayonet_on = bayonet
    M = _mats(); wood, steel, bright, brass = [], [], [], []
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.2
    # wood
    wood.append(_loft(name + "_butt", BUTT, M["wood"], wear=_butt_wear))
    wood.append(_loft(name + "_forend", FORE, M["wood"], wear=_fore_wear))
    wood.append(_loft(name + "_handguard", GUARD, M["wood"], sq=2.0, wear=lambda x, y, z: 0.35 * math.exp(-((x - 0.42) / 0.07) ** 2)))
    # brass: butt plate, marking disc
    e = BUTT[0]; brass.append(_loft(name + "_buttplate", [(-0.3365, e[1] + 0.001, e[2] - 0.002, e[3] + 0.0012), (-0.331, e[1] + 0.001, e[2] - 0.002, e[3] + 0.0012)], M["brass"]))
    hw = _at(BUTT, -0.2, 3); brass.append(P.cyl(name + "_disc", 0.0165, 0.003, (-0.2, -hw - 0.0006, -0.072), M["brass"], rot=(math.pi / 2, 0, 0), seg=28))
    # blued steel: socket, body, bridge, ring, knox form, barrel, sight, bands, nose cap, magazine, guard
    steel.append(_loft(name + "_socket", [(-0.037, 0.001, -0.061, 0.0185), (-0.012, 0.001, -0.06, 0.0185)], M["blued"]))
    steel.append(_loft(name + "_body", [(-0.014, 0.006, -0.018, 0.0168), (0.172, 0.006, -0.018, 0.0168)], M["blued"]))
    steel.append(_loft(name + "_bridge", [(0.056, 0.025, -0.008, 0.0172), (0.08, 0.025, -0.008, 0.0172)], M["blued"]))
    steel.append(_loft(name + "_ring", [(0.17, 0.02, -0.015, 0.0165), (0.235, 0.019, -0.014, 0.016)], M["blued"], sq=2.0))
    steel.append(P.cyl(name + "_knox", 0.0128, 0.022, (0.245, 0, 0.002), M["blued"], rot=(0, math.pi / 2, 0)))
    steel.append(P.cyl(name + "_barrel", 0.0092, 0.56, (0.52, 0, 0.0), M["blued"], rot=(0, math.pi / 2, 0)))
    steel.append(P.rbox(name + "_sightbed", (0.065, 0.024, 0.012), (0.292, 0, 0.012), M["blued"], 0.01))
    steel += [P.rbox(name + "_wing", (0.04, 0.003, 0.017), (0.29, s * 0.0125, 0.017), M["blued"], 0.01) for s in (-1, 1)]
    steel.append(P.rbox(name + "_ladder", (0.062, 0.015, 0.003), (0.296, 0, 0.0195), M["blued"], 0.004, rot=(0, math.radians(3), 0)))
    steel.append(P.rbox(name + "_slide", (0.012, 0.02, 0.007), (0.31, 0, 0.0205), M["blued"], 0.008))
    steel.append(P.rbox(name + "_notch", (0.005, 0.017, 0.008), (0.266, 0, 0.0235), M["blued"], 0.006))
    steel.append(_loft(name + "_band", [(0.47, 0.0205, _at(FORE, 0.47, 2) - 0.0018, _at(FORE, 0.47, 3) + 0.0018),
                                         (0.486, 0.0205, _at(FORE, 0.486, 2) - 0.0018, _at(FORE, 0.486, 3) + 0.0018)], M["blued"], sq=2.6))
    steel.append(_loft(name + "_nosecap", [(0.70, 0.02, -0.0245, 0.016), (0.76, 0.017, -0.023, 0.0148),
                                            (0.786, 0.013, -0.015, 0.0125), (0.794, 0.011, -0.011, 0.011)], M["blued"], sq=2.6))
    steel += [P.rbox(name + "_ear", (0.024, 0.0035, 0.024), (0.778, s * 0.0088, 0.026), M["blued"], 0.01) for s in (-1, 1)]
    steel.append(P.rbox(name + "_foresight", (0.004, 0.0022, 0.014), (0.781, 0, 0.024), M["blued"], 0.004))
    steel.append(P.rbox(name + "_boss", (0.032, 0.011, 0.012), (0.687, 0, -0.03), M["blued"], 0.01))
    steel.append(P.cyl(name + "_muzzle", 0.0078, 0.008, (0.797, 0, 0.0), M["blued"], rot=(0, math.pi / 2, 0)))
    bore = P.cyl(name + "_bore", 0.0035, 0.002, (0.8013, 0, 0.0), M["hole"], rot=(0, math.pi / 2, 0), seg=12)
    mag = P.rbox(name + "_mag", (0.08, 0.028, 0.064), (0.098, 0, -0.07), M["blued"], 0.02, rot=(0, math.radians(-4), 0))
    floor = P.rbox(name + "_magfloor", (0.086, 0.031, 0.006), (0.1, 0, -0.101), M["blued"], 0.02, rot=(0, math.radians(-4), 0))
    plate = P.rbox(name + "_guardplate", (0.18, 0.024, 0.004), (0.08, 0, -0.0485), M["blued"], 0.01)
    steel += [mag, floor, plate]
    tguard = P.tube(name + "_tguard", [(0.042, 0, -0.049), (0.03, 0, -0.074), (0.0, 0, -0.084), (-0.03, 0, -0.081), (-0.052, 0, -0.07)], 0.0034, M["blued"])
    trig = P.tube(name + "_trigger", [(0.006, 0, -0.044), (0.004, 0, -0.06), (-0.004, 0, -0.072)], 0.0045, M["blued"])
    screws = [P.cyl(name + "_screw", 0.0042, 0.003, (x, -_at(FORE, x, 3) - 0.0006, z), M["blued"], rot=(math.pi / 2, 0, 0), seg=12) for x, z in ((0.02, -0.024), (0.205, -0.03), (0.62, -0.012))]
    # bright steel: bolt, handle, knob, cocking piece
    bright.append(P.cyl(name + "_bolt", 0.0105, 0.182, (0.08, 0, 0.0085), M["bright"], rot=(0, math.pi / 2, 0)))
    handle = P.tube(name + "_handle", [(0.014, -0.006, 0.009), (0.012, -0.03, 0.004), (0.006, -0.043, -0.012)], 0.0048, M["bright"])
    bright.append(_ball(name + "_knob", 0.0105, (0.003, -0.046, -0.02), M["bright"]))
    bright.append(P.rbox(name + "_cocking", (0.03, 0.013, 0.017), (-0.022, 0, 0.011), M["bright"], 0.01))
    bright.append(P.cyl(name + "_cockknob", 0.0085, 0.009, (-0.04, 0, 0.012), M["bright"], rot=(0, math.pi / 2, 0)))
    steel.append(P.rbox(name + "_safety", (0.02, 0.003, 0.006), (-0.012, 0.0185, 0.004), M["blued"], 0.006))
    # sling: swivels + ONE webbing strip, brass tips
    zf = _at(FORE, 0.478, 2) - 0.0018; fsw = _ring(name + "_fswivel", (0.478, 0, zf - 0.009), 0.009, 0.0018, "y", M["blued"])
    zb = _at(BUTT, -0.2, 2); bpl = P.rbox(name + "_bswplate", (0.045, 0.013, 0.004), (-0.2, 0, zb - 0.0005), M["blued"], 0.01)
    bsw = _ring(name + "_bswivel", (-0.2, 0, zb - 0.011), 0.009, 0.0018, "y", M["blued"])
    a, b = Vector((0.478, 0, zf - 0.019)), Vector((-0.2, 0, zb - 0.021)); pts = []
    for i in range(25):
        t = i / 24; p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t); pts.append(p)
    sling = _strip(name + "_sling", pts, 0.032, 0.003, M["web"])
    tips = [P.rbox(name + "_tip", (0.03, 0.034, 0.005), (p.x, 0, p.z), M["brass"], 0.01) for p in (pts[1], pts[-2])]
    steel += [fsw, bsw, bpl, tguard, trig, handle]
    lines = (P.shell(wood, LINE_W, thick=0.0018) + P.shell(steel + screws, LINE_S, thick=0.0012) + P.shell(bright, "#23272a", thick=0.0012)
             + P.shell(brass + tips, LINE_B, thick=0.0012) + P.shell([sling], LINE_G, thick=0.0012))
    allp = wood + steel + bright + brass + screws + tips + [sling, bore] + lines
    if bayonet_on:
        bp, bl = globals()["bayonet"](name + "_bay", M); allp += bp + bl
    for o in allp: o.parent = root
    if matrix is not None: root.matrix_world = matrix
    return [root] + allp


VIEWS = [  # (name, camera, aim, lens): demo() fills these from where the rifles end up
    ("close", (0.6, 0.45, -0.66), (0.8, 0.98, -0.73), 35)]

OWN_GROUND = True


def _place(x, yb, lean, step_z):
    """leaning: butt on the fire step at (x, yb), muzzle up toward the front wall (+y), left side (+y) to the wall,
    bolt side to the trench; the butt plate's lowest corner on the step"""
    u = Vector((0, math.sin(lean), math.cos(lean))); ly = Vector((0, math.cos(lean), -math.sin(lean))); lz = u.cross(ly)
    R = Matrix((u, ly, lz)).transposed().to_4x4()
    low = min((R @ Vector((-0.336, s * 0.021, z))).z for s in (-1, 1) for z in (-0.034, -0.166))
    return Matrix.Translation((x, yb, step_z - low - 0.003)) @ R


def demo():
    """for show.py: the trench bay (trench.demo: ground + sandbags on the parapet). Rifle A leans on the fire step against
    the front wall, bayonet fixed; rifle B lies on its left side on top of the sandbag wall, bolt up."""
    T = importlib.import_module("trench"); importlib.reload(T)
    out = T.demo(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    # A: walk the butt toward the wall until some point of the rifle's wall side (bayonet tip included) touches the ground
    lean, xa = math.radians(21), 0.75
    yb = 0.6
    while yb < 0.98:
        Mx = _place(xa, yb + 0.005, lean, T.STEP_D)
        pen = max(T.height(p.x, p.y, -4.0, 4.0, (1.6, 0.95)) - p.z for p in
                  (Mx @ Vector((d, 0.02, zz)) for d in [i * 0.02 for i in range(-16, 62)] for zz in (0.0, -0.03)))
        if pen > -0.002: break
        yb += 0.005
    MA = _place(xa, yb, lean, T.STEP_D); out += rifle("rifle_A", MA, bayonet_on=True)
    # B: on top of the bags, along x, left side down; rests on the highest bag points under it
    xb, yB = -0.62, 1.55; hits = []
    for i in range(24):
        x = xb - 0.33 + i * 0.048
        for dy in (-0.015, 0.015):
            ok, hp, *_ = bpy.context.scene.ray_cast(dg, Vector((x, yB + dy, 2.0)), Vector((0, 0, -1)))
            if ok: hits.append(hp.z)
    zb = max(hits) + 0.0205
    RB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).transposed().to_4x4()       # local x -> +x, y -> -z (left side down), z -> +y
    RB = Matrix.Rotation(math.radians(-8), 4, "Z") @ RB
    out += rifle("rifle_B", Matrix.Translation((xb, yB, zb)) @ RB, sag=0.006)
    bpy.context.view_layer.update()

    def at(Mx, p): return tuple(Mx @ Vector(p))
    def cam(Mx, p, d, dist): a = Mx @ Vector(p); return tuple(a + (Mx.to_3x3() @ Vector(d)).normalized() * dist)
    VIEWS[:] = [
        ("close", cam(MA, (0.03, 0, -0.03), (0.25, -1, 0.3), 0.5), at(MA, (0.03, 0, -0.03)), 35),        # bolt, knob, trigger, magazine
        ("worn", cam(MA, (-0.17, 0, -0.07), (0.1, -1, 0.15), 0.42), at(MA, (-0.17, 0, -0.07)), 35),     # the wrist wear, brass disc, sling
        ("muzzle", cam(MA, (0.74, 0, -0.02), (-0.2, -1, 0.35), 0.42), at(MA, (0.74, 0, -0.02)), 35),    # nose cap, ears, boss, bayonet hilt + ring
        ("in_use", (0.2, -0.2, -1.0), (0.75, 0.95, -0.45), 22),                                       # the bay: A on the step, B on the bags
        ("on_bags", (-0.4, 0.95, 0.85), (xb + 0.05, yB, zb), 30)]                                       # B from the fire step
    return out

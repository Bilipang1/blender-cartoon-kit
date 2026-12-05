"""OBJECT: HURRICANE LANTERN (WW1 tubular "cold blast" storm lantern, Dietz / Feuerhand type). Refs: Mine 28.5 (a
hurricane lantern on the mine floor: dark base, clear globe with a pale line, small flame, a warm-lit disc at the globe
foot, two side tubes, a cap, a wire bail; crop ref/mine_28.5_zoom.png), Grave Bell 20.0 (porch lanterns, warm glow
past their edges), Burglar 36.2 (a camp lantern on a side table). BREAKDOWN 6: glass = see-through, a pale line, what
is in it one flat colour (a flame); a far hanging lamp = a plain shape, a 2-4 px line, a glow.

WHAT A REAL WW1 HURRICANE LANTERN IS (the feature list this file builds):
  - TRUE SIZE: 0.30 m to the top of the bail ring with the bail up (body 0.24 m), font 0.15 m across. ~1 kg.
    Hung from a nail in a dugout post by its bail ring, or set on a crate / the fire step with the bail laid down.
  - PARTS (10 told-apart parts):
      1 the FONT: a round squat tin tank (the paraffin), a rolled foot ring under it
      2 the FILLER CAP: a small screw cap on the font's shoulder
      3 the BURNER COLLAR + GLOBE SEAT: a ring on the font that the globe stands in
      4 the WICK-RAISE KNOB: a knurled disc on a short shaft out of the collar (front)
      5 the BURNER inside the globe: a domed deflector with the flat wick in its slot
      6 the GLASS GLOBE: one pear-shaped clear skin (drawn glass: faint tint, grey-blue line, one white stroke)
      7 the WIRE GUARD: four bowed upright wires over the globe + one ring round its belly
      8 the two SIDE TUBES: the hot-air tubes from the font's sides up into the top
      9 the TOP: a domed air chamber, a chimney with vent slots, a little rain hat over it
     10 the BAIL: one wire arch on pivots on the tubes, a ring at its top for the nail
  - SURFACES: font, tubes, top, collar = PAINTED steel (RESOURCE_PACK: drawn tones by N.L, metallic 0, no shine), a
    dull army green-grey; the paint chipped to bare tinplate in spots; guard + bail = bare dark wire; vents = dark
    slots. Soot: a brown-black smudge inside the top of the globe (the flame smokes the glass there first).
  - TONES (2-3): paint lit #7f8a6c / mid #5f6a51 / shade #3c4434; chips = tinplate #a7aba3; rust #74401f low on the
    font (it stands in the wet); wire #4a4d47.
  - LIT: a small flame (yellow core, orange edge, ~3 cm) inside the globe and a soft warm glow round it, both drawn
    (emission, emission_sampling NONE: never one of the room's lamps); the burner top takes a warm tint. A REAL
    light is a separate small point lamp (lamp=True, "<name>_lamp") the film can switch on.
  - LINE: a very dark green-grey shell (#22261d, 1.5 mm on the body, 0.8 mm on wires); the glass draws its own line.
DRAWN LOOK: drawn.mat on every metal part; parts.glass on the globe; parts.shell line."""
import importlib, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
import bpy
from mathutils import Matrix
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
import parts as P
import drawn as D; importlib.reload(D)
from cl_lib import hx, hx4

PAINT = ("#6b7258", "#525944", "#353a2c")      # NO PLASTIC 2026-12-04: faded dull green (v1 #7f8a6c read clean)
TIN, RUST = "#8c8e86", "#5e3a22"
WIRE = ("#5d615a", "#4a4d47", "#2e302c")
LINE = "#22261d"
ZP, BAIL_TOP, RING_R, WIRE_R = 0.15, 0.145, 0.009, 0.0016      # bail pivot height, bail arch height above it, top ring


def _globe_r(z):
    """the globe's radius at height z (pear: widest at 0.115)"""
    pr = [(0.063, 0.036), (0.075, 0.045), (0.095, 0.053), (0.115, 0.056), (0.135, 0.054), (0.155, 0.046), (0.17, 0.036), (0.178, 0.030)]
    for (z0, r0), (z1, r1) in zip(pr, pr[1:]):
        if z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return pr[-1][1]


def mats(lit):
    """NO PLASTIC (user 2026-12-04): faint grit + pitting in the paint, blotchy faded paint, grime in the seams (AO),
    small hard chips to bare tin, soot on the top parts, rust low."""
    pt = dict(soft=0.14, sat=0.9, grain=[("sandHD", 0.02, 0.14), ("rustHD", 0.05, 0.08)], ao=0.5, ao_col="#1e1a14", ao_dist=0.02)
    fade = ("#5e644d", 8.0, 0.45, 0.08)
    m = dict(
        paint=D.mat("lantern_paint", PAINT, **pt, layers=[fade], spots=(TIN, 30.0, 0.2), dirt=(RUST, 0.0, 0.03, 0.7)),
        paint_hi=D.mat("lantern_paint_hi", PAINT, **pt, spots=(TIN, 30.0, 0.2),
                       layers=[fade, ("#3b3c31", 6.0, 0.55, 0.12, 0.03, 0.0)]),      # own origin mid-part (the font's low rust would cover it); soot up top
        wire=D.mat("lantern_wire", WIRE, soft=0.1, sat=1.0),
        vent=D.mat("lantern_vent", ("#1d1f1a", "#171914", "#101210"), soft=0.0, sat=1.0),
        burner=D.mat("lantern_burner_lit", ("#f2c46a", "#d9a24c", "#a8732f"), soft=0.1, sat=1.0) if lit else
        D.mat("lantern_burner", ("#8e8a7c", "#6d6a5f", "#45433c"), soft=0.1, sat=1.0),
        wick=D.mat("lantern_wick", ("#3a2f26", "#2c241d", "#1c1713"), soft=0.0, sat=1.0))
    m["glass"] = bpy.data.materials.get("lantern_glass_lit" if lit else "lantern_glass") or P.glass(
        "lantern_glass_lit" if lit else "lantern_glass", tint="#fff1d6" if lit else "#e6f0f4", to_light=D.TO_LIGHT, edge=0.3, reach=(0.48, 0.66), tight=0.997)      # lint:ok  a short stroke: 0.25-0.8 read as a long pale bar
    m["glass"].surface_render_method = "BLENDED"      # dithered glass showed the ground behind it as grain
    return m


def _soft(name, colour, strength, power, alpha=1.0, noise=False):
    """a drawn see-through smudge/glow: colour shown most where the surface faces the lens (power sharpens it), clear at
    the edge. noise = patchy (soot)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links
    m.surface_render_method = "DITHERED" if noise else "BLENDED"      # a dithered soft glow read as sand grain; soot = hard patches (0/1), blended soot vanished behind the blended glass
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L.new(lw.outputs["Facing"], inv.inputs[1])
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; L.new(inv.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = power
    k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(pw.outputs[0], k.inputs[0]); k.inputs[1].default_value = alpha
    fac = k.outputs[0]
    if noise:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 14.0; nz.inputs["Detail"].default_value = 1.0
        tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.7; L.new(nz.outputs["Fac"], mr.inputs["Value"])
        sz = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sz.inputs[0])
        up = N.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = 0.135; up.inputs["From Max"].default_value = 0.172; L.new(sz.outputs["Z"], up.inputs["Value"])
        a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY"; L.new(mr.outputs["Result"], a.inputs[0]); L.new(up.outputs["Result"], a.inputs[1])
        b = N.new("ShaderNodeMath"); b.operation = "MULTIPLY"; L.new(a.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.0
        gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; L.new(b.outputs[0], gt.inputs[0]); gt.inputs[1].default_value = 0.4
        g2 = N.new("ShaderNodeMath"); g2.operation = "MULTIPLY"; L.new(gt.outputs[0], g2.inputs[0]); g2.inputs[1].default_value = alpha; fac = g2.outputs[0]
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = hx4(colour); e.inputs["Strength"].default_value = strength
    t = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); mx.name = "FLOOR"
    L.new(fac, mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _flame_mat():
    """yellow core, orange edge: two flat tones by facing (a hard border), pre-compensated for AgX MHC"""
    m = bpy.data.materials.get("lantern_flame")
    if m: return m
    m = bpy.data.materials.new("lantern_flame"); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"; er = ramp.color_ramp.elements
    er[0].position, er[0].color = 0.0, hx4("#ffd24a"); er[1].position, er[1].color = 0.5, hx4("#ff8414")
    L.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    e = N.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = 2.4; L.new(ramp.outputs["Color"], e.inputs["Color"]); L.new(e.outputs[0], out.inputs["Surface"])
    return m


def _swing(p, th):
    """turn a point about the bail's pivot axis (x) by th (rad, toward -y)"""
    y, z = p[1], p[2] - ZP
    return (p[0], y * math.cos(th) - z * math.sin(th), ZP + y * math.sin(th) + z * math.cos(th))


def ring_top():
    """height of the inside top of the bail ring (bail up) above the foot: what rests on the nail"""
    return ZP + BAIL_TOP + 2 * RING_R - WIRE_R


def lantern(name, loc=(0, 0, 0), yaw=0.0, lit=False, bail=0.0, lamp=False):
    """one lantern, origin = the middle of its foot. yaw turns it. lit = flame + glow. bail = the bail's angle from
    upright (rad, toward -y; ~2.4 = dropped against the font). lamp = also a small real point lamp at the flame ("<name>_lamp").
    -> [parts..., lines..., root]"""
    M = mats(lit); parts, thin = [], []
    font = P.lathe(name + "_font", [(0, 0.002), (0.062, 0.002), (0.066, 0.0), (0.07, 0.004), (0.074, 0.012), (0.076, 0.024),
                                    (0.074, 0.034), (0.066, 0.042), (0.05, 0.047), (0.036, 0.049), (0, 0.049)], (0, 0, 0), M["paint"], seg=48)
    collar = P.lathe(name + "_collar", [(0, 0.048), (0.037, 0.048), (0.037, 0.056), (0.045, 0.057), (0.045, 0.064),
                                        (0.037, 0.064), (0, 0.064)], (0, 0, 0), M["paint"], seg=48)
    cap = P.cyl(name + "_filler", 0.011, 0.009, (0.034, 0.042, 0.048), M["paint_hi"], seg=16)
    shaft = P.cyl(name + "_shaft", 0.0028, 0.02, (0, -0.045, 0.053), M["wire"], rot=(math.pi / 2, 0, 0), seg=10)
    knob = P.cyl(name + "_knob", 0.009, 0.005, (0, -0.056, 0.053), M["wire"], rot=(math.pi / 2, 0, 0), seg=12)      # 12 sides = the knurl
    burner = P.lathe(name + "_burner", [(0, 0.064), (0.024, 0.064), (0.02, 0.072), (0.011, 0.079), (0, 0.08)], (0, 0, 0), M["burner"], seg=32)
    wick = P.rbox(name + "_wick", (0.014, 0.003, 0.006), (0, 0, 0.081), M["wick"], bevel=0.001)
    top = P.lathe(name + "_top", [(0, 0.176), (0.03, 0.176), (0.046, 0.177), (0.053, 0.183), (0.052, 0.191), (0.038, 0.199),
                                  (0.022, 0.202), (0, 0.202)], (0, 0, 0), M["paint"], seg=48)
    chim = P.cyl(name + "_chimney", 0.019, 0.026, (0, 0, 0.214), M["paint_hi"], seg=32)
    hat = P.lathe(name + "_hat", [(0, 0.224), (0.028, 0.224), (0.029, 0.227), (0.018, 0.236), (0, 0.238)], (0, 0, 0), M["paint"], seg=32)
    parts += [font, collar, cap, burner, top, chim, hat]
    for i in range(8):                                                   # vent slots round the chimney
        a = (i + 0.5) * math.tau / 8
        parts.append(P.rbox(name + "_vent", (0.0045, 0.002, 0.013), (0.0186 * math.cos(a), 0.0186 * math.sin(a), 0.213), M["vent"], bevel=0.0005, rot=(0, 0, a + math.pi / 2)))
    glass = P.lathe(name + "_globe", [(_globe_r(z), z) for z in [0.063 + i * 0.115 / 24 for i in range(25)]], (0, 0, 0), M["glass"], seg=48)
    soot = P.lathe(name + "_soot", [(_globe_r(z) - 0.0012, z) for z in [0.138 + i * 0.04 / 8 for i in range(9)]], (0, 0, 0),
                   _soft("lantern_soot", "#3a2e24", 1.0, 0.15, 1.0, noise=True), seg=48)
    for sx in (-1, 1):                                                   # side tubes: font side -> up -> into the top
        thin.append(P.tube(name + "_tube", [(sx * 0.072, 0, 0.026), (sx * 0.079, 0, 0.07), (sx * 0.081, 0, 0.13), (sx * 0.077, 0, 0.172),
                                            (sx * 0.064, 0, 0.187), (sx * 0.048, 0, 0.19)], 0.0065, M["paint"]))
    for k in range(4):                                                   # guard: four bowed wires + a belly ring
        a = (k + 0.5) * math.tau / 4
        pts = [((_globe_r(z) + 0.007) * math.cos(a), (_globe_r(z) + 0.007) * math.sin(a), z) for z in (0.062, 0.08, 0.1, 0.115, 0.13, 0.15, 0.168, 0.179)]
        pts[0] = (0.044 * math.cos(a), 0.044 * math.sin(a), 0.062); pts[-1] = (0.048 * math.cos(a), 0.048 * math.sin(a), 0.18)
        thin.append(P.tube(name + "_guard", pts, WIRE_R, M["wire"]))
    rr = _globe_r(0.115) + 0.007
    gring = P.tube(name + "_guardring", [(rr * math.cos(t), rr * math.sin(t), 0.115) for t in [i * math.tau / 16 for i in range(16)]], WIRE_R, M["wire"])
    gring.data.splines[0].use_cyclic_u = True; thin.append(gring)
    xp = 0.0875                                                          # bail: hooked in the tubes' pivots, an arch, a ring at its top
    pts = [(-xp + 0.004, 0, ZP), (-xp - 0.004, 0, ZP + 0.02)]
    pts += [(-xp * math.cos(t) * 1.02, 0, ZP + BAIL_TOP * math.sin(t)) for t in (0.55, 1.0, 1.35)]
    pts += [(-0.012, 0, ZP + BAIL_TOP), (0.012, 0, ZP + BAIL_TOP)]
    pts += [(xp * math.cos(t) * 1.02, 0, ZP + BAIL_TOP * math.sin(t)) for t in (1.35, 1.0, 0.55)]
    pts += [(xp + 0.004, 0, ZP + 0.02), (xp - 0.004, 0, ZP)]
    thin.append(P.tube(name + "_bail", [_swing(p, bail) for p in pts], WIRE_R, M["wire"]))
    rc = ZP + BAIL_TOP + RING_R
    ring = P.tube(name + "_ring", [_swing((RING_R * math.sin(t), 0, rc + RING_R * math.cos(t)), bail) for t in [math.pi + i * math.tau / 12 for i in range(12)]], WIRE_R, M["wire"])
    ring.data.splines[0].use_cyclic_u = True; thin.append(ring)
    for sx in (-1, 1):
        parts.append(P.cyl(name + "_pivot", 0.0045, 0.006, (sx * 0.084, 0, ZP), M["paint_hi"], rot=(0, math.pi / 2, 0), seg=12))
    P.crisp([font, collar, top, hat, burner], 50)
    glow = []
    if lit:
        fl = P.lathe(name + "_flame", [(0, 0.0835), (0.005, 0.087), (0.0065, 0.093), (0.0055, 0.1), (0.003, 0.107), (0, 0.113)], (0, 0, 0), _flame_mat(), seg=20)
        halo = P.lathe(name + "_halo", [(0, 0.07), (0.022, 0.078), (0.032, 0.098), (0.022, 0.12), (0, 0.128)], (0, 0, 0), _soft("lantern_halo", "#ffa838", 1.2, 3.0, 0.45), seg=32)
        for o in (fl, halo): o.visible_shadow = False
        glow = [fl, halo]
    lines = P.shell([font, collar, cap, top, chim, hat, burner, knob], LINE, thick=0.0015) + P.shell(thin, LINE, thick=0.0008)
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.1
    every = parts + [shaft, knob, wick, glass, soot] + thin + glow + lines
    for o in [glass, soot] + glow + lines: o.visible_shadow = False
    if lamp:
        d = bpy.data.lights.new(name + "_lamp", "POINT"); d.energy = 2.0; d.color = hx("#ffb45a"); d.shadow_soft_size = 0.01
        lo = bpy.data.objects.new(name + "_lamp", d); bpy.context.scene.collection.objects.link(lo); lo.location = (0, 0, 0.098); every.append(lo)
    for o in every: o.parent = root
    root.rotation_euler = (0, 0, yaw); root.location = loc
    return every + [root]


VIEWS = [  # (name, camera, aim, lens)
    ("close", (-0.12, -0.75, 0.32), (0.0, 0.0, 0.14), 40),             # A on the ground, unlit: every part, glass, guard, soot
    ("lit", (0.95, -0.25, 1.27), (0.9, 0.42, 1.12), 40),               # B hanging on the post, lit
    ("in_use", (0.1, -3.0, 1.15), (0.1, 0.4, 0.6), 26),             # B on the post's nail, C on the crate, A on the ground
    ("crate", (-0.6, -0.55, 0.62), (-0.65, 0.4, 0.42), 36)]           # C on the crate, bail laid down


def demo():
    """for show.py: A unlit on the ground, B lit hanging from a nail on a dugout post (with its real lamp), C on a crate
    with its bail laid down"""
    import crate as C; importlib.reload(C)
    out = lantern("lantern_A", (0, 0, 0), math.radians(10))
    wood = D.mat("lantern_post", ("#8f7656", "#6e5940", "#463826"), tex="timberHD", metres=0.5, along="Z", soft=0.12, sat=0.9)      # weathered post (v1 #a27d52 read clean orange)
    post = P.rbox("lantern_postwood", (0.12, 0.12, 1.7), (0.9, 0.58, 0.85), wood, bevel=0.01)
    nail_z = 1.42
    nail = P.cyl("lantern_nail", 0.0022, 0.09, (0.9, 0.52 - 0.045, nail_z), D.mat("lantern_wire", WIRE), rot=(math.pi / 2, 0, 0), seg=8)
    out += [post, nail] + P.shell([post], "#2e2216", thick=0.002)
    out += lantern("lantern_B", (0.9, 0.52 - 0.078, nail_z + 0.0022 - ring_top()), 0.0, lit=True, lamp=True)
    cr = C.crate("lantern_crate", (-0.65, 0.42, 0), math.radians(8))
    bpy.context.view_layer.update()
    ztop = max((o.matrix_world @ v.co).z for o in cr if o.type == "MESH" and "line" not in o.name for v in o.data.vertices)
    out += cr + lantern("lantern_C", (-0.7, 0.42, ztop), math.radians(-25), bail=math.radians(140))
    return out

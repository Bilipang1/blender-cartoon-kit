"""REAL 3D LEGS + BOOTS (user 2026-12-01 on bazooka r1, note 1: "thin ass legs where is the 3d legs?"; then on the first
try: "ugly assss legs dumbass with wrong facing boots"). The refs (board/BREAKDOWN.md "Legs", board/1_poses.jpg): legs are
thin DARK lines, 4-5 % of the head's width, curved, ending in a tiny dark foot. Ours were flat pale-olive ribbons with a
lit stripe: from any lens off straight-on they read as grey stalks, and a ribbon bent toward the lens by the 3D IK kinks.
add() puts a ROUND tube on each leg, skinned to the same thigh/shin bones with the ribbon's own weights (it bends wherever
IK / moves / soft bends the ribbon), set back behind the card plane by its radius (the drawn body covers its top), toon
tones + ink hull as hats3d; and a small 3D BOOT at each ankle that points where the man faces (a driver on the rig's
`turn`: 0 = the lens, 90 = screen right), never at the lens. The flat ribbons and flat feet are emptied.

    import legs3d
    legs3d.ON = True                     # a film switches it on once (films/<name>/places.py); moves.finish() calls add()
    legs3d.add(card, look="B")           # or by hand after stage.actor -> {"L": verts, "R": verts}
LOOKS = the options the user picks from (stills first, SKILL.md: "pose it as stills first, 4-5 options in one run").
"""
import math
import bmesh, bpy
from mathutils import Vector
import motions as M
import hats3d as H

ON = False
LOOK = "B"
# radius top / ankle in metres (head 0.56 m: 5 % of it = 2.8 cm across), colour: "arm" = the arms' dark line colour,
# "trouser" = the drawn trouser colour, or a hex; boot = length, width, height in metres
LOOKS = {   # user 2026-12-01: the old drawn leg's look (trouser olive, pale lit stripe, thin dark edge), but round
    "B": dict(r=(0.032, 0.027), col="trouser", boot=(0.13, 0.058, 0.046)),
}
INK_K = 0.28      # the edge: the ribbon's ink is (1 - core 0.72) / 2 = 0.14 of its width a side = 0.28 of the radius
BOOT_COL = "#3c2c1f"      # brown upper; lit top, pale toe cap and a dark sole are painted per face (one dark tone read as a box)
RINGS, SEG = 40, 32
HIP_RINGS, UP, BLEND = 4, 0.08, 0     # rings hidden up behind the body (metres up), rings under its edge that blend body -> thigh
USE_LATTICE = True
BEHIND = 0.008                       # the tube's front this far behind the drawn body's plane


def _parts(card, tok, what):
    return [o for o in card.coll.all_objects if o.type == 'MESH' and f".{tok}.{what}." in o.name]      # a second copy of a person is "dc_soldier.001": match the part, not the card's name


def _flat(o, d):
    m = o.data.materials[0].name if o and o.data.materials else ""
    return m[5:12] if m.startswith("flat#") else d


def _toon(name, col, hi, band=(-0.62, -0.36), edge=0.5):
    """the drawn limb's tones on a round tube, by the normal as the LENS sees it (x = across the picture): the colour, a
    pale lit stripe just left of the middle (the ribbon's .lit strip), a shade band on the right edge. A light-based gloss
    never fired on an upright tube (its normal never turns up toward the light)."""
    key = f"legs3d_{name}_{col}_{hi}"
    if bpy.data.materials.get(key): return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo = N.new("ShaderNodeNewGeometry"); vt = N.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "CAMERA"; L.new(geo.outputs["Normal"], vt.inputs[0])
    nz = N.new("ShaderNodeVectorMath"); nz.operation = "NORMALIZE"; L.new(vt.outputs[0], nz.inputs[0])      # the transformed normal is ~5x long: un-normalized, the stripe band was under a pixel and the shade half the leg
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(nz.outputs[0], sp.inputs[0]); nx = sp.outputs[0]
    def cmp(op, v):
        k = N.new("ShaderNodeMath"); k.operation = op; L.new(nx, k.inputs[0]); k.inputs[1].default_value = v; return k.outputs[0]
    both = N.new("ShaderNodeMath"); both.operation = "MULTIPLY"; L.new(cmp("GREATER_THAN", band[0]), both.inputs[0]); L.new(cmp("LESS_THAN", band[1]), both.inputs[1])
    c = H._mix(N, L, cmp("GREATER_THAN", edge), col, H._mul(col, 0.8))
    c = H._mix(N, L, both.outputs[0], c, hi)
    d, e, mx, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(c, d.inputs["Color"]); L.new(c, e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"      # a drawn thing is never one of the room's lamps (look skill 2d)
    return m


def _vc_mat(name):
    """flat colours painted on the mesh (attribute "Col"), shown as they are (the FLOOR mix at 1, like the card)"""
    key = f"legs3d_vc_{name}"
    if bpy.data.materials.get(key): return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "Col"
    d, e, mx, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(a.outputs["Color"], d.inputs["Color"]); L.new(a.outputs["Color"], e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"
    return m


def _paint(me, col, hi, shade, tone):
    """per face: tone(face) -> 0 colour, 1 lit stripe, 2 shade; hard edges like the drawn ribbon's strips"""
    import hats3d as _h
    lin = lambda h: (*_h.T.lin(*_h.T.rgb(h)), 1.0)
    cs = [lin(col), lin(hi), lin(shade)]
    at = me.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        k = tone(p)
        for li in p.loop_indices: at.data[li].color = cs[k]


def _ink(o, slot, r):
    h = o.modifiers.new("ink", "SOLIDIFY"); h.thickness = INK_K * r / o.matrix_world.to_scale().x; h.offset, h.use_rim, h.use_flip_normals = 1.0, False, True
    h.material_offset, h.use_quality_normals = slot, True


def _outward(me):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()      # outward, or the ink hull (offset along the normal) hides inside


def _leg(card, side, core, parts, r_top, r_low, col, hi, ink):
    """the tube is built from the BONES, never from the drawn ribbon (its band middles were noisy: a wavy outline and an
    S of three bends): two straight pieces hip -> knee -> ankle in the card's own axes (x across, -y toward the lens),
    one rounded blend at the knee, ending at the ankle (the shoe covers it). On top, rings hidden up behind the drawn body
    ride the body's own bone ("upper", + its soft cage): hip and body move as one."""
    mw = core.matrix_world; inv = mw.inverted(); m = 1.0 / mw.to_scale().x
    tol = inv @ card.arm.matrix_world; B = card.arm.data.bones
    hp, kn, an = tol @ B["thigh." + side].head_local, tol @ B["thigh." + side].tail_local, tol @ B["shin." + side].tail_local
    body = [o for o in card.coll.all_objects if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone == "upper" and H._tok(o) == "body"]
    bp = [inv @ (o.matrix_world @ v.co) for o in body for v in o.data.vertices]
    edge = [q.z for q in bp if abs(q.x - hp.x) < 0.03 * m and q.z < hp.z + 0.3 * m]
    ze = min(edge) if edge else hp.z                      # the body's drawn lower edge over this leg
    by = min((q.y for q in bp), default=-0.03 * m)
    top = Vector((hp.x, hp.y, max(hp.z, ze + UP * m)))      # the hidden top, up behind the body
    path = [top, hp, kn, an]; segs = [(path[i], path[i + 1]) for i in range(3)]; lens = [(q - p_).length for p_, q in segs]; tot = sum(lens)
    KB = 0.14 * ((kn - hp).length + (an - kn).length)      # the knee's blend: a round knee
    cen = []
    for j in range(RINGS + 1):
        d = tot * j / RINGS; i = 0
        while i < 2 and d > lens[i]: d -= lens[i]; i += 1
        p_ = segs[i][0].lerp(segs[i][1], min(1.0, d / max(lens[i], 1e-9)))
        if i == 0 and p_.z > ze: w = {"upper": 1.0}          # the hidden top piece (above the hip) rides the body; never the thigh by height (a sitter's level thigh rode the body: s12 driver 2026-12-01)
        else:
            u = min(1.0, max(0.0, 0.5 + (p_.z - kn.z) / (2 * KB))); u = u * u * (3 - 2 * u)
            w = {"thigh." + side: u, "shin." + side: 1.0 - u}
        cen.append((p_, w))
    NR = RINGS
    verts, wts = [], []
    for j, (c, w) in enumerate(cen):
        t = (cen[max(0, j - 1)][0] - cen[min(NR, j + 1)][0]).normalized()
        uu = t.cross(Vector((0, 1, 0))).normalized(); n = t.cross(uu).normalized()
        q = max(0.0, (ze - c.z) / max(ze - an.z, 1e-9))     # 0 at the body's edge -> 1 at the ankle
        r = (r_top + (r_low - r_top) * q) * m
        c = Vector((c.x, by + r_top * m + BEHIND * m, c.z))   # its front just behind the body's plane (one depth for the whole leg: no kink)
        for k in range(SEG):
            a_ = 2 * math.pi * k / SEG; verts.append(c + r * (math.cos(a_) * uu + math.sin(a_) * n)); wts.append(w)
    faces = [(j * SEG + k, j * SEG + (k + 1) % SEG, (j + 1) * SEG + (k + 1) % SEG, (j + 1) * SEG + k) for j in range(NR) for k in range(SEG)]
    faces += [tuple(range(SEG)), tuple(NR * SEG + k for k in range(SEG))]
    me = bpy.data.meshes.new(f"{card.name}.3d_leg{side}"); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); _outward(me)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(me.name, me); card.coll.objects.link(o)
    o.parent, o.parent_type, o.matrix_parent_inverse = core.parent, core.parent_type, core.matrix_parent_inverse.copy()
    o.matrix_basis = core.matrix_basis.copy()
    for name in {g for w in wts for g in w}:
        vg = o.vertex_groups.new(name=name)
        for i, w in enumerate(wts):
            if w.get(name, 0) > 0: vg.add([i], w[name], 'REPLACE')
    for md in core.modifiers:
        if md.type == 'ARMATURE':
            m = o.modifiers.new("arm", 'ARMATURE'); m.object = md.object; m.use_bone_envelopes = False; m.use_vertex_groups = True; m.use_deform_preserve_volume = True
            md.object.data.bones["upper"].use_deform = True      # the hip rings ride the body's own bone (only meshes with an "upper" group feel it)
    lat = next((md.object for b in body for md in b.modifiers if md.type == 'LATTICE' and md.object), None)
    if lat and USE_LATTICE:                               # and the body's soft cage (squash, bend, lean), on the same rings
        m = o.modifiers.new("soft", 'LATTICE'); m.object = lat; m.vertex_group = "upper"
    def tone(p):                                          # ring angle a: 0 = screen left, 90 = toward the lens, 180 = screen right
        if p.index >= NR * SEG: return 0
        a = ((p.index % SEG) + 0.5) * 360.0 / SEG
        return 1 if 45 <= a <= 68 else (2 if 128 <= a <= 235 else 0)      # the lit strip left of the middle (the ribbon's .lit), the far right edge in shade
    _paint(me, col, hi, H._mul(col, 0.82), tone)
    me.materials.append(_vc_mat("leg")); me.materials.append(H.line_mat(ink))
    o.matrix_world  # noqa
    bpy.context.view_layer.update(); _ink(o, 1, r_top); o.visible_shadow = True
    return o, len(verts)


def _boot(card, side, size, ink):
    """a rounded boot, its sole on the ground under the ankle, its toe pointing where he faces (rig `turn`)"""
    L, W, Hh = size
    bn = card.arm.data.bones; drop = (bn["shin." + side].tail_local.z - bn["legroot." + side].head_local.z) * card.arm.matrix_world.to_scale().z      # ankle to ground, metres
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    for v in bm.verts:                                    # a low boot: flat sole, rounded toe 2/3 in front of the ankle, the heel behind it
        x, y, z = v.co
        toe = max(0.0, -y)                                # 0 at the middle, 0.5 at the toe
        v.co = Vector((x * W * (1 - 0.35 * toe), y * L - 0.18 * L, (z + 0.5) * Hh * (1 - 0.5 * toe) - drop))
    me = bpy.data.meshes.new(f"{card.name}.3d_boot{side}"); bm.to_mesh(me); bm.free(); _outward(me)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(me.name, me); card.coll.objects.link(o)
    o.parent = card.arm; o.location = (0, 0, 0)
    c = o.constraints.new('COPY_LOCATION'); c.target, c.subtarget, c.head_tail = card.arm, "shin." + side, 1.0
    o.scale = [1 / s for s in card.arm.matrix_world.to_scale()]      # true metres under a scaled rig
    o.rotation_mode = 'XYZ'
    d = o.driver_add("rotation_euler", 2).driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name, v.type = "t", 'SINGLE_PROP'; v.targets[0].id, v.targets[0].data_path = card.arm, '["turn"]'
    d.expression = "radians(t)"      # measured from the bones: the toe = the knee's way (boot_check). A flip to -radians mirrored it (2026-12-01)
    sub = o.modifiers.new("smooth", "SUBSURF"); sub.levels = sub.render_levels = 2      # a smooth shoe (a bevelled box showed a seam line through it)
    lin = lambda h: (*H.T.lin(*H.T.rgb(h)), 1.0)
    at = me.color_attributes.new("Col", 'FLOAT_COLOR', 'CORNER')
    zs = [v.co.z for v in me.vertices]; zlo, zhi = min(zs), max(zs); ys = [v.co.y for v in me.vertices]; ytoe = min(ys)
    for p in me.polygons:
        c = p.center; n = p.normal
        if c.z < zlo + 0.18 * (zhi - zlo): k = H._mul(BOOT_COL, 0.45)                              # the sole strip
        elif c.y < ytoe + 0.22 * L and n.z > 0.2: k = H._mul(BOOT_COL, 2.3)                       # the toe cap's shine
        elif n.z > 0.45: k = H._mul(BOOT_COL, 1.45)                                               # the lit top
        else: k = BOOT_COL
        for li in p.loop_indices: at.data[li].color = lin(k)
    me.materials.append(_vc_mat("boot")); me.materials.append(H.line_mat(ink))
    bpy.context.view_layer.update(); _ink(o, 1, 0.5 * W); o.visible_shadow = True
    return o


def add(card, look=None):
    if getattr(card, "legs3d", None): return card.legs3d
    M.rig(card); bpy.context.view_layer.update()
    L = LOOKS[look or LOOK]; out = {}
    for b in card.arm.data.bones:                         # a real knee: the rubber-hose bendy bones (8 segments) curled the round leg into a loop at a deep bend ("looks like a C", user 2026-12-01); the skin's own blend makes the joint round
        if b.name.startswith(("thigh.", "shin.")): b.bbone_segments = 1
    arm_col = next((_flat(o, None) for o in card.coll.all_objects if o.type == 'MESH' and ".skin.core" in o.name and ".arm" in o.name), None) or "#262a4a"
    for side, tok in (("L", "leg-1"), ("R", "leg1")):
        parts = _parts(card, tok, "skin"); core = next((o for o in parts if ".skin.core" in o.name), None)
        if not core: continue
        tr = _flat(core, "#6c705a"); hi = _flat(next((o for o in parts if ".skin.lit" in o.name), None), H._mul(tr, 1.5))
        ink = _flat(next((o for o in parts if ".skin.ink" in o.name), None), "#241726")
        col = {"arm": arm_col, "trouser": tr, "trouser_dark": H._mul(tr, 0.62)}.get(L["col"], L["col"])
        _, n = _leg(card, side, core, parts, *L["r"], col, hi, ink)
        card.__dict__.setdefault("boots", {})[side] = _boot(card, side, L["boot"], ink)
        for p in parts + _parts(card, tok, "foot"):       # empty the flat ribbon + flat foot (a key on their hide would bring them back)
            p.data = bpy.data.meshes.new(p.data.name + ".gone")
        out[side] = n
    card.legs3d = out
    return out


def boot_check(card, frames):
    """the proof the shoes point where the KNEES point (from the bones, not from `turn`: the first check compared the boot
    with its own driver and passed a boot that pointed the other way): per frame with a bent knee (knee >= 4 cm in front
    of the hip-ankle line), the angle between the toe and the knee's way, seen from above, in the card's axes -> worst"""
    import math as m
    gap = 0.0; sc = bpy.context.scene; f0 = sc.frame_current; A = card.arm; ci = card.root.matrix_world.inverted()
    for f in frames:
        sc.frame_set(f); bpy.context.view_layer.update(); P = A.pose.bones
        for S in "LR":
            o = getattr(card, "boots", {}).get(S)
            if not o: continue
            h, k, an = [ci @ (A.matrix_world @ x) for x in (P["thigh." + S].head, P["thigh." + S].tail, P["shin." + S].tail)]
            kv = k - (h + an) / 2; kv.z = 0.0
            if kv.length * card.root.matrix_world.to_scale().x < 0.04: continue
            fw = ci.to_3x3() @ (o.matrix_world.to_3x3() @ Vector((0, -1, 0))); fw.z = 0.0
            gap = max(gap, m.degrees(kv.angle(fw)))
    sc.frame_set(f0); return gap

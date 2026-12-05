"""REAL 3D HEADWEAR AND WORN PROPS on a drawn card (user 2026-11-29: "the helmets / props I think it should be 3D as well,
since certain angles break the look"). A flat hat on a card reads as a cut-out from a low / high lens and when the body
turns; add() swaps the card's drawn headwear (and the Sam Browne belt) for real meshes built from the drawing's own
numbers (sizes and colours are MEASURED off the drawn parts, so a film's own outfit gets its own hat).

    import hats3d
    c = actor(cast.get("soldier"), (0, 0), cam)
    soft.add(c)            # optional, BEFORE hats3d.add (soft.add puts a lattice on every mesh of the card it finds)
    hats3d.add(c)          # -> {"hat": "stahl", "worn": ["belt"], "hidden": 7}

What it builds (card units = head widths, the card's own frame: x screen right, z up, -y toward the lens)
  stahl / pot  the steel helmet: one dome whose lower edge runs level over the brow in front and drops to the ear skirt
               at the sides and back (stahl's skirt kicks out 0.11, pot has none)
  bowler       crown (straight sides + dome) + brim curling up at the sides + band
  fedora       pinched crown + wide brim that dips in front + dark band
  boater       low crown + thin flat brim + band
  visor        the peaked cap: band + saucer top + peak dipping in front
  belt (sam)   a band round the waist + the brass buckle in front (it turns with the BODY, the hats with the HEAD)
Look: flat lit / shade tones with a hard border (like parts.toon), lit from the picture's upper left like the drawn shade
(the light is fixed to the LENS, not the world, because the drawn shade is too), one gloss streak on steel and felt
domes, the card's own emission floor (it shows its colours like the card), the inside of a hat a dark shade.
Line: an inverted hull (a Solidify shell, flipped, in the card's INK, INK_W thick: the drawn ring's width) - it shows
in EEVEE and Cycles, and in the gpu_ink world render too (that pass only adds a thin line to world things; people
and their hats keep their own).

How it rides: hat -> the `hat` bone (head nods, hat pops); a belt -> `upper`. When soft.add() is on, the spine's
top bone (spine.2; spine.0 for a belt) is layered on top: an empty on that bone carries the spine's bend / twist /
squash relative to `upper`, a child empty copies the hat bone relative to `upper` (Copy Transforms in a custom space),
so the head's own motion and the spine's bend add up, nothing counted twice. A hat sits BACK x its crown radius
behind the card (the flat face stands for the front of a round head: centred on the card, a helmet's front reached
0.6 head widths toward the lens and from a high lens it covered the whole face) and tips TILT of the way toward the
lens (the lens the card tracks), so from above the brim stays off the eyes and the top still shows. The yaw of the head (the rig's `turn`
slider, the head's softened angle) turns the hat about its own up line by a driver (simple expression, farm-safe).
"""
import math
import bpy
from mathutils import Matrix, Vector
import toon_bl as T
import motions as M

LINE = T.INK_W          # the hull: as thick as the drawn ink ring
HH = 0.9                # head height in head widths (cast.HH)
SEG = 48
BACK = 0.0             # a hat's middle this much of its crown's radius behind the card (r1 0.35; since r2 FRONT does that job without the head drawing hiding the hat)
FRONT = 0.15           # the half of a hat TOWARD THE LENS keeps this share of its depth (the back half keeps all of it): the drawn face is the
                       # FRONT of a round head, so from a high lens the brim stays on the brow and the dome shows behind (step 1 r3: a full-depth
                       # helmet seen from the high lens swallowed the whole head). A lattice in the lens-facing frame, so a turned hat keeps its shape.
TILT = 0.25            # a hat tips toward the lens by this share of the lens' height angle (0 = none)
HEAD_YAW = "radians(a - 50 * sin(radians(a)) * abs(sin(radians(a))))"      # motions.rig(): the head turns less than the body
BODY_YAW = "radians(a)"
BELT = ("belt", "badgebuckle")


# ---------------------------------------------------------------- reading the drawing ----------------------------------------------------------------
def _tok(o): return (o.name.split(".") + [""])[1]


def _srgb(c): return tuple(12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055 for x in c[:3])
def _hexs(c): return "#%02x%02x%02x" % tuple(round(255 * min(1.0, max(0.0, v))) for v in c)
def _mul(h, k): return _hexs([v * k for v in T.rgb(h)])
def _mixh(a, b, t): return _hexs(T.mix(T.rgb(a), T.rgb(b), t))


def colour(o):
    """the drawn part's lit colour: a flat_mat's name ("flat#rrggbb"), or the brightest point of a shaded shape"""
    m = o.data.materials[0] if o.data.materials else None
    if m and m.name.startswith("flat#"): return m.name[4:11]
    ca = o.data.color_attributes.get("Col")
    if ca: return _hexs(_srgb(max((d.color for d in ca.data), key=lambda c: c[0] + c[1] + c[2])))      # its lit side (the middle can sit in the drawn shade)
    return "#808080"


def _pts(card, o):
    """the part's points in card units (the root's frame), as drawn (rest pose)"""
    inv = card.root.matrix_world.inverted() @ o.matrix_world
    return [inv @ v.co for v in o.data.vertices]


def _box(card, obs):
    p = [q for o in obs for q in _pts(card, o)]
    return min(q.x for q in p), max(q.x for q in p), min(q.z for q in p), max(q.z for q in p), sum(q.y for q in p) / len(p)


# ---------------------------------------------------------------- materials ----------------------------------------------------------------
def _dot(N, L, a, b):
    d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; L.new(a, d.inputs[0]); d.inputs[1].default_value = b; return d.outputs["Value"]


def _gt(N, L, s, edge):
    m = N.new("ShaderNodeMath"); m.operation = "GREATER_THAN"; L.new(s, m.inputs[0]); m.inputs[1].default_value = edge; return m.outputs[0]


def _mix(N, L, fac, a, b):
    m = N.new("ShaderNodeMixRGB"); L.new(fac, m.inputs[0])
    for i, v in ((1, a), (2, b)):
        if isinstance(v, str): m.inputs[i].default_value = T.hx4(v)
        else: L.new(v, m.inputs[i])
    return m.outputs[0]


def toon_lens(name, lit, shade, gloss=None, inside=None, split=0.12, soft=0.08, tight=0.975):
    """flat lit / shade tones, the light fixed to the LENS (upper left of the picture and toward it, like the drawn
    shade; CHAR_LIGHT=R mirrors it), an optional gloss streak, the inside (back faces) one dark tone. Shows its own
    colours like the card (the FLOOR mix at 1)."""
    key = f"hat3d_{name}_{lit}_{shade}_{gloss}"
    if bpy.data.materials.get(key): return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    sx = 1.0 if T.LIGHT[0] > 0 else -1.0
    lt = Vector((0.55 * sx, 0.6, 0.58)).normalized(); hv = (lt + Vector((0, 0, 1))).normalized()
    geo = N.new("ShaderNodeNewGeometry"); vt = N.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "CAMERA"; L.new(geo.outputs["Normal"], vt.inputs[0])
    nl = _dot(N, L, vt.outputs[0], lt)
    c = _mix(N, L, _gt(N, L, nl, split), shade, lit)
    if soft:
        k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; L.new(nl, k.inputs[0]); k.inputs[1].default_value = soft; k.inputs[2].default_value = 1.0
        sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(c, sc.inputs[0]); L.new(k.outputs[0], sc.inputs["Scale"]); c = sc.outputs[0]
    if gloss: c = _mix(N, L, _gt(N, L, _dot(N, L, vt.outputs[0], hv), tight), c, gloss)
    if inside: c = _mix(N, L, geo.outputs["Backfacing"], c, inside)
    d, e, mx, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(c, d.inputs["Color"]); L.new(c, e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    m.cycles.emission_sampling = "NONE"      # a drawn thing is never one of the room's lamps (look skill 2d)
    return m


def line_mat(colour=T.INK):
    """the hull's material: the ink on its far side only (the near side lets the hat show through), never in a shadow"""
    key = "hat3d_line" + colour
    if bpy.data.materials.get(key): return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    geo, lp, e, t = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeLightPath"), N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent")
    e.inputs["Color"].default_value = (*T.lin(*T.rgb(colour)), 1.0)
    mxv = N.new("ShaderNodeMath"); mxv.operation = "MAXIMUM"; L.new(geo.outputs["Backfacing"], mxv.inputs[0]); L.new(lp.outputs["Is Shadow Ray"], mxv.inputs[1])
    mx, out = N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    L.new(mxv.outputs[0], mx.inputs[0]); L.new(e.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True; m.cycles.emission_sampling = "NONE"
    return m


# ---------------------------------------------------------------- meshes ----------------------------------------------------------------
def _surf(name, fn, nu=SEG, nv=14, wrap_u=True, away=None):
    """a sheet from fn(u, v) -> (x, y, z), u round (0..1), v along (0..1); points that meet (a pole) are merged;
    its faces point away from the point `away` (the outside: Solidify puts the inside shell on the other side)"""
    import bmesh
    cols = nu if wrap_u else nu + 1
    vs = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(cols)]
    fs = [[j * cols + i, j * cols + (i + 1) % cols, (j + 1) * cols + (i + 1) % cols, (j + 1) * cols + i] for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if away is not None and sum(f.normal.dot(f.calc_center_median() - Vector(away)) for f in bm.faces) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.shade_smooth()
    return me


def _rev(prof, phi_z=None, ry=1.0):
    """a turned shape: prof(v) -> (r, z); phi_z(phi, r) adds a height that changes round it (a brim's curl);
    phi = 0 is the front (toward the lens, -y); ry = depth against width"""
    def fn(u, v):
        p = 2 * math.pi * u; r, z = prof(v)
        return (r * math.sin(p), -ry * r * math.cos(p), z + (phi_z(p, r) if phi_z else 0.0))
    return fn


def _piece(card, name, me, mat, thick=0.018, line=LINE, inside=None):
    """a mesh with its thickness (inner face = `inside`) and its ink hull"""
    o = bpy.data.objects.new(f"{card.name}.3d_{name}", me); card.coll.objects.link(o)
    me.materials.append(mat); me.materials.append(line_mat()); me.materials.append(inside or mat); me.materials.append(line_mat())
    s = o.modifiers.new("thick", "SOLIDIFY"); s.thickness, s.offset, s.use_rim, s.use_quality_normals = thick, -1.0, True, True; s.material_offset = 2      # no even offset: on the pressed front it shot out spikes (step 1 r4)
    if line:
        h = o.modifiers.new("ink", "SOLIDIFY"); h.thickness, h.offset, h.use_rim, h.use_flip_normals = line, 1.0, False, True
        h.material_offset, h.use_quality_normals = 1, True
    o.visible_shadow = True
    return o


def _join(card, name, parts, centre):
    """parent the pieces of one hat to one object whose middle is the hat's (it turns about its own up line)"""
    pv = bpy.data.objects.new(f"{card.name}.3d_{name}", None); card.coll.objects.link(pv); pv.empty_display_size = 0.2
    for o in parts:
        o.parent = pv; o.location = (0, 0, 0)
        for v in o.data.vertices: v.co -= Vector(centre)
    return pv


# ---------------------------------------------------------------- the hats ----------------------------------------------------------------
def _fills(obs): return [o for o in obs if (o.name.split(".") + ["", ""])[2] not in ("o", "ink")]      # the shape, not its drawn ring


def _helmet(card, by):
    fill = [o for o in _fills(by["helmet"]) if _tok(o) == "helmet"]; x0, x1, zlo, zt, y = _box(card, fill); col = colour(fill[0])
    cx, W = (x0 + x1) / 2, (x1 - x0) / 2
    zf = min(q.z for o in fill for q in _pts(card, o) if abs(q.x - cx) < 0.06) - 0.012      # the front edge, over the brows
    stahl = W > 0.64; fl = 0.11 if stahl else 0.0; R = W - (0.11 if stahl else 0.005)
    zd = zlo + (0.22 if stahl else 0.12) * HH              # where the dome stops and the skirt starts (cast.stahl / cast.pot)
    def rim(p):                                            # level over the brow in front, down at the skirt at the sides and back
        a = abs((p + math.pi) % (2 * math.pi) - math.pi); s = min(1.0, max(0.0, (a - math.radians(38)) / math.radians(50))); s = s * s * (3 - 2 * s)
        return zf + (zlo - zf) * s
    def rr(z):
        if z >= zd: return R * math.sqrt(max(0.0, 1 - ((z - zd) / (zt - zd)) ** 2.5))
        return R + fl * ((zd - z) / max(zd - zlo, 1e-3)) ** 2
    def fn(u, v):                                          # v 0 = the top, 1 = the rim
        p = 2 * math.pi * u; z0 = rim(p); z = zt - (zt - z0) * v ** 2; r = rr(z)
        return (cx + r * math.sin(p), y - r * math.cos(p), z)
    me = _surf("helmet3d", fn, nv=18, away=(cx, y, zlo))
    mat = toon_lens("helmet", col, _mul(col, 0.8), gloss=_mixh(col, "#f2f4ff", 0.4), inside=_mul(col, 0.45))
    return "stahl" if stahl else "pot", [_piece(card, "helmet", me, mat, thick=0.025)], (cx, y, zf), BACK * R


def _brim_crown_band(card, by, kind):
    brim, crown = by["hatbrim"], by.get("hatdome") or by["hatcrown"]
    brim, crown = _fills(brim), _fills(crown)
    bx0, bx1, bz0, bz1, y = _box(card, brim); cx0, cx1, cz0, cz1, _ = _box(card, crown)
    cx, wb, wt, zb = (bx0 + bx1) / 2, (bx1 - bx0) / 2, (cx1 - cx0) / 2, (bz0 + bz1) / 2
    c_col, b_col = colour(crown[0]), colour(brim[0])
    top, h = cz1, cz1 - zb
    if kind == "bowler":
        prof = lambda v: (wt * math.cos(max(0.0, v - 0.3) / 0.7 * math.pi / 2), zb - 0.01 + (0.42 * h * v / 0.3 if v < 0.3 else 0.42 * h + 0.58 * h * math.sin((v - 0.3) / 0.7 * math.pi / 2)))
        curl = lambda p, r: 0.05 * max(0.0, (r - wt) / (wb - wt)) ** 2 * math.sin(p) ** 2      # a bowler's brim rolls up at the sides
        gloss, ry = _mixh(c_col, "#f2f4ff", 0.35), 1.0
    elif kind == "fedora":
        P = [(1.0, 0.0), (0.975, 0.3), (0.93, 0.6), (0.86, 0.79), (0.72, 0.94), (0.54, 1.0), (0.32, 0.95), (0.13, 0.86), (0.0, 0.83)]
        prof = lambda v: (lambda i, t: (wt * (P[i][0] + (P[i + 1][0] - P[i][0]) * t), zb + h * (P[i][1] + (P[i + 1][1] - P[i][1]) * t)))(min(7, int(v * 8)), v * 8 - min(7, int(v * 8)))
        curl = lambda p, r: -0.045 * math.cos(p) * max(0.0, (r - wt) / (wb - wt)) ** 1.5      # a snap brim: down in front, up at the back
        gloss, ry = None, 1.0
    else:                                                  # boater: a low drum with a flat top
        prof = lambda v: (wt if v < 0.75 else wt * (1 - (v - 0.75) / 0.25), zb + h * min(1.0, v / 0.75))
        curl, gloss, ry = None, None, 1.0
    me_c = _surf(kind + "_crown", _rev(lambda v: prof(1 - v), ry=ry), nv=16, away=(0, 0, zb))
    for v in me_c.vertices: v.co.x += cx; v.co.y += y
    me_b = _surf(kind + "_brim", _rev(lambda v: (wt * 0.92 + (wb - wt * 0.92) * v, zb), curl, ry=ry), nv=6, away=(0, 0, zb - 5))
    for v in me_b.vertices: v.co.x += cx; v.co.y += y
    parts = [_piece(card, kind + "_crown", me_c, toon_lens(kind + "c", c_col, _mul(c_col, 0.72), gloss=gloss, inside=_mul(c_col, 0.4)), thick=0.02),
             _piece(card, kind + "_brim", me_b, toon_lens(kind + "b", b_col, _mul(b_col, 0.72), inside=_mul(b_col, 0.55)), thick=0.022)]
    band = by.get("hatband")
    if band:
        band = _fills(band); _, _, z0, z1, _ = _box(card, band); bc = colour(band[0])
        def bandr(z):                                      # the crown's radius at that height (+ a little), so the band hugs it
            best = min((abs(prof(i / 40)[1] - z), prof(i / 40)[0]) for i in range(41)); return best[1] + 0.008
        me_d = _surf(kind + "_band", lambda u, v: (cx + bandr(z0 + (z1 - z0) * v) * math.sin(2 * math.pi * u), y - ry * bandr(z0 + (z1 - z0) * v) * math.cos(2 * math.pi * u), z0 + (z1 - z0) * v), nv=2, away=(cx, y, z0))
        parts.append(_piece(card, kind + "_band", me_d, toon_lens(kind + "d", bc, _mul(bc, 0.75)), thick=0.008, line=0.0))
    return kind, parts, (cx, y, zb), BACK * wt


def _visor(card, by):
    d = by["cap"]; get = lambda t: [o for o in _fills(d) if _tok(o) == t]
    bx0, bx1, bz0, bz1, y = _box(card, get("capband")); tx0, tx1, tz0, tz1, _ = _box(card, get("captop"))
    cx, wb, wt, zb, zh, top = (bx0 + bx1) / 2, (bx1 - bx0) / 2, (tx1 - tx0) / 2, bz0 + 0.015, bz1, tz1
    band_c, top_c = colour(get("capband")[0]), colour(get("captop")[0])
    peak_c = colour(get("cappeak")[0]) if get("cappeak") else "#16171b"
    def crown(v):                                          # v 0: the band's top edge, out to the saucer's rim, then up over the top
        if v < 0.15: t = v / 0.15; return wb + (wt - wb) * t, zh + 0.03 * t
        t = (v - 0.15) / 0.85; x = wt * (1 - t); return x, zh + 0.03 + (top - zh - 0.03) * max(0.0, 1 - (x / wt) ** 2) ** 0.45
    me_t = _surf("cap_top", _rev(crown), nv=18, away=(0, 0, zb))
    me_b = _surf("cap_band", _rev(lambda v: (wb, zb + (zh - zb) * v)), nv=2, away=(0, 0, zb))
    def peak(u, v):                                        # the peak: the front 150 deg of the band, out and down
        p = math.radians(-75 + 150 * u); r = wb + v * 0.24 * math.cos(p) ** 0.7
        return (r * math.sin(p), -r * math.cos(p), zb + 0.01 - v * 0.08 * math.cos(p) ** 0.7)
    me_p = _surf("cap_peak", peak, nu=24, nv=4, wrap_u=False, away=(0, 0, zb - 5))
    for me in (me_t, me_b, me_p):
        for v in me.vertices: v.co.x += cx; v.co.y += y
    parts = [_piece(card, "cap_top", me_t, toon_lens("capt", top_c, _mul(top_c, 0.78), inside=_mul(top_c, 0.4)), thick=0.02),
             _piece(card, "cap_band", me_b, toon_lens("capb", band_c, _mul(band_c, 0.75), inside=_mul(band_c, 0.5)), thick=0.02),
             _piece(card, "cap_peak", me_p, toon_lens("capp", peak_c, _mul(peak_c, 0.7), gloss=_mixh(peak_c, "#5a5e6a", 0.8)), thick=0.015)]
    return "visor", parts, (cx, y, zb), BACK * wb


def _belt(card, by):
    belt = [o for o in by["belt"] if _tok(o) == "belt"]; x0, x1, z0, z1, y = _box(card, belt)
    sam = colour(belt[0]); cx, W, zc = (x0 + x1) / 2, (x1 - x0) / 2 + 0.015, (z0 + z1) / 2
    me = _surf("belt", lambda u, v: (cx + W * math.sin(2 * math.pi * u), y - W * math.cos(2 * math.pi * u), z0 + (z1 - z0) * v), nv=2, away=(cx, y, zc))
    parts = [_piece(card, "belt", me, toon_lens("belt", sam, _mul(sam, 0.7), inside=_mul(sam, 0.5)), thick=0.012, line=0.012)]
    bk = _fills([o for o in by["belt"] if _tok(o) == "badgebuckle"])
    if bk:                                                 # the brass plate on the front of the band (its face toward the lens)
        bx0, bx1, _, _, _ = _box(card, bk); s, yy = (bx1 - bx0) / 2, y - W - 0.004
        me_k = bpy.data.meshes.new("buckle"); me_k.from_pydata([(cx - s, yy, zc - s), (cx + s, yy, zc - s), (cx + s, yy, zc + s), (cx - s, yy, zc + s)], [], [[0, 1, 2, 3]])
        parts.append(_piece(card, "buckle", me_k, toon_lens("buckle", "#d9b24a", "#a07e2a", gloss="#fff0b0", tight=0.9), thick=0.02, line=0.012))
    return "belt", parts, (cx, y, zc), 0.0


# ---------------------------------------------------------------- riding the rig ----------------------------------------------------------------
def _ride(card, pv, follow, ride, yaw, tilt=0.0):
    """pv's world = the `follow` bone's motion + the `ride` spine bone's motion relative to `upper`, in that order;
    then a share `tilt` of a full tip toward the lens (the lens the card itself tracks), then the yaw driver"""
    arm = card.arm; B = arm.data.bones
    S_r, U_r, F_r = B[ride].matrix_local, B["upper"].matrix_local, B[follow].matrix_local
    def new(nm, par):
        e = bpy.data.objects.new(pv.name + nm, None); card.coll.objects.link(e); e.empty_display_size, e.parent = 0.05, par; return e
    e1 = new(".ride", arm); e1.parent_type, e1.parent_bone = 'BONE', ride
    e1.matrix_parent_inverse = Matrix.Translation((0, -B[ride].length, 0)) @ S_r.inverted() @ U_r      # on the bone's tail: back to its head, its rest undone, upper's rest
    e2 = new(".follow", e1)
    k = e2.constraints.new('COPY_TRANSFORMS'); k.target, k.subtarget = arm, follow
    k.target_space, k.owner_space = 'CUSTOM', 'LOCAL'; k.space_object, k.space_subtarget = arm, "upper"
    centre = pv["centre"] = tuple(pv.location)
    e3 = new(".tilt", e2); e3.matrix_parent_inverse = F_r.inverted() @ Matrix.Translation(centre)
    cam = next((c.target for c in card.root.constraints if c.type == 'LOCKED_TRACK' and c.target), None)
    if tilt and cam:
        t = e3.constraints.new('LOCKED_TRACK'); t.target, t.track_axis, t.lock_axis, t.influence = cam, 'TRACK_NEGATIVE_Y', 'LOCK_X', tilt
    pv.parent = e3; pv.matrix_parent_inverse = Matrix(); pv.location = (0, 0, 0)
    meshes = [o for o in pv.children if o.type == 'MESH']
    if FRONT < 1.0 and meshes:                             # the lens-side half pressed flat toward the card (in the lens-facing frame: the yaw turns the hat inside it)
        ext = [max(abs(v.co[i]) for o in meshes for v in o.data.vertices) * 1.4 + 0.05 for i in range(3)]
        lt = bpy.data.lattices.new(pv.name + ".front"); lt.points_u, lt.points_v, lt.points_w = 2, 3, 2
        lt.interpolation_type_u = lt.interpolation_type_v = lt.interpolation_type_w = 'KEY_LINEAR'
        lo = bpy.data.objects.new(pv.name + ".front", lt); card.coll.objects.link(lo); lo.parent = e3; lo.hide_render = True
        lo.scale = (2 * ext[0], 2 * ext[1], 2 * ext[2])
        for i, p in enumerate(lt.points):
            if (i // 2) % 3 == 0: p.co_deform = (p.co[0], p.co[1] * FRONT, p.co[2])      # v = 0: the row toward the lens (-y)
        for o in meshes:
            m = o.modifiers.new("front", 'LATTICE'); m.object = lo
            o.modifiers.move(len(o.modifiers) - 1, 0)       # before the thickness and the ink: the line keeps its width
    pv.rotation_mode = 'XYZ'
    d = pv.driver_add("rotation_euler", 2).driver; v = d.variables.new(); v.name, v.type = "a", 'SINGLE_PROP'
    v.targets[0].id, v.targets[0].data_path = arm, '["turn"]'; d.expression = yaw
    return e1, e2


def add(card, belt=True):
    """swap the card's drawn headwear (and its Sam Browne belt) for real 3D ones. Call after stage.actor() (and after
    soft.add() if the card is soft), before any motion that needs the hat. -> {"hat": kind or None, "worn": [...], "hidden": n}"""
    M.rig(card); arm = card.arm; bpy.context.view_layer.update()
    if getattr(card, "hats3d", None): return card.hats3d
    obs = [o for o in card.coll.all_objects if o.type == 'MESH' and not o.name.split(".")[1].startswith("3d_")]
    on_hat = [o for o in obs if o.parent_type == 'BONE' and o.parent_bone == "hat"]
    by = {}
    for o in on_hat:
        t = _tok(o); by.setdefault("helmet" if t.startswith("helmet") else "cap" if t.startswith("cap") else t, []).append(o)
    spines = sorted(b.name for b in arm.data.bones if b.name.startswith("spine."))
    out = {"hat": None, "worn": [], "hidden": 0}; hide = []
    made = None
    if "helmet" in by: made = _helmet(card, by)
    elif "hatdome" in by: made = _brim_crown_band(card, by, "bowler")
    elif "hatcrown" in by and "hatbrim" in by:
        _, _, cz0, cz1, _ = _box(card, by["hatcrown"]); made = _brim_crown_band(card, by, "fedora" if cz1 - cz0 > 0.3 else "boater")
    elif "cap" in by and any(_tok(o) == "captop" for o in by["cap"]): made = _visor(card, by)
    if made:
        kind, parts, centre, back = made; pv = _join(card, "hat", parts, centre); pv.location = (centre[0], centre[1] + back, centre[2])
        _ride(card, pv, "hat", spines[-1] if spines else "upper", HEAD_YAW, TILT); hide += on_hat; out["hat"] = kind
    if belt:
        bl = [o for o in obs if _tok(o).startswith(BELT)]
        if any(_tok(o) == "belt" for o in bl):
            _, parts, centre, _ = _belt(card, {"belt": bl}); pv = _join(card, "belt", parts, centre); pv.location = centre
            _ride(card, pv, "upper", spines[0] if spines else "upper", BODY_YAW); hide += bl; out["worn"].append("belt")
    for o in hide: o.hide_render = o.hide_viewport = True
    out["hidden"] = len(hide); card.hats3d = out
    return out

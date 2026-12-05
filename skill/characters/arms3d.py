"""REAL 3D ARMS (user 2026-12-03 on pee-gun: "where are the 3d legs? and 3d arms?" ... "build the 3d arm tool"). The arms'
twin of legs3d.py: a ROUND tube on each arm, built from the BONES (shoulder -> elbow -> wrist), skinned to arm./forearm.
with a round blend at the elbow, at the flat ribbon's own depth (in front of the body where the ribbon was drawn in front;
moves._arm_depth / _arm_mirror then carry it in front of or behind the body as he turns, through the same bones), round
caps at both ends, the drawn arm's own three tones (colour, pale lit stripe, shade edge) + its ink as a hull. The flat
ribbon (skin.core / ink / lit) is emptied; the drawn HANDS stay (knob / point / open, on the hand bone, hide-keyed).

    import arms3d
    arms3d.ON = True                     # film.open_shot: an ARMS3D file in films/<name>/ ; moves.finish() calls add()
    arms3d.add(card)                     # or by hand, after moves.finish -> {"L": verts, "R": verts, "r": radius m}

The tube rides the same bones as the ribbon, so it goes wherever ik.reach swings the arm (in depth too), and reads as
a round arm where the flat ribbon thinned out. shortcut: tested on a turn sheet only (2026-12-03), not yet in a shot
with ik.reach holds; check hands-on-grip with gates.py the first time.
"""
import math
import bpy
from mathutils import Vector
import hats3d as H
import legs3d as L3

ON = False
RINGS, SEG, CAP = 32, 24, 4          # rings along the arm, around it, in each round end
R_MIN, R_MAX = 0.012, 0.03           # metres: the radius is the drawn ribbon's half width, kept in this range


def _arm(card, side, tok, core, col, hi, ink):
    mw = core.matrix_world; inv = mw.inverted(); m = 1.0 / mw.to_scale().x
    tol = inv @ card.arm.matrix_world; B = card.arm.data.bones
    sh, el, wr = tol @ B["arm." + side].head_local, tol @ B["arm." + side].tail_local, tol @ B["forearm." + side].tail_local
    vs = [v.co.copy() for v in core.data.vertices]
    ax = el - sh; ax.y = 0.0; L2 = max(ax.length_squared, 1e-9)
    half = []
    for v in vs:                                          # the ribbon's half width in the middle of the upper arm
        q = v - sh; q.y = 0.0; u = q.dot(ax) / L2
        if 0.25 < u < 0.75: half.append((q - ax * u).length)
    r = min(R_MAX * m, max(R_MIN * m, max(half) if half else 0.02 * m))
    dep = sum(v.y for v in vs) / max(1, len(vs))          # the ribbon's own depth
    path = [sh, el, wr]; segs = [(sh, el), (el, wr)]; lens = [(b - a).length for a, b in segs]; tot = sum(lens)
    KB = 0.14 * tot                                       # the elbow's round blend
    main = []                                             # (centre, radius factor, weights, tangent toward the shoulder)
    for j in range(RINGS + 1):
        d = tot * j / RINGS; i = 0
        if d > lens[0]: d -= lens[0]; i = 1
        p = segs[i][0].lerp(segs[i][1], min(1.0, d / max(lens[i], 1e-9)))
        s = (p - el).length * (1 if i else -1)           # signed distance past the elbow along the arm
        u = min(1.0, max(0.0, 0.5 + s / (2 * KB))); u = u * u * (3 - 2 * u)
        main.append([Vector((p.x, dep, p.z)), 1.0, {"arm." + side: 1.0 - u, "forearm." + side: u}, None])
    for j, c in enumerate(main):                          # tangent from the neighbours (toward the shoulder, as legs3d)
        c[3] = (main[max(0, j - 1)][0] - main[min(RINGS, j + 1)][0]).normalized()
    t0, t1 = main[0][3], -main[-1][3]                     # outward at the shoulder end / the wrist end
    ang = [0.5 * math.pi * k / (CAP + 1) for k in range(1, CAP + 1)]      # round ends: a quarter circle of rings past each end
    head = [[main[0][0] + t0 * r * math.sin(a), math.cos(a), main[0][2], main[0][3]] for a in reversed(ang)]
    tail = [[main[-1][0] + t1 * r * math.sin(a), math.cos(a), main[-1][2], main[-1][3]] for a in ang]
    cen = head + main + tail
    NR = len(cen) - 1; verts, wts, dirs = [], [], []
    flip = 1.0 if t0.cross(Vector((0, 1, 0))).dot(Vector((-1, 0, 0.4))) > 0 else -1.0      # once per arm (a flip per ring twisted the tube at the elbow): 0 deg = the upper-left side, the lit side
    n = Vector((0, -1, 0))                                # toward the lens (the card faces it; the arm lies in its plane)
    for c, k_, w, t in cen:
        uu = flip * t.cross(Vector((0, 1, 0))).normalized()
        for s in range(SEG):
            a = 2 * math.pi * s / SEG; dv = math.cos(a) * uu + math.sin(a) * n
            verts.append(c + r * k_ * dv); wts.append(w); dirs.append(a)
    faces = [(j * SEG + s, j * SEG + (s + 1) % SEG, (j + 1) * SEG + (s + 1) % SEG, (j + 1) * SEG + s) for j in range(NR) for s in range(SEG)]
    faces += [tuple(range(SEG)), tuple(NR * SEG + s for s in range(SEG))]      # the tiny last rings close the caps
    me = bpy.data.meshes.new(f"{card.name}.3d_arm{side}"); me.from_pydata([tuple(v) for v in verts], [], faces); me.update(); L3._outward(me)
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
            mm = o.modifiers.new("arm", 'ARMATURE'); mm.object = md.object; mm.use_bone_envelopes = False; mm.use_vertex_groups = True; mm.use_deform_preserve_volume = True
    def tone(p):                                          # by the face's own ring angle: 0 = upper-left in the picture, 90 = toward the lens
        if p.index >= NR * SEG: return 0
        a = math.degrees(dirs[me.loops[p.loop_start].vertex_index]) + 180.0 / SEG
        return 1 if 45 <= a <= 68 else (2 if 128 <= a <= 235 else 0)
    L3._paint(me, col, hi, H._mul(col, 0.82), tone)
    me.materials.append(L3._vc_mat("arm")); me.materials.append(H.line_mat(ink))
    bpy.context.view_layer.update(); L3._ink(o, 1, r / m); o.visible_shadow = True
    return o, len(verts), r / m


def add(card):
    if getattr(card, "arms3d", None): return card.arms3d
    import motions as M
    M.rig(card); bpy.context.view_layer.update(); out = {}
    for side, tok in (("L", "arm-1"), ("R", "arm1")):
        parts = L3._parts(card, tok, "skin"); core = next((o for o in parts if ".skin.core" in o.name), None)
        if not core: continue
        col = L3._flat(core, "#262a4a"); hi = L3._flat(next((o for o in parts if ".skin.lit" in o.name), None), H._mul(col, 1.6))
        ink = L3._flat(next((o for o in parts if ".skin.ink" in o.name), None), "#241726")
        o, n, r = _arm(card, side, tok, core, col, hi, ink)
        for p in parts: p.data = bpy.data.meshes.new(p.data.name + ".gone")      # empty the flat ribbon (keys on its hide would bring it back); the hands stay
        out[side] = n; out["r"] = round(r, 4)
    card.arms3d = out
    return out

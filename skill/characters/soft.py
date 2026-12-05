"""A SOFT, STRETCHY CHARACTER on top of the pack's skeleton (user 2026-11-29: "the arms should be able to stretch squeeze
etc, as well as the legs and the entire body, the character should not have a rigid body but like soft mesh kind which
you can bend twist like do anything you want"). motions.py stays as it is (locked): add() only changes the rig it made.

    import soft
    c = actor(cast.get("soldier"), (0, 0), cam); soft.add(c)       # right after actor(), before any motion
    soft.squash(c, 40, 0.75)          # the body 75 % as tall and wider (volume kept); 1.2 = taller and thinner
    soft.bend(c, 60, 25)              # the body curves sideways in the picture (+ = its top goes screen right)
    soft.twist(c, 92, 40)             # the upper body turns (+ = its right side comes toward the lens)
    soft.lean(c, 70, 10, toward=15)   # the whole body tips at the hips: in the picture (+ = right) and toward the lens
    soft.stretch(c, "arm.R", 126, 1.6)    # a limb 1.6 x its drawn length, the line's WIDTH kept (0.7 = squeezed)
    Each call is ONE Bezier key on that frame (key the rest value before / after it yourself); Blender eases between.

What add() does
  - LIMBS: arm / forearm / thigh / shin get B-Bone segments (8) and the lower piece is joined to the upper one, so a
    bent limb is one smooth curve (rubber hose) instead of two sticks. A stretch scales the upper bone along its length
    only; the lower piece takes it along its own length (inherit "Aligned"), so the drawn line keeps its width. Hands
    and feet inherit no scale: the hand drawing keeps its size.
  - BODY (2026-12-04, ANIM_KIT.md 2): three spine bones from the hips to the NECK and a lattice round the body's drawn
    parts only, riding `upper` (row 0 stays on it, rows 1-3 hooked to spine.0-2: the legs stay on the hips). The head bone
    rides spine.2's top (tips with it, keeps its own keys, inherit scale off: never squashed). Each shoulder hangs from a
    helper bone `ride.shoulder.L/R` on the spine bone at its height (inherit rotation off: it takes the spine's PLACE, not
    its tilt), so the arms keep hanging while the body bends and the shoulders' facing slide still works. Found by bone
    names only. `grip_safe` is kept for old calls and does nothing now (the arms are on bones, not on the cage: a hand held
    by IK stays on its spot).
  - Everything is keys, hooks and constraints: no handler, no Python driver (the .blend renders the same on a farm).
"""
import math
import bpy
from mathutils import Matrix, Vector
import motions as M

SEG = 8
LIMB_UP = {"arm.L": ("arm.L", "forearm.L"), "arm.R": ("arm.R", "forearm.R"), "leg.L": ("thigh.L", "shin.L"), "leg.R": ("thigh.R", "shin.R")}
NO_LATTICE = ("arm.", "forearm.", "hand.", "thigh.", "shin.", "foot.", "legroot.")


def add(card, pad=0.12, grip_safe=True):
    M.rig(card); arm = card.arm
    if getattr(card, "soft", None): return card.soft
    sc = bpy.context.scene; vl = bpy.context.view_layer; vl.update()
    inv = arm.matrix_world.inverted()
    # 2026-12-04 (user on the body sheet: "It's looking wrong ... That math should work irrespective of the character sheet"):
    # the spine and the cage cover the BODY only (hips -> neck); the head bone and everything under it ride the spine's top
    # rigidly and keep their size on a squash; each shoulder rides the spine bone at its height. Found by bone NAMES only
    # (the kit's control contract), never by mesh names. Before: the spine ran up through the head and hat (the head was
    # bent and squashed with the body) and the shoulders hung on `upper` (the arms stayed put while the body bent).
    B_ = arm.data.bones
    headset = {b.name for b in B_["head"].children_recursive} | {"head"}
    parts = [o for o in card.coll.all_objects if o.type == 'MESH' and not any(m.type == 'ARMATURE' for m in o.modifiers)
             and not (o.parent_type == 'BONE' and (o.parent_bone.startswith(NO_LATTICE) or o.parent_bone in headset))]
    pts = [inv @ (o.matrix_world @ Vector(c)) for o in parts for c in o.bound_box]
    zu = B_["upper"].head_local.z; zn = B_["head"].head_local.z
    top = max(zn + 0.02, max(p.z for p in pts) + pad); x0, x1 = min(p.x for p in pts) - pad, max(p.x for p in pts) + pad
    y0, y1 = min(p.y for p in pts) - pad, max(p.y for p in pts) + pad
    z0 = zu - 0.06; H = top - z0
    Hs = zn - z0                                         # the spine: hips -> neck (the head rides its top)
    vl.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT'); E = arm.data.edit_bones
    for up, low in LIMB_UP.values():
        for b in (up, low): E[b].bbone_segments = SEG
        E[low].use_connect = True                      # the joint is shared: B-Bone auto handles curve the line through it
    prev = E["upper"]
    for i in range(3):
        b = E.new(f"spine.{i}"); b.head, b.tail = (0, 0, z0 + Hs * i / 3), (0, 0, z0 + Hs * (i + 1) / 3); b.roll = 0.0
        b.parent = prev; prev = b
    E["head"].parent = E["spine.2"]; E["head"].use_connect = False      # the head rides the bent body's top (its own keys kept: they are local)
    for S in "LR":                                       # a shoulder hangs from a helper on the spine bone at its height: the helper takes the
        k = max(0, min(2, int((E["shoulder." + S].head.z - z0) / max(1e-6, Hs) * 3)))      # spine's PLACE, not its tilt, so the arm keeps hanging
        h = E.new("ride.shoulder." + S); h.head, h.tail, h.roll = E["shoulder." + S].head.copy(), E["shoulder." + S].tail.copy(), E["shoulder." + S].roll
        if (h.tail - h.head).length < 1e-4: h.tail = h.head + Vector((0, 0.05, 0))
        h.parent = E[f"spine.{k}"]; h.use_deform = False; h.use_inherit_rotation = False; h.inherit_scale = 'NONE'
        E["shoulder." + S].parent = h; E["shoulder." + S].use_connect = False      # its own slide with the facing (the 360 turn) stays: it is local
    bpy.ops.object.mode_set(mode='OBJECT')
    P = arm.pose.bones
    for i in range(3): P[f"spine.{i}"].rotation_mode = 'XYZ'
    arm.data.bones["head"].inherit_scale = 'NONE'          # the body squashes, the head stays round
    for S in "LR":
        arm.data.bones["forearm." + S].inherit_scale = 'ALIGNED'; arm.data.bones["shin." + S].inherit_scale = 'ALIGNED'
        for b in ("hand." + S, "foot." + S): arm.data.bones[b].inherit_scale = 'NONE'
    # the lattice: 3 across, 2 deep, 4 rows up; rows 1-3 hooked to spine.0-2, row 0 stays on `upper`
    lt = bpy.data.lattices.new(card.name + ".soft"); lt.points_u, lt.points_v, lt.points_w = 3, 2, 4
    lt.interpolation_type_u = lt.interpolation_type_w = 'KEY_BSPLINE'; lt.interpolation_type_v = 'KEY_LINEAR'
    lat = bpy.data.objects.new(card.name + ".soft", lt); card.coll.objects.link(lat); lat.hide_render = True
    lat.parent, lat.parent_type, lat.parent_bone = arm, 'BONE', "upper"; vl.update()
    lat.matrix_world = arm.matrix_world @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, z0 + H / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, H, 1.0))
    vl.update()
    for w in (1, 2, 3):
        h = lat.modifiers.new(f"spine.{w - 1}", 'HOOK'); h.object, h.subtarget = arm, f"spine.{w - 1}"
        h.vertex_indices_set([u + v * 3 + w * 6 for v in range(2) for u in range(3)])
        h.matrix_inverse = (lat.matrix_world.inverted() @ arm.matrix_world @ P[f"spine.{w - 1}"].matrix).inverted()
    for o in parts:                                      # the BODY only: the arms ride the spine through their shoulder bones now (on the cage as well they moved twice)
        m = o.modifiers.new("soft", 'LATTICE'); m.object = lat
    card.soft = lat
    return lat


def _key(card, bone, path, f, vals):
    pb = card.arm.pose.bones[bone]
    for i, v in vals.items(): getattr(pb, path)[i] = v; pb.keyframe_insert(path, index=i, frame=f)


def squash(card, f, k):
    """the body k x as tall (k < 1 squashed, > 1 stretched), as much thinner / wider (volume kept), from the hips up"""
    w = 1 / math.sqrt(k); _key(card, "spine.0", "scale", f, {0: w, 1: k, 2: w})


def bend(card, f, deg):
    """the body curves sideways in the picture, spread over the three spine bones (+ = the top goes screen right)"""
    for i in range(3): _key(card, f"spine.{i}", "rotation_euler", f, {2: -math.radians(deg / 3)})


HEAD_TWIST, CHEST_TWIST = 25.0, 45.0      # the most the head row / the chest row turn: the face parts sit in front of the head, and a
                                          # bigger turn slid them off it (r1: 75 deg on the chest and head; r2: 75 on the chest, the head still ~50 by the cage's blend)


def twist(card, f, deg):
    """the upper body turns about the up line (+ = the right side comes toward the lens), spread down the spine: the
    belly takes 35 % (at most 30 deg), the chest the rest up to CHEST_TWIST, the head row at most HEAD_TWIST (each
    spine bone turns back against its parent to land on its share), so the face stays on the head. A head that has to
    look far round: M.face_to (the pack's own face slide), not this."""
    cl = lambda v, m: max(-m, min(m, v))
    belly = cl(0.35 * deg, 30.0); chest = cl(deg, CHEST_TWIST); head = cl(0.35 * deg, HEAD_TWIST)
    _key(card, "spine.0", "rotation_euler", f, {1: math.radians(belly)})
    _key(card, "spine.1", "rotation_euler", f, {1: math.radians(chest - belly)}); _key(card, "spine.2", "rotation_euler", f, {1: math.radians(head - chest)})


def lean(card, f, deg, toward=0.0):
    """the whole soft body tips at the hips: deg in the picture (+ = right), toward = toward the lens (+) / away"""
    _key(card, "spine.0", "rotation_euler", f, {2: -math.radians(deg), 0: math.radians(toward)})


def stretch(card, limb, f, k):
    """limb "arm.L" / "arm.R" / "leg.L" / "leg.R" k x its drawn length (width kept, hand / foot not scaled)"""
    _key(card, LIMB_UP[limb][0], "scale", f, {1: k})


def length(card, limb):
    """a limb's drawn length (both pieces), in the armature's units (head widths)"""
    P = card.arm.pose.bones; return sum(P[b].bone.length for b in LIMB_UP[limb])


def autostretch(card, limb, target_of, f0, f1, most=1.6, give=0.97):
    """for an IK chain: on every frame f0..f1 the limb is keyed just long enough to reach target_of(f) (a world point),
    from `give` of its length on (a reach that is nearly straight keeps a little bend), at most `most` x.
    -> the largest stretch used"""
    sc = bpy.context.scene; arm = card.arm; P = arm.pose.bones; up = LIMB_UP[limb][0]; L = length(card, limb) * arm.matrix_world.to_scale()[0]
    big = 1.0; f_now = sc.frame_current
    for f in range(f0, f1 + 1):
        sc.frame_set(f); d = (target_of(f) - arm.matrix_world @ P[up].head).length / L
        k = min(most, max(1.0, d / give)); big = max(big, k)
        P[up].scale[1] = k; P[up].keyframe_insert("scale", index=1, frame=f)
    sc.frame_set(f_now); return big

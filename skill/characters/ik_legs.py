"""LEGS ON THE GROUND + AN ACTION STANCE, limbs in REAL 3D (test 2026-11-29, user: "move better and realistically ...
with IK and FK", legs and body like the Samurai refs K f196-240, M f1456-1484; then "why is the hands flat 2d? it should
be able to move in the 3d space, and also the hand went inside the body"). Kept out of motions.py on purpose (the pack is
locked) and out of ik.py (reworked elsewhere): this only adds IK chains and body keys on top of the pack's skeleton.

    import ik_legs as IL
    steps = IL.stance(c, 8)                     # both feet step out wide, one after the other, the hips sink: knees bend
    pole = IL.swing(c, 26, 48)                  # a two-handed pole: wind-up from 26, the hit on 48 (arms fully stretched
                                                # toward the lens and the lead side), follow-through, settle; hands on it by IK
    r = IL.plant(c, 0, 100, steps)              # LAST: the feet stay where they stand, the legs bend to reach them
    r["slide_px"], r["slide_cm"], r["far"]      # the proof: the most a planted foot moves in a frame, frames out of reach

How it works. Every chain (thigh+shin, arm+forearm) gets an IK constraint (chain 2) that locks only the TWIST along the
bone (lock_ik_y): the limb swings toward and away from the lens in real 3D and its drawn ribbon foreshortens, it never
spins edge-on. A pole target on each knee / elbow (keyed every frame from the hip / shoulder) says which way the joint
bends: knees forward over the toes, elbows down and out. The pole angle is measured once per chain (the one that puts the
joint nearest its pole), so it never flips. Feet: the target is the planted ground spot in the world, keyed every frame;
the foot drawing copies the root's turn so it stays flat. Hands: the targets ride the chest (`upper`), so the body's lean
carries the swing; they sit in front of the drawing (toward the lens), so a hand crossing the body passes OVER it. The
pole is placed by its two hands (copy location + damped track). Everything is keys or constraints: no handler.
"""
import math
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import motions as M


def ankle(card, side):
    return card.arm.matrix_world @ card.arm.pose.bones["shin." + side].tail


def _px(sc):
    k = sc.render.resolution_percentage / 100
    return sc.render.resolution_x * k, sc.render.resolution_y * k


def slide(card, frames, skip=()):
    """the most an ankle moves in one frame over `frames` (skip = (side, frame) where the foot steps on purpose)
    -> (px a frame on screen, cm a frame in the world)"""
    sc = bpy.context.scene; cam = sc.camera; rx, ry = _px(sc); f_now = sc.frame_current; prev = {}; px = cm = 0.0
    for f in frames:
        sc.frame_set(f)
        for S in "LR":
            w = ankle(card, S); s = world_to_camera_view(sc, cam, w); s = (s.x * rx, s.y * ry)
            if S in prev and (S, f) not in skip:
                px = max(px, math.hypot(s[0] - prev[S][1][0], s[1] - prev[S][1][1])); cm = max(cm, 100 * (w - prev[S][0]).length)
            prev[S] = (w, s)
    sc.frame_set(f_now); return px, cm


def _keys(pb, path, index, keys):
    for f, v in keys:
        getattr(pb, path)[index] = v; pb.keyframe_insert(path, index=index, frame=f)


def _empty(name, parent=None, bone=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.empty_display_size = 0.05
    if parent: e.parent, e.parent_type, e.parent_bone = parent, 'BONE', bone
    return e


def _legs3d():
    try:
        import legs3d; return legs3d.ON
    except ImportError: return False


def _chain(card, end, target, pole, f_test):
    """IK on `end` (chain 2) to `target`, twist locked only, bent toward `pole`. A pole also turns the whole chain about
    its hip-ankle line, and a drawn ribbon turned that way goes edge-on (a thin line: seen on the first try). So the
    pole angle kept is the one that leaves both pieces most face-on to the lens on frame f_test, then the one that puts
    the joint nearest the pole (measured: no flip whatever the bone roll)."""
    P = card.arm.pose.bones; mid = P[end].parent
    for b in (mid, P[end]): b.lock_ik_x = b.lock_ik_z = False; b.lock_ik_y = True
    c = P[end].constraints.new('IK'); c.target, c.chain_count, c.pole_target = target, 2, pole
    sc = bpy.context.scene; sc.frame_set(f_test); best = None; cam = sc.camera
    for a in ([float(x) for x in range(-180, 180, 10)] if _legs3d() else (0.0, 90.0, -90.0, 180.0)):      # a round leg may need any twist (the 4 right angles left 3D knees 60 deg off)
        c.pole_angle = math.radians(a); bpy.context.view_layer.update()
        mw = card.arm.matrix_world; look = lambda b: (mw @ b.head - cam.matrix_world.translation).normalized()
        face = min((mw.to_3x3() @ b.matrix.to_3x3() @ Vector((0, 0, 1))).normalized().dot(look(b)) for b in (mid, P[end]))      # signed: a ribbon seen from its BACK shows its ink over its fill (the farmer's black leg)
        d = (mw @ mid.tail - pole.matrix_world.translation).length
        key = (d,) if _legs3d() else (-round(face, 1), d)      # a ROUND leg has no face to keep toward the lens: only the knee nearest its pole (the face-on pick sent 3D knees inward, 2026-12-01)
        best = (key, a) if best is None or key < best[0] else best
    print(f"NOTE chain {card.name} {end}: pole angle {best[1]:g}, face-on {-best[0][0]:.1f}")
    c.pole_angle = math.radians(best[1]); return c


def stance(card, f0, wide=0.34, depth=0.12, low=0.16, lead="R", dur=7, lift=0.10, back=None):
    """step into a wide, bent action stance from a stand: the lead foot steps out (and toward the lens by `depth`),
    the other out and back, 4 frames later, each over `dur` frames with a `lift` (head widths); the hips sink `low`
    leg lengths, so the knees bend forward over the toes. -> steps for plant()"""
    M.rig(card); sg = 1 if lead == "R" else -1; other = "L" if lead == "R" else "R"
    bw, bd = back if back else (wide, depth)            # back = (across, depth) of the back foot when it steps further than the front one
    steps = [(lead, f0, f0 + dur, (sg * wide, depth), lift), (other, f0 + 4, f0 + 4 + dur, (-sg * bw, -bd), lift)]
    card.ik_lead = lead
    d = card.arm.pose.bones["dip"]                       # the hips' height goes through the pack's `dip` (its driver on the hips): - = down, leg lengths
    _keys(d, "location", 2, [(f0, 0.0), (f0 + 5, -0.6 * low), (f0 + dur + 6, -low * 1.08), (f0 + dur + 12, -low)])
    card.ik_low = low
    return steps


# hand spots on the chest (`upper` bone space, head widths: x = toward the lead side, y = - toward the lens, z = up
# from the hips), measured for a man turned ~30 deg to the lead side: his far shoulder then sits ~(0.22, +0.19, 0.67),
# the near one ~(-0.22, -0.19, 0.67), an arm reaches 0.67. Every hand stays >= 0.28 in FRONT of the drawing, so a hand
# crossing the body passes over it, never into it. (lead hand, back hand) per key; swing() prints each hand's reach.
SWING = {"ready": ((0.45, -0.30, 0.30), (0.10, -0.35, 0.15)),
         "windup": ((-0.15, -0.28, 1.00), (0.08, -0.35, 0.70)),
         "hit": ((0.72, -0.30, 0.74), (0.36, -0.32, 0.68)),
         "through": ((0.64, -0.30, 0.52), (0.30, -0.34, 0.50))}
FRONT = 0.28
# with soft.add() the arms stretch, so the hands go OUT across the picture at chest height like ref K f228 (body upright)
SWING_WIDE = {"ready": ((0.62, -0.30, 0.45), (0.18, -0.34, 0.36)),
              "windup": ((-0.30, -0.28, 1.08), (0.10, -0.34, 0.78)),
              "hit": ((1.10, -0.30, 0.74), (0.58, -0.30, 0.72)),
              "through": ((1.00, -0.30, 0.58), (0.50, -0.32, 0.60))}


def swing(card, f0, hit, lead="R", length=1.6, settle=24, spots=None, lean_k=1.0, f_in=None, stretch=False, dip_k=1.0):
    """a two-handed pole swing toward the lead side on the stance (K f196-240): from `ready` the pole goes up and back
    over the far shoulder (wind-up done f0+12, held, the body coiled back over the back foot), the hit on `hit` (arms
    fully stretched toward the lens and the lead side, the body thrown over the front foot, hips lowest), the
    follow-through 5 frames on, then a settle back to ready over `settle`. The hips lead the arms by 3 frames.
    spots = a hand-spot table (SWING, or SWING_WIDE with soft.add: stretch=True keys the arms long enough to reach);
    lean_k scales the body's lean (0.4 = upright); f_in = the frame the hands start blending from the arms' FK onto
    the pole (they are on it by f0; before f_in the pole is hidden). -> the pole object (placed by the two hands)"""
    spots = spots or SWING
    M.rig(card); P = card.arm.pose.bones; sg = 1 if lead == "R" else -1; low = getattr(card, "ik_low", 0.16)
    other = "L" if lead == "R" else "R"; h, wu = hit, f0 + 12
    poses = [(f0, "ready"), (wu, "windup"), (h - 6, "windup"), (h, "hit"), (h + 5, "through"), (h + settle, "ready")]
    tg = {S: _empty(f"hand.{card.name}.{S}", card.arm, "upper") for S in "LR"}
    for f, nm in poses:
        for S, spot in zip((lead, other), spots[nm]):
            x, y, z = spot; tg[S].location = (sg * x, min(y, -FRONT) - 0.1, z)      # bone space: x = card x, y = into the picture from the bone's TAIL (0.1 in), z = up from the hips
            tg[S].keyframe_insert("location", frame=f)
    k = card.root.matrix_world.to_scale()[0]
    for S, out in ((lead, sg), (other, -sg)):            # elbows: down, out and a little back
        p = _empty(f"elbowpole.{card.name}.{S}", card.arm, "upper"); p.location = (out * 0.9, 0.3, 0.0)
        c = _chain(card, "forearm." + S, tg[S], p, h)
        if f_in is not None:
            for f, v in ((f_in, 0.0), (f0, 1.0)): c.influence = v; c.keyframe_insert("influence", frame=f)
    sc = bpy.context.scene; L2 = sum(card.limbs[lead]["len"]) * k
    for f, nm in poses:                                  # the proof the spots fit this man: each hand's distance from its shoulder / his arm
        sc.frame_set(f); print("NOTE swing reach", nm, {S: round((tg[S].matrix_world.translation - card.arm.matrix_world @ P["arm." + S].head).length / L2, 2) for S in "LR"})
    # the pole: butt at the back hand, through the lead hand (a box standing on its base: +z = toward the blade)
    w = 0.045; me = bpy.data.meshes.new("pole_" + card.name)
    me.from_pydata([(sx * w / 2, sy * w / 2, sz * length - 0.08) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)], [],
                   [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    import stage; me.materials.append(stage._flat("pole_ink", "#2a2030"))
    pole = bpy.data.objects.new("pole_" + card.name, me); bpy.context.scene.collection.objects.link(pole)
    cl = pole.constraints.new('COPY_LOCATION'); cl.target = tg[other]
    dt = pole.constraints.new('DAMPED_TRACK'); dt.target, dt.track_axis = tg[lead], 'TRACK_Z'
    # the body: block -> breakdown -> spline (Bezier, auto-clamped). hips x in head widths (+ = lead side), dip in leg
    # lengths on top of the stance (- = down), upper = lean in the picture (+ = toward the lead side), degrees
    hips = [(f0, 0.0), (wu, -0.13), (h - 6, -0.14), (h - 3, 0.02), (h, 0.12), (h + 5, 0.16), (h + 11, 0.11), (h + settle, 0.03)]
    dip = [(wu, -0.04), (h - 6, -0.05), (h, -0.10), (h + 5, -0.11), (h + settle, -0.03)]
    lean = [(f, a * lean_k) for f, a in [(f0, 0.0), (wu, -12.0), (h - 6, -14.0), (h - 2, 4.0), (h + 2, 17.0), (h + 8, 15.0), (h + settle, 4.0)]]
    _keys(P["hips"], "location", 0, [(f, sg * x) for f, x in hips])
    _keys(P["dip"], "location", 2, [(f, -low + z * dip_k) for f, z in dip])
    _keys(P["upper"], "rotation_euler", 1, [(f, math.radians(sg * a)) for f, a in lean])
    _keys(P["head"], "rotation_euler", 1, [(f, math.radians(-0.45 * sg * a)) for f, a in lean])      # the head stays on the target
    if f_in is not None:
        for f, v in ((f_in - 1, True), (f_in, False)): pole.hide_render = pole.hide_viewport = v; pole.keyframe_insert("hide_render", frame=f); pole.keyframe_insert("hide_viewport", frame=f)
    if stretch:                                          # last: the spots move with the body's keys
        import soft
        a = f_in if f_in is not None else f0
        for S in (lead, other):
            soft.stretch(card, "arm." + S, a - 1, 1.0)
            card.ik_stretch = getattr(card, "ik_stretch", {}); card.ik_stretch[S] = soft.autostretch(card, "arm." + S, lambda f, t=tg[S]: t.matrix_world.translation, a, h + settle + 6)
    card.ik_hands = tg
    return pole


def reach_px(card, frames):
    """the largest gap on screen (px) between each drawn wrist and its hand target over `frames`"""
    sc = bpy.context.scene; cam = sc.camera; rx, ry = _px(sc); f_now = sc.frame_current; worst = {}
    for f in frames:
        sc.frame_set(f)
        for S, t in card.ik_hands.items():
            a = world_to_camera_view(sc, cam, t.matrix_world.translation); b = world_to_camera_view(sc, cam, card.arm.matrix_world @ card.arm.pose.bones["forearm." + S].tail)
            worst[S] = max(worst.get(S, 0.0), math.hypot((a.x - b.x) * rx, (a.y - b.y) * ry))
    sc.frame_set(f_now); return worst


def _sole_up(card):
    """the ankle's height over the sole: the 3D boot's height (legs3d) + 2 mm, else the flat foot's 3 cm"""
    if _legs3d():
        import legs3d; return legs3d.LOOKS[legs3d.LOOK]["boot"][2] + 0.002
    return 0.03


def plant(card, f0, f1, steps=(), facing=None, lead=None, knees=None, ground=None):
    """lock both feet to the ground where they stand on f0, from f0 to f1, while the body dips, leans, shifts or
    twists; steps = [(side, a, b, (dx, dy), lift)] moves that foot dx head widths across the picture and dy toward the
    lens between a and b with a lift (an eased arc). Knees bend toward `facing` (degrees from the lens, default his
    turn). lead = "L" / "R" (default: stance()'s): ONE knee forward, toward the lead side and the lens, the back leg long
    (ref K f196-240); without it both knees go forward and a little out (the bow-legged squat of the first test). With
    soft.add() a leg that cannot reach its spot stretches up to 1.12 x, so a planted foot never leaves it.
    ground = (x, y) -> the land's height there (e.g. the drawn land mesh): every spot's ankle sits on it, the sole just
    touching (bazooka hook 2026-12-01: spots kept f0's ankle height while the land under the steps rose 3-8 cm: soles in it).
    -> dict(slide_px, slide_cm (planted frames only), far = [(side, frame) the leg cannot reach])"""
    M.rig(card); sc = bpy.context.scene; P = card.arm.pose.bones; f_now = sc.frame_current
    k = card.root.matrix_world.to_scale()[0]; lead = lead or getattr(card, "ik_lead", None)
    sc.frame_set(f0); bpy.context.view_layer.update()
    home = {S: ankle(card, S) for S in "LR"}            # where each foot stands on the ground on f0 (world)
    R = card.root.matrix_world.to_3x3().normalized(); xdir, tow = R @ Vector((1, 0, 0)), R @ Vector((0, -1, 0))
    A = math.radians(card.arm["turn"] if facing is None else facing); fwd = (R @ Vector((math.sin(A), -math.cos(A), 0))).normalized()
    up = Vector((0, 0, 1)); L = sum(P[b].bone.length for b in ("thigh.L", "shin.L")) * k
    tg = {S: _empty(f"foot.{card.name}.{S}") for S in "LR"}; pl = {S: _empty(f"knee.{card.name}.{S}") for S in "LR"}
    stepping, far, spots = set(), [], {}
    for f in range(f0, f1 + 1):                          # the planted spots first (keys), then the chains read them
        for S in "LR":
            W = home[S].copy()
            for side, a, b, (dx, dy), lift in steps:
                if side != S or f < a: continue
                q = min(1.0, (f - a) / max(1, b - a)); q = q * q * (3 - 2 * q)
                W = W + (xdir * dx + tow * dy) * k * q + up * (lift * k * math.sin(math.pi * q))
                if a < f <= b: stepping.add((S, f))
            if ground is not None:                       # the ankle the boot's height (+2 mm) over the land under it; a lift rides on top
                W = W.copy(); W.z = ground(W.x, W.y) + _sole_up(card) + (W.z - home[S].z if (S, f) in stepping else 0.0)
            spots[S, f] = W; tg[S].location = W; tg[S].keyframe_insert("location", frame=f)
    for f in range(f0, f1 + 1):                          # knee poles: in front of each knee, a little out, from where the hip is now
        sc.frame_set(f)
        if facing is None:                               # STEP 2 r3: the knees aim the way he faces NOW (was: f0's way for the whole span: half way through a turn on the spot the knees pointed backward, the leg showed its back = a black leg)
            Af = math.radians(card.arm["turn"]); fwd = (R @ Vector((math.sin(Af), -math.cos(Af), 0))).normalized()
        for S, out in (("L", -1), ("R", 1)):
            hip = card.arm.matrix_world @ P["thigh." + S].head
            if knees == "out": way = xdir * out * 0.9 + fwd * 0.3      # a squat seen from the front: knees out to the sides, in the picture (toward the lens they go edge-on from a high lens)
            elif lead is None: way = fwd * 0.9 + xdir * out * 0.25
            else: way = fwd * 0.6 + xdir * (0.6 if lead == "R" else -0.6) if S == lead else fwd * 0.9 - up * 0.2      # the front knee to the hit side; the back knee just straight ahead (that leg is near straight)
            pl[S].location = (hip + spots[S, f]) / 2 + way * L; pl[S].keyframe_insert("location", frame=f)
            if (spots[S, f] - hip).length > L * 0.995: far.append((S, f))
    for S in "LR":
        c = _chain(card, "shin." + S, tg[S], pl[S], f0 + (f1 - f0) // 2)
        r = P["foot." + S].constraints.new('COPY_ROTATION'); r.target, r.subtarget = card.arm, "root"      # the foot stays flat on the ground
        if f0 > sc.frame_start:                          # before f0 the legs are the pack's (FK); at f0 the targets sit where the feet are
            for con in (c, r):
                for f, v in ((f0 - 1, 0.0), (f0, 1.0)): con.influence = v; con.keyframe_insert("influence", frame=f)
    if getattr(card, "soft", None):                      # soft rig: a leg too short for its spot stretches (the back leg of a long stance)
        import soft
        for S in "LR": soft.autostretch(card, "leg." + S, lambda f, S=S: spots[S, f], f0, f1, most=1.12, give=0.995)
    sc.frame_set(f_now)
    px, cm = slide(card, range(f0, f1 + 1), skip=stepping | {(S, f + 1) for S, f in stepping})
    card.ik_steps = stepping
    if far: print(f"NOTE plant {card.name}: a leg is out of reach on {len(far)} frames, e.g. {far[:4]}: lower the hips or step closer")
    print(f"NOTE plant {card.name}: planted feet move at most {px:.2f} px / {cm:.2f} cm a frame")
    return dict(slide_px=px, slide_cm=cm, far=far)

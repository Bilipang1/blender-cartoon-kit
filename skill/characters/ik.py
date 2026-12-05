"""HANDS ON THINGS, in 3D (user 2026-11-29: "hand placements are most of the time ours stay off and doesnt move naturally
with ik fk"; then "why is the hands flat 2d? it should be able to move in the 3d space, and also the hand went inside the
body"). Kept out of motions.py on purpose: the motion pack is locked (read-only); this only adds IK on top of its skeleton.

    import ik
    M.move_arm(c, "L", "push", 30)                                   # FK: swing the arm near first
    r = ik.reach(c, "L", staff, 40, 90, at=(0, 0, -0.45))           # IK: the left wrist ON the staff 45 cm below its origin, 40-90
    r["miss_px"], r["far"]                                           # the proof: largest gap on screen, frames out of arm's reach

reach() (default) = a REAL 3D reach: the wrist goes to the true spot, in front of or behind the drawing. The arm bones may
swing out of the drawing's plane (foreshortened toward / away from the lens) but never twist about their own length, so
the drawn arm keeps its face to the lens. A keyed pole sends the elbow out and down, away from the body. The flat hand
drawing is turned back to the lens (Damped Track to the camera, its in-picture turn kept), so it never goes edge-on.
Depth comes free: a spot in front of the body puts the hand in front of it.
flat=True = the old plane mode (the spot is moved to where the lens sees it in the drawing's plane; the arm stays flat).
Everything is keyed (no handler, no driver), so the .blend renders the same on the farm.
"""
import math
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import motions as M


def hand_world(card, side):
    """where the drawn hand is in the world now: the middle of its knob drawing (its origin sits at the head), else the wrist"""
    ob = (card.hands[side]["knob"] or [None])[0]
    if ob: return sum((ob.matrix_world @ Vector(v) for v in ob.bound_box), Vector()) / 8
    return card.arm.matrix_world @ card.arm.pose.bones["forearm." + side].tail


def _px(sc):
    k = sc.render.resolution_percentage / 100
    return sc.render.resolution_x * k, sc.render.resolution_y * k


def gap_px(card, side, target, at, frames):
    """the largest distance on screen, in pixels, between the drawn hand and the spot, over `frames`"""
    sc = bpy.context.scene; cam = sc.camera; rx, ry = _px(sc); f_now = sc.frame_current; worst = 0.0
    for f in frames:
        sc.frame_set(f); a = world_to_camera_view(sc, cam, target.matrix_world @ Vector(at)); b = world_to_camera_view(sc, cam, hand_world(card, side))
        worst = max(worst, math.hypot((a.x - b.x) * rx, (a.y - b.y) * ry))
    sc.frame_set(f_now); return worst


def _key_influence(c, f0, f1, ease, ease_out=None):
    """on over `ease` frames up to f0, off over `ease_out` (default `ease`) after f1. STEP 2: reach() fades them over its
    whole arc, so an FK hand that changed after the reach was keyed (turns keyed later, finish()) has no weight at the ends"""
    eo = ease if ease_out is None else ease_out
    for f, val in [(f0 - ease, 0.0), (f0, 1.0)] + ([(f1, 1.0), (f1 + eo, 0.0)] if f1 is not None else []):
        c.influence = val; c.keyframe_insert("influence", frame=f)


def _empty(name):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.05; bpy.context.scene.collection.objects.link(e); return e


def _track(pb, kind, target, axis, f0, f1, ease, lock=None):
    c = pb.constraints.new(kind); c.target = target; c.track_axis = axis
    if lock: c.lock_axis = lock
    _key_influence(c, f0, f1, *(ease if isinstance(ease, tuple) else (ease,))); return c


def _near_surface(target, W, C, r=0.0, gap=0.01):
    """STEP 2 (a fist sinking into thin things): the spot moved toward the lens to just in front of the thing (+ gap)
    wherever the lens sees the thing inside the fist's footprint (radius r around the spot, across the picture); else
    the spot as it is"""
    if target.type != 'MESH': return W
    ev = target.evaluated_get(bpy.context.evaluated_depsgraph_get()); inv = target.matrix_world.inverted()
    v = (W - C).normalized(); x = v.cross(Vector((0, 0, 1))).normalized(); z = x.cross(v); near = None
    for p in [W] + ([W + q * r * k for q in (x, -x, z, -z) for k in (0.5, 1.0)] if r else []):
        o, d = inv @ C, (inv @ p) - (inv @ C)
        hit, loc, _n, _i = ev.ray_cast(o, d.normalized(), distance=d.length + r)
        if hit:
            t = (target.matrix_world @ loc - C).dot(v)
            near = t if near is None else min(near, t)
    if near is None or near > (W - C).dot(v): return W
    return C + (W - C) * ((near - gap) / (W - C).dot(v))


def _arc(a, b, u, lift=0.15):
    """from a to b on an eased arc: smooth start and stop, bowed up by `lift` x the distance in the middle"""
    s_ = u * u * (3 - 2 * u)
    return a.lerp(b, s_) + Vector((0, 0, lift * (b - a).length * math.sin(math.pi * s_)))


# ---------------------------------------------------------------- THE BODY-AWARE ARM (2026-12-03, pee-gun, the user: "there should be
# a math involved to decide where the shoulder joint stays and how the rest of the arm bends and moves to its destination";
# "you are kind of treating the shoulders in a fixed position and not accounting like how he stands or faces"; "hands
# going through the body"). The flat rig slid the shoulders by cos(turn) in the picture and split them 0.57 m in depth
# side-on (a real body: ~0.3 m), and the elbow went "out and down" in the drawing's plane with no test against the body.
# Now, per frame: the body = his hidden solid egg (stage.shadow_body .sh_body, on the "upper" bone: it squashes, bends and
# jumps with him); the SHOULDER JOINT = on that egg at shoulder height along his REAL sideways axis for his facing t
# (lat = cos t * card-x + sin t * card-y, mirrored per side), 12 % inside its surface; a hand target inside the body is
# pushed out along his heading to its front; the ELBOW = on the circle the two bone lengths allow, the one of 24 around it
# whose upper arm (past its first 30 %) and forearm stay out of the egg (+ the arm's own radius), nearest the natural pole
# (out, down, a little back) and nearest the last frame's (no flips).
def _body_of(card):
    return next((o for o in card.coll.all_objects if o.name.endswith(".sh_body")), None)


def _seg_pen(Mi, a, b, marg):
    """how deep the segment a-b goes into the unit sphere of Mi's space (0 = clear by `marg`)"""
    qa, qb = Mi @ a, Mi @ b; ab = qb - qa; L = ab.length_squared
    t = 0.0 if L < 1e-12 else max(0.0, min(1.0, -qa.dot(ab) / L))
    return max(0.0, 1.0 + marg - (qa + ab * t).length)


def _axes(card, A):
    R_ = card.root.matrix_world; t = math.radians(float(A.get("turn", 0.0)))
    X, Y, Z = (R_.col[i].xyz.normalized() for i in range(3))
    return X, Y, Z, t


def _shoulder(card, side, A, body, Sh):
    """-> the shoulder joint on his real body for his facing (world), and his lateral / heading axes"""
    M_ = body.matrix_world; Mi = M_.inverted(); X, Y, Z, t = _axes(card, A); sg = 1.0 if side == "R" else -1.0
    lat = (X * math.cos(t) + Y * math.sin(t)) * sg; hd = X * math.sin(t) - Y * math.cos(t)
    Cw = M_.translation; base = Cw + Z * (Sh - Cw).dot(Z); q0 = Mi @ base; d = Mi.to_3x3() @ lat
    a2, b2, c2 = d.dot(d), 2 * q0.dot(d), q0.dot(q0) - 1.0; disc = b2 * b2 - 4 * a2 * c2
    if c2 < 0 and disc > 0: S = base + lat * (0.88 * (-b2 + math.sqrt(disc)) / (2 * a2))
    else: S = base + lat * (Sh - base).length                     # above the egg: the rig's distance, on the real sideways axis
    return S, lat, hd, Z, Mi, min(M_.to_scale())


def _out_of_body(W, hd, Mi, marg):
    q = Mi @ W
    if q.length >= 1.0 + marg: return W
    d = Mi.to_3x3() @ hd; a2, b2, c2 = d.dot(d), 2 * q.dot(d), q.dot(q) - (1.0 + marg) ** 2; disc = b2 * b2 - 4 * a2 * c2
    return W + hd * ((-b2 + math.sqrt(max(disc, 0.0))) / (2 * a2)) if a2 > 1e-12 else W


def _seg_box(a, b, lo, hi):
    """does the segment a-b pass through the box lo-hi (slab test)"""
    d = b - a; t0, t1 = 0.0, 1.0
    for i in range(3):
        if abs(d[i]) < 1e-9:
            if a[i] < lo[i] or a[i] > hi[i]: return False
            continue
        ta, tb = (lo[i] - a[i]) / d[i], (hi[i] - a[i]) / d[i]
        if ta > tb: ta, tb = tb, ta
        t0, t1 = max(t0, ta), min(t1, tb)
        if t0 > t1: return False
    return True


def _boxes(objs, pad=0.06):
    """the world boxes of the things an arm must keep out of, this frame (+ the drawn arm's half width: at 0.03 the bones cleared
    the ammo box by 3.5 cm and the ribbon still went 5 cm in)"""
    out = []; dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e = o.evaluated_get(dg); cs = [e.matrix_world @ Vector(c) for c in e.bound_box]
        out.append((Vector([min(c[i] for c in cs) - pad for i in range(3)]), Vector([max(c[i] for c in cs) + pad for i in range(3)])))
    return out


def _elbow(S, T, L1, L2, pole, Mi, marg, prev, boxes=()):
    """the elbow on its circle, the one of 24 that keeps both bones out of the body, nearest the pole and the last frame's"""
    u = T - S; d = u.length; u = u / max(d, 1e-9); d = min(max(d, abs(L1 - L2) + 1e-4), (L1 + L2) * 0.999)
    a_ = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(L1 * L1 - a_ * a_, 0.0))
    v0 = pole - u * pole.dot(u); v0 = v0.normalized() if v0.length > 1e-6 else u.orthogonal().normalized(); w0 = u.cross(v0)
    best = None
    for k in range(24):
        ang = 2 * math.pi * k / 24; v = v0 * math.cos(ang) + w0 * math.sin(ang); E = S + u * a_ + v * h
        pen = _seg_pen(Mi, S.lerp(E, 0.3), E, marg) + _seg_pen(Mi, E, S + u * d, marg)
        pen += 0.5 * sum(1 for lo, hi in boxes if _seg_box(S.lerp(E, 0.3), E, lo, hi) or _seg_box(E, E.lerp(S + u * d, 0.85), lo, hi))      # a prop the arm must not go through (the hand's own end excluded)
        sc_ = 10.0 * pen + min(ang, 2 * math.pi - ang) / math.pi + (0.6 * v.angle(prev) / math.pi if prev is not None else 0.0)
        if best is None or sc_ < best[0]: best = (sc_, E, v, pen)
    return best[1], S + u * d, best[2], best[3]


def reach(card, side, target, f0, f1=None, at=(0.0, 0.0, 0.0), ease=3, hand="knob", flat=False, stretch=1.6, near=None, speed=0.08, body=True, avoid=()):
    """the hand ON `target`'s spot `at` (its own space) from f0 to f1 (None = to the shot's end), easing in from FK over
    `ease` frames and back out after f1. -> dict(miss_px, far=[frames out of reach even in the picture],
    slid={frame: cm}: frames where the spot is past the arm in depth, so the hand meets it in the PICTURE at the nearest
    depth the arm reaches (the cm it was slid along the lens's line; the depth order may then be wrong: restage)).
    3D (default): the elbow is placed by the two bone lengths in the plane of shoulder, spot and a pole (out from the
    body and down), each bone Damped-Tracks its own point (Blender's IK solver let the bones roll: the drawn arm went
    edge-on), then Locked-Tracks the lens about its own length (the drawn arm keeps its face to the lens).
    stretch (2026-11-29, soft.py): a spot past the arm STRETCHES the arm to it, up to `stretch` x its drawn length (the
    upper arm is keyed longer along its length every frame, the forearm follows it "Aligned", so the line keeps its
    width; the hand takes no scale); only past that is the spot slid along the lens's line (the old fallback).
    -> also stretched={frame: x}. near = metres: the spot moves that far toward the lens (a fist on the NEAR surface of
    a tube of that radius, not inside it). STEP 2: near=None (the default) = the fist drawn just in front of the
    thing where the lens sees it (a fist ON a staff, never sunk into it): r3 moves only the HAND there, the arm reaches
    the true spot (no extra stretch); 0 = nothing moved.
    STEP 2 (the hand jumped onto the ball in one frame, the arm hooked into an S): the hand now travels from where the FK
    arm holds it to the spot on an eased arc (bowed up a little), the arm solved on every frame of it, over at least
    `ease` frames and as many more as keep the hand under `speed` metres a frame (up to 12); the same on the way back
    after f1. The constraints fade in / out across the same frames. -> also ease_in, ease_out.
    body=True (2026-12-03, default): the BODY-AWARE ARM above (shoulder joint on his real body for his facing, target out
    of his body, elbow round it); -> also pen={frame: depth} where no elbow kept the arm out (unit-egg depth).
    avoid = props the arm must not pass through either (their boxes each frame; the last 15 % of the forearm, where the
    hand meets its target, is free): pee-gun P's longer left arm went through the ammo box.
    Call it AFTER the character's turn keys (face_to / film.faces, like moves.walk): it reads where the arm already is."""
    M.rig(card); sc = bpy.context.scene; cam = sc.camera; P = card.arm.pose.bones; A = card.arm
    tag = f"{card.name}.{side}.{f0}"; last = f1 if f1 is not None else sc.frame_end; f_now = sc.frame_current
    if hand: M.set_hand(card, side, hand, f0)
    s = A.matrix_world.to_scale()[0]; L1, L2 = P["arm." + side].bone.length * s, P["forearm." + side].bone.length * s; Lr = L1 + L2; L1r, L2r = L1, L2
    e = _empty("reach." + tag); el = None if flat else _empty("elbow." + tag)
    e["target"], e["at"], e["hold"] = target.name, list(at), [f0, last]      # gates.py: the hand-on-target contact gate reads these
    far = []; slid = {}; stretched = {}; up = P["arm." + side]
    bod = _body_of(card) if (body and not flat) else None; she = _empty("shoulder." + tag) if bod else None; vprev = None; pen = {}
    kn = (card.hands[side]["knob"] or [None])[0]; r_hand = max(kn.dimensions) * kn.matrix_world.to_scale()[0] if kn else 0.05      # the fist's size in the world
    def spot(f):
        sc.frame_set(f); W = target.matrix_world @ Vector(at); C = cam.matrix_world.translation
        if near: W = W + (C - W).normalized() * near      # (near=None: the spot stays; the HAND is set in front of the thing below)
        return W, C
    def fk(f):                                           # the FK elbow / wrist (before any key of this reach)
        sc.frame_set(f); return A.matrix_world @ P["arm." + side].tail, A.matrix_world @ P["forearm." + side].tail
    n_of = lambda a, b: min(max(ease, 12), max(ease, math.ceil(1.5 * (a - b).length / speed)))      # r3: at most 12 frames (0.4 s, a real reach): 20 started the move too early      # an eased move peaks at 1.5 x its mean speed
    ei = ease if flat else n_of(fk(f0 - ease)[1], spot(f0)[0]); eo = ease if (flat or f1 is None) else n_of(fk(last + ease)[1], spot(last)[0])
    FK = {} if flat else {f: fk(f) for f in list(range(f0 - ei, f0)) + list(range(last + 1, last + eo + 1))}
    if not flat and stretch > 1.0:                       # the stretch keeps the drawn width: the forearm takes the length "Aligned", the hand no scale
        A.data.bones["forearm." + side].inherit_scale = 'ALIGNED'; A.data.bones["hand." + side].inherit_scale = 'NONE'
        for f in (f0 - ei - 1, last + eo + 1): up.scale[1] = 1.0; up.keyframe_insert("scale", index=1, frame=f)
    for f in range(f0 - ei, last + eo + 1):
        u_ = 1.0 if f0 <= f <= last else ((f - (f0 - ei)) / ei if f < f0 else (last + eo - f) / eo)      # 0 = on the FK hand, 1 = on the spot
        W, C = spot(min(max(f, f0), last))
        sc.frame_set(f)
        if f in FK: W = _arc(FK[f][1], W, u_)            # the hand's way to and from the spot
        n = (card.root.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized(); Sh = A.matrix_world @ P["arm." + side].head
        if bod:                                          # the shoulder joint on his real body, the target out of it
            Sh, lat_, hd_, Zb, Mi_, rmin = _shoulder(card, side, A, bod, Sh); marg = 0.03 / max(rmin, 1e-6); bx_ = _boxes(avoid)
            W = _out_of_body(W, hd_, Mi_, marg); she.location = Sh; she.keyframe_insert("location", frame=f)
        if flat:
            Q = hand_world(card, side); dn = (W - C).dot(n); X = W if abs(dn) < 1e-6 else C + (W - C) * ((Q - C).dot(n) / dn)
            if f0 <= f <= last and (X - Sh).length > Lr * 0.995: far.append(f)
        else:
            k_ = min(stretch, max(1.0, (W - Sh).length / ((L1r + L2r) * 0.98))) if stretch > 1.0 else 1.0      # long enough to reach, a little bend kept
            if bod and stretch > 1.0:                    # body-aware: long enough to reach ROUND his body (two points on a round body: the straight line between them runs through it)
                tries = [k_ + 0.04 * i for i in range(int((stretch - k_) / 0.04) + 1)] or [k_]; bk = None
                for kk in tries:
                    pn_ = _elbow(Sh, W, L1r * kk, L2r * kk, lat_ * 0.7 - Zb * 0.5 - hd_ * 0.25, Mi_, marg, vprev, bx_)[3]
                    if bk is None or pn_ < bk[1] - 1e-4: bk = (kk, pn_)
                    if pn_ <= 0: break
                k_ = bk[0]
            if f in FK: k_ = 1.0 + (k_ - 1.0) * u_ * u_ * (3 - 2 * u_)
            if stretch > 1.0:
                up.scale[1] = k_; up.keyframe_insert("scale", index=1, frame=f)
                if k_ > 1.0005 and f0 <= f <= last: stretched[f] = round(k_, 2)
            L1, L2 = L1r * k_, L2r * k_; Lr = L1 + L2
            R_ = Lr * 0.98; T = W
            if (W - Sh).length > R_:                             # too far in depth: slide the spot along the lens's line to it (same place in the picture) into the arm's reach
                dr = (W - C).normalized(); b_ = (C - Sh).dot(dr); c_ = (C - Sh).length_squared - R_ * R_; disc = b_ * b_ - c_
                if disc >= 0:
                    t_ = min((-b_ - math.sqrt(disc), -b_ + math.sqrt(disc)), key=lambda t: abs(t - (W - C).length)); T = C + dr * t_
                    if f0 <= f <= last: slid[f] = round((T - W).length * 100, 1)
                elif f0 <= f <= last: far.append(f)              # not even in the picture: no arm can do it
            if bod:                                      # the elbow round his body
                Ep, X, vprev, pn = _elbow(Sh, T, L1, L2, lat_ * 0.7 - Zb * 0.5 - hd_ * 0.25, Mi_, marg, vprev, bx_)
                if pn > 0 and f0 <= f <= last: pen[f] = round(pn, 3)
            else:
                out = Sh - card.root.matrix_world.translation; out.z = 0.0; out -= n * out.dot(n)          # sideways, away from the body, in the drawing's plane
                pole = (out.normalized() if out.length > 1e-6 else Vector((0, 0, 0))) * 0.7 + Vector((0, 0, -0.5))
                u = T - Sh; d = u.length; u = u / max(d, 1e-9); d = min(max(d, abs(L1 - L2) + 1e-4), Lr * 0.999)
                v = pole - u * pole.dot(u); v = v.normalized() if v.length > 1e-6 else n.cross(u).normalized()
                a_ = (L1 * L1 - L2 * L2 + d * d) / (2 * d); h = math.sqrt(max(L1 * L1 - a_ * a_, 0.0))
                Ep = Sh + u * a_ + v * h; X = Sh + u * d      # out of reach: the arm points straight at it
            if f in FK: Ep = FK[f][0].lerp(Ep, u_ * u_ * (3 - 2 * u_))      # the elbow too starts where the FK arm has it
            el.location = Ep; el.keyframe_insert("location", frame=f)
        e.location = X; e.keyframe_insert("location", frame=f)
    if flat:
        for b in ("arm." + side, "forearm." + side): P[b].lock_ik_x = P[b].lock_ik_y = True
        k = P["forearm." + side].constraints.new('IK'); k.target, k.chain_count = e, 2; _key_influence(k, f0, f1, ease)
    else:
        sc.frame_set(f0); bz = (A.matrix_world.to_3x3() @ P["arm." + side].matrix.to_3x3() @ Vector((0, 0, 1)))
        face = 'TRACK_NEGATIVE_Z' if bz.dot(cam.matrix_world.translation - A.matrix_world @ P["arm." + side].head) < 0 else 'TRACK_Z'
        E = (ei, eo)                                      # on / off across the whole arc (smooth keys), the target riding the arc meanwhile
        if she:                                          # FIRST in the stack: the arm's root on the real shoulder joint
            c_ = P["arm." + side].constraints.new('COPY_LOCATION'); c_.target = she; _key_influence(c_, f0, f1, *E)
        for b, t in (("arm." + side, el), ("forearm." + side, e)):
            _track(P[b], 'DAMPED_TRACK', t, 'TRACK_Y', f0, f1, E)
            _track(P[b], 'LOCKED_TRACK', cam, face, f0, f1, E, lock='LOCK_Y')
        _track(P["hand." + side], 'DAMPED_TRACK', cam, 'TRACK_NEGATIVE_Y', f0, f1, E)      # the flat hand faces the lens (its own -y), its in-picture turn kept
    if not flat and near is None:                      # STEP 2 r3: the fist drawn just in front of the thing: only the HAND moves toward the lens (the arm reaches the true spot, no extra stretch)
        hb = P["hand." + side]
        for f in range(f0 - ei - 1, last + eo + 2):
            sc.frame_set(f); W, C = spot(min(max(f, f0), last)); sc.frame_set(f)
            u_ = 1.0 if f0 <= f <= last else max(0.0, (f - (f0 - ei)) / ei if f < f0 else (last + eo - f) / eo)
            d = (_near_surface(target, W, C, r_hand) - W) * (u_ * u_ * (3 - 2 * u_))
            fb = P["forearm." + side]; Mp = A.matrix_world.to_3x3() @ (fb.matrix @ fb.bone.matrix_local.inverted() @ hb.bone.matrix_local).to_3x3()      # the hand's rest frame under its posed parent (its location acts there, before its constraints)
            hb.location = Mp.inverted() @ d if d.length > 1e-6 else Vector(); hb.keyframe_insert("location", frame=f)
    sc.frame_set(f_now)
    miss = gap_px(card, side, target, at, [f for f in range(f0, last + 1) if f not in far])      # out-of-reach frames are reported apart: no solver can fix those
    if far: print(f"NOTE reach {card.name} {side}: out of reach on {len(far)} frames ({far[0]}-{far[-1]}): move the person or the thing")
    if slid: print(f"NOTE reach {card.name} {side}: the spot is past his arm in depth on {len(slid)} frames: the hand meets it in the picture {min(slid.values())}-{max(slid.values())} cm nearer/further than the thing (move him or it to make it real)")
    if stretched: print(f"NOTE reach {card.name} {side}: the arm stretched on {len(stretched)} frames, up to {max(stretched.values())} x")
    if pen: print(f"NOTE reach {card.name} {side}: no elbow kept the arm out of his body on {len(pen)} frames (deepest {max(pen.values())}): move the target")
    print(f"NOTE reach {card.name} {side} on {target.name}: largest gap {miss:.1f} px on the frames in reach")
    return dict(miss_px=miss, far=far, slid=slid, stretched=stretched, ease_in=ei, ease_out=eo, pen=pen)


# ---------------------------------------------------------------- FEET ON THINGS (2026-12-01, the bazooka s12 climb: IL.plant only
# plants on flat ground; hand-keyed foot targets slid 3 cm a frame). ADDED ONLY: nothing above changed.
def _foot_chain(card, side, f_test):
    """one IK chain per foot (made on the first call, reused by every later reach_foot on that foot): an empty the ankle
    goes to, a knee pole, the IK (twist locked, pole angle measured face-on like ik_legs) and the foot kept flat"""
    feet = getattr(card, "ik_feet", None)
    if feet is None: feet = card.ik_feet = {}
    if side in feet: return feet[side]
    tg, pl = _empty(f"footreach.{card.name}.{side}"), _empty(f"kneereach.{card.name}.{side}")
    feet[side] = dict(tg=tg, pl=pl, con=None, f_on=None, spans=[])
    return feet[side]


def reach_foot(card, side, target, f0, f1=None, at=(0.0, 0.0, 0.0), ease=5, lift=0.10, sole=None, stretch=1.15, release=None):
    """the FOOT on `target`'s spot `at` (its own space, e.g. a rung or a floor mark) from f0 to f1 (None = to the shot's
    end), like reach() drives a hand: it leaves where the foot is `ease` frames before f0 (the FK foot, or where an
    earlier reach_foot on this foot holds it), travels on an eased arc (up `lift` m, and back off the target 40 % of
    that so the toes clear a rung), lands on f0 and stays PLANTED on the spot (re-keyed from the target every frame, so
    it rides a moving target with zero slide) until the next reach_foot on this foot takes it, or `release` frames after
    f1 it fades back to FK. The knee pole sits forward of the hip-foot line toward the target, never behind his heading
    (2026-12-04: a foot behind the hips bent the knee BACKWARD; ANIM_KIT.md 4) (knees bend toward the
    ladder / the step), so the leg folds at the knee. The spot is where the SOLE goes: the ankle is put `sole` m above it
    (None = his ankle height when standing, measured). No stretch is keyed: a spot past the leg is REPORTED (stretch =
    hip-to-ankle / leg length); past `stretch` (1.15) the frames are listed as refused: lower the hips / move the spot.
    -> dict(miss_px, miss_cm (hold frames), slide_cm (the most the ankle moves on the target a frame, held frames),
    stretch (the largest need), refused=[frames past `stretch`], travel=(start, f0)).
    Call it AFTER the body's root / dip keys and turns (it reads the hips), before moves.finish."""
    import ik_legs as IL
    M.rig(card); sc = bpy.context.scene; cam = sc.camera; A = card.arm; P = A.pose.bones; f_now = sc.frame_current
    last = f1 if f1 is not None else sc.frame_end + 6; a0 = f0 - ease
    ch = _foot_chain(card, side, f0); tg, pl = ch["tg"], ch["pl"]
    k = card.root.matrix_world.to_scale()[0]; L = sum(P[b].bone.length for b in ("thigh." + side, "shin." + side)) * k
    if sole is None:
        sole = getattr(card, "ik_sole", None)
        if sole is None:                                 # his ankle above his ground on a frame before any foot IK (the FK stand)
            fr = ch["f_on"] if ch["f_on"] is not None else a0
            sc.frame_set(min(fr, a0)); rt = card.root.matrix_world      # stage.actor: root z = ground - card.sole x its scale
            sole = card.ik_sole = IL.ankle(card, side).z - (rt.translation.z + getattr(card, "sole", 0.0) * rt.to_scale()[0])
    up = Vector((0, 0, sole))
    def spot(f):
        sc.frame_set(f); return target.matrix_world @ Vector(at) + up
    sc.frame_set(a0)                                     # where the foot is now: the earlier hold (evaluated) or the FK foot
    S0 = IL.ankle(card, side).copy()
    first = ch["con"] is None; WS = {}
    for f in range(a0, last + 1):
        W = spot(f)
        if f < f0:
            u = (f - a0) / max(1, ease); s_ = u * u * (3 - 2 * u)
            off = W - S0; off.z = 0.0; back = -off.normalized() * 0.4 * lift if off.length > 1e-4 else Vector()
            W = S0.lerp(W, s_) + (Vector((0, 0, lift)) + back) * math.sin(math.pi * s_)
        tg.location = W; tg.keyframe_insert("location", frame=f); WS[f] = W.copy()
    for f in range(a0, last + 1):                        # the knee pole: forward of the hip-foot line, toward the target
        sc.frame_set(f); hip = A.matrix_world @ P["thigh." + side].head; W = WS[f]
        R = card.root.matrix_world.to_3x3().normalized(); ang = math.radians(A["turn"]); face = (R @ Vector((math.sin(ang), -math.cos(ang), 0))).normalized()
        to = W - hip; to.z = 0.0; fw = (to.normalized() * 0.7 + face * 0.3).normalized() if to.length > 0.05 else face
        if fw.dot(face) < 0.3:                           # 2026-12-04 (user "the legs are still wonky"): a foot BEHIND the hips (trail leg, crouch, stepping down) aimed the pole backward and bent the knee BACKWARD (kit bench 146-176 deg off his heading); a knee bends only the way he faces: keep the sideways part, never the backward part
            sd = to.normalized() - face * to.normalized().dot(face) if to.length > 0.05 else Vector()
            fw = (face + 0.5 * sd).normalized()
        pl.location = (hip + W) / 2 + fw * L; pl.keyframe_insert("location", frame=f)
    if first:
        c = IL._chain(card, "shin." + side, tg, pl, f0); ch["con"] = c
        r = P["foot." + side].constraints.new('COPY_ROTATION'); r.target, r.subtarget = A, "root"; ch["rot"] = r
        for con in (c, r):                               # on across the travel (it starts where the FK foot is: no pop)
            for f, val in ((a0 - 1, 0.0), (a0, 0.0), (f0, 1.0)): con.influence = val; con.keyframe_insert("influence", frame=f)
        ch["f_on"] = a0
    if release is not None and f1 is not None:
        for con in (ch["con"], ch["rot"]):
            for f, val in ((last, 1.0), (last + release, 0.0)): con.influence = val; con.keyframe_insert("influence", frame=f)
    ch["spans"].append((f0, last, target, at))
    sc.frame_set(f_now)
    r = foot_check(card, side, target, at, range(f0, min(last, sc.frame_end) + 1), sole=sole, most=stretch)
    print(f"NOTE reach_foot {card.name} {side} on {target.name} f{a0}->{f0}-{last}: miss {r['miss_px']:.1f} px / {r['miss_cm']:.1f} cm, "
          f"slide {r['slide_cm']:.2f} cm a frame, stretch {r['stretch']:.2f}" + (f" REFUSED past {stretch} on {len(r['refused'])} frames {r['refused'][:4]}: lower the hips or move the spot" if r["refused"] else ""))
    r["travel"] = (a0, f0); return r


def foot_check(card, side, target, at, frames, sole=None, most=1.15):
    """the proof for a planted foot, measured again at any time (call it after moves.finish too):
    -> dict(miss_px, miss_cm: the largest ankle-to-spot gap; slide_cm: the most the ankle moves ON the target in a frame;
    stretch: the largest hip-to-spot / leg length; refused: frames past `most`)"""
    import ik_legs as IL
    sc = bpy.context.scene; cam = sc.camera; rx, ry = _px(sc); A = card.arm; P = A.pose.bones; f_now = sc.frame_current
    sole = getattr(card, "ik_sole", 0.0) if sole is None else sole
    L = sum(P[b].bone.length for b in ("thigh." + side, "shin." + side)) * card.root.matrix_world.to_scale()[0]
    mpx = mcm = sl = st = 0.0; prev = None; bad = []
    for f in frames:
        sc.frame_set(f); W = target.matrix_world @ Vector(at) + Vector((0, 0, sole)); a = IL.ankle(card, side)
        p, q = world_to_camera_view(sc, cam, W), world_to_camera_view(sc, cam, a)
        mpx = max(mpx, math.hypot((p.x - q.x) * rx, (p.y - q.y) * ry)); mcm = max(mcm, 100 * (a - W).length)
        loc = target.matrix_world.inverted() @ a
        if prev is not None: sl = max(sl, 100 * (loc - prev).length * target.matrix_world.to_scale()[0])
        prev = loc; need = (W - A.matrix_world @ P["thigh." + side].head).length / L; st = max(st, need)
        if need > most: bad.append(f)
    sc.frame_set(f_now); return dict(miss_px=mpx, miss_cm=mcm, slide_cm=sl, stretch=st, refused=bad)

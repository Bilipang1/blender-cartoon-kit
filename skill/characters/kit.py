"""THE ANIM KIT (ANIM_KIT.md is the manual; user 2026-12-04: "separate maths as well as one combined ... full prove that wont
mess when we update the characters"). Works on a character's ARMATURE object (card.arm, or a built timeline's
"s01|gunner.rig"), never on its meshes, so the old cast and the pack's new cast are measured and checked the same way.

    import kit
    kit.solve(card, f0, f1)   the combined solve, LAST in a shot: body fold, squash, head, arms (ANIM_KIT.md 3)
    kit.knees(arm, f0, f1)    -> {"backward": [...], "fast": [...]}   the knee + foot-speed gate
    kit.check(arm)            -> {"ok": bool, "missing": [...], "soft": bool}   the control contract
    kit.measure(arm)          -> {"leg": m, "arm": m, "hip_h": m, "body_h": m, "head_w": m, "scale": k}   sizes, measured
    kit.body_follows(arm, f0, f1) -> {"fails": [(f, side, thigh_deg, fold_deg)], "worst": ..., "frames": n}
         the BODY-FOLLOWS-LEGS gate: on a frame where a LOADED forward thigh (its foot stands on something) swings more than
         SWING deg from hanging straight down, the body must lean toward it by at least FOLLOW x the measured fold (real-life
         clips, board/body_ref/real/MEASURED.md: a knee lifted in the air leaves the body upright; it folds under the load). Seated frames (an NLA "sit" strip), jumps (a "jump" strip:
         the king tucks his legs under an upright, stretched body) and walks / runs (upright body) are left out.
Moves never type a size: they take shares of measure() (ANIM_KIT.md 5), so a taller / rounder character plays the same moves.
"""
import math
import bpy
from mathutils import Matrix, Vector

CONTROLS = ("root", "dip", "hips", "upper", "head", "shoulder.L", "shoulder.R",
            "arm.L", "forearm.L", "hand.L", "arm.R", "forearm.R", "hand.R",
            "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R")
SOFT = ("spine.0", "spine.1", "spine.2")          # soft.add() makes them: without them the body cannot fold, only tip
SWING, FOLLOW = 35.0, 0.6    # the gate: a LOADED forward thigh swung > 35 deg needs >= 0.6 x the measured fold (LOAD_K) toward it; real step-up f148-164 passes at 0.86-1.3 x
WALKISH = ("sit", "jump", "walk", "run")      # left out of the gate and the fold: a walk swings the thighs ~38 deg each way under an upright body
LOAD_V = 0.35                # m/s: a foot slower than this on its frame and both neighbours is ON something (carries weight); faster = in the air


def check(arm):
    """the control contract: every control the kit drives must exist (a character that lacks one is refused, by name)"""
    names = set(arm.pose.bones.keys())
    missing = [b for b in CONTROLS if b not in names]
    soft = all(b in names for b in SOFT)
    return {"ok": not missing, "missing": missing, "soft": soft,
            "note": "" if soft else "no spine.0-2 (soft.add not run): the body can only tip as one piece, never fold"}


def measure(arm):
    """sizes in metres, from the REST pose (bones' rest lengths and places x the armature's scale)"""
    k = arm.matrix_world.to_scale()[0]; B = arm.data.bones
    L = lambda *ns: sum(B[n].length for n in ns) * k
    leg = (L("thigh.L", "shin.L") + L("thigh.R", "shin.R")) / 2
    armlen = (L("arm.L", "forearm.L") + L("arm.R", "forearm.R")) / 2
    sole = min(B["foot.L"].tail_local.z, B["foot.R"].tail_local.z, B["foot.L"].head_local.z, B["foot.R"].head_local.z)
    hip_h = ((B["thigh.L"].head_local.z + B["thigh.R"].head_local.z) / 2 - sole) * k
    body_h = (B["head"].head_local.z - B["upper"].head_local.z) * k
    hw = []
    for o in arm.children_recursive:
        if o.type == "MESH" and o.parent_type == "BONE" and o.parent_bone == "head" and ".sh_" not in o.name and not any(w in o.name.lower() for w in ("hat", "brim", "helmet", "cap", "crown")):      # the head itself, not what sits on it
            if o.name.rsplit(".", 1)[-1] == "head" or o.name.endswith("|head"): hw.append(max(o.dimensions[0], o.dimensions[1]))      # the head drawing only (hair, tint, ink are wider)      # .dimensions already carries every scale (matrix_local x k counted the rig's scale twice: 0.98 m)
    return {"leg": round(leg, 3), "arm": round(armlen, 3), "hip_h": round(hip_h, 3), "body_h": round(body_h, 3),
            "head_w": round(max(hw), 3) if hw else None, "scale": round(k, 4)}


def _strip_at(arm, f, words):
    ad = arm.animation_data
    if not ad: return False
    for tr in ad.nla_tracks:
        for s in tr.strips:
            if s.frame_start <= f <= s.frame_end and any(w in s.name.lower() for w in words): return True
    return False


def _torso(arm):
    """the body's line in the world, bottom -> top: through the soft spine if there is one (it bends), else upper -> head"""
    P = arm.pose.bones; M = arm.matrix_world
    if all(b in P for b in SOFT): return M @ P["spine.0"].head, M @ P["spine.2"].tail
    return M @ P["upper"].head, M @ P["head"].head


def _heading(arm):
    """the way he really faces, in the world (horizontal unit): the card's "turn" (0 = the lens) on its own axes, as the
    shots key it (hook13: sin t . card-x - cos t . card-y). None if the rig has no turn (the self-check's bare armature)."""
    if "turn" not in arm.keys(): return None
    t = math.radians(float(arm["turn"])); M = arm.matrix_world
    X, Y = M.col[0].xyz.normalized(), M.col[1].xyz.normalized(); h = math.sin(t) * X - math.cos(t) * Y; h.z = 0.0
    return h.normalized() if h.length > 1e-6 else None


def _legs(arm, frames):
    """per frame: the hips (world), each thigh's swing from hanging (deg), its sideways direction, forward of his heading
    or not, and LOADED (its foot still on this frame and its neighbours: it stands on something) -> {f: {...}}"""
    sc = bpy.context.scene; P = arm.pose.bones; M = arm.matrix_world; R = {}; foot = {}
    for f in range(frames[0] - 1, frames[-1] + 2):
        sc.frame_set(f); foot[f] = {S: (M @ P["foot." + S].head).copy() for S in "LR"}
        if f not in frames: continue
        b0, b1 = _torso(arm); hd = _heading(arm); r = {"hip": _hip(arm).copy(), "torso": (b1 - b0).copy()}
        for S in "LR":
            th = (M @ P["thigh." + S].tail) - (M @ P["thigh." + S].head); d = Vector((th.x, th.y, 0.0))
            sw = math.degrees(th.angle(Vector((0, 0, -1)))) if th.length > 1e-6 else 0.0
            d = d.normalized() if d.length > 1e-6 else Vector((0, 0, 0))
            r[S] = {"swing": sw, "dir": d, "fwd": hd is None or d.dot(hd) >= 0.3}      # a TRAILING thigh (swung behind him) asks for no fold
        R[f] = r
    sp = {f: {S: (foot[f + 1][S] - foot[f - 1][S]).length * 15.0 for S in "LR"} for f in range(frames[0], frames[-1] + 1)}
    for f in frames:
        for S in "LR": R[f][S]["loaded"] = all(sp.get(g, sp[f])[S] < LOAD_V for g in (f - 1, f, f + 1))
    return R


def body_follows(arm, f0, f1, step=1):
    """MEASURED on real life (board/body_ref/real: stepup_stepdown f124-172 side view; Muybridge pl. 91): a thigh lifted in
    the AIR leaves the body upright (knee 105-110 deg up, body 5-9 deg); the body folds once that foot carries weight. So the
    gate asks a fold only over a LOADED forward thigh: >= FOLLOW x LOAD_K x (swing - FOLD_FROM)."""
    sc = bpy.context.scene; fails = []; n = 0; worst = None; keep = sc.frame_current
    fr = list(range(f0, f1 + 1, step)); L = _legs(arm, list(range(f0, f1 + 1)))
    for f in fr:
        if _strip_at(arm, f, WALKISH): continue
        n += 1; t = L[f]["torso"]
        for S in "LR":
            q = L[f][S]; swing, d = q["swing"], q["dir"]
            if swing <= SWING or not q["fwd"] or not q["loaded"] or d.length < 1e-6: continue
            fold = math.degrees(math.atan2(t.dot(d), max(1e-6, t.z)))          # the body's lean toward the side the thigh swings to
            need = FOLLOW * LOAD_K * (swing - FOLD_FROM)
            if fold < need:
                fails.append((f, S, round(swing, 1), round(fold, 1)))
                if worst is None or need - fold > worst[0]: worst = (round(need - fold, 1), f, S, round(swing, 1), round(fold, 1))
    sc.frame_set(keep)
    return {"frames": n, "fails": fails, "worst": worst and {"short_by_deg": worst[0], "frame": worst[1], "side": worst[2], "thigh": worst[3], "fold": worst[4]}}


def knees(arm, f0, f1, most=30.0, fast=0.15, ratio=3.5):
    """THE KNEE GATE (user 2026-12-04 "the legs are still wonky and weirdly moving"): a bent knee (> 15 deg) must point
    within `most` deg of where he faces (the bench had knees 146-176 deg BACKWARD wherever a foot was behind the hips), and
    no foot may move more than max(`fast` m, `ratio` x the hips) in a frame (a real swinging foot tops out near 3.3-3.5 x the walking
    speed; a 6-frame step-down snapped 0.2 m a frame while the hips moved 0.03).
    -> {"backward": [(f, side, deg)], "fast": [(f, side, m)]}"""
    sc = bpy.context.scene; P = arm.pose.bones; M = arm.matrix_world; keep = sc.frame_current; back, quick = [], []; prev = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); hd = _heading(arm); hp = _hip(arm).copy(); lim = max(fast, ratio * (hp - prev["hip"]).length) if "hip" in prev else fast; prev["hip"] = hp
        for S in "LR":
            h, k, a = M @ P["thigh." + S].head, M @ P["shin." + S].head, M @ P["foot." + S].head
            if S in prev and (a - prev[S]).length > lim: quick.append((f, S, round((a - prev[S]).length, 3)))
            prev[S] = a.copy()
            if hd is None or math.degrees((k - h).angle(a - k, 0.0)) < 15: continue
            ln = a - h; off = (k - h) - ln * ((k - h).dot(ln) / max(1e-9, ln.length_squared)); off.z = 0.0
            if off.length < 0.01: continue
            d = math.degrees(math.atan2(off.cross(hd).z, off.dot(hd)))
            if abs(d) > most: back.append((f, S, round(d)))
    sc.frame_set(keep)
    return {"backward": back, "fast": quick}


# ---------------------------------------------------------------- STEP 2: the fold + squash (ANIM_KIT.md 3)
# MEASURED 2026-12-04 (user "Measure now"; board/body_ref/real/MEASURED.md has every frame read). Body fold = the torso's
# lean from upright toward the thigh, in degrees, real person (no cartoon push: STYLE_K says how much more the look adds).
AIR_K = 0.05                 # thigh lifted in the AIR (foot moving): stepup_stepdown f128-140 knee 105-110 deg, body 5-9 deg (stance 5); Muybridge pl. 91 the same
LOAD_K, FOLD_FROM = 0.2, 12.0    # thigh whose foot STANDS on something, forward of him: 0.2 x (swing - 12): f148 thigh 105 -> 16 deg, f152 102 -> 18
RISE_K = 8.0                 # + 8 deg per m/s of the hips' vertical speed while a loaded thigh folds him (the drive up / the lowering):
                             #   step-up f156-164 hips rise 0.9-1.25 m/s, body 18-23; step-down (backward) f218-226 hips drop 0.6-0.7 m/s, body 14-22
FOLD_MAX = 60.0              # stand_to_sit (Endless Reference, 60 fps): seat-off 63 deg, the deepest fold measured
STYLE_K = 2.0                # the cartoon push on the measured fold: 2 x real (user 2026-12-04 "Do it": the posed body sheet reads clearly from ~45 deg; real life peaks 25)
ACC_K = 0.6                                          # PROVISIONAL (no walk start/stop clip yet): the lean into a speed change: 0.6 x atan(a / g)
TILT_K = 0.04                # over the standing leg: stepup_over back view f102-132, body <= 5 deg sideways at a 105 deg lifted thigh (rough, +-3 deg): the PELVIS shifts over the foot instead
SQ_V, SQ_A, SQ_MIN, SQ_MAX = 0.06, 0.03, 0.80, 1.14   # stretch 6 % per m/s of vertical speed, squash 3 % per m/s2 of upward pull (0.012 gave 0.91 on a landing: the ref king flattens far more)
G_ = 9.81
TRACE = {}                                           # the last solve's lean per frame: (picture deg, toward-lens deg, size)


def _smooth(vals, sigma=2.0):
    ks = [math.exp(-0.5 * (j / sigma) ** 2) for j in range(-6, 7)]; n = len(vals); out = []
    for i in range(n):
        w = s = 0.0
        for j, k in zip(range(-6, 7), ks):
            if 0 <= i + j < n: w += k; s += k * vals[i + j]
        out.append(s / w)
    return out


def _fc(arm, path, idx):
    ad = arm.animation_data; act = ad and ad.action
    if not act: return None
    for L in act.layers:
        for st in L.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path == path and fc.array_index == idx: return fc
    return None


def _keys_in(arm, path, idx, f0, f1):
    fc = _fc(arm, path, idx); return bool(fc and any(f0 <= k.co.x <= f1 for k in fc.keyframe_points))


def _hip(arm):
    P = arm.pose.bones; M = arm.matrix_world; return (M @ P["thigh.L"].head + M @ P["thigh.R"].head) / 2


def solve(card, f0, f1, fold=True, squash=True, cam=None):
    """THE COMBINED SOLVE (call it LAST in a shot file: after the turns, moves.finish, the foot plants and the reaches; it
    reads where the legs and the hips really are). Row 2-3: the body folds over a swung thigh, tips over the standing leg
    and leans into a change of speed, as ONE world lean per frame, converted to the lens's picture (soft.lean: in the
    picture + toward the lens) and ADDED to what the shot already keyed there. Row 4: squash/stretch from the hips' vertical
    speed and pull, only on frames the shot did not key a squash itself (moves.jump keys its own). Needs soft.add(card).
    -> {"fold_max": deg, "squash": (min, max), "skipped_squash": bool}"""
    arm = card.arm; sc = bpy.context.scene; cam = cam or sc.camera; P = arm.pose.bones; M = arm.matrix_world
    assert all(b in P for b in SOFT), "kit.solve needs soft.add(card) first (spine.0-2)"
    keep = sc.frame_current; F = list(range(f0 - 2, f1 + 3)); lean = {}; TRACE.clear()
    Lg = _legs(arm, F); hip = {f: Lg[f]["hip"] for f in F}                # pass 1: read the legs and the hips (before anything of ours)
    for f in F:
        v = Vector((0, 0, 0))
        if _strip_at(arm, f, WALKISH): lean[f] = v; continue             # a walk: no fold from its thighs (the speed lean below still runs)
        vz = abs(hip[min(f + 1, F[-1])].z - hip[max(f - 1, F[0])].z) * 15.0
        for S in "LR":
            q = Lg[f][S]
            if not fold or not q["fwd"] or q["swing"] <= FOLD_FROM: continue
            k = (LOAD_K * (q["swing"] - FOLD_FROM) + RISE_K * vz) if q["loaded"] else AIR_K * q["swing"]      # measured: the body folds over a foot that CARRIES him
            v += q["dir"] * min(FOLD_MAX, STYLE_K * k)
        sw = {S: Lg[f][S]["swing"] if Lg[f][S]["fwd"] else 0.0 for S in "LR"}
        lift, stand = ("L", "R") if sw["L"] > sw["R"] else ("R", "L")
        if fold and sw[lift] > 25:                                        # over the standing leg: tip toward the standing hip
            sc.frame_set(f); side = (M @ P["thigh." + stand].head) - (M @ P["thigh." + lift].head); side.z = 0.0
            if side.length > 1e-6: v += side.normalized() * TILT_K * sw[lift]
        if v.length > FOLD_MAX: v = v.normalized() * FOLD_MAX
        lean[f] = v
    for f in F[1:-1]:                                                    # the lean into a change of speed (the hips' horizontal pull)
        a = (hip[f + 1] - 2 * hip[f] + hip[f - 1]) * 900.0; a.z = 0.0
        if fold and a.length > 1e-6:
            acc = a.normalized() * ACC_K * math.degrees(math.atan(a.length / G_)); fv = lean[f]
            if fv.length > 1e-6:                                         # while a thigh folds him, the speed lean may not undo the fold (f22-23 of the bench: back 34 deg)
                u = fv.normalized(); back = acc.dot(u)
                if back < 0: acc = acc - u * (back - max(back, -0.3 * fv.length))
            lean[f] = fv + acc
    fr = list(range(f0, f1 + 1))
    lx = _smooth([lean[f].x for f in fr]); ly = _smooth([lean[f].y for f in fr])
    vz = {f: (hip[f + 1].z - hip[f - 1].z) * 15.0 for f in F[1:-1]}; az = {f: (hip[f + 1].z - 2 * hip[f].z + hip[f - 1].z) * 900.0 for f in F[1:-1]}
    sq = _smooth([max(SQ_MIN, min(SQ_MAX, (1 + SQ_V * abs(vz[f])) * (1 - SQ_A * max(0.0, az[f]) if vz[f] < 0.3 else 1.0))) for f in fr])
    own_sq = _keys_in(arm, "pose.bones[\"spine.0\"].scale", 1, f0, f1)
    CURVE = (0.6, 0.25, 0.15)                                            # the fold spread up the spine: a bean's curve (ref 20.5 s / 38.5 s), not a stiff tip at the hips
    base = {}
    for j in range(3):                                                   # what the shot keyed itself on each spine bone: kept, ours is added
        fz_, fx_ = _fc(arm, f'pose.bones["spine.{j}"].rotation_euler', 2), _fc(arm, f'pose.bones["spine.{j}"].rotation_euler', 0)
        base[j] = {f: ((fz_.evaluate(f) if fz_ else 0.0), (fx_.evaluate(f) if fx_ else 0.0)) for f in fr}
    big = 0.0; sp = P["spine.0"]
    for j in range(3): P[f"spine.{j}"].rotation_mode = "XYZ"
    for i, f in enumerate(fr):
        sc.frame_set(f); W = Vector((lx[i], ly[i], 0.0)); big = max(big, W.length)
        cm = cam.matrix_world; right = cm.col[0].xyz; right.z = 0.0; right.normalize()
        to_lens = cm.translation - hip[f]; to_lens.z = 0.0; to_lens.normalize()
        pic, tow = W.dot(right), W.dot(to_lens)                          # degrees: in the picture (+ right), toward the lens (+)
        TRACE[f] = (round(pic, 1), round(tow, 1), round(W.length, 1))
        for j, share in enumerate(CURVE):
            b = P[f"spine.{j}"]
            b.rotation_euler[2] = base[j][f][0] - math.radians(pic * share); b.keyframe_insert("rotation_euler", index=2, frame=f)
            b.rotation_euler[0] = base[j][f][1] + math.radians(tow * share); b.keyframe_insert("rotation_euler", index=0, frame=f)
        if squash and not own_sq:
            k = sq[i]; w = 1 / math.sqrt(k); sp.scale = (w, k, w); sp.keyframe_insert("scale", frame=f)
    hd = _head_follow(card, fr) if fold else 0.0
    sw = _arm_swing(card, fr) if fold else {}
    sc.frame_set(keep)
    return {"fold_max": round(big, 1), "squash": (round(min(sq), 3), round(max(sq), 3)), "skipped_squash": own_sq,
            "head_counter_max": round(hd, 1), "arm_swing_max": sw}


# ---------------------------------------------------------------- STEP 3: head + arms (ANIM_KIT.md 3; user 2026-12-04 "Yes")
HEAD_SHARE, HEAD_LAG = 0.5, 2          # the head tips HALF the body's bend (the eyes nearer level), 2 frames behind it (overlap)
ARM_ZETA = 0.35                        # the arm as a damped pendulum (its own measured length, gravity 9.81): damping ratio 0.35 = it swings past and settles in ~1 swing


def _record(arm, bone, frames):
    """the bone's pose matrix (armature space) on each frame BEFORE the kit keys it: every correction is set from this record,
    never on top of the last frame's key (a key holds to the next frame: corrections on top of it piled up, the head spun
    upside down and the arms flew up, bench r1 of step 3)"""
    sc = bpy.context.scene; out = {}
    for f in frames: sc.frame_set(f); out[f] = arm.pose.bones[bone].matrix.copy()
    return out


def _bake_rot(pb, rec, rot, f):
    """set the pose bone on f to its recorded pose turned by `rot` (armature space) about its own joint, and key it"""
    bpy.context.scene.frame_set(f); T = Matrix.Translation(rec.to_translation())
    pb.matrix = T @ rot.to_matrix().to_4x4() @ T.inverted() @ rec
    bpy.context.view_layer.update(); pb.keyframe_insert("rotation_euler" if pb.rotation_mode != "QUATERNION" else "rotation_quaternion", frame=f)


def _head_follow(card, fr):
    """the head rides the bent body (soft.add) and would tip all of it: turn it back so it tips HEAD_SHARE of the body's
    tilt as it was HEAD_LAG frames ago. Axis-free: the body's up line (spine.2) against the armature's up. -> max counter (deg)"""
    arm = card.arm; P = arm.pose.bones; sc = bpy.context.scene; up = Vector((0, 0, 1)); body = {}
    for f in range(fr[0] - HEAD_LAG, fr[-1] + 1):
        sc.frame_set(f); body[f] = (P["spine.2"].matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
    big = 0.0; rec = _record(arm, "head", fr)
    for f in fr:
        want = up.slerp(body[f - HEAD_LAG], HEAD_SHARE) if (body[f - HEAD_LAG] - up).length > 1e-6 else up
        rot = body[f].rotation_difference(want); big = max(big, math.degrees(rot.angle))
        _bake_rot(P["head"], rec[f], rot, f)
    return big


def _arm_swing(card, fr):
    """each FREE arm (no IK / constraint holding its hand on that frame) hangs as a damped pendulum from its shoulder: the
    shoulder's own acceleration (the body's moves, the kit's bend, the steps) swings it back and through, gravity brings it
    home. Length = the arm's measured length; no number belongs to one character. -> {side: max swing deg}"""
    arm = card.arm; P = arm.pose.bones; sc = bpy.context.scene; M = arm.matrix_world; R = M.to_3x3().normalized(); Ri = R.inverted()
    L = measure(arm)["arm"]; w0 = math.sqrt(9.81 / max(0.05, L)); out = {}
    for S in "LR":
        sh = {}
        for f in range(fr[0] - 1, fr[-1] + 2):
            sc.frame_set(f); sh[f] = (M @ P["arm." + S].head).copy()
        th, om, ang = Vector((0, 0)), Vector((0, 0)), {}
        for f in fr:                                     # small-angle pendulum in the horizontal plane, 8 substeps a frame
            a = (sh[f + 1] - 2 * sh[f] + sh[f - 1]) * 900.0; drive = Vector((-a.x, -a.y)) / L
            for _ in range(8):
                dt = 1 / 240.0; acc = drive - th * (w0 * w0) - om * (2 * ARM_ZETA * w0); om += acc * dt; th += om * dt
            ang[f] = th.copy()
        big = 0.0; rec = _record(arm, "arm." + S, fr)
        for f in fr:
            sc.frame_set(f)
            if any(c.influence > 0.01 and not c.mute for b in ("arm." + S, "forearm." + S, "hand." + S) for c in P[b].constraints): continue      # held by a reach: the shot's
            t = ang[f]; big = max(big, math.degrees(t.length))
            if t.length < 1e-4: continue
            hang = Vector((t.x, t.y, -1.0)).normalized()  # where the hand swings to (world), from straight down
            rot_w = Vector((0, 0, -1)).rotation_difference(hang); rot = (Ri @ rot_w.to_matrix() @ R).to_quaternion()      # into armature space
            _bake_rot(P["arm." + S], rec[f], rot, f)
        out[S] = round(big, 1)
    return out


if __name__ == "__main__":
    # self-check on a bare armature: a lifted thigh with an upright body must fail, a folded body must pass
    import sys
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    a = bpy.data.objects.new("t", bpy.data.armatures.new("t")); bpy.context.scene.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode="EDIT"); E = a.data.edit_bones
    def bone(n, h, t, p=None):
        b = E.new(n); b.head, b.tail = h, t; b.parent = E[p] if p else None
    for n in CONTROLS: bone(n, (0, 0, 1), (0, 0, 1.1))
    bone("thigh.L", (0.1, 0, 0.9), (0.1, 0, 0.5)); bone("thigh.R", (-0.1, 0, 0.9), (-0.1, 0, 0.5))
    E["upper"].head, E["upper"].tail = (0, 0, 0.9), (0, 0, 1.4); E["head"].head, E["head"].tail = (0, 0, 1.5), (0, 0, 1.8); E["head"].parent = E["upper"]
    bpy.ops.object.mode_set(mode="POSE")
    a.pose.bones["thigh.L"].rotation_mode = "XYZ"; a.pose.bones["thigh.L"].rotation_euler = (math.radians(-70), 0, 0)
    bpy.ops.object.mode_set(mode="OBJECT"); bpy.context.view_layer.update()
    r1 = body_follows(a, 1, 1)
    a.pose.bones["upper"].rotation_mode = "XYZ"; r2 = None
    for sg in (1, -1):                                                   # fold the body over the lifted thigh (whichever way it swung)
        a.pose.bones["upper"].rotation_euler = (math.radians(45 * sg), 0, 0); bpy.context.view_layer.update()
        r = body_follows(a, 1, 1)
        if not r["fails"]: r2 = r
    r2 = r2 or r
    print("SELFCHECK upright:", r1["fails"], " folded:", r2["fails"], " check:", check(a)["ok"])
    assert r1["fails"] and not r2["fails"], (r1, r2)
    print("KIT_SELFCHECK_OK")


# ---------------------------------------------------------------- ARMS FOLLOW THE BENT BODY (user 2026-12-04 on pee-gun s01:
# "the hands are getting disconnected from the shoulder during the climb"). ik.reach pins each arm to a shoulder empty it keyed
# BEFORE kit.solve bent the spine, so the drawn shoulder leaned away from the arm. Call it right AFTER kit.solve.
def follow_reaches(arm, who, f0, f1, hang=None, fade=8):
    """moves every ik.reach of `who` (its shoulder./elbow./reach. empties, found by NAME) with the kit's bend: per frame the
    shoulder bone's place with the kit's bend, minus the spine posed upright = the bend's push. The shoulder empty takes all of it;
    a HANGING hand (frames in `hang` = (a, b)) and its elbow take it too, faded out over `fade` frames after b; a hand held ON
    a thing (a grip, his fly) stays where it is (its elbow takes half). -> {side: max push in m}"""
    sc = bpy.context.scene; P = arm.pose.bones; M = arm.matrix_world; keep = sc.frame_current
    def at(f, upright):
        sc.frame_set(f)
        if upright:                                                     # muting the keys does nothing in 5.x layered actions: pose the spine upright for this one evaluation
            for j in range(3): P[f"spine.{j}"].rotation_euler = (0.0, 0.0, 0.0); P[f"spine.{j}"].scale = (1.0, 1.0, 1.0)
        bpy.context.view_layer.update()
        return {S: (M @ P["shoulder." + S].head).copy() for S in "LR"}
    push = {}
    for f in range(f0, f1 + 1):
        a_, b_ = at(f, False), at(f, True); push[f] = {S: a_[S] - b_[S] for S in "LR"}
    def w_hang(f):
        if not hang or f < hang[0]: return 0.0
        if f <= hang[1]: return 1.0
        return max(0.0, 1.0 - (f - hang[1]) / float(fade))
    out = {}
    for S in "LR":
        objs = {k: [o for o in bpy.data.objects if o.name.split("|")[-1].startswith(f"{k}.{who}.{S}.")] for k in ("shoulder", "elbow", "reach")}
        big = 0.0
        for k, w_ in (("shoulder", lambda f: 1.0), ("elbow", lambda f: max(0.5, w_hang(f))), ("reach", w_hang)):
            for o in objs[k]:
                for f in range(f0, f1 + 1):
                    sc.frame_set(f); d = push[f][S] * w_(f)
                    if d.length < 1e-5: continue
                    o.location = o.matrix_world.translation + d if o.parent is None else o.location; o.keyframe_insert("location", frame=f)
                    big = max(big, d.length)
        out[S] = round(big, 3)
    sc.frame_set(keep)
    return out

"""FIXED FEET AND WALKS on top of the locked motion pack (step 1 of the 2026-11-29 round, films/_iktest/PROGRESS.md).
motions.py stays as it is (read-only); every call here keeps its signature where it can and adds the fix.

    import moves
    # (2026-12-04) the swing foot is eased by _swing_ease (peak 1.67 x its average, a real foot's; ANIM_KIT.md 4)
    moves.walk(c, 12, 72, toward=90, travel=True)     # M.walk with the true leg length (no floating foot), a straight
                                                      # leg on the first / last frame (no knee snap), a readable step
                                                      # toward / away from the lens (more lift, shins kept off edge-on)
    moves.face_to(c, f, 200)                          # wrapped to -180..180 (the rig clamps there: 200 held at 180)
    moves.pose(c, "crouch", 250, 284, toward=0)       # eased in / out over 6 frames, feet planted by IK, breathing hold
    moves.move_arm(c, "L", "point", 244, hand="point")   # M.move_arm + a moving hold until the next move (finish())
    ... key every turn (face_to / spin / film.faces) ...
    moves.turn_steps(c, 72, 80)                       # AFTER the turn keys: small real steps, feet planted between them
    moves.finish(c, N)                                # LAST (before blinks): the planted spans + the arm holds

The fixes, measured on films/_iktest/matrix (check.py + report.py, before -> after in films/_iktest/steps/step1/NUMBERS.md).
"""
import math
import bpy
from mathutils import Matrix, Vector
import motions as M
import ik_legs as IL

sm = M.sm


def _swing(a, A, cap):
    """M._swing with the lean toward / away from the lens capped at `cap` rad: a flat limb leaned further goes edge-on"""
    from mathutils import Euler
    x = -math.asin(max(-1.0, min(1.0, math.sin(a) * math.cos(A))))
    return Euler((cap * math.tanh(x / cap), 0.0, -math.atan2(math.sin(a) * math.sin(A), math.cos(a))), 'XYZ')


RAMP = 0.4


def _swing_ease(q, r=RAMP):
    """where the swinging foot is (0..1 of its step) at q (0..1 of the swing): eased in over r, a steady middle, eased out over
    r (cosine ramps: zero speed at lift-off and landing, so nothing slides). Peak = 1 / (1 - r) x the average speed: 1.67 at
    r 0.4 (user 2026-12-04 "Yes" to fixing the walk: the old q - sin(2 pi q) / 2 pi peaked at 2 x = ~6 m/s at a 1.5 m/s walk,
    0.2 m a frame; a real swinging foot tops out near 3.3 x the walking speed, ~5 m/s)"""
    q = min(1.0, max(0.0, q)); p = 1.0 / (1.0 - r)
    if q < r: u = q / r; return p * r * (u - math.sin(math.pi * u) / math.pi) / 2
    if q > 1 - r: return 1.0 - _swing_ease(1.0 - q, r)
    return p * r / 2 + p * (q - r)


def _walk_path(stride, lift, bob, lean, rock, stand, facing, X, blend):
    """motions._walk_path with three changes (marked FIX)"""
    N, E = len(X) - 1, max(X[-1], 1e-6)
    Dc0 = stride / stand; m = max(1, round(2 * E / Dc0)); m += 2 * E / m > 1.2 * Dc0; Dc = 2 * E / m
    st, lf, ph0 = Dc * stand, lift * min(1.0, Dc / Dc0), stand / 2
    ph1 = ph0 + E / Dc
    reach = lambda c: 1 - bob * math.cos(4 * math.pi * c) - math.sqrt((2 * M.WALK_L - 0.004) ** 2 - (st / 2 - st * c / stand) ** 2)
    sag = max(bob - 0.012, max(reach(stand * i / 40) for i in range(41)))
    hold = lambda k, off: min(max((k - off) * Dc, 0.0), E)
    PH = [ph0 + x / Dc for x in X]
    def at(s):                                           # the (fractional) frame where the phase reaches s
        for g in range(1, N + 1):
            if PH[g] >= s: return g - 1 + (s - PH[g - 1]) / max(1e-9, PH[g] - PH[g - 1])
        return float(N)
    def foot(ph, off, lf_, g=None):
        k = math.floor(ph + off); c = ph + off - k
        if c < stand: return hold(k, off), 0.0, -1.0
        s0, s1 = max(k - off + stand, ph0), min(k - off + 1, ph1)
        a, b = hold(k, off), hold(k + 1, off)
        if b - a < 1e-9 or s1 - s0 < 1e-9: return a, 0.0, -1.0
        q = min(1.0, max(0.0, (ph - s0) / (s1 - s0)))
        ga, gb = (at(s0), at(s1)) if g is not None else (0, 0)
        ql = q ** 0.75
        if gb - ga > 1.0:
            q = min(1.0, max(0.0, (g - ga) / (gb - ga)))      # STEP 2 r3b: the swing timed in FRAMES (lifts and lands on the same frames): by distance, the first step swung while the hips sped up, all of it in its last 2-3 frames (ankle 64 px in one frame, 6 frames into every walk); the last one the same slowing down
            ql = q ** 0.75 * (min(1.0, 2 * q) if abs(s0 - ph0) < 1e-9 else 1.0)      # the first step from a stand lifts eased (no toe-off push yet: 3/4 of the lift on frame 1 bent the knee 70 px in one frame); its landing as every step (eased at both ends the foot came down low under the heel-first roll: heel 2 cm in the ground)
        return a + (b - a) * _swing_ease(q), lf_ * math.sin(math.pi * ql) * (1.15 - 0.5 * q), (q if q < 1.0 else -1.0)
    def make(K):
        b = max(1, blend)
        for g in range(0, N + 1):
            A = math.radians(facing[g]); ca = abs(math.cos(A))
            w = sm(min(1.0, g / b, (N - g) / b)); ph = ph0 + X[g] / Dc
            L1 = 0.5                                     # FIX 1: the TRUE piece length (was (1 + 0.02 w) / 2: the drawn leg fell 2 % short, the standing foot floated 1.5-3 cm)
            gap = 0.004 * w                              # FIX 2: the knee-lock margin grows with the walk: on a stand (w 0) the leg is the straight rest leg, no 5 deg knee snap on the first frame
            lfx = lf * (1 + 0.35 * ca * ca)              # FIX 3: toward / away from the lens the step shows as lift: up to 1.35 x (1.7 x threw the knee 12 cm a frame)
            feet = {S: foot(ph, off, lfx, g) for S, off in (("L", 0.0), ("R", 0.5))}
            dip = w * (sag + bob * math.cos(4 * math.pi * ph))
            for S, (p, h, _) in feet.items(): dip = max(dip, 1 - h - math.sqrt(max(0.0, (2 * L1 - gap) ** 2 - (p - X[g]) ** 2)))
            for S, (p, h, qs) in feet.items():
                fwd = p - X[g]; drop = 1.0 - dip - h; d = min(math.hypot(fwd, drop), 2 * L1 - 1e-6); beta = math.atan2(fwd, drop); k = math.acos(d / (2 * L1))
                cap = math.radians(62)                   # FIX 3: a leg piece never leans more than 62 deg toward / away from the lens (face-on >= 0.47)
                thigh, shin = _swing(beta + k, A, cap).to_matrix(), _swing(beta - k, A, cap).to_matrix()
                K("thigh." + S, g + 1, eul=thigh.to_euler('XYZ')); K("shin." + S, g + 1, eul=(thigh.inverted() @ shin).to_euler('XYZ'))
                q_ = qs                                  # STEP 2 r3b: the roll on the swing's own (frame-timed) clock, so toe-off and heel-first line up with the lift and the landing
                roll = w * (28 * math.sin(math.pi * min(1.0, q_ / 0.45)) if 0 <= q_ < 0.45 else -18 * math.sin(math.pi * (q_ - 0.45) / 0.55) if q_ >= 0.45 else 0.0)      # ROUND 3: toe-off (toe down as it leaves), then heel first (toe up) before it lands; flat while it stands
                E = _swing(math.radians(roll), A, math.radians(80)).to_matrix()
                K("foot." + S, g + 1, eul=((M.SEG_AXES @ shin @ M.SEG_AXES.inverted()).inverted() @ (M.SEG_AXES @ E @ M.SEG_AXES.inverted())).to_euler('XYZ'))
                sw = w * math.cos(2 * math.pi * ((ph + (0.0 if S == "L" else 0.5)) % 1.0 - 0.1))
                arm = M._swing(-math.radians(18 * sw), A).to_matrix(); fore = M._swing(math.radians(w * 8 + 8 * max(0.0, sw) - 18 * sw), A).to_matrix()
                K("arm." + S, g + 1, eul=arm.to_euler('XYZ')); K("forearm." + S, g + 1, eul=(arm.inverted() @ fore).to_euler('XYZ'))
            K("dip", g + 1, loc=(0.0, 0.0, -dip)); K("upper", g + 1, rot=w * (-rock * math.sin(2 * math.pi * ph) * math.cos(A) + lean * math.sin(A)))
            K("head", g + 1, rot=w * 1.6 * math.sin(2 * math.pi * (ph - 0.07)))
            K("face", g + 1, loc=(0.0, 0.0, -w * 0.4 * math.cos(4 * math.pi * (ph - 0.05)) * 0.09 * M.HEAD_H))
        return 1
    return make


def walk(card, f0, f1, kind="walk", toward=0.0, travel=False, blend=6):
    """M.walk with the fixed step (FIX 1-3 above). Same arguments, same root travel, same strip."""
    real = M._walk_path
    M._walk_path = _walk_path                            # M.walk builds its action through M._walk_path: lend it ours for this one call
    try: return M.walk(card, f0, f1, kind, toward, travel, blend)
    finally: M._walk_path = real


def _breath_legs(N, f_in):
    """the breath in the KNEES: the hips go down and up 1 % of the height (0.022 leg lengths) and the knees bend just
    enough (the pack's own rule: the hips drop exactly what the bent pieces lose), so the leg tops never slide in or
    out of the body (the pack's breathe moved the body over tucked legs: the leg tops slid about 1.7 cm each way)"""
    def make(K):
        for g in range(N + 1):
            amp = 0.003 if _legs3d() else 0.022          # 3D legs are straight: 2.2 % of a leg bent the knees 22 deg (bazooka s07 note 11, measured); 0.3 % ~ 5 deg
            fade = sm(min(1.0, g / f_in, (N - g) / f_in)); d = fade * amp * (1 - math.cos(2 * math.pi * g / 96)) / 2
            k = math.acos(1 - d)
            for S in "LR":
                th, sh = M._swing(k, 0.0).to_matrix(), M._swing(-k, 0.0).to_matrix()
                K("thigh." + S, g + 1, eul=th.to_euler('XYZ')); K("shin." + S, g + 1, eul=(th.inverted() @ sh).to_euler('XYZ'))
                K("foot." + S, g + 1, eul=(M.SEG_AXES @ sh @ M.SEG_AXES.inverted()).inverted().to_euler('XYZ'))
            down = lambda m: (m @ Vector((0.0, 1.0, 0.0))).y
            K("dip", g + 1, loc=(1 - down(th), 1 - down(sh), 0.0))
        return 1
    return make


def idle(card, f0, f1, blend=8):
    """M.idle without the body riding over the legs: the head drift as before, the breath taken by the knees"""
    M.rig(card); M.play(card, "head_drift", f0, until=f1, blend=blend)
    act = M._new_action(f"breath_{card.name}_{f0}", f"Breath in the knees f{f0}-{f1}.", _breath_legs(f1 - f0, blend), False)
    M.play(card, act.name, f0)


def face_to(card, frame, angle):
    """M.face_to wrapped to -180..180 (the rig's `turn` is clamped there: a key of 200 was held at 180, in the back view)"""
    M.face_to(card, frame, (angle + 180.0) % 360.0 - 180.0)


def turn(card, f0, f1, a0, a1):
    """an eased turn from a0 to a1 degrees (either may pass 180: keyed every frame, wrapped)"""
    for f in range(f0, f1 + 1):
        u = sm((f - f0) / max(1, f1 - f0)); face_to(card, f, a0 + (a1 - a0) * u)


def look(card, frame, deg):
    """HEAD-ONLY TURN (user 2026-12-04 on pee-gun s01: "no need to turn the body here just turn his head"): keys
    card.arm["look"] (degrees, 0 = none), ADDED to `turn` in the face drivers only (the face's slide + narrowing, the
    rig's head rule H unchanged); body, arms, legs and hands keep `turn` = his real heading. Head angle = turn + look
    (lens-relative, like face_to). Wires the drivers once per rig (motions.py untouched)."""
    import re
    arm = card.arm
    if "look" not in arm:
        arm["look"] = 0.0
        for path, i in (('pose.bones["face"].location', 0), ('pose.bones["face"].scale', 0)):
            fc = arm.animation_data.drivers.find(path, index=i)
            if fc is None: continue
            d = fc.driver; v = d.variables.new(); v.name, v.type = "lk", "SINGLE_PROP"
            v.targets[0].id, v.targets[0].data_path = arm, '["look"]'
            d.expression = re.sub(r"\ba\b", "(a + lk)", d.expression)
    arm["look"] = float(deg); arm.keyframe_insert('["look"]', frame=frame)


# ---------------- planted spans: turns on the spot, poses (run by finish(), after every turn key) ----------------
def _plans(card):
    if not hasattr(card, "mv_plans"): card.mv_plans, card.mv_arms, card.mv_poses, card.mv_waves = [], {"L": [], "R": []}, {"L": [], "R": []}, []
    return card.mv_plans


def turn_steps(card, f0, f1, lift=0.12):
    """the turn keyed over f0..f1 (face_to / spin) gets real steps: the feet stay planted, one foot then the other
    steps to where it stands after the turn (a step per foot every 100 deg). Runs in finish()."""
    _plans(card).append(("turn", f0, f1, lift))


def _legs3d():
    try:
        import legs3d; return legs3d.ON
    except ImportError: return False


def _swing3d(a, A):
    """a limb piece swung `a` rad forward about ONE real hinge, horizontal and across his facing A (0 = the lens): the
    bone's local X is the hinge when he faces the lens, its local Z when side-on (motions._swing's two parts), so the hinge
    is (cos A, 0, sin A) in the bone's frame. For real 3D legs only; the flat legs keep motions._swing."""
    return Matrix.Rotation(-a, 3, Vector((math.cos(A), 0.0, math.sin(A)))).to_euler('XYZ')


def _pose_w(name, facing, ws):
    """motions._pose with every angle times w (one w a frame): the hips come down by exactly what THESE bent pieces
    lose on every frame, so the feet stay on the ground through the whole ease (the NLA blend mixed the leg turns and
    the hips' drop linearly, out of step: the feet sank 7-11 cm)"""
    A = math.radians(facing); q0 = M.POSES[name][1]
    if _legs3d() and name == "crouch":                    # a REAL crouch for 3D legs: thigh 75 deg forward, shin leaning 20 deg (knee over the toes); the pack's 65/-65 laid the shin flat behind the knee: a grasshopper leg, "bends the wrong way" (user 2026-12-01)
        q0 = dict(q0, thigh=27.5, shin=27.5, knee=47.5)
    def make(K):
        for g, w in enumerate(ws):
            q = {k: (v * w if isinstance(v, (int, float)) else v) for k, v in q0.items()}
            k = math.radians(q.get("knee", 0)); t, sh = math.radians(q.get("thigh", 0)) + k, math.radians(q.get("shin", 0)) - k
            ap = q.get("apart", 0); so = q.get("shin_out", ap) - q.get("cross", 0) * abs(math.cos(A))
            if _legs3d():                                # REAL 3D legs (legs3d.ON): ONE hinge across his facing, no sideways spread (the flat-drawing split into lean + in-picture turn, plus the spread, made a "C" from the side: user 2026-12-01)
                ap = so = 0.0 if name in ("crouch", "bend") else ap
            sw = _swing3d if _legs3d() else M._swing
            for S, out in (("L", 1), ("R", -1)):
                thigh = M.Matrix.Rotation(math.radians(out * ap), 3, 'Z') @ sw(t, A).to_matrix()
                shin = M.Matrix.Rotation(math.radians(out * so), 3, 'Z') @ sw(sh, A).to_matrix()
                K("thigh." + S, g + 1, eul=thigh.to_euler('XYZ')); K("shin." + S, g + 1, eul=(thigh.inverted() @ shin).to_euler('XYZ'))
                K("foot." + S, g + 1, eul=(M.SEG_AXES @ shin @ M.SEG_AXES.inverted()).inverted().to_euler('XYZ'))
            down = lambda m: (m @ Vector((0.0, 1.0, 0.0))).y
            K("dip", g + 1, loc=(1 - down(thigh), 1 - down(shin), 0.0)); K("upper", g + 1, rot=q.get("tilt", 0) + q.get("lean", 0) * math.sin(A))      # (2026-12-01: a flip of this sign for 3D legs tipped the crouching body BACKWARD: head x 730 left of hip 782, knee 839; measured)
        return 1
    return make


def pose(card, name, f0, f1, toward=0.0, ease=9):
    """the body pose eased in over `ease` frames and out over `ease` (smooth in-out on every angle, a key a frame, no
    NLA blend), the feet kept on the ground on every frame, breathing + head drift in the hold. The standing poses
    (crouch, bend, knock, lean_left / lean_right); sit, jump, lie stay M.pose."""
    M.rig(card)
    ws = [sm(min(1.0, (f - f0) / ease, (f1 - f) / ease)) for f in range(f0, f1 + 1)]
    act = M._new_action(f"{name}_{toward:g}_{f0}", f"Pose {name}, eased, f{f0}-{f1}.", _pose_w(name, toward, ws), False)
    M.play(card, act.name, f0)
    M.play(card, "head_drift", f0 + ease - 2, until=f1 - ease + 2, blend=8)      # the hold drifts: never a frozen frame (round 3: no pack breathe, it slid the body over the leg tops)
    u = card.arm.pose.bones["upper"]                     # the breath as the chest rising from the hips (a scale about the leg joint): the joint never moves
    for f in range(f0 + ease, f1 - ease + 1, 4):
        u.scale[2] = 1 + 0.02 * math.sin(2 * math.pi * (f - f0 - ease) / 96) * min(1.0, (f - f0 - ease) / 8, (f1 - ease - f) / 8); u.keyframe_insert("scale", index=2, frame=f)
    card.poses = getattr(card, "poses", []) + [(f0, f1, name, 0)]
    if _legs3d() and name in ("crouch", "bend"):          # 3D legs: the feet held where they stand by the leg IK, knees solved toward his facing (finish() runs it)
        _plans(card).append(("plant", f0, f1, None))


def _out_sign(card, S, f, bone="arm."):
    """+1 if a + turn of the bone (arm / thigh) about its own z swings its end OUT from the body in the picture on frame f, else -1"""
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update(); P = card.arm.pose.bones; pb = P[bone + S]
    ax = ((pb.matrix @ pb.matrix_basis.inverted()).to_3x3() @ Vector((0, 0, 1))).normalized(); v = pb.tail - pb.head
    side = 1.0 if pb.head.x >= P["upper"].head.x else -1.0
    return 1.0 if side * (Matrix.Rotation(0.05, 3, ax) @ v).x > side * v.x else -1.0


def jump(card, f0, height=0.35, crouch=0.6, antic=8, settle=8, push=3, land=4):
    """A HOP ON THE SPOT with the animation basics (user 2026-11-29: "his legs barely bent ... anticipation and the
    other principles"). The test bed's hop only lifted the whole card: straight legs, no wind-up, a soft-in-soft-out
    float. Now, from f0 (feet planted, knees bending the way he faces):
      anticipation  `antic` frames: he sinks into a crouch (`crouch` x the crouch pose), body squashes, arms swing back/in
      push-off      2 frames: legs straighten fast, body stretches, arms whip up and out (they lead the body)
      air           a real fall arc for `height` metres (slow at the top, fast at both ends), a light tuck of the legs,
                    the stretch eases to round at the top and stretches a little falling; the forearms trail the arms
      landing       3 frames: a deep knee bend soaks it up, the body squashes, arms out for balance
      settle        `settle` frames: up with a small overshoot (stretch), then still
    -> the last frame. Uses pose weights (_pose_w: the feet stay on the ground while crouched), soft.squash (if
    soft.add() was run), the root's height and additive arm keys."""
    M.rig(card); g = 9.81; k = card.root.matrix_world.to_scale()[0]
    air = max(8, round(2 * math.sqrt(2 * height / g) * bpy.context.scene.render.fps))
    t1 = f0 + antic; t2 = t1 + push; t3 = t2 + air; t4 = t3 + land; end = t4 + settle
    ease_in = lambda u: sm(u) ** 0.8
    def cw(f):                                           # crouch weight
        if f <= t1: return crouch * sm((f - f0) / antic)
        if f <= t2: return crouch * (1 - sm((f - t1) / push))
        if f <= t3: return 0.0                           # the air tuck is the in-picture one below (this pose bends toward the lens: unseen from the front, and its hip drop kept the feet down)
        if f <= t4: return (crouch + 0.15) * sm((f - t3) / land)                 # the landing bends deeper than the wind-up
        u = (f - t4) / settle; return (crouch + 0.15) * (1 - sm(u)) - 0.06 * math.sin(math.pi * min(1.0, u * 1.4)) * (1 - u)
    ws = [max(0.0, cw(f)) for f in range(f0, end + 1)]
    act = M._new_action(f"jump_{card.name}_{f0}", f"Hop f{f0}-{end}: anticipation, push, air, landing, settle.", _pose_w("crouch", _turn_at(card, f0), ws), False)
    M.play(card, act.name, f0)
    r = card.root; z0 = r.location.z
    for f in range(f0, end + 1):                         # the real fall arc (a parabola) between take-off and touch-down
        u = (f - t2) / air if t2 <= f <= t3 else (0.0 if f < t2 else 1.0)
        r.location.z = z0 + height * 4 * u * (1 - u); r.keyframe_insert("location", index=2, frame=f)
    if getattr(card, "soft", None):                      # squash and stretch on the body
        import soft
        for f, q in ((f0, 1.0), (t1 - 1, 0.87), (t1, 0.86), (t2, 1.12), (t2 + air // 2, 1.0), (t3 - 1, 1.06), (t3 + 2, 0.84),
                     (t4, 0.86), (t4 + settle // 2, 1.03), (end, 1.0)): soft.squash(card, f, q)
    sgn = {S: _out_sign(card, S, f0) for S in "LR"}; lsg = {S: _out_sign(card, S, f0, "thigh.") for S in "LR"}
    tuck = lambda f: math.radians(32) * math.sin(math.pi * min(1.0, max(0.0, (f - t2) / air))) ** 2 if t2 < f < t3 else 0.0      # STEP 2 r3c (bug hunt: "air f303-315 legs stay straight and dangle"): knees out to the sides, feet drawn up under the body, in the picture
    def arm_deg(f):                                      # + = out and up
        if f <= t1: return -12 * sm((f - f0) / antic)
        if f <= t2 + 2: return -12 + 52 * sm((f - t1) / (push + 2))         # the arms lead the push, over 5 frames
        if f <= t3: return 40 - 16 * sm((f - t2 - 2) / max(1, air - 2))
        if f <= t4: return 24 - 6 * sm((f - t3) / land)
        return 20 * (1 - sm((f - t4) / settle))
    def make(K):
        for f in range(f0, end + 1):
            for S in "LR":
                a = math.radians(arm_deg(f)) * sgn[S]; b = math.radians(arm_deg(f - 2) - arm_deg(f)) * sgn[S] * 0.5      # the forearm drags 2 frames behind
                K("arm." + S, f - f0 + 1, eul=(0.0, 0.0, a)); K("forearm." + S, f - f0 + 1, eul=(0.0, 0.0, b))
                K("thigh." + S, f - f0 + 1, eul=(0.0, 0.0, lsg[S] * tuck(f))); K("shin." + S, f - f0 + 1, eul=(0.0, 0.0, -2.0 * lsg[S] * tuck(f)))
        return 1
    act2 = M._new_action(f"jumparms_{card.name}_{f0}", "Arms in the hop: back, up, out for balance, settle.", make, False)
    M.play(card, act2.name, f0)
    card.poses = getattr(card, "poses", []) + [(f0, end, "jump", 0)]
    _plans(card); card.mv_plans += [("plant", f0, t2 - 1, "out"), ("plant", t3, end, "out")]      # knees out to the sides (a squat seen from the front)      # finish() pins both feet to the ground while crouched (wind-up, landing)
    return end


def move_arm(card, side, pose_, frame, dur=10, hand=None):
    """M.move_arm + a moving hold: from the settle to the next move the arm drifts (shoulder +-3 deg, elbow +-4 deg,
    slow), so a held gesture is never dead (finish() keys the last hold)"""
    _plans(card); card.mv_arms[side].append((frame, dur)); card.mv_poses[side].append((frame, dur, pose_)); M.move_arm(card, side, pose_, frame, dur, hand)


def wave(card, side, f0, f1, pose="one_up"):
    """M.wave, its arm marked as posed (the hang fix in finish() leaves a posed arm alone)"""
    _plans(card); card.mv_waves.append((side, f0, f1)); M.wave(card, side, f0, f1, pose)


def _arm_holds(card, N):
    P = card.arm.pose.bones
    for S, moves_ in card.mv_arms.items():
        for i, (f, dur) in enumerate(moves_):
            a = f + dur + 8; b = (moves_[i + 1][0] - 5) if i + 1 < len(moves_) else N
            if b - a < 8: continue
            for bone, amp, ph in (("arm." + S, 3.0, 0.0), ("forearm." + S, 4.0, 0.9)):
                fc = next(c for c in M.M_fcurves(card.arm) if c.data_path == f'pose.bones["{bone}"].rotation_euler' and c.array_index == 2)
                base = fc.evaluate(a)
                for g in range(a, b + 1, 5):
                    P[bone].rotation_euler[2] = base + math.radians(amp) * math.sin(2 * math.pi * (g - a) / 40 + ph) * min(1.0, (g - a) / 10, (b - g) / 10)
                    P[bone].keyframe_insert("rotation_euler", index=2, frame=g)


def _arm_hang(card, N, keep=0.2):
    """ROUND 3 (user: "the left hand (usually) is bent outside"): the drawn rest arm bends its elbow OUT, away from the
    body, on both sides (5.35 cm, the same on L and R). Facing the lens that reads as a relaxed arm; turned, the near
    arm (usually the left: most turns go to screen right) shows the elbow sticking out sideways. So the hanging arm
    straightens as he turns (the elbow bend times keep + (1 - keep) x cos, the hand kept under the shoulder), the same
    rule on both arms. A posed arm (move_arm to anything but rest, a wave) is left alone, with a 6-frame hand-over."""
    P = card.arm.pose.bones; posed = {"L": [], "R": []}
    for S, mv in card.mv_poses.items():
        for i, (f, dur, ps) in enumerate(mv):
            if ps != "rest": posed[S].append((f - 3, (mv[i + 1][0] + mv[i + 1][1] + 6) if i + 1 < len(mv) else N))
    for S, a, b in card.mv_waves: posed[S].append((a - 3, b + 6))
    def free(S, f):                                      # 1 = hanging, 0 = posed, eased over 6 frames
        w = 1.0
        for a, b in posed[S]: w = min(w, 1 - sm(min((f - a + 6) / 6, (b + 6 - f) / 6)))
        return w
    rel = {S: (card.limbs[S]["rest"][1] - card.limbs[S]["rest"][0] + math.pi) % (2 * math.pi) - math.pi for S in "LR"}      # the drawn elbow bend in the picture (rad)
    def make(K):
        for f in range(N + 1):
            u = 1 - abs(math.cos(math.radians(_turn_at(card, f))))      # 0 facing the lens or away, 1 side-on
            for S in "LR":
                d = rel[S] * (1 - keep) * u * free(S, f)               # clockwise turn of the forearm that takes this much of the bend out
                K("forearm." + S, f + 1, eul=(0.0, 0.0, d)); K("arm." + S, f + 1, eul=(0.0, 0.0, -0.5 * d))
        return 1
    act = M._new_action(f"armhang_{card.name}", "Arms hang straighter as he turns (round 3).", make, False)
    M.play(card, act.name, 0)


def _arm_depth(card, N):
    """ROUND 5 (user: "the body is back and the hand is front"): which side of the body each arm draws on follows the
    facing on every frame. The drawing has one fixed layer order made for a front view (screen-left arm in front of the
    body, screen-right arm behind it) and the turn only added the side-on near/far split, so a man seen from behind
    still had his arms drawn over his back. Now each arm is moved in depth (its bone's own z = into the picture):
      facing the lens (turn < 75 deg): both arms just in front of the body and its details, still behind the head;
      facing away (turn > 105 deg): both arms behind the body;
      in between it slides with a smooth step, while side-on the near / far split (the rig's own driver) is far bigger,
      so the arm passes the body's plane when it is beside the body, not over it (no pop)."""
    M.rig(card); A_ = card.arm; P = A_.pose.bones; bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); inv = A_.matrix_world.inverted()
    ys = lambda obs: [(inv @ (o.matrix_world @ v.co)).y for o in obs for v in o.data.vertices]      # the DRAWN depth (rest vertices: an evaluated bound box already carried frame 0's turn offsets)
    body = [o for o in card.coll.all_objects if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone in ("upper", "front") and not o.hide_render and ".sh_" not in o.name]      # not the unseen shadow body (an egg 0.7 deep)
    if not body: body = [o for o in card.coll.all_objects if o.type == 'MESH' and o.parent_type == 'BONE' and o.parent_bone in ("upper", "front") and ".sh_" not in o.name]      # body3d hid every drawn part of this build (peegun crew, 2026-11-30): measure the hidden drawing
    arm = {S: [o for o in card.coll.all_objects if o.type == 'MESH' and ".sh_" not in o.name and any(g.name in ("arm." + S, "forearm." + S) for g in o.vertex_groups)] for S in "LR"}
    front, back = min(ys(body)) - 0.012, max(ys(body)) + 0.12      # behind: clear of the body even with the near/far split pulling the arm a little toward the lens near 180 deg
    base = {S: (min(ys(arm[S])) + max(ys(arm[S]))) / 2 for S in "LR"}
    X = {"L": card.joints["arm-1"][0][0], "R": card.joints["arm1"][0][0]}      # the shoulder's x the rig's near / far split is made from (M.rig)
    cr = [sm((abs((_turn_at(card, f) + 180) % 360 - 180) - 100) / 20) for f in range(N + 1)]
    gw = [math.exp(-0.5 * (k / 2.2) ** 2) for k in range(-5, 6)]      # r3: spread over ~9 frames (in a fast turn the arm went from in front to behind the body in 1-2 frames)
    cs = [sum(gw[k + 5] * cr[f + k] for k in range(-5, 6) if 0 <= f + k <= N) / sum(gw[k + 5] for k in range(-5, 6) if 0 <= f + k <= N) for f in range(N + 1)]
    def make(K):
        for f in range(N + 1):
            t = math.radians(_turn_at(card, f)); b_ = sm((0.25 - math.cos(t)) / 0.5)
            c_ = cs[f]     # ROUND 6: past 100 deg the rig's near / far split is taken out too, so the near arm is behind by 110-115 deg (its shoulder already slid to the body's edge, _arm_out): 3/4 away it no longer draws over the back
            for S in "LR": K("arm." + S, f + 1, loc=(0.0, 0.0, front + (back - front) * b_ - base[S] - c_ * M.DEPTH * X[S] * math.sin(t)))
        return 1
    act = M._new_action(f"armdepth_{card.name}", "Arms on the right side of the body for the facing (round 5).", make, False)
    M.play(card, act.name, 0)


def _arm_mirror(card, N):
    """ROUND 6 (a wave from behind showed nothing): the rig mirrors only an arm's REST line when he turns away (the
    shoulder driver); a posed arm kept its front-view turn, so seen from behind a hand raised up and OUT (wave, point,
    shrug) pointed up and IN, across the back of the head, and hid there. From 90 deg away (none) to 150 (all) each arm
    piece (upper arm, forearm) is turned to the mirror of its front-view line (left-right flipped at the mirrored
    shoulder), as a real arm seen from behind. The front view is measured on every frame with the turn held at 0."""
    sc = bpy.context.scene; vl = bpy.context.view_layer; A_ = card.arm; P = A_.pose.bones
    fc = next((c for c in M.M_fcurves(A_) if c.data_path == '["turn"]'), None)
    ang = lambda pb: math.atan2(pb.tail.x - pb.head.x, -(pb.tail.z - pb.head.z))      # the piece's line in the picture, from straight down, + = screen right
    wrap = lambda x: (x + math.pi) % (2 * math.pi) - math.pi
    mw = [sm((abs((_turn_at(card, f) + 180) % 360 - 180) - 90) / 60) for f in range(N + 1)]      # how much mirror, by the facing
    gw = [math.exp(-0.5 * (k / 2.2) ** 2) for k in range(-5, 6)]      # r3: only the AMOUNT is spread over ~9 frames (the arms follow a fast turn instead of snapping with it); each frame's correction stays exact, so a gesture changing while he faces away never lags
    ms = [sum(gw[k + 5] * mw[f + k] for k in range(-5, 6) if 0 <= f + k <= N) / sum(gw[k + 5] for k in range(-5, 6) if 0 <= f + k <= N) for f in range(N + 1)]
    frames = [f for f in range(N + 1) if ms[f] > 1e-3]
    if not fc or not frames: return
    turn = {f: _turn_at(card, f) for f in frames}; front = {}
    fc.mute = True
    for f in frames:
        A_["turn"] = 0.0; sc.frame_set(f); vl.update(); front[f] = {S: (ang(P["arm." + S]), ang(P["forearm." + S])) for S in "LR"}
    fc.mute = False
    out = {S: {} for S in "LR"}; last = {S: [None, None] for S in "LR"}
    for f in frames:
        sc.frame_set(f); vl.update(); m = ms[f]
        for S in "LR":
            ikw = max([c.influence for b in ("arm." + S, "forearm." + S, "hand." + S) for c in P[b].constraints if not c.mute] + [0.0])      # r3: an IK reach fades this out as it fades in (skipping its frames cut it off in one frame: the hand jumped 33 px)
            if ikw > 0.99: continue
            fa, ff = wrap(-front[f][S][0] - ang(P["arm." + S])), wrap(-front[f][S][1] - ang(P["forearm." + S]))
            for i_, v_ in ((0, fa), (1, ff)):                 # r3: the same way round as on the frame before (an arm held out level needs half a turn: picking up or down afresh each frame flipped it, the farmer's hand jumped 70-141 px from behind)
                pv = last[S][i_]
                if pv is not None: v_ += 2 * math.pi * round((pv - v_) / (2 * math.pi))
                last[S][i_] = v_
                if i_ == 0: fa = v_
                else: ff = v_
            da = m * fa; dfo = m * ff - da      # the forearm rides the arm's turn
            keys = []
            for b, d in (("arm." + S, da), ("forearm." + S, dfo)):         # a picture turn -> the bone's own z (its sign read off the bone)
                pb = P[b]; ax = ((pb.matrix @ pb.matrix_basis.inverted()).to_3x3() @ Vector((0, 0, 1))).normalized()
                v = pb.tail - pb.head; v2 = Matrix.Rotation(0.01, 3, ax) @ v
                keys.append(d / (wrap(math.atan2(v2.x, -v2.z) - math.atan2(v.x, -v.z)) / 0.01))
            out[S][f] = [k_ * (1 - ikw) for k_ in keys]
    sc.frame_set(0)
    def make(K):
        for f in range(N + 1):
            for S in "LR":
                a, b = out[S].get(f, (0.0, 0.0)); K("arm." + S, f + 1, eul=(0.0, 0.0, a)); K("forearm." + S, f + 1, eul=(0.0, 0.0, b))
        return 1
    act = M._new_action(f"armmirror_{card.name}", "Posed arms mirrored when seen from behind (round 6).", make, False)
    M.play(card, act.name, 0)


def _arm_out(card, N, gap=0.03, cap=100, inset=0.13, peek=0.3, hang_cap=20):      # STEP 2 r3c: inset 0.06 -> 0.13 (bug hunt 2: 3/4 away the arm hung off the narrow top of the egg with sky between, soldier close34 f9-11, 72-75, 96)
    """ROUND 6 (user: armless from behind): with the arms behind the body (round 5) a hanging arm sat inside the body's
    outline and vanished, a wave from behind showed nothing. Turned away, each arm now swings out at the shoulder (in the
    picture, never in depth) just far enough that its hand PEEKS past the body's edge (`peek` x its size, at most `hang_cap` deg; user: farther looked like "posing for bodybuilding"); a raised hand clears the outline of body, head and hat by `gap`: the hand
    and the end of the arm line peek out beside the body, as a real arm does. A raised hand clears the head / hat (always swinging out); a hand held across the front of the body stays hidden. The shoulder also slides out to just inside the body's edge
    (`inset`), so the arm hangs from the side. Near arm from 90 deg (full at 110), far arm from 135 (full at 155): 3/4 away only the near arm shows. Measured on every frame after everything else, smoothed over a few frames
    (no pop); frames where an IK reach drives the arm are left alone.
    STEP 2 (a raised hand hidden by the head / hat facing the lens: the pilot's cup and sip went behind his face, the
    soldier's wave at 3/4 behind his helmet): facing the lens (fading out by side-on), a raised hand that the head / hat
    outline covers comes IN FRONT of them in depth on the near arm (a hand at the mouth, the brim), and swings clear like
    the back view on the far arm (3/4, past 30 deg)."""
    import numpy as np
    sc = bpy.context.scene; vl = bpy.context.view_layer; A_ = card.arm; P = A_.pose.bones
    limb = lambda o: o.name.split(".")[1].startswith(("arm", "leg"))
    sil = [o for o in card.coll.all_objects if o.type == 'MESH' and o.visible_camera and not o.hide_render and ".sh_" not in o.name and not limb(o)]
    knob = {S: (card.hands[S]["knob"] or [None])[0] for S in "LR"}
    X = {"L": card.joints["arm-1"][0][0], "R": card.joints["arm1"][0][0]}
    raw = {S: [0.0] * (N + 1) for S in "LR"}; shift = {S: [Vector()] * (N + 1) for S in "LR"}; ikf = {S: [0.0] * (N + 1) for S in "LR"}
    for f in range(N + 1):
        a = (_turn_at(card, f) + 180) % 360 - 180
        front = abs(a) < 90
        sc.frame_set(f); vl.update(); dg = bpy.context.evaluated_depsgraph_get(); inv = A_.matrix_world.inverted(); xz = []
        for o in sil:
            me = o.evaluated_get(dg).data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co)
            m = np.array(inv @ o.matrix_world); p = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; xz.append(p)
        xyz = np.concatenate(xz); xz = xyz[:, [0, 2]]; cx = P["upper"].head.x
        def clear(h, rr, by=None):                       # the disc (h, rr) in the picture (x, z) past the outline's span by `by` (default: all of it + gap) on every row it covers
            by = rr + gap if by is None else by; row = xz[np.abs(xz[:, 1] - h.z) <= rr + gap]
            return not len(row) or h.x - by > row[:, 0].max() or h.x + by < row[:, 0].min()
        for S in "LR":
            ikw = max([c.influence for b in ("arm." + S, "forearm." + S, "hand." + S) for c in P[b].constraints if not c.mute] + [0.0]); ikf[S][f] = ikw      # r3: faded with the IK, never cut off
            if ikw > 0.99: continue
            pb = P["arm." + S]; o_ = pb.head.copy(); M3 = (pb.matrix @ pb.matrix_basis.inverted()).to_3x3(); ax = (M3 @ Vector((0, 0, 1))).normalized()
            bb = [inv @ (knob[S].matrix_world @ Vector(v)) for v in knob[S].bound_box] if knob[S] else [P["forearm." + S].tail.copy()]
            hand = sum(bb, Vector()) / len(bb); rh = max(0.03, (max(v.x for v in bb) - min(v.x for v in bb)) / 2)
            side = (1.0 if X[S] > 0 else -1.0) * (1.0 if front else -1.0)      # STEP 2 r3: the shoulder's side from the facing, never from where it is now (in a fast turn it crossed the middle and the slide flipped to the other edge: arm + shoulder jumped 13-30 cm in one frame)
            if front:
                if hand.z - o_.z <= 0.15 or clear(hand, rh): continue      # only a raised hand the head / hat outline covers
                if abs(a) <= 30 or (S == "L") == (a > 0):        # near arm: the hand comes in front of what covers it
                    cov = xyz[(np.abs(xz[:, 1] - hand.z) <= rh + gap) & (np.abs(xz[:, 0] - hand.x) <= rh + gap)]
                    dy = min(0.0, float(cov[:, 1].min()) - 0.02 - hand.y) if len(cov) else 0.0
                    if dy: shift[S][f] = M3.inverted() @ Vector((0.0, dy, 0.0))
                    continue
            row = [] if front else xz[np.abs(xz[:, 1] - o_.z) <= 0.04]      # the shoulder slides out to just inside the body's edge (a real back view: arms hang from the sides)
            if len(row):
                edge = row[:, 0].max() if side > 0 else row[:, 0].min()
                dx = side * max(0.0, side * (edge - o_.x) - inset)
                if dx: shift[S][f] = M3.inverted() @ Vector((dx, 0.0, 0.0)); o_.x += dx; hand.x += dx
            raised = hand.z - o_.z > 0.15
            across = not raised and side * (hand.x - cx) < 0.5 * side * (o_.x - cx)
            if across: continue                          # a hand held in front of the body (belly, cup) stays hidden from behind, as a real one does
            t, rr = hand, rh
            by = None if raised else peek * rh                # STEP 2 note (user: the farmer's arms "dangling too far ... posing for bodybuilding"): a hanging hand only PEEKS past the edge, its swing kept small
            lim = int(cap) if raised else hang_cap
            rot = lambda d: o_ + Matrix.Rotation(math.radians(d), 3, ax) @ (t - o_)
            if clear(t, rr, by): continue
            sgn = 1.0 if side * (rot(5).x - rot(-5).x) > 0 else -1.0      # the way that swings the arm out from the body
            d = next((sgn * k for k in range(1, lim + 1) if clear(rot(sgn * k), rr, by)), None)
            # r3: always OUT, never "over the head": choosing the smaller of the two flipped the swing's direction from one frame to the next as an arm came down (the farmer's hand jumped 141 px from behind, f254)
            raw[S][f] = math.radians(d if d is not None else sgn * lim)
    def w(S, f):
        a = abs((_turn_at(card, f) + 180) % 360 - 180); near = (S == "L") == (((_turn_at(card, f) + 180) % 360 - 180) > 0)
        if a < 90: return sm((90 - a) / 20)              # STEP 2: the facing-the-lens fixes, gone by side-on
        return sm((a - 90) / 20) if near else sm((a - 135) / 20)
    out, sh = {}, {}
    av = lambda L, f: sum(L[max(0, f - 3):f + 4], L[0] * 0) / len(L[max(0, f - 3):f + 4])
    gw = [math.exp(-0.5 * (k / 2.2) ** 2) for k in range(-5, 6)]
    w0 = w
    def w(S, f):                                         # r3: the facing weight spread over ~9 frames: in a 12-frame turn-around the arms snapped round with it
        return sum(gw[k + 5] * w0(S, f + k) for k in range(-5, 6) if 0 <= f + k <= N) / sum(gw[k + 5] for k in range(-5, 6) if 0 <= f + k <= N)
    for S in "LR":                                       # the biggest swing within 4 frames, then a 7-frame average: no pop
        big = [max(raw[S][max(0, f - 4):f + 5], key=abs) for f in range(N + 1)]
        bigv = [max(shift[S][max(0, f - 4):f + 5], key=lambda v: v.length) for f in range(N + 1)]
        out[S] = [w(S, f) * av(big, f) * (1 - ikf[S][f]) for f in range(N + 1)]; sh[S] = [w(S, f) * av(bigv, f) * (1 - ikf[S][f]) for f in range(N + 1)]
    sc.frame_set(0)
    def make(K):
        for f in range(N + 1):
            for S in "LR": K("arm." + S, f + 1, loc=tuple(sh[S][f]), eul=(0.0, 0.0, out[S][f]))
        return 1
    act = M._new_action(f"armout_{card.name}", "Arms swing out to show beside the body from behind (round 6).", make, False)
    M.play(card, act.name, 0)
    card.mv_armout = {S: max((abs(v) for v in out[S]), default=0.0) for S in "LR"}


def _leg_faces(card, N):
    """STEP 2 r3 (the farmer's black leg in every turn on the spot, there since step 1): inside a planted span the leg's
    IK solve can leave a leg ribbon turned round, seen from its BACK, where its ink layer lies over its fill: a solid
    black leg (farmer f82-94 left, f172-180 right): the layers' small depth offsets (ink behind fill behind shine) are
    turned with the bones. On every planted frame where a thigh faces away from the lens, that leg's layer offsets are
    turned round as well, so the fill is in front of the ink again (rolling the bone back does not hold: the IK solve
    overrides it)."""
    sc = bpy.context.scene; vl = bpy.context.view_layer; A_ = card.arm; P = A_.pose.bones; cam = sc.camera
    def facing(S):                                       # thigh ribbon normal against the line to the lens (the card's own front sign)
        pb = P["thigh." + S]; mw = A_.matrix_world; z = (mw.to_3x3() @ pb.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
        return z.dot((cam.matrix_world.translation - mw @ ((pb.head + pb.tail) / 2)).normalized())
    on = lambda S: any(c.type == 'IK' and c.influence > 0.01 and not c.mute for c in P["shin." + S].constraints)
    good = None; flip = {"L": [], "R": []}
    for f in range(N + 1):
        sc.frame_set(f); vl.update()
        if good is None and not on("L") and not on("R"): good = 1.0 if facing("L") > 0 else -1.0
        flip_f = {S: on(S) and facing(S) * (good or -1.0) < -0.2 for S in "LR"}
        for S in "LR":
            if flip_f[S]: flip[S].append(f)
    if not (flip["L"] or flip["R"]): return
    for S, tag in (("L", ".leg-1.skin"), ("R", ".leg1.skin")):      # the layers' depth offsets ride the bones: a leg turned round puts its ink in FRONT of its fill. On those frames the offsets are turned round too
        for o in [o for o in card.coll.all_objects if tag in o.name]:
            base = getattr(o, "mv_base_y", None) or o.location.y
            for f in range(N + 1):
                o.location.y = -base if f in flip[S] else base; o.keyframe_insert("location", index=1, frame=f)
            if o.animation_data and o.animation_data.action:
                for fc in M.M_fcurves(o):
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    card.mv_legflips = {S: len(flip[S]) for S in "LR"}
    print(f"NOTE legs {card.name}: rolled to face the lens on {card.mv_legflips} frames")


def _rest_ankles(card, frames):
    """where each foot would stand (FK, no IK) on those frames"""
    sc = bpy.context.scene; P = card.arm.pose.bones; cons = [c for b in ("shin.L", "shin.R", "foot.L", "foot.R") for c in P[b].constraints]
    was = [c.mute for c in cons]
    for c in cons: c.mute = True
    out = {}
    for f in frames: sc.frame_set(f); bpy.context.view_layer.update(); out[f] = {S: IL.ankle(card, S) for S in "LR"}
    for c, m in zip(cons, was): c.mute = m
    return out


def _off_after(card, f1):
    """the IK plant ends after f1: its constraints fade to the pack's FK on f1 + 1 (ik_legs.plant leaves them on)"""
    P = card.arm.pose.bones; done = card.__dict__.setdefault("mv_done", set())
    for S in "LR":
        for b in ("shin." + S, "foot." + S):
            for c in P[b].constraints:
                if c.type in ('IK', 'COPY_ROTATION') and (b, c.name) not in done:
                    for f, v in ((f1, 1.0), (f1 + 1, 0.0)): c.influence = v; c.keyframe_insert("influence", frame=f)
                    done.add((b, c.name))


def _unstretch(card, f0, f1):
    """a soft rig: plant()'s leg stretch keys (soft.autostretch) held their last value after the span: the legs stayed
    long, the feet sank 4 cm for the rest of the shot. The thigh scale goes back to 1 just outside the span."""
    if not getattr(card, "soft", None): return
    for S in "LR":
        pb = card.arm.pose.bones["thigh." + S]
        fc = next((c for c in M.M_fcurves(card.arm) if c.data_path == f'pose.bones["thigh.{S}"].scale' and c.array_index == 1), None)
        for f in (f0 - 1, f1 + 1):
            if fc and any(abs(k.co[0] - f) < 0.5 for k in fc.keyframe_points): continue      # 2026-12-01 s07 f23: another plant's stretch key is there (overwriting it popped the knee)
            pb.scale[1] = 1.0; pb.keyframe_insert("scale", index=1, frame=f)


def finish(card, N):
    """LAST, after every turn key: the planted spans (turn steps, poses) and the arms' moving holds"""
    _plans(card); res = []
    for kind, f0, f1, x in sorted(card.mv_plans, key=lambda p: p[1]):
        if kind == "plant":                               # jump(): the feet held on the ground through a crouch, on the card's ONE leg chain (as the turns)
            r = IL.plant(card, f0, f1, knees=x); _unstretch(card, f0, f1); res.append((kind, f0, f1, r))
            (_merge_into_first if _legs3d() else lambda *a: (_turning_knees(*a), _merge_into_first(*a)))(card, f0, f1)      # 3D legs bend in depth (IL.plant's knees); STEP 2 r3c: the knees bend in the picture, out to the sides facing the lens (IL.plant's _chain set the leg bones back to full 3D bending for the WHOLE shot: the hop's knees folded toward the lens and inward into an X, and the turns before it lost their in-picture knees)
            for S in "LR":                               # on from f0 (the crouch starts from straight legs: IK = FK), off the frame after f1
                for b_ in ("shin." + S, "foot." + S):
                    c = card.arm.pose.bones[b_].constraints[-1]
                    for f in range(f0 - 1, f1 + 2):
                        try: c.keyframe_delete("influence", frame=f)
                        except RuntimeError: pass
                    for f, v in ((f0 - 1, 0.0), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.0)): c.influence = v; c.keyframe_insert("influence", frame=f)
                    for fc in M.M_fcurves(card.arm):
                        if fc.data_path == f'pose.bones["{b_}"].constraints["{c.name}"].influence':
                            for kp in fc.keyframe_points:
                                if f0 - 1 <= kp.co[0] <= f1 + 1: kp.interpolation = 'CONSTANT'
            continue
        if kind == "turn":
            n = max(1, math.ceil((abs(_turn_total(card, f0, f1)) - 1) / 180))      # ROUND 3: one step per foot per 180 deg (was per 100: 2-frame steps)
            g0, g1 = f0 + 1, f1 - 3                       # the steps sit inside the span: the IK fades in on still feet and out on straight legs
            span = (g1 - g0) / (2 * n); order = ["L", "R"] * n                  # one foot lands before the other lifts (overlapping steps had both feet in the air: 3.6 cm)
            slots = [(round(g0 + span * i), round(g0 + span * (i + 1))) for i in range(2 * n)]
            rest = _rest_ankles(card, [f0] + [b for _, b in slots] + [f1])
            sc = bpy.context.scene; sc.frame_set(f0); bpy.context.view_layer.update()
            R = card.root.matrix_world.to_3x3().normalized(); xdir, tow = R @ Vector((1, 0, 0)), R @ Vector((0, -1, 0)); k = card.root.matrix_world.to_scale()[0]
            at = {S: rest[f0][S].copy() for S in "LR"}; steps = []
            for i, S in enumerate(order):
                a, b = slots[i]; tb = f1 if i >= 2 * n - 2 else b      # each foot's last step lands where the FK foot stands on f1
                dv = rest[tb][S] - at[S]; at[S] = rest[tb][S].copy()
                steps.append((S, a, max(a + 2, b), (dv.dot(xdir) / k, dv.dot(tow) / k), x))
            if (g1 - g0) / (2 * n) < 4: print(f"NOTE turn_steps {card.name} f{f0}-{f1}: steps of {(g1 - g0) / (2 * n):.1f} frames: make the turn longer (4 a step)")
            # ROUND 3: no hip give (its 6 cm rise in 2 frames at the end of every turn was the hands' snap)
            _turn_dip(card, f0, f1)
            had = {(b_, c.name) for S in "LR" for b_ in ("shin." + S, "foot." + S) for c in card.arm.pose.bones[b_].constraints}
            r = IL.plant(card, f0, f1, steps)
            card.__dict__.setdefault("mv_done", set()).update(had)      # 2026-12-01 bazooka s07 note 10: _off_after also switched off the SHOT's own IL.plant after the turn (FK legs to the end, a knee pop on the handover)
            _off_after(card, f1); _unstretch(card, f0, f1); res.append((kind, f0, f1, r))
            if not _legs3d(): _turning_knees(card, f0, f1, steps)      # 3D legs keep IL.plant's real knees (toward his facing)
            _merge_into_first(card, f0, f1)
            for S in "LR":
                for b_ in ("shin." + S, "foot." + S):         # the IK fades in over 1 frame on still feet and out over 2 on straight legs (plant switched it in 1 frame on the walk's first frame: a 3-4.5 cm knee jump)
                    c = card.arm.pose.bones[b_].constraints[-1]
                    for f in (f0 - 1, f0, f1, f1 + 1):
                        try: c.keyframe_delete("influence", frame=f)
                        except RuntimeError: pass
                    for f, v in ((f0, 0.0), (f0 + 1, 1.0), (f1 - 1, 1.0), (f1, 0.0)): c.influence = v; c.keyframe_insert("influence", frame=f)
            for S in "LR":                                 # round 3: the IK switches on / off between two frames (no half-way frame: at 0.5 a chain whose IK result is rolled 180 deg about the leg showed the leg edge-on, 0.004), on frames where IK and FK legs stand the same
                for b_ in ("shin." + S, "foot." + S):
                    for fc in M.M_fcurves(card.arm):
                        if fc.data_path.startswith(f'pose.bones["{b_}"].constraints') and fc.data_path.endswith("influence"):
                            for kp in fc.keyframe_points:
                                if f0 - 1 <= kp.co[0] <= f1 + 1: kp.interpolation = 'CONSTANT'
    _arm_holds(card, N); _arm_hang(card, N); _arm_depth(card, N); _arm_mirror(card, N); _arm_out(card, N); _leg_faces(card, N)
    if _legs3d():
        import legs3d; legs3d.add(card)                  # the round legs + shoes, once, on the finished rig
    try:
        import arms3d
        if arms3d.ON: arms3d.add(card)                  # the round arms, once, on the finished rig (the drawn hands stay)
    except ImportError: pass
    return res


def _turn_dip(card, f0, f1):
    """STEP 2 r3b: the hips sink a little through a turn on the spot (a bell, 0 on f0 and f1 where the IK is off, so
    the FK legs on either side never sink). Standing straight-legged, a stepping foot 15-20 cm from under its hip was
    out of reach: the knee went from bent to dead straight in one frame (soldier knee 72 px f138, farmer f82-89)."""
    deg = abs(_turn_total(card, f0, f1)); d = 0.055 * min(1.0, deg / max(1, f1 - f0) / 14)      # leg lengths: 4 cm in a fast turn (15 deg a frame), less in a slow spin (its steps keep up with the hips; a deep dip there bent the knees that must cross sides)
    a, b = f0, f1                                        # 0 on f0 / f1 (IK off there); from f0+1 to f1-1 (both 0 the head stood still a frame: a "held" frame)
    def make(K):
        for f in range(f0, f1 + 1):
            u = min(1.0, max(0.0, (f - a) / max(1, b - a)))
            K("dip", f - f0 + 1, loc=(0.0, 0.0, -d * math.sin(math.pi * u) ** 2))
        return 1
    act = M._new_action(f"turndip_{card.name}_{f0}", f"Hips sink in the turn f{f0}-{f1}.", make, False)
    M.play(card, act.name, f0)


def _turning_knees(card, f0, f1, steps=()):
    """ROUND 3: the knees bend ACROSS the picture only: the IK may turn thigh and shin about their own z (the line into
    the picture), never in depth (a flat leg bent in depth kinked into an S or a loop). Every frame the pole sits beside
    the knee in the picture on the side he faces (sideways = forward), or a little out from the body when he faces the
    lens or away."""
    sc = bpy.context.scene; A_ = card.arm; P = A_.pose.bones; k = card.root.matrix_world.to_scale()[0]
    L = sum(P[b].bone.length for b in ("thigh.L", "shin.L")) * k
    for S in "LR":
        for b in ("thigh." + S, "shin." + S): P[b].lock_ik_x = P[b].lock_ik_y = True; P[b].lock_ik_z = False
    cons = {S: P["shin." + S].constraints[-1] for S in "LR"}
    for c in cons.values(): c.mute = True
    side = {"L": {}, "R": {}}; dist = {"L": {}, "R": {}}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        R = card.root.matrix_world.to_3x3().normalized(); a = math.radians(_turn_at(card, f)); xdir = R @ Vector((1, 0, 0))
        for S, out in (("L", -1), ("R", 1)):
            own = [(a_, b_) for s_, a_, b_, _, _ in steps if s_ == S]      # the knee keeps ONE side for a whole step: the side he faces at that step's middle (a pole following every frame flipped the knee 27 cm in one frame mid-step, front f142); it changes only while the leg stands straight between steps
            if own:
                a_, b_ = min(own, key=lambda st: 0 if st[0] <= f <= st[1] else min(abs(f - st[0]), abs(f - st[1])))
                a = math.radians(_turn_at(card, (a_ + b_) // 2))
            v = math.sin(a) + out * 0.35; v = v if abs(v) > 0.2 else 0.2 * (1 if v >= 0 else -1)
            hip = A_.matrix_world @ P["thigh." + S].head; spot = cons[S].target.matrix_world.translation
            pl = cons[S].pole_target; pl.location = (hip + spot) / 2 + xdir * v * L; pl.keyframe_insert("location", frame=f)
            side[S][f] = v > 0; dist[S][f] = (spot - hip).length
    for c in cons.values(): c.mute = False
    for S, c in cons.items():
        best = None
        for ang in (0.0, 90.0, -90.0, 180.0):
            c.pole_angle = math.radians(ang); miss = 0.0
            for f in range(f0, f1 + 1, 2):
                sc.frame_set(f); bpy.context.view_layer.update()
                miss += (A_.matrix_world @ P["thigh." + S].tail - c.pole_target.matrix_world.translation).length + 3 * (A_.matrix_world @ P["shin." + S].tail - c.target.matrix_world.translation).length
                cam = sc.camera.matrix_world.translation      # round 3: and the ribbons face the lens (a pole that turns a straight leg about its length put it edge-on, 0.004)
                for b_ in ("thigh." + S, "shin." + S):
                    z = (A_.matrix_world.to_3x3() @ P[b_].matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
                    miss += 2.0 * (1 - abs(z.dot((cam - A_.matrix_world @ P[b_].head).normalized())))
            best = (miss, ang) if best is None or miss < best[0] else best
        c.pole_angle = math.radians(best[1])
    # STEP 2 r3b: a flat leg can only change the side its knee bends to by passing through straight; bent (the turn's
    # hip dip, a lifted foot) the knee jumped across in one frame (pilot spin 33-52 px). Over the 2 frames of a change
    # the leg is keyed just short enough to be straight (at most 7 % shorter), eased in and out over 2 more; each
    # frame's length is checked on the solved leg (the foot stays within 8 mm of its spot: the first try floated 1.2 cm, a 2 mm limit kept the leg bent and the pop).
    for S in "LR":
        th = P["thigh." + S]; tgt = cons[S].target
        A_.data.bones["foot." + S].inherit_scale = 'NONE'      # the foot keeps its size while the leg is keyed shorter (it shrank with it: the sole 1.6 cm up); soft.add() does the same
        wt = {}
        for fs in [f for f in range(f0 + 1, f1 + 1) if side[S][f] != side[S][f - 1]]:
            for f, w in ((fs - 3, 0.0), (fs - 2, 0.5), (fs - 1, 1.0), (fs, 1.0), (fs + 1, 0.5), (fs + 2, 0.0)): wt[f] = max(wt.get(f, 0.0), w)
        for f, w in ((f1 - 3, 0.0), (f1 - 2, 0.5), (f1 - 1, 1.0), (f1, 0.0), (f1 + 1, 0.0)): wt[f] = max(wt.get(f, 0.0), w)      # STEP 2 r3c: straight at the IK's last frames too (not the first: back-to-back turns, soldier knee 60 px f87): the FK leg on the other side bends toward the lens (the idle's breath), the IK one across the picture: the pilot's legs snapped from bowed to straight in one frame at the spin's end (f159->160)
        wt = {f: w for f, w in wt.items() if f >= 0}
        bases = {}
        for f in sorted(wt): sc.frame_set(f); bases[f] = th.scale[1]      # read before any key: a key holds its value past it (the first try left the pilot's leg short for the rest of the shot)
        for f in sorted(wt):
            w = wt[f]; base = bases[f]; goal = max(0.93, min(base, dist[S].get(f, 9.0) / L))
            s_ = base + w * (goal - base)
            while True:
                th.scale[1] = s_; th.keyframe_insert("scale", index=1, frame=f); sc.frame_set(f); bpy.context.view_layer.update()
                if w == 0 or s_ >= base or (IL.ankle(card, S) - tgt.matrix_world.translation).length < 0.008: break      # 8 mm: the IK stops a little short of a dead-straight reach; a foot up 8 mm for 2 frames does not read, a knee crossing does
                s_ = min(base, s_ + 0.003)
    if NO_POLE:                                          # round 3 test: a pole turns the whole chain about the hip-ankle line, out of the picture (thighs went edge-on 0.004)
        for c in cons.values(): c.pole_target = None


NO_POLE = False


def _drop_fcurves(card, paths):
    """STEP 2 round 3: delete the keys of a constraint that is being removed. Left behind, they drove the NEXT constraint
    that got the same name (Blender reuses "IK.001"): the jump's foot pins came on during the turn-around, feet 44 cm up"""
    act = card.arm.animation_data.action if card.arm.animation_data else None
    if not act: return
    for layer in act.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                for fc in [fc for fc in cb.fcurves if fc.data_path in paths]: cb.fcurves.remove(fc)


def _merge_into_first(card, f0, f1):
    """ONE IK chain per leg for the whole shot: the plant just made hands its target / pole keys (f0..f1) and its pole
    angle to the card's first plant, and its own constraints go. The 4th and 5th IK constraint stacked on the soldier's
    shins solved 0.6 m off their targets (feet 23 cm up) while the 1st-3rd worked; with one chain every turn reaches."""
    P = card.arm.pose.bones; prim = card.__dict__.setdefault("mv_prim", {})
    for S in "LR":
        ik, rot = P["shin." + S].constraints[-1], P["foot." + S].constraints[-1]
        if S not in prim: prim[S] = (ik.name, rot.name); continue
        pik, prot = P["shin." + S].constraints[prim[S][0]], P["foot." + S].constraints[prim[S][1]]
        for src, dst in ((ik.target, pik.target), (ik.pole_target, pik.pole_target)):
            if src is None or dst is None: continue
            fcs = {fc.array_index: fc for fc in M.M_fcurves(src) if fc.data_path == "location"}
            for f in range(f0, f1 + 1):
                dst.location = [fcs[i].evaluate(f) if i in fcs else src.location[i] for i in range(3)]; dst.keyframe_insert("location", frame=f)
        for f in (f0, f1 + 1):
            pik.pole_angle = ik.pole_angle if f == f0 else pik.pole_angle; pik.keyframe_insert("pole_angle", frame=f)
        for fc in M.M_fcurves(card.arm):
            if "pole_angle" in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        _drop_fcurves(card, [f'pose.bones["{b}"].constraints["{c.name}"].influence' for b, c in (("shin." + S, ik), ("foot." + S, rot))])
        P["shin." + S].constraints.remove(ik); P["foot." + S].constraints.remove(rot)
    for S in "LR":                                       # the influence keys below go on the one chain
        for b_, nm in (("shin." + S, prim[S][0]), ("foot." + S, prim[S][1])):
            c = P[b_].constraints[nm]; P[b_].constraints.move(P[b_].constraints.find(nm), len(P[b_].constraints) - 1)


def _turn_at(card, f):
    fc = next((c for c in M.M_fcurves(card.arm) if c.data_path == '["turn"]'), None)
    return fc.evaluate(f) if fc else card.arm["turn"]


def _turn_total(card, f0, f1):
    """the degrees turned over f0..f1, unwrapped frame by frame"""
    t, prev = 0.0, _turn_at(card, f0)
    for f in range(f0 + 1, f1 + 1):
        a = _turn_at(card, f); t += (a - prev + 180) % 360 - 180; prev = a
    return t

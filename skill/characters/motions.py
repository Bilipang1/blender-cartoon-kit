"""MOTION PACK: micro-motions made once, played on any toon_bl character in any clothes.

How it works
  - Every character gets the SAME small skeleton (`rig(card)`). Each drawn part is hung on the bone for its job, so
    clothes ride `upper`, a hat rides `hat`, a face part rides its own bone. The bones sit where THAT character's parts
    are (its own chin, eyes, shoulders, feet). rig() also gives the character the parts every motion needs: shut-eye
    lines and the six talk mouths.
  - LIMBS HAVE JOINTS AND BEND LIKE A SOFT TUBE (toon_bl limb2): shoulder + elbow, hip + knee, two bones of fixed
    length. Each limb is ONE drawn line skinned to its two bones (an Armature modifier with weights that mix across
    the joint, Preserve Volume on), so turning a joint bends the line in a smooth curve, the way the refs' limbs
    bend (ref 13 f476-510). The weights can be repainted in Blender. The legs stand still under the body: their tops
    are tucked inside it, so the body rides up and down a little over them (a breath, a dip) without the legs
    changing at all. Only a shock's jump pulls the legs longer (the refs do that: Horse Race f1847-1853).
  - A motion is ONE Blender action on those bone names, saved as an asset in motions.blend. It holds only how far each
    bone moves from rest, so the same action fits a short or tall character, any outfit, any face.
  - play() lays an action on the character as an NLA strip (it can be slid or copied in Blender's NLA editor). Strips
    add up: a blink plays over a breath over a head drift.

Use (call things in time order)
    rig(card); set_face(card, "calm")
    idle(card, 0, 300)                                  breathing + slow head drift for the whole shot
    play(card, "face_shock", 30, face="shock")          a motion with its hit on frame 30, changing the face there
    play(card, "hat_pop", 31)
    v = Voice("voice.wav", "words.json"); say_voice(card, v, *v.find("a wooden box"))      talk from the real voice-over
    say(card, 125, [0, 2, 3, 1, ...])                   talk by hand: one mouth level per frame (0 shut .. 3 wide, 4 O, 5 teeth)
    move_arm(card, "R", "point", 185)                   swing an arm to a pose: wind-up, the forearm trails, overshoot, settle
    face_to(card, 300, 90)                              turn the character: 0 = facing the lens, 90 = screen right, 180 = away
    spin(card, 300, 390)                                a full turn-around
    face_to(card, 400, 50); walk(card, 400, 480, toward=50)     walk at 3/4 toward screen right (the refs' usual walk);
                                                        kind="march" = the bigger step; travel=True moves him along
    pose(card, "sit", 500, 560, toward=60)              hold a body pose (POSES): sit, crouch, bend, lean_left /
                                                        lean_right, knock, jump, lie_left / lie_right; arms stay move_arm's job
    walk(card, 600, 660, "run", toward=60)              the run
    laugh(card, 230, 290)
    blinks(card, 0, 300)                                LAST: it fits blinks into the frames the faces leave free

The motions. Face takes are measured on the refs (Random Numbers f519-539, Horse Race f1834-1856); the rest carry the
numbers of the approved engine motion (cartoon-short/src/engine/act.ts), which were measured on refs 04 / 07 / 13.
  face_change   every face change: eyes squeeze shut, mouth shrinks, brows dip, the body dips ~6 % of a head; the new
                face arrives squashed, lands ~14 % too big, settles over ~8 frames
  face_shock    a big take: sinks 6 frames, shoots ~24 % of a head up over 4 frames from the hit (eased, peak on hit+3:
                2026-11-25, it snapped up in 1), head ~13 % bigger, down over ~10
  blink         half, shut, shut, half; the brows dip and bounce back
  dart_left / dart_right   the pupils snap ~22 % of an eye sideways in one frame, hold 12, snap back
  breathe, head_drift      loops: the body rides a 3.2 s breath up and down 1 % of its height each way (feet planted,
                the body slides over the leg tops), the head tips +-1.2 deg on a 5 s cycle
  talk_start    a line starts: the head dips ~4 % in 6 frames, the chin comes up over 20, home in 10
  accent        a stressed word: a small pop up with the brows
  nod           a listener's nod
  hat_pop       the hat leaves the head, rises 5 frames, rocks down over 28
  arm_settle    both arms swing out after a stop
  laugh         loop: a "ha" every 6 frames kicks the head up, the body sways, the hat and hands bob
  sweat_drip    loop: sweat drops slide down
  walk, march   loops: the engine's walk numbers (ref 13 f480-550), for ANY facing: the legs swing in the direction he
                faces (walk() makes the action for the angle asked; the pack holds 0, 45 and 90). The knee leads, the
                swing foot kicks up behind then reaches forward, the hips dip at each footfall by a share of THIS
                character's leg, the arms swing against the legs. selfcheck() fails the build if a standing foot
                slides or lifts.

  poses         held actions, one per body pose on the board (1_poses.jpg): legs and body only. Knees bend the way he
                faces; the hips come down by exactly what THIS character's bent thigh and shin lose, so the feet stay
                on the ground (selfcheck fails the build if they leave it). pose() pops in and out over 4 frames.
  run           the engine's run (higher kick, 11 deg lean, a foot stands 38 % of the cycle) with a stride the legs
                can reach without stretching (1.05 leg lengths, the engine's stretched to 1.31); feet checked like a walk's.
                walk and march now lean into the walk as the engine's do (6 and 4 deg, seen from the side).

Turning (the 360) is ONE slider on the rig, `turn` (degrees). Drivers do the rest, all from that one angle: the face
slides across the head and narrows but stays on the head (the head turns less than the body, so a side-on body still
shows a 3/4 face, as in ref 13 f496-510), the chest details slide and narrow, shoulders and hips close up with the
near arm / leg in front and the far one behind, an arm held out to the side swings round with the body (side-on it
hangs, from behind it is mirrored), the feet point the way he faces; from behind the face and chest details are gone.

Rebuild the pack + the test:   blender -b --factory-startup --python motions.py -- <test.blend> <frames folder>

2026-11-26 walk(): the legs follow the real angle between his walking way (fixed in the world on f0) and the lens on
EVERY frame (was: f0's angle for the whole walk), so planted feet stay planted while the lens moves; key the camera
before walk(). A walk whose card does not turn comes out the same. LOCKED again 2026-11-26 (the user).
"""
import math, os, random, sys
import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import toon_bl as T
from voice import Voice

PACK = os.path.join(HERE, "motions.blend")

# ---------------------------------------------------------------- the standard skeleton ----------------------------------------------------------------
FACE_BONES = ["eye.L", "eye.R", "eyelow.L", "eyelow.R", "lid.L", "lid.R", "shut.L", "shut.R", "brow.L", "brow.R", "mouth", "extra"]
PARENT = {"root": None, "dip": "root", "hips": "root", "legroot.L": "hips", "legroot.R": "hips", "thigh.L": "legroot.L", "thigh.R": "legroot.R",
          "shin.L": "thigh.L", "shin.R": "thigh.R", "foot.L": "shin.L", "foot.R": "shin.R", "upper": "hips",
          "shoulder.L": "upper", "shoulder.R": "upper", "front": "upper",
          "arm.L": "shoulder.L", "arm.R": "shoulder.R", "forearm.L": "arm.L", "forearm.R": "arm.R", "hand.L": "forearm.L", "hand.R": "forearm.R",      # the hand turns at the wrist (2026-11-22)
          "head": "upper", "hat": "head", "face": "head",
          **{b: "face" for b in FACE_BONES}, "pupil.L": "eye.L", "pupil.R": "eye.R"}
SEGS = {"arm": ("arm", 0), "forearm": ("arm", 1), "thigh": ("leg", 0), "shin": ("leg", 1)}      # a limb bone = one piece of a limb, joint to joint
# where things sit when the character has no part for them (x, z in head widths, head centre = 0, 0)
JOINTS = {f"{limb}.{S}": tuple((s * x, z) for x, z in pts) for limb, pts in (("arm", ((0.25, -0.62), (0.335, -0.96), (0.33, -1.28))),
          ("leg", ((0.155, -1.29), (0.17, -1.93), (0.17, -2.61)))) for s, S in ((-1, "L"), (1, "R"))}
REST = {"root": (0, -2.65), "dip": (0, -2.65), "hips": (0, -1.29), "upper": (0, -1.29), "front": (0, -0.9), "head": (-0.057, -0.433), "hat": (0.04, 0.38), "face": (0, 0),
        "mouth": (T.FX + 0.01, -0.185), "extra": (0, 0), "shut.L": (0, 0), "shut.R": (0, 0),
        **{f"{b}.{S}": (T.FX + s * T.EX, z) for b, z in (("eye", T.EZ - 0.03), ("pupil", T.EZ - 0.03), ("eyelow", T.EZ), ("lid", T.EZ), ("brow", 0.2))
           for s, S in ((-1, "L"), (1, "R"))}}
HATS = ("brim", "crown", "band", "hat", "cap", "helmet", "hood")      # part names that are headwear (they ride `hat`)
MOUTH = ("mouth", "tongue", "teeth", "gap", "bite")
FRONT = ("bow", "dot", "knot", "buckle", "button", "tie", "badge")     # part names that sit on the FRONT of the body (they turn away with it)
FACE_R, FRONT_R, DEPTH = 0.34, 0.27, 1.5       # how far the face / the chest details slide when turned (the face less than the head's half width, so the leading eye and brow stay on the head); how far apart near and far limbs sit in depth
SLACK = 0.04     # how far the body may rise over the leg tops (they are tucked inside it) before the legs have to stretch
GONE = 1e-4      # a shut-eye line is kept this small (nothing to see) until a blink scales its bone by 1 / GONE


def make_armature(name, pivots, coll, joints=None):
    """the skeleton. A limb bone runs along its piece, joint to joint, and turns about the line into the picture (its
    own z). Every other bone points into the picture: its own x / z are the card's x / z, and turning it about its own
    y turns the part in the picture plane. + = clockwise for both."""
    J = {**JOINTS, **(joints or {})}
    arm = bpy.data.objects.new(name, bpy.data.armatures.new(name)); coll.objects.link(arm)
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for b, par in PARENT.items():
        eb = arm.data.edit_bones.new(b); kind, S = (b.split(".") + [""])[:2]
        if kind in SEGS:
            limb, i = SEGS[kind]; a, c = J[f"{limb}.{S}"][i], J[f"{limb}.{S}"][i + 1]
            eb.head, eb.tail = (a[0], 0.0, a[1]), (c[0], 0.0, c[1]); eb.align_roll(Vector((0, 1, 0)))
            if eb.z_axis.y < 0: eb.roll += math.pi
        else:
            x, z = pivots.get(b) or (J[f"arm.{S}"][0] if kind == "shoulder" else J[f"arm.{S}"][2] if kind == "hand" else J[f"leg.{S}"][2] if kind == "foot" else (J[f"leg.{S}"][2][0], REST["root"][1]) if kind == "legroot" else REST[b])
            eb.head, eb.tail = (x, 0.0, z), (x, 0.1, z); eb.align_roll(Vector((0, 0, 1)))
        if par: eb.parent = arm.data.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    return arm


def _pts(obs): return [(v.co.x, v.co.z) for o in obs for v in o.data.vertices]
def _mid(obs): return tuple((min(c) + max(c)) / 2 for c in zip(*_pts(obs)))


def _skin(arm, obs, limb, pts):
    """hang a limb's line on its two bones the Blender way: an Armature modifier and painted weights. Each point
    belongs to the upper bone, the lower bone, or a mix of both near the joint, so the line bends in a curve there.
    'Preserve Volume' keeps the tube the same width through the bend."""
    up, low = (("arm.", "forearm.") if limb.startswith("arm") else ("thigh.", "shin."))
    (p0, p1, p2), S = pts, limb[-1]
    L1, L2 = math.dist(p0, p1), math.dist(p1, p2); z = T.BEND * min(L1, L2)
    def along(p, a, b, ln):                                # how far along a -> b the point sits, and how far off it
        t = min(1.0, max(0.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (ln * ln)))
        return t * ln, math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    for o in obs:
        g_up, g_low = o.vertex_groups.new(name=up + S), o.vertex_groups.new(name=low + S)
        for v in o.data.vertices:
            p = (v.co.x, v.co.z); (u1, d1), (u2, d2) = along(p, p0, p1, L1), along(p, p1, p2, L2)
            w = sm(((u1 if d1 <= d2 else L1 + u2) - (L1 - z)) / (2 * z))
            g_up.add([v.index], 1.0 - w, 'REPLACE'); g_low.add([v.index], w, 'REPLACE')
        m = o.modifiers.new("rig", 'ARMATURE'); m.object, m.use_deform_preserve_volume = arm, True


def rig(card, roles=None):
    """give a toon_bl Card the standard skeleton and hang every part on its bone. Safe to call again.
    The job of a part is read from its name and where it was drawn (toon_bl draws back to front, the head after the
    body): leg* = a leg, arm* = an arm; inside a face group: lid / pupil / brow / mouth, an eye (a ringed eye's white
    stays put, a solid eye ball looks around, a lidded one shuts up into its lid), anything else = extra (a sweat
    drop); the head shape and all in front of it = head, or hat when named like headwear; everything else (body, every
    piece of clothing) = upper. roles = {"name start": "bone"} overrides, e.g. {"scarf": "head"}."""
    if getattr(card, "arm", None): return card.arm
    kids = lambda: {c.name.split(".")[1]: c for c in card.coll.children}
    if "shut" not in kids(): T.shut_lines(card)
    if "talk_0" not in kids(): T.talk_mouths(card)
    obs = [o for o in card.coll.all_objects if o.type == 'MESH']
    grp = {o: g for g, c in kids().items() for o in c.objects}
    tok = lambda o: o.name.split(".")[1]
    sd = lambda o: "L" if "-1" in tok(o) else "R"
    head = next(o for o in obs if tok(o) == "head" and "ink" not in o.name.split("."))
    eyes = lambda start: {(grp[o], sd(o)) for o in grp if grp[o].startswith("face_") and tok(o).startswith(start)}
    ringed, lidded = eyes("pupil"), eyes("lid")

    def role(o):
        n, g = tok(o), grp.get(o, "")
        for k, v in (roles or {}).items():
            if n.startswith(k): return v
        if n.startswith(("leg", "arm")):
            piece = (o.name.split(".") + [""])[2]
            if piece == "skin": return ("skin:arm." if n.startswith("arm") else "skin:leg.") + sd(o)      # the limb's line: bent by both of its bones
            if n.startswith("arm") and piece == "low" and (o.name.split(".") + ["", ""])[3].startswith("hand"): return "hand." + sd(o)      # the hand and its shapes: on the wrist bone
            if n.startswith("arm"): return ("forearm." if piece == "low" else "arm.") + sd(o)
            return {"low": "shin.", "foot": "foot."}.get(piece, "thigh.") + sd(o)
        if g == "shut": return "shut." + sd(o)
        if g.startswith("talk_"): return "mouth"
        if g.startswith("face_"):
            if n.startswith("tint"): return "head"                # a face that recolours the whole head (rage) stays on the head, it does not slide with the face
            if n.startswith("lid"): return "lid." + sd(o)
            if n.startswith("pupil"): return "pupil." + sd(o)
            if n.startswith("eye"):
                if (g, sd(o)) in ringed: return "eye." + sd(o)
                if (g, sd(o)) in lidded: return "eyelow." + sd(o)
                (xa, xb), (za, zb) = [(min(c), max(c)) for c in zip(*_pts([o]))]
                return ("pupil." if zb - za >= 0.9 * (xb - xa) else "eye.") + sd(o)      # a solid ball looks around; an arc or a line is a shut eye
            if n.startswith("brow"): return "brow." + sd(o)
            return "mouth" if n.startswith(MOUTH) else "extra"
        if o.location.y <= head.location.y + 1e-6: return "hat" if n.startswith(HATS) else "head"
        return "front" if n.startswith(FRONT) else "upper"

    by, job = {}, {}
    for o in obs: job[o] = role(o); by.setdefault(job[o], []).append(o)
    low = lambda group: min(z for _, z in _pts(group))
    have = getattr(card, "joints", {})
    if not all(k in have for k in ("leg-1", "leg1", "arm-1", "arm1")):
        raise ValueError(f"{card.name}: draw its arms and legs with toon_bl limb2 (named leg-1, leg1, arm-1, arm1): a limb needs its joints")
    J = {"leg.L": have["leg-1"], "leg.R": have["leg1"], "arm.L": have["arm-1"], "arm.R": have["arm1"]}
    for k in ("leg.L", "leg.R"):
        th, sn = math.dist(*J[k][:2]), math.dist(*J[k][1:])
        if abs(th - sn) > 0.04 * (th + sn): raise ValueError(f"{card.name}: put the knee of {k} halfway down the leg (thigh {th:.2f}, shin {sn:.2f}): walks and poses count on equal pieces, or the feet slide")
    sole = low([o for o in obs if job[o].split(".")[0] in ("shin", "foot")])
    piv = {"root": (0.0, sole), "upper": (0.0, (J["leg.L"][0][1] + J["leg.R"][0][1]) / 2), "head": (_mid([head])[0], low([head]))}
    for S in "LR":
        piv["legroot." + S] = (J["leg." + S][2][0], sole); piv["hand." + S] = J["arm." + S][2]      # the wrist = where the hand sits
        open_eye = by.get("eye." + S, []) + by.get("pupil." + S, [])
        if open_eye: piv["eye." + S] = piv["pupil." + S] = _mid(open_eye)
        if "lid." + S in by: piv["lid." + S] = piv["eyelow." + S] = _mid(by["lid." + S])      # a lidded eye shuts up into its lid line
    if "mouth" in by: piv["mouth"] = _mid(by["mouth"])
    if "hat" in by: piv["hat"] = (_mid(by["hat"])[0], low(by["hat"]))
    if "front" in by: piv["front"] = (0.0, _mid(by["front"])[1])

    arm = make_armature(card.name + ".rig", piv, card.coll, J); arm.parent = card.root
    arm.animation_data_create().action_blend_type = "COMBINE"      # move_arm's own keys add to the strips, like the strips add to each other
    for b, group in by.items():
        if b.startswith("skin:"): _skin(arm, group, b[5:], J[b[5:]]); continue
        bone = arm.data.bones[b]; inv = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
        for o in group:
            o.parent, o.parent_type, o.parent_bone = arm, 'BONE', b; o.matrix_parent_inverse = inv
            if b.startswith("shut"): o.scale = (GONE, 1.0, GONE)
    for S in "LR":                                         # a jump (the body lifting) pulls the legs longer from the planted feet; a dip leaves them alone
        d = arm.pose.bones["legroot." + S].driver_add("scale", 2).driver
        v = d.variables.new(); v.name, v.type = "lift", 'TRANSFORMS'
        t = v.targets[0]; t.id, t.bone_target, t.transform_type, t.transform_space = arm, "upper", 'LOC_Z', 'LOCAL_SPACE'
        d.expression = f"1 + max(lift - {SLACK}, 0) / {max(J['leg.' + S][0][1] - sole, 0.1):.4f}"
    # the hips' height is keyed on the helper bone `dip`, never in head widths, so long and short legs both keep their
    # feet down: its z = a walk's dip in LEG LENGTHS; its x / y = how much of the THIGH / the SHIN a pose's bend takes
    # away (1 - cos of its swing), each times THIS character's own thigh and shin.
    d = arm.pose.bones["hips"].driver_add("location", 2).driver
    for nm, ch in (("dip", 'LOC_Z'), ("a", 'LOC_X'), ("b", 'LOC_Y')):
        v = d.variables.new(); v.name, v.type = nm, 'TRANSFORMS'
        t = v.targets[0]; t.id, t.bone_target, t.transform_type, t.transform_space = arm, "dip", ch, 'LOCAL_SPACE'
    Lt, Ls = math.dist(*J['leg.L'][:2]), math.dist(*J['leg.L'][1:])
    d.expression = f"dip * {(Lt + Ls) / (2 * WALK_L):.4f} - a * {Lt:.4f} - b * {Ls:.4f}"
    # the turn: one slider, every part driven from it (the engine's rule: one angle, every part in step)
    arm["turn"] = 0.0; arm.id_properties_ui("turn").update(min=-180.0, max=180.0, description="Which way the character faces: 0 = the lens, 90 = screen right, 180 = away")
    def drive(bone, path, index, expr):
        d = arm.pose.bones[bone].driver_add(path, index).driver
        v = d.variables.new(); v.name, v.type = "a", 'SINGLE_PROP'; v.targets[0].id, v.targets[0].data_path = arm, '["turn"]'
        d.expression = expr
    A, H = "radians(a)", "radians(a - 50 * sin(radians(a)) * abs(sin(radians(a))))"      # the head turns less than the body: 40 deg when the body is side-on, so the face stays on the head (ref 13 f496-510)
    drive("face", "location", 0, f"{FACE_R} * sin({H})"); drive("face", "scale", 0, f"max(cos({H}), 0)")
    drive("front", "location", 0, f"{FRONT_R} * sin({A})"); drive("front", "scale", 0, f"max(cos({A}), 0)")
    # BACK VIEW (user 2026-12-04, resource pack 4b: "the hands are mirrored" from behind, fix "in the engine level"): the
    # depth term sin(turn) is 0 at 180 as at 0, so the arm drawn in front of the body stayed in front from behind (a
    # mirrored front view). As he turns away the two arms trade layers: (1 - cos) / 2 = 0 facing, 1 from behind.
    inv = arm.matrix_world.inverted(); bpy.context.view_layer.update()
    ay = {S: [(inv @ o.matrix_world.translation).y for o in obs if tok(o).startswith("arm-1" if S == "L" else "arm1") and (o.name.split(".") + ["", ""])[2] == "skin"] for S in "LR"}      # the arm's own line (the hand shapes on the wrist bone pulled the mean: 0.029 of 0.088)
    swap = (sum(ay["R"]) / len(ay["R"]) - sum(ay["L"]) / len(ay["L"])) if ay["L"] and ay["R"] else 0.0
    for S, sgn in (("L", -1), ("R", 1)):
        for b, X in (("shoulder." + S, J["arm." + S][0][0]), ("legroot." + S, J["leg." + S][0][0])):
            sw = (swap if S == "L" else -swap) if b.startswith("shoulder") else 0.0
            drive(b, "location", 0, f"{X:.4f} * (cos({A}) - 1)"); drive(b, "location", 1, f"{DEPTH * X:.4f} * sin({A})" + (f" + {sw:.4f} * (1 - cos({A})) / 2" if sw else ""))
        v = f"(8 * (cos({A}) + {sgn} * sin({A})))"         # 2026-11-22: never under 0.55 long. At exactly 45 / 135 / 225 / 315 deg one foot had no length at all (seen on the cast's turn sheet)
        drive("foot." + S, "scale", 0, f"max(0.55, min(1, {v})) if {v} >= 0 else min(-0.55, max(-1, {v}))")      # the foot flips to point the way he faces in a couple of frames; it never shrinks away (at 45 deg it had no length: the leg looked cut off)
        (sx, sz), _, (hx_, hz_) = J["arm." + S]; dx, dz = hx_ - sx, sz - hz_      # an arm held out to the side swings round with the body: side-on it hangs, from behind it is mirrored
        # BACK VIEW 2 (user 2026-12-04: "the back side hands are still weird and un natural"): swinging the arm round kept
        # its drawn elbow bend, so from behind the near arm's elbow pointed INTO the body. Facing away, the whole arm is
        # mirrored on its shoulder (scale x -1: elbow, hand shape and pose seen from behind) and the swing works from the
        # mirrored line (s * dx), so at 180 it hangs as the front view's arm does, on the other side.
        # SMOOTH 360 (user 2026-12-04: "360 means 360 in 30fps or 60fps", "the hands should do the same"): the mirror
        # switched in ONE frame at 90 deg (scale x +1 -> -1: the elbow bend and the hand shape popped). Now the arm TURNS
        # about its shoulder's vertical (the bone's own z = the card's z) through side-on, over 60-120 deg, eased (75-105 = 6x the
        # body's speed: smooth but fast; 60-120 = 3x, and the sheet's 45 / 135 views stay as approved), the way
        # the body turns (sign of sin): 0 at the front, 180 at the back. Rz(180) . Ry(phi) . Sy(-1) = the old
        # Ry(-phi) . Sx(-1), so 0 and 180 are exactly the approved poses, and a turn keeps every limb's length (selfcheck);
        # phi = the swing, the same formula front and back (|cos|), continuous at 90. The hand turns back against it
        # (0.96 sin) so side-on it never goes edge-on to a line; it ends mirrored with the arm.
        C0 = math.cos(math.radians(60)); u = f"min(1, max(0, ({C0:.5f} - cos({A})) / {2 * C0:.5f}))"
        th = f"(3.14159265 * {u} * {u} * (3 - 2 * {u}))"; sg = f"(1 if sin({A}) >= 0 else -1)"
        drive("shoulder." + S, "scale", 1, f"(1 if cos({A}) >= 0 else -1)")      # the layer offsets' depth: flips while the arm is edge-on (they sit 0.002 apart)
        drive("shoulder." + S, "rotation_euler", 2, f"{sg} * {th}")
        drive("shoulder." + S, "rotation_euler", 1, f"atan2({dx:.4f}, {dz:.4f}) - atan2({dx:.4f} * abs(cos({A})), {dz:.4f})")
        drive("hand." + S, "rotation_euler", 2, f"-0.96 * {sg} * sin({th})")
    card.arm, card.sole, card.cur, card.face_log = arm, sole, None, []
    in_group = lambda start: {g[len(start):]: list(c.objects) for g, c in kids().items() if g.startswith(start)}
    card.faces, card.talk = in_group("face_"), {int(k): v for k, v in in_group("talk_").items()}
    ang = lambda a, b: math.atan2(b[1] - a[1], b[0] - a[0]); ln = lambda a, b: math.hypot(b[0] - a[0], b[1] - a[1])
    card.limbs = {S: {"len": (ln(*J["arm." + S][:2]), ln(*J["arm." + S][1:])), "rest": (ang(*J["arm." + S][:2]), ang(*J["arm." + S][1:])), "ang": (0.0, 0.0)} for S in "LR"}
    shape = lambda o: next((k for k in ("point", "open") if (o.name.split(".") + ["", ""])[3] == "hand" + k), "knob")
    card.hands = {S: {k: [o for o in by.get("hand." + S, []) if shape(o) == k] for k in ("knob", "point", "open")} for S in "LR"}; card.hand_cur = {"L": "knob", "R": "knob"}
    card.face_mouth = {f: [o for o in group if job[o] == "mouth"] for f, group in card.faces.items()}
    card.jobs = {b: len(g) for b, g in sorted(by.items())}
    card.noblink = {f for f, group in card.faces.items() if not any(job[o].split(".")[0] in ("pupil", "eyelow") for o in group)}   # eyes already shut (arcs, lines)
    return arm


# ---------------------------------------------------------------- the motions ----------------------------------------------------------------
PRE, POST = 4, 10      # frames the face take lasts before / after the hit frame
HEAD_H = 0.866         # head height in head widths (toon_bl head(): 2 x 0.433)
# the body's lift per frame round the hit, in head heights (measured; the big one's last two frames carry its tail to rest)
POP = {-4: -0.026, -3: -0.065, -2: -0.057, -1: -0.030, 0: -0.005, 1: 0.005}
BIG = {-6: -0.02, -5: -0.043, -4: -0.065, -3: -0.082, -2: -0.09, -1: -0.095, 0: -0.043, 1: 0.073, 2: 0.188, 3: 0.24, 4: 0.21,
       5: 0.18, 6: 0.15, 7: 0.11, 8: 0.095, 9: 0.06, 10: 0.035, 11: 0.015}
BIG_W = {0: 0.06, 1: 0.09, 2: 0.12, 3: 0.13, 4: 0.13, 5: 0.12, 6: 0.10, 7: 0.10, 8: 0.09, 9: 0.07, 10: 0.04, 11: 0.02}   # how much bigger the head is
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, x)))
ease = lambda x: 1 - (1 - min(1.0, max(0.0, x))) ** 4      # the engine's easeOut
LR = "LR"


def take_at(g):
    """g = frames since the hit (0 = the first frame of the new face).
    -> eye (sx, sz), mouth (sx, sz), brow lift, extras scale; every one is 1 / 0 outside the take"""
    if g < -PRE + 0.5 or g > POST - 0.5: return (1, 1), (1, 1), 0.0, 1.0
    if g < -0.5:                                   # wind-up on the old face
        a = ((g + PRE) / (PRE - 1)) ** 1.3
        return (1 + 0.06 * a, 1 - 0.85 * a), (1 - 0.15 * a, 1 - 0.3 * a), -0.03 * a, 1.0
    if g < 0.5:                                    # the new face, still squashed
        return (1.12, 0.42), (0.86, 0.72), -0.02, 0.84
    u = g / 1.5; b = u * math.exp(1 - u)           # too big, then settling
    return (1 + 0.14 * b,) * 2, (1 + 0.12 * b,) * 2, 0.035 * b, 1 + 0.14 * b


def _face(lift, wide):
    def make(K):
        g0, g1 = min(min(lift) - 1, -PRE), max(max(lift) + 1, POST)
        for g in range(g0, g1 + 1):
            f = g - g0 + 1; eye, mouth, brow, extra = take_at(g); w = wide.get(g, 0.0)
            for S in LR:
                K("eye." + S, f, scale=(eye[0], 1.0, max(eye[1], 0.36)))        # an eye with no lid squashes to a flat oval, never a hairline
                K("eyelow." + S, f, scale=(eye[0], 1.0, eye[1])); K("lid." + S, f, scale=(eye[0], 1.0, 1.0))
                K("brow." + S, f, loc=(0.0, 0.0, brow))
            K("mouth", f, scale=(mouth[0], 1.0, mouth[1])); K("extra", f, scale=(extra, 1.0, extra))
            K("upper", f, loc=(0.0, 0.0, lift.get(g, 0.0) * HEAD_H))
            K("head", f, scale=(1 + w, 1.0, 1 + (w if g else -w)))              # a shock's first frame is squashed wide
        return 1 - g0
    return make


def _blink(K):
    lid = {1: 1.0, 2: 0.5, 3: 0.001, 4: 0.001, 5: 0.5, 6: 1.0, 7: 1.0}
    brow = {1: 0.0, 2: -0.006, 3: -0.012, 4: -0.012, 5: -0.004, 6: 0.004, 7: 0.0}       # the follow-through the user kept
    for f in range(1, 8):
        for S in LR:
            K("eye." + S, f, scale=(1.0, 1.0, lid[f])); K("eyelow." + S, f, scale=(1.0, 1.0, lid[f]))
            K("shut." + S, f, scale=(1 / GONE, 1.0, 1 / GONE) if f in (3, 4) else (1.0, 1.0, 1.0))
            K("brow." + S, f, loc=(0.0, 0.0, brow[f]))
    return 3


def _dart(sign):
    def make(K):
        for f in range(1, 16):
            on = sign if 2 <= f <= 13 else 0
            for S in LR: K("pupil." + S, f, loc=(0.034 * on, 0.0, 0.0)); K("eyelow." + S, f, loc=(0.03 * on, 0.0, 0.0))
        return 2
    return make


def _breathe(K):
    for f in range(1, 98): K("upper", f, loc=(0.0, 0.0, 0.035 * HEAD_H * math.sin(2 * math.pi * (f - 1) / 96)))      # engine toon.ts: 0.01 x the height (3.5 head heights) each way
    return 1


def _head_drift(K):
    for f in range(1, 152): K("head", f, rot=1.2 * math.sin(2 * math.pi * (f - 1) / 150))
    return 1


def _nodkeys(K, f, hu, pt):
    """hu = the head up on the body, pt = the face sliding down on the head (the engine's headUp and pitch); the hat goes a third as far"""
    K("head", f, loc=(0.0, 0.0, hu * HEAD_H)); K("face", f, loc=(0.0, 0.0, -pt * 0.09 * HEAD_H)); K("hat", f, loc=(0.0, 0.0, -pt * 0.03 * HEAD_H))


def _talk_start(K):
    for g in range(0, 37):
        hu = -0.04 * ease(g / 6) if g < 6 else -0.04 + 0.07 * sm((g - 6) / 20) if g < 26 else 0.03 * (1 - sm((g - 26) / 10))
        pt = 0.25 * ease(g / 6) if g < 6 else 0.25 - 0.45 * sm((g - 6) / 20) if g < 26 else -0.2 * (1 - sm((g - 26) / 10))
        _nodkeys(K, g + 1, hu, pt)
    return 1


def _accent(K):
    for d in range(-2, 7):
        k = sm((d + 2) / 2) * (1 - sm(d / 6)); _nodkeys(K, d + 3, 0.02 * k, -0.2 * k)
        for S in LR: K("brow." + S, d + 3, loc=(0.0, 0.0, 0.04 * k))
    return 3


def _nod(K):
    for g in range(0, 8): k = math.sin(math.pi * g / 7); _nodkeys(K, g + 1, -0.02 * k, 0.6 * k)
    return 1


def _hat_pop(K):
    for g in range(0, 36):
        up = 0.45 * ease(g / 5) if g < 5 else 0.45 * (1 - sm((g - 5) / 28) ** 1.6)
        rock = 9 * math.sin(2 * math.pi * g / 14) * (1 - g / 35)
        land = 1 - 0.08 * max(0.0, 1 - abs(g - 33) / 2)                          # a small squash as it lands
        K("hat", g + 1, loc=(0.05 * math.sin(2 * math.pi * g / 20) * (1 - g / 35), 0.0, up), rot=rock, scale=(1.0, 1.0, land))
    return 1


def _arm_settle(K):
    swing = lambda g: 5 * math.exp(-g / 5) * math.cos(math.pi * g / 5) if 0 <= g < 18 else 0.0
    for g in range(0, 21):
        K("arm.L", g + 1, rot=swing(g)); K("arm.R", g + 1, rot=-swing(g))
        K("forearm.L", g + 1, rot=0.7 * swing(g - 2)); K("forearm.R", g + 1, rot=-0.7 * swing(g - 2))      # the forearm trails the upper arm
    return 1


def _laugh(K):
    for g in range(0, 25):
        ph = (g % 6) / 6; ha = ease(ph / 0.2) if ph < 0.2 else 1 - sm((ph - 0.2) / 0.8)
        if g % 6 == 0: ha = 0.0
        K("head", g + 1, loc=(0.0, 0.0, 0.022 * ha * HEAD_H), rot=2.5 * math.sin(2 * math.pi * g / 12))
        K("face", g + 1, loc=(0.0, 0.0, 0.18 * ha * 0.09 * HEAD_H)); K("hat", g + 1, loc=(0.0, 0.0, 0.03 * ha))
        K("upper", g + 1, rot=4 * math.sin(2 * math.pi * g / 24))
        K("forearm.L", g + 1, rot=4 * ha); K("forearm.R", g + 1, rot=-4 * ha)                 # the hands bob on each ha
    return 1


WALK_N, WALK_L = 24, 0.51      # frames in a walk cycle (two steps); each leg piece in leg lengths (2 % over: the knee never locks)
# engine toon.ts walk branch: stride, foot lift, body bob (leg lengths); lean into the walk, sideways rock (deg); share of the cycle a foot stands
WALKS = {"walk": (0.65, 0.16, 0.032, 6, 3.5, 0.5), "march": (0.886, 0.26, 0.05, 4, 3.5, 0.5), "run": (1.05, 0.42, 0.071, 11, 2.5, 0.38)}      # the engine's run strides 1.31 on legs that stretch; ours keep their length, so 1.05
SEG_AXES = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))      # a limb bone's own x, y, z as columns, in the card's x (right), y (into the picture), z (up)


def _swing(a, A):
    """a limb piece swung `a` rad forward, in the plane he walks in, on a character facing A rad from the lens ->
    the limb bone's turn. A flat drawn piece can do two things: lean toward the lens (it looks shorter) and turn in
    the picture. Facing the lens a step is all lean; side-on it is all turn; in between it is some of each."""
    return Euler((-math.asin(math.sin(a) * math.cos(A)), 0.0, -math.atan2(math.sin(a) * math.sin(A), math.cos(a))), 'XYZ')


def _walk(stride, lift, bob, lean, rock, stand, facing=0.0):
    """the engine's walk (toon.ts bodyFront walk branch, measured on ref 13 f480-550) for a character facing `facing`
    degrees from the lens (0 = at the lens, 90 = screen right; the refs walk at about 3/4). Each leg is two pieces in
    the plane he walks in: the foot stands for half the cycle sliding back at walking speed, then kicks up behind and
    reaches forward; the pieces are 2 % longer than the standing leg, so the knee never locks. Joint turns only."""
    A = math.radians(facing)
    # a walker rides a little low: just low enough for the standing leg to reach the ground through the whole time it stands
    reach = lambda c: 1 - bob * math.cos(4 * math.pi * c) - math.sqrt((2 * WALK_L - 0.004) ** 2 - (stride / 2 - stride * c / stand) ** 2)
    sag = max(bob - 0.012, max(reach(stand * i / 40) for i in range(41)))
    def make(K):
        N, L1 = WALK_N, WALK_L
        for g in range(0, N + 1):
            ph0 = g / N; dip = sag + bob * math.cos(4 * math.pi * ph0)      # + = down: lowest at each footfall
            for S, off in (("L", 0.0), ("R", 0.5)):
                c = (ph0 + off) % 1.0
                if c < stand: fwd, h = stride / 2 - stride * (c / stand), 0.0
                else:
                    q = (c - stand) / (1 - stand)
                    fwd, h = -stride / 2 + stride * (q - math.sin(2 * math.pi * q) / (2 * math.pi)), lift * math.sin(math.pi * q ** 0.75) * (1.15 - 0.5 * q)
                drop = 1.0 - dip - h; d = min(math.hypot(fwd, drop), 2 * L1 - 1e-4); beta = math.atan2(fwd, drop); k = math.acos(d / (2 * L1))
                thigh, shin = _swing(beta + k, A).to_matrix(), _swing(beta - k, A).to_matrix()      # from straight down, + = forward: the knee leads
                K("thigh." + S, g + 1, eul=thigh.to_euler('XYZ')); K("shin." + S, g + 1, eul=(thigh.inverted() @ shin).to_euler('XYZ'))
                K("foot." + S, g + 1, eul=(SEG_AXES @ shin @ SEG_AXES.inverted()).inverted().to_euler('XYZ'))      # the foot stays flat on the ground
                sw = math.cos(2 * math.pi * (c - 0.1))                       # the arm swings against the leg on its side, a little late
                arm = _swing(-math.radians(18 * sw), A).to_matrix(); fore = _swing(math.radians(8 + 8 * max(0.0, sw) - 18 * sw), A).to_matrix()   # the elbow gives on the back swing
                K("arm." + S, g + 1, eul=arm.to_euler('XYZ')); K("forearm." + S, g + 1, eul=(arm.inverted() @ fore).to_euler('XYZ'))
            K("dip", g + 1, loc=(0.0, 0.0, -dip)); K("upper", g + 1, rot=-rock * math.sin(2 * math.pi * ph0) * math.cos(A) + lean * math.sin(A))      # rocks onto the standing leg (seen from the front), leans into the walk (seen from the side)
            K("head", g + 1, rot=1.6 * math.sin(2 * math.pi * (ph0 - 0.07)))
            K("face", g + 1, loc=(0.0, 0.0, -0.4 * math.cos(4 * math.pi * (ph0 - 0.05)) * 0.09 * HEAD_H))
        return 1
    return make


# BODY POSES (board 1_poses.jpg): legs and body only; arms are move_arm's job. In degrees: thigh / shin = swung forward
# from straight down; knee = a bend that keeps the foot under the hip; lean = the body tipped the way he faces (it
# shows from the side); tilt = tipped sideways in the picture; apart = legs spread; lift = off the ground (leg
# lengths); lie = laid on the ground, head toward screen right (+) or left (-). A standing pose keeps its feet on the ground.
POSES = {
    "sit": ("Sitting on a seat half a leg high (raise the character for a higher seat: the legs then dangle). Facing the lens the legs hang and cross (rails 27).", dict(thigh=88, shin=4, cross=20)),
    "crouch": ("Crouching low over something: knees folded, body tipped forward (rails 0).", dict(knee=65, lean=35)),
    "bend": ("Bent over at the hips to push or grab something low (burglar 3).", dict(knee=16, lean=45)),
    "lean_left": ("Leaning to screen left on a cane, an easel, a barrel (horse 21).", dict(tilt=-14)),
    "lean_right": ("Leaning to screen right.", dict(tilt=14)),
    "knock": ("Knock-kneed with fear: knees together, feet apart (duel 16.5).", dict(apart=-12, shin_out=20)),
    "jump": ("Off the ground with the legs apart (no board frame: not measured).", dict(lift=0.4, apart=26, knee=14)),
    "lie_right": ("Flat on the ground, head toward screen right (fold the ground-side arm onto the belly with move_arm), one leg on the ground and one raised (button 49.5: legs about 30 degrees apart).", dict(lie=90, legs=(28, 4))),
    "lie_left": ("Flat on the ground, head toward screen left.", dict(lie=-90, legs=(-4, -28))),
}
GROUNDED = ("sit", "crouch", "bend", "lean_left", "lean_right", "knock")


def _walk_path(stride, lift, bob, lean, rock, stand, facing, X, blend):
    """_walk's legs and body along a hip path X (leg lengths from where he stood, one per frame, never going back) that
    starts and ends at a stand. The feet step BY DISTANCE (phase = how far the hips have gone), so a standing foot stays
    where it stepped at any speed: the start, the stop, a ramp or a dead start. Steps are shortened to a whole number of
    half cycles, so the last foot lands under the hips; the first step swings from the stand, the last one lands at it.
    The body's dip, rock, lean, arms and head come in and go out over `blend` frames. facing = his angle from the lens
    on each frame (one a frame, like X): the lens may move while he walks (2026-11-26)."""
    N, E = len(X) - 1, max(X[-1], 1e-6)
    Dc0 = stride / stand; m = max(1, round(2 * E / Dc0)); m += 2 * E / m > 1.2 * Dc0; Dc = 2 * E / m      # one foot's step: whole half cycles in E, at most 1.2 x the walk's
    st, lf, ph0 = Dc * stand, lift * min(1.0, Dc / Dc0), stand / 2      # ph0: the left foot mid-stance under the hips, the right one about to lift
    ph1 = ph0 + E / Dc
    reach = lambda c: 1 - bob * math.cos(4 * math.pi * c) - math.sqrt((2 * WALK_L - 0.004) ** 2 - (st / 2 - st * c / stand) ** 2)
    sag = max(bob - 0.012, max(reach(stand * i / 40) for i in range(41)))
    hold = lambda k, off: min(max((k - off) * Dc, 0.0), E)
    def foot(ph, off):                                   # -> where the foot is along the walk (leg lengths), its lift
        k = math.floor(ph + off); c = ph + off - k
        if c < stand: return hold(k, off), 0.0
        s0, s1 = max(k - off + stand, ph0), min(k - off + 1, ph1)
        a, b = hold(k, off), hold(k + 1, off)
        if b - a < 1e-9 or s1 - s0 < 1e-9: return a, 0.0
        q = min(1.0, max(0.0, (ph - s0) / (s1 - s0)))
        return a + (b - a) * (q - math.sin(2 * math.pi * q) / (2 * math.pi)), lf * math.sin(math.pi * q ** 0.75) * (1.15 - 0.5 * q)
    def make(K):
        b = max(1, blend)
        for g in range(0, N + 1):
            A = math.radians(facing[g])
            w = sm(min(1.0, g / b, (N - g) / b)); ph = ph0 + X[g] / Dc; L1 = (1.0 + 0.02 * w) / 2      # standing (w 0): straight legs, the rest pose
            feet = {S: foot(ph, off) for S, off in (("L", 0.0), ("R", 0.5))}
            dip = w * (sag + bob * math.cos(4 * math.pi * ph))
            for S, (p, h) in feet.items(): dip = max(dip, 1 - h - math.sqrt(max(0.0, (2 * L1 - 0.004) ** 2 - (p - X[g]) ** 2)))   # low enough to reach every foot
            for S, (p, h) in feet.items():
                fwd = p - X[g]; drop = 1.0 - dip - h; d = min(math.hypot(fwd, drop), 2 * L1 - 1e-4); beta = math.atan2(fwd, drop); k = math.acos(d / (2 * L1))
                thigh, shin = _swing(beta + k, A).to_matrix(), _swing(beta - k, A).to_matrix()
                K("thigh." + S, g + 1, eul=thigh.to_euler('XYZ')); K("shin." + S, g + 1, eul=(thigh.inverted() @ shin).to_euler('XYZ'))
                K("foot." + S, g + 1, eul=(SEG_AXES @ shin @ SEG_AXES.inverted()).inverted().to_euler('XYZ'))
                sw = w * math.cos(2 * math.pi * ((ph + (0.0 if S == "L" else 0.5)) % 1.0 - 0.1))
                arm = _swing(-math.radians(18 * sw), A).to_matrix(); fore = _swing(math.radians(w * 8 + 8 * max(0.0, sw) - 18 * sw), A).to_matrix()
                K("arm." + S, g + 1, eul=arm.to_euler('XYZ')); K("forearm." + S, g + 1, eul=(arm.inverted() @ fore).to_euler('XYZ'))
            K("dip", g + 1, loc=(0.0, 0.0, -dip)); K("upper", g + 1, rot=w * (-rock * math.sin(2 * math.pi * ph) * math.cos(A) + lean * math.sin(A)))
            K("head", g + 1, rot=w * 1.6 * math.sin(2 * math.pi * (ph - 0.07)))
            K("face", g + 1, loc=(0.0, 0.0, -w * 0.4 * math.cos(4 * math.pi * (ph - 0.05)) * 0.09 * HEAD_H))
        return 1
    return make


def _pose(name, facing=0.0):
    """a body pose as a held action, for a character facing `facing` degrees (knees bend the way he faces)"""
    A, q = math.radians(facing), POSES[name][1]
    def make(K):
        k = math.radians(q.get("knee", 0)); t, sh = math.radians(q.get("thigh", 0)) + k, math.radians(q.get("shin", 0)) - k
        ap = q.get("apart", 0); so = q.get("shin_out", ap) - q.get("cross", 0) * abs(math.cos(A))      # legs apart (+) in the picture; cross = the hanging shins cross when he faces the lens
        for f in (1, 2):
            for S, out in (("L", 1), ("R", -1)):
                own = q["legs"][S == "R"] if "legs" in q else None      # legs = each leg's own turn in the picture (a lying figure: one leg on the ground, one up, never one through it)
                thigh = Matrix.Rotation(math.radians(out * ap if own is None else own), 3, 'Z') @ _swing(t, A).to_matrix()
                shin = Matrix.Rotation(math.radians(out * so if own is None else own), 3, 'Z') @ _swing(sh, A).to_matrix()
                K("thigh." + S, f, eul=thigh.to_euler('XYZ')); K("shin." + S, f, eul=(thigh.inverted() @ shin).to_euler('XYZ'))
                K("foot." + S, f, eul=(SEG_AXES @ shin @ SEG_AXES.inverted()).inverted().to_euler('XYZ'))
            down = lambda m: (m @ Vector((0.0, 1.0, 0.0))).y      # how much of a piece still points down
            lose = (0.0, 0.0) if "lift" in q or "lie" in q else (1 - down(thigh), 1 - down(shin))      # hips down by what the bent thigh and shin lose
            K("dip", f, loc=(lose[0], lose[1], q.get("lift", 0.0) * 2 * WALK_L)); K("upper", f, rot=q.get("tilt", 0) + q.get("lean", 0) * math.sin(A))
            if "lie" in q: K("root", f, loc=(0.0, 0.0, 0.28), rot=q["lie"])      # laid along the ground, lifted by half a body so it rests ON it
        return 1
    return make


def _sweat(K):
    for g in range(0, 25): K("extra", g + 1, loc=(0.0, 0.0, -0.08 * (g % 24) / 24))
    return 1


# name: (what it is, how to make it, a loop?)
MOTIONS = {
    "face_change": ("Any face change: the face squeezes, the body dips, the new face lands too big and settles.", _face(POP, {}), False),
    "face_shock": ("A big take: the body sinks, shoots up on stretched legs with a bigger head, comes down.", _face(BIG, BIG_W), False),
    "blink": ("A blink: half, shut, shut, half; the brows dip and bounce back.", _blink, False),
    "dart_left": ("The pupils snap to screen left, hold 12 frames, snap back.", _dart(-1), False),
    "dart_right": ("The pupils snap to screen right, hold 12 frames, snap back.", _dart(1), False),
    "breathe": ("Loop: the body rides one breath every 3.2 s.", _breathe, True),
    "head_drift": ("Loop: the head tips a little, slowly, so a hold is never frozen.", _head_drift, True),
    "talk_start": ("A line starts: the head dips, then the chin comes up.", _talk_start, False),
    "accent": ("A stressed word: a small pop up with the brows.", _accent, False),
    "nod": ("A listener's nod.", _nod, False),
    "hat_pop": ("The hat leaves the head, rises, rocks back down.", _hat_pop, False),
    "arm_settle": ("Both arms swing out after a stop.", _arm_settle, False),
    "laugh": ("Loop: a ha every 6 frames kicks the head up, the body sways, the hat and hands bob.", _laugh, True),
    "sweat_drip": ("Loop: sweat drops slide down.", _sweat, True),
    **{kind + tag: (f"Loop: the {kind}, {how}: knees lead, the swing foot kicks up behind, the body dips at each footfall, arms swing against the legs.", _walk(*WALKS[kind], ang), True)
       for kind in WALKS for tag, ang, how in (("", 0, "facing the lens"), ("_45", 45, "at 3/4, toward screen right"), ("_90", 90, "side-on, toward screen right"))},
    **{name: ("Pose: " + about, _pose(name), True) for name, (about, _) in POSES.items()},
}


def _new_action(name, about, make, loop):
    """one motion as an action on the standard bone names, marked as an asset (made on a throwaway skeleton)"""
    arm = make_armature("TOON_RIG", {}, bpy.context.scene.collection); arm.animation_data_create(); P = arm.pose.bones
    def K(b, f, loc=None, scale=None, rot=None, rx=None, eul=None):
        """rot = a turn in the picture plane, rx = a turn toward (-) / away from (+) the lens, both in degrees; eul = the bone's whole turn"""
        if loc is not None: P[b].location = loc; P[b].keyframe_insert("location", frame=f)
        if scale is not None: P[b].scale = scale; P[b].keyframe_insert("scale", frame=f)
        if eul is not None: P[b].rotation_euler = eul; P[b].keyframe_insert("rotation_euler", frame=f)
        elif rot is not None or rx is not None:
            r, x = math.radians(rot or 0.0), math.radians(rx or 0.0)
            P[b].rotation_euler = (x, 0.0, r) if b.split(".")[0] in SEGS else (x, r, 0.0)
            P[b].keyframe_insert("rotation_euler", frame=f)
    act = bpy.data.actions.new(name); arm.animation_data.action = act
    act["hit"] = make(K)                                 # the frame inside the action that lands on play()'s frame
    act["loop"] = loop
    if loop: a0, a1 = act.frame_range; act.use_frame_range = True; act.frame_start, act.frame_end = a0, a1      # the last key equals the first: the loop joins
    act.use_fake_user = True; act.asset_mark(); act.asset_data.description = about
    arm.animation_data.action = None
    data = arm.data; bpy.data.objects.remove(arm); bpy.data.armatures.remove(data)
    return act


def build_pack(path=PACK):
    """make every motion and save them as assets in motions.blend"""
    acts = [_new_action(name, about, make, loop) for name, (about, make, loop) in MOTIONS.items()]
    bpy.data.libraries.write(path, set(acts), fake_user=True)
    return acts


def _action(name):
    act = bpy.data.actions.get(name)
    if not act:
        with bpy.data.libraries.load(PACK) as (src, dst): dst.actions = [name]
        act = bpy.data.actions[name]
    return act


def _show(obs, on, f):
    for ob in obs:
        ob.hide_viewport = ob.hide_render = not on
        ob.keyframe_insert("hide_viewport", frame=f); ob.keyframe_insert("hide_render", frame=f)


def _switch(old, new, frame):
    """one drawing out, one in, on `frame` (keys on neighbouring frames: nothing to drift between)"""
    _show(old, True, frame - 1); _show(new, False, frame - 1); _show(old, False, frame); _show(new, True, frame)


def set_face(card, face, frame=0):
    """show `face` from `frame` on (a cold switch; play(..., face=) does it with a motion)"""
    rig(card)
    if card.cur is None:
        for name, obs in card.faces.items(): _show(obs, name == face, frame)
    elif face != card.cur: _switch(card.faces[card.cur], card.faces[face], frame)
    card.cur = face; card.face_log.append((frame, face))


def set_hand(card, side, shape, frame):
    """show a hand shape from `frame` on: "knob" (the resting hand of the references), "point" (one finger out along
    the forearm) or "open" (fingers spread: a wave, a stop, a shock). The knob stays under the fingers."""
    rig(card); H = card.hands[side]; cur = card.hand_cur[side]
    for nm in ("point", "open"):
        if nm == cur and nm != shape: _show(H[nm], True, frame - 1); _show(H[nm], False, frame)
        if nm == shape and nm != cur: _show(H[nm], False, frame - 1); _show(H[nm], True, frame)
    card.hand_cur[side] = shape


def turn_hand(card, side, keys):
    """turn a hand at the wrist: keys = [(frame, degrees clockwise), ...]. Blender draws the in-betweens (Bezier keys
    on the bone hand.L / hand.R, movable in the Graph Editor)."""
    rig(card); pb = card.arm.pose.bones["hand." + side]
    for f, deg in keys: pb.rotation_euler[1] = math.radians(deg); pb.keyframe_insert("rotation_euler", index=1, frame=f)


def wave(card, side, f0, f1, pose="one_up"):
    """a wave: the arm swings up, the hand opens, rocks at the wrist every 5 frames, shuts, and the arm comes down"""
    move_arm(card, side, pose, f0); set_hand(card, side, "open", f0 + 7)
    rock = [(f, 1 if i % 2 else -1) for i, f in enumerate(range(f0 + 12, f1 - 12, 5))]
    turn_hand(card, side, [(f0 + 7, 0)] + [(f, 28 * s) for f, s in rock] + [(f1 - 9, 0)])
    fb, base = card.arm.pose.bones["forearm." + side], card.limbs[side]["ang"][1]      # the forearm rocks with the hand, a frame behind it (a hand rocking alone on a still arm looked stuck on)
    for f, s in rock: fb.rotation_euler[2] = base + math.radians(11 * s); fb.keyframe_insert("rotation_euler", index=2, frame=f + 1)
    set_hand(card, side, "knob", f1 - 8); move_arm(card, side, "rest", f1 - 10)


def move_arm(card, side, pose, frame, dur=10, hand=None):
    """swing arm "L" / "R" to `pose` (toon_bl ARMS, or "rest" = as drawn), starting on `frame`. The arm keeps its
    length: the hand reaches the pose's spot by turning the shoulder and the elbow. hand = a hand shape to show as it
    arrives ("point", "open", "knob"; see set_hand). FOUR KEY POSES per joint, Blender
    draws every in-between (Bezier curves, movable in the Graph Editor): where it was, a small wind-up the other way,
    ~10 % past the pose after `dur` frames, the pose. The forearm's keys sit 2 frames later, so it trails."""
    rig(card); L = card.limbs[side]; (L1, L2), sg = L["len"], (-1 if side == "L" else 1)
    wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    if pose == "rest": t1 = t2 = 0.0
    else:
        e, h = T.ARMS[pose]; ex, ez, hx, hz = sg * e[0] * HEAD_H, -e[1] * HEAD_H, sg * h[0] * HEAD_H, -h[1] * HEAD_H
        d = max(abs(L1 - L2) + 1e-4, min(math.hypot(hx, hz), L1 + L2 - 1e-4)); base = math.atan2(hz, hx)      # a spot out of reach = a straight arm toward it
        k = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d)); ways = []
        for s_ in (1, -1):                               # the two ways an elbow can bend: take the one nearer the pose's elbow
            a1 = base + s_ * k; kx, kz = L1 * math.cos(a1), L1 * math.sin(a1)
            ways.append((math.hypot(kx - ex, kz - ez), a1, math.atan2(d * math.sin(base) - kz, d * math.cos(base) - kx)))
        _, a1, a2 = min(ways)
        t1 = wrap(L["rest"][0] - a1); t2 = wrap(L["rest"][1] - a2 - t1)      # clockwise turns: the shoulder, then the elbow on top of it
    c1, c2 = L["ang"]; P = card.arm.pose.bones
    for b, a, b_, lag in (("arm." + side, c1, t1, 0), ("forearm." + side, c2, t2, 2)):
        for g, k in ((-3, 0.0), (0, -0.08), (dur, 1.10), (dur + 6, 1.0)):
            P[b].rotation_euler[2] = a + k * (b_ - a); P[b].keyframe_insert("rotation_euler", index=2, frame=frame + g + (lag if g > -3 else 0))
    L["ang"] = (t1, t2)
    if hand: set_hand(card, side, hand, frame + dur - 2)


def play(card, motion, frame, face=None, until=None, blend=0):
    """play a pack motion with its hit on `frame`. face = the face to change to on the hit; until = for a loop, the
    frame it runs to; blend = frames over which the strip fades in and out (a walk starting from a stand)."""
    rig_ob, act = rig(card), _action(motion); ad = rig_ob.animation_data
    start = int(frame - act["hit"] + 1)
    for tr in ([] if until else list(ad.nla_tracks)) + [None]:      # the first track with room, else a new one; a loop gets its own
        tr = tr or ad.nla_tracks.new()
        try: st = tr.strips.new(motion, start, act); break
        except RuntimeError: continue
    st.action_slot = act.slots[0]; st.extrapolation, st.blend_type = 'NOTHING', 'COMBINE'
    if until: st.repeat = max(1.0, (until - start) / (act.frame_range[1] - act.frame_range[0]))
    if blend: st.use_auto_blend = False; st.blend_in = st.blend_out = blend
    if face: set_face(card, face, frame)
    return st


def face_to(card, frame, angle):
    """key which way the character faces on `frame`: 0 = the lens, 90 = screen right, -90 = screen left, 180 = away.
    Blender eases between two such keys."""
    rig(card).__setitem__("turn", float(angle)); card.arm.keyframe_insert('["turn"]', frame=frame)


def spin(card, f0, f1, a0=0.0, a1=360.0):
    """turn steadily from a0 to a1 degrees over f0..f1 (a key on every frame: an even turn right through the back view)"""
    for f in range(f0, f1 + 1):
        a = a0 + (a1 - a0) * (f - f0) / max(1, f1 - f0); face_to(card, f, (a + 180.0) % 360.0 - 180.0)


def M_fcurves(ob):
    """every curve of an object's own keys (Blender 5 keeps them per slot, inside layers and strips)"""
    act = ob.animation_data.action if ob.animation_data else None
    return [fc for layer in act.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves] if act else []


def walk_speed(card, kind="walk"):
    """how far this character goes per frame at that walk (head widths): the standing foot slides back this fast"""
    P = rig(card).pose.bones
    return WALKS[kind][0] * (P["thigh.L"].bone.length + P["shin.L"].bone.length) / (2 * WALK_L) / (WALK_N * WALKS[kind][5])


def walk(card, f0, f1, kind="walk", toward=0.0, travel=False, blend=6):
    """walk from f0 to f1 facing `toward` degrees (0 = at the lens, 90 = screen right, -90 = screen left; key the same
    angle with face_to). The legs swing in that direction. travel=True also moves the character along it (speeding up
    and slowing down with the legs over `blend` frames, ending where a steady walk at walking speed would), so the
    standing foot stays where it stepped; leave it off when the camera rides along with him. The steps follow the root:
    if the root already moves over f0..f1 (keyed before this call), the feet plant against that path; if it does not,
    they plant against a walking-speed path that speeds up and slows down over `blend` frames (the root keyed later
    like that, or none: a walk on the spot). He starts from a stand and stops in one, feet together (2026-11-25).
    His way is fixed in the world on f0; on every frame the legs take the angle between that way and the lens as the
    camera is keyed NOW, so key the camera (move()) before walk() (2026-11-26)."""
    rig(card); P = card.arm.pose.bones; sc = bpy.context.scene; now = sc.frame_current; r = card.root
    v, A, N = walk_speed(card, kind), math.radians(toward), max(1, f1 - f0)
    b = max(1, blend); w = [min(1.0, (i + 0.5) / b, (N - i - 0.5) / b) for i in range(N)]
    sc.frame_set(f0); bpy.context.view_layer.update()
    way = r.matrix_world.to_3x3() @ Vector((math.sin(A), -math.cos(A), 0.0))      # the way he faces, in the world: the character may be turned to a lens and scaled to a set
    if travel:                                           # a key a frame: the same ground as the old steady keys, eased in and out with the legs
        p0 = r.location.copy(); k = v * N / sum(w); go = 0.0
        r.keyframe_insert("location", frame=f0)
        for i in range(N): go += k * w[i]; r.location = p0 + way * go; r.keyframe_insert("location", frame=f0 + i + 1)
        for fc in M_fcurves(r):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'      # a steady walk: no Bezier easing between the keys, or the feet slide
    X, X0, Af = [], None, []
    for f in range(f0, f1 + 1):                          # how far the root goes along `way` (head widths), as keyed so far; never back
        sc.frame_set(f); bpy.context.view_layer.update(); t = r.matrix_world.translation.copy(); X0 = t if X0 is None else X0
        X.append(max([(t - X0).dot(way) / way.length_squared] + X[-1:]))
        q = r.matrix_world.to_3x3().inverted() @ way      # his way seen from the card on this frame: the card turns to a moving lens, his way stays put (2026-11-26)
        Af.append(toward + (math.degrees(math.atan2(q.x, -q.y)) - toward + 180.0) % 360.0 - 180.0)
    if X[-1] < 0.05 * v * N: X = [0.0] + [v * sum(w[:i + 1]) for i in range(N)]      # the root does not move (yet): walking speed, eased in and out
    sc.frame_set(now)
    unit = 2 * WALK_L / (P["thigh.L"].bone.length + P["shin.L"].bone.length)      # head widths -> leg lengths
    act = _new_action(f"{kind}_{toward:g}_{f0}", f"The {kind} facing {toward:g} degrees, f{f0}-{f1}, from a stand to a stand.",
                      _walk_path(*WALKS[kind], Af, [x * unit for x in X], blend), False)
    st = play(card, act.name, f0)
    card.walks = getattr(card, "walks", []) + [(f0, f1, kind, toward, X)]
    return st


def pose(card, name, f0, f1, toward=0.0, blend=4):
    """hold body pose `name` (POSES) from f0 to f1 on a character facing `toward` degrees. It pops in and out over
    `blend` frames (the refs change pose in 2-6 frames). Arms: move_arm. A lying or jumping pose leaves the ground;
    every other pose keeps the feet where they stood (selfcheck fails the build if they move)."""
    rig(card); nm = name if not toward else f"{name}_{toward:g}"
    if nm not in bpy.data.actions and nm not in MOTIONS: _new_action(nm, f"Pose: {POSES[name][0]} Facing {toward:g} degrees.", _pose(name, toward), True)
    card.poses = getattr(card, "poses", []) + [(f0, f1, name, blend)]
    return play(card, nm, f0, until=f1, blend=blend)


def idle(card, f0, f1):
    """breathing and a slow head drift from f0 to f1, so a standing character is never frozen. For STANDING only:
    end it where a walk starts (the walk has its own body motion). Both fade in and out over 8 frames."""
    play(card, "breathe", f0, until=f1, blend=8); play(card, "head_drift", f0, until=f1, blend=8)


def laugh(card, f0, f1):
    play(card, "face_change", f0, face="laugh"); play(card, "laugh", f0, until=f1)


def say(card, f0, levels):
    """talk from frame f0: one mouth level per frame (0 shut, 1 small, 2 mid, 3 wide, 4 round O, 5 teeth band).
    The face's own mouth steps aside for the line; the head does the line-start dip."""
    rig(card); own, prev = card.face_mouth[card.cur], None
    _show(own, True, f0 - 1); _show(own, False, f0)
    for i, lv in enumerate(list(levels) + [None]):
        if lv == prev: continue
        if prev is not None: _show(card.talk[prev], True, f0 + i - 1); _show(card.talk[prev], False, f0 + i)
        if lv is not None: _show(card.talk[lv], False, f0 + i - 1); _show(card.talk[lv], True, f0 + i)
        prev = lv
    _show(own, False, f0 + len(levels) - 1); _show(own, True, f0 + len(levels))
    play(card, "talk_start", f0)


def say_voice(card, voice, a, b, offset=0):
    """the character speaks the voice's words between voice frames a and b (voice.find("the words") gives them);
    offset = the film frame the voice file starts on. Mouths come from the voice itself (voice.py, the engine's lip
    sync), the head does the line-start dip, and each stressed word gets the accent pop just before it."""
    say(card, a + offset, voice.line(a, b)); last = -99
    for f in voice.stressed(a, b):
        if f - last >= 12: play(card, "accent", f - 1 + offset); last = f


def blinks(card, f0, f1, seed=None):
    """blinks 0.5-2.3 s apart from f0 to f1. Call it LAST: it keeps clear of every face take and of faces whose eyes are shut."""
    rig_ob = rig(card); ad = rig_ob.animation_data
    busy = [(s.frame_start - 3, s.frame_end + 3) for tr in (ad.nla_tracks if ad else []) for s in tr.strips if s.name.startswith("face_")]
    face_at = lambda f: next((n for a, n in reversed(card.face_log) if a <= f), None)
    rs = random.Random(seed if seed is not None else card.name); f = f0 + rs.randint(8, 30)
    while f < f1 - 6:
        if not any(a <= f + d <= b for a, b in busy for d in (-2, 4)) and face_at(f - 2) == face_at(f + 4) and face_at(f) not in card.noblink:
            play(card, "blink", f)
        f += rs.randint(15, 69)


# ---------------------------------------------------------------- the test ----------------------------------------------------------------
def dummy():
    """a TEST DUMMY only (never a cast member): taller, longer legs, a coat with a belt, a cap. It proves the
    pack's motions fit a character and clothes they were not made on."""
    c = T.Card("dummy", seed=21)
    top, bot, sh = -0.40, -1.62, -0.66
    sole = bot - 1.6
    for s, hipx, footx, toe in ((-1, -0.17, -0.20, 0.11), (1, 0.17, 0.19, 0.12)):
        hip, ankle = (hipx, bot + 0.10), (footx, sole + 0.035)
        c.limb2(f"leg{s}", hip, ((hipx + footx) / 2 + s * 0.02, (hip[1] + ankle[1]) / 2), ankle, foot=s * toe)
    c.limb2("arm1", (0.24, sh), (0.43, sh - 0.35), (0.42, sh - 0.71), hand=0.059)      # the far arm, behind the coat. Shoulders sit INSIDE the body's outline, or the arm hangs loose beside it
    coat = T.blob(0.34, 0.61, 3.0, 3.2, egg=0.16, asym=0.03, rot=math.radians(2), noise=0.006, seed=4, cz=(top + bot) / 2)
    c.shaded("body", coat, "#d2603f", T.SH_BODY, off=0.8 * 0.34, soft=0.1 * 0.34, hl=0.24 * 0.34, hl_col="#f3b79d", light=T.LIGHT_H, rings=36)
    c.ink("belt", [(-0.36, -1.12), (0.37, -1.10), (0.37, -1.19), (-0.36, -1.21)], "#3a2a3c")
    c.shaded("buckle", T.blob(0.05, 0.05, 5, 5, seed=2, cx=0.01, cz=-1.155, n=24), "#e8c45a", ink=0.014, rings=3)
    c.limb2("arm-1", (-0.24, sh), (-0.43, sh - 0.35), (-0.42, sh - 0.71), hand=0.059)   # the near arm, over the coat
    T.head(c)
    c.shaded("cap", T.blob(0.40, 0.17, 2.4, 6, seed=6, cx=-0.05, cz=0.49, n=48), "#2f5d8a", (0.7, 0.72, 0.85), off=0.12, soft=0.04, ink=0.02, rings=8)  # lint:ok
    c.shaded("brim", [(x - 0.30, z + 0.365) for x, z in T.ellipse(0.24, 0.045, 32)], "#24476b", ink=0.016, rings=3)
    for name, fn in T.FACES.items():
        fn(c)
        for o in c.group.objects: o.hide_render = o.hide_viewport = name != "calm"
    c.group = c.coll
    return c


def selfcheck(c):
    """the test film must obey the limb rules on every frame, and a blink's shut line must show on shut frames only"""
    sc, P = bpy.context.scene, c.arm.pose.bones
    piece = lambda b: (P[b].tail - P[b].head).length
    sc.frame_set(0); rest = {b: piece(b) for b in P.keys() if b.split(".")[0] in SEGS}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); lift = P["upper"].matrix_basis.translation.z
        for b, r in rest.items():
            k = piece(b) / r; leg = b.split(".")[0] in ("thigh", "shin")
            ok = k >= 1 - 1e-4 if leg and lift > SLACK else abs(k - 1) < 1e-4      # only a jump may pull a leg longer; nothing else changes a limb's length
            assert ok, f"{c.name} f{f}: {b} changed length (x{k:.3f}, body lift {lift:+.3f})"
        shut = P["shut.L"].matrix_basis.to_scale().z > 2
        assert shut == (P["eye.L"].matrix_basis.to_scale().z < 0.01), f"{c.name} f{f}: shut line and open eye disagree"
    sc.frame_set(0); floor = {S: P["foot." + S].head.z for S in LR}
    for f0, f1, name, blend in getattr(c, "poses", []):      # a standing pose keeps its feet on the ground
        if name in GROUNDED:
            for f in range(f0 + blend + 1, f1 - blend):
                sc.frame_set(f)
                for S in LR: assert abs(P["foot." + S].head.z - floor[S]) < 0.04, f"{c.name} pose {name} f{f}: foot {S} is {P['foot.' + S].head.z - floor[S]:+.3f} off the ground"
    for f0, f1, kind, toward, X in getattr(c, "walks", []):      # a foot on the ground stays where it stepped, start and stop included
        A = math.radians(toward)
        for S in LR:
            spots = []
            for f in range(f0, f1 + 1):
                sc.frame_set(f); h = P["foot." + S].head; turning = abs(c.arm["turn"] - toward) > 1      # still turning to the walk's facing: the feet turn with him
                spots.append((h.x * math.sin(A) - h.y * math.cos(A) + X[f - f0], 1e9 if turning else h.z))
            low = min(z for _, z in spots); run = []
            for x, z in spots + [(0.0, low + 1.0)]:
                if z - low < 0.04: run.append(x); continue
                assert not run or max(run) - min(run) < 0.03, f"{c.name} {kind} toward {toward} f{f0}-{f1}: foot {S} slides {max(run) - min(run):.3f} on the ground"
                run = []
    print("SELFCHECK_OK", c.name, "parts per bone:", c.jobs)


LINE = [0, 2, 3, 3, 1, 0, 2, 2, 5, 5, 1, 0, 0, 4, 4, 2, 3, 3, 1, 0, 2, 5, 5, 3, 2, 0, 0, 1, 3, 3, 4, 4, 2, 1, 0, 2, 3, 1, 0, 0]   # a made-up line: no voice yet

if __name__ == "__main__":
    blend, out, *only = sys.argv[sys.argv.index("--") + 1:][:3]      # a third word = only these frames, e.g. 138,192,409
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    build_pack()
    sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, 809
    a, b = T.study(), dummy()                                # two different characters, the same pack motions
    for c, x in ((a, -0.95), (b, 0.75)):
        rig(c); c.root.location = (x, 0.0, -c.sole)           # feet on the ground
        set_face(c, "calm"); idle(c, 0, 400)                 # the idle fades out as the walk fades in
        play(c, "face_shock", 30, face="shock"); play(c, "hat_pop", 31); play(c, "sweat_drip", 34, until=106)
        play(c, "dart_left", 68); play(c, "dart_right", 90)
        play(c, "face_change", 110, face="calm")
    say(a, 125, LINE); play(a, "accent", 133); play(a, "accent", 148)      # the left one talks, the right one listens
    move_arm(a, "R", "one_up", 131); move_arm(a, "R", "rest", 160); play(a, "arm_settle", 174)
    play(b, "nod", 138); play(b, "nod", 158)
    move_arm(b, "R", "point", 180); move_arm(b, "L", "shrug", 184)
    move_arm(b, "R", "rest", 208); move_arm(b, "L", "rest", 210); play(b, "arm_settle", 224)
    move_arm(b, "L", "belly", 230)
    for c in (a, b):
        laugh(c, 230, 284); play(c, "face_change", 286, face="calm")
    move_arm(b, "L", "rest", 284)
    for c in (a, b):
        spin(c, 300, 390)                                        # a full turn-around
        kind = "walk" if c is a else "march"
        face_to(c, 392, 0); face_to(c, 402, 50); walk(c, 398, 438, kind, toward=50)      # the refs' walk: at 3/4
        face_to(c, 438, 50); face_to(c, 448, -90); walk(c, 444, 480, kind, toward=-90)   # then side-on, the other way
        # the body poses (board 1_poses.jpg), each held about a second, then a run
        away = -1 if c is a else 1                               # the two bend, lean and lie AWAY from each other
        face_to(c, 480, -90); face_to(c, 488, 0); pose(c, "sit", 490, 518)
        face_to(c, 518, 0); face_to(c, 524, 60); pose(c, "sit", 522, 550, toward=60)
        pose(c, "crouch", 554, 582, toward=60)
        face_to(c, 580, 60); face_to(c, 588, 0); pose(c, "knock", 588, 610, blend=3)
        face_to(c, 610, 0); face_to(c, 618, 90 * away); pose(c, "bend", 616, 642, toward=90 * away)
        for S in LR: move_arm(c, S, "push", 616, dur=6); move_arm(c, S, "rest", 638, dur=6)      # both hands on something in front
        face_to(c, 642, 90 * away); face_to(c, 650, 0); pose(c, "lean_left" if c is a else "lean_right", 650, 676)
        pose(c, "jump", 680, 700, blend=3)
        for S in LR: move_arm(c, S, "one_up", 678, dur=4); move_arm(c, S, "rest", 698, dur=5)
        # lying: one after the other (a lying figure is longer than the view is wide). The arm on the ground side folds onto the belly, or it would hang through the ground
        if c is a: pose(c, "lie_left", 706, 724, blend=5); arms, f = (("R", "one_up"), ("L", "belly")), 706
        else: pose(c, "lie_right", 728, 746, blend=5); arms, f = (("L", "one_up"), ("R", "belly")), 728
        for S, ap in arms: move_arm(c, S, ap, f, dur=5); move_arm(c, S, "rest", f + 16, dur=5)
        face_to(c, 750, 0); face_to(c, 758, 60); walk(c, 756, 810, "run", toward=60)
        idle(c, 484, 754)
        blinks(c, 0, 810)
        assert all(fc.driver.is_simple_expression for fc in c.arm.animation_data.drivers), "a driver that needs Python will not run when the file is opened"
    selfcheck(a); selfcheck(b)
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    os.makedirs(out, exist_ok=True)
    for f in (map(int, only[0].split(",")) if only else range(sc.frame_start, sc.frame_end + 1)):
        sc.frame_set(f)
        h, x = (6.2, 0.45) if 552 <= f <= 585 else (9.4, 0.25) if 612 <= f <= 646 else (7.6, -1.65) if 702 <= f <= 726 else (8.4, 1.9) if 727 <= f <= 750 else (4.9, 0.0)   # the bend and the lying poses need a wider view
        T.render_sheet(os.path.join(out, f"f{f:03d}.png"), height=h, centre=h / 2 - 0.25, res=(1200, 1504), x=x)
    print("PACK_OK", len(MOTIONS), "motions")

"""THE STAGE: a shot blocked out in Blender before any world exists (the job the three.js animatic did).

A shot is tried on STAND-INS: plain boxes at their true size with their name written on them, a flat ground, a sky
colour. The ground and every box carry 1 m squares in two tones and posts() sets a row of posts: on flat colour a
camera move looks dead (board/CAMERA.md), the squares and posts are what its speed is seen against. The characters, their acting, the camera and the timing are the real ones. It plays in Blender's fast renderer
(EEVEE): a 3-second shot previews in well under a minute. When the shot is right, the real place is built IN THE SAME
FILE where the stand-ins stand and the stand-ins are deleted; camera and acting are not touched and nothing is exported.

    from stage import *
    new_stage(frames=90)
    stand_in("saloon front", (8, 0.4, 6), (0, 6))        # size in metres (wide, deep, tall), where it stands (x, y)
    posts((-4, 2), (-4, 30))                             # a post every 2 m along a line: speed shows against them
    cam = shot_cam([(0, (0.6, -7.5, 1.5), (0, 0, 1.2), 35), (90, (0.2, -5.0, 1.4), (0, 0, 1.3), 35)])
    a = actor(T.study(), (0, 0), cam)                    # a character on the ground at (x, y), turned to the lens
    M.idle(a, 0, 90); M.play(a, "face_shock", 30, face="shock")
    voice_track("voice.wav"); v = M.Voice("voice.wav", "words.json"); M.say_voice(a, v, *v.find("a wooden box"))      # he says those words of the voice-over
    preview("out/demo.mp4")

Axes: x = screen right, y = away from the lens, z = up, in metres. Motion calls: ../characters/motions.py.
"""
import math, os, shutil, subprocess, sys
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "characters"))
import toon_bl as T
import motions as M

HEAD_M = 0.56      # one head width in metres: a 3.1-head character stands about 1.75 m
FILL = "#cbb89d"   # a stand-in's plain colour
MARKS = 1.0        # the side of a stand-in's squares in metres (new_stage sets it)


def _flat(name, colour, glow=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = T.hx4(colour); b.inputs["Roughness"].default_value = 0.9
    b.inputs["Emission Color"].default_value = T.hx4(colour); b.inputs["Emission Strength"].default_value = glow
    return m


def _marked(name, colour, size):
    """a stand-in's colour in squares of `size` metres, every other one a little darker: something to see speed against"""
    m = _flat(name, colour); t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    if size > 0 and not b.inputs["Base Color"].is_linked:
        co, mp, ch = t.nodes.new("ShaderNodeTexCoord"), t.nodes.new("ShaderNodeMapping"), t.nodes.new("ShaderNodeTexChecker")
        mp.inputs["Location"].default_value = (0.37 * size,) * 3      # a face lying exactly on a square's edge would flicker
        ch.inputs["Scale"].default_value = 1.0 / size; ch.inputs["Color1"].default_value = T.hx4(colour)
        ch.inputs["Color2"].default_value = [0.72 * c for c in T.hx4(colour)[:3]] + [1.0]      # linear
        t.links.new(co.outputs["Object"], mp.inputs["Vector"]); t.links.new(mp.outputs["Vector"], ch.inputs["Vector"]); t.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    return m


def new_stage(frames, fps=30, ground="#d8b98f", sky="#8fc8ea", size=(1080, 1920), marks=1.0):
    """an empty stage: flat ground, sky colour, one sun so things throw shadows, the fast renderer, a tall frame.
    marks = the side of the squares on the ground and on every stand-in, in metres (0 = plain colour)"""
    global MARKS; MARKS = marks
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc = bpy.context.scene; sc.frame_start, sc.frame_end, sc.render.fps = 0, frames, fps
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try: sc.render.engine = eng; break
        except TypeError: pass
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.world = bpy.data.worlds.new("stage"); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = T.hx4(sky); bg.inputs[1].default_value = 1.0
    me = bpy.data.meshes.new("ground"); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [[0, 1, 2, 3]])
    me.materials.append(_marked("ground", ground, marks)); sc.collection.objects.link(bpy.data.objects.new("ground", me))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 3.0; sun.rotation_euler = Vector((0.5, 0.35, -0.8)).to_track_quat('-Z', 'Y').to_euler()    # from the upper left, behind the lens: fronts are lit, shadows fall away to the right
    return sc


def stand_in(name, size, at, colour=FILL, label=True):
    """a placeholder for a place or a prop: a plain box at its TRUE size (metres: wide, deep, tall) standing on the
    ground at (x, y) or (x, y, height of its underside), with its name on its front (label=False: no name; label=0.3:
    the name 0.3 m tall, for a number or a word the shot has to read). Named ph_<name>: the real thing is later built
    in its place."""
    w, d, h = size; x, y, z = (tuple(at) + (0.0,))[:3]
    v = [(sx * w / 2, sy * d / 2, sz * h) for sz in (0, 1) for sy in (-1, 1) for sx in (-1, 1)]
    me = bpy.data.meshes.new("ph_" + name); me.from_pydata(v, [], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
    me.materials.append(_marked("stand_in" + colour, colour, MARKS))
    ob = bpy.data.objects.new("ph_" + name, me); ob.location = (x, y, z); bpy.context.scene.collection.objects.link(ob)
    if label:
        cu = bpy.data.curves.new("label_" + name, 'FONT'); cu.body = name; cu.align_x = 'CENTER'; cu.size = label if isinstance(label, float) else min(0.45, max(0.1, min(0.9 * w / max(4, len(name)), 0.6 * h)))      # fits the front it is written on
        cu.materials.append(_flat("label", "#2a2030", glow=1.0))
        tx = bpy.data.objects.new("label_" + name, cu); tx.parent = ob; tx.rotation_euler = (math.radians(90), 0, 0)
        tx.location = (0, -d / 2 - 0.01, max(0.05, h - 1.4 * cu.size)); bpy.context.scene.collection.objects.link(tx)
    return ob


def posts(a, b, every=2.0, size=(0.14, 0.14, 1.2), colour="#5a4636"):
    """a row of plain posts from ground point a to ground point b, one every `every` metres: a lens that travels past
    them shows its speed (a stand-in for a fence, pillars, a row of trees)"""
    n = max(1, round(math.dist(a, b) / every))
    return [stand_in(f"post{len(bpy.data.objects)}", size, (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), colour, label=False) for i in range(n + 1)]


# ---- stand-ins that move by themselves: a door, a crank, a bell, a number that flips ----
def pivot(ob, at):
    """the point a stand-in turns about (a door's hinge, a crank's axle, the hook a bell hangs from), at (x, y, z).
    -> the pivot: turn it with turn_thing()"""
    p = bpy.data.objects.new("pivot_" + ob.name, None); p.location = at; p.empty_display_size = 0.1; bpy.context.scene.collection.objects.link(p)
    bpy.context.view_layer.update(); ob.parent = p; ob.matrix_parent_inverse = p.matrix_world.inverted()
    return p


def turn_thing(ob, axis, keys):
    """turn a stand-in or its pivot about 'X', 'Y' or 'Z': keys = [(frame, degrees), ...]. Blender eases between the keys"""
    i = "XYZ".index(axis)
    for f, d in keys: ob.rotation_euler[i] = math.radians(d); ob.keyframe_insert("rotation_euler", index=i, frame=f)


def shown(ob, f0, f1=None):
    """the stand-in (with its label) is in the picture only from frame f0, and to f1 if given: a padlock snapped on, a number that flips"""
    for o in [ob] + list(ob.children_recursive):
        for f, hide in [(f0 - 1, True), (f0, False)] + ([(f1, True)] if f1 is not None else []):
            o.hide_render = o.hide_viewport = hide; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)


def hold(card, side, name, size, colour=FILL):
    """a small stand-in in a character's hand ("L" / "R"): it rides the hand bone, so it goes where the arm goes (a glass, a key)"""
    ob = stand_in(name, size, (0, 0, 0), colour, label=False); k = card.root.scale[0]
    ob.parent, ob.parent_type, ob.parent_bone = card.arm, 'BONE', "hand." + side; ob.scale = (1 / k,) * 3; ob.location = (0, 0, 0)
    return ob


def shot_cam(keys, sensor=36.0):
    """the shot's camera from key positions; Blender draws the move between them (Bezier curves, editable in the Graph
    Editor). keys = [(frame, where the lens is (x, y, z), what it looks at (x, y, z), lens mm), ...]
    A quick try only. A real take uses ../camera/camera.py: film_cam() + take() (the move library, the tall-frame
    recipes, the level lens)."""
    sc = bpy.context.scene
    cam = bpy.data.objects.new("ShotCam", bpy.data.cameras.new("ShotCam")); aim = bpy.data.objects.new("ShotAim", None)
    sc.collection.objects.link(cam); sc.collection.objects.link(aim); sc.camera = cam; cam.data.sensor_width = sensor
    k = cam.constraints.new('TRACK_TO'); k.target, k.track_axis, k.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
    for f, pos, look, lens in keys:
        cam.location, aim.location, cam.data.lens = pos, look, lens
        cam.keyframe_insert("location", frame=f); aim.keyframe_insert("location", frame=f); cam.data.keyframe_insert("lens", frame=f)
    return cam


def shadow_body(card):
    """a flat drawing turned to the lens throws a sliver of a shadow, or none. So the drawing throws no shadow at all
    and a plain solid body the lens cannot see throws it instead: a ball on the head bone, an egg on the body bone,
    a rod on each leg and arm bone. It moves with the skeleton, so the shadow acts with the character."""
    arm = card.arm; mat = bpy.data.materials.get("shadow_body") or bpy.data.materials.new("shadow_body")
    for o in card.coll.all_objects:
        if o.type == 'MESH': o.visible_shadow = False
    def hang(ob, bone):
        b = arm.data.bones[bone]
        for c in list(ob.users_collection): c.objects.unlink(ob)
        card.coll.objects.link(ob); ob.data.materials.append(mat)
        ob.parent, ob.parent_type, ob.parent_bone = arm, 'BONE', bone
        ob.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
        ob.visible_camera = ob.visible_glossy = False
    def ball(name, centre, radii, bone):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=centre); ob = bpy.context.object; ob.name = name
        ob.scale = radii; hang(ob, bone)
    bx = [(v.co.x, v.co.z) for o in card.coll.all_objects if o.type == 'MESH' and o.name.split(".")[1] == "body" and "ink" not in o.name for v in o.data.vertices]
    (x0, x1), (z0, z1) = [(min(c), max(c)) for c in zip(*bx)]
    ball(card.name + ".sh_head", (-0.057, 0.0, 0.0), (0.47, 0.42, 0.43), "head")
    ball(card.name + ".sh_body", ((x0 + x1) / 2, 0.0, (z0 + z1) / 2), ((x1 - x0) / 2, (x1 - x0) / 2 * 0.85, (z1 - z0) / 2), "upper")
    for bone in ("thigh.L", "thigh.R", "shin.L", "shin.R", "arm.L", "arm.R", "forearm.L", "forearm.R"):
        b = arm.data.bones[bone]; mid = (b.head_local + b.tail_local) / 2
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.03, depth=b.length, location=mid); ob = bpy.context.object; ob.name = f"{card.name}.sh_{bone}"
        ob.rotation_euler = (b.tail_local - b.head_local).to_track_quat('Z', 'Y').to_euler(); hang(ob, bone)


def actor(card, at, cam, ground=0.0, exposure=0.0):
    """put a drawn character on the stage: skeleton on, scaled to a person's height, soles on the ground at (x, y),
    always turned to the lens and upright (a Locked Track constraint), showing its own drawn colours whatever the
    light (look record rule 7), its shadow thrown by an unseen solid body. Returns the card for the motion calls."""
    M.rig(card); r = card.root; k = HEAD_M * getattr(card, "k", 1.0)      # a cast member carries his own head size against an adult's (cast.py: a tall man's head is smaller, a fat man's bigger)
    r.scale = (k,) * 3; r.location = (at[0], at[1], ground - card.sole * k)
    k = r.constraints.new('LOCKED_TRACK'); k.target, k.track_axis, k.lock_axis = cam, 'TRACK_NEGATIVE_Y', 'LOCK_Z'
    shadow_body(card)
    for m in bpy.data.materials:
        n = m.node_tree.nodes.get("FLOOR") if m.node_tree else None
        if n:
            n.inputs[0].default_value = 1.0
            for e in m.node_tree.nodes:
                if e.type == 'EMISSION': e.inputs["Strength"].default_value = 2 ** (-exposure)
    bpy.context.view_layer.update(); M.set_face(card, "calm")
    return card


_BODY_BONES = ("upper", "front", "hips", "thigh", "shin", "foot", "legroot", "arm", "forearm", "hand")


def flat_head(card, step=0.001):
    """THE FLAT ("fake 3D") HEAD (peegun, user 2026-11-30: "ours is still fine with that fake 3d ... i would like the
    head fixed"). Every drawn layer sits 0.002 in front of the one before, and a head carries hundreds (14 faces, 6 talk
    mouths, shut lids, moustache, back hair, hat), so the helmet stood 0.51 card units (~0.29 m) in front of the head
    disc and the faces 0.13-0.49: from a low or high lens they slid off the head (the helmet as a disc over it, the face
    under the brim). This packs the head's layers right onto the head disc: the order is kept, the 14 faces share ONE
    band (only one shows at a time), the talk mouths share the next, then the rest; `step` card units apart (0.001 =
    ~0.6 mm). For the drawn people only: not with body3d / hats3d, which read these depths. Call it right after actor()."""
    obs = [o for o in card.coll.all_objects if o.type == 'MESH' and o.parent_type == 'BONE' and ".sh_" not in o.name
           and not o.parent_bone.split(".")[0] in _BODY_BONES]
    if not obs: return card
    group = {o: next((c.name.split(".", 1)[1] for c in card.coll.children_recursive if o.name in c.objects), "") for o in obs}
    band = lambda g: "face" if g.startswith("face_") else ("talk" if g.startswith("talk_") else g)
    drawn = [o for o in obs if band(group[o]) in ("face", "talk", "shut")]
    lo, hi = (min(o.location.y for o in drawn), max(o.location.y for o in drawn)) if drawn else (0.0, 0.0)
    pre = sorted([o for o in obs if o not in drawn and o.location.y > hi], key=lambda o: -o.location.y)        # the head disc and what is drawn under the faces
    post = sorted([o for o in obs if o not in drawn and o.location.y <= hi], key=lambda o: -o.location.y)      # moustache, back hair, the hat
    top = max(o.location.y for o in obs); was = top - min(o.location.y for o in obs); r = 0
    for o in pre: o.location.y = top - r * step; r += 1
    for b in ("face", "talk", "shut"):
        n = 0
        for g in sorted({group[o] for o in drawn if band(group[o]) == b}):
            mine = sorted([o for o in drawn if group[o] == g], key=lambda o: -o.location.y)
            for i, o in enumerate(mine): o.location.y = top - (r + i) * step
            n = max(n, len(mine))
        r += n
    for o in post: o.location.y = top - r * step; r += 1
    bpy.context.view_layer.update()
    print(f"FLAT_HEAD {card.name}: {len(obs)} head layers, {was:.3f} -> {r * step:.3f} card units deep")
    return card


def flat_body(card, step=0.001, bones=("upper", "front", "hips")):
    """THE FLAT BODY (resource pack step 5, user 2026-12-04: "Characters are broken in the closeup"). flat_head's
    fault on the body: the kit's uniform layers (collar, collar points, webbing, pockets, straps: charkit.uniform) stood
    up to 0.64 card units in front of the body disc, so from a low lens the collar rose over the chin and the straps
    past the shoulders. This packs the layers on the body's own bones onto the body disc, order kept (layers that shared
    a depth keep sharing it), `step` apart. Arms and legs are left alone (their depth is driven by the turn). Checked
    low + chest-height lens at turns 0 / 45 / -90 / 180. Call it with flat_head, right after actor()."""
    obs = sorted([o for o in card.coll.all_objects if o.type == 'MESH' and o.parent_type == 'BONE' and ".sh_" not in o.name
                  and o.parent_bone.split(".")[0] in bones], key=lambda o: -o.location.y)
    if not obs: return card
    top = obs[0].location.y; was = top - obs[-1].location.y; r, prev = 0, None
    for o in obs:
        if prev is not None and abs(o.location.y - prev) > 1e-6: r += 1
        prev = o.location.y; o.location.y = top - r * step
    bpy.context.view_layer.update()
    print(f"FLAT_BODY {card.name}: {len(obs)} body layers, {was:.3f} -> {r * step:.3f} card units deep")
    return card


def stand_tall(cards, f0, f1, amount=0.85, cap=2.2, steps=36, max_angle=60.0):
    """NO SQUASH FROM ABOVE OR BELOW (peegun, user 2026-11-30: "why are characters look like squished when viewed from
    top?"). A drawn person is an upright card turned to the lens about the vertical only (actor's Locked Track), so a
    lens above or below sees it foreshortened: ~71 % tall at 45 deg, 50 % at 60 deg. Billboard games fix it by leaning
    the sprite back to the lens (the Don't Starve look) or by keeping it upright and stretching it to cancel the squash.
    Leaning sends the head back into what stands behind (a trench wall), so this stretches, with the soles kept on the
    ground. A fixed cos() stretch blew the head up toward a close steep lens (h60 test), so the stretch is MEASURED: per
    frame and person, the height / width he fills on screen is compared with his front view, and the card's height is
    scaled (1..cap) until it matches, less `amount` of the way (amount 0.85 leaves a hint of the high angle: a little
    shorter under the head, like a drawing from above). The lens's perspective keeps the head bigger than the feet.
    Up to `max_angle` only (user 2026-11-30: "keep it till 60"): past it the stretch stays at its 60-deg size, so a
    near top-down lens is the "super top angle" case (ask), and the big-head look past it is kept for balloon_head().
    Call it LAST in a shot, after the camera and every key on the people's roots. The unseen shadow body stretches with
    him (a slightly longer shadow from a high lens)."""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = bpy.context.scene; cam = sc.camera; rx, ry = sc.render.resolution_x, sc.render.resolution_y
    def screen(p):
        v = w2c(sc, cam, p); return Vector((v.x * rx, v.y * ry, v.z))
    H, W = {}, 0.6
    for c in cards:                                   # his height (soles to the top of the drawing), once
        r = c.root; r.delta_scale[2] = 1.0; r.delta_location[2] = 0.0; bpy.context.view_layer.update()
        sole = r.matrix_world.translation.z + c.sole * r.matrix_world.to_scale().z
        top = max((o.matrix_world @ Vector(k)).z for o in c.coll.all_objects if o.type == 'MESH' and ".sh_" not in o.name for k in o.bound_box)
        H[c.name] = max(0.5, top - sole)
    for f in range(f0, f1 + 1):
        sc.frame_set(f); C = cam.matrix_world.translation
        for c in cards:
            r = c.root; r.delta_scale[2] = 1.0; r.delta_location[2] = 0.0; bpy.context.view_layer.update()
            k = r.matrix_world.to_scale().z; base = r.matrix_world.translation; sole = Vector((base.x, base.y, base.z + c.sole * k))
            side = Vector((-(C - sole).y, (C - sole).x, 0.0)); side = side.normalized() * (W / 2) if side.length > 1e-6 else Vector((W / 2, 0, 0))
            def ratio(s):                             # screen height / screen width of the card stretched s times
                b, t = screen(sole), screen(sole + Vector((0, 0, H[c.name] * s)))
                if b.z <= 0 or t.z <= 0: return 0.0
                m = sole + Vector((0, 0, 0.5 * H[c.name] * s)); L, R_ = screen(m - side), screen(m + side)
                return (t.xy - b.xy).length / max(1e-6, (R_.xy - L.xy).length)
            d = C - (sole + Vector((0, 0, 0.5 * H[c.name]))); up = math.atan2(abs(d.z), max(1e-6, math.hypot(d.x, d.y)))
            want = (H[c.name] / W) * math.cos(up) ** (1.0 - amount)                 # his front view's shape, with a hint of the angle
            best = min((abs(ratio(1 + (cap - 1) * i / steps) - want), 1 + (cap - 1) * i / steps) for i in range(steps + 1))[1]
            if up > math.radians(max_angle): best = min(best, math.cos(math.radians(max_angle)) ** -amount)      # past 60 deg: no more than at 60
            r.delta_scale[2] = best; r.delta_location[2] = c.sole * k * (1.0 - best)
            r.keyframe_insert("delta_scale", index=2, frame=f); r.keyframe_insert("delta_location", index=2, frame=f)
    return cards


def balloon_head(card, f_take, f_release, size=2.0, faces=("shock", None)):
    """THE BALLOON HEAD, a comedy take (user 2026-11-30: "that ballon looking can be used for like dolly effect with
    combined that cartoon head ballon it will create a comedic effect"; first timing: "no its looking bad time it
    well"). The head bone carries the face and the hat, so its scale inflates the whole drawn head about the neck.
    Timed on the references' shock (board/ACTING.md: eyes shut 2 frames, the ring eyes open, the head at its peak 2
    frames later; a held face stays alive; back down in ~5 frames):
      f_take-2   a blink (eyes shut 2 frames), the head dips to 0.92
      f_take     the new face's eyes open (faces[0]) and the head ZIPS: 1.0 -> size x1.15 in 3 frames
      +3..+11    it settles on `size` with two shrinking bounces (0.94, 1.04)
      hold       alive: a slow 3 % pulse every 8 frames, like a balloon breathing
      f_release  the air goes: down past normal to 0.86 in 4 frames, bounces 1.05, rests on 1.0 by +10;
                 faces[1] (if given) on f_release+2, eyes first.
    Pair it with dolly_zoom() moved over f_take-2 .. f_take+8, so the world stretches on the same frames as the pop."""
    def make(K):
        h = lambda f: f - (f_take - 3) + 1
        keys = [(f_take - 3, 1.0), (f_take - 1, 0.92), (f_take, 0.95), (f_take + 3, size * 1.15), (f_take + 6, size * 0.94),
                (f_take + 9, size * 1.04), (f_take + 11, size)]
        f, up = f_take + 19, True
        while f < f_release - 4: keys.append((f, size * (1.03 if up else 1.0))); up = not up; f += 8
        keys += [(f_release, size), (f_release + 4, 0.86), (f_release + 7, 1.05), (f_release + 10, 1.0)]
        for f, s_ in keys: K("head", h(f), scale=(s_, s_, s_))
        return 1
    act = M._new_action(f"balloon_{card.name}_{f_take}", "Balloon head (stage.balloon_head).", make, False)
    M.play(card, act.name, f_take - 3)
    M.play(card, "blink", f_take - 1)
    if faces[0]: M.set_face(card, faces[0], f_take)
    if faces[1]: M.set_face(card, faces[1], f_release + 2)
    return card


def dolly_zoom(pos, aim, fov, closer, f0, f1):
    """the camera places for a dolly zoom ("vertigo"): the lens travels from `pos` toward `aim` by `closer` (0..1 of the
    way) while its angle widens so the subject at `aim` keeps its size and the world behind stretches away. Returns the
    list for film.move(f0, f1, ...). closer < 0 pulls back and narrows instead (the world closes in)."""
    P, A = Vector(pos), Vector(aim); d0 = (A - P).length; P1 = P + (A - P) * closer; d1 = (A - P1).length
    fov1 = math.degrees(2 * math.atan(math.tan(math.radians(fov) / 2) * d0 / max(1e-3, d1)))
    return [(f0, tuple(P), tuple(A), fov), (f1, tuple(P1), tuple(A), min(120.0, fov1))]


def voice_track(wav, offset=0):
    """the film's voice-over: put on Blender's own sound strip (the saved .blend plays with sound) and into preview()'s clip.
    offset = the film frame the voice file starts on."""
    sc = bpy.context.scene; se = sc.sequence_editor_create()
    getattr(se, "strips", None if hasattr(se, "strips") else se.sequences).new_sound("voice", os.path.abspath(wav), 1, offset)
    sc["voice_wav"], sc["voice_offset"] = os.path.abspath(wav), offset


def preview(path, scale=50, blend=True, samples=16):
    """play the shot to an mp4 with the fast renderer, at `scale` % of the frame size and `samples` passes a frame (edge
    smoothing); also saves the .blend beside it (open it to scrub the shot, move a key, slide a motion strip).
    Prints the seconds a frame. -> seconds a frame"""
    import time
    sc = bpy.context.scene; path = os.path.abspath(path); tmp = path + "_frames"; os.makedirs(tmp, exist_ok=True)
    if blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.splitext(path)[0] + ".blend")
    sc.render.resolution_percentage = scale; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(tmp, "f")
    try: sc.eevee.taa_render_samples = samples
    except AttributeError: pass
    t0 = time.time(); bpy.ops.render.render(animation=True); per = (time.time() - t0) / (sc.frame_end - sc.frame_start + 1)
    sound = ["-itsoffset", str(sc["voice_offset"] / sc.render.fps), "-i", sc["voice_wav"]] if sc.get("voice_wav") else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(sc.render.fps), "-start_number", str(sc.frame_start), "-i", os.path.join(tmp, "f%04d.png"), *sound,
                    "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",      # a 1/3-size frame is 633 high: libx264 refuses odd sizes
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", *(["-c:a", "aac", "-shortest"] if sound else []), path], check=True)
    shutil.rmtree(tmp); print(f"PREVIEW {path}  {sc.frame_end - sc.frame_start + 1} frames, {per:.2f} s a frame at {scale} % and {samples} passes")
    return per

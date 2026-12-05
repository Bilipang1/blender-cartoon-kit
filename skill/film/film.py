"""A SHOT OF A FILM, in one file each: films/<name>/shots/sNN.py. This module only joins the tools that already exist
(stage.py, cast.py, motions.py, camera.py, route_check.py, plan.py); it adds no rules of its own.

THE BLOCKED FILM (user 2026-11-22: "camera + animations + shots planned - they all are connected"): every shot of the
plan is built like this on stand-ins, with the real people, the real acting and the real camera, and rendered with the
quick picture; join.py makes one clip of them and beside.py puts each shot beside its reference row. The detailed
place is built later, where the stand-ins stand.

    import sys; sys.path.append(r"<...>/blender-short/skill/film"); from film import *
    v, cam = open_shot("myfilm", 1)                       # shot 1 of films/myfilm/STORYBOARD.md: its frames come from the plan
                                                          # (or open_shot("myfilm", 0, 125): film frames 0..125 by hand);
                                                          # inside the shot the frames are 0..b-a, and v.find() gives film frames:
                                                          # take SHOT.a off them (at() does it)
    place("street")                                       # the film's stand-ins for that place: def street() in films/myfilm/places.py
    stand_in("gate", (6, 0.5, 5), (0, 8))                 # or a stand-in of this shot only; the real place is built where they stand
    h = actor(cast.get("soldier"), (0, 0), cam)           # a person from the library, on the ground, turned to the lens
    M.idle(h, 0, 125); M.say_voice(h, v, *v.find("some words of the script"), offset=-0)
    move(0, 125, [(0, (0.5, -7, 1.2), (0, 0, 1.3), 40),   # the camera: a FEW places (frame or None, lens, what it faces, angle)
                  (125, (0.2, -4, 1.3), (0, 0, 1.4), 40)], end_on=(0, 0, 1.4))      # refused if route_check finds a stair, a hunt or a backing-off
    close_shot()                                          # -> films/myfilm/out/s01.mp4 (with the voice) and s01.blend, the quick picture

Run a shot:  blender -b --factory-startup --python films/<name>/shots/s01.py
Then:        python join.py <name>      one clip of all shots, joined as the plan says, with the voice and captions
             python beside.py <name>    each shot beside the reference row it follows

THE QUICK PICTURE (QUICK below), measured 2026-11-22 on films/_selftest s02 (5 people, 80 frames, this PC):
    EEVEE, half size (540 x 960), 8 passes a frame = 0.12 s a frame; the whole shot, Blender's start and the build
    included, is done in 16 s.
    Other settings, seconds a frame: half size 16 passes 0.14, 4 passes 0.11 (the same picture), 1 pass 0.10 (stepped
    edges on the outlines); a third of the size 0.10 (faces go soft); full size 16 passes 0.27.
    Workbench 0.08, but it cannot show the characters: it draws them as grey solids and shows the unseen bodies that
    only throw their shadows. So the quick picture is EEVEE.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("stage", "characters", "camera"): sys.path.append(os.path.join(HERE, "..", d))
from stage import *                 # new_stage, stand_in, actor, voice_track, preview, T (drawing), M (motions)
import cast                         # cast.get(name), cast.OUTFITS
import camera
from camera import film_cam, take, route
import route_check
import plan

QUICK = dict(scale=50, samples=8)       # the check picture: what close_shot renders unless told otherwise

FILMS = os.path.abspath(os.path.join(HERE, "..", "..", "films"))
_shot = {}


def open_shot(film, a, b=None, **stage):
    """open_shot(film, n): shot n of the plan (STORYBOARD.md), its frames read from the plan's row.
    open_shot(film, a, b): film frames a..b by hand. Either way those frames of the voice-over become frames 0..b-a of
    a fresh stage. -> (the voice, the camera)"""
    n = None
    if b is None:
        bad = plan.problems(film)
        if bad: raise RuntimeError("the plan is not fit to build from (python film/plan.py " + film + "): " + "; ".join(bad))
        n = a; row = next(r for r in plan.rows(film) if r["n"] == n); a, b = row["a"], row["b"]
    d = os.path.join(FILMS, film); v = M.Voice(os.path.join(d, "voice.wav"), os.path.join(d, "words.json"))
    new_stage(frames=b - a, **stage); voice_track(v.wav, offset=-a); _shot.update(film=film, a=a, b=b, n=n, cam_end=None)
    mine = os.path.join(d, "people.py")                     # the film's own people join the cast (outfit tables: cast.OUTFITS.update)
    if os.path.exists(mine): exec(open(mine, encoding="utf-8").read(), {"OUTFITS": cast.OUTFITS, "KHAKI": cast.KHAKI})
    if os.path.exists(os.path.join(d, "LEGS3D")):           # the film's people get round 3D legs + shoes (characters/legs3d.py; moves.finish builds them)
        import legs3d; legs3d.ON = True
    if os.path.exists(os.path.join(d, "ARMS3D")):           # round 3D arms (characters/arms3d.py; moves.finish builds them after the legs)
        import arms3d; arms3d.ON = True
    return v, film_cam()


def at(voice, text, after=0):
    """the SHOT frames (first, last) of those words of the voice-over: voice.find() with the shot's start taken off"""
    a, b = voice.find(text, after + _shot["a"]); return a - _shot["a"], b - _shot["a"]


def says(card, voice, text, after=0):
    """the character speaks those words of the voice-over (lips from voice.py, the line-start dip, the accent pops)"""
    M.say_voice(card, voice, *voice.find(text, after + _shot["a"]), offset=-_shot["a"])


def faces(card, target, f0=0, f1=None, most=80.0, every=4):
    """the character FACES a thing in the room: another character or a ground point (x, y). Use it for everyone who
    talks, listens, looks or points: a speaker faces his listeners and they face him (user 2026-11-22: "using the 3d
    world like making the characters see or face in certain ways or direction"). Call it AFTER the shot's move()
    calls: the motion pack turns a character by an angle counted from the lens, and the lens moves, so the angle is
    set every few frames from where the lens really is. most = how far he may turn from the lens: 80 keeps his face
    in the picture, 180 lets him show his back (a listener seen over his shoulder). -> the angle on frame f0"""
    f1 = bpy.context.scene.frame_end if f1 is None else f1; first = prev = None
    import json; T_ = target.root.name if hasattr(target, "root") else [round(float(target[0]), 3), round(float(target[1]), 3)]
    card.arm["faces_log"] = json.dumps(json.loads(card.arm.get("faces_log", "[]")) + [[f0, f1, T_, most]])      # gates.py: the facing gate reads it
    for f in sorted(set(list(range(f0, f1, every)) + [f1])):
        L = camera.cam_at(f).pos; C = card.root.location; T = target.root.location if hasattr(target, "root") else target
        u, w = (L[0] - C[0], L[1] - C[1]), (T[0] - C[0], T[1] - C[1])
        a = math.degrees(math.atan2(u[0] * w[1] - u[1] * w[0], u[0] * w[0] + u[1] * w[1]))      # 0 = at the lens, 90 = screen right
        if prev is not None: a = prev + (a - prev + 180.0) % 360.0 - 180.0                      # no spin when it passes straight behind
        a = max(-most, min(most, a)); M.face_to(card, f, a); prev = a; first = a if first is None else first
    return first


def place(name):
    """set up the film's stand-ins for a place: runs def <name>() from films/<film>/places.py, where a place is written
    ONCE for every shot that plays in it (stand_in, posts and the rest of this module are at hand in that file)"""
    ns = dict(globals()); exec(open(os.path.join(FILMS, _shot["film"], "places.py"), encoding="utf-8").read(), ns)
    return world_place(name, ns[name]())


def world_place(name, d):
    """THE WORLD (SKILL.md step 5), asked for with BLENDER_SHORT_WORLD=1: the real place is built where the stand-ins stand
    (films/<film>/world.py, def <name>(d) with the stand-in place's marks and handles) and the stand-ins go. A place
    with no def there stays blocked. The shot file is the same either way. place() calls it; a place a shot builds in
    its own file (not places.py) calls it at the end too, or its world never runs (cannon s20, 2026-11-27). -> d"""
    w = os.path.join(FILMS, _shot["film"], "world.py")
    if os.environ.get("BLENDER_SHORT_WORLD") == "1" and os.path.exists(w):
        sys.path.append(os.path.join(HERE, "..", "world")); import parts
        wns = {k: getattr(parts, k) for k in dir(parts) if not k.startswith("__")}; wns.update(P=parts, FILM_DIR=os.path.join(FILMS, _shot["film"]))
        exec(open(w, encoding="utf-8").read(), wns)
        if name in wns: wns[name](d); _shot["world"] = True; _shot["wns"] = wns
    return d


def prop(name, size, at, colour=FILL):
    """a small thing a SHOT adds and moves by itself (a button that pops off, a coin, a key): a stand-in box in the
    blocked film; with the world on, the real thing if films/<film>/world.py has `def prop_<name>():` (built standing
    on (0, 0, 0), in metres; it returns its parts). Key the returned object's place and turn in the shot file."""
    ob = stand_in(name, size, at, colour, label=False); real = _shot.get("wns", {}).get("prop_" + name)
    if real:
        for o in real(): o.parent = ob
        ob.data = bpy.data.meshes.new("handle")
    return ob


_box_in_hand = hold
def hold(card, side, name, *size_colour):
    """a thing in a character's hand ("L" / "R"). Blocked film: stage.hold()'s stand-in box. With the world on it is the
    REAL thing, if films/<film>/world.py has `def held_<name>():` (call hold() after place()). That def builds the thing
    standing upright with its GRIP at (0, 0, 0), in metres, and returns its parts; it rides the hand and stays upright.
    Size it for the drawing, not for life: a head here is 0.56 m wide, so a glass is about 0.2 m tall or nobody sees it."""
    ob = _box_in_hand(card, side, name, *size_colour); real = _shot.get("wns", {}).get("held_" + name)
    if real:
        # the grip rides the hand 0.12 m in FRONT of the flat drawing (toward the lens): a solid thing centred on the drawing is half behind it, and the head hid the glass at his lips
        bpy.context.view_layer.update(); n = (card.root.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        g = bpy.data.objects.new("grip_" + name, None); h = bpy.data.objects.new("held_" + name, None)
        for e in (g, h): bpy.context.scene.collection.objects.link(e)
        g.matrix_world = Matrix.Translation(ob.matrix_world.translation + n * 0.12); g.parent = ob; g.matrix_parent_inverse = ob.matrix_world.inverted()
        h.constraints.new('COPY_LOCATION').target = g
        for o in real(): o.parent = h
        ob.hide_render = ob.hide_viewport = True
    return ob


def tip(name, keys):
    """a held thing leans in the plane of the picture (a glass at the lips: the references tip the cup, Button 11.8).
    keys = [(frame, degrees toward the right of the picture), ...]. Call it after hold(); with no real thing built
    (the blocked film) it does nothing."""
    import math
    h = bpy.data.objects.get("held_" + name)
    if not h: return
    for f, deg in keys: h.rotation_euler = (0, math.radians(deg), 0); h.keyframe_insert("rotation_euler", frame=f)


def move(f0, f1, way, end_on=None, phases=1, hot=False, rest=(True, True), blur=0.0):
    """the camera for frames f0..f1 of the shot: route() through a few places, measured by route_check before a key is set"""
    m = route(way, rest=rest)
    if not route_check.check(m, f0, f1, places=way, end_on=end_on, hot=hot or not rest[1], quiet=True, phases=phases):
        raise RuntimeError("the camera move failed route_check (see the lines above): change the places, do not show it")
    # A move that starts on the frame the move before ended on (a slow push handed on to a flight, a flight to a
    # hold) keeps that frame as the earlier move's last key and sets its own keys from the next frame on. Writing
    # its first key over that frame cut the earlier move's soft stop short: the lens then arrived at full speed and
    # stopped dead in one frame (measured 2026-11-22: the picture shifting 15, 15, 0.3).
    a = f0 + 1 if _shot.get("cam_end") == f0 else f0
    take(a, f1 + 1, m, free=True, blur=blur); _shot["cam_end"] = f1
    return m


def _one_mouth():
    """ONE MOUTH AT A TIME (cannon notes #65 #69, 2026-11-26): while any talk mouth shows, every mouth part of the faces
    (mouth, tongue, teeth, gap, bite) is hidden. say() hides only the face that is on when the line starts, so a face
    change keyed inside a line (s13: "mocking" on frame 5) brought its own mouth back on top of the talking one."""
    sc = bpy.context.scene; fr = list(range(sc.frame_start - 1, sc.frame_end + 2))
    cards = {}
    for c in bpy.data.collections:
        who, _, grp = c.name.partition(".")
        if grp.startswith("talk_"): cards.setdefault(who, [[], []])[0] += list(c.objects)
    for c in bpy.data.collections:
        who, _, grp = c.name.partition(".")
        if who in cards and grp.startswith("face_"):
            cards[who][1] += [o for o in c.objects if o.name.split(".")[1].startswith(("mouth", "tongue", "teeth", "gap", "bite"))]
    if not cards: return
    seen = {}                                          # read every frame first, key after (a new key would change what the next frame reads)
    for f in fr:
        sc.frame_set(f)
        for who, (talk, own) in cards.items():
            seen[who, f] = (any(not o.hide_render for o in talk), {o: o.hide_render for o in own})
    fixed = 0
    for who, (talk, own) in cards.items():
        bad = [o for o in own if any(seen[who, f][0] and not seen[who, f][1][o] for f in fr)]
        for o in bad:
            for f in fr:
                o.hide_render = o.hide_viewport = seen[who, f][1][o] or seen[who, f][0]
                o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        fixed += len(bad)
    sc.frame_set(sc.frame_start); print("NOTE one_mouth: face mouth parts hidden under talk mouths:", fixed)


def close_shot(film=None, n=None, **picture):
    """render the shot as the quick picture (QUICK; scale= and samples= change it) -> films/<film>/out/sNN.mp4 + .blend"""
    film, n = film or _shot["film"], n or _shot["n"]
    _one_mouth()
    out = os.path.join(FILMS, film, "out"); os.makedirs(out, exist_ok=True)
    if _shot.get("world"):                  # the built place: small check frames through the shot's own camera, no clip (WORLD_FRAMES=12,40  WORLD_SCALE=40)
        import parts; sc = bpy.context.scene; os.makedirs(os.path.join(out, "world"), exist_ok=True)
        if "dress" in _shot["wns"]: _shot["wns"]["dress"]()    # world.py's dress(): the shot's own props and effects get their real look, after the shot built them
        if os.environ.get("WORLD_TIME"): parts.outdoor_time(os.environ["WORLD_TIME"], [tuple(float(v) for v in p.split(",")) for p in os.environ.get("WORLD_LAMPS", "").split(";") if p])      # time-of-day test (2026-11-28), off unless asked; WORLD_LAMPS="x,y,z;x,y,z"
        cast.match_light()                  # the people's painted shade on the side away from this shot's sun (library.blend / library_R.blend)
        if os.environ.get("WORLD_FRAMES") == "all":      # THE FINAL PICTURE (SKILL.md step 6, world/final.py): every frame of the shot with the look -> out/final/sNN.mp4. Frames already there are kept, so a stopped render goes on where it stopped
            fo = os.path.join(out, "final", f"s{n:02d}"); os.makedirs(fo, exist_ok=True); tag = f"s{n:02d}"
            todo = [f for f in range(sc.frame_start, sc.frame_end + 1) if not os.path.exists(os.path.join(fo, f"{tag}_f{f:03d}.png"))]
            parts.stills(fo, tag, todo, scale=int(os.environ.get("WORLD_SCALE", "100")), samples=int(os.environ.get("WORLD_SAMPLES", "64")))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(sc.render.fps), "-start_number", str(sc.frame_start), "-i", os.path.join(fo, tag + "_f%03d.png"),
                            "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", os.path.join(out, "final", tag + ".mp4")], check=True)
            return print("FINAL_SHOT", tag, sc.frame_end - sc.frame_start + 1, "frames,", len(todo), "rendered now")
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "world", f"s{n:02d}_world.blend"))
        return parts.stills(os.path.join(out, "world"), f"s{n:02d}", [int(x) for x in os.environ.get("WORLD_FRAMES", str(sc.frame_end // 2)).split(",")], scale=int(os.environ.get("WORLD_SCALE", "40")), samples=int(os.environ.get("WORLD_SAMPLES", "64")))
    return preview(os.path.join(out, f"s{n:02d}.mp4"), **{**QUICK, **picture})


__all__ = [n for n in dir() if not n.startswith("_") and n not in ("HERE", "os", "sys", "d", "plan")]      # a shot file keeps its own HERE

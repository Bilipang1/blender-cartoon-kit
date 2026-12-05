"""THE CAMERA IN BLENDER: one film camera, its takes, and the check that it frames what it promised.

    from camera import *                     # also brings every move (cam_moves.py) and recipe (cam_shots.py)
    cam = film_cam()                         # once per film, after stage.new_stage(); give `cam` to stage.actor()
    a = actor(T.study(), (0, 0), cam)
    take(0, 90, aerial_drop(subj(a), 20, 6, 46), (56, orbit_move(subj(a), 20, -25, 6, 56, 90)))
    take(90, 200, back_out(feet(b), 90, 150), push_face(feet(b)(150), 150, 200))     # recipes: their promise is remembered
    framecheck()                             # every recipe's subject, measured through the real camera on every frame

A TAKE = frames a .. b-1, a hard cut at a. Its parts, in order: a move (the first part), (start frame, move[, blend
frames]) for each later leg (it blends in from the leg before over 23 frames), or a recipe (it starts at its own `a`).
Blender draws the in-betweens: take() sets keys only where the move needs them (a hold gets two, a push about ten, an impact
shake one per frame) with handles that follow the move, then proves that Blender's own curve stays within about
a pixel of the move on every frame. The keys are ordinary: move them in the Graph Editor.

THE RIG (made by film_cam): CamRig = where the lens is (and its "lens" number, in mm), CamAim = what it looks at,
CamFocus = what is sharp.
The lens stays LEVEL and slides the picture up or down (lens shift) for looks up to 35 degrees up or down, so walls stay
upright like the flat characters; only past 35 degrees does it really tilt. The look point sits 0.16 above the middle.
All of that is done by one constraint and three drivers: drag CamAim or CamRig by hand and the framing follows.

Not here yet (the render / cut step): whip and flight blur (Blender's motion blur), dissolves between takes.
"""
import math, os, sys
from types import SimpleNamespace
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.append(HERE)
from cam_moves import *
from cam_shots import *
from cam_moves import _tanh

SENSOR = 36.0
TOL = 0.0005        # how far Blender's in-betweens may sit from the move, as a share of the distance: about one pixel
RIG = None          # the film's rig (film_cam sets it)
TAKES = []          # every take() of this film, for framecheck()


def _fcurves(idb):
    act = idb.animation_data.action if idb.animation_data else None
    return [fc for layer in act.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves] if act else []


def _fc(idb, path, idx):
    """the F-curve of one keyed number, made if it is not there yet"""
    find = lambda: next((fc for fc in _fcurves(idb) if fc.data_path == path and fc.array_index == (idx or 0)), None)
    fc = find()
    if fc is None:
        idb.keyframe_insert(path, frame=0) if idx is None else idb.keyframe_insert(path, index=idx, frame=0)      # idx None = a single number, not a list
        fc = find(); fc.keyframe_points.remove(fc.keyframe_points[0])
    return fc


def film_cam():
    """the film's one camera. Returns the camera object (the lens position is CamRig's; actors turn to it)."""
    global RIG
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    new = lambda name, data=None: (lambda o: (sc.collection.objects.link(o), o)[1])(bpy.data.objects.new(name, data))
    rig, aim, foc, cam = new("CamRig"), new("CamAim"), new("CamFocus"), new("FilmCam", bpy.data.cameras.new("FilmCam"))
    for e in (rig, aim, foc): e.empty_display_size = 0.2
    aim.location = (0, 5, 0); sc.camera = cam; rig["free"] = 0.0; rig["lens"] = 35.0; rig.id_properties_ui("lens").update(min=1.0, max=2000.0, description="the lens in mm (keyed here, the camera follows)")
    cam.parent = rig; cam.rotation_mode = 'ZXY'; cam.rotation_euler = (math.pi / 2, 0, 0)        # roll (z) first, then tilt (x)
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = cam.data.sensor_width = SENSOR; cam.data.clip_end = 2000
    k = rig.constraints.new('LOCKED_TRACK'); k.target, k.track_axis, k.lock_axis = aim, 'TRACK_Y', 'LOCK_Z'      # level: it only turns
    def driver(idb, path, idx, expr, lens=False):
        d = (idb.driver_add(path, idx) if idx is not None else idb.driver_add(path)).driver
        for n, ob, i in [("cx", rig, 0), ("cy", rig, 1), ("cz", rig, 2), ("ax", aim, 0), ("ay", aim, 1), ("az", aim, 2)]:
            v = d.variables.new(); v.name, v.type = n, 'SINGLE_PROP'; v.targets[0].id, v.targets[0].data_path = ob, f"location[{i}]"
        for n in (("lens",) if lens else ()) + ("free",):
            v = d.variables.new(); v.name, v.type = n, 'SINGLE_PROP'; v.targets[0].id, v.targets[0].data_path = rig, f'["{n}"]'
        d.expression = expr
        if not d.is_simple_expression: raise RuntimeError("camera driver is not a simple expression: " + expr)
    pitch = "atan2(az-cz, sqrt((ax-cx)*(ax-cx)+(ay-cy)*(ay-cy)))"; slide = f"max(-{SHIFT_MAX!r}, min({SHIFT_MAX!r}, {pitch}))*(1-free)"
    driver(cam, "rotation_euler", 0, f"{math.pi / 2!r} + {pitch} - {slide}")                         # the real tilt: only the part past 35 degrees
    driver(cam.data, "shift_y", None, f"(tan({slide})*lens/{SENSOR / 2!r} - {FRAME_UP!r}*(1-free))/2", lens=True)   # the rest slides the picture
    driver(cam.data, "lens", None, "lens", lens=True)                                                # the lens (mm) is keyed on CamRig: a driver may not read its own camera
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = foc; cam.data.dof.aperture_fstop = 128
    RIG = SimpleNamespace(rig=rig, aim=aim, foc=foc, cam=cam); TAKES.clear()
    return cam


def _lens(fov): return (SENSOR / 2) / _tanh(fov)


def _pose(s, focus=None, fstop=128.0):
    """put the rig on one framing, no keys (for the checks and for trying a framing by hand)"""
    RIG.rig.location, RIG.aim.location, RIG.rig["lens"], RIG.cam.rotation_euler[2] = s.pos, s.look, _lens(s.fov), s.roll
    RIG.foc.location = focus or s.look; RIG.cam.data.dof.aperture_fstop = fstop


def _knots(V, tol):
    """the fewest key frames whose smooth in-betweens stay within tol of the move on every frame. A move may change
    speed at once where it starts or ends (it never stops dead), so every frame has its own slope coming in (L) and
    going out (R), and a key is put on the frame that is furthest off."""
    n, C = len(V), range(len(V[0]))
    L = [[(3 * V[i][c] - 4 * V[i - 1][c] + V[i - 2][c]) / 2 if i > 1 else V[min(1, n - 1)][c] - V[0][c] for c in C] for i in range(n)]
    R = [[(-3 * V[i][c] + 4 * V[i + 1][c] - V[i + 2][c]) / 2 if i < n - 2 else V[n - 1][c] - V[max(0, n - 2)][c] for c in C] for i in range(n)]
    K = {0, n - 1}
    def split(i, j):
        if j - i <= 1: return
        h, worst, at = j - i, 1.0, None
        for q in range(i + 1, j):
            u = (q - i) / h; u2, u3 = u * u, u * u * u; T = tol(q)
            a0, a1, a2, a3 = 2 * u3 - 3 * u2 + 1, (u3 - 2 * u2 + u) * h, -2 * u3 + 3 * u2, (u3 - u2) * h
            e = max(abs(a0 * V[i][c] + a1 * R[i][c] + a2 * V[j][c] + a3 * L[j][c] - V[q][c]) / T[c] for c in range(len(T)))
            if e > worst: worst, at = e, q
        if at is not None: K.add(at); split(i, at); split(at, j)
    split(0, n - 1)
    return sorted(K), L, R


def _write(chans, a, V, tol):
    """key the columns of V (one row per frame from a) on chans = [(datablock, path, index), ...]; returns the key count"""
    (K, L, R), b = _knots(V, tol), a + len(V)
    for col, (idb, path, idx) in enumerate(chans):
        fc = _fc(idb, path, idx)
        for j in reversed(range(len(fc.keyframe_points))):
            if a <= fc.keyframe_points[j].co.x < b: fc.keyframe_points.remove(fc.keyframe_points[j], fast=True)      # a take done again replaces its old keys
        for i in K: fc.keyframe_points.insert(a + i, V[i][col], options={'FAST'})
        fc.update(); at = {a + i: n for n, i in enumerate(K)}
        for kp in fc.keyframe_points:
            n = at.get(round(kp.co.x))
            if n is None: continue
            i = K[n]; hl, hr = (i - K[n - 1] if n else 1), (K[n + 1] - i if n + 1 < len(K) else 1); v = V[i][col]
            kp.interpolation = 'CONSTANT' if n + 1 == len(K) else 'BEZIER'       # the last key holds: the next take cuts in
            kp.handle_left_type = kp.handle_right_type = 'FREE'
            kp.handle_left, kp.handle_right = (a + i - hl / 3, v - L[i][col] * hl / 3), (a + i + hr / 3, v + R[i][col] * hr / 3)
        fc.update()
        for i in range(len(V)):                                                   # Blender's own curve against the move, every frame
            if abs(fc.evaluate(a + i) - V[i][col]) > 1.5 * tol(i)[col] + 1e-6:
                raise RuntimeError(f"camera keys: {path}[{idx}] is {abs(fc.evaluate(a + i) - V[i][col]):.5f} off the move on frame {a + i} (allowed {tol(i)[col]:.5f})")
    return len(K)


def take(a, b, *parts, focus=None, blur=0.0, free=False):
    """one take: frames a .. b-1 (a hard cut at a). parts = a move, then (start frame, move[, blend frames]) legs, or
    recipes. focus(f) = the point kept sharp (default: what the lens looks at; a recipe's own focus pull is used).
    blur = how soft the far background is: the blur disc's radius in pixels at 1080 x 1920; 0 = everything sharp.
    free = a plain camera that really tilts and looks straight at its aim (no level lens, no raised look point): for a
    flight up a wall or over a roof, where the refs let the walls lean. framecheck() does not measure a free take."""
    legs, recs = [], []
    for i, p in enumerate(parts):
        if hasattr(p, "box"): recs.append(p); legs.append(Leg(p.a, p.s, 12, i == 0)); focus = focus or p.focus
        elif callable(p):
            if i: raise ValueError("take(): a later leg is (start frame, move[, blend frames])")
            legs.append(Leg(a, p, cut=True))
        else: legs.append(Leg(p[0], p[1], p[2] if len(p) > 2 else 23, i == 0))
    fn = lambda f: run(legs, f)
    S = [fn(f) for f in range(a, b)]; D = [math.dist(s.pos, s.look) for s in S]
    V = [[*s.pos, *s.look, _lens(s.fov), s.roll] for s in S]
    tol = lambda i: [TOL * D[i]] * 6 + [TOL * V[i][6], TOL]                       # TOL of the distance = about TOL x 2000 pixels of picture
    r = RIG; r.rig["free"] = 1.0 if free else 0.0; r.rig.keyframe_insert('["free"]', frame=a)
    for fc in _fcurves(r.rig):
        if fc.data_path == '["free"]':
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    n = _write([(r.rig, "location", 0), (r.rig, "location", 1), (r.rig, "location", 2), (r.aim, "location", 0), (r.aim, "location", 1), (r.aim, "location", 2),
                         (r.rig, '["lens"]', None), (r.cam, "rotation_euler", 2)], a, V, tol)
    F = [focus(a + i) if focus else s.look for i, s in enumerate(S)]; c_mm = 2 * blur / 1920 * SENSOR
    N = [max(0.5, min(128.0, V[i][6] ** 2 / (c_mm * max(1.0, math.dist(S[i].pos, F[i]) * 1000 - V[i][6])))) if blur > 0 else 128.0 for i in range(len(S))]
    _write([(r.foc, "location", 0), (r.foc, "location", 1), (r.foc, "location", 2), (r.cam.data, "dof.aperture_fstop", None)], a, [[*F[i], N[i]] for i in range(len(S))],
           lambda i: [0.01 * max(0.1, math.dist(S[i].pos, F[i]))] * 3 + [0.03 * N[i]])
    TAKES.append(SimpleNamespace(a=a, b=b, fn=fn, recs=recs, keys=n, free=free))
    print(f"TAKE f{a}-{b - 1}: {n} keys for {b - a} frames" + (f", recipes: {' > '.join(x.name for x in recs)}" if recs else ""))
    return fn


def cam_at(f):
    """the framing Blender will really show on frame f, read from the keys (its own in-betweens)"""
    r = RIG; g = lambda idb, path, i, d: next((fc.evaluate(f) for fc in _fcurves(idb) if fc.data_path == path and fc.array_index == i), d)
    lens = g(r.rig, '["lens"]', 0, r.rig["lens"])
    return Shot(tuple(g(r.rig, "location", i, r.rig.location[i]) for i in range(3)), tuple(g(r.aim, "location", i, r.aim.location[i]) for i in range(3)),
                math.degrees(2 * math.atan((SENSOR / 2) / lens)), g(r.cam, "rotation_euler", 2, r.cam.rotation_euler[2]))


def feet(card):
    """a character's feet per frame (x, y, the ground under him), read from his own keys (a walk with travel=True)"""
    r = card.root; fcs = {fc.array_index: fc for fc in _fcurves(r) if fc.data_path == "location"}; z = r.location.z + card.sole * r.scale.z
    return lambda f: (fcs[0].evaluate(f) if 0 in fcs else r.location.x, fcs[1].evaluate(f) if 1 in fcs else r.location.y, z)


def subj(card, f=0):
    """a character as a camera subject on frame f: his feet, and the height that puts the framing's head point on his head"""
    return Subj(feet(card)(f), -card.sole * card.root.scale.z / 0.86)


def framecheck():
    """every recipe's promise, measured on every frame through the keys Blender will play. Prints the list; returns the fails.
      SMALL    the subject fills less of the frame height than its recipe's minimum
      TOPBAND  the subject reaches into the top 8 % (the caption band)
      CUT      the subject is cut by a frame edge (sides allowed where the recipe says so)
      BEHIND   part of the subject is at or behind the lens
    A run under 3 frames is ignored; the first 12 frames of a recipe that blends in are not measured. It measures boxes:
    it says nothing about how the picture looks."""
    pc = lambda x: f"{100 * x:.0f} %"; fails, info = [], []
    for t in TAKES:
        if t.free: info.append(f"take f{t.a}-{t.b - 1}: a free camera: not measured"); continue
        if not t.recs: info.append(f"take f{t.a}-{t.b - 1}: no subject named (a library move, not a recipe): not measured"); continue
        hits, low = {}, 1.0
        for f in range(t.a, t.b):
            k = max((i for i, r in enumerate(t.recs) if r.a <= f < r.b), default=-1)
            if k < 0: continue
            rec = t.recs[k]
            if f >= (rec.until if rec.until is not None else rec.b) or (k > 0 and f < rec.a + 12): continue
            B = bounds(cam_at(f), rec.box(f)); live = f >= (rec.frm if rec.frm is not None else rec.a)
            if B.behind: hits.setdefault(("BEHIND", rec.name), []).append((f, 0)); continue
            if live: low = min(low, B.h)
            if live and B.h < rec.min - 0.005: hits.setdefault(("SMALL", rec.name, rec.min), []).append((f, B.h))
            if B.y1 > TOP + 0.01: hits.setdefault(("TOPBAND", rec.name), []).append((f, B.y1))
            over = max(-1 - B.y0, 0 if rec.sides else max(-1 - B.x0, B.x1 - 1))
            if over > 0.01: hits.setdefault(("CUT", rec.name), []).append((f, over))
        for key, L in hits.items():
            runs, cur = [], [L[0]]
            for x in L[1:]:
                if x[0] - cur[-1][0] <= 1: cur.append(x)
                else: runs.append(cur); cur = [x]
            for r in runs + [cur]:
                if len(r) < 3: continue
                w = min(v for _, v in r) if key[0] == "SMALL" else max(v for _, v in r)
                why = {"SMALL": lambda: f"the subject fills {pc(w)} of the frame height, its recipe promises {pc(key[2])}", "TOPBAND": lambda: f"the subject's top is {pc((1 - w) / 2)} from the frame top (the top 8 % is the caption band)",
                       "CUT": lambda: f"the subject runs {pc(w / 2)} of the frame past an edge", "BEHIND": lambda: "part of the subject is behind the lens"}[key[0]]()
                fails.append(f"{key[0]:8s} f{r[0][0]}-{r[-1][0]} ({key[1]}): {why}")
        info.append(f"take f{t.a}-{t.b - 1}: {' > '.join(r.name for r in t.recs)}; subject at least {pc(low)} of the frame height")
    print("\n".join(["FRAMECHECK", *("  FAIL " + x for x in fails), *("  " + x for x in info),
                     f"FRAMECHECK FAIL ({len(fails)})" if fails else "FRAMECHECK PASS (the subject boxes are framed as promised; this says nothing about how the picture looks)"]))
    return fails


def rigcheck(n=400, seed=7):
    """is the Blender rig the same lens as the maths (cam_shots.project)? Random framings, level and steep, rolled and
    not: where a point lands through the real camera against where the maths puts it. Returns the worst difference
    (in frame heights); raises if it is more than a hundredth of a pixel."""
    import random
    rs = random.Random(seed); sc = bpy.context.scene; worst = 0.0; done = 0
    while done < n:
        s = Shot((rs.uniform(-30, 30), rs.uniform(-30, 30), rs.uniform(0.2, 60)), (rs.uniform(-30, 30), rs.uniform(-30, 30), rs.uniform(-5, 40)), rs.uniform(30, 70), rs.choice((0.0, rs.uniform(-0.12, 0.12))))
        p = (rs.uniform(-40, 40), rs.uniform(-40, 40), rs.uniform(-5, 50)); x, y, z = project(s, p)
        if z < 0.5 or abs(x) > 3 or abs(y) > 3: continue
        _pose(s); bpy.context.view_layer.update(); co = world_to_camera_view(sc, RIG.cam, Vector(p))
        worst = max(worst, abs(co.x - (x + 1) / 2), abs(co.y - (y + 1) / 2), abs(co.z - z) / max(1.0, z)); done += 1
    if worst > 5e-6: raise RuntimeError(f"camera rig: the Blender camera and the maths differ by {worst:.2e} of the frame")
    print(f"RIGCHECK_OK {n} framings, worst difference {worst:.1e} of the frame")
    return worst

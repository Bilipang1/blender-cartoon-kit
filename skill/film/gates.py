"""ANY FILM (made on pee-gun 2026-12-03): THE QUALITY GATES, run inside the user's open timeline scene on ONE shot's frames (user 2026-12-03:
"collisions hand animations like overall quality ... in the polish section we only work on the look ... so this things
need to be perfect"; CHUNK1_IMPROVE.md "Quality gates"). Nothing is rendered, nothing is changed.
    G = runpy.run_path(r"<...>/films/peegun/gates.py"); G["run"](2, holds=[("partner", "our gun grip")])
-> {"collide": {...}, "hands": {...}, "pops": [...], "legs": [...], "join": {...}}
collide: bazooka/collide.py's test (a point > 3 cm inside the other thing, counted only in frame), on objects tagged
         "sNN|" and seen. hands: per frame, the shown hand knob nearest to the held thing vs that thing's surface (> 2 cm
         = a gap). pops: a bone's screen move > 20 px (1080 wide) and > 3 x its neighbours (films/_iktest jumps.py).
legs: the feet on the other sides of the hips on screen (crossed). self: a hand sunk into his OWN body. join: each person's screen jump from the shot
         before's last frame to this shot's first frame (the same person in both)."""
import json, math, os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as w2c

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = ("flame", "fire", "flash", "drip", "spit", "sweat", "spark", "glow", "steam", "water", "smoke", "dust", "puff",
        "stream", "arc", "spray", "drop", "star", "caption", "light", "case", "fly ", "line", "crown", "splash")
DEPTH = 0.03
RAYS = (Vector((0.13, 0.21, 1)).normalized(), Vector((1, 0.17, -0.11)).normalized(), Vector((-0.19, -1, 0.07)).normalized())
BONES = ("head", "forearm.L", "forearm.R", "thigh.L", "thigh.R", "foot.L", "foot.R")


def _top(o):
    while o.parent: o = o.parent
    return o


def _window(n):
    sc = bpy.context.scene; ms = sorted(sc.timeline_markers, key=lambda m: m.frame)
    i = next(k for k, m in enumerate(ms) if m.name == f"s{n:02d}")
    if i + 1 < len(ms): return ms[i].frame, ms[i + 1].frame - 1
    # the LAST shot built: its own end, where timeline._window hides its camera again (was sc.frame_end: the whole film,
    # ~1700 frames for an 80-frame shot, 2026-12-04 pee-gun s02: 8 min a gate run)
    cam = bpy.data.objects.get(f"s{n:02d}|FilmCam"); ad = cam and cam.animation_data
    ks = [k.co.x for l in (ad.action.layers if ad and ad.action else []) for st in l.strips for cb in st.channelbags for c in cb.fcurves
          if c.data_path == "hide_viewport" for k in c.keyframe_points if k.co.y > 0.5 and k.co.x > ms[i].frame]
    return ms[i].frame, (int(min(ks)) - 1 if ks else sc.frame_end)


def _people(tag):
    return {a.name[len(tag):].split(".")[0]: a for a in bpy.data.objects if a.name.startswith(tag) and a.type == "ARMATURE"}


def _px(sc, p):
    c = w2c(sc, sc.camera, p); return Vector((c.x * 1080, (1 - c.y) * 1920)), (0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0)


def _world(o, dg):
    e = o.evaluated_get(dg); m = e.to_mesh(); M = e.matrix_world
    vs = [M @ v.co for v in m.vertices]; ps = [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear()
    if not vs: return None
    lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
    return {"v": vs, "p": ps, "lo": lo, "hi": hi, "t": None}


def _tree(W):
    if W["t"] is None: W["t"] = BVHTree.FromPolygons(W["v"], W["p"])
    return W["t"]


def _inside(t, v):
    votes = 0
    for d in RAYS:
        n, o = 0, v.copy()
        for _ in range(48):
            loc, _, _, _ = t.ray_cast(o, d)
            if loc is None: break
            n += 1; o = loc + d * 1e-4
        votes += n % 2
    return votes >= 2


def _deepest(A, B):
    best = None; t = _tree(B); lo, hi = B["lo"], B["hi"]
    for v in A["v"]:
        if not all(lo[i] <= v[i] <= hi[i] for i in range(3)): continue
        loc, _, _, d = t.find_nearest(v)
        if loc is None or d <= DEPTH or (best and d <= best[0]) or not _inside(t, v): continue
        best = (d, v)
    return best


def _touch(A, B, pad=0.03):
    return all(A["lo"][i] - pad <= B["hi"][i] and B["lo"][i] - pad <= A["hi"][i] for i in range(3))


def collide(n, step=3, frames=None):
    sc = bpy.context.scene; tag = f"s{n:02d}|"; f0, f1 = _window(n); hits = {}; static = {}
    pnames = sorted(_people(tag), key=len, reverse=True)
    person_of = lambda nm: next((p for p in pnames if nm.startswith(p + ".") or nm == p), None)
    KEEP = ("body", "head", "skin.core", ".low.hand", "cap", "helmet", "hat")          # the solid parts of a person (face layers, lit copies, hair are not)
    sbox = {}
    for f in (frames or range(f0, f1 + 1, step)):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); parts, solids = {}, []
        for o in sc.objects:
            if not o.name.startswith(tag) or o.type != "MESH" or not o.visible_get(): continue
            nm = o.name[len(tag):].lower()
            if any(s in nm for s in SKIP) or ".ink" in nm or nm.endswith(".o") or ".o." in nm or ".sh_" in nm: continue
            who = person_of(nm)
            if who and not any(k in nm for k in KEEP) or (who and ("lit" in nm or "layer" in nm or "flat" in nm)): continue
            mv = who is not None or _moving(o)
            if not mv and nm in sbox: box = sbox[nm]
            else:
                e = o.evaluated_get(dg); cs = [e.matrix_world @ Vector(c) for c in e.bound_box]
                box = {"lo": Vector([min(c[i] for c in cs) for i in range(3)]), "hi": Vector([max(c[i] for c in cs) for i in range(3)]), "o": o, "W": None}
                if not mv: sbox[nm] = box
            (parts.setdefault(who, []) if who else solids).append((nm, box))
        def W(b):
            if b["W"] is None: b["W"] = _world(b["o"], dg) or {"v": [], "p": [], "lo": b["lo"], "hi": b["hi"], "t": None}
            return b["W"]
        names = sorted(parts)
        for i, who in enumerate(names):
            for pn, Pb in parts[who]:
                others = [(sn, S) for sn, S in solids] + [(f"{w2}:{qn}", Q) for w2 in names[i + 1:] for qn, Q in parts[w2]]
                for sn, Sb in others:
                    if not _touch(Pb, Sb): continue
                    if ".low." in pn and ("grip" in sn or "bucket" in sn or "cane" in sn): continue      # a hand on what it holds
                    P, S = W(Pb), W(Sb)
                    if not P["v"] or not S["v"]: continue
                    h = _deepest(P, S) or _deepest(S, P)
                    if not h: continue
                    xy, seen = _px(sc, h[1])
                    if not seen: continue
                    k = f"{who}:{pn.split('.', 1)[-1]} x {sn}"
                    r = hits.setdefault(k, {"frames": [], "depth": 0.0, "at": None})
                    r["frames"].append(f)
                    if h[0] > r["depth"]: r["depth"], r["at"] = round(h[0], 3), (f, [round(xy.x), round(xy.y)])
    return dict(sorted(hits.items(), key=lambda kv: -kv[1]["depth"]))


def _parents(o):
    while o.parent: o = o.parent; yield o


def _moving(o):
    for p in [o] + list(_parents(o)):
        if p.animation_data and (p.animation_data.action or p.animation_data.nla_tracks): return True
    return False


def _hand(arm, tag, dg_side=None):
    """the shown hand knobs of this person: [(side, centre)]"""
    who = arm.name[:-len(".rig")] if arm.name.endswith(".rig") else arm.name
    out = []
    for o in bpy.data.objects:
        if o.name.startswith(who + ".arm") and ".low.hand" in o.name and not o.name.endswith(".o") and ".o." not in o.name and o.visible_get():
            out.append((o.name.split(".arm")[1].split(".")[0], sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8))
    return out


def hands(n, holds, step=1, most_px=10):
    """holds = [(person, object-name part, f0, f1)]; frames of the film (None = the whole shot). Measured IN THE PICTURE:
    a flat card's arm meets its spot on screen, its depth slides with the lens (s02 pass 2d: the same fist sat 3 to 15 cm
    off the grip in 3D while it sat on it on screen), so a 3D gap is no test. Per frame: the screen gap from the shown
    fist's edge to the held thing (px at 1080 wide; > most_px = a floating fist), and whether something else stands
    between the lens and the fist (hidden = the fist sunk into or behind a thing)."""
    sc = bpy.context.scene; tag = f"s{n:02d}|"; f0, f1 = _window(n); P = _people(tag); out = {}
    for who, thing, a, b in holds:
        arm = next(v for k, v in P.items() if who in k); tg = [o for o in bpy.data.objects if o.name.startswith(tag) and thing in o.name and o.type == "MESH"]
        mine = {o.name for o in bpy.data.objects if o.name.startswith(arm.name[:-4] + ".") or o.name == arm.name}
        gaps, hidden = [], []
        for f in range(a or f0, (b or f1) + 1, step):
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); best = None
            pts = [_px(sc, o.matrix_world @ v.co)[0] for o in tg if o.visible_get() for v in o.data.vertices]
            if not pts: continue
            for o in bpy.data.objects:
                if not (o.name.startswith(arm.name[:-4] + ".arm") and ".low.hand" in o.name and not o.name.endswith(".o") and ".o." not in o.name and o.visible_get()): continue
                cs = [_px(sc, o.matrix_world @ Vector(c))[0] for c in o.bound_box]; c = sum(cs, Vector((0, 0))) / 8
                if not (0 <= c.x <= 1080 and 0 <= c.y <= 1920): continue                      # a fist out of the frame is not judged
                r = max((p - c).length for p in cs) * 0.5
                g = max(0.0, min((p - c).length for p in pts) - r)
                C = sc.camera.matrix_world.translation; W_ = sum((o.matrix_world @ Vector(k) for k in o.bound_box), Vector()) / 8; d = W_ - C
                hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, C, d.normalized(), distance=d.length - 0.02)
                blk = ob.name if hit and ob and ob.name not in mine and not any(s in ob.name.lower() for s in SKIP) else None
                if blk:                                                                        # the held thing hidden by the same thing too = the lens is on the far side: natural
                    tv = min((o2.matrix_world @ v.co for o2 in tg if o2.visible_get() for v in o2.data.vertices), key=lambda q: (_px(sc, q)[0] - c).length)
                    dt = tv - C; h2, _l, _n2, _i2, ob2, _m2 = sc.ray_cast(dg, C, dt.normalized(), distance=dt.length - 0.01)
                    if h2 and ob2 and ob2.name == blk: blk = None
                if best is None or g < best[0]: best = (g, blk)
            if best is None: continue
            if best[0] > most_px: gaps.append((f, round(best[0])))
            if best[1]: hidden.append((f, best[1][len(tag):]))
        out[f"{who} on {thing}"] = {"gap_frames": gaps[:12], "n_gap": len(gaps), "hidden": hidden[:12], "n_hidden": len(hidden), "ok": not gaps and not hidden}
    return out


def track(n, frames=None):
    sc = bpy.context.scene; tag = f"s{n:02d}|"; f0, f1 = _window(n); P = _people(tag); S = {}
    for f in (frames or range(f0, f1 + 1)):
        sc.frame_set(f)
        for who, a in P.items():
            for b in BONES:
                pb = a.pose.bones.get(b)
                if pb is None: continue
                xy, seen = _px(sc, a.matrix_world @ (pb.tail if b.startswith("forearm") else pb.head))
                S.setdefault((who, b), {})[f] = (xy, seen)
    return S


def pops(S):
    out = []
    for (who, b), T in S.items():
        fs = sorted(T)
        m = {f: (T[f][0] - T[g][0]).length for g, f in zip(fs, fs[1:])}
        for f in fs[2:-2]:
            nb = sorted([m[g] for g in (f - 3, f - 2, f - 1, f + 1, f + 2, f + 3) if g in m])
            if not nb: continue
            med = nb[len(nb) // 2]
            if m.get(f, 0) > 20 and m[f] > 3 * max(med, 2) and T[f][1] and T[f - 1][1] and sc_cut(f) is False:
                out.append((who, b, f, round(m[f]), round(med, 1)))
    return out


def sc_cut(f):
    return any(m.frame == f for m in bpy.context.scene.timeline_markers)      # the first frame of a shot is a camera change, not a pop


def legs(S):
    out = []
    for who in {w for w, _ in S}:
        L, R, A, B = S.get((who, "foot.L")), S.get((who, "foot.R")), S.get((who, "thigh.L")), S.get((who, "thigh.R"))
        if not (L and R): continue
        for f in sorted(L):
            if not (L[f][1] and R[f][1]): continue
            hipx = None
            if A and B: hipx = (A[f][0].x - B[f][0].x)
            fx = L[f][0].x - R[f][0].x
            if hipx is not None and abs(fx) > 8 and abs(hipx) > 8 and (fx > 0) != (hipx > 0): out.append((who, f))
    return out


def join(n):
    """each person's head on screen: last frame of the shot before vs the first frame of this one"""
    f0, _ = _window(n); prev = next((m for m in sorted(bpy.context.scene.timeline_markers, key=lambda m: -m.frame) if m.frame < f0), None)
    if not prev: return {}
    k = int(prev.name[1:]); A = track(k, [f0 - 1]); B = track(n, [f0]); out = {}
    for (who, b), T in B.items():
        if b != "head" or (who, b) not in A: continue
        out[who] = round((T[f0][0] - A[(who, b)][f0 - 1][0]).length)
    return out


OWN = ("body", "3d_leg", "3d_boot")      # his own body and legs (not the head: the arm tool keeps a raised arm behind the head by design)


def self_hands(n, step=1, facing=75.0):
    """HANDS INSIDE HIS OWN BODY (user 2026-12-03: "collision also means hands going inside the body, not only other props
    with the character"). Measured IN THE PICTURE like hands(): the drawn body is flat, so "inside" = the shown hand knob is
    covered by the same man's own body / head / 3D leg (the ray from the lens to the knob's centre hits his own drawing
    first) while he faces the lens (|turn| < `facing`: the arms are drawn in front of the body then; turned away or
    side-on, a hand behind his body is right). The unseen shadow body (.sh_) is no cover.
    -> {person: [(frame, side, what covers it)]}"""
    sc = bpy.context.scene; tag = f"s{n:02d}|"; f0, f1 = _window(n); P = _people(tag); out = {}
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); L = sc.camera.matrix_world.translation
        for who, arm in P.items():
            t = float(arm.get("turn", 0.0)); t = (t + 180.0) % 360.0 - 180.0
            if abs(t) >= facing: continue
            me = arm.name[:-len(".rig")] if arm.name.endswith(".rig") else arm.name
            for side, c in _hand(arm, tag):
                if not _px(sc, c)[1]: continue
                dv = c - L; hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, L, dv.normalized(), distance=dv.length - 0.005)
                if not (hit and ob): continue
                nm = ob.name
                if nm.startswith(me + ".") and ".sh_" not in nm and any(k in nm[len(me):] for k in OWN) and "hand" not in nm and ".arm" not in nm:
                    out.setdefault(who, []).append((f, side, nm[len(me) + 1:]))
    return out



def arms_body(n, step=1, most=0.02):
    """ARMS THROUGH HIS OWN BODY IN 3D (2026-12-03, the user: "hands going through the body"; the math of ik.reach body=True):
    per frame, each arm's upper bone (past its first 30 %, the joint sits inside) and forearm against his hidden solid
    egg (.sh_body) + the arm's radius (3 cm). -> {person: [(frame, side, depth)]}, depth in egg units (0.1 = a tenth of
    the body's radius inside)."""
    sc = bpy.context.scene; tag = f"s{n:02d}|"; f0, f1 = _window(n); out = {}
    def pen(Mi, a, b, marg):
        qa, qb = Mi @ a, Mi @ b; ab = qb - qa; L = ab.length_squared
        t = 0.0 if L < 1e-12 else max(0.0, min(1.0, -qa.dot(ab) / L)); return max(0.0, 1.0 + marg - (qa + ab * t).length)
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        for who, arm in _people(tag).items():
            me = arm.name[:-len(".rig")] if arm.name.endswith(".rig") else arm.name
            bod = bpy.data.objects.get(me + ".sh_body")
            if not bod: continue
            P = arm.pose.bones; M_ = arm.matrix_world; Wb = bod.matrix_world
            if "spine.1" in P:                       # the egg rides `upper`; the kit's bend (soft spine + lattice) is not in its matrix: move it by spine.1's bend (pee-gun s01 2026-12-04: the stale upright egg read follow_reaches' shoulders 1.36 radii "inside")
                B = arm.data.bones; Wb = (M_ @ P["spine.1"].matrix) @ (M_ @ P["upper"].matrix @ B["upper"].matrix_local.inverted() @ B["spine.1"].matrix_local).inverted() @ Wb
            Mi = Wb.inverted(); marg = 0.03 / max(min(bod.matrix_world.to_scale()), 1e-6)
            for S in "LR":
                a, e, w = M_ @ P["arm." + S].head, M_ @ P["arm." + S].tail, M_ @ P["forearm." + S].tail
                d = pen(Mi, a.lerp(e, 0.3), e, marg) + pen(Mi, e, w, marg)
                if d > most: out.setdefault(who, []).append((f, S, round(d, 3)))
    return out

def body_follows(n):
    """BODY FOLLOWS LEGS (user 2026-12-04: "the leg is bend ... why does the body doesnt react or gets folded? like they should
    act as one"; ANIM_KIT.md): characters/kit.py body_follows on each person of the shot -> {person: {frames, n_fail, worst}}"""
    import sys
    kp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skill", "characters") if "films" in HERE else os.path.join(HERE, "..", "characters")
    if kp not in sys.path: sys.path.append(kp)
    import kit
    f0, f1 = _window(n); out = {}
    for who, arm in _people(f"s{n:02d}|").items():
        r = kit.body_follows(arm, f0, f1); out[who] = {"frames": r["frames"], "n_fail": len(r["fails"]), "worst": r["worst"],
                                                        "fail_frames": sorted({x[0] for x in r["fails"]})[:40]}
    return out


def knees(n):
    """KNEES + FEET (user 2026-12-04: "the legs are still wonky and weirdly moving"; ANIM_KIT.md 6): characters/kit.py knees on
    each person of the shot: no bent knee > 30 deg off his heading, no foot faster than max(0.15 m, 3.5 x the hips) a frame
    -> {person: {backward: [(f, side, deg)], fast: [(f, side, m)]}}"""
    import sys
    kp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "skill", "characters") if "films" in HERE else os.path.join(HERE, "..", "characters")
    if kp not in sys.path: sys.path.append(kp)
    import kit
    f0, f1 = _window(n)
    return {who: {k: v[:40] for k, v in kit.knees(arm, f0, f1).items()} for who, arm in _people(f"s{n:02d}|").items()}


def run(n, holds=(), step=3):
    S = track(n)
    res = {"collide": collide(n, step), "hands": hands(n, holds), "pops": pops(S), "legs": legs(S)[:40], "join_px": join(n), "self": self_hands(n), "arms_body": arms_body(n), "body_follows": body_follows(n), "knees": knees(n)}
    od = os.path.join(bpy.path.abspath("//") or HERE, "gates"); os.makedirs(od, exist_ok=True)
    json.dump(res, open(os.path.join(od, f"gates_s{n:02d}.json"), "w"), indent=1, default=str)
    return res

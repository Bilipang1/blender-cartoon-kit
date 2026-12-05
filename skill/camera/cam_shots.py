"""SHOT RECIPES FOR THE TALL FRAME. Plain Python, no Blender in here.

Why: agents compose for a wide frame (a plane as a thin band across 1080 x 1920). A recipe takes the SUBJECT as a box
plus a few numbers and SOLVES the lens: the subject fills `k` of the frame height, its top stays under the top 8 %
(the caption band), nothing is cut. Every recipe returns a Rec: the camera AND the subject it promises to show;
camera.framecheck() re-measures that promise through the real Blender camera on every frame.

Carried over from cartoon-short/src/videos/_fast/shots.ts with the same numbers (port_check.py proves it). Axes and
angles as in cam_moves.py. A box = its centre + its size (wide x, deep y, tall z), metres.

THE RECIPES
  under_look    the lens under a long thing, looking up along it      follow_down  a falling thing held big, lens swinging under -> over
  back_out      backing out ahead of a runner coming at the lens      over_shoulder_wall  past a head onto a wall thing (map, board), the wall thing big
  push_face     a push in on one face                                 floor_lens   a lens on the floor that things rush past
  crane_up      off a near thing, up onto a far ground area           macro_pull   a small hero object big, focus pulled to what is behind
  side_section  the flat side view of a cutaway (once a film)         keep_whole   a growing / moving thing kept whole in frame
  framed / framed_by = the base of them all; claim = a hand-written camera that still names its subject.
"""
import math
from math import sin, cos, tan, atan, atan2, hypot, radians, degrees, exp
from types import SimpleNamespace
from typing import NamedTuple
from cam_moves import Shot, Leg, ez, az_of, heading, _tanh, _dir, _right

TOP, FOV = 0.84, 52                     # the lower edge of the top 8 % band (-1..1 up the frame); the library's lens
ASPECT, SHIFT_MAX, FRAME_UP = 1080 / 1920, radians(35), 0.16


class Box(NamedTuple):
    c: tuple
    s: tuple


def _lerp(a, b, u): return a + (b - a) * u
def box_of(b): return b if callable(b) else (lambda f: b)
def lerp_box(A, B, u): return Box(tuple(_lerp(A.c[i], B.c[i], u) for i in range(3)), tuple(_lerp(A.s[i], B.s[i], u) for i in range(3)))


def union(A, B):
    lo = [min(A.c[i] - A.s[i] / 2, B.c[i] - B.s[i] / 2) for i in range(3)]; hi = [max(A.c[i] + A.s[i] / 2, B.c[i] + B.s[i] / 2) for i in range(3)]
    return Box(tuple((lo[i] + hi[i]) / 2 for i in range(3)), tuple(hi[i] - lo[i] for i in range(3)))


def body(p, h=1.8): return Box((p[0], p[1], p[2] + h / 2), (0.34 * h, 0.34 * h, h))                 # a standing person, feet at p
def head_of(p, h=1.8): return Box((p[0], p[1], p[2] + h * 0.86), (0.26 * h, 0.26 * h, 0.28 * h))   # his head


def project(c, p):
    """where a point lands in the picture: x, y (-1..1, + = right / up) and how far in front of the lens it is.
    The lens stays level and slides the picture up or down for looks up to 35 degrees; only past that does it tilt."""
    tv = _tanh(c.fov); dx, dy, dz = c.look[0] - c.pos[0], c.look[1] - c.pos[1], c.look[2] - c.pos[2]; hz = hypot(dx, dy) or 1e-6
    pitch = atan2(dz, hz); tilt = math.copysign(max(0.0, abs(pitch) - SHIFT_MAX), pitch); shift = pitch - tilt
    hx, hy, ct, st = dx / hz, dy / hz, cos(tilt), sin(tilt)
    v = (p[0] - c.pos[0], p[1] - c.pos[1], p[2] - c.pos[2]); fwd = v[0] * hx + v[1] * hy
    zc = fwd * ct + v[2] * st
    if abs(zc) < 1e-9: return (0.0, 0.0, 0.0)
    xc, yc = v[0] * hy - v[1] * hx, -fwd * st + v[2] * ct
    if c.roll: xc, yc = xc * cos(c.roll) + yc * sin(c.roll), -xc * sin(c.roll) + yc * cos(c.roll)
    return (xc / (zc * tv * ASPECT), yc / (zc * tv) - tan(shift) / tv + FRAME_UP, zc)


def bounds(c, b, proj=project):
    """the box in the picture: its edges, behind = a corner at or behind the lens, h / w = the part of the frame it fills"""
    x0 = y0 = 1e9; x1 = y1 = -1e9; behind = False
    for i in range(8):
        x, y, z = proj(c, (b.c[0] + (0.5 if i & 1 else -0.5) * b.s[0], b.c[1] + (0.5 if i & 2 else -0.5) * b.s[1], b.c[2] + (0.5 if i & 4 else -0.5) * b.s[2]))
        if z < 0.05: behind = True; continue
        x0, x1, y0, y1 = min(x0, x), max(x1, x), min(y0, y), max(y1, y)
    return SimpleNamespace(x0=x0, x1=x1, y0=y0, y1=y1, behind=behind, h=(y1 - y0) / 2, w=(x1 - x0) / 2)


def fit(b, v):
    """THE SOLVER: the lens on the (az, el) ray from the box, and the look point, that put the box at `k` of the frame
    height with its middle on cy. v = dict(az, el, k, cy, fov, sides, wmax). A wide box is held to 92 % of the frame
    width unless v['sides']."""
    fov = v.get("fov") or FOV; cy = v["cy"] if v.get("cy") is not None else min(0.06, TOP - v["k"])
    d = _dir(v["az"], v["el"]); R = _right(d)
    def at(r, lz, lx): return Shot((b.c[0] + d[0] * r, b.c[1] + d[1] * r, b.c[2] + d[2] * r), (b.c[0] + R[0] * lx, b.c[1] + R[1] * lx, lz), fov, 0.0)
    lz, lx, r = b.c[2], 0.0, 1.0
    for _ in range(8):
        lo, hi = 1e-3, 5000.0
        for _ in range(44):
            mid = math.sqrt(lo * hi); B = bounds(at(mid, lz, lx), b)
            if B.behind or max(B.h / v["k"], 0 if v.get("sides") else B.w / (v.get("wmax") or 0.92)) > 1: lo = mid
            else: hi = mid
        r = hi
        m0 = bounds(at(r, lz, lx), b); e2 = 0.01 * r; my = bounds(at(r, lz + e2, lx), b); mx = bounds(at(r, lz, lx + e2), b)
        gy = ((my.y0 + my.y1) / 2 - (m0.y0 + m0.y1) / 2) / e2; gx = ((mx.x0 + mx.x1) / 2 - (m0.x0 + m0.x1) / 2) / e2
        if abs(gy) > 1e-9: lz += (cy - (m0.y0 + m0.y1) / 2) / gy
        if abs(gx) > 1e-9: lx += (0 - (m0.x0 + m0.x1) / 2) / gx
    return at(r, lz, lx)


def _memo(s):
    M = {}
    def g(f):
        if f not in M: M[f] = s(f)
        return M[f]
    return g


def framed_by(name, box, view, a, b, min_h, **x):
    """the base of every recipe: a (moving) box framed from a view that changes per frame, solved on EVERY frame.
    Extra keys: sides (it may leave the frame's sides), until / frm (the promise ends / starts there), face, focus(f)."""
    bx = box_of(box)
    return SimpleNamespace(**{**dict(name=name, a=a, b=b, box=bx, min=min_h, s=_memo(lambda f: fit(bx(f), view(f))), sides=False, until=None, frm=None, face=False, focus=None), **x})


def framed(name, box, v0, v1, a, b, min_h=0.3, **x):
    """a box framed from view v0 gliding to v1 over [a, b] (never a dead stop); with no v1 it creeps in 0.2 % a frame"""
    cy0 = v0["cy"] if v0.get("cy") is not None else min(0.06, TOP - max(v0["k"], v1["k"] if v1 else v0["k"] * exp(0.002 * (b - a))))
    def view(f):
        if not v1: return {**v0, "cy": cy0, "k": min(TOP - cy0, v0["k"] * exp(0.002 * max(0, f - a)))}
        u = ez((f - a) / max(1, b - a)); f0 = v0.get("fov") or FOV
        return dict(az=_lerp(v0["az"], v1["az"], u), el=_lerp(v0["el"], v1["el"], u), k=_lerp(v0["k"], v1["k"], u),
                    cy=_lerp(cy0, v1["cy"] if v1.get("cy") is not None else cy0, u), fov=_lerp(f0, v1.get("fov") or f0, u), sides=v0.get("sides") or v1.get("sides"))
    return framed_by(name, box, view, a, b, min_h, **{"sides": bool(v0.get("sides") or (v1 or {}).get("sides")), **x})


def claim(name, a, b, s, box, min_h, **x):
    """a hand-written camera (only when no recipe fits): it must still name its subject so framecheck can measure it"""
    return SimpleNamespace(**{**dict(name="claim:" + name, a=a, b=b, s=s, box=box_of(box), min=min_h, sides=False, until=None, frm=None, face=False, focus=None), **x})


def legs(*recs):
    """one take from recipes in order: the first cuts in at its `a`, each later one blends in over 12 frames"""
    return [Leg(r.a, r.s, 12, i == 0) for i, r in enumerate(recs)]


def _heading(path, f): return heading(path, f, 6)


# ---------------------------------------------------------------- THE RECIPES ----------------------------------------------------------------
def under_look(obj, axis, a, b, **o):
    """1. the lens UNDER a long object, looking up along it, so it runs up the frame's height. axis = the way its long
    side points (an az-style angle); the lens sits on that end looking back. Wings / width may leave the sides."""
    k = o.get("k", 0.8)
    return framed("under_look", obj, dict(az=axis + o.get("swing", 12), el=o.get("el0", -30), k=k, sides=True, cy=o.get("cy")), dict(az=axis + 3, el=o.get("el1", -24), k=k, sides=True), a, b, 0.55)


def follow_down(path, size, a, b, **o):
    """2. a falling thing held big while the lens swings from under it to over it, so the ground comes up beneath it.
    path(f) = its centre, size = its box size."""
    az = o.get("az", 10)
    return framed("follow_down", lambda f: Box(tuple(path(f)), size), dict(az=az, el=o.get("el0", -24), k=o.get("k0", 0.42)), dict(az=az - 8, el=o.get("el1", 36), k=o.get("k1", 0.3)), a, b, 0.22)


def back_out(path, a, b, **o):
    """3. the lens backing out ahead of a runner / walker coming at it, whole body, head under the band. path(f) = his feet."""
    return framed_by("back_out", lambda f: body(path(f), o.get("h", 1.8)), lambda f: dict(az=_heading(path, f) + o.get("az", 0), el=o.get("el", 5), k=o.get("k", 0.62), cy=o.get("cy", -0.04)), a, b, 0.45)


def over_shoulder_wall(who, wall, a, b, **o):
    """4. past someone's head and shoulder onto a wall thing (a map, a board, a door), the wall thing BIG: it fills the
    height and may run out of the frame's sides. who = his feet, side = which shoulder (+1 right, -1 left)."""
    sd = o.get("side", 1); az = az_of(who[0] - wall.c[0], who[1] - wall.c[1]) + sd * 12; el = o.get("el", 10)
    return framed("over_shoulder_wall", wall, dict(az=az, el=el, k=o.get("k0", 0.36), cy=0.34, sides=True), dict(az=az - sd * 4, el=el, k=o.get("k1", 0.42), cy=0.34, sides=True), a, b, 0.3)


def push_face(who, a, b, **o):
    """5. a push in on one face (the only framing allowed nearer than 2.4 m). who = his feet."""
    az, el = o.get("az", 12), o.get("el", 3)
    return framed("push_face", head_of(who, o.get("h", 1.8)), dict(az=az, el=el, k=o.get("k0", 0.14), cy=0.2), dict(az=az - 6, el=el, k=o.get("k1", 0.28), cy=0.2), a, b, 0.12, face=True)


def floor_lens(path, size, a, b, pass_f, off=0.9, side=1, floor=None):
    """6. a lens 0.3 m off the floor that stays put while things come AT it and rush past (drums, boots, a train).
    path(f) = the thing's centre; it passes the lens on frame pass_f, off m to its side. The promise (thing whole,
    at least 12 % tall) holds until 8 frames before the pass."""
    p = path(pass_f); hd = radians(_heading(path, pass_f))
    pos = (p[0] + side * cos(hd) * off, p[1] + side * sin(hd) * off, (p[2] - size[2] / 2 if floor is None else floor) + 0.3)
    def s(f):
        q = path(f if f <= pass_f - 8 else pass_f - 8 + 0.15 * (f - pass_f + 8)); dd = math.dist(q, pos)
        return Shot(pos, tuple(q), min(FOV, degrees(2 * atan(size[2] / (2 * dd * 0.15)))), 0.0)
    return SimpleNamespace(name="floor_lens", a=a, b=b, min=0.12, until=pass_f - 8, frm=None, box=lambda f: Box(tuple(path(f)), size), s=s, sides=False, face=False, focus=None)


def crane_up(near, far, a, b, **o):
    """7. off a near thing and up over it onto a far ground AREA (wide x deep x low) that then fills the frame top to
    bottom: seen from above its depth runs up the tall frame; its sides may leave the frame."""
    ub = lambda f: ez(min(1, (1.7 * (f - a)) / max(1, b - a)))
    def view(f):
        u = ez((f - a) / max(1, b - a))
        return dict(az=o.get("az", 0), el=_lerp(o.get("el0", 8), o.get("el1", 30), ub(f)), k=_lerp(o.get("k0", 0.4), o.get("k1", 0.7), u), cy=_lerp(0.06, -0.14, u), wmax=0.92 * exp(4 * ub(f)))
    return framed_by("crane_up", lambda f: lerp_box(near, far, ub(f)), view, a, b, 0.35, sides=True, frm=a + 0.45 * (b - a))


def macro_pull(obj, behind, a, b, **o):
    """8. a small hero object big in the lower half, the person / place it is about behind it; the focus pulls from the
    object to `behind` over o['pull'] = (from, to)."""
    az = az_of(obj.c[0] - behind[0], obj.c[1] - behind[1]); p0, p1 = o.get("pull", (a + (b - a) * 0.5, a + (b - a) * 0.75)); k, el = o.get("k", 0.3), o.get("el", 6)
    focus = lambda f: tuple(_lerp(obj.c[i], behind[i], ez((f - p0) / max(1, p1 - p0))) for i in range(3))
    return framed("macro_pull", obj, dict(az=az + 8, el=el, k=k, cy=-0.42), dict(az=az - 4, el=el, k=k * 1.12, cy=-0.42), a, b, 0.25, focus=focus)


def side_section(sec, a, b, **o):
    """9. the flat side view of a cutaway (a shaft, a bunker under a lawn). RARE: at most once a film, never last."""
    return framed("side_section", sec, dict(az=o.get("az", 0), el=0, k=o.get("k", 0.78)), None, a, b, 0.7)


def keep_whole(box, a, b, **o):
    """10. a thing that grows or moves (a shock ring, a spreading coat) kept whole in frame on every frame. The lens is
    HIGH by default (el 55): a flat wide thing shows its depth up the tall frame."""
    return framed_by("keep_whole", box, lambda f: dict(az=o.get("az", 20) - 6 * ez((f - a) / max(1, b - a)), el=o.get("el", 55), k=o.get("k", 0.6)), a, b, 0.35)


RECIPES = ["under_look", "follow_down", "back_out", "over_shoulder_wall", "push_face", "floor_lens", "crane_up", "macro_pull", "side_section", "keep_whole"]
